from rest_framework import viewsets, permissions
from .models import Category, ServiceType, Service
from .serializers import (
    CategorySerializer,
    ServiceTypeSerializer,
    ServiceSerializer
)


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.filter(is_active=True).order_by('order')
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]


class ServiceTypeViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ServiceType.objects.filter(is_active=True).order_by('order')
    serializer_class = ServiceTypeSerializer
    permission_classes = [permissions.AllowAny]


class ServiceViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Service.objects.filter(is_active=True)
    serializer_class = ServiceSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        queryset = super().get_queryset()
        category_id = self.request.query_params.get('categoryId')
        type_id = self.request.query_params.get('typeId')

        if category_id:
            queryset = queryset.filter(category_id=category_id)
        if type_id:
            queryset = queryset.filter(type_id=type_id)

        return queryset