from django.conf import settings
import paypalrestsdk


def init_paypal_sdk():
    paypalrestsdk.configure({
        'mode': settings.PAYPAL_API_MODE,
        'client_id': settings.PAYPAL_CLIENT_ID,
        'client_secret': settings.PAYPAL_SECRET,
    })
