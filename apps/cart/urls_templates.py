from django.urls import path
from .views_templates import CartTemplateView

urlpatterns = [
    path("", CartTemplateView.as_view(), name="cart_view"),
]
