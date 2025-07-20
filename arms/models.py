from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch import receiver
from imagekit.models.fields import ImageSpecFileDescriptor

from pgqueue.models import Job
from .task_queue import queue

APPS_WITH_THUMBNAILS = [
    'gallery',
    'catalog',
]


@receiver(post_save)
def post_save_all_models(sender, instance, **kwargs):
    model = type(instance)
    if model._meta.app_label not in APPS_WITH_THUMBNAILS:
        return

    spec_fields = []
    for name, field in model.__dict__.items():
        if isinstance(field, ImageSpecFileDescriptor):
            spec_fields.append(name)

    def on_commit():
        for spec_field in spec_fields:
            queue.enqueue('generate_thumbnails', {
                'app_label': model._meta.app_label,
                'model': model.__name__,
                'pk': instance.pk,
                'spec_field': spec_field,
            })

    transaction.on_commit(on_commit)


