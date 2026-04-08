from django.contrib.auth.signals import user_logged_in
from django.dispatch import receiver
from .models import Cart
from .services import merge_guest_cart


@receiver(user_logged_in)
def merge_user_cart_on_login(sender, request, user, **kwargs):
    session_key = request.session.session_key
    if not session_key:
        return

    try:
        guest_cart = Cart.objects.get(session_key=session_key, is_active=True)
    except Cart.DoesNotExist:
        return

    user_cart, _ = Cart.objects.get_or_create(user=user, is_active=True)

    if guest_cart.id != user_cart.id:
        merge_guest_cart(guest_cart, user_cart)
