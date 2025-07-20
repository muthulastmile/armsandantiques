import json
import html
import csv
import os

from imagekit.specs import ImageSpec
from django.core.files.base import File
from django.core.management import BaseCommand
from django.db import transaction
from django.conf import settings

from catalog.models import Product, ProductImage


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
            self.import_products()
            self.stdout.write('Done')
        finally:
            ImageSpec.cachefile_strategy = default_strategy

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
    def import_products(self):
        for row in self.iter_rows():
            uid = row['UID']
            self.stdout.write(f'Importing product {uid}')
            product_id = int(''.join(x for x in uid if x.isdigit()))

            try:
                main_image = open_file(row['Image'])
            except (FileNotFoundError, IsADirectoryError):
                self.stdout.write('No preview found: {}'.format(row['Image']))
                main_image = None

            try:
                product = Product.objects.get(id=product_id)
            except Product.DoesNotExist:
                continue

            with transaction.atomic():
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

                if main_image:
                    product.image = main_image
                    product.save(update_fields=['image'])
                    main_image.close()
                else:
                    first_image = product.images.first()
                    if first_image is not None:
                        product.image = first_image.image.path
                        product.save(update_fields=['image'])
