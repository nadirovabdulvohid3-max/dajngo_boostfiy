from decimal import ROUND_UP, Decimal

from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db import transaction
from .models import Order
from .serializers import OrderSerializer
from apps.catalog.models import Service
from apps.users.models import User

TIYIN = Decimal('0.01')

class OrderViewSet(viewsets.ModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # TZ talabiga ko'ra: joriy foydalanuvchining buyurtmalari
        return Order.objects.filter(user=self.request.user).order_by('-created_at')

    def create(self, request, *args, **kwargs):
        service_id = request.data.get('serviceId')
        link = request.data.get('link')
        quantity = request.data.get('quantity')

        if not service_id or not link or not quantity:
            return Response({"error": "Missing required fields"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            quantity = int(quantity)
            if quantity <= 0:
                raise ValueError
        except (TypeError, ValueError):
            return Response({"error": "Quantity must be a positive integer"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            service = Service.objects.get(id=service_id, is_active=True)
        except Service.DoesNotExist:
            return Response({"error": "User or service not found, or service is inactive"}, status=status.HTTP_404_NOT_FOUND)

        if not (service.min <= quantity <= service.max):
            return Response({"error": f"Quantity must be between {service.min} and {service.max}"}, status=status.HTTP_400_BAD_REQUEST)

        # Narxni hisoblash (misol uchun oddiy formula)
        # Yuqoriga yaxlitlanadi, aks holda juda kichik buyurtma 0 so'mga tushib qoladi
        total_price = (Decimal(quantity) * Decimal(str(service.price)) / 1000).quantize(TIYIN, rounding=ROUND_UP)

        with transaction.atomic():
            # Qator qulflanadi: parallel buyurtmalar bitta balansni ikki marta sarflay olmaydi
            user = User.objects.select_for_update().get(pk=request.user.pk)
            if user.balance < total_price:
                return Response({"error": "Insufficient balance"}, status=status.HTTP_400_BAD_REQUEST)

            user.balance -= total_price
            user.save(update_fields=['balance', 'updated_at'])

            order = Order.objects.create(
                user=user,
                service=service,
                link=link,
                quantity=quantity,
                total_price=total_price,
                original_price=total_price,
                status='pending',
                provider_order_id='fragment-queued' if service.provider == 'fragment' else 'smm-mock-id'
            )

        serializer = self.get_serializer(order)
        return Response(serializer.data, status=status.HTTP_200_OK)


class OrderCancelView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        with transaction.atomic():
            # Holat qulf ostida tekshiriladi: parallel bekor qilish pulni ikki marta qaytarmaydi
            try:
                order = Order.objects.select_for_update().get(pk=pk, user=request.user)
            except (Order.DoesNotExist, ValueError):
                return Response({"error": "Order not found"}, status=status.HTTP_404_NOT_FOUND)

            if order.status not in ['pending', 'processing', 'in_progress']:
                return Response({"error": "Order cannot be canceled"}, status=status.HTTP_400_BAD_REQUEST)

            order.status = 'canceled'
            order.refunded_amount = order.total_price
            order.save(update_fields=['status', 'refunded_amount', 'updated_at'])

            # Pulni qaytarish
            user = User.objects.select_for_update().get(pk=order.user_id)
            user.balance += Decimal(str(order.total_price)).quantize(TIYIN)
            user.save(update_fields=['balance', 'updated_at'])

        return Response({
            "success": True,
            "order": {
                "id": str(order.id),
                "status": order.status,
                "refundedAmount": str(order.refunded_amount)
            }
        })