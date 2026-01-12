"""
Тесты для API продуктов
"""
import pytest
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework import status
from shop.models import Category, Subcategory, Product


@pytest.fixture
def api_client():
    """Клиент для API запросов"""
    return APIClient()


@pytest.fixture
def user():
    """Создание тестового пользователя"""
    return User.objects.create_user(
        username='testuser',
        password='testpass123',
        email='test@example.com'
    )


@pytest.fixture
def category():
    """Создание тестовой категории"""
    return Category.objects.create(
        name='Фрукты',
        slug='fruits'
    )


@pytest.fixture
def subcategory(category):
    """Создание тестовой подкатегории"""
    return Subcategory.objects.create(
        name='Цитрусовые',
        slug='citrus',
        category=category
    )


@pytest.fixture
def product(subcategory):
    """Создание тестового продукта"""
    return Product.objects.create(
        name='Апельсин',
        slug='apelsin',
        subcategory=subcategory,
        price=150.00,
        description='Свежие апельсины',
        stock=100
    )


@pytest.mark.django_db
class TestProductsAPI:
    """Тесты для API продуктов"""

    def test_get_products_list(self, api_client, product):
        """Тест получения списка продуктов"""
        url = '/api/v1/products/'
        response = api_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert 'results' in response.data
        assert len(response.data['results']) == 1
        assert response.data['results'][0]['name'] == 'Апельсин'

    def test_get_product_detail(self, api_client, product):
        """Тест получения детальной информации о продукте"""
        url = f'/api/v1/products/{product.id}/'
        response = api_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert response.data['name'] == 'Апельсин'
        assert float(response.data['price']) == 150.00
        assert response.data['stock'] == 100
        assert response.data['in_stock'] is True

    def test_product_filter_by_subcategory(self, api_client, product):
        """Тест фильтрации продуктов по подкатегории"""
        url = f'/api/v1/products/?subcategory={product.subcategory.id}'
        response = api_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data['results']) == 1

    def test_product_filter_by_category(self, api_client, product):
        """Тест фильтрации продуктов по категории"""
        url = f'/api/v1/products/?subcategory__category={product.subcategory.category.id}'
        response = api_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data['results']) == 1

    def test_product_out_of_stock(self, api_client, subcategory):
        """Тест отображения товара без остатка"""
        product = Product.objects.create(
            name='Лимон',
            slug='limon',
            subcategory=subcategory,
            price=100.00,
            stock=0
        )

        url = f'/api/v1/products/{product.id}/'
        response = api_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert response.data['in_stock'] is False


@pytest.mark.django_db
class TestCategoriesAPI:
    """Тесты для API категорий"""

    def test_get_categories_list(self, api_client, category, subcategory):
        """Тест получения списка категорий с подкатегориями"""
        url = '/api/v1/categories/'
        response = api_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert 'results' in response.data
        assert len(response.data['results']) == 1
        assert response.data['results'][0]['name'] == 'Фрукты'
        assert len(response.data['results'][0]['subcategories']) == 1

    def test_get_category_detail(self, api_client, category, subcategory):
        """Тест получения детальной информации о категории"""
        url = f'/api/v1/categories/{category.id}/'
        response = api_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert response.data['name'] == 'Фрукты'
        assert len(response.data['subcategories']) == 1
        assert response.data['subcategories'][0]['name'] == 'Цитрусовые'
