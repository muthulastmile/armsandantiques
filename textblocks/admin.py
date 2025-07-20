import json

from django.contrib import admin
from django import forms
from django.utils.safestring import mark_safe
from django_summernote.widgets import SummernoteWidget

from .models import BlockType


class BlockTypeSelect(forms.Select):
    template_name = 'textblocks/admin/select.html'
    option_template_name = 'textblocks/admin/select_option.html'

    class Media:
        js = ('textblocks/select.js',)

    def get_context(self, name, value, attrs):
        context = super().get_context(name, value, attrs)
        all_fields = set(sum((v for v in BlockType.fields.values()), tuple()))
        context['widget']['json_all_fields'] = mark_safe(json.dumps(list(all_fields)))
        return context

    def create_option(self, name, value, *args, **kwargs):
        option = super().create_option(name, value, *args, **kwargs)
        fields = BlockType.fields.get(value)
        if fields is not None:
            option['json_fields'] = mark_safe(json.dumps(fields))
        return option


def get_block_inline(model):
    _model = model

    class BlockAdminForm(forms.ModelForm):
        block_type = forms.ChoiceField(choices=BlockType.choices, widget=BlockTypeSelect)
        text = forms.CharField(widget=SummernoteWidget())

        class Meta:
            model = _model
            fields = '__all__'

        def clean(self):
            super().clean()
            self._clean_block_fields()

        def _clean_block_fields(self):
            block_type = self.cleaned_data['block_type']
            required_fields = BlockType.fields[block_type]
            for field in required_fields:
                if not self.cleaned_data.get(field):
                    self.add_error(field, 'This field is required.')

    class BlockInline(admin.StackedInline):
        form = BlockAdminForm
        model = _model
        extra = 0

    return BlockInline
