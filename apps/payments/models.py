from django.db import models
from apps.users.models import User

class Payment(models.Model):
    PROVIDER_CHOICES = (
        ('click', 'Click'),
        ('inpay', 'InPay'),
    )
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    )

    id = models.CharField(max_length=50, primary_key=True) # 9 xonali custom ID[cite: 1]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='payments')
    amount = models.FloatField()
    provider = models.CharField(max_length=20, choices=PROVIDER_CHOICES)
    provider_tx_id = models.CharField(max_length=255, blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'payments'