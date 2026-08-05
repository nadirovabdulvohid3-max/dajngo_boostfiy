from django.urls import path
from .views import max_stars_view

urlpatterns = [
    path("max-stars", max_stars_view, name="fragment_max_stars"),
]