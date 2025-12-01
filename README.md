# E-Shop Backend (Django + DRF) - Quick Start

1. Create & activate venv
   python -m venv venv
   source venv/bin/activate

2. Install requirements
   pip install -r requirements.txt

3. Create project and app (if not already):
   django-admin startproject eshop_backend .
   python manage.py startapp shop

4. Add 'shop' and 'rest_framework' to INSTALLED_APPS in settings.py
   Set AUTH_USER_MODEL = 'shop.User'

5. Migrate & create superuser
   python manage.py makemigrations
   python manage.py migrate
   python manage.py createsuperuser

6. Run server
   python manage.py runserver

Environment variables to set:
- DJANGO_SECRET_KEY
- DJANGO_DEBUG
- POSTGRES_DB, POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_HOST, POSTGRES_PORT
- MTN_API_URL, MTN_API_KEY (for payment stub)
- AIRTEL_API_URL, AIRTEL_API_KEY
- Any SMS provider keys if used
