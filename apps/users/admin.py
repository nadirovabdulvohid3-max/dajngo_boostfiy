from rest_framework import serializers
from .models import User

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            'id',
            'telegram_id',
            'username',
            'first_name',
            'last_name',
            'balance',
            'bonus_stars',
            'role',
            'language',
            'theme',
            'referral_code',
            'discount_claimed',
            'created_at'
        )
        read_only_fields = ('id', 'balance', 'bonus_stars', 'role', 'created_at')