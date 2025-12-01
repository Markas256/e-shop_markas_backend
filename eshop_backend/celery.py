import os
from celery import Celery

# Set the default Django settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'eshop_backend.settings')

app = Celery('eshop_backend')

# Load settings from Django settings.py (CELERY_*)
app.config_from_object('django.conf:settings', namespace='CELERY')

# Autodiscover tasks.py in all installed apps
app.autodiscover_tasks()

@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')
