from django.contrib import admin
from .models import Category, Subcategory, Product, ProductImage


class SubcategoryInline(admin.TabularInline):
    """Inline для подкатегорий в категории"""
    model = Subcategory
    extra = 1
    fields = ['name', 'slug', 'image']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Админка для категорий"""
    list_display = ['name', 'slug', 'created_at']
    search_fields = ['name']
    prepopulated_fields = {'slug': ('name',)}
    inlines = [SubcategoryInline]


@admin.register(Subcategory)
class SubcategoryAdmin(admin.ModelAdmin):
    """Админка для подкатегорий"""
    list_display = ['name', 'category', 'slug', 'created_at']
    list_filter = ['category']
    search_fields = ['name', 'category__name']
    prepopulated_fields = {'slug': ('name',)}


class ProductImageInline(admin.TabularInline):
    """Inline для изображений продукта"""
    model = ProductImage
    extra = 1
    fields = ['image']
    readonly_fields = ['image_small', 'image_medium', 'image_large']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Админка для продуктов"""
    list_display = ['name', 'subcategory', 'price', 'created_at']
    list_filter = ['subcategory__category', 'subcategory']
    search_fields = ['name']
    prepopulated_fields = {'slug': ('name',)}
    inlines = [ProductImageInline]

    def get_queryset(self, request):
        """Оптимизация запросов"""
        qs = super().get_queryset(request)
        return qs.select_related('subcategory', 'subcategory__category')


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    """Админка для изображений продуктов"""
    list_display = ['product', 'image']
    list_filter = ['product__subcategory__category']
    readonly_fields = ['image_small', 'image_medium', 'image_large']
