import magic
from django.db import transaction
from rest_framework import serializers

from utils.serializers import fail_on_field
from catalog.models import Product, ProductStatus
from utils.recaptcha import RecaptchaSerializerMixin
from .models import Attachment, Message, Topic

MAX_FILE_SIZE = 5 * 1000 * 1000  # ~5MB
MAX_ATTACHMENTS_NUMBER = 5
TOPIC_REQUIRED_FIELDS = {
    Topic.REQUEST_PRICE: ['product'],
    Topic.REQUEST_MORE_INFO: ['product'],
}


class UploadSerializer(serializers.Serializer):
    id = serializers.CharField(read_only=True)
    file = serializers.FileField(write_only=True)

    default_error_messages = {
        'invalid_file_type': "Invalid file type. Must be image/jpeg or image/png.",
        'file_is_too_big': "File is too big. {max_size} bytes max.",
    }

    def validate_file(self, file):
        mime_type = magic.from_buffer(file.read(1024), mime=True)
        if mime_type not in {'image/jpeg', 'image/png'}:
            self.fail('invalid_file_type')
        if file.size > MAX_FILE_SIZE:
            self.fail('file_is_too_big', max_size=MAX_FILE_SIZE)
        file.seek(0)
        return file

    def create(self, validated_data):
        validated_data['original_name'] = validated_data['file'].name
        return Attachment.objects.create(**validated_data)


class MessageCreateSerializer(RecaptchaSerializerMixin, serializers.ModelSerializer):
    product = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.exclude(status=ProductStatus.DISABLED),
        allow_null=True, default=None,
    )
    attachments = serializers.ListField(
        child=serializers.PrimaryKeyRelatedField(
            queryset=Attachment.objects.filter(message=None),
        ),
        allow_empty=True,
        write_only=True,
        default=[],
    )

    class Meta:
        model = Message
        fields = ('topic', 'product', 'name', 'email', 'message', 'attachments')

    default_error_messages = {
        'too_many_attachments': "Max attachments number is {max_number}.",
        'invalid_topic': "Product's status does not allow you to perform this action.",
    }

    def validate_attachments(self, attachments):
        if len(attachments) > MAX_ATTACHMENTS_NUMBER:
            self.fail('too_many_attachments', max_number=MAX_ATTACHMENTS_NUMBER)
        return attachments

    def validate(self, attrs):
        super().validate(attrs)
        self._validate_required_fields(attrs)
        return attrs

    def _validate_required_fields(self, attrs):
        required_fields = TOPIC_REQUIRED_FIELDS.get(attrs['topic'])
        if not required_fields:
            return
        for field in required_fields:
            if not attrs.get(field):
                fail_on_field(self, field, 'required')

    @transaction.atomic
    def create(self, validated_data):
        attachments = validated_data.pop('attachments')
        attachment_ids = [x.id for x in attachments]
        message = Message.objects.create(**validated_data)
        Attachment.objects.filter(id__in=attachment_ids).update(message=message)
        return message
