from rest_framework import generics, filters, permissions
from django_filters.rest_framework import DjangoFilterBackend

from .models import Category, Product
from .serializers import CategorySerializer, ProductSerializer
from .permissions import IsAdminOrReadOnly

from django.db.models.deletion import ProtectedError
from rest_framework import status
from rest_framework.response import Response

from drf_spectacular.utils import (
    extend_schema,
    extend_schema_view,
    OpenApiParameter,
    OpenApiResponse,
)

from config.schema_serializers import (
    ErrorResponseSerializer,
    VALIDATION_ERROR_SCHEMA,
)


@extend_schema_view(
    get=extend_schema(
        tags=["Categories"],
        summary="List categories",
        description=(
            "Retrieve a paginated list of product categories. "
            "This endpoint is publicly accessible and does not "
            "require authentication."
        ),
        responses={200: CategorySerializer(many=True)},
    )
)
class CategoryListView(generics.ListAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]

@extend_schema_view(
    get=extend_schema(
        tags=["Products"],
        summary="List products",
        auth=[],
        description=(
            "Retrieve a paginated list of products. "
            "Supports category filtering, availability filtering, "
            "searching by name or description, and ordering. "
            "Authentication is not required."
        ),
        parameters=[
            OpenApiParameter(
                name="category",
                type=int,
                description="Filter products by category ID.",
            ),
            OpenApiParameter(
                name="is_available",
                type=bool,
                description="Filter products by availability.",
            ),
            OpenApiParameter(
                name="search",
                type=str,
                description="Search product names and descriptions.",
            ),
            OpenApiParameter(
                name="ordering",
                type=str,
                description=(
                    "Order by price, name, or created_at. "
                    "Use a minus prefix for descending order. "
                    "Default: -created_at."
                ),
            ),
        ],
        responses={200: ProductSerializer(many=True)},
    ),
    post=extend_schema(
        tags=["Products"],
        summary="Create a product",
        description=(
            "Create a new product. "
            "Only administrators can perform this operation. "
            "The price must be greater than zero, "
            "stock must be non-negative, "
            "and the category must exist."
        ),
        request=ProductSerializer,
        responses={
            201: ProductSerializer,
            400: OpenApiResponse(
                response=VALIDATION_ERROR_SCHEMA,
                description="Invalid product data."
            ),
            401: OpenApiResponse(
                response=ErrorResponseSerializer,
                description="Authentication required."
            ),
            403: OpenApiResponse(
                response=ErrorResponseSerializer,
                description="Administrator permission required."
            ),
        },
    ),
)
class ProductListView(generics.ListCreateAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [IsAdminOrReadOnly]

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    filterset_fields = [
        "category",
        "is_available",
    ]

    search_fields = [
        "name",
        "description",
    ]

    ordering_fields = [
        "price",
        "name",
        "created_at",
    ]

    ordering = ["-created_at"]

@extend_schema_view(
    get=extend_schema(
        tags=["Products"],
        summary="Retrieve a product",
        auth=[],
        description=(
            "Retrieve detailed information about a product "
            "using its unique ID. "
            "Authentication is not required."
        ),
        responses={
            200: ProductSerializer,
            404: OpenApiResponse(
                response=ErrorResponseSerializer,
                description="Product not found."
            ),
        },
    ),
    put=extend_schema(
        tags=["Products"],
        summary="Update a product",
        description=(
            "Update an existing product using its unique ID. "
            "Provide all required writable fields. "
            "Only administrators can perform this operation. "
            "The price must be greater than zero, "
            "stock must be non-negative, "
            "and the category must exist."
        ),
        request=ProductSerializer,
        responses={
            200: ProductSerializer,
            400: OpenApiResponse(
                response=VALIDATION_ERROR_SCHEMA,
                description="Invalid product data."
            ),
            401: OpenApiResponse(
                response=ErrorResponseSerializer,
                description="Authentication required."
            ),
            403: OpenApiResponse(
                response=ErrorResponseSerializer,
                description="Administrator permission required."
            ),
            404: OpenApiResponse(
                response=ErrorResponseSerializer,
                description="Product not found."
            ),
        },
    ),
        patch=extend_schema(
        tags=["Products"],
        summary="Partially update a product",
        description=(
            "Update selected fields of an existing product. "
            "Only administrators can perform this operation. "
            "Fields omitted from the request remain unchanged. "
            "All submitted fields must satisfy validation rules."
        ),
        request=ProductSerializer,
        responses={
            200: ProductSerializer,
            400: OpenApiResponse(
                response=VALIDATION_ERROR_SCHEMA,
                description="Invalid product data.",
            ),
            401: OpenApiResponse(
                response=ErrorResponseSerializer,
                description="Authentication required.",
            ),
            403: OpenApiResponse(
                response=ErrorResponseSerializer,
                description="Administrator permission required.",
            ),
            404: OpenApiResponse(
                response=ErrorResponseSerializer,
                description="Product not found.",
            ),
        },
    ),
    delete=extend_schema(
        tags=["Products"],
        summary="Delete a product",
        description=(
            "Delete an existing product using its unique ID. "
            "Only administrators can perform this operation. "
            "Products referenced by existing orders cannot "
            "be deleted. If deletion succeeds, associated "
            "shopping cart items are automatically removed. "
            "A successful deletion returns no response body."
        ),
        request=None,
        responses={
            204: OpenApiResponse(
                description="Product deleted successfully.",
            ),
            401: OpenApiResponse(
                response=ErrorResponseSerializer,
                description="Authentication required.",
            ),
            403: OpenApiResponse(
                response=ErrorResponseSerializer,
                description="Administrator permission required.",
            ),
            404: OpenApiResponse(
                response=ErrorResponseSerializer,
                description="Product not found.",
            ),
            409: OpenApiResponse(
                response=ErrorResponseSerializer,
                description=(
                    "Product cannot be deleted because "
                    "it is referenced by existing records."
                ),
            ),
        },
    ),
)
class ProductDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [IsAdminOrReadOnly]

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)

        except ProtectedError:
            return Response(
                {
                    "detail": (
                        "This product cannot be deleted because "
                        "it is referenced by existing records."
                    )
                },
                status=status.HTTP_409_CONFLICT,
            )   