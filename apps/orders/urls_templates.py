from django.urls import path

from apps.orders.views_templates import (
    CheckoutView,
    MyOrdersView,
    OrderDetailView,
    ShippingLabelView,
)

urlpatterns = [
    path("checkout/", CheckoutView.as_view(), name="checkout"),
    path("mis-pedidos/", MyOrdersView.as_view(), name="my_orders"),
    path(
        "mis-pedidos/<str:order_number>/",
        OrderDetailView.as_view(),
        name="order_detail",
    ),
    path(
        "etiqueta/<str:order_number>/",
        ShippingLabelView.as_view(),
        name="shipping_label",
    ),
    path(
        "label/<str:order_number>/",
        ShippingLabelView.as_view(),
        name="public_shipping_label",
    ),
]
