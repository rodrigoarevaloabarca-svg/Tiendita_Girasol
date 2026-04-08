from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404

from apps.catalog.models import Product, ProductVariant
from .models import Cart, CartItem
from .serializers import (
    CartSerializer,
    AddToCartSerializer,
    UpdateCartItemSerializer,
    CartItemSerializer,
)
from .services import (
    get_or_create_cart,
    add_to_cart,
    update_cart_item,
    clear_cart,
)


class CartView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        cart = get_or_create_cart(request)
        serializer = CartSerializer(cart)
        return Response(serializer.data)


class AddToCartView(generics.CreateAPIView):
    serializer_class = AddToCartSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        cart = get_or_create_cart(request)
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        product = get_object_or_404(
            Product, id=serializer.validated_data["product_id"], is_active=True
        )
        variant_id = serializer.validated_data.get("variant_id")
        variant = None
        if variant_id:
            variant = get_object_or_404(ProductVariant, id=variant_id, is_active=True)
        quantity = serializer.validated_data["quantity"]

        try:
            item = add_to_cart(cart, product, variant, quantity)
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        cart_serializer = CartSerializer(cart)
        return Response(cart_serializer.data, status=status.HTTP_200_OK)


class UpdateCartItemView(generics.UpdateAPIView):
    serializer_class = UpdateCartItemSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        cart = get_or_create_cart(self.request)
        return CartItem.objects.filter(cart=cart)

    def partial_update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            updated_item = update_cart_item(
                instance, serializer.validated_data["quantity"]
            )
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        if updated_item is None:
            cart = get_or_create_cart(request)
            cart_serializer = CartSerializer(cart)
            return Response(cart_serializer.data)

        cart = get_or_create_cart(request)
        cart_serializer = CartSerializer(cart)
        return Response(cart_serializer.data)


class RemoveCartItemView(generics.DestroyAPIView):
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        cart = get_or_create_cart(self.request)
        return CartItem.objects.filter(cart=cart)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.delete()
        cart = get_or_create_cart(request)
        cart_serializer = CartSerializer(cart)
        return Response(cart_serializer.data)


class ClearCartView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        cart = get_or_create_cart(request)
        clear_cart(cart)
        cart_serializer = CartSerializer(cart)
        return Response(cart_serializer.data)
