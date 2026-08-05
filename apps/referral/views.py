from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.conf import settings
from .models import ReferralSettings, ReferralReward, ReferralRedemption
from .serializers import ReferralRewardSerializer, ReferralRedemptionSerializer


class ReferralInfoView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        ref_settings = ReferralSettings.objects.filter(id='default').first()

        rewards = ReferralReward.objects.filter(referrer=user).order_by('-created_at')
        redemptions = ReferralRedemption.objects.filter(user=user).order_by('-created_at')

        return Response({
            "enabled": ref_settings.enabled if ref_settings else True,
            "referralCode": user.referral_code,
            "inviteUrl": f"https://t.me/{settings.TELEGRAM_BOT_USERNAME}?start=ref_{user.referral_code}",
            "referredById": str(user.referred_by.id) if user.referred_by else None,
            "bonusStars": user.bonus_stars,
            "totalInvited": 0,
            "successfulReferrals": rewards.count(),
            "totalEarned": sum(r.bonus_stars for r in rewards),
            "settings": {
                "starsRewardPer100": ref_settings.stars_reward_per_100 if ref_settings else 2,
                "premiumReward": ref_settings.premium_reward if ref_settings else 8,
                "minimumRedeemStars": ref_settings.minimum_redeem_stars if ref_settings else 50,
                "referralDiscountPercent": ref_settings.referral_discount_percent if ref_settings else 5,
            },
            "rewards": ReferralRewardSerializer(rewards, many=True).data,
            "redemptions": ReferralRedemptionSerializer(redemptions, many=True).data
        })


class ReferralDiscountView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        service_id = request.query_params.get('serviceId')
        if not service_id:
            return Response({"error": "serviceId required"}, status=status.HTTP_400_BAD_REQUEST)

        ref_settings = ReferralSettings.objects.filter(id='default').first()
        percent = ref_settings.referral_discount_percent if ref_settings else 5

        return Response({
            "eligible": not request.user.discount_claimed,
            "percent": percent if not request.user.discount_claimed else 0,
            "kind": "referral" if not request.user.discount_claimed else None
        })


class ReferralRedeemView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        username = request.data.get('username')
        user = request.user
        ref_settings = ReferralSettings.objects.filter(id='default').first()
        min_stars = ref_settings.minimum_redeem_stars if ref_settings else 50

        if user.bonus_stars < min_stars:
            return Response({"error": "Not enough bonus stars to redeem"}, status=status.HTTP_400_BAD_REQUEST)

        redemption = ReferralRedemption.objects.create(
            user=user,
            username=username,
            bonus_stars=user.bonus_stars,
            status='completed',
            tx_hash='mock_tx_hash_123'
        )

        user.bonus_stars = 0
        user.save()

        return Response({
            "success": True,
            "redemptionId": str(redemption.id)
        })