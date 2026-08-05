from django.contrib import admin
from .models import Payment

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'amount', 'provider', 'provider_tx_id', 'status', 'created_at')
    list_filter = ('provider', 'status', 'created_at')
    search_fields = ('id', 'provider_tx_id', 'user__username', 'user__telegram_id')
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('-created_at',)