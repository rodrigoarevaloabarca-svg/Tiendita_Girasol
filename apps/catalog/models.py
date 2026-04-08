from django.db import models
from django.utils.text import slugify


class ProductActiveManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(is_active=True)


class Category(models.Model):
    name = models.CharField(max_length=200, verbose_name="nombre")
    slug = models.SlugField(max_length=200, unique=True)
    description = models.TextField(blank=True, default="", verbose_name="descripción")
    image = models.ImageField(upload_to="categories/", blank=True, null=True)
    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="subcategories",
        verbose_name="padre",
    )
    order = models.PositiveIntegerField(default=0, verbose_name="orden")
    is_active = models.BooleanField(default=True, verbose_name="activo")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "name"]
        verbose_name_plural = "Categorías"
        verbose_name = "Categoría"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    @property
    def product_count(self):
        return self.product_set.filter(is_active=True).count()


class Product(models.Model):
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="products",
        verbose_name="categoría",
    )
    name = models.CharField(max_length=300, verbose_name="nombre")
    slug = models.SlugField(max_length=300, unique=True)
    description = models.TextField(verbose_name="descripción")
    short_desc = models.CharField(max_length=300, verbose_name="descripción corta")
    base_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="precio base",
    )
    stock = models.PositiveIntegerField(default=0, verbose_name="stock")
    min_order = models.PositiveIntegerField(default=1, verbose_name="pedido mínimo")
    unit = models.CharField(max_length=50, verbose_name="unidad")
    is_active = models.BooleanField(default=True, verbose_name="activo")
    is_featured = models.BooleanField(default=False, verbose_name="destacado")
    tags = models.CharField(
        max_length=500, blank=True, default="", verbose_name="etiquetas"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = models.Manager()
    active = ProductActiveManager()

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "Productos"
        verbose_name = "Producto"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    @property
    def primary_image(self):
        img = self.images.filter(is_primary=True).first()
        return img if img else self.images.first()

    @property
    def in_stock(self):
        return self.stock > 0


class ProductImage(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="images",
        verbose_name="producto",
    )
    image = models.ImageField(
        upload_to="products/", blank=True, null=True, verbose_name="imagen"
    )
    image_url = models.URLField(blank=True, null=True, verbose_name="URL de imagen")
    alt_text = models.CharField(
        max_length=200, blank=True, default="", verbose_name="texto alternativo"
    )
    is_primary = models.BooleanField(default=False, verbose_name="principal")
    order = models.PositiveIntegerField(default=0, verbose_name="orden")

    class Meta:
        ordering = ["order"]
        verbose_name_plural = "Imágenes de producto"
        verbose_name = "Imagen de producto"

    def __str__(self):
        if self.image:
            return f"Imagen de {self.product.name}"
        return f"URL de {self.product.name}"

    @property
    def get_url(self):
        if self.image:
            return self.image.url
        return self.image_url


class ProductVariant(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="variants",
        verbose_name="producto",
    )
    name = models.CharField(max_length=200, verbose_name="nombre")
    price_extra = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name="precio adicional",
    )
    stock = models.PositiveIntegerField(default=0, verbose_name="stock")
    is_active = models.BooleanField(default=True, verbose_name="activo")

    class Meta:
        verbose_name_plural = "Variantes de producto"
        verbose_name = "Variante de producto"

    def __str__(self):
        return f"{self.name} ({self.product.name})"
