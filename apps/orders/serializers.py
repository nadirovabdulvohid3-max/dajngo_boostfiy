from rest_framework import serializers
from .models import Order
from apps.catalog.serializers import ServiceSerializer

class OrderSerializer(serializers.ModelSerializer):
    service = ServiceSerializer(read_only=True)
    service_id = serializers.CharField(write_only=True)
    can_cancel = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = (
            'id',
            'user',
            'service',
            'service_id',
            'link',
            'quantity',
            'total_price',
            'original_price',
            'discount_percent',
            'discount_amount',
            'refunded_amount',
            'status',
            'provider_order_id',
            'can_cancel',
            'created_at',
            'updated_at'
        )
        read_only_fields = (
            'total_price',
            'original_price',
            'discount_percent',
            'discount_amount',
            'refunded_amount',
            'status',
            'provider_order_id',
            'created_at',
            'updated_at'
        )

    def get_can_cancel(self, obj):
        # TZ talabiga ko'ra: status pending/processing/in_progress va provider_order_id bor, fragment emas
        if obj.status in ['pending', 'processing', 'in_progress'] and obj.provider_order_id:
            if not str(obj.provider_order_id).startswith('fragment'):
                return True
        return False