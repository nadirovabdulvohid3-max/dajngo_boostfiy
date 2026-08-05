from django.urls import path
from .views import admin_dashboard_view

urlpatterns = [
    path("dashboard", admin_dashboard_view, name="admin_dashboard"),
]