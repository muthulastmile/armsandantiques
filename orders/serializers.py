import string
from rest_framework import serializers

from catalog.models import Product, ProductStatus
from .models import Country, State, Order


class CountrySerializer(serializers.ModelSerializer):
    class Meta:
        model = Country
        fields = ('id', 'name', 'code')


class StateSerializer(serializers.ModelSerializer):
    class Meta:
        model = State
        fields = ('id', 'country', 'name', 'code')


class OrderCreateSerializer(serializers.ModelSerializer):
    country = serializers.PrimaryKeyRelatedField(read_only=True)
    product = serializers.PrimaryKeyRelatedField(queryset=Product.objects.exclude(status=ProductStatus.DISABLED))

    class Meta:
        model = Order
        fields = ('sid', 'product', 'first_name', 'last_name', 'email', 'phone',
                  'country', 'state', 'city', 'address', 'postal_code',
                  'shipping_instructions')

    default_error_messages = {
        'no_price': 'Product does not have price.',
        'sold': "Product is already sold.",
    }

    def validate_phone(self, value):
        digits = set(string.digits)
        return ''.join(x for x in value if x in digits)

    def validate_product(self, product):
        if product.status == ProductStatus.SOLD:
            self.fail('sold')
        if not product.price:
            self.fail('no_price')
        return product

    def create(self, validated_data):
        product = validated_data['product']
        country = validated_data['state'].country

        return Order.objects.create(
            product_name=product.name,
            product_uid=product.uid,
            amount=product.price,
            country=country,
            **validated_data,
        )
