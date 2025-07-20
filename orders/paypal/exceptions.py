from rest_framework.exceptions import APIException


class PayPalException(APIException):
    status_code = 400
    default_code = 'paypal_error'

    def __init__(self, original_error, *args, **kwargs):
        message = original_error.get('message', 'Unknown error.')
        super().__init__(message, *args, **kwargs)
        self.original_error = original_error

    def get_full_details(self):
        details = super().get_full_details()
        if 'name' in self.original_error:
            details['original_code'] = self.original_error['name']
        details['original_error'] = self.original_error
        return details
