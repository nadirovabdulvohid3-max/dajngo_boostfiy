from rest_framework import serializers
from .models import Category, ServiceType, Service

class CategorySerializer(serializers.ModelSerializer):
    services_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Category
        fields = (
            'id',
            'name',
            'slug',
            'icon',
            'section',
            'badge',
            'is_active',
            'order',
            'services_count'
        )


class ServiceTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ServiceType
        fields = ('id', 'name', 'name_i18n', 'slug', 'order', 'is_active')


class ServiceSerializer(serializers.ModelSerializer):
    category_name = serializers.ReadOnlyField(source='category.name')
    type_name = serializers.ReadOnlyField(source='type.name')

    class Meta:
        model = Service
        fields = (
            'id',
            'provider',
            'provider_service_id',
            'category',
            'category_id',
            'category_name',
            'type_id',
            'type_name',
            'name',
            'name_i18n',
            'min',
            'max',
            'price',
            'margin_percentage',
            'average_time_minutes',
            'description',
            'description_i18n',
            'is_active'
        )