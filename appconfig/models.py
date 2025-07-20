from django.db import models


class AppConfig(models.Model):
    gallery_enabled = models.BooleanField(
        default=True, verbose_name='Display Museums of the World'
    )
    gallery_section_name = models.CharField(
        max_length=300, blank=True, verbose_name='Museums of the World section name'
    )

    class Meta:
        verbose_name = 'site settings'
        verbose_name_plural = 'site settings'
