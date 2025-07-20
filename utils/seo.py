from django.db import models


class SEOModelMixin(models.Model):
    seo_title = models.CharField('SEO Title', max_length=300, blank=True)
    seo_keywords = models.CharField('SEO Keywords', max_length=300, blank=True)
    seo_description = models.TextField('SEO Description', blank=True)

    class Meta:
        abstract = True
