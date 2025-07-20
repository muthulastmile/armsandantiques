from django.db import models

from utils.uploads import UploadPath


class Page(models.Model):
    title = models.CharField(max_length=100)
    slug = models.CharField(max_length=20)
    bg_image = models.FileField(upload_to=UploadPath('pages'), blank=True, null=True)
    content = models.TextField(blank=True)
    date_added = models.DateTimeField(auto_now_add=True)
    date_edited = models.DateTimeField(auto_now=True)
