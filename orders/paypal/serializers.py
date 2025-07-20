import logging
import paypalrestsdk
import paypalrestsdk.resource

from django.db import transaction
from django.utils import timezone
from rest_framework import serializers
from rest_framework.utils import json

from utils.serializers import CustomRelatedField, fail_on_field
from orders.models import Order, PayPalPayment
from catalog.models import ProductStatus, Product
from .exceptions import PayPalException

logger = logging.getLogger(__name__)


class CreatePaymentSerializer(serializers.Serializer):
    id = serializers.CharField(read_only=True)
    order_sid = CustomRelatedField(queryset=Order.objects.all(), source='order',
                                   to_field='sid', write_only=True)
    return_url = serializers.URLField(write_only=True)
    cancel_url = serializers.URLField(write_only=True)
    approval_url = serializers.SerializerMethodField()

    default_error_messages = {
        'already_initiated': 'Payment process is already initiated for this order. Create a new one.',
        'already_paid': 'Order is already paid.',
    }

    def validate_order(self, order):
        if order.date_paid is not None:
            self.fail('already_paid')
        if order.payment_id is not None:
            self.fail('already_initiated')
        return order

    def get_approval_url(self, obj: paypalrestsdk.Payment):
        for link in obj.links:
            if link.rel == 'approval_url':
                return link.href

    def get_payment_attrs(self, order, validated_data):
        return {
            'intent': 'sale',
            'payer': {
                'payment_method': 'paypal',
                'payer_info': {
                    'email': order.email,
                },
            },
            'transactions': [
                {
                    'payment_options': {
                        'allowed_payment_method': 'UNRESTRICTED',
                    },
                    'item_list': {
                        'items': [
                            {
                                'name': order.product.uid,
                                'sku': order.product.uid,
                                'price': f'{order.amount}.00',
                                'currency': 'USD',
                                'quantity': 1,
                            },
                        ],
                        # FIXME: Providing shipping address causes an error on PayPal
                        # 'shipping_address': {
                        #     'recipient_name': order.full_name,
                        #     'postal_code': order.postal_code,
                        #     'country_code': order.state.country.code,
                        #     'state': order.state.code,
                        #     'city': order.city,
                        #     'line1': order.address,
                        #     'phone': order.phone,
                        # },
                    },
                    'amount': {
                        'total': f'{order.amount}.00',
                        'currency': 'USD',
                    },
                    'note_to_payee': order.shipping_instructions,
                },
            ],
            'redirect_urls': {
                'return_url': validated_data['return_url'],
                'cancel_url': validated_data['cancel_url'],
            },
            'note_to_payer': 'Contact us for any questions on your order.',
        }

    @transaction.atomic
    def create(self, validated_data):
        order = Order.objects.select_for_update().get(
            id=validated_data['order'].id,
        )

        payment_attrs = self.get_payment_attrs(order, validated_data)
        payment = paypalrestsdk.Payment(payment_attrs)

        if not payment.create():
            logger.error(payment.error)
            raise PayPalException(payment.error)

        PayPalPayment.objects.create(
            external_id=payment.id,
            order=order,
        )
        return payment


class ExecutePaymentSerializer(serializers.Serializer):
    payment_id = serializers.CharField(write_only=True)
    payer_id = serializers.CharField(write_only=True)

    default_error_messages = {
        'not_found': 'Payment with this ID does not exist.',
        'product_is_sold': 'Product has been just sold.',
    }

    def validate(self, attrs):
        try:
            payment = (
                PayPalPayment.objects
                .select_related('order__product')
                .get(external_id=attrs['payment_id'])
            )
        except PayPalPayment.DoesNotExist:
            fail_on_field(self, 'payment_id', 'not_found')
            payment = None  # PyCharm doesn't know that fail_on_field throws an exception

        if payment.order.product.status == ProductStatus.SOLD:
            self.fail('product_is_sold')

        attrs['payment'] = payment
        return attrs

    def create(self, validated_data):
        payment = validated_data['payment']
        attrs = paypalrestsdk.resource.Resource({
            'payer_id': validated_data['payer_id'],
        })

        mock_error_code = self.context.get('mock_error_code')
        if mock_error_code:
            attrs.headers['PayPal-Mock-Response'] = json.dumps({
                'mock_application_codes': mock_error_code,
            })

        external_payment = payment.get_external_object()
        if not external_payment.execute(attrs):
            logger.error(external_payment.error)
            payment.date_executed = timezone.now()
            payment.error_data = external_payment.error
            payment.save(update_fields=['date_executed', 'error_data'])
            raise PayPalException(external_payment.error)

        Product.objects\
            .filter(id=payment.order.product_id)\
            .update(status=ProductStatus.SOLD)

        now = timezone.now()
        payment.is_paid = True
        payment.date_executed = now
        payment.save(update_fields=['is_paid', 'date_executed'])
        payment.order.date_paid = now
        payment.order.save(update_fields=['date_paid'])
        return external_payment
