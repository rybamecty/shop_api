from rest_framework import serializers
from .models import Category, Subcategory, Product, ProductImage


class SubcategorySerializer(serializers.ModelSerializer):
    """Сериализатор подкатегории"""

    class Meta:
        model = Subcategory
        fields = ['id', 'name', 'slug', 'image']


class CategorySerializer(serializers.ModelSerializer):
    """Сериализатор категории со всеми подкатегориями"""
    subcategories = SubcategorySerializer(many=True, read_only=True)

    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'image', 'subcategories']


class ProductImageSerializer(serializers.ModelSerializer):
    """Сериализатор изображений продукта"""

    class Meta:
        model = ProductImage
        fields = ['id', 'image_small', 'image_medium', 'image_large']


class ProductSerializer(serializers.ModelSerializer):
    """Сериализатор продукта"""
    images = ProductImageSerializer(many=True, read_only=True)
    category = serializers.CharField(source='subcategory.category.name', read_only=True)
    subcategory_name = serializers.CharField(source='subcategory.name', read_only=True)
    in_stock = serializers.BooleanField(read_only=True)

    class Meta:
        model = Product
        fields = [
            'id',
            'name',
            'slug',
            'category',
            'subcategory_name',
            'subcategory',
            'price',
            'description',
            'stock',
            'in_stock',
            'images'
        ]
        read_only_fields = ['slug', 'in_stock']


class ProductListSerializer(serializers.ModelSerializer):
    """Упрощенный сериализатор для списка продуктов"""
    images = serializers.SerializerMethodField()
    category = serializers.CharField(source='subcategory.category.name', read_only=True)
    subcategory_name = serializers.CharField(source='subcategory.name', read_only=True)
    in_stock = serializers.BooleanField(read_only=True)

    class Meta:
        model = Product
        fields = [
            'id',
            'name',
            'slug',
            'category',
            'subcategory_name',
            'price',
            'stock',
            'in_stock',
            'images'
        ]

    def get_images(self, obj):
        """Получение списка изображений"""
        images = obj.images.all()
        return ProductImageSerializer(images, many=True).data
