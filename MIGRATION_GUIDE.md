# Руководство по применению миграций

После внесения всех изменений необходимо выполнить следующие шаги:

## 1. Создание и применение миграций

```bash
# Создать миграции
python manage.py makemigrations

# Применить миграции
python manage.py migrate
```

## 2. Запуск тестов

```bash
# Запустить все тесты
pytest

# Запустить с coverage
pytest --cov=shop --cov=cart

# Запустить конкретные тесты
pytest tests/test_products.py
pytest tests/test_cart.py
```

## 3. Management команда для очистки старых корзин

```bash
# Очистить корзины старше 30 дней (по умолчанию)
python manage.py cleanup_old_carts

# Очистить корзины старше 60 дней
python manage.py cleanup_old_carts --days=60
```

## 4. Обновление фикстур (опционально)

Если нужно обновить тестовые данные с новыми полями:

```bash
# Экспорт данных
python manage.py dumpdata shop cart --indent 2 > fixtures/initial_data.json
```

## 5. Docker

```bash
# Запуск с Docker Compose
docker-compose up --build

# Миграции в Docker
docker-compose exec web python manage.py migrate

# Создание суперпользователя в Docker
docker-compose exec web python manage.py createsuperuser
```

## Изменения в моделях

### Product
- Добавлено поле `description` (TextField, blank=True)
- Добавлено поле `stock` (PositiveIntegerField, default=0)
- Добавлена валидация цены (MinValueValidator(0.01))
- Добавлены индексы для оптимизации
- Добавлено свойство `in_stock`

### Category, Subcategory, Product
- Исправлена генерация slug для кириллических названий (транслитерация)

### ProductImage
- Исправлена бесконечная рекурсия в методе save()
- Добавлена обработка ошибок при создании миниатюр

## Новые зависимости

- `transliterate==1.10.2` - для транслитерации кириллицы в slug
- `django-cors-headers==4.3.1` - для CORS
- `pytest-cov==4.1.0` - для coverage тестов
- `gunicorn==21.2.0` - для production
- `psycopg2-binary==2.9.9` - для PostgreSQL

```bash
pip install -r requirements.txt
```
