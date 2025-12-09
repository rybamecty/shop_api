from rest_framework import serializers
from .models import Cart, CartItem
from shop.serializers import ProductSerializer


class CartItemSerializer(serializers.ModelSerializer):
    """Сериализатор элемента корзины"""
    product = ProductSerializer(read_only=True)
    product_id = serializers.IntegerField(write_only=True)
    total_price = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        read_only=True
    )

    class Meta:
        model = CartItem
        fields = ['id', 'product', 'product_id', 'quantity', 'total_price']

    def validate_quantity(self, value):
        """Проверка количества"""
        if value < 1:
            raise serializers.ValidationError("Количество должно быть больше 0")
        return value


class CartSerializer(serializers.ModelSerializer):
    """Сериализатор корзины"""
    items = CartItemSerializer(many=True, read_only=True)
    total_items = serializers.IntegerField(read_only=True)
    total_price = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        read_only=True
    )

    class Meta:
        model = Cart
        fields = ['id', 'items', 'total_items', 'total_price', 'updated_at']


class AddToCartSerializer(serializers.Serializer):
    """Сериализатор для добавления товара в корзину"""
    product_id = serializers.IntegerField()
    quantity = serializers.IntegerField(default=1, min_value=1)

    def validate_product_id(self, value):
        """Проверка существования продукта"""
        from shop.models import Product

        if not Product.objects.filter(id=value).exists():
            raise serializers.ValidationError("Продукт не найден")
        return value


class UpdateCartItemSerializer(serializers.Serializer):
    """Сериализатор для изменения количества товара в корзине"""
    quantity = serializers.IntegerField(min_value=1)
