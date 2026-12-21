
from pathlib import Path
import os
from dotenv import load_dotenv
from datetime import timedelta
import dj_database_url


# Base directory

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / '.env')


# Deployment environment

IS_RENDER = os.getenv('RENDER', 'false').lower() == 'true'


# Security configuration

SECRET_KEY = os.environ['SECRET_KEY']

DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'

ALLOWED_HOSTS = [
    host.strip()
    for host in os.getenv(
        'ALLOWED_HOSTS',
        '127.0.0.1,localhost'
    ).split(',')
    if host.strip()
]

RENDER_EXTERNAL_HOSTNAME = os.getenv('RENDER_EXTERNAL_HOSTNAME')

if RENDER_EXTERNAL_HOSTNAME:
    ALLOWED_HOSTS.append(RENDER_EXTERNAL_HOSTNAME)

CSRF_TRUSTED_ORIGINS = []

if RENDER_EXTERNAL_HOSTNAME:
    CSRF_TRUSTED_ORIGINS.append(
        f'https://{RENDER_EXTERNAL_HOSTNAME}'
    )


# Application definition

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Third-party applications

    'rest_framework',
    'rest_framework_simplejwt.token_blacklist',
    'django_filters',
    'storages',

    # HireTrack applications

    'accounts',
    'jobs',
    'applications',
    'frontend',
]


# Middleware

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]


# URL configuration

ROOT_URLCONF = 'config.urls'


# Template configuration

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',

        'DIRS': [],

        'APP_DIRS': True,

        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]


WSGI_APPLICATION = 'config.wsgi.application'


# Database configuration
# PostgreSQL for cloud deployment
# MySQL for local development

DATABASE_URL = os.getenv('DATABASE_URL')

if DATABASE_URL:

    DATABASES = {
        'default': dj_database_url.parse(
            DATABASE_URL,
            conn_max_age=60,
            conn_health_checks=True,
            ssl_require=True,
        )
    }

else:

    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.mysql',

            'NAME': os.environ['DB_NAME'],

            'USER': os.environ['DB_USER'],

            'PASSWORD': os.environ['DB_PASSWORD'],

            'HOST': os.environ['DB_HOST'],

            'PORT': os.environ['DB_PORT'],

            'OPTIONS': {
                'charset': 'utf8mb4',

                'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
            },
        }
    }


# Password validation

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',

        'OPTIONS': {
            'min_length': 10,
        },
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# Internationalization

LANGUAGE_CODE = 'en-us'

TIME_ZONE = 'Asia/Kolkata'

USE_I18N = True

USE_TZ = True


# Static files

STATIC_URL = '/static/'

STATIC_ROOT = BASE_DIR / 'staticfiles'


# Local media files

MEDIA_URL = '/media/'

MEDIA_ROOT = BASE_DIR / 'media'


# Cloud storage configuration

USE_CLOUD_STORAGE = (
    os.getenv('USE_CLOUD_STORAGE', 'False').lower() == 'true'
)


# Default storage configuration

STORAGES = {
    'default': {
        'BACKEND': 'django.core.files.storage.FileSystemStorage',
    },

    'staticfiles': {
        'BACKEND': 'whitenoise.storage.CompressedManifestStaticFilesStorage',
    },
}


# Supabase S3-compatible private storage

if USE_CLOUD_STORAGE:

    STORAGES['default'] = {
        'BACKEND': 'storages.backends.s3.S3Storage',

        'OPTIONS': {
            'access_key': os.environ['AWS_ACCESS_KEY_ID'],

            'secret_key': os.environ['AWS_SECRET_ACCESS_KEY'],

            'bucket_name': os.environ['AWS_STORAGE_BUCKET_NAME'],

            'endpoint_url': os.environ['AWS_S3_ENDPOINT_URL'],

            'region_name': os.environ['AWS_S3_REGION_NAME'],

            'signature_version': 's3v4',

            'addressing_style': 'path',

            'default_acl': None,

            'file_overwrite': False,

            'querystring_auth': True,

            'querystring_expire': 300,
        },
    }


# Django REST Framework

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),

    'DEFAULT_THROTTLE_CLASSES': (
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle',
    ),

    'DEFAULT_THROTTLE_RATES': {
        'anon': '60/minute',
        'user': '300/minute',
        'login': '10/minute',
        'register': '5/minute',
        'token_refresh': '30/minute',
    },
}


# Email configuration

MAILERS = {
    'default': {
        'BACKEND': 'django.core.mail.backends.console.EmailBackend',
    },
}


# Additional security settings

SECURE_CONTENT_TYPE_NOSNIFF = True

X_FRAME_OPTIONS = 'DENY'

SECURE_REFERRER_POLICY = 'same-origin'

SESSION_COOKIE_HTTPONLY = True

SESSION_COOKIE_SAMESITE = 'Lax'

CSRF_COOKIE_SAMESITE = 'Lax'


# HTTPS security configuration

SECURE_HTTPS = (
    IS_RENDER
    or os.getenv('SECURE_HTTPS', 'False').lower() == 'true'
)

if IS_RENDER:
    SECURE_PROXY_SSL_HEADER = (
        'HTTP_X_FORWARDED_PROTO',
        'https'
    )

SECURE_SSL_REDIRECT = SECURE_HTTPS

SESSION_COOKIE_SECURE = SECURE_HTTPS

CSRF_COOKIE_SECURE = SECURE_HTTPS

SECURE_HSTS_SECONDS = 31536000 if SECURE_HTTPS else 0


# JWT security configuration

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=5),

    'REFRESH_TOKEN_LIFETIME': timedelta(days=1),

    'ROTATE_REFRESH_TOKENS': True,

    'BLACKLIST_AFTER_ROTATION': True,

    'UPDATE_LAST_LOGIN': False,

    'AUTH_HEADER_TYPES': ('Bearer',),
}
