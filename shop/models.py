from django.db import models
from django.utils.text import slugify
from PIL import Image
import os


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

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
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

    def __str__(self):
        return f"{self.category.name} → {self.name}"

    def save(self, *args, **kwargs):
        if not self.slug:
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
        verbose_name='Цена'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Продукт'
        verbose_name_plural = 'Продукты'
        ordering = ['name']

    def __str__(self):
        return self.name

    @property
    def category(self):
        """Получение родительской категории через подкатегорию"""
        return self.subcategory.category

    def save(self, *args, **kwargs):
        if not self.slug:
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
        super().save(*args, **kwargs)

        if self.image:
            self._create_thumbnails()

    def _create_thumbnails(self):
        """Создание миниатюр изображений"""
        sizes = {
            'small': (100, 100),
            'medium': (300, 300),
            'large': (800, 800),
        }

        img = Image.open(self.image.path)

        for size_name, dimensions in sizes.items():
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

        super().save(update_fields=['image_small', 'image_medium', 'image_large'])
