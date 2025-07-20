import requests
from datetime import timedelta

from django.conf import settings
from pgqueue.decorators import retry


@retry(
    [requests.RequestException],
    delay=timedelta(minutes=5),
    max_attempts=20
)
def add_subscriber(queue, job):
    request_data = {
        'email': job.kwargs['email'],
        'attributes': {
            'FIRSTNAME': job.kwargs.get('first_name', ''),
            'LASTNAME': job.kwargs.get('last_name', ''),
        },
        'listIds': settings.SENDINBLUE_LIST_IDS,
        'updateEnabled': True,
    }
    response = requests.post(
        'https://api.sendinblue.com/v3/contacts',
        headers={'Api-Key': settings.SENDINBLUE_API_KEY},
        json=request_data,
        timeout=15,
    )
    response.raise_for_status()
