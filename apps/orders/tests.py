from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from apps.catalog.models import Service
from apps.users.models import User
from .models import Order


class OrderBalanceTests(TestCase):
    url = reverse('orders_list_create')

    def setUp(self):
        self.user = User.objects.create(telegram_id=1, balance=Decimal('100.00'))
        self.user.is_authenticated = True
        self.service = Service.objects.create(provider='smmya', provider_service_id='1', name='x', price=33.33)
        self.client = APIClient()
        self.client.force_authenticate(self.user)

    def order(self, quantity):
        return self.client.post(self.url, {'serviceId': self.service.id, 'link': 'https://t.me/x', 'quantity': quantity})

    def balance(self):
        return User.objects.get(pk=self.user.pk).balance

    def test_order_then_cancel_returns_exact_amount_once(self):
        self.assertEqual(self.order(1000).status_code, 200)
        self.assertEqual(self.balance(), Decimal('66.67'))
        cancel = reverse('order_cancel', args=[Order.objects.get().id])
        self.assertEqual(self.client.post(cancel).status_code, 200)
        self.assertEqual(self.client.post(cancel).status_code, 400)
        self.assertEqual(self.balance(), Decimal('100.00'))

    def test_balance_is_read_from_db_not_from_request_user(self):
        User.objects.filter(pk=self.user.pk).update(balance=0)
        self.assertEqual(self.order(1000).status_code, 400)
        self.assertEqual(self.balance(), 0)

    def test_small_order_is_never_free(self):
        Service.objects.update(price=1)
        self.assertEqual(self.order(1).status_code, 200)
        self.assertEqual(self.balance(), Decimal('99.99'))

    def test_bad_input(self):
        self.assertEqual(self.order(-5).status_code, 400)
        self.assertEqual(self.client.post(reverse('order_cancel', args=['abc'])).status_code, 404)
