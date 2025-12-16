"""
WSGI config for sneaker_shop project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.0/howto/deployment/wsgi/
"""

import os

from django.core.wsgi import get_wsgi_application

# Установка модуля настроек
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sneaker_shop.settings')

# WSGI приложение для развертывания
application = get_wsgi_application()
