from django.contrib import admin

from utils.admin import admin_field, SingletonModelAdminMixin
from .models import AppConfig


@admin.register(AppConfig)
class AppConfigAdmin(SingletonModelAdminMixin, admin.ModelAdmin):
    list_display = ('edit_link',)
    list_display_links = ('edit_link',)

    @admin_field('Edit')
    def edit_link(self, obj):
        return 'Edit application config'

    def has_add_permission(self, request):
        return AppConfig.objects.count() < 1

    def has_delete_permission(self, request, obj=None):
        return AppConfig.objects.count() > 1
