from django.db import models

class Setting(models.Model):
    """
    Settings -> settings (Key-value: key unique, value string)
    Masalan: provider_bulkmedya_api_key, provider_smmya_api_key, usd_rate va hokazo.
    """
    key = models.CharField(max_length=255, unique=True)
    value = models.TextField(blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "settings"

    def __str__(self):
        return f"{self.key}: {self.value}"


class AdminActivityLog(models.Model):
    """
    Adminlar tomonidan bajarilgan muhim amallarni log qilish uchun (ixtiyoriy).
    """
    admin_user = models.ForeignKey('users.User', on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=255)
    details = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "admin_activity_logs"

