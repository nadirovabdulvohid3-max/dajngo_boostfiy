from django.contrib import admin
from django.urls import path, include

from django.contrib import admin
from django.urls import path, re_path
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi

# Swagger sozlamalari va ma'lumotlari
schema_view = get_schema_view(
    openapi.Info(
        title="Mening Loyiham API",
        default_version='v1',
        description="Django REST Framework yordamida yaratilgan API hujjati",
        terms_of_service="https://www.google.com/policies/terms/",
        contact=openapi.Contact(email="contact@snippets.local"),
        license=openapi.License(name="BSD License"),
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    path('admin/', admin.site.urls),

    # Swagger uchun yo'llar:
    re_path(r'^swagger(?P<format>\.json|\.yaml)$', schema_view.without_ui(cache_timeout=0), name='schema-json'),
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),  # Qo'shimcha Redoc ko'rinishi
]



urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('apps.users.urls')),
    path('api/', include('apps.catalog.urls')),
    path('api/', include('apps.orders.urls')),
    path('api/', include('apps.payments.urls')),
    path('api/', include('apps.referral.urls')),
    path('api/telegram/', include('apps.telegram.urls')),
    path('api/fragment/', include('apps.fragments.urls')),
    path('api/admin/', include('apps.admin_api.urls')),
]