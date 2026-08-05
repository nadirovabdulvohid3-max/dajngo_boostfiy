from django.db import models

class Category(models.Model):
    SECTION_CHOICES = (
        ('premium', 'Premium'),
        ('services', 'Services'),
    )

    name = models.CharField(max_length=255)
    slug = models.CharField(max_length=255, unique=True)
    icon = models.TextField(blank=True, null=True)
    section = models.CharField(max_length=20, choices=SECTION_CHOICES)
    badge = models.CharField(max_length=50, blank=True, null=True) # masalan: "3", "6", "12"
    is_active = models.BooleanField(default=True)
    order = models.IntegerField(default=0)

    def __str__(self):
        return self.name


    class Meta:
        db_table = 'categories'


class ServiceType(models.Model):
    name = models.CharField(max_length=255)
    name_i18n = models.JSONField(default=dict) # {uz, ru, en}
    slug = models.CharField(max_length=255, unique=True)
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'service_types'


class Service(models.Model):
    PROVIDER_CHOICES = (
        ('bulkmedya', 'Bulkmedya'),
        ('smmya', 'Smmya'),
        ('fragment', 'Fragment'),
    )

    provider = models.CharField(max_length=50, choices=PROVIDER_CHOICES)
    provider_service_id = models.CharField(max_length=100)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, blank=True, null=True, related_name='services')
    type = models.ForeignKey(ServiceType, on_delete=models.SET_NULL, blank=True, null=True, related_name='services')
    name = models.CharField(max_length=255)
    name_i18n = models.JSONField(default=dict)
    legacy_category = models.CharField(max_length=100, blank=True, null=True)
    min = models.IntegerField(default=1)
    max = models.IntegerField(default=10000)
    price = models.FloatField()
    margin_percentage = models.FloatField(default=0.0)
    average_time_minutes = models.IntegerField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    description_i18n = models.JSONField(default=dict)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'services'
        unique_together = ('provider', 'provider_service_id')

