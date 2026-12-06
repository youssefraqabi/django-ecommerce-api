from decimal import Decimal

from rest_framework import serializers
from drf_spectacular.utils import (
    extend_schema_serializer,
    OpenApiExample,
)

from .models import Category, Product


@extend_schema_serializer(
    examples=[
        OpenApiExample(
            "Category example",
            value={
                "id": 1,
                "name": "Electronics",
                "slug": "electronics",
                "description": "Electronic devices and accessories.",
            },
            response_only=True,
        ),
    ]
)
class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = [
            "id",
            "name",
            "slug",
            "description",
        ]


@extend_schema_serializer(
    examples=[
        OpenApiExample(
            "Product request example",
            value={
                "category": 1,
                "name": "Wireless Headphones",
                "slug": "wireless-headphones",
                "description": "Bluetooth wireless headphones.",
                "price": "390.99",
                "stock": 25,
                "is_available": True,
            },
            request_only=True,
        ),
        OpenApiExample(
            "Product response example",
            value={
                "id": 1,
                "category": 1,
                "name": "Wireless Headphones",
                "slug": "wireless-headphones",
                "description": "Bluetooth wireless headphones.",
                "price": "390.99",
                "stock": 25,
                "is_available": True,
                "created_at": "2026-11-28T10:00:00Z",
                "updated_at": "2026-11-28T10:00:00Z",
            },
            response_only=True,
            status_codes=["200", "201"],
        ),
    ]
)
class ProductSerializer(serializers.ModelSerializer):
    price = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=Decimal("0.01"),
        help_text="Product price must be greater than zero.",
        error_messages={
            "min_value": "Product price must be greater than zero."
        },
    )
    class Meta:
        model = Product
        fields = [
            "id",
            "category",
            "name",
            "slug",
            "description",
            "price",
            "stock",
            "is_available",
            "created_at",
            "updated_at",
        ]

    def validate_price(self, value):
        if value <= Decimal("0.00"):
            raise serializers.ValidationError(
                "Product price must be greater than zero."
            )
        return value