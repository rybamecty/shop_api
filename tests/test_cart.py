"""
Тесты для API корзины
"""
import pytest
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework import status
from rest_framework.authtoken.models import Token
from cart.models import Cart, CartItem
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
def auth_client(api_client, user):
    """Авторизованный клиент с токеном"""
    token, created = Token.objects.get_or_create(user=user)
    api_client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')
    return api_client


@pytest.fixture
def product():
    """Создание тестового продукта"""
    category = Category.objects.create(name='Овощи', slug='vegetables')
    subcategory = Subcategory.objects.create(
        name='Корнеплоды',
        slug='root-vegetables',
        category=category
    )
    return Product.objects.create(
        name='Морковь',
        slug='carrot',
        subcategory=subcategory,
        price=80.00
    )


@pytest.fixture
def cart(user):
    """Создание корзины для пользователя"""
    return Cart.objects.create(user=user)


@pytest.mark.django_db
class TestCartAPI:
    """Тесты для API корзины"""

    def test_get_cart_unauthorized(self, api_client):
        """Тест доступа к корзине без авторизации (GET)"""
        url = '/api/cart/'
        response = api_client.get(url)

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_get_empty_cart(self, auth_client):
        """Тест получения пустой корзины (GET)"""
        url = '/api/cart/'
        response = auth_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert response.data['total_items'] == 0
        assert float(response.data['total_price']) == 0.0
        assert len(response.data['items']) == 0

    def test_add_item_to_cart(self, auth_client, product):
        """Тест добавления товара в корзину (POST)"""
        url = '/api/cart/add_item/'
        data = {
            'product_id': product.id,
            'quantity': 2
        }
        response = auth_client.post(url, data, format='json')

        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['product']['id'] == product.id
        assert response.data['quantity'] == 2
        assert float(response.data['total_price']) == 160.00

    def test_add_existing_item_increases_quantity(self, auth_client, product, cart):
        """Тест повторного добавления товара увеличивает количество"""
        # Добавляем товар первый раз
        CartItem.objects.create(cart=cart, product=product, quantity=1)

        url = '/api/cart/add_item/'
        data = {
            'product_id': product.id,
            'quantity': 3
        }
        response = auth_client.post(url, data, format='json')

        assert response.status_code == status.HTTP_200_OK
        assert response.data['quantity'] == 4  # 1 + 3

    def test_update_cart_item_quantity(self, auth_client, product, cart):
        """Тест изменения количества товара в корзине (PATCH)"""
        cart_item = CartItem.objects.create(cart=cart, product=product, quantity=2)

        url = f'/api/cart/update_item/{cart_item.id}/'
        data = {'quantity': 5}
        response = auth_client.patch(url, data, format='json')

        assert response.status_code == status.HTTP_200_OK
        assert response.data['quantity'] == 5
        assert float(response.data['total_price']) == 400.00

    def test_remove_item_from_cart(self, auth_client, product, cart):
        """Тест удаления товара из корзины (DELETE)"""
        cart_item = CartItem.objects.create(cart=cart, product=product, quantity=2)

        url = f'/api/cart/remove_item/{cart_item.id}/'
        response = auth_client.delete(url)

        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert not CartItem.objects.filter(id=cart_item.id).exists()

    def test_clear_cart(self, auth_client, product, cart):
        """Тест полной очистки корзины (DELETE)"""
        # Добавляем несколько товаров
        CartItem.objects.create(cart=cart, product=product, quantity=2)

        url = '/api/cart/clear/'
        response = auth_client.delete(url)

        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert cart.items.count() == 0

    def test_cart_total_calculations(self, auth_client, cart):
        """Тест расчета общей стоимости и количества"""
        # Создаем несколько продуктов
        category = Category.objects.create(name='Тест', slug='test')
        subcategory = Subcategory.objects.create(
            name='Тест', slug='test-sub', category=category
        )

        product1 = Product.objects.create(
            name='Товар 1', slug='item-1',
            subcategory=subcategory, price=100.00
        )
        product2 = Product.objects.create(
            name='Товар 2', slug='item-2',
            subcategory=subcategory, price=200.00
        )

        CartItem.objects.create(cart=cart, product=product1, quantity=2)
        CartItem.objects.create(cart=cart, product=product2, quantity=3)

        url = '/api/cart/'
        response = auth_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert response.data['total_items'] == 5  # 2 + 3
        assert float(response.data['total_price']) == 800.00  # 100*2 + 200*3

    def test_add_invalid_product(self, auth_client):
        """Тест добавления несуществующего продукта"""
        url = '/api/cart/add_item/'
        data = {
            'product_id': 99999,
            'quantity': 1
        }
        response = auth_client.post(url, data, format='json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_add_item_with_invalid_quantity(self, auth_client, product):
        """Тест добавления товара с неверным количеством"""
        url = '/api/cart/add_item/'
        data = {
            'product_id': product.id,
            'quantity': 0
        }
        response = auth_client.post(url, data, format='json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
class TestCartPermissions:
    """Тесты прав доступа к корзине"""

    def test_user_cannot_access_other_cart(self, api_client):
        """Тест: пользователь не может получить доступ к чужой корзине"""
        user1 = User.objects.create_user(username='user1', password='pass1')
        user2 = User.objects.create_user(username='user2', password='pass2')

        cart1 = Cart.objects.create(user=user1)

        # Авторизуемся как user2
        token2, created = Token.objects.get_or_create(user=user2)
        api_client.credentials(HTTP_AUTHORIZATION=f'Token {token2.key}')

        # Пытаемся получить корзину - должна создаться своя
        url = '/api/cart/'
        response = api_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        # У user2 должна быть своя пустая корзина
        assert Cart.objects.filter(user=user2).exists()
