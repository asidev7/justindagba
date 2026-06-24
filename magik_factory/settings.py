"""
Django settings for Magik Factory Studio.
"""
import os
from pathlib import Path

from decouple import config, Csv

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = config('SECRET_KEY', default='django-insecure-change-me-in-production-magik-factory')
DEBUG = config('DEBUG', default=True, cast=bool)
ALLOWED_HOSTS = config(
    'ALLOWED_HOSTS',
    default='localhost,127.0.0.1,0.0.0.0,magikfactorystudio.com,www.magikfactorystudio.com,'
            '.ngrok-free.dev,.ngrok-free.app,.ngrok.io',
    cast=Csv(),
)

# Origines de confiance pour le CSRF (domaine HTTPS + tunnels ngrok)
CSRF_TRUSTED_ORIGINS = config(
    'CSRF_TRUSTED_ORIGINS',
    default='https://magikfactorystudio.com,https://www.magikfactorystudio.com,'
            'https://*.ngrok-free.dev,https://*.ngrok-free.app,https://*.ngrok.io',
    cast=Csv(),
)

INSTALLED_APPS = [
    'jazzmin',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    # Local
    'core',
]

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

ROOT_URLCONF = 'magik_factory.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'core.context_processors.site_globals',
            ],
        },
    },
]

WSGI_APPLICATION = 'magik_factory.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'fr-fr'
TIME_ZONE = 'Africa/Porto-Novo'
USE_I18N = True
USE_TZ = True

STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [BASE_DIR / 'static']

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

STORAGES = {
    'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    'staticfiles': {'BACKEND': 'whitenoise.storage.CompressedStaticFilesStorage'},
}

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Email (dev: console backend)
EMAIL_BACKEND = config(
    'EMAIL_BACKEND',
    default='django.core.mail.backends.console.EmailBackend',
)
EMAIL_HOST = config('EMAIL_HOST', default='')
EMAIL_HOST_USER = config('EMAIL_HOST_USER', default='')
EMAIL_HOST_PASSWORD = config('EMAIL_HOST_PASSWORD', default='')
EMAIL_PORT = config('EMAIL_PORT', default=587, cast=int)
EMAIL_USE_TLS = config('EMAIL_USE_TLS', default=True, cast=bool)

# ---------------------------------------------------------------------------
# Jazzmin — interface d'administration
# ---------------------------------------------------------------------------
JAZZMIN_SETTINGS = {
    'site_title': 'Magik Factory Studio',
    'site_header': 'Magik Factory',
    'site_brand': 'Magik Factory Studio',
    'site_logo': None,
    'welcome_sign': 'Bienvenue sur le tableau de bord Magik Factory',
    'copyright': 'Magik Factory Studio',
    'search_model': ['core.Project', 'core.Service', 'core.ContactMessage'],

    # Ordre des applications et des modèles dans le menu latéral
    'order_with_respect_to': [
        'core',
        'core.Project',
        'core.Service',
        'core.Stat',
        'core.Testimonial',
        'core.Partner',
        'core.FAQ',
        'core.ContactMessage',
        'auth',
    ],

    # Icônes (FontAwesome 5) par application / modèle
    'icons': {
        'auth': 'fas fa-users-cog',
        'auth.user': 'fas fa-user',
        'auth.Group': 'fas fa-users',
        'core': 'fas fa-bolt',
        'core.Project': 'fas fa-folder-open',
        'core.Service': 'fas fa-cube',
        'core.Stat': 'fas fa-chart-line',
        'core.Testimonial': 'fas fa-quote-right',
        'core.Partner': 'fas fa-handshake',
        'core.FAQ': 'fas fa-question-circle',
        'core.ContactMessage': 'fas fa-envelope',
    },
    'default_icon_parents': 'fas fa-chevron-circle-right',
    'default_icon_children': 'fas fa-circle',

    'show_ui_builder': False,
    'changeform_format': 'horizontal_tabs',
    'related_modal_active': True,
    'language_chooser': False,
}

JAZZMIN_UI_TWEAKS = {
    'theme': 'darkly',
    'dark_mode_theme': 'darkly',
    'navbar': 'navbar-dark',
    'sidebar': 'sidebar-dark-primary',
    'accent': 'accent-purple',
    'navbar_fixed': True,
    'sidebar_fixed': True,
    'brand_colour': 'navbar-dark',
    'button_classes': {
        'primary': 'btn-primary',
        'success': 'btn-success',
    },
}
