from django.contrib import admin

from apps.orders.models import Order, OrderItem, Payment


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = [
        "product_name",
        "product_price",
        "variant_name",
        "quantity",
        "subtotal",
    ]
    fields = [
        "product",
        "product_name",
        "product_price",
        "variant_name",
        "quantity",
        "subtotal",
    ]
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False


class PaymentInline(admin.StackedInline):
    model = Payment
    extra = 0
    readonly_fields = ["created_at", "updated_at"]
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = [
        "order_number",
        "user",
        "status",
        "subtotal",
        "shipping_cost",
        "total_amount",
        "created_at",
    ]
    list_filter = ["status", "created_at"]
    search_fields = ["order_number", "shipping_name", "shipping_email"]
    readonly_fields = [
        "order_number",
        "subtotal",
        "shipping_cost",
        "total_amount",
        "created_at",
        "updated_at",
    ]
    inlines = [OrderItemInline, PaymentInline]
    ordering = ["-created_at"]
    fieldsets = (
        ("Información del pedido", {"fields": ("order_number", "user", "status")}),
        (
            "Datos de envío",
            {
                "fields": (
                    "shipping_name",
                    "shipping_email",
                    "shipping_phone",
                    "shipping_address",
                    "shipping_city",
                    "shipping_notes",
                )
            },
        ),
        ("Totales", {"fields": ("subtotal", "shipping_cost", "total_amount")}),
        ("Fechas", {"fields": ("created_at", "updated_at"), "classes": ("collapse",)}),
    )


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ["order", "method", "status", "paid_at", "created_at"]
    list_filter = ["method", "status", "created_at"]
    search_fields = ["order__order_number"]
    readonly_fields = ["created_at", "updated_at"]
    ordering = ["-created_at"]
    fieldsets = (
        ("Información del pago", {"fields": ("order", "method", "status")}),
        ("Comprobante", {"fields": ("receipt", "paid_at")}),
        ("Fechas", {"fields": ("created_at", "updated_at"), "classes": ("collapse",)}),
    )
