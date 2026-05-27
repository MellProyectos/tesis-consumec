# gestor_admin_app/apps.py (versión final)
from django.apps import AppConfig
from django.db.models.signals import post_migrate

class GestoradminAppConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'gestor_admin_app'

    def ready(self):
        from .signals import create_initial_data  # Crear archivo signals.py
        post_migrate.connect(create_initial_data, sender=self)