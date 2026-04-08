from rest_framework import generics, permissions
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from .models import Category, Product
from .serializers import (
    CategoryListSerializer,
    CategoryDetailSerializer,
    ProductListSerializer,
    ProductDetailSerializer,
    ProductCreateSerializer,
)
from .filters import ProductFilter
from apps.dashboard.permissions import IsAdminRole


class CategoryListView(generics.ListAPIView):
    queryset = Category.objects.filter(is_active=True)
    serializer_class = CategoryListSerializer


class CategoryDetailView(generics.RetrieveAPIView):
    queryset = Category.objects.filter(is_active=True)
    lookup_field = "slug"
    serializer_class = CategoryDetailSerializer

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        products = Product.active.filter(
            category__in=[instance] + list(instance.subcategories.all())
        )
        products_data = ProductListSerializer(products, many=True).data
        data = serializer.data
        data["products"] = products_data
        return Response(data)


class ProductListView(generics.ListAPIView):
    serializer_class = ProductListSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = ProductFilter
    search_fields = ["name", "description", "tags"]
    ordering_fields = ["base_price", "name", "created_at"]
    ordering = ["-created_at"]

    def get_queryset(self):
        return Product.active.select_related("category").prefetch_related("images")


class ProductDetailView(generics.RetrieveAPIView):
    queryset = Product.active.select_related("category").prefetch_related(
        "images", "variants"
    )
    lookup_field = "slug"
    serializer_class = ProductDetailSerializer


class ProductRetrieveByIdView(generics.RetrieveAPIView):
    queryset = Product.objects.select_related("category").prefetch_related(
        "images", "variants"
    )
    lookup_field = "pk"
    serializer_class = ProductDetailSerializer


class FeaturedProductsView(generics.ListAPIView):
    serializer_class = ProductListSerializer

    def get_queryset(self):
        return (
            Product.active.filter(is_featured=True)
            .select_related("category")
            .prefetch_related("images")[:8]
        )


class ProductCreateView(generics.CreateAPIView):
    serializer_class = ProductCreateSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdminRole]

    def get_parser_classes(self):
        from rest_framework.parsers import MultiPartParser, FormParser

        return [MultiPartParser, FormParser]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        product = serializer.instance
        return Response(
            {
                "message": "Producto creado exitosamente",
                "product": {
                    "id": product.id,
                    "name": product.name,
                    "category": product.category.name
                    if product.category
                    else "Sin categoria",
                    "base_price": float(product.base_price),
                    "stock": product.stock,
                    "unit": product.unit,
                    "is_featured": product.is_featured,
                    "is_active": product.is_active,
                },
            },
            status=201,
        )
