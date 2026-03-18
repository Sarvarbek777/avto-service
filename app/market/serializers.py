from rest_framework.serializers import ModelSerializer

from app.market.models import Shop, Product, ProductReservation


class ShopSerializer(ModelSerializer):
    class Meta:
        model = Shop
        fields = ["id", "name", "address", "phone", "description"]


class ProductSerializer(ModelSerializer):
    class Meta:
        model = Product
        fields = [
            "id", "shop", "category", "name", "year", "description",
            "color", "model", "features", "advantages",
            "original_price", "discount_price"
        ]


class ProductReservationSerializer(ModelSerializer):
    product = ProductSerializer(read_only=True)

    class Meta:
        model = ProductReservation
        fields = ["id", "product", "status", "created_at"]