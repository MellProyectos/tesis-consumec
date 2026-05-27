# configuracion_manual/beat_schedule.py
from celery.schedules import crontab
from django.conf import settings


beat_schedule = {

    'ejecutar-lecturas-cada-minuto': {
        'task': 'configuracion_manual.tasks.tarea_periodica_lecturas',
        'schedule': crontab(minute='*/1'), 
    },
    

    'calcular-intervalos-confianza-diario': {
        'task': 'configuracion_manual.tasks.calcular_intervalos_confianza',
        'schedule': crontab(hour=0, minute=0),  # Medianoche
    },
    
   
    'limpiar-lecturas-antiguas': {
        'task': 'configuracion_manual.tasks.limpiar_lecturas_antiguas',
        'schedule': crontab(day_of_week=0, hour=2, minute=0),  
    },
}

