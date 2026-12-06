from django.db import transaction

from django.shortcuts import get_object_or_404

from rest_framework import generics, permissions, status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework_simplejwt.authentication import JWTAuthentication

from .models import Cart, CartItem
from .serializers import (
    CartSerializer,
    AddToCartSerializer,
    CartItemSerializer,
    UpdateCartItemSerializer
)

from drf_spectacular.utils import (
    extend_schema,
    OpenApiResponse,
    OpenApiExample,
)

from config.schema_serializers import (
    AuthenticationErrorSerializer,
    ErrorResponseSerializer,
    BAD_REQUEST_SCHEMA,
)

@extend_schema(
    tags=["Cart"],
    summary="Retrieve shopping cart",
    description=(
        "Returns the authenticated user's shopping cart, "
        "including its items, subtotals, and total price. "
        "Creates an empty cart if one does not exist."
    ),
    responses={
        200: CartSerializer,
        401: AuthenticationErrorSerializer,
    },
)
class CartDetailView(generics.RetrieveAPIView):
    serializer_class = CartSerializer
    authentication_classes = [JWTAuthentication]
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        cart, _ = Cart.objects.get_or_create(
            user=self.request.user
        )

        return Cart.objects.prefetch_related(
            "items__product"
        ).get(pk=cart.pk)


@extend_schema(
    tags=["Cart"],
    summary="Add a product to the cart",
    description=(
        "Adds a product to the authenticated user's cart. "
        "If the product already exists, its quantity is increased. "
        "Product availability and stock are validated."
    ),
    request=AddToCartSerializer,
    responses={
        200: OpenApiResponse(
            response=CartItemSerializer,
            description="Existing cart item quantity increased.",
        ),
        201: OpenApiResponse(
            response=CartItemSerializer,
            description="New cart item created.",
        ),
        400: OpenApiResponse(
            response=BAD_REQUEST_SCHEMA,
            description="Invalid product, quantity, or insufficient stock.",
        ),
        401: AuthenticationErrorSerializer,
    },
    examples=[
        OpenApiExample(
            "Add product",
            value={"product": 1, "quantity": 2},
            request_only=True,
        ),
        OpenApiExample(
            "Insufficient stock",
            value={
                "quantity": ["Not enough stock available."]
            },
            response_only=True,
            status_codes=["400"],
        ),
    ],
)
class AddToCartView(generics.CreateAPIView):
    serializer_class = AddToCartSerializer
    authentication_classes = [JWTAuthentication]
    permission_classes = [permissions.IsAuthenticated]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        product = serializer.validated_data["product"]
        quantity = serializer.validated_data["quantity"]

        with transaction.atomic():
            cart, _ = Cart.objects.select_for_update().get_or_create(
                user=request.user
            )

            product.refresh_from_db()

            item = CartItem.objects.filter(
                cart=cart,
                product=product
            ).first()

            current_quantity = item.quantity if item else 0
            new_quantity = current_quantity + quantity

            if not product.is_available:
                raise ValidationError({
                    "product": "This product is unavailable."
                })

            if new_quantity > product.stock:
                raise ValidationError({
                    "quantity": "Not enough stock available."
                })

            created = item is None

            if created:
                item = CartItem.objects.create(
                    cart=cart,
                    product=product,
                    quantity=new_quantity
                )
            else:
                item.quantity = new_quantity
                item.save(update_fields=["quantity"])

        return Response(
            CartItemSerializer(item).data,
            status=(
                status.HTTP_201_CREATED
                if created
                else status.HTTP_200_OK
            )
        )
 
@extend_schema(
    tags=["Cart"],
    summary="Update cart item quantity",
    description=(
        "Replaces the quantity of an existing cart item. "
        "Customers can only update their own cart items. "
        "The new quantity must be positive and within available stock."
    ),
    request=UpdateCartItemSerializer,
    responses={
        200: CartItemSerializer,
        400: OpenApiResponse(
            response=BAD_REQUEST_SCHEMA,
            description="Invalid quantity or unavailable stock.",
        ),
        401: AuthenticationErrorSerializer,
        404: ErrorResponseSerializer,
    },
    examples=[
        OpenApiExample(
            "Update quantity",
            value={"quantity": 3},
            request_only=True,
        ),
    ],
)       
class UpdateCartItemView(generics.UpdateAPIView):
    serializer_class = UpdateCartItemSerializer
    authentication_classes = [JWTAuthentication]
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ["patch", "options"]

    def get_queryset(self):
        return CartItem.objects.filter(
            cart__user=self.request.user
        ).select_related("product")

    def patch(self, request, *args, **kwargs):
        with transaction.atomic():
            get_object_or_404(
                Cart.objects.select_for_update(),
                user=request.user
            )

            item = self.get_object()

            serializer = self.get_serializer(
                data=request.data
            )
            serializer.is_valid(raise_exception=True)

            quantity = serializer.validated_data["quantity"]

            if not item.product.is_available:
                raise ValidationError({
                    "product": "This product is unavailable."
                })

            if quantity > item.product.stock:
                raise ValidationError({
                    "quantity": "Not enough stock available."
                })

            item.quantity = quantity
            item.save(update_fields=["quantity"])

            return Response(CartItemSerializer(item).data)
    
@extend_schema(
    tags=["Cart"],
    summary="Remove a cart item",
    description=(
        "Removes an item from the authenticated user's cart. "
        "Customers cannot delete another user's cart items."
    ),
    responses={
        204: OpenApiResponse(
            description="Cart item deleted successfully.",
        ),
        401: AuthenticationErrorSerializer,
        404: ErrorResponseSerializer,
    },
)
class DeleteCartItemView(generics.DestroyAPIView):
    serializer_class = CartItemSerializer
    authentication_classes = [JWTAuthentication]
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return CartItem.objects.filter(
            cart__user=self.request.user
        )

    def destroy(self, request, *args, **kwargs):
        with transaction.atomic():
            get_object_or_404(
                Cart.objects.select_for_update(),
                user=request.user,
            )

            return super().destroy(
                request, *args, **kwargs
            )