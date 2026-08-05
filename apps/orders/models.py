from django.db import models
from apps.users.models import User
from apps.catalog.models import Service

class Order(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('in_progress', 'In Progress'),
        ('partial', 'Partial'),
        ('completed', 'Completed'),
        ('canceled', 'Canceled'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name='orders')
    link = models.TextField()
    quantity = models.IntegerField()
    total_price = models.FloatField()
    original_price = models.FloatField()
    discount_percent = models.FloatField(default=0.0)
    discount_amount = models.FloatField(default=0.0)
    refunded_amount = models.FloatField(default=0.0)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='pending')
    provider_order_id = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'orders'