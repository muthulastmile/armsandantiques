import uuid

import paypalrestsdk
from django.db import models
from django.contrib.postgres.fields import JSONField

from catalog.models import Product


class Country(models.Model):
    name = models.CharField(max_length=50)
    code = models.CharField(max_length=10, unique=True)

    class Meta:
        verbose_name = 'country'
        verbose_name_plural = 'countries'
        ordering = ('name',)

    def __str__(self):
        return self.name


class State(models.Model):
    country = models.ForeignKey(Country, related_name='states', on_delete=models.PROTECT)
    code = models.CharField(max_length=10)
    name = models.CharField(max_length=100)

    class Meta:
        unique_together = ('country', 'code')
        ordering = ('name',)

    def __str__(self):
        return self.name


class Order(models.Model):
    sid = models.CharField(max_length=36, verbose_name='secure ID',
                           default=uuid.uuid1, null=True, unique=True)
    product = models.ForeignKey(Product, null=True, on_delete=models.SET_NULL)
    product_name = models.CharField(max_length=300, verbose_name='product name', blank=True)
    product_uid = models.CharField(max_length=40, verbose_name='product ID', blank=True)
    amount = models.PositiveIntegerField(verbose_name='price')
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    email = models.EmailField()
    phone = models.CharField(max_length=30)
    country = models.ForeignKey(Country, null=True, on_delete=models.SET_NULL)
    state = models.ForeignKey(State, null=True, on_delete=models.SET_NULL)
    city = models.CharField(max_length=100)
    address = models.TextField()
    postal_code = models.CharField(max_length=30)
    shipping_instructions = models.TextField(blank=True)
    date_created = models.DateTimeField(auto_now_add=True)
    date_edited = models.DateTimeField(auto_now=True)
    date_paid = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ('-date_created',)

    def __str__(self):
        return 'Order #{}'.format(self.id)

    @property
    def full_name(self):
        return ' '.join([self.first_name, self.last_name])


class PayPalPayment(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    date_created = models.DateTimeField(auto_now_add=True)
    date_executed = models.DateTimeField(blank=True, null=True)
    external_id = models.CharField(max_length=50, unique=True)
    error_data = JSONField(blank=True, null=True)
    is_paid = models.BooleanField(default=False)

    class Meta:
        ordering = ('-date_created',)
        verbose_name = 'PayPal payment'
        verbose_name_plural = 'PayPal payments'

    def get_external_object(self):
        return paypalrestsdk.Payment.find(self.external_id)
