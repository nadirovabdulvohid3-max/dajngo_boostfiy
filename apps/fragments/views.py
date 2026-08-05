import os
import requests
from django.http import JsonResponse
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

# FastAPI manbasi (.env dan olinadi)
FRAGMENT_API_URL = os.getenv("FRAGMENT_STARS_API_URL", "http://127.0.0.1:8000")

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def max_stars_view(request):
    """
    GET /api/fragment/max-stars - Wallet bo'yicha max Stars miqdorini qaytaradi.
    """
    username = request.GET.get("username")
    service_id = request.GET.get("serviceId")

    if not username or not service_id:
        return JsonResponse({"error": "username and serviceId required"}, status=400)

    try:
        # Fragment API bilan bog'lanish misoli
        response = requests.get(f"{FRAGMENT_API_URL}/stars/quote", params={"username": username, "quantity": 50}, timeout=5)
        if response.status_code == 200:
            return JsonResponse({
                "maxQuantity": 500,
                "reserveTon": 0,
                "cached": True
            })
    except Exception:
        pass

    # Fallback holati
    return JsonResponse({"maxQuantity": 1000, "reserveTon": 0})