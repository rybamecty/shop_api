from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from .models import Cart, CartItem
from shop.models import Product
from .serializers import (
    CartSerializer,
    CartItemSerializer,
    AddToCartSerializer,
    UpdateCartItemSerializer
)


class CartViewSet(viewsets.ViewSet):
    """
    ViewSet для управления корзиной

    list: Просмотр корзины
    add_item: Добавить товар в корзину
    update_item: Изменить количество товара
    remove_item: Удалить товар из корзины
    clear: Очистить корзину
    """
    permission_classes = [permissions.IsAuthenticated]

    def get_cart(self):
        """Получение или создание корзины пользователя"""
        cart, created = Cart.objects.get_or_create(user=self.request.user)
        return cart

    def list(self, request):
        """Получение содержимого корзины"""
        cart = self.get_cart()
        serializer = CartSerializer(cart)
        return Response(serializer.data)

    @action(detail=False, methods=['post'])
    def add_item(self, request):
        """
        Добавление товара в корзину

        Параметры:
        - product_id: ID продукта
        - quantity: количество (по умолчанию 1)
        """
        serializer = AddToCartSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        cart = self.get_cart()
        product = get_object_or_404(Product, id=serializer.validated_data['product_id'])
        quantity = serializer.validated_data['quantity']

        # Проверяем наличие товара на складе
        if product.stock < quantity:
            return Response(
                {'error': f'Недостаточно товара на складе. Доступно: {product.stock}'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Проверяем, есть ли уже товар в корзине
        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            defaults={'quantity': quantity}
        )

        if not created:
            # Если товар уже есть, проверяем общее количество
            new_quantity = cart_item.quantity + quantity
            if product.stock < new_quantity:
                return Response(
                    {'error': f'Недостаточно товара на складе. Доступно: {product.stock}, в корзине: {cart_item.quantity}'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            cart_item.quantity = new_quantity
            cart_item.save()

        item_serializer = CartItemSerializer(cart_item)
        return Response(
            item_serializer.data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK
        )

    @action(detail=False, methods=['patch'], url_path='update_item/(?P<item_id>[^/.]+)')
    def update_item(self, request, item_id=None):
        """
        Изменение количества товара в корзине

        Параметры:
        - quantity: новое количество
        """
        cart = self.get_cart()
        cart_item = get_object_or_404(CartItem, id=item_id, cart=cart)

        serializer = UpdateCartItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        new_quantity = serializer.validated_data['quantity']

        # Проверяем наличие товара на складе
        if cart_item.product.stock < new_quantity:
            return Response(
                {'error': f'Недостаточно товара на складе. Доступно: {cart_item.product.stock}'},
                status=status.HTTP_400_BAD_REQUEST
            )

        cart_item.quantity = new_quantity
        cart_item.save()

        item_serializer = CartItemSerializer(cart_item)
        return Response(item_serializer.data)

    @action(detail=False, methods=['delete'], url_path='remove_item/(?P<item_id>[^/.]+)')
    def remove_item(self, request, item_id=None):
        """Удаление товара из корзины"""
        cart = self.get_cart()
        cart_item = get_object_or_404(CartItem, id=item_id, cart=cart)
        cart_item.delete()

        return Response(
            {'message': 'Товар удален из корзины'},
            status=status.HTTP_204_NO_CONTENT
        )

    @action(detail=False, methods=['delete'])
    def clear(self, request):
        """Очистка корзины"""
        cart = self.get_cart()
        cart.clear()

        return Response(
            {'message': 'Корзина очищена'},
            status=status.HTTP_204_NO_CONTENT
        )
