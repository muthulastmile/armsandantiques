from django.contrib.admin import filters


class ChoicesDropdownFilter(filters.ChoicesFieldListFilter):
    template = 'admin/dropdown_filter.html'


class RelatedDropdownFilter(filters.RelatedFieldListFilter):
    template = 'admin/dropdown_filter.html'
