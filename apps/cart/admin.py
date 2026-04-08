from django.contrib import admin
from .models import Cart, CartItem


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0
    raw_id_fields = ("product", "variant")


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "session_key",
        "is_active",
        "item_count",
        "total",
        "created_at",
    )
    list_filter = ("is_active", "created_at")
    search_fields = ("user__email", "session_key")
    raw_id_fields = ("user",)
    inlines = [CartItemInline]
    readonly_fields = ("created_at", "updated_at")


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "cart",
        "product",
        "variant",
        "quantity",
        "subtotal",
        "created_at",
    )
    list_filter = ("created_at",)
    search_fields = ("cart__user__email", "product__name")
    raw_id_fields = ("cart", "product", "variant")
    readonly_fields = ("created_at", "updated_at")
