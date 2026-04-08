from rest_framework import serializers

from apps.orders.models import Order, OrderItem, Payment
from apps.users.serializers import validate_rut_chileno


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = [
            "id",
            "product_name",
            "product_price",
            "variant_name",
            "quantity",
            "subtotal",
        ]


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = [
            "id",
            "order_number",
            "status",
            "items",
            "shipping_name",
            "shipping_email",
            "shipping_phone",
            "shipping_rut",
            "shipping_address",
            "shipping_city",
            "shipping_region",
            "shipping_notes",
            "design_files",
            "subtotal",
            "shipping_cost",
            "total_amount",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "order_number",
            "status",
            "shipping_name",
            "shipping_email",
            "shipping_phone",
            "shipping_rut",
            "shipping_address",
            "shipping_city",
            "shipping_region",
            "shipping_notes",
            "design_files",
            "subtotal",
            "shipping_cost",
            "total_amount",
            "created_at",
        ]


class OrderCreateSerializer(serializers.Serializer):
    shipping_name = serializers.CharField(max_length=200)
    shipping_email = serializers.EmailField()
    shipping_phone = serializers.CharField(max_length=20)
    shipping_rut = serializers.CharField(max_length=15, required=False, default="")
    shipping_address = serializers.CharField()
    shipping_city = serializers.CharField(max_length=100)
    shipping_region = serializers.CharField(max_length=50, required=False, default="")
    shipping_notes = serializers.CharField(required=False, allow_blank=True, default="")
    design_files = serializers.ListField(
        child=serializers.DictField(), required=False, default=list
    )
    payment_method = serializers.CharField(required=False, default="CASH")
    receipt = serializers.FileField(required=False)

    def validate_shipping_rut(self, value):
        if value and not validate_rut_chileno(value):
            raise serializers.ValidationError("RUT inválido. Verifica el dígito verificador.")
        return value


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ["id", "order", "method", "status", "receipt", "paid_at"]
        read_only_fields = ["id", "status", "paid_at"]


class ReceiptUploadSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ["receipt"]
