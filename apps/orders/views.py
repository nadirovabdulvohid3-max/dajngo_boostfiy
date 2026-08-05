from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db import transaction
from .models import Order
from .serializers import OrderSerializer
from apps.catalog.models import Service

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
        except ValueError:
            return Response({"error": "Quantity must be a positive integer"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            service = Service.objects.get(id=service_id, is_active=True)
        except Service.DoesNotExist:
            return Response({"error": "User or service not found, or service is inactive"}, status=status.HTTP_404_NOT_FOUND)

        if not (service.min <= quantity <= service.max):
            return Response({"error": f"Quantity must be between {service.min} and {service.max}"}, status=status.HTTP_400_BAD_REQUEST)

        # Narxni hisoblash (misol uchun oddiy formula)
        total_price = float(quantity / 1000) * float(service.price)

        with transaction.atomic():
            user = self.request.user
            # Soft balans tekshiruvi
            if user.balance < total_price:
                return Response({"error": "Insufficient balance"}, status=status.HTTP_400_BAD_REQUEST)

            user.balance -= total_price
            user.save()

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
        try:
            order = Order.objects.get(pk=pk, user=request.user)
        except Order.DoesNotExist:
            return Response({"error": "Order not found"}, status=status.HTTP_404_NOT_FOUND)

        if order.status not in ['pending', 'processing', 'in_progress']:
            return Response({"error": "Order cannot be canceled"}, status=status.HTTP_400_BAD_REQUEST)

        with transaction.atomic():
            order.status = 'canceled'
            order.refunded_amount = order.total_price
            order.save()

            # Pulni qaytarish
            user = order.user
            user.balance += order.total_price
            user.save()

        return Response({
            "success": True,
            "order": {
                "id": str(order.id),
                "status": order.status,
                "refundedAmount": str(order.refunded_amount)
            }
        })