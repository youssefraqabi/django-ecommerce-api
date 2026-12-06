from decimal import Decimal

from django.db import transaction, DatabaseError
from django.db.models import F
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.generics import ListAPIView, RetrieveAPIView, UpdateAPIView


from cart.models import Cart
from products.models import Product
from .models import Order, OrderItem
from .serializers import OrderSerializer, OrderStatusUpdateSerializer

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


class CheckoutError(Exception):
    pass


@extend_schema(
    tags=["Orders"],
    summary="Checkout shopping cart",
    description=(
        "Creates an order from the authenticated user's cart. "
        "Validates product availability and stock, deducts stock, "
        "creates order items, and clears the cart atomically. "
        "All database changes are rolled back if checkout fails."
    ),
    request=None,
    responses={
        201: OpenApiResponse(
            response=OrderSerializer,
            description="Order created successfully.",
        ),
        400: OpenApiResponse(
            response=ErrorResponseSerializer,
            description="Empty cart or insufficient product stock.",
        ),
        401: AuthenticationErrorSerializer,
        503: OpenApiResponse(
            response=ErrorResponseSerializer,
            description="Temporary database failure.",
        ),
    },
    examples=[
        OpenApiExample(
            "Empty cart",
            value={"detail": "Your cart is empty."},
            response_only=True,
            status_codes=["400"],
        ),
        OpenApiExample(
            "Checkout failure",
            value={
                "detail": (
                    "Checkout could not be completed. "
                    "Please try again."
                ),
            },
            response_only=True,
            status_codes=["503"],
        ),
    ],
)
class CheckoutView(APIView):
    serializer_class = OrderSerializer
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            with transaction.atomic():
                cart = Cart.objects.select_for_update().filter(
                    user=request.user
                ).first()

                if cart is None:
                    raise CheckoutError("Your cart is empty.")

                items = list(
                    cart.items.select_related("product")
                    .order_by("product_id")
                )

                if not items:
                    raise CheckoutError("Your cart is empty.")

                total_amount = Decimal("0.00")
                order_items = []

                for item in items:
                    product = item.product

                    updated = Product.objects.filter(
                        pk=product.pk,
                        is_available=True,
                        stock__gte=item.quantity
                    ).update(
                        stock=F("stock") - item.quantity
                    )

                    if updated == 0:
                        raise CheckoutError(
                            f"{product.name} is unavailable "
                            "or has insufficient stock."
                        )
                        
                    product.refresh_from_db(fields=["price", "name"])

                    total_amount += (
                        product.price * item.quantity
                    )

                    order_items.append({
                        "product": product,
                        "product_name": product.name,
                        "price": product.price,
                        "quantity": item.quantity
                    })

                order = Order.objects.create(
                    user=request.user,
                    status=Order.Status.PENDING,
                    total_amount=total_amount
                )

                for data in order_items:
                    OrderItem.objects.create(
                        order=order,
                        **data
                    )

                cart.items.all().delete()

            serializer = OrderSerializer(order)

            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED
            )

        except CheckoutError as exc:
            return Response(
                {"detail": str(exc)},
                status=status.HTTP_400_BAD_REQUEST
            )

        except DatabaseError:
            return Response(
                {
                    "detail": (
                        "Checkout could not be completed. "
                        "Please try again."
                    )
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )

@extend_schema(
    tags=["Orders"],
    summary="List customer orders",
    description=(
        "Returns a paginated list of orders belonging "
        "to the authenticated user."
    ),
    responses={
        200: OrderSerializer(many=True),
        401: AuthenticationErrorSerializer,
    },
)            
class OrderListView(ListAPIView):
    serializer_class = OrderSerializer
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Order.objects.filter(
            user=self.request.user
        ).prefetch_related("items")

@extend_schema(
    tags=["Orders"],
    summary="Retrieve order details",
    description=(
        "Returns an order and its items. "
        "Customers can only retrieve their own orders."
    ),
    responses={
        200: OrderSerializer,
        401: AuthenticationErrorSerializer,
        404: ErrorResponseSerializer,
    },
)        
class OrderDetailView(RetrieveAPIView):
    serializer_class = OrderSerializer
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Order.objects.filter(
            user=self.request.user
        ).prefetch_related("items")

@extend_schema(
    tags=["Orders"],
    summary="Update order status",
    description=(
        "Staff-only endpoint for updating an order's status.\n\n"
        "Allowed transitions:\n"
        "- pending -> processing or cancelled\n"
        "- processing -> shipped or cancelled\n"
        "- shipped -> delivered\n"
        "- delivered and cancelled are terminal states."
    ),
    request=OrderStatusUpdateSerializer,
    responses={
        200: OrderStatusUpdateSerializer,
        400: OpenApiResponse(
            response=BAD_REQUEST_SCHEMA,
            description="Invalid status or forbidden status transition.",
        ),
        401: AuthenticationErrorSerializer,
        403: OpenApiResponse(
            response=ErrorResponseSerializer,
            description="Staff privileges required.",
        ),
        404: ErrorResponseSerializer,
    },
    examples=[
        OpenApiExample(
            "Process order",
            value={"status": "processing"},
            request_only=True,
        ),
        OpenApiExample(
            "Invalid status transition",
            value={
                "status": [
                    "Cannot change order status from "
                    "'delivered' to 'processing'."
                ],
            },
            response_only=True,
            status_codes=["400"],
        ),
    ],
)        
class OrderStatusUpdateView(UpdateAPIView):
    queryset = Order.objects.all()
    serializer_class = OrderStatusUpdateSerializer
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAdminUser]
    http_method_names = ["patch", "options"]
    
    def get_queryset(self):
        queryset = Order.objects.all()
        
        if self.request.method == "PATCH":
            queryset = queryset.select_for_update()

        return queryset

    @transaction.atomic
    def patch(self, request, *args, **kwargs):
        return super().patch(request, *args, **kwargs)