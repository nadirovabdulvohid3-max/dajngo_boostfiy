"""Testlar uchun: python manage.py test apps.payments.tests apps.orders.tests --settings=config.test_settings (Postgres va .env kerak emas)."""
import os

os.environ.setdefault('SECRET_KEY', 'faqat-testlar-uchun-kalit-hech-qayerda-ishlatilmaydi')

from .settings import *  # noqa: E402,F401,F403

DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': ':memory:'}}
CLICK_SERVICE_ID = '111'
CLICK_MERCHANT_ID = '222'
CLICK_SECRET_KEY = 'test-secret'
