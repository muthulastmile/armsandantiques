from django.db import models
from django.utils.text import slugify
from django.db.models.base import ModelBase


def unique_slug(queryset, source, pk, slug_field='slug'):
    slug_base = slugify(source)
    slug = slug_base
    index = 1
    if isinstance(queryset, ModelBase):
        queryset = queryset.objects.all()
    while True:
        if not queryset.filter(**{slug_field: slug}).exclude(pk=pk).exists():
            return slug
        slug = f'{slug_base}-{index}'
        index += 1


def last_inserted_id(queryset, id_field, default=0):
    if isinstance(queryset, ModelBase):
        queryset = queryset.objects.all()
    return queryset.aggregate(
        _last_id=models.Max(id_field),
    )['_last_id'] or default
