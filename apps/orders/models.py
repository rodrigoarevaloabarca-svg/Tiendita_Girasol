from django.db import models, transaction
from django.utils import timezone


class Order(models.Model):
    STATUS_CHOICES = [
        ("PENDING", "Pendiente"),
        ("CONFIRMED", "Confirmado"),
        ("PROCESSING", "En Proceso"),
        ("SHIPPED", "Enviado"),
        ("DELIVERED", "Entregado"),
        ("CANCELLED", "Cancelado"),
    ]

    user = models.ForeignKey(
        "users.CustomUser",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="orders",
    )
    order_number = models.CharField(max_length=20, unique=True, editable=False)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="PENDING",
    )
    shipping_name = models.CharField(max_length=200)
    shipping_email = models.EmailField()
    shipping_phone = models.CharField(max_length=20)
    shipping_rut = models.CharField(max_length=15, blank=True, default="")
    shipping_address = models.TextField()
    shipping_city = models.CharField(max_length=100)
    shipping_region = models.CharField(max_length=50, blank=True, default="")
    shipping_notes = models.TextField(blank=True, default="")
    design_files = models.JSONField(blank=True, default=list)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    shipping_cost = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Pedido"
        verbose_name_plural = "Pedidos"

    def __str__(self):
        return f"Pedido {self.order_number} - {self.get_status_display()}"

    def generate_order_number(self):
        if self.order_number:
            return self.order_number
        year = timezone.now().year
        prefix = f"GIR-{year}-"
        with transaction.atomic():
            last_order = (
                Order.objects.select_for_update()
                .filter(order_number__startswith=prefix)
                .order_by("-order_number")
                .first()
            )
            if last_order:
                last_seq = int(last_order.order_number.split("-")[-1])
                next_seq = last_seq + 1
            else:
                next_seq = 1
            self.order_number = f"{prefix}{next_seq:05d}"
        return self.order_number

    def save(self, *args, **kwargs):
        if not self.order_number:
            self.generate_order_number()
        super().save(*args, **kwargs)


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items",
    )
    product = models.ForeignKey(
        "catalog.Product",
        on_delete=models.SET_NULL,
        null=True,
    )
    product_name = models.CharField(max_length=200)
    product_price = models.DecimalField(max_digits=10, decimal_places=2)
    variant_name = models.CharField(max_length=100, blank=True, default="")
    quantity = models.PositiveIntegerField()
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        ordering = ["id"]
        verbose_name = "Ítem de pedido"
        verbose_name_plural = "Ítems de pedido"

    def __str__(self):
        return f"{self.quantity}x {self.product_name} en {self.order.order_number}"


class Payment(models.Model):
    PAYMENT_METHOD_CHOICES = [
        ("TRANSFER", "Transferencia Bancaria"),
        ("CASH", "Efectivo"),
    ]

    STATUS_CHOICES = [
        ("PENDING", "Pendiente"),
        ("REVIEWING", "En Revision"),
        ("APPROVED", "Aprobado"),
        ("REJECTED", "Rechazado"),
    ]

    order = models.OneToOneField(
        Order,
        on_delete=models.CASCADE,
        related_name="payment",
    )
    method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="PENDING",
    )
    receipt = models.ImageField(
        upload_to="payments/receipts/",
        null=True,
        blank=True,
    )
    paid_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Pago"
        verbose_name_plural = "Pagos"

    def __str__(self):
        return f"Pago {self.get_status_display()} - {self.order.order_number}"
