from django.conf import settings
from django.shortcuts import render
from django.utils import timezone
from django.db import transaction
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView
from paypalrestsdk.notifications import WebhookEvent

from arms.task_queue import queue

from orders.models import PayPalPayment
from .serializers import CreatePaymentSerializer, ExecutePaymentSerializer


class PaymentView(APIView):
    def get_serializer_context(self):
        context = {'request': self.request}
        if settings.DEBUG and '_error_code' in self.request.query_params:
            # https://developer.paypal.com/docs/api/payments/v1/#errors
            context['mock_error_code'] = self.request.query_params['_error_code']
        return context


class CreatePaymentView(PaymentView):
    def post(self, request):
        context = self.get_serializer_context()
        serializer = CreatePaymentSerializer(data=request.data, context=context)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class ExecutePaymentView(PaymentView):
    def post(self, request):
        context = self.get_serializer_context()
        serializer = ExecutePaymentSerializer(data=request.data, context=context)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(status=status.HTTP_204_NO_CONTENT)


class WebhookView(APIView):
    def post(self, request):
        if not self.verify_signature():
            raise ValidationError('Invalid signature.', code='bad_signature')

        event_type = request.data.get('event_type')
        if event_type == 'PAYMENT.SALE.COMPLETED':
            self._sale_completed(request.data)

        return Response()

    def verify_signature(self):
        if settings.DEBUG and settings.PAYPAL_TEST_SIGNATURE \
                and self.request.META.get('HTTP_PAYPAL_TRANSMISSION_SIG') == settings.PAYPAL_TEST_SIGNATURE:
            return True

        webhook_id = settings.PAYPAL_WEBHOOK_ID
        transmission_id = self.request.META.get('HTTP_PAYPAL_TRANSMISSION_ID')
        timestamp = self.request.META.get('HTTP_PAYPAL_TRANSMISSION_TIME')
        actual_signature = self.request.META.get('HTTP_PAYPAL_TRANSMISSION_SIG')
        cert_url = self.request.META.get('HTTP_PAYPAL_CERT_URL')
        auth_algo = self.request.META.get('HTTP_PAYPAL_AUTH_ALGO')
        event_body = self.request.body.decode('utf-8')
        result = WebhookEvent.verify(transmission_id, timestamp, webhook_id, event_body,
                                     cert_url, actual_signature, auth_algo)
        return result

    @transaction.atomic
    def _sale_completed(self, event_data):
        payment_id = event_data.get('resource', {}).get('parent_payment')
        if not payment_id:
            return

        try:
            payment = PayPalPayment.objects.select_related('order')
        except PayPalPayment.DoesNotExist:
            return

        order = payment.order
        transaction.on_commit(lambda: self.after_commit(order))

    def after_commit(self, order):
        queue.enqueue('notify_about_new_order', kwargs={'order_id': order.id})


def test_payment(request):
    return render(request, 'orders/paypal_test.html')
