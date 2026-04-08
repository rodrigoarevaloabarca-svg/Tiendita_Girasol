from django.urls import path
from .views import (
    CategoryListView,
    CategoryDetailView,
    ProductListView,
    ProductDetailView,
    ProductRetrieveByIdView,
    FeaturedProductsView,
    ProductCreateView,
)

urlpatterns = [
    path("categories/", CategoryListView.as_view(), name="category-list"),
    path(
        "categories/<slug:slug>/", CategoryDetailView.as_view(), name="category-detail"
    ),
    path("products/", ProductListView.as_view(), name="product-list"),
    path("products/create/", ProductCreateView.as_view(), name="product-create"),
    path(
        "products/<int:pk>/", ProductRetrieveByIdView.as_view(), name="product-retrieve"
    ),
    path("products/<slug:slug>/", ProductDetailView.as_view(), name="product-detail"),
    path("featured/", FeaturedProductsView.as_view(), name="featured-products"),
]
