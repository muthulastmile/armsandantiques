from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone
from django.utils.text import slugify

from imagekit.models import ImageSpecField
from pilkit.processors import (
    ResizeToFit, MakeOpaque, ResizeCanvas, Anchor, Transpose
)

from utils.postgres import nextval
from utils.queries import unique_slug, last_inserted_id
from utils.uploads import UploadPath, ShardedUploadPath
from utils.seo import SEOModelMixin


class Region(SEOModelMixin, models.Model):
    name = models.CharField(max_length=300)
    slug = models.SlugField(max_length=300, null=True, unique=True)
    position = models.SmallIntegerField(blank=True)
    main_page_image = models.FileField(
        upload_to=UploadPath('regions'),
        verbose_name='map image',
        help_text='PNG file only.',
    )
    h1_for_sale = models.CharField(max_length=300, verbose_name='H1 for sale', blank=True)
    h1_sold = models.CharField(max_length=300, verbose_name='H1 sold', blank=True)

    class Meta:
        ordering = ('position',)

    def __str__(self):
        return self.name

    def clean(self):
        if self.main_page_image and not self.main_page_image.name.lower().endswith('.png'):
            raise ValidationError({'main_page_image': 'Must be a PNG file.'})

    def save(self, *args, **kwargs):
        self.slug = unique_slug(Region, source=self.name, pk=self.pk)
        if self.position is None:
            self.position = last_inserted_id(Region, 'position') + 1
        super().save(*args, **kwargs)


class ProductType(SEOModelMixin, models.Model):
    MAIN_PAGE_CHOICES = [
        ('with_products', 'With products'),
        ('without_products', 'Without products'),
    ]
    name = models.CharField(max_length=300)
    slug = models.SlugField(max_length=300, null=True, unique=True)
    position = models.SmallIntegerField(blank=True)
    main_page_image = models.FileField(upload_to=UploadPath('product-types'), blank=True, null=True)
    display_on_main_page = models.CharField(max_length=30, choices=MAIN_PAGE_CHOICES, blank=True, null=True)
    h1_for_sale = models.CharField(max_length=300, verbose_name='H1 for sale', blank=True)
    h1_sold = models.CharField(max_length=300, verbose_name='H1 sold', blank=True)

    class Meta:
        ordering = ('position',)

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        self.slug = unique_slug(ProductType, source=self.name, pk=self.pk)
        if self.position is None:
            self.position = last_inserted_id(ProductType, 'position') + 1
        super().save(*args, **kwargs)


class ProductStatus:
    ENABLED = 'enabled'
    ON_HOLD = 'on_hold'
    SOLD = 'sold'
    NOT_FOR_SALE = 'not_for_sale'
    PRICE_ON_REQUEST = 'price_on_request'
    DISABLED = 'disabled'

    choices = [
        (ENABLED, 'Enabled'),
        (ON_HOLD, 'On hold'),
        (SOLD, 'Sold'),
        (NOT_FOR_SALE, 'Not for sale'),
        (PRICE_ON_REQUEST, 'Price on request'),
        (DISABLED, 'Disabled'),
    ]


class Product(SEOModelMixin, models.Model):
    uid = models.CharField(max_length=40, unique=True, verbose_name='product ID')
    name = models.CharField(max_length=300, verbose_name='product name')
    slug = models.SlugField(max_length=300, null=True)
    product_type = models.ForeignKey(ProductType, null=True, on_delete=models.SET_NULL, verbose_name='type')
    region = models.ForeignKey(Region, null=True, on_delete=models.SET_NULL)
    status = models.CharField(max_length=50, choices=ProductStatus.choices)
    image = models.FileField(upload_to=ShardedUploadPath('products'), blank=True, null=True,
                             help_text='PNG with transparent background or JPEG with black background.')
    hero_image = models.FileField(upload_to=ShardedUploadPath('products'), blank=True, null=True,
                                  help_text='PNG with transparent background or JPEG with black background.')
    video_url = models.URLField(blank=True, verbose_name='video URL', help_text='Link to YouTube video.')
    price = models.PositiveIntegerField(blank=True, null=True)
    featured_in_region = models.BooleanField(default=False)
    featured_in_type = models.BooleanField(default=False)
    description = models.TextField(blank=True)
    date_added = models.DateTimeField(default=timezone.now)
    date_edited = models.DateTimeField(auto_now=True)
    is_imported = models.BooleanField(default=False)

    image_medium = ImageSpecField(
        source='image',
        format='JPEG',
        options={'quality': 85},
        processors=[
            Transpose(),
            ResizeToFit(840, 840, upscale=False),
            MakeOpaque(background_color=(0, 0, 0)),
        ],
    )
    image_large = ImageSpecField(
        source='image',
        format='JPEG',
        options={'quality': 85},
        processors=[
            Transpose(),
            ResizeToFit(1200, 1200, upscale=False),
            MakeOpaque(background_color=(0, 0, 0)),
        ],
    )
    hero_image_medium = ImageSpecField(
        source='hero_image',
        format='JPEG',
        options={'quality': 85},
        processors=[
            Transpose(),
            ResizeToFit(840, 840, upscale=False),
            MakeOpaque(background_color=(0, 0, 0)),
        ],
    )
    hero_image_large = ImageSpecField(
        source='hero_image',
        format='JPEG',
        options={'quality': 85},
        processors=[
            Transpose(),
            ResizeToFit(1200, 1200, upscale=False),
            MakeOpaque(background_color=(0, 0, 0)),
        ],
    )
    tw_image = ImageSpecField(
        source='image',
        format='JPEG',
        options={'quality': 85},
        processors=[
            Transpose(),
            ResizeToFit(512, 512),
            MakeOpaque(background_color=(0, 0, 0)),
            ResizeCanvas(1024, 512, color=(0, 0, 0), anchor=Anchor.CENTER),
        ],
    )
    fb_image = ImageSpecField(
        source='image',
        format='JPEG',
        options={'quality': 85},
        processors=[
            Transpose(),
            ResizeToFit(630, 630),
            MakeOpaque(background_color=(0, 0, 0)),
            ResizeCanvas(1200, 630, color=(0, 0, 0), anchor=Anchor.CENTER),
        ],
    )
    vk_image = ImageSpecField(
        source='image',
        format='JPEG',
        options={'quality': 85},
        processors=[
            Transpose(),
            ResizeToFit(240, 240),
            MakeOpaque(background_color=(0, 0, 0)),
            ResizeCanvas(537, 240, color=(0, 0, 0), anchor=Anchor.CENTER),
        ],
    )

    class Meta:
        ordering = ('-date_added', 'id')

    def __str__(self):
        return self.name

    def _generate_uid(self):
        product_type = self.product_type.name[0] if self.product_type and self.product_type.name else ''
        region = self.region.name[0] if self.region and self.region.name else ''
        return region + product_type + str(self.id)

    def clean(self):
        if self.video_url and 'youtube' not in self.video_url:
            raise ValidationError({'video_url': 'URL should be a YouTube link.'})

    @property
    def image_alt_text(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.id:
            # ShardedUploadPath requires id to be set before saving
            self.id = nextval('catalog_product_id_seq')
        if not self.is_imported or not self.uid:
            self.uid = self._generate_uid()
        if not self.is_imported or not self.slug:
            self.slug = slugify(f'{self.name}-{self.uid}')
        super().save(*args, **kwargs)


class ProductImage(models.Model):
    product = models.ForeignKey(Product, related_name='images', on_delete=models.CASCADE)
    image = models.FileField(upload_to=ShardedUploadPath('productimages'))
    position = models.SmallIntegerField(blank=True)

    image_large = ImageSpecField(
        source='image',
        format='JPEG',
        options={'quality': 85},
        processors=[Transpose(), ResizeToFit(1200, 1200, upscale=False)],
    )

    class Meta:
        ordering = ('position',)

    def save(self, *args, **kwargs):
        if not self.id:
            # ShardedUploadPath requires id to be set before saving
            self.id = nextval('catalog_productimage_id_seq')
        if self.position is None:
            self.position = last_inserted_id(
                queryset=ProductImage.objects.filter(product=self.product),
                id_field='position',
            ) + 1
        super().save(*args, **kwargs)

    @property
    def alt_text(self):
        return self.product.name


class ProductProperty(models.Model):
    product = models.ForeignKey(Product, related_name='properties', on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    value = models.CharField(max_length=300)

    class Meta:
        verbose_name = 'property'
        verbose_name_plural = 'properties'
