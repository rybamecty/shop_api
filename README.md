# Shop API - API интернет-магазина продуктов

Django REST Framework приложение для управления интернет-магазином с категориями, продуктами и корзиной покупок.

## 📋 Описание функционала

### Категории и подкатегории
- ✅ Просмотр всех категорий с вложенными подкатегориями
- ✅ Пагинация списка категорий
- ✅ Управление через Django Admin

### Продукты
- ✅ Просмотр списка всех продуктов с пагинацией
- ✅ Детальная информация о продукте
- ✅ Изображения в 3-х размерах (small, medium, large)
- ✅ Фильтрация по категориям и подкатегориям
- ✅ Управление через Django Admin

### Корзина
- ✅ Добавление товаров в корзину
- ✅ Изменение количества товаров
- ✅ Удаление товаров из корзины
- ✅ Полная очистка корзины
- ✅ Подсчет общей стоимости и количества товаров
- ✅ Доступ только для авторизованных пользователей
- ✅ Изоляция корзин между пользователями

### Дополнительно
- ✅ Авторизация по токену (Token Authentication)
- ✅ Swagger документация API
- ✅ Автотесты (pytest)
- ✅ Фикстуры с тестовыми данными

## 🚀 Быстрый старт

### Предварительные требования
- Python 3.8+
- pip
- virtualenv (опционально)

### Установка

1. **Клонируйте репозиторий:**
```bash
git clone <your-repo-url>
cd shop_api
```

2. **Создайте и активируйте виртуальное окружение:**
```bash
python3 -m venv venv

# Linux/MacOS
source venv/bin/activate

# Windows
venv\Scripts\activate
```

3. **Установите зависимости:**
```bash
pip install -r requirements.txt
```

4. **Выполните миграции:**
```bash
python manage.py makemigrations
python manage.py migrate
```

5. **Загрузите тестовые данные:**
```bash
python manage.py loaddata fixtures/initial_data.json
```

6. **Создайте суперпользователя:**
```bash
python manage.py createsuperuser
```

7. **Запустите сервер разработки:**
```bash
python manage.py runserver
```

Приложение будет доступно по адресу: `http://127.0.0.1:8000/`

## 📚 API Endpoints

### Документация
- **Swagger UI**: `http://127.0.0.1:8000/swagger/`
- **ReDoc**: `http://127.0.0.1:8000/redoc/`
- **Django Admin**: `http://127.0.0.1:8000/admin/`

### Категории
```
GET /api/categories/          - Список всех категорий с подкатегориями
GET /api/categories/{id}/     - Детали категории
```

### Продукты
```
GET /api/products/            - Список всех продуктов
GET /api/products/{id}/       - Детали продукта
```

Параметры фильтрации:
- `?subcategory={id}` - фильтр по подкатегории
- `?subcategory__category={id}` - фильтр по категории

### Корзина (требуется авторизация)
```
GET    /api/cart/                     - Просмотр корзины
POST   /api/cart/add_item/            - Добавить товар
PATCH  /api/cart/update_item/{id}/    - Изменить количество
DELETE /api/cart/remove_item/{id}/    - Удалить товар
DELETE /api/cart/clear/               - Очистить корзину
```

### Авторизация
```
POST /api/auth/login/    - Получить токен
```

## 🔐 Авторизация

API использует Token Authentication. Для доступа к защищенным эндпоинтам (корзина) необходимо:

1. Получить токен (через Django Admin или создать программно)
2. Добавить заголовок в запросы:
```
Authorization: Token <ваш_токен>
```

### Пример получения токена (Python):
```python
from rest_framework.authtoken.models import Token
from django.contrib.auth.models import User

user = User.objects.get(username='your_username')
token, created = Token.objects.get_or_create(user=user)
print(f'Ваш токен: {token.key}')
```

## 🧪 Запуск тестов

```bash
# Запуск всех тестов
pytest

# Запуск конкретного файла
pytest tests/test_products.py

# Запуск с подробным выводом
pytest -v

# Запуск с покрытием кода
pytest --cov=shop --cov=cart
```

## 📁 Структура проекта

```
shop_api/
├── config/              # Настройки Django
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── shop/                # Приложение магазина
│   ├── models.py       # Category, Subcategory, Product, ProductImage
│   ├── serializers.py  # Сериализаторы DRF
│   ├── views.py        # ViewSets
│   ├── admin.py        # Админка
│   └── urls.py
├── cart/                # Приложение корзины
│   ├── models.py       # Cart, CartItem
│   ├── serializers.py
│   ├── views.py
│   ├── admin.py
│   └── urls.py
├── fixtures/            # Тестовые данные
│   └── initial_data.json
├── tests/               # Автотесты
│   ├── test_products.py
│   └── test_cart.py
├── media/               # Загруженные файлы
├── requirements.txt
└── README.md
```

## 🔧 Основные технологии

- **Django 4.2+** - Web framework
- **Django REST Framework** - REST API
- **Pillow** - Обработка изображений
- **drf-yasg** - Swagger/OpenAPI документация
- **pytest & pytest-django** - Тестирование
- **SQLite** - База данных (для разработки)

## 📝 Примеры использования API

### Получение списка категорий
```bash
curl http://127.0.0.1:8000/api/categories/
```

### Добавление товара в корзину
```bash
curl -X POST http://127.0.0.1:8000/api/cart/add_item/ \
  -H "Authorization: Token YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"product_id": 1, "quantity": 2}'
```

### Просмотр корзины
```bash
curl http://127.0.0.1:8000/api/cart/ \
  -H "Authorization: Token YOUR_TOKEN"
```

## 🎯 Задание 1: Последовательность чисел

В проекте также реализовано решение задачи:

Напишите программу, которая выводит n первых элементов последовательности 122333444455555… (число повторяется столько раз, чему оно равно).

Запуск:
```bash
python sequence_task.py
```

## 👥 Автор

Выполнено в рамках тестового задания для стажировки Backend Django Developer.
