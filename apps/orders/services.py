from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from apps.catalog.models import Product as ProductModel
from apps.orders.models import Order, OrderItem, Payment
from apps.orders.emails import send_order_confirmation_email


def create_order_from_cart(cart, shipping_data):
    subtotal = Decimal("0")
    items_data = []

    for cart_item in cart.items.select_related("product", "variant"):
        price_extra = cart_item.variant.price_extra if cart_item.variant else 0
        unit_price = cart_item.product.base_price + Decimal(str(price_extra))
        item_subtotal = unit_price * cart_item.quantity
        subtotal += item_subtotal

        items_data.append(
            {
                "product": cart_item.product,
                "product_name": cart_item.product.name,
                "product_price": unit_price,
                "variant_name": cart_item.variant.name if cart_item.variant else "",
                "quantity": cart_item.quantity,
                "subtotal": item_subtotal,
            }
        )

    shipping_cost = Decimal("0")
    total_amount = subtotal + shipping_cost

    with transaction.atomic():
        order = Order.objects.create(
            user=cart.user,
            shipping_name=shipping_data.get("shipping_name", ""),
            shipping_email=shipping_data.get("shipping_email", ""),
            shipping_phone=shipping_data.get("shipping_phone", ""),
            shipping_rut=shipping_data.get("shipping_rut", ""),
            shipping_address=shipping_data.get("shipping_address", ""),
            shipping_city=shipping_data.get("shipping_city", ""),
            shipping_region=shipping_data.get("shipping_region", ""),
            shipping_notes=shipping_data.get("shipping_notes", ""),
            design_files=shipping_data.get("design_files", []),
            subtotal=subtotal,
            shipping_cost=shipping_cost,
            total_amount=total_amount,
        )

        products_to_update = []
        order_items = []
        for item_data in items_data:
            product = item_data["product"]
            quantity = item_data["quantity"]
            product.stock = max(0, product.stock - quantity)
            products_to_update.append(product)
            order_items.append(OrderItem(order=order, **item_data))

        ProductModel.objects.bulk_update(products_to_update, ["stock", "updated_at"])
        OrderItem.objects.bulk_create(order_items)

        cart.is_active = False
        cart.save()

    send_order_confirmation_email(order)

    return order


def submit_transfer_receipt(payment, receipt_file):
    payment.receipt = receipt_file
    payment.status = "REVIEWING"
    payment.paid_at = timezone.now()
    payment.save()
    return payment


def verify_payment(payment, approved=True):
    if approved:
        payment.status = "APPROVED"
        payment.order.status = "CONFIRMED"
        payment.order.save()
    else:
        payment.status = "REJECTED"
    payment.save()
    return payment


def cancel_order(order):
    with transaction.atomic():
        order.status = "CANCELLED"
        order.save()

        for item in order.items.all():
            if item.product:
                item.product.stock += item.quantity
                item.product.save(update_fields=["stock", "updated_at"])

    return order
