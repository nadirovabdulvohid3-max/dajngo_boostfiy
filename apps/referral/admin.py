from django.contrib import admin
from .models import ReferralSettings, ReferralReward, ReferralRedemption

@admin.register(ReferralSettings)
class ReferralSettingsAdmin(admin.ModelAdmin):
    list_display = ('enabled', 'referral_discount_percent', 'stars_reward_per_100', 'premium_reward', 'minimum_redeem_stars')

@admin.register(ReferralReward)
class ReferralRewardAdmin(admin.ModelAdmin):
    list_display = ('id', 'referrer', 'referred', 'bonus_stars', 'kind', 'created_at')
    list_filter = ('kind', 'created_at')
    search_fields = ('referrer__username', 'referred__username', 'order__id')

@admin.register(ReferralRedemption)
class ReferralRedemptionAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'username', 'bonus_stars', 'status', 'tx_hash', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('username', 'tx_hash', 'user__telegram_id')
    readonly_fields = ('created_at', 'updated_at')