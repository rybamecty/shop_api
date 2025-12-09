from rest_framework import viewsets, permissions
from rest_framework.pagination import PageNumberPagination
from django_filters.rest_framework import DjangoFilterBackend
from .models import Category, Product
from .serializers import (
    CategorySerializer,
    ProductSerializer,
    ProductListSerializer
)


class StandardResultsSetPagination(PageNumberPagination):
    """Стандартная пагинация"""
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet для просмотра категорий с подкатегориями

    list: Получить список всех категорий с подкатегориями
    retrieve: Получить конкретную категорию с подкатегориями
    """
    queryset = Category.objects.prefetch_related('subcategories').all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = StandardResultsSetPagination


class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet для просмотра продуктов

    list: Получить список всех продуктов
    retrieve: Получить конкретный продукт
    """
    queryset = Product.objects.select_related(
        'subcategory',
        'subcategory__category'
    ).prefetch_related('images').all()
    permission_classes = [permissions.AllowAny]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['subcategory', 'subcategory__category']

    def get_serializer_class(self):
        """Выбор сериализатора в зависимости от действия"""
        if self.action == 'list':
            return ProductListSerializer
        return ProductSerializer
