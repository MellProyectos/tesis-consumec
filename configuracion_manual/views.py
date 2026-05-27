

from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import render,redirect, get_object_or_404
from django.http import JsonResponse, HttpResponseBadRequest
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt, ensure_csrf_cookie
from django.db import transaction
import json
import os
import json
from django.conf import settings
from .models import ArchivoModbus, ConfiguracionModbus
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.db import IntegrityError
from django.contrib.auth.decorators import login_required, user_passes_test
from django.views.decorators.cache import never_cache
from .models import Dispositivo, ParametroMaestro, UnidadMedida, ConfiguracionParametro, ParametroMaestro, UnidadMedida
from .models import (
    ParametroMaestro,
    UnidadMedida,
    Dispositivo,
    ConfiguracionParametro
)
from .forms import ParametroForm, DispositivoForm
def solo_superadmin(user):
    return user.is_superuser

# ================= NORMALIZADOR DE NOMBRES PARA USUARIO =================
import re

def normalizar_nombre_parametro_usuario(nombre_original):
    if not nombre_original:
        return ""

    nombre = nombre_original.upper().strip()

    
    lectura_match = re.match(r"L(\d+)", nombre)
    lectura_txt = ""
    resto = nombre

    if lectura_match:
        lectura_txt = f"Lectura {lectura_match.group(1)}"
        resto = nombre[len(lectura_match.group(0)):] 

    traducciones = {
        "VOLT": "Voltaje",
        "V": "Voltaje",
        "CORR": "Corriente",
        "CORRIENTE": "Corriente",
        "AMP": "Corriente",
        "A": "Corriente",
        "POT": "Potencia",
        "POWER": "Potencia",
        "KW": "Potencia",
        "ENER": "Energía",
        "ENERGIA": "Energía",
        "FREQ": "Frecuencia",
        "HZ": "Frecuencia",
        "TEMP": "Temperatura",
    }

    parametro_txt = ""
    for clave, valor in traducciones.items():
        if clave in resto:
            parametro_txt = valor
            break

    if not parametro_txt:
        parametro_txt = resto.capitalize()

    return f"{lectura_txt} {parametro_txt}".strip()
# =========================================================================

@never_cache
@login_required(login_url='acceder')
@user_passes_test(solo_superadmin, login_url='acceder')
def lista_dispositivo(request):
    dispositivos = Dispositivo.objects.all().order_by('nombre')
    parametros = ParametroMaestro.objects.all().order_by('nombre')
    return render(request, 'configuracion_manual/lista_dispositivos.html', {
        'dispositivos': dispositivos,
        'parametros': parametros
    })



@never_cache
@login_required(login_url='acceder')
@user_passes_test(solo_superadmin, login_url='acceder')
def add_dispositivo(request):  
    if request.method == 'POST':
        form = DispositivoForm(request.POST)
        if form.is_valid():
            try:
             
                dispositivo = form.save()
                
              
                return redirect('lista_dispositivo')
            except Exception as e:
  
                return render(request, 'configuracion_manual/agregar_dispositivo.html', {
                    'form': form,
                    'error': f'Error al crear dispositivo: {str(e)}'
                })
        else:
          
            return render(request, 'configuracion_manual/agregar_dispositivo.html', {
                'form': form
            })
    else:

        form = DispositivoForm()
    
    return render(request, 'configuracion_manual/agregar_dispositivo.html', {
        'form': form
    })


@never_cache
@login_required(login_url='acceder')
@user_passes_test(solo_superadmin, login_url='acceder')
def editar_dispositivo(request, dispositivo_id):
    dispositivo = get_object_or_404(Dispositivo, pk=dispositivo_id)
    
    if request.method == 'POST':
        
        form = DispositivoForm(request.POST, instance=dispositivo)
        if form.is_valid():
            form.save() 
            return redirect('lista_dispositivo') 
        else:
           
            return render(request, 'configuracion_manual/editar_dispositivo.html', {
                'dispositivo': dispositivo,
                'form': form
            })
    
 
    form = DispositivoForm(instance=dispositivo)
    return render(request, 'configuracion_manual/editar_dispositivo.html', {
        'dispositivo': dispositivo,
        'form': form
    })

from django.db import transaction
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
@never_cache
@login_required(login_url='acceder')
@user_passes_test(solo_superadmin, login_url='acceder')
@require_http_methods(["DELETE", "POST"])
@transaction.atomic
def delete_dispositivo(request, dispositivo_id):
    try:
        dispositivo = get_object_or_404(Dispositivo, pk=dispositivo_id)
        
        print(f"🔍 SOLICITUD DELETE recibida para dispositivo: {dispositivo.nombre} (ID: {dispositivo_id})")
        print(f"📊 Método HTTP: {request.method}")
        print(f"👤 Usuario: {request.user}")
        print(f"📦 Cuerpo de la solicitud: {request.body}")
        
      
        dispositivo.delete()
        
        print(f"✅ Dispositivo {dispositivo_id} eliminado exitosamente")
        
        return JsonResponse({
            'success': True,
            'message': f'Dispositivo "{dispositivo.nombre}" eliminado correctamente',
            'dispositivo_id': dispositivo_id
        })
        
    except Exception as e:
        print(f"❌ ERROR eliminando dispositivo {dispositivo_id}: {str(e)}")
        import traceback
        traceback.print_exc()
        
        return JsonResponse({
            'success': False,
            'error': f'Error al eliminar dispositivo: {str(e)}',
            'dispositivo_id': dispositivo_id
        }, status=500)

####################### PARAMETROS DE DISPOSITIVOS ################################
@never_cache
@login_required(login_url='acceder')
@user_passes_test(solo_superadmin, login_url='acceder')
def parametros_dispositivo(request, dispositivo_id):
    dispositivo = get_object_or_404(Dispositivo, pk=dispositivo_id)
    parametros_maestros = ParametroMaestro.objects.all().order_by('nombre')
    
    return render(request, 'configuracion_manual/parametro_dispositivo.html', {
        'dispositivo': dispositivo,
        'parametros_maestros': parametros_maestros
    })

@never_cache
@login_required(login_url='acceder')
@user_passes_test(solo_superadmin, login_url='acceder')
def agregar_parametro_a_dispositivo(request, dispositivo_id):
    if request.method == 'POST':

        return redirect('parametros_dispositivo', dispositivo_id=dispositivo_id)
    return redirect('parametros_dispositivo', dispositivo_id=dispositivo_id)


###################### PARAMETROS MAESTROS ##################################
@never_cache
@login_required(login_url='acceder')
@user_passes_test(solo_superadmin, login_url='acceder')
def add_parametro_maestro(request):
    if request.method == 'POST':
        nombre = request.POST.get('nombre')
        unidad_medida_id = request.POST.get('unidad_medida_id')
        descripcion = request.POST.get('descripcion')
        
    
        unidad_medida = get_object_or_404(UnidadMedida, pk=unidad_medida_id)
        
        ParametroMaestro.objects.create(
            nombre=nombre,
            unidad_default=unidad_medida,
            
        )
        return redirect('lista_dispositivo')

    unidades_medida = UnidadMedida.objects.all().order_by('nombre')
    return render(request, 'configuracion_manual/add_parametro.html', {
        'unidades_medida': unidades_medida
    })


@never_cache
@login_required(login_url='acceder')
@user_passes_test(solo_superadmin, login_url='acceder')
def parametros_dispositivo(request, dispositivo_id, parametro_id_seleccionado=None):
    dispositivo = get_object_or_404(Dispositivo, pk=dispositivo_id)
    parametros_maestros = ParametroMaestro.objects.all().order_by('nombre')
    
    return render(request, 'configuracion_manual/parametro_dispositivo.html', {
        'dispositivo': dispositivo,
        'parametros_maestros': parametros_maestros,
        'parametro_id_seleccionado': parametro_id_seleccionado
    })


@never_cache
@login_required(login_url='acceder')
@user_passes_test(solo_superadmin, login_url='acceder')
def editar_parametro_maestro(request, parametro_id):
    parametro = get_object_or_404(ParametroMaestro, pk=parametro_id)
    unidades_medida = UnidadMedida.objects.all()

    if request.method == 'POST':
      
        nombre_nuevo = request.POST.get('nombre')
        unidad_id_nueva = request.POST.get('unidad_medida_id')

        unidad_nueva = get_object_or_404(UnidadMedida, pk=unidad_id_nueva)

        parametro.nombre = nombre_nuevo
        parametro.unidad_default = unidad_nueva
        parametro.save()
        return redirect('lista_dispositivo')

    return render(request, 'configuracion_manual/editar_parametro.html', {
        'parametro': parametro,
        'unidades_medida': unidades_medida
    })

@never_cache
@login_required(login_url='acceder')
@user_passes_test(solo_superadmin, login_url='acceder')
def lista_parametros_maestros(request):
    """
    Muestra una lista de todos los parámetros maestros.
    """
    parametros_maestros = ParametroMaestro.objects.all().order_by('nombre')
    
    return render(request, 'configuracion_manual/lista_parametros_maestros.html', {
        'parametros_maestros': parametros_maestros
    })




@never_cache
@login_required(login_url='acceder')
@user_passes_test(solo_superadmin, login_url='acceder')
def eliminar_parametro_maestro(request, parametro_id):
    parametro = get_object_or_404(ParametroMaestro, pk=parametro_id)
  
    parametro.delete()
    return JsonResponse({'success': True})



from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.db import IntegrityError

###################### PARAMETROS DE DISPOSITIVOS - VINCULACIÓN ######################
@never_cache
@login_required(login_url='acceder')
@user_passes_test(solo_superadmin, login_url='acceder')
@require_http_methods(["POST"])
@require_http_methods(["POST"])
def agregar_parametro_a_dispositivo(request, dispositivo_id):
    try:
        dispositivo = get_object_or_404(Dispositivo, pk=dispositivo_id)
        
        # Obtener datos del POST
        parametro_maestro_id = request.POST.get('parametro_maestro')
        codigo_modbus = request.POST.get('codigo_modbus')
        
        # Validaciones básicas
        if not all([parametro_maestro_id, codigo_modbus]):
            return JsonResponse({
                'success': False,
                'error': 'Todos los campos son obligatorios'
            }, status=400)
        
        parametro_maestro = get_object_or_404(ParametroMaestro, pk=parametro_maestro_id)
        
        # ✅ USAR LA UNIDAD DE MEDIDA DEL PARÁMETRO MAESTRO
        if not parametro_maestro.unidad_default:
            return JsonResponse({
                'success': False,
                'error': f'El parámetro "{parametro_maestro.nombre}" no tiene unidad de medida definida'
            }, status=400)
        
        # Crear la configuración del parámetro
        configuracion = ConfiguracionParametro.objects.create(
            dispositivo=dispositivo,
            parametro_maestro=parametro_maestro,
            codigo_modbus=codigo_modbus,
            unidad_medida=parametro_maestro.unidad_default  # ✅ Usar unidad del parámetro maestro
        )
        
        return JsonResponse({
            'success': True,
            'message': f'Parámetro "{parametro_maestro.nombre}" agregado al dispositivo',
            'config_id': configuracion.id
        })
        
    except IntegrityError:
        return JsonResponse({
            'success': False,
            'error': 'Este parámetro ya está configurado para el dispositivo'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': f'Error al agregar parámetro: {str(e)}'
        }, status=500)
    

@never_cache
@login_required(login_url='acceder')
@user_passes_test(solo_superadmin, login_url='acceder')
@require_http_methods(["DELETE", "POST"])
def eliminar_parametro_de_dispositivo(request, dispositivo_id, configuracion_id):
    try:
        dispositivo = get_object_or_404(Dispositivo, pk=dispositivo_id)
        configuracion = get_object_or_404(
            ConfiguracionParametro, 
            pk=configuracion_id, 
            dispositivo=dispositivo
        )
        
        parametro_nombre = configuracion.parametro_maestro.nombre
        configuracion.delete()
        
        return JsonResponse({
            'success': True,
            'message': f'Parámetro "{parametro_nombre}" eliminado del dispositivo'
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': f'Error al eliminar parámetro: {str(e)}'
        }, status=500)
@never_cache
@login_required(login_url='acceder')
@user_passes_test(solo_superadmin, login_url='acceder')
def parametros_dispositivo(request, dispositivo_id):
    dispositivo = get_object_or_404(Dispositivo, pk=dispositivo_id)
    parametros_maestros = ParametroMaestro.objects.all().order_by('nombre')
    
   
    parametros_configurados_ids = dispositivo.configuraciones_parametros.values_list('parametro_maestro_id', flat=True)
    parametros_disponibles = parametros_maestros.exclude(id__in=parametros_configurados_ids)
    
    return render(request, 'configuracion_manual/parametro_dispositivo.html', {
        'dispositivo': dispositivo,
        'parametros_maestros': parametros_disponibles,
        'parametros_configurados': dispositivo.configuraciones_parametros.all()
    })


################# generar modbus.py ####################################
import os
import json
from django.conf import settings
from .models import ArchivoModbus, ConfiguracionModbus

def modbus_conexion_rtu(dispositivo, parametros_config, ip_dispositivo, unit_id, puerto, usar_rs485):
    """
    Genera archivo modbus para dispositivos con protocolo RTU corregido
    """
   
    def formatear_diccionario_parametros(parametros_dict):
        lines = []
        for key, value in parametros_dict.items():
            lines.append(f'            "{key}": {{')
            for sub_key, sub_value in value.items():
                if isinstance(sub_value, str):
                    lines.append(f'                "{sub_key}": "{sub_value}",')
                else:
                    lines.append(f'                "{sub_key}": {sub_value},')
            lines.append('            },')
        return '\n'.join(lines)
    
    parametros_formateados = formatear_diccionario_parametros(parametros_config)
    

    if usar_rs485:
        protocolo = "RS485 (RTU over TCP)"
        framer_code = "framer='rtu',  # RS485 (RTU over TCP)"
        usar_rs485_value = "True"
    else:
        protocolo = "Modbus TCP"
        framer_code = "# framer='socket'  # Modbus TCP estándar"
        usar_rs485_value = "False"
    
    contenido = f'''# Archivo Modbus generado automáticamente para {dispositivo.nombre}
# Archivo Modbus generado automáticamente para {dispositivo.nombre}
# Dispositivo ID: {dispositivo.id}
# IP: {ip_dispositivo}
# Unit ID: {unit_id}
# Protocolo: {protocolo}
# Tipo: Dispositivo estándar

import struct
import json
import time
from datetime import datetime
from pymodbus.client import ModbusTcpClient

class DispositivoModbus:
    def __init__(self):
        self.ip = "{ip_dispositivo}"
        self.unit_id = {unit_id}
        self.port = {puerto}
        self.usar_rs485 = {usar_rs485_value}
        self.es_inversor_sma = False  
        self.client = None
        self.parametros = {{
{parametros_formateados}
        }}
        self.tiempo_ultima_lectura = 0 
    
    def conectar(self):
        """Establece conexión con el dispositivo Modbus"""
        try:
            self.client = ModbusTcpClient(
                self.ip,
                port=self.port,
                {framer_code}
                timeout=3,
                retries=3
            )
            print(f"Conectando via {protocolo} a {{self.ip}}:{{self.port}}")
            conexion_establecida = self.client.connect()
            
           
          
            if conexion_establecida and self.es_inversor_sma and hasattr(self, 'codigo_acceso') and self.codigo_acceso:
                print("Dispositivo SMA detectado, aplicando desbloqueo...")
                if not self._desbloquear_sma():
                    print("Advertencia: No se pudo desbloquear inversor SMA")
                 
            elif conexion_establecida and self.es_inversor_sma:
                print("Dispositivo SMA detectado pero sin código de acceso - modo lectura limitada")
            elif conexion_establecida:
                print("Dispositivo no-SMA conectado correctamente")
                
            return conexion_establecida
        except Exception as e:
            print(f"Error conectando a {{self.ip}}: {{e}}")
            return False

   

    def _desbloquear_sma(self):
        """
        Desbloqueo específico para inversores SMA
        Solo se ejecuta si el dispositivo tiene código de acceso
        """
        try:
          
            if not hasattr(self, 'codigo_acceso') or not self.codigo_acceso:
                print("Dispositivo no requiere desbloqueo (sin código de acceso)")
                return True  
            
            print("Iniciando desbloqueo SMA...")
            print(f"Código de acceso: {{self.codigo_acceso}}")
            
         
            codigo = self.codigo_acceso.zfill(8)  # Asegurar 8 caracteres
            valor1 = int(codigo[:4], 16) if all(c in '0123456789ABCDEFabcdef' for c in codigo[:4]) else 0
            valor2 = int(codigo[4:], 16) if all(c in '0123456789ABCDEFabcdef' for c in codigo[4:]) else 0
            
            
            registros_desbloqueo = [
                (0xE21E, valor1),  
                (0xE21F, valor2),
            ]
            
            for registro, valor in registros_desbloqueo:
                try:
                    result = self.client.write_register(
                        address=registro,
                        value=valor,
                        slave=self.unit_id
                    )
                    
                    if result.isError():
                        print(f"Error escribiendo en registro {{hex(registro)}}")
                        return False
                    
                    time.sleep(0.1) 
                    
                except Exception as e:
                    print(f"Excepción durante desbloqueo SMA (registro {{hex(registro)}}): {{e}}")
                    continue
            
            print("Desbloqueo SMA completado")
            time.sleep(0.1)  
            return True
            
        except Exception as e:
            print(f"Error en desbloqueo SMA: {{e}}")
            return False
    
    def verificar_conexion(self):
        """Verificación en 2 pasos - verifica si el dispositivo está disponible"""
        try:
        
            if not self.client or not self.client.is_socket_open():
                print("Paso 1 falló: Socket no está abierto")
                return False
            
          
            if self.parametros:
                primer_param = list(self.parametros.keys())[0]
                param_config = self.parametros[primer_param]
                
    
                if self.es_inversor_sma and hasattr(self, 'codigo_acceso') and self.codigo_acceso:
                    try:
                    
                        result = self.client.read_holding_registers(
                            address=param_config["codigo_modbus"],
                            count=1,
                            slave=self.unit_id
                        )
                        
                        if result.isError():
                      
                            print("Posible bloqueo SMA detectado, intentando re-desbloqueo...")
                            if hasattr(self, '_desbloquear_sma'):
                                self._desbloquear_sma()
                                time.sleep(0.3)
                    
                    except Exception as e:
                        print(f"Error en verificación SMA: {{e}}")
                
                
                result = self.client.read_holding_registers(
                    address=param_config["codigo_modbus"],
                    count=1,
                    slave=self.unit_id
                )
                
                if result.isError():
                    print("Paso 2 falló: Error en lectura de prueba")
                    return False
            
            print("Verificación en 2 pasos exitosa")
            return True
            
        except Exception as e:
            print(f"Error en verificación de conexión: {{e}}")
            return False
    
    def desconectar(self):
        """Cierra la conexión Modbus"""
        if self.client:
            self.client.close()
    
    def leer_parametro(self, nombre_parametro):
        """Lee un parámetro específico del dispositivo"""
        if nombre_parametro not in self.parametros:
            raise ValueError(f"Parámetro '{{nombre_parametro}}' no configurado")
        
        param = self.parametros[nombre_parametro]
        try:
          
            tiempo_actual = time.time()
            tiempo_desde_ultima_lectura = tiempo_actual - self.tiempo_ultima_lectura
            if tiempo_desde_ultima_lectura < 0.05:  # 50ms entre lecturas
                time.sleep(0.05 - tiempo_desde_ultima_lectura)
            
            # Determinar count según tipo de dato
            count = 2 if param["tipo_dato"] in ["float", "uint32"] else 1
            
          
            if not self.client or not self.client.is_socket_open():
                print("Advertencia: Conexión no está disponible")
                return None
            
         
            result = self.client.read_holding_registers(
                address=param["codigo_modbus"],
                count=count,
                slave=self.unit_id
            )
            
          
            self.tiempo_ultima_lectura = time.time()
            
            if result.isError():
                print(f"Error leyendo parámetro {{nombre_parametro}}")
                
            
             
                if not self.client.is_socket_open():
                    print("Problemas de conexión, intentando verificar...")
                    if not self.verificar_conexion():
                        print("Conexión perdida")
                
                return None
            
          
            if param["tipo_dato"] == "float":
              
                valor_bytes = struct.pack('>HH', result.registers[0], result.registers[1])
                valor = struct.unpack('>f', valor_bytes)[0]
            elif param["tipo_dato"] == "uint32":
              
                valor = (result.registers[0] << 16) | result.registers[1]
            else:
               
                valor = result.registers[0]
            
 
            valor *= param["escala"]
            
           
            valor = self._aplicar_conversion_unidades(valor, param["unidad"])
            
            return {{
                "parametro": nombre_parametro,
                "valor": valor,
                "unidad": param["unidad"],
                "timestamp": datetime.now().isoformat()
            }}
            
        except Exception as e:
            print(f"Error leyendo {{nombre_parametro}}: {{e}}")
            
           
            print("Error en lectura, verificando estado de conexión...")
            if not self.verificar_conexion():
                print("Conexión comprometida")
            
            return None
    
    def _aplicar_conversion_unidades(self, valor, unidad):
        """Aplica conversiones básicas de unidades si es necesario"""
        try:
        
            if unidad == "kW":
                return valor * 1000
         
            elif unidad == "MW":
                return valor * 1000000
    
            elif unidad == "kWh":
                return valor * 1000
         
            elif unidad == "MWh":
                return valor * 1000000
            
            else:
                return valor
        except:
            return valor
    
    def leer_todos_parametros(self):
        """Lee todos los parámetros configurados"""
        resultados = {{}}
        
    
        self.tiempo_ultima_lectura = time.time()
        
        for nombre_param in self.parametros.keys():
            resultado = self.leer_parametro(nombre_param)
            if resultado:
                resultados[nombre_param] = resultado
            # La pausa entre lecturas ya se maneja en leer_parametro()
            
        return resultados
    
    def estado_conexion(self):
        """Verifica el estado de la conexión"""
        if self.client:
            return self.client.is_socket_open()
        return False

    def obtener_json_medicion(self):
        try:
           
            if not self.verificar_conexion():
                print("Advertencia: Dispositivo no responde adecuadamente")
                # Intentar reconexión
                self.desconectar()
                time.sleep(0.2)
                if not self.conectar():
                    return None
                
            resultados = self.leer_todos_parametros()
            if resultados:
                data = {{
                    "dispositivo": self.ip,
                    "unit_id": self.unit_id,
                    "timestamp": datetime.now().isoformat(),
                    "mediciones": resultados
                }}
                
           
                if self.es_inversor_sma:
                    data["es_inversor_sma"] = True
                if self.usar_rs485:
                    data["protocolo"] = "RS485 (RTU)"
                else:
                    data["protocolo"] = "Modbus TCP"
                    
                return data
            return None
        except Exception as e:
            print(f"Error obteniendo JSON de medición: {{e}}")
            return None

    def ejecutar_ciclo_medicion(self, intervalo=0.5):
        """Ejecuta un ciclo continuo de medición"""
        intentos = 0
        max_intentos = 3
        
        try:
            while True:
               
                intervalo_actual = intervalo * 2 if self.es_inversor_sma else intervalo
                
            
                if not self.verificar_conexion():
                    print("[ALERTA] Problemas de conexión, intentando reconectar...")
                    self.desconectar()
                    time.sleep(0.2)
                    if not self.conectar():
                        intentos += 1
                        print(f"[ALERTA] Error de reconexión ({{intentos}}/{{max_intentos}})")
                        
                        if intentos >= max_intentos:
                            print("[FALLO] Máximo de intentos de reconexión alcanzado. Deteniendo...")
                            break
                        continue
                    else:
                        intentos = 0
                        print("[OK] Reconexión exitosa")
                
               
                medicion_json = self.obtener_json_medicion()
                
                if medicion_json is not None:
                    # Convertir a JSON string
                    json_str = json.dumps(medicion_json, indent=2)
                    print(f"[{{datetime.now()}}] Datos leídos:")
                    print(json_str)
                    
                    intentos = 0
                else:
                    intentos += 1
                    print(f"[ALERTA] Error de lectura ({{intentos}}/{{max_intentos}})")
                    
                    if intentos >= max_intentos:
                        print("[FALLO] Máximo de intentos alcanzado. Deteniendo...")
                        break
                    
                    self.desconectar()
                    time.sleep(0.3)
                    self.conectar()
                
                time.sleep(intervalo_actual)
                
        except KeyboardInterrupt:
            print("[INFO] Ejecución detenida por el usuario")
        finally:
            self.cerrar_conexiones()

    def cerrar_conexiones(self):
     
        if self.client:
            self.client.close()
        print("[INFO] Conexiones cerradas correctamente")


def crear_cliente():
   
    return DispositivoModbus()


if __name__ == "__main__":
    cliente = crear_cliente()
    
    try:
        if cliente.conectar():
            print("[OK] Iniciando ciclo de medición...")
            cliente.ejecutar_ciclo_medicion()
        else:
            print("[FALLO] No se pudo establecer comunicación Modbus")
            
    except Exception as e:
        print(f"[ERROR CRÍTICO] {{str(e)}}")
    finally:
        cliente.cerrar_conexiones()
'''
    
    return contenido

def modbus_conexion_sma(
    dispositivo,
    parametros_config,
    ip_dispositivo,
    unit_id,
    puerto,
    usar_rs485,
    codigo_acceso
):
    """
    Genera archivo Modbus SMA con el formato EXACTAMENTE IGUAL al archivo
    'dispositivo2.py' proporcionado por el usuario.
    """
    
    tipo_map = {
        'float': 'float',
        'uint': 'uint',
        'uint32': 'uint',
        'int': 'int',
    }


    params_lines = []
    for nombre, cfg in parametros_config.items():
        tipo = tipo_map.get(cfg['tipo_dato'], 'float')
    
        params_lines.append(f"    '{nombre}': {{'address': {cfg['codigo_modbus']}, 'type': '{tipo}'}},")
    params_str = "\n".join(params_lines)

   
    plantilla = '''

# Dispositivo ID: {{ dispositivo_id }}
# IP: {{ ip }}
# Unit ID: {{ unit_id }}
# Código de Acceso: {{ codigo_acceso }}
# Protocolo: Modbus SMA
# Tipo: Inversor SMA (Requiere desbloqueo)
from pymodbus.client import ModbusTcpClient
from pymodbus.payload import BinaryPayloadDecoder
from pymodbus.constants import Endian
from datetime import datetime
import time
import json


INVERTER_PARAMS = {
{{ params }}
}


CONDITION_MAP = {
    35: "fault",
    303: "Off",
    307: "Ok",
    455: "warning"
}

class MedidorSMA:
  
    es_inversor_sma = True
    usar_rs485 = {{ usar_rs485 }}

    def __init__(self, host, port={{ puerto }}):
        self.host = host
        self.port = port
        self.client = None

    def conectar_modbus(self):
        """Establece conexión con el inversor SMA"""
        try:
            self.client = ModbusTcpClient(host=self.host, port=self.port)
            return self.client.connect()
        except Exception as e:
            print(f"Error de conexión Modbus: {{e}}")
            return False

    def _leer_registro_32bits(self, registro, tipo='uint'):
        """Método genérico para leer registros de 32 bits"""
        try:
            if not self.client.connected:
                if not self.conectar_modbus():
                    return None

          
            self.client.write_register(
                address=30529,
                value={{ codigo_acceso }},
                slave={{ unit_id }}
            )

       
            response = self.client.read_holding_registers(
                address=registro,
                count=2,
                slave={{ unit_id }}
            )

            if response.isError():
                print(f"Error Modbus (reg {{registro}}): {{response}}")
                return None

            decoder = BinaryPayloadDecoder.fromRegisters(
                response.registers,
                byteorder=Endian.BIG,
                wordorder=Endian.BIG
            )
            
            if tipo == 'uint':
                return decoder.decode_32bit_uint()
            elif tipo == 'float':
                return decoder.decode_32bit_float()
            else:
                print(f"Tipo de dato no soportado: {{tipo}}")
                return None

        except Exception as e:
            print(f"Error al leer registro {{registro}}: {{e}}")
            return None

    def _obtener_unidad_parametro(self, param_name):
        """Determina la unidad de medida basada en el nombre del parámetro"""
        param_name = param_name.upper()
        
        if any(word in param_name for word in ['VOLTAGE', 'VOLTAJE']):
            return "V"
        elif any(word in param_name for word in ['CURRENT', 'CORRIENTE', 'AMP']):
            return "A"
        elif any(word in param_name for word in ['POWER', 'POTENCIA']):
            return "W"
        elif any(word in param_name for word in ['YIELD', 'ENERGIA', 'ENERGY']):
            return "kWh"
        elif 'FACTOR' in param_name:
            return "PF"

        else:
            return ""

    def leer_todos_parametros(self):
        """Lee todos los parámetros del inversor y retorna un diccionario NORMALIZADO"""
        try:
            resultados = {{}}
            
            for param_name, config in INVERTER_PARAMS.items():
                valor = self._leer_registro_32bits(config['address'], config['type'])
                
                if valor is not None:
                  
                    if 'YIELD' in param_name:
                        valor = valor / 1000.0
                    
               
                    resultados[param_name] = {{
                        "parametro": param_name,
                        "valor": valor,
                        "unidad": self._obtener_unidad_parametro(param_name),
                        "timestamp": datetime.now().isoformat()
                    }}
            
            return resultados
            
        except Exception as e:
            print(f"[ERROR LECTURA PARAMETROS] {{str(e)}}")
            return {{}}

    def obtener_json_medicion(self):
        """Obtiene todos los parámetros y retorna un JSON con la estructura de la tabla"""
        parametros = self.leer_todos_parametros()
        
        if not parametros:
            return None
            
        return {{
            "timestamp": datetime.now().isoformat(),
            "total_yield_kwh": parametros.get('TOTALYIELD', {{}}).get('valor'),
            "power_ac_w": parametros.get('POWER', {{}}).get('valor'),
            "reactive_power_var": parametros.get('REACTIVE_POWER', {{}}).get('valor'),
            "ac_voltage_l1_v": parametros.get('AC_VOLTAGE_L1', {{}}).get('valor'),
            "ac_current_l1_a": parametros.get('AC_CURRENT_L1', {{}}).get('valor'),
            "dc_power_input_w": parametros.get('DC_POWER_INPUT', {{}}).get('valor'),
            "daily_yield_kwh": parametros.get('DAILY_YIELD', {{}}).get('valor'),
            
        }}

    def ejecutar_ciclo_medicion(self, intervalo=0.5):
        """Ciclo continuo de lectura de parámetros"""
        try:
            print("\\n--- MONITOREO SMA SUNNY BOY 2.5 ---")
            print("(Presiona Ctrl+C para detener)\\n")
            
            while True:
                medicion_json = self.obtener_json_medicion()
                
                if medicion_json is not None:
                    json_str = json.dumps(medicion_json, indent=2)
                    print(f"[{{datetime.now()}}] Datos leídos:")
                    print(json_str)
                else:
                    print(f"[{{datetime.now()}}] Error en la lectura de parámetros")
                
                time.sleep(intervalo)
                
        except KeyboardInterrupt:
            print("\\nMonitoreo detenido por el usuario")
        finally:
            if self.client:
                self.client.close()

    def conectar(self):
        return self.conectar_modbus()

    def desconectar(self):
        if self.client:
            self.client.close()

    def estado_conexion(self):
        if self.client:
            return self.client.is_socket_open()
        return False

    def verificar_conexion(self):
        return self.estado_conexion()

    def leer_parametro(self, nombre_parametro):
        if nombre_parametro not in INVERTER_PARAMS:
            raise ValueError(f"Parámetro '{{nombre_parametro}}' no configurado")

        cfg = INVERTER_PARAMS[nombre_parametro]
        valor = self._leer_registro_32bits(cfg['address'], cfg['type'])

        if valor is None:
            return None

        if 'YIELD' in nombre_parametro:
            valor = valor / 1000.0
            
        if nombre_parametro == 'CONDITION':
            valor = CONDITION_MAP.get(valor, "unknown")

        return {{
            "parametro": nombre_parametro,
            "valor": valor,
            "unidad": self._obtener_unidad_parametro(nombre_parametro),
            "timestamp": datetime.now().isoformat()
        }}

    def obtener_json_medicion_django(self):
        """Versión normalizada compatible con el sistema Django"""
        datos = self.leer_todos_parametros()
        
        return {{
            "dispositivo": self.host,
            "unit_id": {{ unit_id }},
            "timestamp": datetime.now().isoformat(),
            "mediciones": datos,
            "es_inversor_sma": True,
            "protocolo": "Modbus TCP"
        }}

def crear_cliente():
    return MedidorSMA(host="{{ ip }}", port={{ puerto }})

if __name__ == "__main__":
    SMA_IP = "{{ ip }}"

    inversor = MedidorSMA(host=SMA_IP)
    
    try:
        if inversor.conectar_modbus():
            print(f"Conexión establecida con inversor SMA en {{SMA_IP}}")
            
         
            print("\\n--- TEST DE LECTURA ---")
            datos = inversor.leer_todos_parametros()
            for nombre, info in datos.items():
                print(f"{{nombre}}: {{info['valor']}} {{info['unidad']}}")
            
            
            print("\\n--- TEST JSON DJANGO ---")
            json_django = inversor.obtener_json_medicion_django()
            print(f"Estructura correcta: {{'mediciones' in json_django}}")
            
            inversor.ejecutar_ciclo_medicion(intervalo=0.5)
        else:
            print("Error: No se pudo conectar al inversor")
    except Exception as e:
        print(f"Error crítico: {{e}}")
    finally:
        print("Programa terminado")
'''

    
    contenido = plantilla.replace('{{ dispositivo_id }}', str(dispositivo.id))
    contenido = contenido.replace('{{ ip }}', ip_dispositivo)
    contenido = contenido.replace('{{ unit_id }}', str(unit_id))
    contenido = contenido.replace('{{ puerto }}', str(puerto))
    contenido = contenido.replace('{{ codigo_acceso }}', str(codigo_acceso))
    contenido = contenido.replace('{{ usar_rs485 }}', str(usar_rs485).lower())
    contenido = contenido.replace('{{ params }}', params_str)
   

    return contenido

def generar_archivo_modbus(dispositivo_id):
    """
    Genera el archivo modbus.py optimizado - determina el tipo y llama a la función correspondiente
    """
    try:
        dispositivo = Dispositivo.objects.get(pk=dispositivo_id)
        
       
        ruta_base = os.path.join(settings.BASE_DIR, 'configuracion_manual', 'modbus_py')
        os.makedirs(ruta_base, exist_ok=True)
        
    
        nombre_archivo = f"dispositivo{dispositivo.id}.py"
        ruta_completa = os.path.join(ruta_base, nombre_archivo)
        
    
        configuraciones = dispositivo.configuraciones_parametros.all()
        
        if not configuraciones:
            raise ValueError("El dispositivo no tiene parámetros configurados")
        
        
        usar_rs485 = any(palabra in dispositivo.nombre.upper() for palabra in ['RS485', 'RTU', 'SERIAL', 'CONVERTIDOR'])
        tiene_codigo_acceso = hasattr(dispositivo, 'codigo_acceso') and dispositivo.codigo_acceso
        es_inversor_sma = tiene_codigo_acceso or any(fabricante in dispositivo.nombre.upper() for fabricante in ['SMA', 'SUNNY', 'TRIPOWER'])
        
   
        parametros_config = {}
        for config in configuraciones:
           
            if es_inversor_sma:
                
                if config.codigo_modbus >= 30000:
            
                    nombre_param = config.parametro_maestro.nombre.upper()
                    if any(yield_keyword in nombre_param for yield_keyword in ['YIELD', 'ENERGY', 'ENERGIA']):
                        tipo_dato = "uint32"
                    else:
                        tipo_dato = "float"
                    
                    parametros_config[config.parametro_maestro.nombre] = {
                        "codigo_modbus": config.codigo_modbus,
                        "unidad": config.unidad_medida.simbolo if config.unidad_medida else "",
                        "tipo_dato": tipo_dato,
                        "escala": 1.0,
                        "descripcion": config.parametro_maestro.nombre
                    }
            else:
               
                nombre_param = config.parametro_maestro.nombre.upper()
                if any(yield_keyword in nombre_param for yield_keyword in ['YIELD', 'ENERGY', 'ENERGIA']):
                    tipo_dato = "uint32"
                else:
                    tipo_dato = "float"
                
                parametros_config[config.parametro_maestro.nombre] = {
                    "codigo_modbus": config.codigo_modbus,
                    "unidad": config.unidad_medida.simbolo if config.unidad_medida else "",
                    "tipo_dato": tipo_dato,
                    "escala": 1.0,
                    "descripcion": config.parametro_maestro.nombre
                }
        
        ip_dispositivo = dispositivo.ip_dispositivo
        unit_id = dispositivo.unit_id or 1
        puerto = getattr(dispositivo, 'puerto', 502) or 502
        codigo_acceso = getattr(dispositivo, 'codigo_acceso', '') or ''
        
     
        if es_inversor_sma and tiene_codigo_acceso:
            contenido = modbus_conexion_sma(
                dispositivo, 
                parametros_config, 
                ip_dispositivo, 
                unit_id, 
                puerto, 
                usar_rs485, 
                codigo_acceso
            )
            tipo_conexion = "SMA"
        else:
            contenido = modbus_conexion_rtu(
                dispositivo, 
                parametros_config, 
                ip_dispositivo, 
                unit_id, 
                puerto, 
                usar_rs485
            )
            tipo_conexion = "RTU/Estándar"

      
        with open(ruta_completa, 'w', encoding='utf-8') as archivo:
            archivo.write(contenido)
        
     
        archivo_modbus, created = ArchivoModbus.objects.update_or_create(
            dispositivo=dispositivo,
            defaults={
                'nombre_archivo': nombre_archivo,
                'ruta_archivo': ruta_completa,
                'activo': True
            }
        )
        
        return {
            'success': True,
            'archivo': nombre_archivo,
            'ruta': ruta_completa,
            'parametros_incluidos': len(parametros_config),
            'es_inversor_sma': es_inversor_sma,
            'tipo_conexion': tipo_conexion,
            'tiene_desbloqueo_sma': es_inversor_sma and tiene_codigo_acceso,
            'mensaje': f'Archivo modbus {tipo_conexion} generado: {nombre_archivo}'
        }
        
    except Exception as e:
        return {
            'success': False,
            'error': f'Error generando archivo modbus: {str(e)}'
        }


def generar_modbus_dispositivo(request, dispositivo_id):
    """
    Vista para generar el archivo modbus para un dispositivo
    """
    if request.method == 'POST':
        resultado = generar_archivo_modbus(dispositivo_id)
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse(resultado)
        else:
            
            if resultado['success']:
                messages.success(request, resultado['mensaje'])
            else:
                messages.error(request, resultado['error'])
            
            return redirect('parametros_dispositivo', dispositivo_id=dispositivo_id)
    
    return JsonResponse({'error': 'Método no permitido'}, status=405)

def lista_archivos_modbus(request):
    """
    Muestra lista de archivos modbus generados
    """
    archivos = ArchivoModbus.objects.select_related('dispositivo').all()
    
    return render(request, 'configuracion_manual/lista_archivos_modbus.html', {
        'archivos': archivos
    })