import random

from django.contrib.postgres.search import SearchVector
from django.db.models import Q, Case, When, IntegerField
from rest_framework import serializers

from utils.youtube import parse_video_id
from .models import (
    Product,
    ProductProperty,
    ProductImage,
    Region,
    ProductType,
    ProductStatus
)


class FilterSerializer(serializers.Serializer):
    def filter_queryset(self, queryset):
        for field, value in self.validated_data.items():
            if value is not None:
                filter_method = getattr(self, 'filter_' + field)
                queryset = filter_method(queryset, value)
        return queryset


class ProductFilterSerializer(FilterSerializer):
    SORT_BY_CHOICES = [(x, x) for x in ['rand', 'date_added', '-date_added']]
    region = serializers.CharField(required=False)
    type = serializers.CharField(required=False)
    search = serializers.CharField(required=False)
    sort_by = serializers.ChoiceField(choices=SORT_BY_CHOICES, required=False)
    exclude = serializers.IntegerField(required=False)

    def filter_region(self, queryset, value):
        return queryset.filter(region__slug=value)

    def filter_type(self, queryset, value):
        return queryset.filter(product_type__slug=value)

    def filter_search(self, queryset, value):
        return (
            queryset.annotate(
                search_priority=Case(
                    When(status=ProductStatus.ENABLED, then=1),
                    When(status=ProductStatus.PRICE_ON_REQUEST, then=2),
                    When(status=ProductStatus.SOLD, then=3),
                    output_field=IntegerField(),
                    default=100,
                )
            ).filter(
                Q(uid__iexact=value) |
                Q(name__icontains=value) |
                Q(description__icontains=value)
            ).order_by("search_priority")
        )

    def filter_sort_by(self, queryset, value):
        if value == 'rand':
            value = '?'
        return queryset.order_by(value)

    def filter_exclude(self, queryset, value):
        return queryset.exclude(id=value)


class RegionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Region
        fields = (
            'id',
            'slug',
            'name',
            'main_page_image',
            'seo_title',
            'seo_keywords',
            'seo_description',
            'h1_for_sale',
            'h1_sold',
        )


class ProductTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductType
        fields = (
            'id',
            'slug',
            'name',
            'display_on_main_page',
            'main_page_image',
            'seo_title',
            'seo_keywords',
            'seo_description',
            'h1_for_sale',
            'h1_sold',
        )


class PropertySerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductProperty
        fields = ('name', 'value')


class ProductImageSerializer(serializers.ModelSerializer):
    image_large = serializers.FileField(read_only=True)
    image_original = serializers.FileField(source='image', read_only=True)
    alt_text = serializers.CharField(read_only=True)

    class Meta:
        model = ProductImage
        fields = ('image_large', 'image_original', 'alt_text')


class ProductPriceMixin:
    def get_price(self, obj):
        hide_price_for = {
            ProductStatus.PRICE_ON_REQUEST,
            ProductStatus.NOT_FOR_SALE,
            ProductStatus.SOLD,
        }
        if obj.status in hide_price_for:
            return None
        return obj.price


class ProductDetailSerializer(ProductPriceMixin, serializers.ModelSerializer):
    price = serializers.SerializerMethodField()
    images = ProductImageSerializer(many=True)
    properties = PropertySerializer(many=True)
    region = serializers.SerializerMethodField()
    product_type = serializers.SerializerMethodField()
    video_embed_url = serializers.SerializerMethodField()

    image_original = serializers.FileField(source='image')
    image_medium = serializers.FileField(read_only=True)
    image_large = serializers.FileField(read_only=True)
    image_alt_text = serializers.CharField(read_only=True)
    hero_image_original = serializers.FileField(source='hero_image')
    hero_image_medium = serializers.FileField(read_only=True)
    hero_image_large = serializers.FileField(read_only=True)
    tw_image = serializers.FileField(read_only=True)
    fb_image = serializers.FileField(read_only=True)
    vk_image = serializers.FileField(read_only=True)

    class Meta:
        model = Product
        exclude = ('video_url', 'image', 'date_edited')

    def get_region(self, obj):
        if obj.region:
            return obj.region.slug

    def get_product_type(self, obj):
        if obj.product_type:
            return obj.product_type.slug

    def get_video_embed_url(self, obj):
        if not obj.video_url:
            return None
        video_id = parse_video_id(obj.video_url)
        return 'https://www.youtube.com/embed/' + video_id


class ProductSerializer(ProductPriceMixin, serializers.ModelSerializer):
    price = serializers.SerializerMethodField()
    image_original = serializers.FileField(source='image')
    image_medium = serializers.FileField(read_only=True)
    image_large = serializers.FileField(read_only=True)
    image_alt_text = serializers.CharField(read_only=True)
    hero_image_original = serializers.FileField(source='hero_image')
    hero_image_medium = serializers.FileField(read_only=True)
    hero_image_large = serializers.FileField(read_only=True)
    region = serializers.SerializerMethodField()
    product_type = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = (
            'id',
            'uid',
            'slug',
            'name',
            'image_original',
            'image_medium',
            'image_large',
            'image_alt_text',
            'hero_image_original',
            'hero_image_medium',
            'hero_image_large',
            'status',
            'price',
            'featured_in_region',
            'featured_in_type',
            'product_type',
            'region',
            'date_added',
        )

    def get_region(self, obj):
        if obj.region:
            return obj.region.slug

    def get_product_type(self, obj):
        if obj.product_type:
            return obj.product_type.slug


class RegionWithProductSerializer(serializers.ModelSerializer):
    product = serializers.SerializerMethodField()

    class Meta:
        model = Region
        fields = ('id', 'name', 'slug', 'main_page_image', 'product')

    def get_product(self, obj):
        if not obj.products:
            return None
        serializer = ProductSerializer()
        serializer.bind('product', parent=self)
        return serializer.to_representation(obj.products[0])


class ProductTypeWithProductsSerializer(serializers.ModelSerializer):
    products = serializers.SerializerMethodField()

    class Meta:
        model = ProductType
        fields = (
            'id',
            'name',
            'slug',
            'display_on_main_page',
            'main_page_image',
            'products',
        )

    def get_products(self, obj):
        serializer = ProductSerializer(many=True)
        serializer.bind('products', parent=self)
        random.shuffle(obj.products)
        return serializer.to_representation(obj.products[:3])
