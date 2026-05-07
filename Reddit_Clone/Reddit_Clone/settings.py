import os
from pathlib import Path
import dj_database_url # NEW: Parses your Supabase URL

BASE_DIR = Path(__file__).resolve().parent.parent

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = os.environ.get('SECRET_KEY', 'django-insecure-0=8q@s$#o5u6%q6!7wp$=2(zac3ktm@=ee4nnd(q7c0ufaa*@s')

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = 'RENDER' not in os.environ

ALLOWED_HOSTS = ['*','https://reddit-clone-wi9e.onrender.com'] 

# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    
    # Cloudinary apps MUST go before staticfiles
    'django.contrib.staticfiles',
    'cloudinary_storage', 
    'cloudinary',
    
    # Your apps
    'users',
    'communities',
    'posts',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware', # Serves CSS/JS in production
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'Reddit_Clone.urls'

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
                'communities.context_processors.unread_notifications',
                'users.context_processors.notifications_processor',
                'users.context_processors.unread_messages_count',
            ],
        },
    },
]

WSGI_APPLICATION = 'Reddit_Clone.wsgi.application'

# Database
DATABASE_URL = os.environ.get('DATABASE_URL')

if DATABASE_URL:
    # Production on Render with Supabase
    DATABASES = {
        'default': dj_database_url.config(
            default=DATABASE_URL,
            conn_max_age=600,
            ssl_require=True
        )
    }
else:
    # Local Development
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': 'reddit_clone_db',
            'USER': 'postgres',
            'PASSWORD': 'admin123', 
            'HOST': '127.0.0.1',
            'PORT': '5432',
        }
    }

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True


# --- STATIC FILES (CSS, JavaScript, Images) ---
STATIC_URL = '/static/'
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles') 

# --- MEDIA FILES (Cloudinary Setup) ---
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

if 'CLOUDINARY_NAME' in os.environ:
    CLOUDINARY_STORAGE = {
        'CLOUD_NAME': os.environ.get('CLOUDINARY_NAME'),
        'API_KEY': os.environ.get('CLOUDINARY_KEY'),
        'API_SECRET': os.environ.get('CLOUDINARY_SECRET'),
    }

# --- THE FIX: Modern Django STORAGES Dictionary ---
STORAGES = {
    'default': {
        # Use Cloudinary if the keys exist, otherwise use local storage
        'BACKEND': 'cloudinary_storage.storage.MediaCloudinaryStorage' if 'CLOUDINARY_NAME' in os.environ else 'django.core.files.storage.FileSystemStorage',
    },
    'staticfiles': {
        # Force WhiteNoise to serve the CSS/JS files
        'BACKEND': 'whitenoise.storage.CompressedManifestStaticFilesStorage',
    },
}