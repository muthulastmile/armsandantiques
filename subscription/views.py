from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status

from arms.task_queue import queue
from .serializers import SubscribeSerializer


class SubscribeView(APIView):
    def post(self, request):
        serializer = SubscribeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        queue.enqueue('add_subscriber', {
            'email': serializer.validated_data['email'],
        })
        return Response(status=status.HTTP_201_CREATED)
