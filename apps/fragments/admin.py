from django.contrib import admin
from .models import FragmentCache


@admin.register(FragmentCache)
class FragmentCacheAdmin(admin.ModelAdmin):
  list_display = (
      "id",
      "username",
      "max_quantity",
      "reserve_ton",
      "updated_at",
  )
  search_fields = ("username",)
  list_filter = ("updated_at",)
  readonly_fields = ("updated_at",)