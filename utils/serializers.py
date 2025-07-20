import re

from django.core.exceptions import ObjectDoesNotExist
from rest_framework.exceptions import ValidationError
from rest_framework import serializers
from markdown import markdown


def fail_on_field(serializer, field_name, code, **kwargs):
    try:
        if code in serializer.error_messages:
            serializer.fail(code, **kwargs)
        field = serializer.fields[field_name]
        field.fail(code, **kwargs)
    except ValidationError as e:
        raise ValidationError({field_name: e.detail})


class CustomRelatedField(serializers.RelatedField):
    def __init__(self, to_field, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.to_field = to_field

    def to_representation(self, value):
        return getattr(value, self.to_field)

    def to_internal_value(self, data):
        try:
            return self.get_queryset().get(**{self.to_field: data})
        except ObjectDoesNotExist:
            self.fail('does_not_exist', pk_value=data)
        except (TypeError, ValueError):
            self.fail('incorrect_type', data_type=type(data).__name__)


class HTMLField(serializers.CharField):
    img_regex = re.compile(r'src="(/.+)"')

    def to_representation(self, value):
        request = self.context.get('request', None)
        if request is not None:
            matches = self.img_regex.findall(value)
            for src in matches:
                value = value.replace(src, request.build_absolute_uri(src))
        return value


class MarkdownField(serializers.CharField):
    def __init__(self, extensions=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.extensions = extensions or []

    def to_representation(self, value):
        return markdown(value, extensions=self.extensions)
