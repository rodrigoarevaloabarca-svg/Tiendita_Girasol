from django.urls import path
from .views_templates import (
    LandingPageView,
    CatalogListView,
    ProductDetailView,
)

urlpatterns = [
    path("", LandingPageView.as_view(), name="landing"),
    path("catalogo/", CatalogListView.as_view(), name="catalog_list"),
    path("producto/<slug:slug>/", ProductDetailView.as_view(), name="catalog_detail"),
]
