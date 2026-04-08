import csv
from datetime import timedelta

from django.db.models import Avg, Count, Q, Sum
from django.db.models.functions import TruncDate
from django.http import HttpResponse
from django.utils import timezone
from rest_framework import generics, permissions, serializers, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.catalog.models import Product
from apps.dashboard.permissions import IsAdminRole
from apps.orders.models import Order, OrderItem, Payment
from apps.orders.services import cancel_order
from apps.users.models import CustomUser


class DashboardStatsView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsAdminRole]

    def get(self, request):
        total_sales = (
            Order.objects.filter(
                status__in=["CONFIRMED", "PROCESSING", "SHIPPED", "DELIVERED"]
            ).aggregate(total=Sum("total_amount"))["total"]
            or 0
        )

        total_orders = Order.objects.count()

        total_customers = CustomUser.objects.filter(role="CLIENT").count()

        low_stock_count = Product.objects.filter(stock__lte=5, is_active=True).count()

        recent_orders = (
            Order.objects.select_related("user", "payment")
            .prefetch_related("items")
            .order_by("-created_at")[:5]
        )

        top_products = (
            OrderItem.objects.values("product_name")
            .annotate(
                total_sold=Sum("quantity"),
                total_revenue=Sum("subtotal"),
            )
            .order_by("-total_sold")[:5]
        )

        thirty_days_ago = timezone.now() - timedelta(days=30)
        sales_by_day = (
            Order.objects.filter(
                created_at__gte=thirty_days_ago,
                status__in=["CONFIRMED", "PROCESSING", "SHIPPED", "DELIVERED"],
            )
            .annotate(date=TruncDate("created_at"))
            .values("date")
            .annotate(total=Sum("total_amount"), count=Count("id"))
            .order_by("date")
        )

        low_stock_products = (
            Product.objects.filter(stock__lte=5, is_active=True)
            .select_related("category")
            .order_by("stock")[:5]
        )

        return Response(
            {
                "total_sales": total_sales,
                "total_orders": total_orders,
                "total_customers": total_customers,
                "low_stock_count": low_stock_count,
                "recent_orders": [
                    {
                        "id": o.id,
                        "order_number": o.order_number,
                        "status": o.status,
                        "total_amount": o.total_amount,
                        "created_at": o.created_at,
                        "user_email": o.user.email if o.user else "Anónimo",
                    }
                    for o in recent_orders
                ],
                "top_products": list(top_products),
                "sales_by_day": list(sales_by_day),
                "low_stock_products": [
                    {
                        "id": p.id,
                        "name": p.name,
                        "stock": p.stock,
                        "category": p.category.name,
                    }
                    for p in low_stock_products
                ],
            }
        )


class SalesChartView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsAdminRole]

    def get(self, request):
        try:
            days = max(1, min(int(request.query_params.get("days", 30)), 365))
        except (ValueError, TypeError):
            days = 30
        start_date = timezone.now() - timedelta(days=days)

        sales_data = (
            Order.objects.filter(
                created_at__gte=start_date,
                status__in=["CONFIRMED", "PROCESSING", "SHIPPED", "DELIVERED"],
            )
            .annotate(date=TruncDate("created_at"))
            .values("date")
            .annotate(
                total=Sum("total_amount"),
                count=Count("id"),
                avg=Avg("total_amount"),
            )
            .order_by("date")
        )

        return Response({"days": days, "data": list(sales_data)})


class OrderManageListView(generics.ListAPIView):
    permission_classes = [permissions.IsAuthenticated, IsAdminRole]

    def get_queryset(self):
        qs = Order.objects.select_related("user", "payment").prefetch_related("items")

        status_filter = self.request.query_params.get("status")
        if status_filter:
            qs = qs.filter(status=status_filter)

        date_from = self.request.query_params.get("date_from")
        if date_from:
            qs = qs.filter(created_at__gte=date_from)

        date_to = self.request.query_params.get("date_to")
        if date_to:
            qs = qs.filter(created_at__lte=date_to)

        search = self.request.query_params.get("search")
        if search:
            qs = qs.filter(
                Q(order_number__icontains=search)
                | Q(shipping_name__icontains=search)
                | Q(shipping_email__icontains=search)
            )

        return qs.order_by("-created_at")

    def get_serializer_class(self):
        class OrderManageSerializer(serializers.ModelSerializer):
            user_email = serializers.CharField(source="user.email", read_only=True)
            payment_status = serializers.CharField(
                source="payment.status", read_only=True
            )
            item_count = serializers.SerializerMethodField()

            class Meta:
                model = Order
                fields = [
                    "id",
                    "order_number",
                    "status",
                    "total_amount",
                    "created_at",
                    "updated_at",
                    "user_email",
                    "payment_status",
                    "item_count",
                    "shipping_name",
                    "shipping_city",
                ]

            def get_item_count(self, obj):
                return obj.items.count()

        return OrderManageSerializer


class OrderDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsAdminRole]

    def get(self, request, pk):
        order = (
            Order.objects.select_related("user", "payment")
            .prefetch_related("items")
            .filter(pk=pk)
            .first()
        )

        if not order:
            return Response(
                {"error": "Pedido no encontrado"}, status=status.HTTP_404_NOT_FOUND
            )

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

        class PaymentSerializer(serializers.ModelSerializer):
            receipt = serializers.ImageField(read_only=True)

            class Meta:
                model = Payment
                fields = [
                    "id",
                    "method",
                    "status",
                    "receipt",
                    "paid_at",
                    "created_at",
                ]

        class OrderDetailSerializer(serializers.ModelSerializer):
            items = OrderItemSerializer(many=True, read_only=True)
            payment = PaymentSerializer(read_only=True)
            user_email = serializers.CharField(source="user.email", read_only=True)
            user_name = serializers.CharField(source="user.full_name", read_only=True)

            class Meta:
                model = Order
                fields = [
                    "id",
                    "order_number",
                    "status",
                    "subtotal",
                    "shipping_cost",
                    "total_amount",
                    "created_at",
                    "updated_at",
                    "user_email",
                    "user_name",
                    "shipping_name",
                    "shipping_email",
                    "shipping_phone",
                    "shipping_address",
                    "shipping_city",
                    "shipping_notes",
                    "items",
                    "payment",
                ]

        serializer = OrderDetailSerializer(order)
        return Response(serializer.data)


class CustomerListView(generics.ListAPIView):
    permission_classes = [permissions.IsAuthenticated, IsAdminRole]

    def get_queryset(self):
        return (
            CustomUser.objects.filter(role="CLIENT")
            .annotate(
                order_count=Count("orders"),
                total_spent=Sum(
                    "orders__total_amount",
                    filter=Q(
                        orders__status__in=[
                            "CONFIRMED",
                            "PROCESSING",
                            "SHIPPED",
                            "DELIVERED",
                        ]
                    ),
                ),
            )
            .order_by("-date_joined")
        )

    def get_serializer_class(self):
        class CustomerListSerializer(serializers.ModelSerializer):
            order_count = serializers.IntegerField(read_only=True)
            total_spent = serializers.DecimalField(
                max_digits=10, decimal_places=2, read_only=True
            )

            class Meta:
                model = CustomUser
                fields = [
                    "id",
                    "email",
                    "first_name",
                    "last_name",
                    "phone",
                    "date_joined",
                    "is_active",
                    "order_count",
                    "total_spent",
                ]

        return CustomerListSerializer


class CustomerDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsAdminRole]

    def get(self, request, pk):
        customer = CustomUser.objects.filter(pk=pk, role="CLIENT").first()

        if not customer:
            return Response(
                {"error": "Cliente no encontrado"}, status=status.HTTP_404_NOT_FOUND
            )

        orders = (
            Order.objects.filter(user=customer)
            .select_related("payment")
            .prefetch_related("items")
            .order_by("-created_at")
        )

        order_stats = Order.objects.filter(
            user=customer,
            status__in=["CONFIRMED", "PROCESSING", "SHIPPED", "DELIVERED"],
        ).aggregate(
            total_orders=Count("id"),
            total_spent=Sum("total_amount"),
            avg_order=Avg("total_amount"),
        )

        class OrderBriefSerializer(serializers.ModelSerializer):
            payment_status = serializers.CharField(
                source="payment.status", read_only=True
            )

            class Meta:
                model = Order
                fields = [
                    "id",
                    "order_number",
                    "status",
                    "total_amount",
                    "created_at",
                    "payment_status",
                ]

        class CustomerDetailSerializer(serializers.ModelSerializer):
            class Meta:
                model = CustomUser
                fields = [
                    "id",
                    "email",
                    "first_name",
                    "last_name",
                    "phone",
                    "date_joined",
                    "is_active",
                ]

        return Response(
            {
                "customer": CustomerDetailSerializer(customer).data,
                "stats": order_stats,
                "orders": OrderBriefSerializer(orders, many=True).data,
            }
        )


class StockManagementView(generics.ListAPIView):
    permission_classes = [permissions.IsAuthenticated, IsAdminRole]

    def get_queryset(self):
        qs = Product.objects.select_related("category").all()

        low_stock = self.request.query_params.get("low_stock")
        if low_stock and low_stock.lower() == "true":
            qs = qs.filter(stock__lte=5)

        category = self.request.query_params.get("category")
        if category:
            qs = qs.filter(category_id=category)

        search = self.request.query_params.get("search")
        if search:
            qs = qs.filter(Q(name__icontains=search) | Q(slug__icontains=search))

        return qs.order_by("stock")

    def get_serializer_class(self):
        class StockProductSerializer(serializers.ModelSerializer):
            category_name = serializers.CharField(
                source="category.name", read_only=True
            )
            in_stock = serializers.BooleanField(read_only=True)

            class Meta:
                model = Product
                fields = [
                    "id",
                    "name",
                    "slug",
                    "base_price",
                    "stock",
                    "min_order",
                    "unit",
                    "is_active",
                    "category_name",
                    "in_stock",
                    "created_at",
                    "updated_at",
                ]

        return StockProductSerializer


class UpdateStockView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsAdminRole]

    def patch(self, request, pk):
        product = Product.objects.filter(pk=pk).first()

        if not product:
            return Response(
                {"error": "Producto no encontrado"}, status=status.HTTP_404_NOT_FOUND
            )

        stock = request.data.get("stock")
        if stock is None:
            return Response(
                {"error": "El campo 'stock' es requerido"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            stock = int(stock)
            if stock < 0:
                raise ValueError
        except (ValueError, TypeError):
            return Response(
                {"error": "El stock debe ser un número entero no negativo"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        product.stock = stock
        product.save(update_fields=["stock", "updated_at"])

        return Response(
            {
                "message": "Stock actualizado",
                "product": {
                    "id": product.id,
                    "name": product.name,
                    "stock": product.stock,
                },
            }
        )


class ReceiptVerificationView(generics.ListAPIView):
    permission_classes = [permissions.IsAuthenticated, IsAdminRole]

    def get_queryset(self):
        return (
            Payment.objects.select_related("order__user")
            .filter(status__in=["PENDING", "REVIEWING"])
            .order_by("created_at")
        )

    def get_serializer_class(self):
        class ReceiptPaymentSerializer(serializers.ModelSerializer):
            order_number = serializers.CharField(
                source="order.order_number", read_only=True
            )
            user_email = serializers.CharField(
                source="order.user.email", read_only=True
            )
            user_name = serializers.CharField(
                source="order.user.full_name", read_only=True
            )
            total_amount = serializers.DecimalField(
                source="order.total_amount",
                read_only=True,
                max_digits=10,
                decimal_places=2,
            )
            receipt = serializers.ImageField(read_only=True)

            class Meta:
                model = Payment
                fields = [
                    "id",
                    "order_number",
                    "order_id",
                    "method",
                    "status",
                    "receipt",
                    "paid_at",
                    "created_at",
                    "updated_at",
                    "user_email",
                    "user_name",
                    "total_amount",
                ]

        return ReceiptPaymentSerializer


class VerifyReceiptView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsAdminRole]

    def post(self, request, pk):
        payment = Payment.objects.select_related("order").filter(pk=pk).first()

        if not payment:
            return Response(
                {"error": "Pago no encontrado"}, status=status.HTTP_404_NOT_FOUND
            )

        if payment.status not in ["PENDING", "REVIEWING"]:
            return Response(
                {"error": "El pago ya fue procesado"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        action = request.data.get("action")

        if action == "approve":
            payment.status = "APPROVED"
            payment.paid_at = timezone.now()
            payment.save(update_fields=["status", "paid_at", "updated_at"])

            order = payment.order
            if order.status == "PENDING":
                order.status = "CONFIRMED"
                order.save(update_fields=["status", "updated_at"])

            message = "Pago aprobado exitosamente"

        elif action == "reject":
            payment.status = "REJECTED"
            payment.save(update_fields=["status", "updated_at"])
            cancel_order(payment.order)
            message = "Pago rechazado - Pedido cancelado y stock reintegrado"

        else:
            return Response(
                {"error": "Acción inválida. Use 'approve' o 'reject'"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            {
                "message": message,
                "payment": {
                    "id": payment.id,
                    "status": payment.status,
                    "order_number": payment.order.order_number,
                },
            }
        )


class ExportCSVView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsAdminRole]

    def get(self, request):
        qs = Order.objects.select_related("user", "payment").order_by("-created_at")

        status_filter = request.query_params.get("status")
        if status_filter:
            qs = qs.filter(status=status_filter)

        date_from = request.query_params.get("date_from")
        if date_from:
            qs = qs.filter(created_at__gte=date_from)

        date_to = request.query_params.get("date_to")
        if date_to:
            qs = qs.filter(created_at__lte=date_to)

        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="pedidos.csv"'

        writer = csv.writer(response)
        writer.writerow(
            [
                "Número de Pedido",
                "Estado",
                "Cliente",
                "Email",
                "Subtotal",
                "Costo Envío",
                "Total",
                "Estado Pago",
                "Fecha Creación",
                "Dirección Envío",
                "Ciudad",
            ]
        )

        for order in qs:
            writer.writerow(
                [
                    order.order_number,
                    order.get_status_display(),
                    order.shipping_name,
                    order.shipping_email,
                    order.subtotal,
                    order.shipping_cost,
                    order.total_amount,
                    order.payment.status if hasattr(order, "payment") else "N/A",
                    order.created_at.strftime("%Y-%m-%d %H:%M"),
                    order.shipping_address,
                    order.shipping_city,
                ]
            )

        return response
