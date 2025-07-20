from django.db import models

from utils.uploads import UploadPath


class BlockType:
    TEXT = 'text'
    IMAGE = 'image'
    YOUTUBE_VIDEO = 'youtube_video'

    choices = [
        (TEXT, 'Text'),
        (IMAGE, 'Image'),
        (YOUTUBE_VIDEO, 'YouTube video'),
    ]

    fields = {
        TEXT: ('text', 'markdown'),
        IMAGE: ('image',),
        YOUTUBE_VIDEO: ('url',),
    }


class AbstractBlock(models.Model):
    block_type = models.CharField(max_length=30, choices=BlockType.choices)
    image = models.FileField(upload_to=UploadPath('textblocks'), blank=True, null=True)
    url = models.URLField(blank=True)
    text = models.TextField(blank=True)
    markdown = models.BooleanField(default=True)
    position = models.SmallIntegerField(blank=True, null=True)
    FK_FIELD = None

    class Meta:
        ordering = ('position',)
        abstract = True

    def get_last_position(self):
        cls = type(self)
        obj = getattr(self, cls.FK_FIELD)
        qs = cls.objects.filter(**{cls.FK_FIELD: obj})\
            .aggregate(max_position=models.Max('position'))
        return qs['max_position'] or 0

    def save(self, *args, **kwargs):
        if self.position is None:
            self.position = self.get_last_position() + 1
        super().save(*args, **kwargs)
