import pytest
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status

from apps.users.models import CustomUser, UserProfile
from apps.catalog.models import Category, Product, ProductVariant
from apps.cart.models import Cart, CartItem
from apps.orders.models import Order, OrderItem, Payment


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def user_client(db):
    user = CustomUser.objects.create_user(
        email="test@test.cl",
        password="testpass123",
        first_name="Test",
        last_name="User",
        phone="912345678",
        role="CLIENT",
    )
    client = APIClient()
    client.force_authenticate(user=user)
    return client


@pytest.fixture
def admin_client(db):
    admin = CustomUser.objects.create_user(
        email="admin@test.cl",
        password="admin123",
        first_name="Admin",
        last_name="Test",
        phone="912345678",
        role="ADMIN",
        is_staff=True,
    )
    client = APIClient()
    client.force_authenticate(user=admin)
    return client


@pytest.fixture
def category(db):
    return Category.objects.create(
        name="Test Category",
        slug="test-category",
        description="Test category description",
    )


@pytest.fixture
def product(db, category):
    return Product.objects.create(
        name="Test Product",
        slug="test-product",
        description="Test product description",
        short_desc="Test short description",
        base_price=10000,
        category=category,
        stock=100,
        unit="unidades",
        is_active=True,
    )


@pytest.fixture
def variant(db, product):
    return ProductVariant.objects.create(
        product=product, name="100 unidades", price_extra=0, stock=100
    )


class TestUserRegistration:
    def test_register_user_success(self, api_client, db):
        url = reverse("user-register")
        data = {
            "first_name": "Juan",
            "last_name": "Perez",
            "email": "juan@test.cl",
            "phone": "912345678",
            "password": "test123456",
            "password2": "test123456",
            "tipo_cliente": "PARTICULAR",
            "rut": "12.345.678-9",
            "ciudad": "Santiago",
            "direccion": "Calle Test 123",
            "region": "Metropolitana de Santiago",
        }
        response = api_client.post(url, data, format="json")
        assert response.status_code == status.HTTP_201_CREATED
        assert CustomUser.objects.filter(email="juan@test.cl").exists()
        assert UserProfile.objects.filter(user__email="juan@test.cl").exists()

    def test_register_user_password_mismatch(self, api_client, db):
        url = reverse("user-register")
        data = {
            "first_name": "Juan",
            "last_name": "Perez",
            "email": "juan@test.cl",
            "phone": "912345678",
            "password": "test123456",
            "password2": "different123",
            "tipo_cliente": "PARTICULAR",
            "rut": "12.345.678-9",
            "ciudad": "Santiago",
            "direccion": "Calle Test 123",
            "region": "Metropolitana de Santiago",
        }
        response = api_client.post(url, data, format="json")
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "password2" in response.data


class TestUserLogin:
    def test_login_success(self, api_client, db):
        CustomUser.objects.create_user(
            email="login@test.cl",
            password="test123456",
            first_name="Test",
            last_name="User",
            phone="912345678",
        )
        url = reverse("user-login")
        response = api_client.post(
            url, {"email": "login@test.cl", "password": "test123456"}, format="json"
        )
        assert response.status_code == status.HTTP_200_OK

    def test_login_invalid_credentials(self, api_client, db):
        url = reverse("user-login")
        response = api_client.post(
            url, {"email": "wrong@test.cl", "password": "wrong"}, format="json"
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_logout(self, user_client, db):
        url = reverse("user-logout")
        response = user_client.post(url)
        assert response.status_code == status.HTTP_200_OK


class TestUserProfile:
    def test_get_profile(self, user_client, db):
        url = reverse("user-me")
        response = user_client.get(url)
        assert response.status_code == status.HTTP_200_OK

    def test_update_profile(self, user_client, db):
        url = reverse("user-me")
        response = user_client.patch(url, {"first_name": "Updated"}, format="json")
        assert response.status_code == status.HTTP_200_OK


class TestCategory:
    def test_list_categories(self, api_client, db):
        url = reverse("category-list")
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK

    def test_create_category_admin(self, admin_client, db):
        url = reverse("category-list")
        response = admin_client.post(
            url,
            {
                "name": "New Category",
                "slug": "new-category",
                "description": "Description",
            },
            format="json",
        )
        assert response.status_code == status.HTTP_201_CREATED


class TestProduct:
    def test_list_products(self, api_client, product, db):
        url = reverse("product-list")
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) >= 1

    def test_filter_products_by_category(self, api_client, category, product, db):
        url = reverse("product-list")
        response = api_client.get(url, {"category": category.id})
        assert response.status_code == status.HTTP_200_OK

    def test_product_detail(self, api_client, product, db):
        url = reverse("product-detail", kwargs={"slug": product.slug})
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data["name"] == product.name


class TestCart:
    def test_get_cart_empty(self, user_client, db):
        url = reverse("cart:cart")
        response = user_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data.get("items", [])) == 0

    def test_add_to_cart(self, user_client, product, variant, db):
        url = reverse("cart:add_to_cart")
        response = user_client.post(
            url,
            {"product_id": product.id, "variant_id": variant.id, "quantity": 2},
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK

    def test_remove_from_cart(self, user, product, variant, db):
        cart = Cart.objects.create(user=user, is_active=True)
        CartItem.objects.create(cart=cart, product=product, variant=variant, quantity=1)

        url = reverse("cart:remove_item", kwargs={"pk": cart.items.first().id})
        client = APIClient()
        client.force_authenticate(user=user)
        response = client.delete(url)
        assert response.status_code in [status.HTTP_204_NO_CONTENT, status.HTTP_200_OK]


class TestOrder:
    def test_create_order(self, user_client, product, variant, db):
        cart = Cart.objects.create(user=user_client.user, is_active=True)
        CartItem.objects.create(cart=cart, product=product, variant=variant, quantity=2)

        url = reverse("order-create")
        response = user_client.post(
            url,
            {
                "shipping_name": "Test User",
                "shipping_email": "test@test.cl",
                "shipping_phone": "912345678",
                "shipping_address": "Test Address 123",
                "shipping_city": "Santiago",
                "shipping_region": "Metropolitana de Santiago",
                "payment_method": "CASH",
            },
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED
        assert Order.objects.filter(user=user_client.user).exists()

    def test_create_order_empty_cart(self, user_client, db):
        url = reverse("order-create")
        response = user_client.post(
            url,
            {
                "shipping_name": "Test User",
                "shipping_email": "test@test.cl",
                "shipping_phone": "912345678",
                "shipping_address": "Test Address",
                "shipping_city": "Santiago",
                "shipping_region": "Metropolitana de Santiago",
                "payment_method": "CASH",
            },
            format="json",
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_list_orders(self, user_client, db):
        url = reverse("my-orders")
        response = user_client.get(url)
        assert response.status_code == status.HTTP_200_OK


class TestStock:
    def test_stock_decreases_on_order(self, user_client, product, variant, db):
        initial_stock = product.stock

        cart = Cart.objects.create(user=user_client.user, is_active=True)
        CartItem.objects.create(cart=cart, product=product, variant=variant, quantity=5)

        url = reverse("order-create")
        user_client.post(
            url,
            {
                "shipping_name": "Test User",
                "shipping_email": "test@test.cl",
                "shipping_phone": "912345678",
                "shipping_address": "Test Address",
                "shipping_city": "Santiago",
                "shipping_region": "Metropolitana de Santiago",
                "payment_method": "CASH",
            },
            format="json",
        )

        product.refresh_from_db()
        assert product.stock == initial_stock - 5


class TestPaymentMethods:
    def test_order_with_cash(self, user_client, product, variant, db):
        cart = Cart.objects.create(user=user_client.user, is_active=True)
        CartItem.objects.create(cart=cart, product=product, variant=variant, quantity=1)

        url = reverse("order-create")
        response = user_client.post(
            url,
            {
                "shipping_name": "Test User",
                "shipping_email": "test@test.cl",
                "shipping_phone": "912345678",
                "shipping_address": "Test Address",
                "shipping_city": "Santiago",
                "shipping_region": "Metropolitana de Santiago",
                "payment_method": "CASH",
            },
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED
        order = Order.objects.first()
        payment = Payment.objects.get(order=order)
        assert payment.method == "CASH"

    def test_order_with_transfer(self, user_client, product, variant, db):
        cart = Cart.objects.create(user=user_client.user, is_active=True)
        CartItem.objects.create(cart=cart, product=product, variant=variant, quantity=1)

        url = reverse("order-create")
        response = user_client.post(
            url,
            {
                "shipping_name": "Test User",
                "shipping_email": "test@test.cl",
                "shipping_phone": "912345678",
                "shipping_address": "Test Address",
                "shipping_city": "Santiago",
                "shipping_region": "Metropolitana de Santiago",
                "payment_method": "TRANSFER",
            },
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED
        order = Order.objects.first()
        payment = Payment.objects.get(order=order)
        assert payment.method == "TRANSFER"
