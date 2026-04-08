from rest_framework import serializers
from .models import Category, Product, ProductImage, ProductVariant


class CategoryListSerializer(serializers.ModelSerializer):
    product_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Category
        fields = ["id", "name", "slug", "image", "product_count"]


class CategoryDetailSerializer(serializers.ModelSerializer):
    subcategories = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ["id", "name", "slug", "description", "image", "subcategories"]

    def get_subcategories(self, obj):
        subs = obj.subcategories.filter(is_active=True)
        return CategoryListSerializer(subs, many=True).data


class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ["id", "image", "alt_text", "is_primary", "order"]


class ProductVariantSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductVariant
        fields = ["id", "name", "price_extra", "stock"]


class ProductListSerializer(serializers.ModelSerializer):
    primary_image = serializers.SerializerMethodField()
    category_name = serializers.CharField(source="category.name", read_only=True)
    in_stock = serializers.BooleanField(read_only=True)

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "slug",
            "base_price",
            "primary_image",
            "category_name",
            "in_stock",
        ]

    def get_primary_image(self, obj):
        img = obj.primary_image
        if img:
            return ProductImageSerializer(img).data
        return None


class ProductDetailSerializer(serializers.ModelSerializer):
    images = ProductImageSerializer(many=True, read_only=True)
    variants = ProductVariantSerializer(many=True, read_only=True)
    category_name = serializers.CharField(source="category.name", read_only=True)
    category = serializers.SerializerMethodField()
    primary_image = serializers.SerializerMethodField()
    in_stock = serializers.BooleanField(read_only=True)

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "slug",
            "description",
            "short_desc",
            "base_price",
            "stock",
            "min_order",
            "unit",
            "is_active",
            "is_featured",
            "tags",
            "images",
            "variants",
            "category",
            "category_name",
            "primary_image",
            "in_stock",
            "created_at",
            "updated_at",
        ]

    def get_category(self, obj):
        if obj.category_id:
            return obj.category_id
        return None

    def get_primary_image(self, obj):
        images = list(obj.images.all())  # usa el prefetch cache
        img = next((i for i in images if i.is_primary), None) or (images[0] if images else None)
        if img:
            return ProductImageSerializer(img).data
        return None


class ProductCreateSerializer(serializers.ModelSerializer):
    image = serializers.ImageField(write_only=True, required=False)

    class Meta:
        model = Product
        fields = [
            "name",
            "category",
            "description",
            "short_desc",
            "base_price",
            "stock",
            "min_order",
            "unit",
            "is_active",
            "is_featured",
            "tags",
            "image",
        ]

    def create(self, validated_data):
        image = validated_data.pop("image", None)
        product = Product.objects.create(**validated_data)
        if image:
            ProductImage.objects.create(
                product=product,
                image=image,
                is_primary=True,
            )
        return product
