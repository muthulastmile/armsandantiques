from django.contrib import admin
from django import forms
from django_summernote.widgets import SummernoteWidget

from utils.admin import admin_image
from .models import Page


class PageAdminForm(forms.ModelForm):
    content = forms.CharField(widget=SummernoteWidget(), required=False)

    class Meta:
        model = Page
        fields = '__all__'


@admin.register(Page)
class PageAdmin(admin.ModelAdmin):
    form = PageAdminForm
    list_display = ('title', 'slug')
    readonly_fields = ('date_added', 'date_edited', 'bg_image_preview')
    fieldsets = [
        (None, {'fields': ('title', 'slug', 'content')}),
        ('Background image', {'fields': ('bg_image_preview', 'bg_image')}),
        ('Timestamps', {'fields': ('date_added', 'date_edited')}),
    ]

    def bg_image_preview(self, obj):
        return admin_image(obj.bg_image)
