from django.contrib import admin
from django.conf import settings
from django import forms
from django_summernote.widgets import SummernoteWidget

from admin_overrides.filters import RelatedDropdownFilter, ChoicesDropdownFilter
from utils.admin import admin_field, admin_image
from .models import (
    Product,
    ProductType,
    Region,
    ProductProperty,
    ProductImage,
    ProductStatus,
)

PROPERTY_NAMES = [
    'Period',
    'Culture',
    'Materials',
    'Overall length',
    'Blade',
    'Handle',
    'Width',
    'Weight',
    'Diameter',
    'Bore',
]


@admin.register(Region)
class RegionAdmin(admin.ModelAdmin):
    readonly_fields = ('slug', 'main_page_image_preview')
    fieldsets = [
        (None, {
            'fields': (
                'name',
                'slug',
                'position',
            ),
        }),
        ('Map image', {
            'fields': (
                'main_page_image_preview',
                'main_page_image',
            ),
        }),
        ('SEO', {
            'fields': (
                'seo_title',
                'seo_keywords',
                'seo_description',
                'h1_for_sale',
                'h1_sold',
            ),
        }),
    ]

    @admin_field('Map Image')
    def main_page_image_preview(self, obj):
        return admin_image(obj.main_page_image)


@admin.register(ProductType)
class ProductTypeAdmin(admin.ModelAdmin):
    readonly_fields = (
        'slug',
        'main_page_image_preview',
    )
    fieldsets = [
        (None, {
            'fields': (
                'name',
                'slug',
                'position',
                'display_on_main_page',
            )
        }),
        ('Main page image', {
            'fields': (
                'main_page_image_preview',
                'main_page_image',
            ),
        }),
        ('SEO', {
            'fields': (
                'seo_title',
                'seo_keywords',
                'seo_description',
                'h1_for_sale',
                'h1_sold',
            ),
        }),
    ]

    @admin_field('Preview')
    def main_page_image_preview(self, obj):
        return admin_image(obj.main_page_image)


class ProductAdminForm(forms.ModelForm):
    name = forms.CharField(widget=forms.TextInput(attrs={
        'style': 'width: 500px;',
    }))

    images_batch = forms.FileField(
        widget=forms.FileInput(attrs={
            'accept': 'accept="image/png, image/jpeg"',
            'multiple': True,
        }),
        required=False,
        label='Images',
        help_text='Choose multiple files, after save they will appear at the images section bellow.',
    )

    class Meta:
        model = Product
        fields = '__all__'
        widgets = {'description': SummernoteWidget()}

    def clean(self):
        self._clean_price(self.cleaned_data)
        return self.cleaned_data

    def _clean_price(self, cleaned_data):
        statuses_without_price = {
            ProductStatus.DISABLED,
            ProductStatus.SOLD,
        }
        if cleaned_data['status'] not in statuses_without_price:
            if not cleaned_data.get('price'):
                self.add_error('price', "This field is required for given status.")
        return cleaned_data


class ProductPropertyFormInlineSet(forms.BaseInlineFormSet):
    model = ProductProperty

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.initial = [{'name': n} for n in PROPERTY_NAMES]


class ProductPropertyInline(admin.TabularInline):
    formset = ProductPropertyFormInlineSet
    model = ProductProperty
    extra = len(PROPERTY_NAMES)
    max_num = len(PROPERTY_NAMES)


class ProductImageInline(admin.TabularInline):
    fields = ('image_preview', 'image', 'alt_text', 'position')
    readonly_fields = ('image_preview', 'alt_text')
    model = ProductImage
    extra = 0

    @admin_field('Preview')
    def image_preview(self, obj):
        return admin_image(obj.image_large)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'uid',
        'name',
        'image_preview',
        'region',
        'product_type',
        'formatted_price',
        'status',
    )
    list_display_links = ('uid', 'image_preview')
    list_filter = (
        ('region', RelatedDropdownFilter),
        ('product_type', RelatedDropdownFilter),
        ('status', ChoicesDropdownFilter),
        'featured_in_region',
        'featured_in_type',
    )
    search_fields = ('name', 'uid')
    form = ProductAdminForm
    readonly_fields = (
        'uid',
        'slug',
        'date_edited',
        'urls_for_ebay',
        'image_alt_text',
        'image_preview',
        'hero_image_preview',
    )
    fieldsets = [
        (None, {
            'fields': (
                'name',
                'uid',
                'slug',
                'product_type',
                'region',
                'status',
                'price',
                'featured_in_region',
                'featured_in_type',
                'video_url',
                'urls_for_ebay',
            ),
        }),
        ('Product image', {
            'fields': (
                'image_alt_text',
                'image_preview',
                'image',
            ),
        }),
        ('Hero image', {
            'fields': (
                'hero_image_preview',
                'hero_image',
            ),
        }),
        ('Description', {
            'fields': ('description',),
        }),
        ('Dates', {
            'fields': ('date_added', 'date_edited'),
        }),
        ('SEO', {
            'fields': (
                'seo_title',
                'seo_keywords',
                'seo_description',
            ),
        }),
        ('Batch upload', {
            'fields': ('images_batch',),
        }),
    ]
    inlines = [
        ProductImageInline,
        ProductPropertyInline,
    ]

    class Media:
        css = {'all': ('admin/product-change.css',)}

    def get_queryset(self, request):
        return Product.objects.all().select_related('region', 'product_type')

    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)
        images = request.FILES.getlist('images_batch')
        for image in images:
            form.instance.images.create(image=image)

    @admin_field('Product image preview')
    def image_preview(self, obj):
        return admin_image(obj.image_medium)

    @admin_field('Hero image preview')
    def hero_image_preview(self, obj):
        return admin_image(obj.hero_image_medium)

    @admin_field('Price', order_by='price')
    def formatted_price(self, obj):
        if not obj.price:
            return '-'
        return '$' + str(obj.price)

    @admin_field('URLs for Ebay')
    def urls_for_ebay(self, obj):
        urls = []
        for image in obj.images.all():
            full_url = settings.BASE_URL + image.image.url
            urls.append(f'<img src="{full_url}" alt="">')
        return '\n'.join(urls)
