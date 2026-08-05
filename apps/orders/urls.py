from django.urls import path
from .views import OrderViewSet, OrderCancelView

urlpatterns = [
    path('orders', OrderViewSet.as_view({'get': 'list', 'post': 'create'}), name='orders_list_create'),
    path('orders/<str:pk>/cancel', OrderCancelView.as_view(), name='order_cancel'),
]