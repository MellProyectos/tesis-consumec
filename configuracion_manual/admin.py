from django.contrib import admin

"""# admin.py - versión corregida

from django.db import transaction
from django.db.models import Q
from configuracion_manual.models import UnidadMedida, ParametroMaestro, Dispositivo, ConfiguracionParametro

@admin.register(UnidadMedida)
class UnidadMedidaAdmin(admin.ModelAdmin):
    list_display = ("nombre", "simbolo")

@admin.register(ParametroMaestro)
class ParametroMaestroAdmin(admin.ModelAdmin):
    list_display = ("nombre", "unidad_default")

@admin.register(Dispositivo)
class DispositivoAdmin(admin.ModelAdmin):
    list_display = ("nombre", "ip_dispositivo", "unit_id", "localizacion")

@admin.register(ConfiguracionParametro)
class ConfiguracionParametroAdmin(admin.ModelAdmin):
    list_display = ("dispositivo", "parametro_maestro", "codigo_modbus", "unidad_medida")

def cargar_datos_iniciales():
    
    with transaction.atomic():
        # Verificar si ya hay datos cargados
        from django.core.cache import cache
        from django.conf import settings
        
        cache_key = 'datos_iniciales_cargados'
        
        # Verificar si ya se cargaron los datos
        if cache.get(cache_key):
            print("✅ Los datos iniciales ya fueron cargados previamente")
            return
        
        # 1️⃣ Crear unidades de medida si no existen
        unidades = {
            "V": "Voltio",
            "A": "Amperio",
            "W": "Watt",
            "Wh": "Watt-hora",
            "VA": "Volt-amperio",
            "PF": "Factor de Potencia",
            "VAR": "Voltio-Amperio Reactivo",
            "kWh": "Kilowatt-hora"
        }
        
        unidades_creadas = 0
        for simbolo, nombre in unidades.items():
            obj, created = UnidadMedida.objects.get_or_create(
                simbolo=simbolo,
                defaults={"nombre": nombre}
            )
            if created:
                unidades_creadas += 1
        
        # 2️⃣ Crear parámetros maestros si no existen
        parametros = {
            "L1VOLTAGE": (42514, "V"),
            "L2VOLTAGE": (42516, "V"),
            "L3VOLTAGE": (42518, "V"),
            "L1CURRENT": (42530, "A"),
            "L2CURRENT": (42532, "A"),
            "L3CURRENT": (42534, "A"),
            "TOTALACTIVEPOWER": (42544, "W"),
            "L1ACTIVEPOWER": (42546, "W"),
            "L2ACTIVEPOWER": (42548, "W"),
            "L3ACTIVEPOWER": (42550, "W"),
            "TOTALPOWERFACTOR": (42576, "PF"),
            "L1POWERFACTOR": (42578, "PF"),
            "L2POWERFACTOR": (42580, "PF"),
            "L3POWERFACTOR": (42582, "PF"),
            "APPARENTPOWER": (42592, "VA"),
            "IMPORTACTIVEDEMAND": (36880, "W"),
            "EXPORTACTIVEDEMAND": (36898, "W"),
            "IMPORTACTIVEENERGY": (32784, "Wh"),
            "EXPORTACTIVEENERGY": (32800, "Wh"),
            "TOTALYIELD": (30775, "Wh"),
            "POWER": (30769, "W"),
            "REACTIVE_POWER": (30805, "VAR"),
            "AC_VOLTAGE_L1": (30783, "V"),
            "AC_CURRENT_L1": (30787, "A"),
            "DC_POWER_INPUT": (30773, "W"),
            "DAILY_YIELD": (30535, "Wh"),
            "CONDITION": (30201, "PF")
        }
        
        parametros_creados = 0
        for nombre, (codigo, unidad_simbolo) in parametros.items():
            try:
                unidad = UnidadMedida.objects.get(simbolo=unidad_simbolo)
                obj, created = ParametroMaestro.objects.get_or_create(
                    nombre=nombre,
                    defaults={"unidad_default": unidad}
                )
                if created:
                    parametros_creados += 1
            except UnidadMedida.DoesNotExist:
                print(f"⚠️ Unidad {unidad_simbolo} no encontrada para {nombre}")
        
        # 3️⃣ Solo crear dispositivos si NO HAY NINGUNO
        if Dispositivo.objects.count() == 0:
            dispositivos_data = [
                ("Medidor Principal", "192.168.36.147", 1, "1234", "Sala de Control"),
                ("Inversor Solar", "192.168.36.248", 1, "abcd", "Sala de Proycto"),
                ("PLC Automatización", "192.168.0.103", 1, "plc1", "Planta Baja"),
            ]
            
            dispositivos_creados = 0
            for nombre, ip, unit_id, codigo, loc in dispositivos_data:
                try:
                    disp, created = Dispositivo.objects.get_or_create(
                        ip_dispositivo=ip,
                        defaults={
                            "nombre": nombre,
                            "unit_id": unit_id,
                            "codigo_acceso": codigo,
                            "localizacion": loc
                        }
                    )
                    if created:
                        dispositivos_creados += 1
                        
                        # 4️⃣ Asignar parámetros solo al dispositivo creado
                        for nombre_param, (parametro_obj, codigo_modbus) in ParametroMaestro.objects.filter(
                            nombre__in=parametros.keys()
                        ).values_list('nombre', 'id', 'unidad_default_id'):
                            # Buscar el código modbus del diccionario
                            codigo_modbus_original = parametros.get(nombre_param, (None, None))[0]
                            if codigo_modbus_original:
                                ConfiguracionParametro.objects.get_or_create(
                                    dispositivo=disp,
                                    parametro_maestro_id=parametro_obj,
                                    defaults={
                                        "codigo_modbus": codigo_modbus_original,
                                        "unidad_medida_id": unidad_id
                                    }
                                )
                except Exception as e:
                    print(f"⚠️ Error creando dispositivo {nombre}: {e}")
        
        # Marcar como cargado en cache (24 horas)
        cache.set(cache_key, True, 86400)
        
        print(f"✅ Datos iniciales cargados: {unidades_creadas} unidades, {parametros_creados} parámetros")
        if dispositivos_creados > 0:
            print(f"✅ {dispositivos_creados} dispositivos creados")

# ========== INICIALIZACIÓN CONTROLADA ==========

# Variable para controlar si ya se ejecutó
_DATOS_INICIALES_CARGADOS = False

def inicializar_datos_una_vez():
    
    global _DATOS_INICIALES_CARGADOS
    
    if _DATOS_INICIALES_CARGADOS:
        return
    
    try:
        # Condición más estricta: solo cargar si realmente no hay nada
        if (UnidadMedida.objects.count() == 0 and 
            ParametroMaestro.objects.count() == 0 and 
            Dispositivo.objects.count() == 0):
            
            print(" Cargando datos iniciales por primera vez...")
            cargar_datos_iniciales()
            _DATOS_INICIALES_CARGADOS = True
            print(" Datos iniciales cargados exitosamente")
        else:
            print("ℹ Ya existen datos en el sistema, omitiendo carga inicial")
            _DATOS_INICIALES_CARGADOS = True
            
    except Exception as e:
        print(f"⚠️ Error en inicialización: {e}")
        # No marcar como cargado si hubo error"""