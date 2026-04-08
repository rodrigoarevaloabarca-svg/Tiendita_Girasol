from django.db import transaction
from .models import Cart, CartItem


def get_or_create_cart(request):
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(
            user=request.user,
            is_active=True,
        )
    else:
        session_key = request.session.session_key
        if not session_key:
            request.session.create()
            session_key = request.session.session_key
            request.session.modified = True
        cart, _ = Cart.objects.get_or_create(
            session_key=session_key,
            is_active=True,
        )
    return cart


def add_to_cart(cart, product, variant=None, quantity=1):
    stock = variant.stock if variant else product.stock
    if stock < quantity:
        raise ValueError("Stock insuficiente")

    if quantity < product.min_order:
        raise ValueError(f"El pedido mínimo es {product.min_order}")

    with transaction.atomic():
        item, created = CartItem.objects.select_for_update().get_or_create(
            cart=cart,
            product=product,
            variant=variant,
            defaults={"quantity": quantity},
        )
        if not created:
            new_quantity = item.quantity + quantity
            if stock < new_quantity:
                raise ValueError("Stock insuficiente para la cantidad total")
            item.quantity = new_quantity
            item.save(update_fields=["quantity", "updated_at"])
        return item


def merge_guest_cart(guest_cart, user_cart):
    if not guest_cart or not user_cart:
        return

    with transaction.atomic():
        guest_items = guest_cart.items.all()
        for guest_item in guest_items:
            try:
                user_item = CartItem.objects.get(
                    cart=user_cart,
                    product=guest_item.product,
                    variant=guest_item.variant,
                )
                stock = (
                    guest_item.variant.stock
                    if guest_item.variant
                    else guest_item.product.stock
                )
                new_qty = user_item.quantity + guest_item.quantity
                if stock >= new_qty:
                    user_item.quantity = new_qty
                    user_item.save(update_fields=["quantity", "updated_at"])
            except CartItem.DoesNotExist:
                guest_item.cart = user_cart
                guest_item.save(update_fields=["cart"])

        guest_cart.is_active = False
        guest_cart.save(update_fields=["is_active", "updated_at"])


def update_cart_item(cart_item, quantity):
    if quantity <= 0:
        cart_item.delete()
        return None

    stock = cart_item.variant.stock if cart_item.variant else cart_item.product.stock
    if stock < quantity:
        raise ValueError("Stock insuficiente")

    min_order = cart_item.product.min_order
    if quantity < min_order:
        raise ValueError(f"El pedido mínimo es {min_order}")

    cart_item.quantity = quantity
    cart_item.save(update_fields=["quantity", "updated_at"])
    return cart_item


def clear_cart(cart):
    cart.items.all().delete()
