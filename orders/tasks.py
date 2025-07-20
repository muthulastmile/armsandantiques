from django.conf import settings

from .models import Order
from utils.pgqueue import expand_kwargs
from utils.mail import send_html_email


@expand_kwargs
def notify_about_new_order(queue, job, order_id):
    try:
        order = Order.objects.get(id=order_id)
    except Order.DoesNotExist:
        return

    recipients = [f'{name} <{email}>' for name, email in settings.MANAGERS]
    recipients.append(order.email)

    send_html_email(
        subject=f'Arms and Antiques — Thank you for your purchase! #{order.id}',
        template='orders/mail_new_order.html',
        to=recipients,
        context={'order': order},
        fail_silently=False,
    )
