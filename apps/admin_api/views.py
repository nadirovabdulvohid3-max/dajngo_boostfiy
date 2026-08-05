from django.http import JsonResponse
from rest_framework.decorators import api_view, permission_classes

@api_view(['GET'])
def admin_dashboard_view(request):
    """
    GET /api/admin/dashboard - Admin statistikasi va umumiy ko'rsatkichlar.
    """
    return JsonResponse({
        "users": {"total": 0},
        "orders": {
            "total": 0,
            "pending": 0,
            "completed": 0,
            "partial": 0
        },
        "revenue": {"total": "0"},
        "payments": {
            "total": 0,
            "revenue": "0"
        }
    })