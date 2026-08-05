from django.contrib import admin
from .models import Category, ServiceType, Service

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'section', 'badge', 'is_active', 'order')
    list_filter = ('section', 'is_active')
    search_fields = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}

@admin.register(ServiceType)
class ServiceTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'is_active', 'order')
    list_filter = ('is_active',)
    search_fields = ('name', 'slug')

@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('name', 'provider', 'provider_service_id', 'category', 'price', 'margin_percentage', 'min', 'max', 'is_active')
    list_filter = ('provider', 'is_active', 'category')
    search_fields = ('name', 'provider_service_id', 'category')
    ordering = ('category', 'order' if hasattr(Service, 'order') else 'name')