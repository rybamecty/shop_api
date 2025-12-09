from django.urls import path
from .views import CartViewSet

urlpatterns = [
    path('cart/', CartViewSet.as_view({'get': 'list'}), name='cart-detail'),
    path('cart/add_item/',
         CartViewSet.as_view({'post': 'add_item'}), name='cart-add-item'),
    path('cart/update_item/<int:item_id>/',
         CartViewSet.as_view({'patch': 'update_item'}), name='cart-update-item'),
    path('cart/remove_item/<int:item_id>/',
         CartViewSet.as_view({'delete': 'remove_item'}), name='cart-remove-item'),
    path('cart/clear/', CartViewSet.as_view({'delete': 'clear'}), name='cart-clear'),
]
