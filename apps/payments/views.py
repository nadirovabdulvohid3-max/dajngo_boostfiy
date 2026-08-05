import hashlib
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db import transaction
from .models import Payment


class ClickPaymentView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        amount = request.data.get('amount')
        try:
            amount = float(amount)
            if amount < 1000:
                raise ValueError
        except (TypeError, ValueError):
            return Response({"error": "Minimum amount is 1000 UZS"}, status=status.HTTP_400_BAD_REQUEST)

        payment = Payment.objects.create(
            user=request.user,
            amount=amount,
            provider='click',
            status='pending'
        )

        return Response({
            "paymentUrl": f"https://my.click.uz/services/pay?service_id=123&merchant_id=123&amount={amount}&transaction_param={payment.id}",
            "paymentId": str(payment.id)
        })


class ClickCallbackView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        data = request.data or request.POST
        action = data.get('action')
        merchant_trans_id = data.get('merchant_trans_id')
        amount = data.get('amount')
        click_trans_id = data.get('click_trans_id')

        try:
            payment = Payment.objects.get(id=merchant_trans_id)
        except Payment.DoesNotExist:
            return Response({"error": -5, "error_note": "User or payment does not exist"})

        if int(action) == 0:  # Prepare
            return Response({
                "click_trans_id": click_trans_id,
                "merchant_trans_id": merchant_trans_id,
                "merchant_prepare_id": "1",
                "error": 0,
                "error_note": "Success"
            })
        elif int(action) == 1:  # Complete
            with transaction.atomic():
                if payment.status == 'pending':
                    payment.status = 'completed'
                    payment.provider_tx_id = str(click_trans_id)
                    payment.save()

                    user = payment.user
                    user.balance += payment.amount
                    user.save()
                else:
                    return Response({"error": -4, "error_note": "Already paid"})

            return Response({
                "click_trans_id": click_trans_id,
                "merchant_trans_id": merchant_trans_id,
                "merchant_confirm_id": "1",
                "error": 0,
                "error_note": "Success"
            })

        return Response({"error": -3, "error_note": "Action not found"})


class InPayCallbackView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        data = request.data
        order_id = data.get('order_id')
        payment_status = data.get('status')

        try:
            payment = Payment.objects.get(id=order_id)
            if payment_status == 'completed' and payment.status == 'pending':
                with transaction.atomic():
                    payment.status = 'completed'
                    payment.save()
                    user = payment.user
                    user.balance += payment.amount
                    user.save()
        except Exception:
            pass

        return Response({"ok": True})