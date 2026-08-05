from django.contrib import admin
from .models import Setting, AdminActivityLog

@admin.register(Setting)
class SettingAdmin(admin.ModelAdmin):
    list_display = ('key', 'value', 'updated_at')
    search_fields = ('key',)
    readonly_fields = ('updated_at',)

@admin.register(AdminActivityLog)
class AdminActivityLogAdmin(admin.ModelAdmin):
    list_display = ('admin_user', 'action', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('admin_user__username', 'action', 'details')
    readonly_fields = ('created_at',)