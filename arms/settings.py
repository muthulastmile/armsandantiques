import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE_URL = 'http://localhost:8000'
SECRET_KEY = 'mysecretkey'
ALLOWED_HOSTS = ['*']

WSGI_APPLICATION = 'arms.wsgi.application'
ROOT_URLCONF = 'arms.urls'

ADMIN_SITE_HEADER = 'Django Admin'
AUTH_USER_MODEL = 'users.User'
DEBUG = True
ADMINS = []


INSTALLED_APPS = [
    'admin_overrides',

    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.humanize',

    'django_summernote',
    'rest_framework',
    'admin_reorder',
    'corsheaders',
    'pgqueue',
    'imagekit',

    'arms',
    'appconfig',
    'apidocs',
    'catalog',
    'staticpages',
    'feedback',
    'orders',
    'gallery',
    'users',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'admin_reorder.middleware.ModelAdminReorder',
]

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [os.path.join(BASE_DIR, 'templates')],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]


# Databases
# https://docs.djangoproject.com/en/1.11/ref/databases/

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'HOST': os.environ.get('DATABASE_HOST', '127.0.0.1'),
        'USER': os.environ.get('DATABASE_USER', 'postgres'),
        'NAME': os.environ.get('DATABASE_NAME', 'arms'),
        'PASSWORD': os.environ.get('DATABASE_PASSWORD', ''),
    },
}


# Internationalization
# https://docs.djangoproject.com/en/1.10/topics/i18n/

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Europe/Moscow'
USE_I18N = True
USE_L10N = True
USE_TZ = False


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/1.10/howto/static-files/

STATIC_URL = '/static/'
STATICFILES_DIRS = [os.path.join(BASE_DIR, 'static')]
STATIC_ROOT = os.path.join(BASE_DIR, 'public', 'static')

MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'public', 'media')

FILE_UPLOAD_PERMISSIONS = 0o644
FILE_UPLOAD_DIRECTORY_PERMISSIONS = 0o755


# Sessions
# https://docs.djangoproject.com/en/1.11/topics/http/sessions/

SESSION_ENGINE = 'django.contrib.sessions.backends.signed_cookies'


# Email
# https://docs.djangoproject.com/en/1.11/topics/email/

EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
EMAIL_SUBJECT_PREFIX = '[Arms] '


# Rest Framework
# https://www.django-rest-framework.org/api-guide/settings/

REST_FRAMEWORK = {
    # 'DEFAULT_RENDERER_CLASSES': ('rest_framework.renderers.JSONRenderer',),
    # 'DEFAULT_PARSER_CLASSES': ('rest_framework.parsers.JSONParser',),
    'EXCEPTION_HANDLER': 'utils.error_handler.api_exception_handler',
    'DEFAULT_AUTHENTICATION_CLASSES': (),
    'DEFAULT_FILTER_BACKENDS': (),
    'DEFAULT_METADATA_CLASS': None,
    'NON_FIELD_ERRORS_KEY': '__all__',
}


# Admin Reorder
# https://github.com/mishbahr/django-modeladmin-reorder

ADMIN_REORDER = (
    {
        'app': 'catalog',
        'models': ('catalog.Product', 'catalog.ProductType', 'catalog.Region'),
    },
    {
        'app': 'orders',
        'models': (
            'orders.Order',
            'orders.PayPalPayment',
        ),
    },
    'feedback',
    'gallery',
    'staticpages',
    'users',
    'appconfig',
)


# CORS Headers
# https://github.com/ottoyiu/django-cors-headers

CORS_ORIGIN_ALLOW_ALL = True

CORS_EXPOSE_HEADERS = [
    'X-Pagination-Total',
    'X-Pagination-Prev',
    'X-Pagination-Next',
]

# ImageKit
# https://django-imagekit.readthedocs.io/en/latest/configuration.html

IMAGEKIT_DEFAULT_CACHEFILE_STRATEGY = 'utils.imagekit.NoopStrategy'
IMAGEKIT_SPEC_CACHEFILE_NAMER = 'imagekit.cachefiles.namers.source_name_dot_hash'
IMAGEKIT_CACHEFILE_DIR = 'thumbs'


# Logging
# https://docs.djangoproject.com/en/2.1/topics/logging/

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '[{levelname}] {asctime} {module} {message}',
            'style': '{',
        },
        'simple': {
            'format': '[{levelname}] {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
    },
    'loggers': {
        'pgqueue': {
            'handlers': ['console'],
            'level': 'INFO',
        },
        'orders.paypal': {
            'handlers': ['console'],
            'level': 'INFO',
        },
    },
}

# Paypal

PAYPAL_TEST_SIGNATURE = 'fb182d65-c3ac-4212-b5e1-892a9b21c414'
PAYPAL_API_MODE = 'sandbox'
PAYPAL_CLIENT_ID = ''
PAYPAL_SECRET = ''
PAYPAL_WEBHOOK_ID = ''

# Sendinblue

SENDINBLUE_API_KEY = ''
SENDINBLUE_LIST_IDS = []

# Recaptcha

RECAPTCHA_SECRET_KEY = ''
RECAPTCHA_WILD_CODE = None

# Local settings
# https://github.com/sobolevn/django-split-settings

SENTRY_DSN = None

from split_settings.tools import optional, include
include(optional('settings_local.py'))


# Debug toolbar
# https://django-debug-toolbar.readthedocs.io/en/latest/configuration.html

if DEBUG:
    MIDDLEWARE.append('debug_toolbar.middleware.DebugToolbarMiddleware')
    INSTALLED_APPS.append('debug_toolbar')
    INTERNAL_IPS = ['127.0.0.1']


# Sentry

if SENTRY_DSN is not None:
    import sentry_sdk
    from sentry_sdk.integrations.django import DjangoIntegration
    sentry_sdk.init(dsn=SENTRY_DSN, integrations=[DjangoIntegration()])
