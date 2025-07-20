from django.apps import AppConfig


class OrdersConfig(AppConfig):
    name = 'orders'

    def ready(self):
        from .paypal import init_paypal_sdk
        init_paypal_sdk()
