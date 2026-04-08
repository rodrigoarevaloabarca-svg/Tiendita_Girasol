from rest_framework import generics, permissions, serializers, status
from rest_framework.response import Response

from apps.cart.models import Cart
from apps.dashboard.permissions import IsAdminRole
from apps.orders.models import Order, Payment
from apps.orders.serializers import (
    OrderCreateSerializer,
    OrderSerializer,
    ReceiptUploadSerializer,
)
from apps.orders.services import create_order_from_cart, submit_transfer_receipt
from apps.users.models import UserProfile


class IsAuthenticatedOrCreate(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method == "POST":
            return request.user and request.user.is_authenticated
        return request.user and request.user.is_authenticated


class CreateOrderView(generics.CreateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = OrderCreateSerializer

    def perform_create(self, serializer):
        cart = (
            Cart.objects.filter(user=self.request.user, is_active=True)
            .prefetch_related("items__product", "items__variant")
            .first()
        )
        if not cart or cart.is_empty:
            raise serializers.ValidationError(
                {"cart": "El carrito está vacío o no existe."}
            )

        user = self.request.user
        shipping_data = serializer.validated_data

        if user.role == "CLIENT":
            UserProfile.objects.update_or_create(
                user=user,
                defaults={
                    "direccion": shipping_data.get("shipping_address", ""),
                    "ciudad": shipping_data.get("shipping_city", ""),
                },
            )

        design_files = shipping_data.get("design_files", [])
        if design_files:
            shipping_data["design_files"] = design_files

        order = create_order_from_cart(cart, shipping_data)

        payment_method = shipping_data.get("payment_method", "CASH")
        payment = Payment.objects.create(order=order, method=payment_method)

        receipt_file = serializer.validated_data.get("receipt")
        if receipt_file and payment_method == "TRANSFER":
            submit_transfer_receipt(payment, receipt_file)

        return order

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = self.perform_create(serializer)
        output_serializer = OrderSerializer(order)
        return Response(output_serializer.data, status=status.HTTP_201_CREATED)


class MyOrdersView(generics.ListAPIView):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).prefetch_related("items")


class OrderDetailView(generics.RetrieveAPIView):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdminRole]
    queryset = Order.objects.prefetch_related("items")


class UploadReceiptView(generics.CreateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = ReceiptUploadSerializer

    def create(self, request, *args, **kwargs):
        payment = (
            Payment.objects.filter(
                order__user=request.user,
                status="PENDING",
            )
            .select_related("order")
            .first()
        )

        if not payment:
            return Response(
                {"error": "No hay un pago pendiente para subir comprobante."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        receipt_file = serializer.validated_data["receipt"]
        submit_transfer_receipt(payment, receipt_file)

        return Response(
            {"message": "Comprobante subido exitosamente.", "status": payment.status},
            status=status.HTTP_200_OK,
        )


class MyOrderDetailView(generics.RetrieveAPIView):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).prefetch_related("items")
