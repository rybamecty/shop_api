"""
Тесты для API продуктов
"""
import pytest
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from shop.models import Category, Subcategory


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
