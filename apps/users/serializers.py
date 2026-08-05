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
            'avatar_url',
            'balance',
            'referral_code',
            'referred_by',
            'bonus_stars',
            'discount_claimed',
            'role',
            'language',
            'theme',
            'created_at',
            'updated_at'
        )
        read_only_fields = ('created_at', 'updated_at', 'balance', 'bonus_stars')