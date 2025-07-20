from django.http import QueryDict
from rest_framework.exceptions import ValidationError

not_provided = object()


class ParameterParser:
    def __init__(self, params):
        if isinstance(params, QueryDict):
            params = params.dict()
        self.params = dict(params)

    def get(self, name, *, required=False, default=None):
        value = self.params.get(name, not_provided)
        if value is not_provided:
            if required:
                raise ValidationError({name: 'Query parameter is required.'})
            return default
        return value

    def get_int(self, name, **kwargs):
        value = self.get(name, **kwargs)
        if value is None:
            return

        try:
            return int(value)
        except (TypeError, ValueError):
            raise ValidationError({name: 'Query parameter should be an integer.'})

    def get_bool(self, name, **kwargs):
        value = self.get(name, **kwargs)
        return value in {True, 'TRUE', 'true', '1', 'yes'}


def parse_boolean(value):
    return value in {True, 'TRUE', 'true', '1', 'yes'}


def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip
