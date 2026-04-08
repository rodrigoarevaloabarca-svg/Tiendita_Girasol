import json
from django.views.generic import TemplateView
from django.core.serializers.json import DjangoJSONEncoder
from .services import get_or_create_cart
from .serializers import CartSerializer


class CartTemplateView(TemplateView):
    template_name = "cart/cart.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        cart = get_or_create_cart(self.request)
        cart_data = CartSerializer(cart).data
        context["cart"] = cart_data
        context["cart_json"] = json.dumps(cart_data, cls=DjangoJSONEncoder)
        return context
