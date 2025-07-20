from django.db import models
from imagekit.models import ImageSpecField
from pilkit.processors import ResizeToFit, Anchor, ResizeToFill, Transpose

from utils.queries import unique_slug, last_inserted_id
from utils.uploads import UploadPath, ShardedUploadPath


class Album(models.Model):
    name = models.CharField(max_length=300)
    slug = models.SlugField(null=True, unique=True, max_length=300)
    description = models.TextField(blank=True)
    cover = models.FileField(upload_to=UploadPath('gallery'))
    position = models.SmallIntegerField(blank=True)

    cover_medium = ImageSpecField(
        source='cover',
        format='JPEG',
        options={'quality': 85},
        processors=[
            Transpose(), ResizeToFit(720, 720, upscale=False)
        ]
    )
    tw_image = ImageSpecField(
        source='cover',
        format='JPEG',
        options={'quality': 85},
        processors=[
            Transpose(), ResizeToFill(1024, 512, anchor=Anchor.TOP)
        ]
    )
    fb_image = ImageSpecField(
        source='cover',
        format='JPEG',
        options={'quality': 85},
        processors=[
            Transpose(), ResizeToFill(1200, 630, anchor=Anchor.TOP)
        ],
    )
    vk_image = ImageSpecField(
        source='cover',
        format='JPEG',
        options={'quality': 85},
        processors=[
            Transpose(), ResizeToFit(537, 240, anchor=Anchor.TOP)
        ],
    )

    class Meta:
        ordering = ('position',)
        verbose_name = 'museum of the world'
        verbose_name_plural = 'museums of the world'

    def save(self, *args, **kwargs):
        if self.position is None:
            self.position = last_inserted_id(Album, 'position') + 1
        self.slug = unique_slug(
            queryset=Album.objects.all(),
            source=self.name,
            pk=self.pk,
        )
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Photo(models.Model):
    album = models.ForeignKey(Album, related_name='photos', on_delete=models.CASCADE)
    image = models.FileField(
        upload_to=ShardedUploadPath('galleryphotos', pk_field='album.id')
    )
    image_large = ImageSpecField(
        source='image',
        format='JPEG',
        options={'quality': 85},
        processors=[
            Transpose(), ResizeToFit(2000, 2000, upscale=False)
        ],
    )
    position = models.SmallIntegerField(blank=True)

    class Meta:
        ordering = ('album', 'position')

    def save(self, *args, **kwargs):
        if self.position is None:
            self.position = last_inserted_id(
                queryset=Photo.objects.filter(album=self.album),
                id_field='position',
            ) + 1
        super().save(*args, **kwargs)
