from django.contrib import admin
from django import forms

from django_summernote.widgets import SummernoteWidget
from utils.admin import admin_image
from .models import Album, Photo


class PhotoInline(admin.TabularInline):
    fields = ('preview', 'image', 'position')
    readonly_fields = ('preview',)
    model = Photo
    extra = 1

    def preview(self, obj):
        return admin_image(obj.image_large)


class AlbumAdminForm(forms.ModelForm):
    name = forms.CharField(widget=forms.TextInput(attrs={
        'style': 'width: 500px;',
    }))
    photos_batch = forms.FileField(
        widget=forms.FileInput(attrs={
            'accept': 'accept="image/png, image/jpeg"',
            'multiple': True,
        }),
        required=False,
        label='Photos',
        help_text='Choose multiple files, after save they will appear at the photos section bellow.',
    )

    class Meta:
        model = Album
        fields = '__all__'
        widgets = {'description': SummernoteWidget()}


@admin.register(Album)
class AlbumAdmin(admin.ModelAdmin):
    list_display = ('name', 'photos_number')
    readonly_fields = ('slug', 'cover_preview')
    form = AlbumAdminForm
    inlines = [PhotoInline]
    fieldsets = [
        (None, {
            'fields': ('name', 'slug', 'description', 'position')
        }),
        ('Cover', {
            'fields': (
                'cover_preview',
                'cover',
            ),
        }),
        ('Batch upload', {
            'fields': ('photos_batch',),
        }),
    ]

    def cover_preview(self, obj):
        return admin_image(obj.cover_medium)

    def photos_number(self, obj):
        return obj.photos.count()

    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)
        photos_batch = request.FILES.getlist('photos_batch')
        for photo in photos_batch:
            form.instance.photos.create(image=photo)

