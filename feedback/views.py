from rest_framework.generics import CreateAPIView
from rest_framework.parsers import MultiPartParser
from django.db import transaction

from arms.task_queue import queue
from utils.request import get_client_ip
from .serializers import (
    MessageCreateSerializer,
    UploadSerializer,
)


class FileUploadView(CreateAPIView):
    serializer_class = UploadSerializer
    parser_classes = (MultiPartParser,)


class CreateMessageView(CreateAPIView):
    serializer_class = MessageCreateSerializer

    def perform_create(self, serializer):
        client_ip = get_client_ip(self.request)
        message = serializer.save(client_ip=client_ip)
        transaction.on_commit(lambda: self.post_commit(message))

    def post_commit(self, message):
        queue.enqueue('notify_about_new_message', {'message_id': message.id})
        queue.enqueue('add_subscriber', {'email': message.email})
