from django.urls import path
from .views import UserProfileView, UserSyncView

urlpatterns = [
    path('profile', UserProfileView.as_view(), name='user-profile'),
    path('sync', UserSyncView.as_view(), name='user-sync'),
]