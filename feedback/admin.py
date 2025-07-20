from django.contrib import admin

from .models import Message, Attachment


class AttachmentInline(admin.TabularInline):
    model = Attachment
    extra = 0

    def has_delete_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_add_permission(self, request, obj):
        return False



@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('email', 'name', 'topic', 'date_added', 'product')
    search_fields = ('email', 'name', 'product__uid')
    list_filter = ('topic',)
    inlines = [
        AttachmentInline,
    ]

    def get_readonly_fields(self, request, obj=None):
        return list(set(
            [field.name for field in self.opts.local_fields] +
            [field.name for field in self.opts.local_many_to_many]
        ))

    def has_add_permission(self, request):
        return False
