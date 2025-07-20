from django.db.models import Count
from django.shortcuts import get_object_or_404
from rest_framework.generics import ListAPIView, RetrieveAPIView

from utils.request import ParameterParser
from utils.pagination import LimitOffsetHeaderPagination
from .serializers import AlbumSerializer, AlbumDetailSerializer
from .models import Album, Photo


class AlbumListView(ListAPIView):
    pagination_class = LimitOffsetHeaderPagination
    serializer_class = AlbumSerializer

    def get_queryset(self):
        queryset = Album.objects.all()
        params = ParameterParser(self.request.query_params)

        similar_to = params.get_int('similar_to', default=None)
        if similar_to is not None:
            queryset = queryset.exclude(id=similar_to).order_by('?')

        return (
            Album.objects
            .annotate(number_of_photos=Count('photos'))
            .filter(id__in=queryset.values_list('id', flat=True))
        )


class AlbumDetailView(RetrieveAPIView):
    pagination_class = LimitOffsetHeaderPagination
    serializer_class = AlbumDetailSerializer

    def get_object(self):
        album_slug = self.kwargs['slug']
        return get_object_or_404(Album, slug=album_slug)

    def get_photos_queryset(self):
        return Photo.objects.filter(album__slug=self.kwargs['slug'])

    def retrieve(self, request, *args, **kwargs):
        photos_qs = self.paginate_queryset(self.get_photos_queryset())
        instance = self.get_object()
        instance._photos = photos_qs
        serializer = self.get_serializer(instance)
        return self.get_paginated_response(serializer.data)
