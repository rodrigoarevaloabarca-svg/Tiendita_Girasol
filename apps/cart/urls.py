from django.urls import path
from .views import (
    CartView,
    AddToCartView,
    UpdateCartItemView,
    RemoveCartItemView,
    ClearCartView,
)

app_name = "cart"

urlpatterns = [
    path("", CartView.as_view(), name="cart"),
    path("items/", AddToCartView.as_view(), name="add_to_cart"),
    path("items/<int:pk>/", UpdateCartItemView.as_view(), name="update_item"),
    path("items/<int:pk>/delete/", RemoveCartItemView.as_view(), name="remove_item"),
    path("clear/", ClearCartView.as_view(), name="clear_cart"),
]
