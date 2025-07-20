from django.contrib import admin
from django.db.models import Prefetch
from django.utils.safestring import mark_safe

from utils.admin import admin_field, admin_image
from .models import Country, State, Order, PayPalPayment


@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ('name', 'code')
    search_fields = ('name',)


@admin.register(State)
class StateAdmin(admin.ModelAdmin):
    list_display = ('name', 'country', 'code')
    search_fields = ('name', 'country__name')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('product_uid', 'product_name', 'image', 'customer',
                    'payment_status', 'date_sold', 'price')
    list_display_links = ('product_uid', 'image')
    raw_id_fields = ('country', 'state', 'product')
    search_fields = ('product__uid', 'email', 'phone')
    readonly_fields = ('date_created', 'date_paid', 'date_edited', 'payment_status',
                       'paypal_payment_id', 'image', 'date_sold')

    fieldsets = [
        (None, {
            'fields': (
                'product',
                'product_uid',
                'product_name',
                'image',
                'amount',
                'payment_status',
                'paypal_payment_id',
            ),
        }),
        ('Customer info', {
            'fields': (
                'first_name',
                'last_name',
                'email',
                'phone',
                'country',
                'state',
                'city',
                'address',
                'postal_code',
                'shipping_instructions',
            ),
        }),
        ('Time stamps', {
            'fields': ('date_created', 'date_paid', 'date_edited'),
        }),
    ]

    def get_queryset(self, request):
        return (
            Order.objects
            .select_related('product')
            .prefetch_related(Prefetch(
                lookup='paypalpayment_set',
                to_attr='paypal_payments',
                queryset=PayPalPayment.objects.filter(is_paid=True),
            ))
            .filter(date_paid__isnull=False)
        )

    @admin_field('Customer')
    def customer(self, obj):
        return obj.full_name

    @admin_field('Payment status')
    def payment_status(self, obj):
        if obj.date_paid:
            return 'Complete'
        return 'Pending'

    @admin_field('Price')
    def price(self, obj):
        return '$' + str(obj.amount)

    @admin_field('Image')
    def image(self, obj):
        if obj.product is None:
            return admin_image(None)
        return admin_image(obj.product.image_medium)

    @admin_field('Paypal Payment ID')
    def paypal_payment_id(self, obj):
        if not obj.paypal_payments:
            return '-'
        return obj.paypal_payments[0].external_id

    @admin_field('Date sold')
    def date_sold(self, obj):
        return obj.date_paid or '-'


@admin.register(PayPalPayment)
class PayPalPaymentAdmin(admin.ModelAdmin):
    list_display = ('external_id', 'date_created', 'date_executed')
    search_fields = ('external_id',)
    raw_id_fields = ('order',)
    ordering = ('-date_created',)

    def has_add_permission(self, request):
        return False
