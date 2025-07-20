from collections import OrderedDict

from django.shortcuts import redirect
from django.utils.safestring import mark_safe


class CSS(OrderedDict):
    def compile(self):
        ret = ''
        for key, value in self.items():
            if ret != '':
                ret += ' '
            ret += f'{key}: {value};'
        return ret


def admin_field(short_description, order_by=None):
    def decorator(func):
        func.short_description = short_description
        func.admin_order_field = order_by
        return func
    return decorator


def admin_image(image, width=200, height=150):
    css = CSS([
        ('width', str(width) + 'px'),
        ('height', str(height) + 'px'),
        ('line-height', str(height) + 'px'),
        ('border', '1px solid #CCCCCC'),
        ('border-radius', '4px'),
        ('text-align', 'center'),
        ('font-weight', 'normal'),
        ('color', '#666666'),
    ])
    if not image:
        return mark_safe(f'<div style="{css.compile()}">No Image</div>')

    css['background'] = f'center no-repeat url({image.url})'
    css['background-size'] = 'contain'
    return mark_safe(f'<div style="{css.compile()}"></div>')


class SingletonModelAdminMixin:
    def changelist_view(self, request, *args, **kwargs):
        app_label, model_name = (
            self.model._meta.app_label,
            self.model._meta.model_name,
        )
        try:
            singleton = self.get_queryset(request).get()
        except self.model.MultipleObjectsReturned:
            return super().changelist_view(request, *args, **kwargs)
        except self.model.DoesNotExist:
            return redirect(f"admin:{app_label}_{model_name}_add")
        return redirect(f"admin:{app_label}_{model_name}_change", singleton.id)
