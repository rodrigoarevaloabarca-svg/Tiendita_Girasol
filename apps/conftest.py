import pytest
from rest_framework.test import APIClient

from apps.users.models import CustomUser


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def user(db):
    user = CustomUser.objects.create_user(
        email="test@test.cl",
        password="testpass123",
        first_name="Test",
        last_name="User",
        phone="912345678",
        role="CLIENT",
    )
    return user


@pytest.fixture
def user_client(user):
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
def admin_client(db):
    from apps.users.models import CustomUser
    from rest_framework.test import APIClient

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
    from apps.catalog.models import Category

    return Category.objects.create(
        name="Test Category",
        slug="test-category",
        description="Test category description",
    )


@pytest.fixture
def product(db, category):
    from apps.catalog.models import Product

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
    from apps.catalog.models import ProductVariant

    return ProductVariant.objects.create(
        product=product, name="100 unidades", price_extra=0, stock=100
    )
