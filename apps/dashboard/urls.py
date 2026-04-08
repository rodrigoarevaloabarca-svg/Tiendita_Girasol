from django.urls import path

from apps.dashboard.views import (
    CustomerDetailView,
    CustomerListView,
    DashboardStatsView,
    ExportCSVView,
    OrderDetailView,
    OrderManageListView,
    ReceiptVerificationView,
    SalesChartView,
    StockManagementView,
    UpdateStockView,
    VerifyReceiptView,
)

urlpatterns = [
    path("stats/", DashboardStatsView.as_view(), name="dashboard-stats"),
    path("sales-chart/", SalesChartView.as_view(), name="sales-chart"),
    path("orders/", OrderManageListView.as_view(), name="admin-orders"),
    path("orders/<int:pk>/", OrderDetailView.as_view(), name="admin-order-detail"),
    path("customers/", CustomerListView.as_view(), name="admin-customers"),
    path(
        "customers/<int:pk>/",
        CustomerDetailView.as_view(),
        name="admin-customer-detail",
    ),
    path("stock/", StockManagementView.as_view(), name="admin-stock"),
    path("stock/<int:pk>/", UpdateStockView.as_view(), name="admin-update-stock"),
    path("receipts/", ReceiptVerificationView.as_view(), name="admin-receipts"),
    path(
        "receipts/<int:pk>/verify/",
        VerifyReceiptView.as_view(),
        name="admin-verify-receipt",
    ),
    path("export-csv/", ExportCSVView.as_view(), name="admin-export-csv"),
]
