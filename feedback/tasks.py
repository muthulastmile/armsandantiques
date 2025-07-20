import typing

from dataclasses import dataclass
from django.conf import settings
from .models import Message, Topic

from utils.mail import send_html_email


@dataclass
class MessageConfig:
    subject: str
    template: str


@dataclass
class EmailConfig:
    to_manager: typing.Optional[MessageConfig] = None
    to_user: typing.Optional[MessageConfig] = None


EMAIL_CONFIGS = {
    Topic.REQUEST_MORE_INFO: EmailConfig(
        to_manager=MessageConfig(
            subject='Arms and Antiques - New Request more info',
            template='feedback/mail_new_message.html',
        ),
    ),
    Topic.REQUEST_PRICE: EmailConfig(
        to_manager=MessageConfig(
            subject='Arms and Antiques - New Request price',
            template='feedback/mail_new_message.html',
        ),
        to_user=MessageConfig(
            subject='Arms and Antiques - Price request',
            template='feedback/mail_price_request.html',
        ),
    ),
    Topic.CONTACT_US: EmailConfig(
        to_manager=MessageConfig(
            subject='Arms and Antiques - New Contact us',
            template='feedback/mail_new_message.html',
        ),
    ),
    Topic.SELL_TO_US: EmailConfig(
        to_manager=MessageConfig(
            subject='Arms and Antiques - New Sell to us',
            template='feedback/mail_new_message.html',
        ),
    ),
    Topic.WIRE_TRANSFER: EmailConfig(
        to_manager=MessageConfig(
            subject='Arms and Antiques - Wire transfer and other payment methods',
            template='feedback/mail_new_message.html',
        ),
    ),
}


def notify_about_new_message(queue, job):
    message = Message.objects.get(id=job.kwargs['message_id'])
    config = EMAIL_CONFIGS[message.topic]

    if config.to_manager:
        managers = [f'{name} <{email}>' for name, email in settings.MANAGERS]
        attachments = [(a.original_name, a.file.path) for a in message.attachments.all()]
        send_html_email(
            subject=config.to_manager.subject,
            template=config.to_manager.template,
            attachments=attachments,
            to=managers,
            context={
                'message': message,
            },
        )

    if config.to_user:
        send_html_email(
            subject=config.to_user.subject,
            template=config.to_user.template,
            to=[f'{message.name} <{message.email}>'],
            context={
                'message': message,
            },
        )
