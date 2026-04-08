from django.urls import path

from apps.orders.views import (
    CreateOrderView,
    MyOrderDetailView,
    MyOrdersView,
    OrderDetailView,
    UploadReceiptView,
)

urlpatterns = [
    path("create/", CreateOrderView.as_view(), name="order-create"),
    path("my-orders/", MyOrdersView.as_view(), name="my-orders"),
    path("my-orders/<int:pk>/", MyOrderDetailView.as_view(), name="my-order-detail"),
    path("<int:pk>/", OrderDetailView.as_view(), name="order-detail"),
    path("upload-receipt/", UploadReceiptView.as_view(), name="upload-receipt"),
]
