from django.urls import path
from .views import TelegramWebhookView, TelegramProfileView

urlpatterns = [
    path('webhook', TelegramWebhookView.as_view(), name='telegram-webhook'),
    path('profile', TelegramProfileView.as_view(), name='telegram-profile'),
]