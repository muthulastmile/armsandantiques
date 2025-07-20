import logging

from django.apps import apps
from django.conf import settings
from django.core.exceptions import ObjectDoesNotExist
from pgqueue.queue import Queue
from imagekit.cachefiles import ImageCacheFile

from feedback.tasks import notify_about_new_message
from orders.tasks import notify_about_new_order
from subscription.tasks import add_subscriber
from utils.pgqueue import expand_kwargs

logger = logging.getLogger('pgqueue')


@expand_kwargs
def generate_thumbnails(queue, job, app_label, model, pk, spec_field):
    try:
        model = apps.get_model(app_label, model).objects.get(pk=pk)
    except ObjectDoesNotExist:
        return

    spec_field = getattr(model, spec_field, None)
    if not isinstance(spec_field, ImageCacheFile):
        return

    spec_field.generate()


queue = Queue(
    tasks={
        'add_subscriber': add_subscriber,
        'generate_thumbnails': generate_thumbnails,
        'notify_about_new_order': notify_about_new_order,
        'notify_about_new_message': notify_about_new_message,
    },
    notify_channel=settings.DATABASES['default']['NAME'],
)
