import hashlib
import hmac
import secrets
from decimal import Decimal, InvalidOperation
from urllib.parse import urlencode

from django.conf import settings
from django.db import IntegrityError, transaction
from rest_framework import permissions, serializers, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.users.models import User
from .models import Payment


class ClickAmountSerializer(serializers.Serializer):
    amount = serializers.DecimalField(max_digits=12, decimal_places=2, min_value=Decimal('1000'))


def create_pending_payment(user, amount, provider):
    """9 xonali tasodifiy ID bilan to'lov yaratadi (ID band bo'lsa, qayta urinadi)."""
    for _ in range(5):
        payment_id = str(100_000_000 + secrets.randbelow(900_000_000))
        try:
            with transaction.atomic():
                return Payment.objects.create(
                    id=payment_id,
                    user=user,
                    amount=amount,
                    provider=provider,
                    status='pending',
                )
        except IntegrityError:
            if not Payment.objects.filter(id=payment_id).exists():
                raise
    raise RuntimeError("To'lov uchun bo'sh ID topilmadi")


class ClickPaymentView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        if not (settings.CLICK_SERVICE_ID and settings.CLICK_MERCHANT_ID and settings.CLICK_SECRET_KEY):
            return Response({"error": "Click is not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

        serializer = ClickAmountSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({"error": "Minimum amount is 1000 UZS"}, status=status.HTTP_400_BAD_REQUEST)
        amount = serializer.validated_data['amount']

        payment = create_pending_payment(request.user, amount, 'click')
        query = urlencode({
            'service_id': settings.CLICK_SERVICE_ID,
            'merchant_id': settings.CLICK_MERCHANT_ID,
            'amount': amount,
            'transaction_param': payment.id,
        })
        return Response({
            "paymentUrl": f"https://my.click.uz/services/pay?{query}",
            "paymentId": payment.id
        })


class ClickCallbackView(APIView):
    """Click SHOP API: Prepare (action=0) va Complete (action=1)."""
    permission_classes = [permissions.AllowAny]

    @staticmethod
    def _error(code, note):
        return Response({"error": code, "error_note": note})

    @staticmethod
    def _signature_is_valid(data, action):
        parts = [
            data.get('click_trans_id', ''),
            data.get('service_id', ''),
            settings.CLICK_SECRET_KEY,
            data.get('merchant_trans_id', ''),
        ]
        if action == '1':
            parts.append(data.get('merchant_prepare_id', ''))
        parts += [data.get('amount', ''), action, data.get('sign_time', '')]

        expected = hashlib.md5(''.join(str(part) for part in parts).encode()).hexdigest()
        received = str(data.get('sign_string', ''))
        return hmac.compare_digest(expected.encode(), received.encode())

    def post(self, request):
        data = request.data
        action = str(data.get('action', ''))

        if not (settings.CLICK_SERVICE_ID and settings.CLICK_SECRET_KEY):
            return self._error(-1, "SIGN CHECK FAILED!")
        if str(data.get('service_id', '')) != settings.CLICK_SERVICE_ID:
            return self._error(-1, "SIGN CHECK FAILED!")
        if not self._signature_is_valid(data, action):
            return self._error(-1, "SIGN CHECK FAILED!")
        if action not in ('0', '1'):
            return self._error(-3, "Action not found")

        with transaction.atomic():
            # Qator qulflanadi: bir xil callback ikki marta kelsa ham pul bir marta qo'shiladi
            payment = (
                Payment.objects.select_for_update()
                .filter(id=str(data.get('merchant_trans_id', '')), provider='click')
                .first()
            )
            if payment is None:
                return self._error(-5, "User or payment does not exist")

            try:
                amount = Decimal(str(data.get('amount', '')))
            except InvalidOperation:
                return self._error(-2, "Incorrect parameter amount")
            expected_amount = Decimal(str(payment.amount)).quantize(Decimal('0.01'))
            if amount != expected_amount:
                return self._error(-2, "Incorrect parameter amount")

            if payment.status == 'completed':
                return self._error(-4, "Already paid")
            if payment.status != 'pending':
                return self._error(-9, "Transaction cancelled")

            result = {
                "click_trans_id": data.get('click_trans_id'),
                "merchant_trans_id": payment.id,
                "error": 0,
                "error_note": "Success"
            }
            if action == '0':
                return Response({**result, "merchant_prepare_id": payment.id})

            if str(data.get('merchant_prepare_id', '')) != payment.id:
                return self._error(-6, "Transaction does not exist")

            try:
                click_error = int(data.get('error', 0))
            except (TypeError, ValueError):
                return self._error(-8, "Error in request from click")
            payment.provider_tx_id = str(data.get('click_trans_id', ''))
            if click_error < 0:
                payment.status = 'failed'
                payment.save(update_fields=['status', 'provider_tx_id', 'updated_at'])
                return self._error(-9, "Transaction cancelled")

            payment.status = 'completed'
            payment.save(update_fields=['status', 'provider_tx_id', 'updated_at'])

            user = User.objects.select_for_update().get(pk=payment.user_id)
            user.balance += expected_amount
            user.save(update_fields=['balance', 'updated_at'])

            return Response({**result, "merchant_confirm_id": payment.id})


class InPayCallbackView(APIView):
    """
    Vaqtincha yopiq. InPay so'rovining haqiqiyligini tekshirish usuli (imzo) hali
    yozilmagan, tekshiruvsiz esa istalgan odam balansini to'ldira oladi.
    InPay hujjati asosida imzo tekshiruvi qo'shilgandan keyin ochiladi.
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        return Response({"error": "InPay is not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
