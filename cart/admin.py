from django.contrib import admin
from .models import Cart, CartItem


class CartItemInline(admin.TabularInline):
    """Inline для элементов корзины"""
    model = CartItem
    extra = 0
    fields = ['product', 'quantity', 'total_price']
    readonly_fields = ['total_price']

    def total_price(self, obj):
        """Отображение общей стоимости позиции"""
        return obj.total_price
    total_price.short_description = 'Сумма'


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    """Админка для корзин"""
    list_display = ['user', 'total_items', 'total_price', 'updated_at']
    search_fields = ['user__username']
    readonly_fields = ['created_at', 'updated_at', 'total_items', 'total_price']
    inlines = [CartItemInline]

    def total_items(self, obj):
        """Отображение общего количества товаров"""
        return obj.total_items
    total_items.short_description = 'Товаров'

    def total_price(self, obj):
        """Отображение общей стоимости"""
        return obj.total_price
    total_price.short_description = 'Сумма'


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    """Админка для элементов корзины"""
    list_display = ['cart', 'product', 'quantity', 'total_price', 'added_at']
    list_filter = ['cart__user']
    search_fields = ['product__name', 'cart__user__username']
    readonly_fields = ['added_at', 'total_price']

    def total_price(self, obj):
        """Отображение общей стоимости позиции"""
        return obj.total_price
    total_price.short_description = 'Сумма'
