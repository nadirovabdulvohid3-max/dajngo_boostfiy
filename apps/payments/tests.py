import hashlib
from decimal import Decimal

from django.test import TestCase, override_settings
from django.urls import reverse
from rest_framework.test import APIClient

from apps.users.models import User
from .models import Payment

CALLBACK = reverse('click_callback')


class ClickTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create(telegram_id=1)
        self.payment = Payment.objects.create(id='123456789', user=self.user, amount=5000, provider='click')

    def balance(self):
        self.user.refresh_from_db()
        return self.user.balance

    def payload(self, action, secret='test-secret', **extra):
        data = {
            'click_trans_id': '77', 'service_id': '111', 'merchant_trans_id': '123456789',
            'amount': '5000.00', 'action': action, 'sign_time': '2026-12-25 10:00:00', 'error': '0',
        }
        if action == '1':
            data['merchant_prepare_id'] = '123456789'
        data.update(extra)
        raw = (data['click_trans_id'] + data['service_id'] + secret + data['merchant_trans_id']
               + data.get('merchant_prepare_id', '') + data['amount'] + data['action'] + data['sign_time'])
        data['sign_string'] = hashlib.md5(raw.encode()).hexdigest()
        return data

    def send(self, *args, **kwargs):
        return self.client.post(CALLBACK, self.payload(*args, **kwargs)).data

    def test_prepare_then_complete_credits_once(self):
        prepared = self.send('0')
        self.assertEqual((prepared['error'], prepared['merchant_prepare_id']), (0, '123456789'))
        self.assertEqual(self.balance(), 0)
        self.assertEqual(self.send('1')['error'], 0)
        self.assertEqual(self.balance(), Decimal('5000.00'))
        self.assertEqual(self.send('1')['error'], -4)
        self.assertEqual(self.balance(), Decimal('5000.00'))

    def test_forged_or_missing_signature_is_rejected(self):
        self.assertEqual(self.send('1', secret='boshqa')['error'], -1)
        data = self.payload('1')
        del data['sign_string']
        self.assertEqual(self.client.post(CALLBACK, data).data['error'], -1)
        self.assertEqual(self.balance(), 0)

    @override_settings(CLICK_SECRET_KEY='')
    def test_empty_secret_never_accepts(self):
        self.assertEqual(self.send('1', secret='')['error'], -1)
        self.assertEqual(self.balance(), 0)

    def test_wrong_amount(self):
        self.assertEqual(self.send('1', amount='1000.00')['error'], -2)
        self.assertEqual(self.send('1', amount='NaN')['error'], -2)
        self.assertEqual(self.balance(), 0)

    def test_wrong_prepare_id_and_unknown_payment(self):
        self.assertEqual(self.send('1', merchant_prepare_id='1')['error'], -6)
        self.assertEqual(self.send('0', merchant_trans_id='999')['error'], -5)

    def test_cancelled_payment_cannot_be_completed_later(self):
        self.assertEqual(self.send('1', error='-5017')['error'], -9)
        self.assertEqual(self.send('1')['error'], -9)
        self.assertEqual(self.balance(), 0)

    def test_inpay_callback_is_closed(self):
        response = self.client.post(reverse('inpay_callback'),
                                    {'order_id': '123456789', 'status': 'completed'})
        self.assertEqual(response.status_code, 503)
        self.assertEqual(self.balance(), 0)

    def test_create_payment(self):
        self.user.is_authenticated = True
        self.client.force_authenticate(self.user)
        url = reverse('click_payment')
        ids = set()
        for _ in range(2):
            response = self.client.post(url, {'amount': '1500'})
            self.assertEqual(response.status_code, 200)
            self.assertIn('service_id=111', response.data['paymentUrl'])
            ids.add(response.data['paymentId'])
        self.assertEqual(len(ids), 2)
        for bad in ('999', 'NaN', 'abc', '-5000', ''):
            self.assertEqual(self.client.post(url, {'amount': bad}).status_code, 400, bad)
