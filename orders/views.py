from rest_framework.generics import ListAPIView, CreateAPIView

from arms.task_queue import queue
from .models import Country, State
from .serializers import (
    CountrySerializer,
    StateSerializer,
    OrderCreateSerializer,
)


class CountryListView(ListAPIView):
    serializer_class = CountrySerializer
    queryset = Country.objects.all()


class StateListView(ListAPIView):
    serializer_class = StateSerializer

    def get_queryset(self):
        country_id = self.kwargs['country_id']
        return State.objects.filter(country_id=country_id)


class OrderCreateView(CreateAPIView):
    serializer_class = OrderCreateSerializer

    def perform_create(self, serializer):
        order = serializer.save()
        queue.enqueue('add_subscriber', {
            'email': order.email,
            'first_name': order.first_name,
            'last_name': order.last_name,
        })
