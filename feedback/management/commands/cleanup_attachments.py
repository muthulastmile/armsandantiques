from datetime import timedelta

from django.db import transaction
from django.utils import timezone
from django.core.management import BaseCommand

from feedback.models import Attachment


class Command(BaseCommand):
    @transaction.atomic
    def handle(self, *args, **options):
        timepoint = timezone.now() - timedelta(hours=3)
        queryset = Attachment.objects.filter(message=None, date_added__lt=timepoint)
        objects_number = queryset.count()

        for attachment in queryset:
            attachment.file.delete()
            attachment.delete()

        self.stdout.write(f'{objects_number} unused attachments has been deleted')
