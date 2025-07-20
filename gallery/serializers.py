import markdown
from rest_framework import serializers

from utils.serializers import MarkdownField
from .models import Album, Photo


class PhotoSerializer(serializers.ModelSerializer):
    image_large = serializers.FileField(read_only=True)

    class Meta:
        model = Photo
        fields = ('id', 'image_large',)


class AlbumSerializer(serializers.ModelSerializer):
    number_of_photos = serializers.IntegerField()
    cover_medium = serializers.FileField(read_only=True)

    class Meta:
        model = Album
        fields = ('id', 'name', 'slug', 'cover_medium', 'number_of_photos')


class AlbumDetailSerializer(serializers.ModelSerializer):
    photos = PhotoSerializer(source='_photos', many=True, read_only=True)

    cover_medium = serializers.FileField(read_only=True)
    tw_image = serializers.FileField(read_only=True)
    fb_image = serializers.FileField(read_only=True)
    vk_image = serializers.FileField(read_only=True)

    class Meta:
        model = Album
        fields = ('id', 'name', 'slug', 'description', 'photos',
                  'cover_medium', 'fb_image', 'tw_image', 'vk_image')
