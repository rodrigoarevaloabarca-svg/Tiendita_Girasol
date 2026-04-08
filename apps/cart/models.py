from django.db import models
from django.db.models import Sum, F


class Cart(models.Model):
    user = models.ForeignKey(
        "users.CustomUser",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )
    session_key = models.CharField(max_length=40, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Carrito"
        verbose_name_plural = "Carritos"
        indexes = [
            models.Index(fields=["user", "is_active"]),
            models.Index(fields=["session_key", "is_active"]),
        ]

    def __str__(self):
        if self.user:
            return f"Carrito de {self.user.email}"
        return f"Carrito anónimo ({self.session_key})"

    @property
    def total(self):
        items = self.items.aggregate(
            total=Sum(
                F("quantity") * (F("product__base_price") + F("variant__price_extra"))
            )
        )
        return items["total"] or 0

    @property
    def item_count(self):
        result = self.items.aggregate(count=Sum("quantity"))
        return result["count"] or 0

    @property
    def is_empty(self):
        return not self.items.exists()


class CartItem(models.Model):
    cart = models.ForeignKey(
        Cart,
        on_delete=models.CASCADE,
        related_name="items",
    )
    product = models.ForeignKey(
        "catalog.Product",
        on_delete=models.CASCADE,
    )
    variant = models.ForeignKey(
        "catalog.ProductVariant",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    quantity = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Producto en carrito"
        verbose_name_plural = "Productos en carrito"
        unique_together = ("cart", "product", "variant")

    def __str__(self):
        return f"{self.quantity}x {self.product.name} en {self.cart}"

    @property
    def subtotal(self):
        price_extra = self.variant.price_extra if self.variant else 0
        return (self.product.base_price + price_extra) * self.quantity
