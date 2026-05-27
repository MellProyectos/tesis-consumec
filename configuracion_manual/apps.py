# from django.apps import AppConfig
# import threading
# import os


# class ConfiguracionManualConfig(AppConfig):
#     default_auto_field = 'django.db.models.BigAutoField'
#     name = 'configuracion_manual'

#     def ready(self):
#         # Evita doble ejecución (CRÍTICO)
#         if os.environ.get("RUN_MAIN") != "true":
#             return

#         from configuracion_manual.runner import start

#         hilo = threading.Thread(
#             target=start,
#             name="consumec-modbus-thread",
#             daemon=True
#         )
#         hilo.start()

def ready(self):
    if os.environ.get("RUN_MAIN") != "true":
        return

    from configuracion_manual.runner import start

    hilo = threading.Thread(
        target=start,
        name="consumec-modbus-thread",
        daemon=True
    )
    hilo.start()

