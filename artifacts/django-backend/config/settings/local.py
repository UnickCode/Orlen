"""
Local development settings.
"""
import os
from .base import *  # noqa

DEBUG = True

ALLOWED_HOSTS = ['*']

CORS_ALLOW_ALL_ORIGINS = True

REST_FRAMEWORK['DEFAULT_RENDERER_CLASSES'] = [  # noqa
    'rest_framework.renderers.JSONRenderer',
    'rest_framework.renderers.BrowsableAPIRenderer',
]

INSTALLED_APPS += ['django_extensions'] if False else []  # noqa — enable by installing django-extensions

# Trust Replit's HTTPS proxy
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
USE_X_FORWARDED_HOST = True

# Build CSRF trusted origins — include wildcard for all Replit preview domains
_replit_domains = os.environ.get('REPLIT_DOMAINS', '')
CSRF_TRUSTED_ORIGINS = (
    [f'https://{d.strip()}' for d in _replit_domains.split(',') if d.strip()]
    + [
        'https://*.replit.dev',
        'https://*.janeway.replit.dev',
        'https://*.repl.co',
        'http://localhost:8000',
        'http://127.0.0.1:8000',
    ]
)

# Cookies must be marked secure since all traffic arrives via HTTPS proxy
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SESSION_COOKIE_SAMESITE = 'Lax'
CSRF_COOKIE_SAMESITE = 'Lax'

# Supabase PostgreSQL — Session Pooler (IPv6-compatible)
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'postgres',
        'USER': 'postgres.cdmnuffncwihkwisaggo',
        'PASSWORD': os.environ.get('SUPABASE_DB_PASSWORD', ''),
        'HOST': 'aws-1-eu-central-1.pooler.supabase.com',
        'PORT': '6543',
        'OPTIONS': {
            'sslmode': 'require',
        },
    }
}
