"""# celery_config.py
from celery import Celery
import os

# Asegurar que apunta al módulo settings correcto de Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'consumec.settings')

app = Celery('consumec')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()"""

# consumec/celery.py
import os
from celery import Celery
from django.conf import settings

# Establecer la configuración de Django por defecto
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'consumec.settings')

app = Celery('consumec')

# Configuración desde settings.py
app.config_from_object('django.conf:settings', namespace='CELERY')

# Auto-descubrir tasks en todas las apps
app.autodiscover_tasks()

@app.task(bind=True, ignore_result=True)
def debug_task(self):
    print(f'Request: {self.request!r}')