from django.db import models
from apps.users.models import User

class ReferralSettings(models.Model):
    id = models.CharField(max_length=50, primary_key=True, default='default') # Singleton uchun
    enabled = models.BooleanField(default=True)
    referral_discount_percent = models.FloatField(default=0.0) # Referred user birinchi Fragment xaridi uchun chegirma
    ordinary_discount_percent = models.FloatField(default=0.0)
    ordinary_discount_service_id = models.IntegerField(blank=True, null=True)
    stars_reward_per_100 = models.IntegerField(default=0) # Har 100 Stars uchun bonus
    premium_reward = models.IntegerField(default=0) # Premium xarid uchun bonus Stars
    minimum_redeem_stars = models.IntegerField(default=50) # Minimal redeem (yechib olish) miqdori

    class Meta:
        db_table = 'referral_settings'


class ReferralReward(models.Model):
    KIND_CHOICES = (
        ('stars', 'Stars'),
        ('premium', 'Premium'),
    )

    referrer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='earned_referral_rewards')
    referred = models.ForeignKey(User, on_delete=models.CASCADE, related_name='generated_referral_rewards')
    order_id = models.IntegerField(unique=True) # Bir marta mukofot berilishi uchun unique
    bonus_stars = models.IntegerField(default=0)
    kind = models.CharField(max_length=20, choices=KIND_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'referral_rewards'


class ReferralRedemption(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='redemptions')
    username = models.CharField(max_length=150)
    bonus_stars = models.IntegerField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    tx_hash = models.CharField(max_length=255, blank=True, null=True)
    error = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'referral_redemptions'