import json
import html
import csv
import os

from imagekit.specs import ImageSpec
from django.core.files.base import File
from django.core.management import BaseCommand
from django.db import connection, transaction
from django.utils.text import slugify
from django.conf import settings
from html2text import html2text

from catalog.models import Product, Region, ProductType, ProductStatus, ProductImage

STATUS_MAP = {
    'Disabled': ProductStatus.DISABLED,
    'Not For Sale': ProductStatus.NOT_FOR_SALE,
    'Price On Request': ProductStatus.PRICE_ON_REQUEST,
    'Enabled': ProductStatus.ENABLED,
    'Sold': ProductStatus.SOLD,
}


def parse_price(value):
    return int(value.split('.')[0])


def open_file(path):
    fp = open(path, 'rb')
    return File(fp, name=os.path.basename(path))


class Command(BaseCommand):
    def add_arguments(self, parser):
        parser.add_argument('csv_file')
        parser.add_argument('--max-rows', dest='max_rows', type=int)
        parser.add_argument('--images-dir', dest='images_dir', required=True)

    def iter_rows(self):
        with open(self.csv_file, 'r') as fp:
            for i, row in enumerate(csv.DictReader(fp), 1):
                yield self.format_row(row)
                if self.max_rows and self.max_rows == i:
                    break

    def handle(self, csv_file, **options):
        self.csv_file = csv_file
        self.max_rows = options.get('max_rows')
        self.images_dir = os.path.normpath(options['images_dir'])
        if not self.preview():
            return

        # Temporary disable any thumbnail generation strategies during import.
        default_strategy = settings.IMAGEKIT_DEFAULT_CACHEFILE_STRATEGY
        ImageSpec.cachefile_strategy = 'utils.imagekit.NoopStrategy'

        try:
            regions = self.import_regions()
            product_types = self.import_product_types()
            self.import_products(product_types, regions)
            self.stdout.write('Done')
        finally:
            ImageSpec.cachefile_strategy = default_strategy
            self.fix_sequences()

    def format_row(self, row):
        for key, value in row.items():
            value = html.unescape(value.strip())
            if key == 'Image':
                value = os.path.normpath(self.images_dir + '/' + value) if value else ''
            elif key == 'Product images':
                value = [os.path.normpath(self.images_dir + '/' + v) for v in value.split('\n') if v]
            row[key] = value
        return row

    def preview(self, n_lines=10):
        for _, row in zip(range(n_lines), self.iter_rows()):
            print(json.dumps(row, indent=2))

        answer = input('Is everything ok [y/N]')
        if answer.lower() == 'y':
            return True

    @transaction.atomic
    def import_regions(self):
        region_names = set()
        for row in self.iter_rows():
            if row['Region']:
                region_names.add(row['Region'])

        regions_map = {}
        for name in region_names:
            slug = slugify(name)
            self.stdout.write(f'Found region: {name}')
            region, _ = Region.objects.update_or_create(slug=slug, defaults={
                'name': name,
            })
            regions_map[name] = region

        return regions_map

    @transaction.atomic
    def import_product_types(self):
        product_type_names = set()
        for row in self.iter_rows():
            if row['Product type']:
                product_type_names.add(row['Product type'])

        product_type_map = {}
        for name in product_type_names:
            slug = slugify(name)
            self.stdout.write(f'Found product type: {name}')
            product_type, _ = ProductType.objects.update_or_create(slug=slug, defaults={
                'name': name,
            })
            product_type_map[name] = product_type

        return product_type_map

    @transaction.atomic
    def import_products(self, product_types, regions):
        for row in self.iter_rows():
            uid = row['UID']
            self.stdout.write(f'Importing product {uid}')

            product_id = int(''.join(x for x in uid if x.isdigit()))
            description = html2text(row['Description'], bodywidth=0)
            price = parse_price(row['Price']) if row['Price'] else None
            if price <= 0:
                price = None

            product_type = product_types.get(row['Product type'])
            status = STATUS_MAP.get(row['Status'])
            region = regions.get(row['Region'])

            try:
                main_image = open_file(row['Image'])
            except (FileNotFoundError, IsADirectoryError):
                self.stdout.write('No preview found: {}'.format(row['Image']))
                main_image = None

            with transaction.atomic():
                product, created = Product.objects.update_or_create(
                    id=product_id,
                    defaults={
                        'uid': uid,
                        'name': row['Name'],
                        'date_added': row['Date added'],
                        'region': region,
                        'status': status,
                        'product_type': product_type,
                        'description': description,
                        'slug': row['Slug'],
                        'price': price,
                        'image': main_image,
                        'is_imported': True,
                    },
                )

                if main_image:
                    main_image.close()

                if not created:
                    product.images.all().delete()

                for j, path in enumerate(row['Product images'], 1):
                    try:
                        image_file = open_file(path)
                    except FileNotFoundError:
                        self.stdout.write('No product image found: {}'.format(path))
                        continue

                    productimage = ProductImage(product=product, position=j)
                    productimage.image = image_file
                    productimage.save()
                    image_file.close()

    def fix_sequences(self):
        """
        Makes sure that everything is ok with the sequences as
        we set primary keys manually.
        """
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT SETVAL('catalog_product_id_seq', GREATEST(
                    (SELECT MAX(id) FROM catalog_product),
                    (SELECT last_value FROM catalog_product_id_seq))
                )
            """)

            cursor.execute("""
                SELECT SETVAL('catalog_productimage_id_seq', GREATEST(
                    (SELECT MAX(id) FROM catalog_productimage),
                    (SELECT last_value FROM catalog_productimage_id_seq))
                )
            """)
