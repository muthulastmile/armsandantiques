import random
import socket
import datetime

from django.http import JsonResponse

from arms import get_uptime
from users.models import User


def trigger_error(request):
    division_by_zero = 1 / 0


def health_check(request):
    User.objects.first()  # check database connection

    return JsonResponse({
        'uptime': get_uptime(),
        'hostname': socket.gethostname(),
    })


def visitors_counter(request):
    start_date = datetime.date(2019, 10, 23)
    current_date = datetime.datetime.now().date()
    days_delta = (current_date - start_date).days

    total_visitors = 760_000
    for n in range(days_delta):
        random.seed(n)
        total_visitors += random.randint(100, 150)

    return JsonResponse({'total_visitors': total_visitors})
