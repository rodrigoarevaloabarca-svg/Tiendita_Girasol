from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, render
from django.db.models import Prefetch
from django.urls import reverse_lazy
from django.views.generic import DetailView, ListView, TemplateView

from apps.cart.models import Cart
from apps.orders.models import Order, OrderItem, Payment
from apps.users.models import UserProfile


class CheckoutView(LoginRequiredMixin, TemplateView):
    template_name = "orders/checkout.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        cart = (
            Cart.objects.filter(user=self.request.user, is_active=True)
            .prefetch_related("items")
            .first()
        )

        user = self.request.user
        profile = getattr(user, "profile", None)

        context["cart"] = cart
        context["cart_items"] = cart.items.all() if cart else []
        context["subtotal"] = cart.total if cart else 0
        context["step"] = self.request.GET.get("step", 1)

        context["user_first_name"] = user.first_name or ""
        context["user_last_name"] = user.last_name or ""
        context["user_email"] = user.email or ""
        context["user_phone"] = user.phone or ""

        context["user_address"] = (
            profile.direccion if profile and profile.direccion else ""
        )
        context["user_city"] = profile.ciudad if profile and profile.ciudad else ""
        context["user_company"] = profile.empresa if profile and profile.empresa else ""
        context["user_rut"] = profile.rut if profile and profile.rut else ""
        context["user_region"] = profile.region if profile and profile.region else ""

        return context


class MyOrdersView(LoginRequiredMixin, ListView):
    template_name = "orders/my_orders.html"
    context_object_name = "orders"

    def get_queryset(self):
        return (
            Order.objects.filter(user=self.request.user)
            .prefetch_related("items")
            .order_by("-created_at")
        )


class OrderDetailView(LoginRequiredMixin, DetailView):
    template_name = "orders/order_detail.html"
    context_object_name = "order"

    def get_object(self):
        order_number = self.kwargs.get("order_number")
        return get_object_or_404(
            Order.objects.filter(user=self.request.user), order_number=order_number
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        try:
            context["payment"] = self.object.payment
        except Payment.DoesNotExist:
            context["payment"] = None
        return context


class ShippingLabelView(DetailView):
    model = Order
    template_name = "orders/shipping_label.html"
    context_object_name = "order"
    slug_field = "order_number"
    slug_url_kwarg = "order_number"
