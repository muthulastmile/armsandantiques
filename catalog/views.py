from django.db.models import Prefetch, OuterRef, Subquery, Exists
from rest_framework.generics import ListAPIView, RetrieveAPIView

from .serializers import (
    RegionSerializer,
    ProductTypeSerializer,
    ProductSerializer,
    ProductFilterSerializer,
    ProductDetailSerializer,
    RegionWithProductSerializer,
    ProductTypeWithProductsSerializer,
)
from .models import Product, ProductType, Region, ProductStatus
from utils.pagination import LimitOffsetHeaderPagination


class RegionListView(ListAPIView):
    serializer_class = RegionSerializer

    @property
    def catalog_type(self):
        return self.request.query_params.get('catalog_type')

    def get_queryset(self):
        product_qs = Product.objects\
            .filter(region_id=OuterRef('id'))\
            .exclude(status=ProductStatus.DISABLED)

        if self.catalog_type == 'for_sale':
            product_qs = product_qs.exclude(status=ProductStatus.SOLD)
        elif self.catalog_type == 'sold':
            product_qs = product_qs.filter(status=ProductStatus.SOLD)

        return Region.objects.annotate(
            has_products=Exists(product_qs.values_list('id')),
        ).filter(has_products=True)


class RegionWithProductList(RegionListView):
    serializer_class = RegionWithProductSerializer

    def get_queryset(self):
        products_qs = Product.objects.filter(
            id__in=Subquery(
                Product.objects.filter(featured_in_region=True)
                .exclude(status=ProductStatus.DISABLED)
                .order_by('region_id', '?').distinct('region_id')
                .values_list('id', flat=True)
            ),
        )

        if self.catalog_type == 'for_sale':
            products_qs = products_qs.exclude(status=ProductStatus.SOLD)
        elif self.catalog_type == 'sold':
            products_qs = products_qs.filter(status=ProductStatus.SOLD)

        return super().get_queryset().prefetch_related(
            Prefetch('product_set', queryset=products_qs, to_attr='products'),
        )


class ProductTypeListView(ListAPIView):
    serializer_class = ProductTypeSerializer

    @property
    def catalog_type(self):
        return self.request.query_params.get('catalog_type')

    def get_queryset(self):
        product_qs = Product.objects\
            .filter(product_type_id=OuterRef('id'))\
            .exclude(status=ProductStatus.DISABLED)

        if self.catalog_type == 'for_sale':
            product_qs = product_qs.exclude(status=ProductStatus.SOLD)
        elif self.catalog_type == 'sold':
            product_qs = product_qs.filter(status=ProductStatus.SOLD)

        return ProductType.objects.annotate(
            has_porducts=Exists(product_qs.values_list('id')),
        ).filter(has_porducts=True)


class ProductTypeWithProductsListView(ProductTypeListView):
    serializer_class = ProductTypeWithProductsSerializer

    def get_queryset(self):
        products_qs = Product.objects.filter(id__in=Subquery(
            Product.objects.filter(featured_in_type=True)
            .exclude(status=ProductStatus.DISABLED)
            .order_by('?').values_list('id', flat=True)
        ))

        if self.catalog_type == 'for_sale':
            products_qs = products_qs.exclude(status=ProductStatus.SOLD)
        elif self.catalog_type == 'sold':
            products_qs = products_qs.filter(status=ProductStatus.SOLD)

        return super().get_queryset().prefetch_related(
            Prefetch('product_set', queryset=products_qs, to_attr='products'),
        )


class ProductListView(ListAPIView):
    serializer_class = ProductSerializer
    pagination_class = LimitOffsetHeaderPagination

    def get_queryset(self):
        return (
            Product.objects
            .select_related('product_type', 'region')
            .exclude(status=ProductStatus.DISABLED)
        )

    def filter_queryset(self, queryset):
        serializer = ProductFilterSerializer(data=self.request.query_params)
        serializer.is_valid(raise_exception=True)
        queryset = serializer.filter_queryset(queryset)
        return queryset


class ProductForSaleListView(ProductListView):
    def get_queryset(self):
        return super().get_queryset().exclude(status=ProductStatus.SOLD)


class ProductSoldListView(ProductListView):
    def get_queryset(self):
        return super().get_queryset().filter(status=ProductStatus.SOLD)


class ProductDetailView(RetrieveAPIView):
    serializer_class = ProductDetailSerializer
    lookup_url_kwarg = 'slug'
    lookup_field = 'slug'

    def get_queryset(self):
        return Product.objects.all()
