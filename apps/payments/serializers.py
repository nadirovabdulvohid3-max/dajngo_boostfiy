from rest_framework import serializers
from .models import Payment

class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = (
            'id',
            'user',
            'amount',
            'provider',
            'provider_tx_id',
            'status',
            'created_at',
            'updated_at'
        )
        read_only_fields = ('created_at', 'updated_at', 'status', 'provider_tx_id')