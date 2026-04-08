#!/usr/bin/env python
"""
Script to create test data: 1 admin, 2 clients, and 10 products
Run with: python manage.py shell < create_test_data.py
"""

import os
import sys
import django

script_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(script_dir)
sys.path.insert(0, project_root)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")
django.setup()

from django.contrib.auth import get_user_model
from apps.catalog.models import Category, Product, ProductImage, ProductVariant
from apps.users.models import UserProfile
from apps.orders.models import Order, OrderItem, Payment

User = get_user_model()


def create_users():
    print("\n=== Creating Users ===")

    # Admin user
    admin, created = User.objects.get_or_create(
        email="admin@girasol.cl",
        defaults={
            "first_name": "Admin",
            "last_name": "Girasol",
            "phone": "912345678",
            "role": "ADMIN",
            "is_staff": True,
            "is_active": True,
        },
    )
    if created:
        admin.set_password("admin123")
        admin.save()
        print("[+] Admin created: admin@girasol.cl / admin123")
    else:
        print("[-] Admin already exists: admin@girasol.cl")

    # Client 1
    client1, created = User.objects.get_or_create(
        email="cliente1@test.cl",
        defaults={
            "first_name": "Juan",
            "last_name": "Pérez",
            "phone": "987654321",
            "role": "CLIENT",
        },
    )
    if created:
        client1.set_password("cliente123")
        client1.save()
        UserProfile.objects.update_or_create(
            user=client1,
            defaults={
                "tipo_cliente": "EMPRESA",
                "empresa": "Imprenta Pérez",
                "rut": "76.123.456-7",
                "ciudad": "Santiago",
                "direccion": "Av. Libert Bernardo O'Higgins 1449",
                "region": "Metropolitana de Santiago",
            },
        )
        print("[+] Client 1 created: cliente1@test.cl / cliente123")
    else:
        print("[-] Client 1 already exists: cliente1@test.cl")

    # Client 2
    client2, created = User.objects.get_or_create(
        email="cliente2@test.cl",
        defaults={
            "first_name": "María",
            "last_name": "González",
            "phone": "956789123",
            "role": "CLIENT",
        },
    )
    if created:
        client2.set_password("cliente123")
        client2.save()
        UserProfile.objects.update_or_create(
            user=client2,
            defaults={
                "tipo_cliente": "PARTICULAR",
                "rut": "12.345.678-9",
                "ciudad": "Valparaíso",
                "direccion": "Calle Viana 45",
                "region": "Valparaíso",
            },
        )
        print("[+] Client 2 created: cliente2@test.cl / cliente123")
    else:
        print("[-] Client 2 already exists: cliente2@test.cl")

    return [admin, client1, client2]


def create_categories():
    print("\n=== Creating Categories ===")

    categories_data = [
        {
            "name": "Tarjetas de Visita",
            "slug": "tarjetas-de-visita",
            "description": "Tarjetas personales y profesionales",
        },
        {
            "name": "Volantes",
            "slug": "volantes",
            "description": "Volantes publicitarios",
        },
        {"name": "Flyers", "slug": "flyers", "description": "Flyers promocionales"},
        {
            "name": "Folletos",
            "slug": "folletos",
            "description": "Folletos informativos",
        },
        {
            "name": "Calcomanías",
            "slug": "calcomanias",
            "description": "Stickers y calcomanías",
        },
        {"name": "Banner", "slug": "banner", "description": "Banners publicitarios"},
    ]

    categories = []
    for cat_data in categories_data:
        cat, created = Category.objects.get_or_create(
            slug=cat_data["slug"],
            defaults={
                "name": cat_data["name"],
                "description": cat_data["description"],
            },
        )
        categories.append(cat)
        status = "[+]" if created else "[-]"
        print(f"{status} Category: {cat.name}")

    return categories


def create_products(categories):
    print("\n=== Creating Products ===")

    from django.utils.text import slugify

    products_data = [
        {
            "name": "Tarjetas de Visita - Basic",
            "description": "Tarjetas de visita basico en papel cache 300gr. Tamano 9x5.5cm. Impresion full color una cara.",
            "short_desc": "Tarjetas de visita basico couché 300gr",
            "base_price": 15000,
            "category": categories[0],
            "stock": 100,
            "unit": "unidades",
            "variants": [
                {"name": "100 unidades", "price_extra": 0},
                {"name": "500 unidades", "price_extra": 25000},
                {"name": "1000 unidades", "price_extra": 40000},
            ],
        },
        {
            "name": "Tarjetas de Visita - Premium",
            "description": "Tarjetas de visita premium en papel opalina 350gr con laminado soft-touch. Tamano 9x5.5cm.",
            "short_desc": "Tarjetas premium opalina 350gr con laminado",
            "base_price": 35000,
            "category": categories[0],
            "stock": 50,
            "unit": "unidades",
            "variants": [
                {"name": "100 unidades", "price_modifier": 0},
                {"name": "500 unidades", "price_modifier": 45000},
                {"name": "1000 unidades", "price_modifier": 80000},
            ],
        },
        {
            "name": "Volantes A5",
            "description": "Volantes tamano A5 (14.8x21cm) en papel cache 150gr. Impresion full color una cara.",
            "short_desc": "Volantes tamano A5 full color",
            "base_price": 25000,
            "category": categories[1],
            "stock": 200,
            "unit": "unidades",
            "variants": [
                {"name": "500 unidades", "price_modifier": 0},
                {"name": "1000 unidades", "price_modifier": 20000},
                {"name": "5000 unidades", "price_modifier": 60000},
            ],
        },
        {
            "name": "Volantes A4",
            "description": "Volantes tamano A4 (21x29.7cm) en papel cache 150gr. Ideal para promociones.",
            "short_desc": "Volantes tamano A4 promoci",
            "base_price": 35000,
            "category": categories[1],
            "stock": 150,
            "unit": "unidades",
            "variants": [
                {"name": "500 unidades", "price_modifier": 0},
                {"name": "1000 unidades", "price_modifier": 30000},
                {"name": "5000 unidades", "price_modifier": 90000},
            ],
        },
        {
            "name": "Flyers Cuarto de Carta",
            "description": "Flyers tamano cuarto de carta (A5) en papel cache 250gr con acabado brillante.",
            "short_desc": "Flyers A5 cache 250gr brillante",
            "base_price": 28000,
            "category": categories[2],
            "stock": 180,
            "unit": "unidades",
            "variants": [
                {"name": "250 unidades", "price_modifier": 0},
                {"name": "500 unidades", "price_modifier": 15000},
                {"name": "1000 unidades", "price_modifier": 35000},
            ],
        },
        {
            "name": "Folleto Triplicado",
            "description": "Folleto tamano A4 triplicado. Papel cache 150gr. Ideal para catalogos y menues.",
            "short_desc": "Folleto A4 triplicado para menus",
            "base_price": 45000,
            "category": categories[3],
            "stock": 100,
            "unit": "unidades",
            "variants": [
                {"name": "100 unidades", "price_modifier": 0},
                {"name": "500 unidades", "price_modifier": 60000},
                {"name": "1000 unidades", "price_modifier": 100000},
            ],
        },
        {
            "name": "Calcomanias Circulares",
            "description": "Calcomanias circulares en vinyl brillante resistente al agua. Diametro 5cm.",
            "short_desc": "Stickers circulares vinyl brillante",
            "base_price": 18000,
            "category": categories[4],
            "stock": 200,
            "unit": "unidades",
            "variants": [
                {"name": "50 unidades", "price_modifier": 0},
                {"name": "100 unidades", "price_modifier": 12000},
                {"name": "500 unidades", "price_modifier": 35000},
            ],
        },
        {
            "name": "Calcomanias Rectangulares",
            "description": "Calcomanias rectangulares en vinyl mate. Tamano 7x5cm. Perfectas para productos.",
            "short_desc": "Stickers rectangulares vinyl mate",
            "base_price": 20000,
            "category": categories[4],
            "stock": 150,
            "unit": "unidades",
            "variants": [
                {"name": "50 unidades", "price_modifier": 0},
                {"name": "100 unidades", "price_modifier": 15000},
                {"name": "500 unidades", "price_modifier": 40000},
            ],
        },
        {
            "name": "Banner de Vinil",
            "description": "Banner de vinil 440gr con ojetes cada 50cm. Resistente a la intemperie.",
            "short_desc": "Banner vinil 440gr resistente",
            "base_price": 55000,
            "category": categories[5],
            "stock": 30,
            "unit": "metros",
            "variants": [
                {"name": "1x1 metros", "price_modifier": 0},
                {"name": "2x1 metros", "price_modifier": 45000},
                {"name": "3x1 metros", "price_modifier": 90000},
            ],
        },
        {
            "name": "Roll Up Banner",
            "description": "Roll up banner profesional con base de aluminio. Incluye impresion y estuche.",
            "short_desc": "Roll up banner profesional alu",
            "base_price": 85000,
            "category": categories[5],
            "stock": 20,
            "unit": "unidades",
            "variants": [
                {"name": "80x200 cm", "price_modifier": 0},
                {"name": "100x200 cm", "price_modifier": 25000},
            ],
        },
    ]

    for prod_data in products_data:
        slug = slugify(prod_data["name"])
        product, created = Product.objects.get_or_create(
            slug=slug,
            defaults={
                "name": prod_data["name"],
                "description": prod_data["description"],
                "short_desc": prod_data["short_desc"],
                "base_price": prod_data["base_price"],
                "category": prod_data["category"],
                "stock": prod_data["stock"],
                "unit": prod_data["unit"],
                "is_active": True,
            },
        )

        if created:
            for variant_data in prod_data["variants"]:
                ProductVariant.objects.create(
                    product=product,
                    name=variant_data["name"],
                    price_extra=variant_data.get("price_modifier", 0),
                    stock=prod_data["stock"],
                )
            print(f"[+] Product created: {product.name}")
        else:
            print(f"[-] Product already exists: {prod_data['name']}")


def create_orders():
    print("\n=== Creating Test Orders ===")

    client1 = User.objects.filter(email="cliente1@test.cl").first()
    client2 = User.objects.filter(email="cliente2@test.cl").first()

    if not client1 or not client2:
        print("[-] Clients not found, skipping orders")
        return []

    products = Product.objects.all()[:6]

    orders_data = [
        {
            "user": client1,
            "status": "PENDING",
            "shipping_name": "Juan Pérez",
            "shipping_email": "cliente1@test.cl",
            "shipping_phone": "987654321",
            "shipping_rut": "76.123.456-7",
            "shipping_address": "Av. Libert Bernardo O'Higgins 1449",
            "shipping_city": "Santiago",
            "shipping_region": "Metropolitana de Santiago",
            "shipping_notes": "Entregar en portería",
            "items": [
                {"product": products[0], "quantity": 1, "variant": None},
                {"product": products[1], "quantity": 2, "variant": None},
            ],
            "payment_method": "TRANSFER",
        },
        {
            "user": client1,
            "status": "CONFIRMED",
            "shipping_name": "Juan Pérez",
            "shipping_email": "cliente1@test.cl",
            "shipping_phone": "987654321",
            "shipping_rut": "76.123.456-7",
            "shipping_address": "Av. Libert Bernardo O'Higgins 1449",
            "shipping_city": "Santiago",
            "shipping_region": "Metropolitana de Santiago",
            "items": [
                {"product": products[2], "quantity": 3, "variant": None},
            ],
            "payment_method": "CASH",
        },
        {
            "user": client2,
            "status": "PROCESSING",
            "shipping_name": "María González",
            "shipping_email": "cliente2@test.cl",
            "shipping_phone": "956789123",
            "shipping_rut": "12.345.678-9",
            "shipping_address": "Calle Viana 45",
            "shipping_city": "Valparaíso",
            "shipping_region": "Valparaíso",
            "items": [
                {"product": products[3], "quantity": 1, "variant": None},
                {"product": products[4], "quantity": 5, "variant": None},
            ],
            "payment_method": "CASH",
        },
        {
            "user": client2,
            "status": "SHIPPED",
            "shipping_name": "María González",
            "shipping_email": "cliente2@test.cl",
            "shipping_phone": "956789123",
            "shipping_rut": "12.345.678-9",
            "shipping_address": "Calle Viana 45",
            "shipping_city": "Valparaíso",
            "shipping_region": "Valparaíso",
            "items": [
                {"product": products[5], "quantity": 2, "variant": None},
            ],
            "payment_method": "TRANSFER",
        },
        {
            "user": client1,
            "status": "DELIVERED",
            "shipping_name": "Juan Pérez",
            "shipping_email": "cliente1@test.cl",
            "shipping_phone": "987654321",
            "shipping_rut": "76.123.456-7",
            "shipping_address": "Av. Libert Bernardo O'Higgins 1449",
            "shipping_city": "Santiago",
            "shipping_region": "Metropolitana de Santiago",
            "items": [
                {"product": products[0], "quantity": 1, "variant": None},
            ],
            "payment_method": "CASH",
        },
    ]

    created_orders = []
    for order_data in orders_data:
        items_data = order_data.pop("items")
        payment_method = order_data.pop("payment_method")

        subtotal = sum(
            item["product"].base_price * item["quantity"] for item in items_data
        )
        shipping_cost = 0 if subtotal >= 50000 else 5000
        total = subtotal + shipping_cost

        order = Order.objects.create(
            **order_data,
            subtotal=subtotal,
            shipping_cost=shipping_cost,
            total_amount=total,
        )

        for item_data in items_data:
            product = item_data["product"]
            quantity = item_data["quantity"]
            OrderItem.objects.create(
                order=order,
                product=product,
                product_name=product.name,
                product_price=product.base_price,
                variant_name="",
                quantity=quantity,
                subtotal=product.base_price * quantity,
            )

        Payment.objects.create(
            order=order,
            method=payment_method,
            status="APPROVED"
            if order_data["status"]
            in ["CONFIRMED", "PROCESSING", "SHIPPED", "DELIVERED"]
            else "PENDING",
        )

        print(f"[+] Order created: {order.order_number} ({order.get_status_display()})")
        created_orders.append(order)

    return created_orders


def main():
    print("=" * 50)
    print("  CREATING TEST DATA FOR GIRASOL")
    print("=" * 50)

    users = create_users()
    categories = create_categories()
    create_products(categories)
    create_orders()

    print("\n" + "=" * 50)
    print("  TEST DATA CREATED SUCCESSFULLY!")
    print("=" * 50)
    print("\nLogin credentials:")
    print("  Admin:  admin@girasol.cl / admin123")
    print("  Client: cliente1@test.cl / cliente123")
    print("  Client: cliente2@test.cl / cliente123")
    print("\nTest orders created: 5 orders with different statuses")


if __name__ == "__main__":
    main()
