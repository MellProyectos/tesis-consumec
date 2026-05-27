
from configuracion_manual.tasks import iniciar_monitoreo_continuo

def start():
    iniciar_monitoreo_continuo(intervalo_segundos=0.5)
