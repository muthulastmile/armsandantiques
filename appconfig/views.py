from rest_framework.response import Response
from rest_framework.views import APIView
from django.conf import settings

from .models import AppConfig
from .serializers import AppConfigSerializer


class AppConfigView(APIView):
    def get(self, request):
        res = {}
        app_config = AppConfig.objects.first()
        if app_config:
            serializer = AppConfigSerializer(app_config)
            res.update(serializer.data)

        res['paypal_api_mode'] = settings.PAYPAL_API_MODE
        return Response(res)
