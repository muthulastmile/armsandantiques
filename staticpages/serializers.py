from rest_framework import serializers

from utils.serializers import HTMLField
from .models import Page


class PageSerializer(serializers.ModelSerializer):
    content = HTMLField()

    class Meta:
        model = Page
        fields = ('title', 'slug', 'bg_image', 'content')
