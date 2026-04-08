from rest_framework import serializers
from .models import Cart, CartItem


class ProductImageSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    image = serializers.ImageField()
    alt_text = serializers.CharField(allow_blank=True, default="")
    is_primary = serializers.BooleanField()


class ProductInfoSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    slug = serializers.SlugField()
    base_price = serializers.SerializerMethodField()
    primary_image = serializers.SerializerMethodField()

    def get_base_price(self, obj):
        return int(obj.base_price)

    def get_primary_image(self, obj):
        img = obj.primary_image
        if img:
            return {"image": img.get_url}
        return None


class VariantInfoSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    price_extra = serializers.SerializerMethodField()

    def get_price_extra(self, obj):
        return int(obj.price_extra) if obj.price_extra else 0


class CartItemSerializer(serializers.ModelSerializer):
    product = ProductInfoSerializer(read_only=True)
    variant = VariantInfoSerializer(read_only=True)
    subtotal = serializers.SerializerMethodField()

    class Meta:
        model = CartItem
        fields = ["id", "product", "variant", "quantity", "subtotal"]

    def get_subtotal(self, obj):
        price_extra = float(obj.variant.price_extra) if obj.variant else 0
        return int((float(obj.product.base_price) + price_extra) * obj.quantity)


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    total = serializers.SerializerMethodField()
    item_count = serializers.SerializerMethodField()
    is_empty = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = ["id", "items", "total", "item_count", "is_empty"]

    def get_total(self, obj):
        total = 0
        for item in obj.items.all():
            price_extra = float(item.variant.price_extra) if item.variant else 0
            total += int((float(item.product.base_price) + price_extra) * item.quantity)
        return total

    def get_item_count(self, obj):
        return sum(item.quantity for item in obj.items.all())

    def get_is_empty(self, obj):
        return not obj.items.exists()


class AddToCartSerializer(serializers.Serializer):
    product_id = serializers.IntegerField()
    variant_id = serializers.IntegerField(required=False, allow_null=True)
    quantity = serializers.IntegerField(min_value=1, default=1)


class UpdateCartItemSerializer(serializers.Serializer):
    quantity = serializers.IntegerField(min_value=0)
