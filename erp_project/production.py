from .settings import *
from decouple import config

DEBUG = False

ALLOWED_HOSTS = ['yourusername.pythonanywhere.com'] # You'll replace this later

SECRET_KEY = config('SECRET_KEY')

# For PythonAnywhere, we'll use their MySQL service
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': config('DB_NAME'),
        'USER': config('DB_USER'),
        'PASSWORD': config('DB_PASSWORD'),
        'HOST': config('DB_HOST'),
        'PORT': '',
    }
}

STATIC_ROOT = BASE_DIR / 'staticfiles'