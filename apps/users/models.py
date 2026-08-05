from django.db import models


class User(models.Model):
    ROLE_CHOICES = (
        ('user', 'User'),
        ('admin', 'Admin'),
    )

    telegram_id = models.BigIntegerField(unique=True)
    username = models.CharField(max_length=150, blank=True, null=True)
    first_name = models.CharField(max_length=150, blank=True, null=True)
    last_name = models.CharField(max_length=150, blank=True, null=True)

    # Balans va bonuslar
    balance = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    bonus_stars = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)

    # Rol va sozlamalar
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='user')
    language = models.CharField(max_length=10, default='uz')
    theme = models.CharField(max_length=20, default='dark')

    # Referal va chegirmalar
    referral_code = models.CharField(max_length=50, unique=True, blank=True, null=True)
    referred_by = models.ForeignKey('self', on_delete=models.SET_NULL, blank=True, null=True, related_name='referrals')
    discount_claimed = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'users'
        ordering = ('-created_at',)

    def __str__(self):
        return f"@{self.username}" if self.username else f"ID: {self.telegram_id}"