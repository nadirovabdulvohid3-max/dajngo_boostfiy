from django.urls import path
from .views import ClickPaymentView, ClickCallbackView, InPayCallbackView

urlpatterns = [
    path('payments/click', ClickPaymentView.as_view(), name='click_payment'),
    path('payments/click/callback', ClickCallbackView.as_view(), name='click_callback'),
    path('payments/inpay/callback', InPayCallbackView.as_view(), name='inpay_callback'),
]