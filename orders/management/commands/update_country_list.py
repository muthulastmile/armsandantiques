import requests
from django.db import transaction
from django.core.management import BaseCommand

from orders.models import Country, State

DATA_URL = 'https://github.com/country-regions/country-region-data/raw/master/data.json'


class Command(BaseCommand):
    @transaction.atomic
    def handle(self, *args, **options):
        res = requests.get(DATA_URL)
        data = res.json()

        for country_data in data:
            country, _ = Country.objects.update_or_create(
                code=country_data['countryShortCode'],
                defaults={'name': country_data['countryName']},
            )

            for region_data in country_data['regions']:
                short_code = region_data.get('shortCode')
                if short_code is None:
                    continue
                State.objects.get_or_create(
                    country=country,
                    code=short_code,
                    defaults={'name': region_data['name']}
                )
