import json

import requests
from django.conf import settings
from rest_framework import serializers

from .request import get_client_ip


class RecaptchaVerificationError(Exception):
    def __init__(self, error_code):
        self.error_code = error_code

    def __str__(self):
        return self.error_code


def verify_recaptcha(recaptcha_response, *, remote_ip=None,
                     secret_key=settings.RECAPTCHA_SECRET_KEY):
    if settings.RECAPTCHA_WILD_CODE and \
            recaptcha_response == settings.RECAPTCHA_WILD_CODE:
        return True

    data = {
        'secret': secret_key,
        'response': recaptcha_response,
    }
    if remote_ip is not None:
        data['remoteip'] = remote_ip

    try:
        response = requests.post(
            'https://www.google.com/recaptcha/api/siteverify',
            timeout=(3, 5),  # connection, read
            data=data,
        )
    except requests.ConnectionError:
        return
    if response.status_code != 200:
        return

    try:
        data = response.json()
    except json.JSONDecodeError:
        return

    if not data['success']:
        error_code = data['error-codes'][0].replace('-', '_')
        raise RecaptchaVerificationError(error_code)

    return True


class RecaptchaValidator:
    message = 'Invalid verification code.'

    def __init__(self):
        self.parent = None

    def set_context(self, parent):
        self.parent = parent

    def get_remote_ip(self):
        if self.parent is not None:
            request = self.parent.context.get('request')
            if request is not None:
                return get_client_ip(request)

    def __call__(self, value):
        remote_ip = self.get_remote_ip()
        try:
            verify_recaptcha(value, remote_ip=remote_ip)
        except RecaptchaVerificationError as e:
            raise serializers.ValidationError(self.message, code=e.error_code)
        return value


class RecaptchaSerializerMixin:
    def __init__(self: serializers.Serializer, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['g-recaptcha-response'] = serializers.CharField(
            source='g_recaptcha_response',
            validators=[RecaptchaValidator()],
            required=True,
            write_only=True,
        )

    def validate(self, validated_data):
        validated_data.pop('g_recaptcha_response', None)
        super().validate(validated_data)
        return validated_data
