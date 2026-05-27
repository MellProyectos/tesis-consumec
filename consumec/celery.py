import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'consumec.settings')

app = Celery('consumec')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()

app.conf.beat_schedule = {
    'leer-todos-dispositivos-modbus-segundo-a-segundo': {
        'task': 'modbus_static_connection_app.tasks.ejecutar_lecturas_modbus', # <--- ¡Cambiar aquí!
        'schedule': 1.0,    # intervalo en segundos
    },
}

app.conf.timezone = 'America/Havana'
app.conf.worker_pool = 'solo'