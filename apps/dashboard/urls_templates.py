from django.urls import path

from apps.dashboard.views_templates import (
    AdminCustomersView,
    AdminCustomerDeleteView,
    AdminCustomerUpdateView,
    AdminCustomerToggleView,
    AdminDashboardView,
    AdminOrderDetailView,
    AdminOrdersView,
    AdminProductCreateView,
    AdminProductDeleteView,
    AdminProductToggleView,
    AdminProductUpdateView,
    AdminProductsView,
    AdminReceiptsView,
    AdminStockView,
)

urlpatterns = [
    path("", AdminDashboardView.as_view(), name="admin_dashboard"),
    path("products/", AdminProductsView.as_view(), name="admin_products"),
    path(
        "products/create/",
        AdminProductCreateView.as_view(),
        name="admin_product_create",
    ),
    path(
        "products/<int:pk>/edit/",
        AdminProductUpdateView.as_view(),
        name="admin_product_update",
    ),
    path(
        "products/<int:pk>/delete/",
        AdminProductDeleteView.as_view(),
        name="admin_product_delete",
    ),
    path(
        "products/<int:pk>/toggle/",
        AdminProductToggleView.as_view(),
        name="admin_product_toggle",
    ),
    path("orders/", AdminOrdersView.as_view(), name="admin_orders"),
    path(
        "orders/<str:order_number>/",
        AdminOrderDetailView.as_view(),
        name="admin_order_detail",
    ),
    path("customers/", AdminCustomersView.as_view(), name="admin_customers"),
    path(
        "customers/<int:pk>/edit/",
        AdminCustomerUpdateView.as_view(),
        name="admin_customer_update",
    ),
    path(
        "customers/<int:pk>/delete/",
        AdminCustomerDeleteView.as_view(),
        name="admin_customer_delete",
    ),
    path(
        "customers/<int:pk>/toggle/",
        AdminCustomerToggleView.as_view(),
        name="admin_customer_toggle",
    ),
    path("receipts/", AdminReceiptsView.as_view(), name="admin_receipts"),
    path("stock/", AdminStockView.as_view(), name="admin_stock"),
]
