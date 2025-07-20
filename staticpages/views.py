from rest_framework.generics import RetrieveAPIView

from .serializers import PageSerializer
from .models import Page


class PageView(RetrieveAPIView):
    serializer_class = PageSerializer
    queryset = Page.objects.all()
    lookup_url_kwarg = 'slug'
    lookup_field = 'slug'

