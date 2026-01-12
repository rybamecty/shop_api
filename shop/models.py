from django.db import models
from django.core.validators import MinValueValidator
from django.utils.text import slugify
from transliterate import translit
from PIL import Image
import os
import logging

logger = logging.getLogger(__name__)


class Category(models.Model):
    """Категория товаров"""
    name = models.CharField(max_length=200, verbose_name='Наименование')
    slug = models.SlugField(max_length=200, unique=True, verbose_name='Slug')
    image = models.ImageField(upload_to='categories/', verbose_name='Изображение')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
        ordering = ['name']
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['-created_at']),
        ]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            try:
                transliterated = translit(self.name, 'ru', reversed=True)
                self.slug = slugify(transliterated)
            except Exception:
                self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Subcategory(models.Model):
    """Подкатегория товаров"""
    name = models.CharField(max_length=200, verbose_name='Наименование')
    slug = models.SlugField(max_length=200, unique=True, verbose_name='Slug')
    image = models.ImageField(upload_to='categories/', verbose_name='Изображение')
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='subcategories',
        verbose_name='Родительская категория'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Подкатегория'
        verbose_name_plural = 'Подкатегории'
        ordering = ['name']
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['category']),
            models.Index(fields=['-created_at']),
        ]

    def __str__(self):
        return f"{self.category.name} → {self.name}"

    def save(self, *args, **kwargs):
        if not self.slug:
            try:
                transliterated = translit(self.name, 'ru', reversed=True)
                self.slug = slugify(transliterated)
            except Exception:
                self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Product(models.Model):
    """Продукт"""
    name = models.CharField(max_length=200, verbose_name='Наименование')
    slug = models.SlugField(max_length=200, unique=True, verbose_name='Slug')
    subcategory = models.ForeignKey(
        Subcategory,
        on_delete=models.CASCADE,
        related_name='products',
        verbose_name='Подкатегория'
    )
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Цена',
        validators=[MinValueValidator(0.01)]
    )
    description = models.TextField(
        blank=True,
        verbose_name='Описание'
    )
    stock = models.PositiveIntegerField(
        default=0,
        verbose_name='Остаток на складе'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Продукт'
        verbose_name_plural = 'Продукты'
        ordering = ['name']
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['subcategory']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['price']),
        ]

    def __str__(self):
        return self.name

    @property
    def category(self):
        """Получение родительской категории через подкатегорию"""
        return self.subcategory.category

    @property
    def in_stock(self):
        """Проверка наличия товара на складе"""
        return self.stock > 0

    def save(self, *args, **kwargs):
        if not self.slug:
            try:
                transliterated = translit(self.name, 'ru', reversed=True)
                self.slug = slugify(transliterated)
            except Exception:
                self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class ProductImage(models.Model):
    """Изображения продукта в 3-х размерах"""
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='images',
        verbose_name='Продукт'
    )
    image = models.ImageField(upload_to='products/',
                              verbose_name='Оригинальное изображение')
    image_small = models.ImageField(
        upload_to='products/small/', blank=True, verbose_name='Маленькое')
    image_medium = models.ImageField(
        upload_to='products/medium/', blank=True, verbose_name='Среднее')
    image_large = models.ImageField(
        upload_to='products/large/', blank=True, verbose_name='Большое')

    class Meta:
        verbose_name = 'Изображение продукта'
        verbose_name_plural = 'Изображения продуктов'

    def __str__(self):
        return f"Изображение для {self.product.name}"

    def save(self, *args, **kwargs):
        # Проверяем, не вызван ли save из _create_thumbnails
        creating_thumbnails = kwargs.pop('_creating_thumbnails', False)
        super().save(*args, **kwargs)

        # Создаем миниатюры только если это не вызов из _create_thumbnails
        if self.image and not creating_thumbnails:
            self._create_thumbnails()

    def _create_thumbnails(self):
        """Создание миниатюр изображений"""
        sizes = {
            'small': (100, 100),
            'medium': (300, 300),
            'large': (800, 800),
        }

        try:
            img = Image.open(self.image.path)
        except (IOError, OSError) as e:
            logger.error(f"Ошибка открытия изображения {self.image.path}: {e}")
            return

        for size_name, dimensions in sizes.items():
            try:
                img_copy = img.copy()
                img_copy.thumbnail(dimensions, Image.Resampling.LANCZOS)

                filename = os.path.basename(self.image.name)
                save_path = os.path.join('media', 'products', size_name, filename)

                os.makedirs(os.path.dirname(save_path), exist_ok=True)
                img_copy.save(save_path)

                if size_name == 'small':
                    self.image_small = f'products/small/{filename}'
                elif size_name == 'medium':
                    self.image_medium = f'products/medium/{filename}'
                elif size_name == 'large':
                    self.image_large = f'products/large/{filename}'
            except Exception as e:
                logger.error(f"Ошибка создания миниатюры {size_name} для {self.image.path}: {e}")

        # Используем флаг для предотвращения рекурсии
        super(ProductImage, self).save(
            update_fields=['image_small', 'image_medium', 'image_large'],
            _creating_thumbnails=True
        )
