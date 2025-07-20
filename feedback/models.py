import uuid
from django.db import models

from catalog.models import Product
from utils.uploads import UploadPath


class Topic:
    CONTACT_US = 'contact_us'
    WIRE_TRANSFER = 'wire_transfer'
    SELL_TO_US = 'sell_to_us'
    REQUEST_PRICE = 'request_price'
    REQUEST_MORE_INFO = 'request_more_info'

    choices = [
        (CONTACT_US, 'Contact us'),
        (WIRE_TRANSFER, 'Wire transfer'),
        (SELL_TO_US, 'Sell to us'),
        (REQUEST_PRICE, 'Request price'),
        (REQUEST_MORE_INFO, 'Request more info'),
    ]


class Message(models.Model):
    topic = models.CharField(max_length=50, choices=Topic.choices, db_index=True)
    product = models.ForeignKey(Product, related_name='+', blank=True,
                                null=True, on_delete=models.SET_NULL)
    name = models.CharField(max_length=150)
    email = models.EmailField()
    message = models.TextField(blank=True)
    date_added = models.DateTimeField(auto_now_add=True)
    client_ip = models.GenericIPAddressField(protocol='ipv4')

    class Meta:
        ordering = ('-date_added',)


class Attachment(models.Model):
    id = models.CharField(max_length=36, primary_key=True, default=uuid.uuid1, editable=False)
    message = models.ForeignKey(Message, related_name='attachments', null=True,
                                on_delete=models.CASCADE)
    file = models.FileField(upload_to=UploadPath('feedback'))
    original_name = models.CharField(max_length=100, null=True)
    date_added = models.DateTimeField(auto_now_add=True)
