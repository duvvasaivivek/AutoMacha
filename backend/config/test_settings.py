"""Isolated tests: never connect to developer databases or task brokers."""
import os

os.environ['DEBUG'] = 'True'
os.environ.setdefault('SECRET_KEY', 'test-only-key-never-use-in-production-0123456789abcdef')
for name in ('DB_NAME', 'DB_USER', 'DB_PASSWORD'):
    os.environ.setdefault(name, 'test')

from .settings import *  # noqa: F403,E402

DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': ':memory:'}}
if os.environ.get('TEST_DATABASE_URL'):
    DATABASES = {'default': env.db('TEST_DATABASE_URL')}
CACHES = {'default': {'BACKEND': 'django.core.cache.backends.locmem.LocMemCache'}}
CHANNEL_LAYERS = {'default': {'BACKEND': 'channels.layers.InMemoryChannelLayer'}}
CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True
CELERY_BROKER_URL = 'memory://'
CELERY_RESULT_BACKEND = 'cache+memory://'
EMAIL_BACKEND = 'django.core.mail.backends.locmem.EmailBackend'
PASSWORD_HASHERS = ['django.contrib.auth.hashers.MD5PasswordHasher']
SECURE_SSL_REDIRECT = False
ALLOWED_HOSTS = ['testserver', 'localhost', '127.0.0.1']
LOGGING = {'version': 1, 'disable_existing_loggers': False,
           'handlers': {'console': {'class': 'logging.StreamHandler', 'level': 'ERROR'}},
           'root': {'handlers': ['console'], 'level': 'ERROR'}}
