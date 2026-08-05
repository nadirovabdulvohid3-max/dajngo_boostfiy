from rest_framework import serializers
from .models import ReferralSettings, ReferralReward, ReferralRedemption

class ReferralSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReferralSettings
        fields = '__all__'


class ReferralRewardSerializer(serializers.ModelSerializer):
    referrer_username = serializers.ReadOnlyField(source='referrer.username')
    referred_username = serializers.ReadOnlyField(source='referred.username')

    class Meta:
        model = ReferralReward
        fields = (
            'id',
            'referrer',
            'referrer_username',
            'referred',
            'referred_username',
            'order_id',
            'bonus_stars',
            'kind',
            'created_at'
        )
        read_only_fields = ('created_at',)


class ReferralRedemptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReferralRedemption
        fields = (
            'id',
            'user',
            'username',
            'bonus_stars',
            'status',
            'tx_hash',
            'error',
            'created_at',
            'updated_at'
        )
        read_only_fields = ('created_at', 'updated_at', 'status', 'tx_hash', 'error')