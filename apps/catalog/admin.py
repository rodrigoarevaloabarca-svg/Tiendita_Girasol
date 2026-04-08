from django.contrib import admin
from .models import Category, Product, ProductImage, ProductVariant


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    fields = ["image", "alt_text", "is_primary", "order"]


class ProductVariantInline(admin.TabularInline):
    model = ProductVariant
    extra = 1
    fields = ["name", "price_extra", "stock", "is_active"]


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "slug", "order", "is_active", "parent"]
    list_filter = ["is_active", "parent"]
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ["name"]
    ordering = ["order", "name"]


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = [
        "name",
        "slug",
        "category",
        "base_price",
        "stock",
        "is_active",
        "is_featured",
    ]
    list_filter = ["is_active", "is_featured", "category"]
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ["name", "description", "tags"]
    list_editable = ["is_active", "is_featured"]
    inlines = [ProductImageInline, ProductVariantInline]
    ordering = ["-created_at"]
    readonly_fields = ["created_at", "updated_at"]
    fieldsets = (
        (
            "Información general",
            {"fields": ("name", "slug", "category", "description", "short_desc")},
        ),
        ("Precio y stock", {"fields": ("base_price", "stock", "min_order", "unit")}),
        ("Opciones", {"fields": ("is_active", "is_featured", "tags")}),
        ("Fechas", {"fields": ("created_at", "updated_at"), "classes": ("collapse",)}),
    )
