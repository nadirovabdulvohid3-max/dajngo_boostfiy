from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.conf import settings
import requests


class TelegramWebhookView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        # Bot token mavjudligini tekshirish
        if not settings.TELEGRAM_BOT_TOKEN:
            return Response({"ok": False}, status=503)

        update_data = request.data
        # Bu yerda update_data (message, callback_query va h.k.) ni qayta ishlash logikasi yoziladi
        # Masalan: /start, /stars, /premium buyruqlari

        return Response({"ok": True})


class TelegramProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        username = request.query_params.get('username')
        if not username:
            return Response({"error": "Username required"}, status=400)

        # Fragment API yoki Telegram orqali profil ma'lumotlarini qidirish
        fragment_api_url = f"{settings.FRAGMENT_STARS_API_URL}/user/lookup?username={username}"
        try:
            response = requests.get(fragment_api_url, timeout=5)
            if response.status_code == 200:
                return Response(response.json())
            return Response({"found": False}, status=404)
        except Exception:
            return Response({"found": False, "error": "Service unavailable"}, status=503)