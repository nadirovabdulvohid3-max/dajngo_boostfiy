from django.urls import path
from .views import ReferralInfoView, ReferralDiscountView, ReferralRedeemView

urlpatterns = [
    path('referral', ReferralInfoView.as_view(), name='referral_info'),
    path('referral/discount', ReferralDiscountView.as_view(), name='referral_discount'),
    path('referral/redeem', ReferralRedeemView.as_view(), name='referral_redeem'),
]