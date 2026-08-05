from django.db import models

class TelegramWebhookLog(models.Model):
    update_id = models.BigIntegerField(unique=True)
    data = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'telegram_webhook_logs'

    def __str__(self):
        return f"Update {self.update_id}"