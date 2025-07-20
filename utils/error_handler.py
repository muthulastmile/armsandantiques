from rest_framework.response import Response
from rest_framework.views import exception_handler
from rest_framework import exceptions
from django.conf import settings

non_fields_key = settings.REST_FRAMEWORK.get('NON_FIELD_ERRORS_KEY', 'non_fields_errors')


def api_exception_handler(exc, context):
    """
    Alternative error handler that provides machine-readable error codes
    in addition to the default error messages. For example:

        {
            "email": [{
                "code": "required",
                "message": "This field cannot be empty."
            }]
        }
    """
    if not isinstance(exc, exceptions.APIException):
        return exception_handler(exc, context)

    errors = exc.get_full_details()
    if type(errors) is list:
        errors = {non_fields_key: errors}

    return Response(errors, status=exc.status_code)
