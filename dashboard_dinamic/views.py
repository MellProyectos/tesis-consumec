from django.utils import timezone
from django.shortcuts import render, redirect
from datetime import timedelta, datetime
from configuracion_manual.models import LecturaModbus, Dispositivo, ParametroMaestro, ConfiguracionParametro
from django.db.models import F
from collections import defaultdict
from django.contrib.auth import logout
from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.views.decorators.cache import never_cache
from django.http import JsonResponse
from datetime import datetime, timedelta
from django.db.models import Avg
import math

def salir(request):
    logout(request)         
    return redirect('acceder') 


def api_hora_servidor(request):
    """API para obtener la hora actual del servidor"""
    from django.utils import timezone
    from django.http import JsonResponse
    
    try:
        hora_actual = timezone.now()
        return JsonResponse({
            'success': True,
            'hora_actual': hora_actual.isoformat(),
            'hora_formateada': hora_actual.strftime('%H:%M:%S'),
            'timestamp': hora_actual.timestamp()
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        })
    
def filtro_parametros_avanzado(datasets):
    """
    Versión avanzada con más detección de casos científicos
    """
    try:
        datasets_filtrados = []
        
        for dataset in datasets:
            valores_transformados = []
            valores_originales = dataset['valores']
            transformaciones = []
            
            for i, valor in enumerate(valores_originales):
                valor_orig = valor
                valor = _transformar_valor_cientifico_avanzado(valor)
                valores_transformados.append(valor)
                
             
                if valor_orig != valor:
                    transformaciones.append({
                        'indice': i,
                        'original': valor_orig,
                        'transformado': valor
                    })
            
            dataset_filtrado = dataset.copy()
            dataset_filtrado['valores'] = valores_transformados
            dataset_filtrado['valores_originales'] = valores_originales
            dataset_filtrado['transformaciones'] = transformaciones
            dataset_filtrado['total_transformaciones'] = len(transformaciones)
            
            datasets_filtrados.append(dataset_filtrado)
            
            if transformaciones:
                print(f"🔄 Dataset '{dataset['parametro_nombre']}': {len(transformaciones)} transformaciones aplicadas")
        
        return datasets_filtrados
        
    except Exception as e:
        print(f"❌ Error en filter_parameters_avanzado: {str(e)}")
        return datasets

def _transformar_valor_cientifico_avanzado(valor):
    """
    Transforma valores científicos avanzados
    """
    try:
        if not isinstance(valor, (int, float)):
            return valor
        
        valor_float = float(valor)
        
     
        if valor_float != 0 and (1e-50 <= abs(valor_float) <= 1e-10):
            return _escalar_valor_cientifico(valor_float)
        
     
        elif isinstance(valor, str) and 'e-' in valor.lower():
            try:
                valor_float = float(valor)
                if 1e-50 <= abs(valor_float) <= 1e-10:
                    return _escalar_valor_cientifico(valor_float)
            except ValueError:
                pass
        
    
        elif valor_float != 0 and abs(valor_float) < 0.001:
            return round(valor_float * 1000, 3) 
        
     
        elif isinstance(valor_float, float):
            return round(valor_float, 3)
        
        return valor_float
        
    except Exception as e:
        print(f"⚠️ Error en transformación avanzada: {e}")
        return valor

def _escalar_valor_cientifico(valor):
  
  
    
 
    exponente = 0
    temp = abs(valor)
    
    while temp < 1 and temp > 0 and exponente < 100:  
        temp *= 10
        exponente += 1
    
    
    valor_escalado = valor * (10 ** exponente)
    

    valor_final = round(valor_escalado, 3)
    
    print(f"   🔬 Científico: {valor} → ×10^{exponente} → {valor_final}")
    
    return valor_final


from django.http import JsonResponse
from configuracion_manual.models import Dispositivo, ConfiguracionParametro, ParametroMaestro

def api_parametros_dispositivos(request):
    """
    API para obtener todos los dispositivos y sus parámetros configurados
    Retorna JSON con la estructura:
    {
        "success": true,
        "dispositivos": [
            {
                "dispositivo_id": 1,
                "dispositivo_nombre": "Dispositivo 1",
                "ip_dispositivo": "192.168.1.100",
                "parametros": [
                    {
                        "parametro_id": 1,
                        "parametro_nombre": "Energía Activa Total",
                        "codigo_modbus": 30001,
                        "unidad_medida": "kW"
                    },
                    ...
                ]
            },
            ...
        ]
    }
    """
    try:
        
        dispositivos_data = []
        
        dispositivos = Dispositivo.objects.all().order_by('id')
        
        for dispositivo in dispositivos:
           
            configuraciones = ConfiguracionParametro.objects.filter(
                dispositivo=dispositivo
            ).select_related('parametro_maestro', 'unidad_medida')
            
            parametros_data = []
            for config in configuraciones:
                parametros_data.append({
                    "parametro_id": config.parametro_maestro.id,
                    "parametro_nombre": config.parametro_maestro.nombre,
                    "codigo_modbus": config.codigo_modbus,
                    "unidad_medida": config.unidad_medida.simbolo,
                    "unidad_nombre": config.unidad_medida.nombre
                })
            
            dispositivos_data.append({
                "dispositivo_id": dispositivo.id,
                "dispositivo_nombre": dispositivo.nombre,
                "ip_dispositivo": dispositivo.ip_dispositivo,
                "localizacion": dispositivo.localizacion,
                "total_parametros": len(parametros_data),
                "parametros": parametros_data
            })
        
        return JsonResponse({
            "success": True,
            "total_dispositivos": len(dispositivos_data),
            "dispositivos": dispositivos_data
        })
        
    except Exception as e:
        return JsonResponse({
            "success": False,
            "error": str(e)
        })

def api_datos_reporte(request, dispositivo_id):
    """
    API para obtener datos de reporte de un dispositivo.
    Devuelve una lectura por hora (la primera de cada hora) con su timestamp real.
    Formato compatible con report_dinamico.js.
    """
    try:
        import math
        from datetime import datetime, timedelta
        from django.http import JsonResponse

        fecha_str = request.GET.get('fecha')
        if not fecha_str:
            return JsonResponse({
                'success': False,
                'error': 'Fecha no proporcionada'
            })

        try:
            fecha = datetime.strptime(fecha_str, '%Y-%m-%d').date()
        except Exception:
            return JsonResponse({
                'success': False,
                'error': 'Formato de fecha inválido. Use YYYY-MM-DD'
            })

        inicio = datetime.combine(fecha, datetime.min.time())
        fin = inicio + timedelta(days=1)

      
        try:
            dispositivo = Dispositivo.objects.get(id=dispositivo_id)
        except Dispositivo.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'Dispositivo no encontrado'
            })

  
        configuraciones = ConfiguracionParametro.objects.filter(
            dispositivo_id=dispositivo_id
        ).select_related('parametro_maestro', 'unidad_medida')

        datos_reporte = {
            'success': True,
            'dispositivo_id': dispositivo_id,
            'dispositivo_nombre': dispositivo.nombre,
            'fecha': fecha_str,
            'tiene_datos': False,
            'datos': {}
        }

        for config in configuraciones:
            parametro_id = config.parametro_maestro.id
            parametro_nombre = config.parametro_maestro.nombre
            unidad = config.unidad_medida.simbolo if config.unidad_medida else ''

       
            lecturas = LecturaModbus.objects.filter(
                configuracion_param=config,
                timestamp__gte=inicio,
                timestamp__lt=fin
            ).order_by('timestamp')

            lecturas_por_hora = {}

            for lectura in lecturas:
                v = lectura.valor
            
                if v is None or isinstance(v, str):
                    continue
                try:
                    fv = float(v)
                    if math.isnan(fv) or math.isinf(fv):
                        continue
                except Exception:
                    continue

                hora = lectura.timestamp.hour
        
                if hora not in lecturas_por_hora:
                    lecturas_por_hora[hora] = {
                        'valor_original': fv,
                        'valor_filtrado': fv,   
                        'timestamp': lectura.timestamp.isoformat(),
                        'transformado': False
                    }

            if lecturas_por_hora:
                datos_reporte['tiene_datos'] = True
                datos_reporte['datos'][parametro_id] = {
                    'parametro_nombre': parametro_nombre,
                    'unidad_medida': unidad,
                    'lecturas_por_hora': lecturas_por_hora
                }

        return JsonResponse(datos_reporte)

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        })


import time
from django.utils import timezone
from datetime import datetime, timedelta
from django.http import JsonResponse, HttpResponse
from configuracion_manual.models import LecturaModbus, Dispositivo, ConfiguracionParametro


def api_datos_tiempo_real(request, dispositivo_id):
    try:
        import math
        from datetime import datetime, timedelta
        from django.http import JsonResponse

        fecha_str = request.GET.get("fecha")
        try:
            fecha = datetime.strptime(fecha_str, "%Y-%m-%d").date()
        except Exception:
            return JsonResponse({
                "success": False,
                "error": "Formato de fecha inválido. Use YYYY-MM-DD",
                "datasets": []
            })

        inicio = datetime.combine(fecha, datetime.min.time())
        fin = inicio + timedelta(days=1)

        configuraciones = (
            ConfiguracionParametro.objects
            .filter(dispositivo_id=dispositivo_id)
            .select_related("dispositivo", "parametro_maestro", "unidad_medida")
        )

        datasets = []
        for config in configuraciones:
            lecturas = (
                LecturaModbus.objects
                .filter(
                    configuracion_param=config,
                    timestamp__gte=inicio,
                    timestamp__lt=fin
                )
                .order_by("timestamp")
            )

            datos_horarios = []
            primer_ts = None
            ultimo_ts = None

            for lectura in lecturas:
                v = lectura.valor
                if v is None or isinstance(v, str):
                    continue
                try:
                    fv = float(v)
                    if math.isnan(fv) or math.isinf(fv):
                        continue
                except Exception:
                    continue

                if primer_ts is None:
                    primer_ts = lectura.timestamp
                ultimo_ts = lectura.timestamp

                datos_horarios.append({
                    "hora": lectura.timestamp.strftime("%H:%M:%S"),
                    "valor_final": fv  
                })

            total_puntos = len(datos_horarios)
            frecuencia_segundos = 0
            if total_puntos > 1 and primer_ts and ultimo_ts:
                intervalo = (ultimo_ts - primer_ts).total_seconds()
                frecuencia_segundos = round(intervalo / (total_puntos - 1))

            es_rtu = config.dispositivo.usar_rs485

            datasets.append({
                "dispositivo_id": f"{config.dispositivo.id}_{config.parametro_maestro.id}",
                "dispositivo_nombre": f"{config.dispositivo.nombre} - {config.parametro_maestro.nombre}",
                "parametro_original": config.parametro_maestro.nombre,
                "dispositivo_original": config.dispositivo.nombre,
                "unidad_medida": config.unidad_medida.simbolo if config.unidad_medida else "",
                "tiene_datos": total_puntos > 0,
                "tipo_dispositivo": "rtu" if es_rtu else "sma",
                "total_puntos": total_puntos,
                "frecuencia_segundos": frecuencia_segundos,
                "datos_horarios": datos_horarios
            })

        return JsonResponse({
            "success": True,
            "fecha": fecha_str,
            "datasets": datasets
        }, json_dumps_params={"ensure_ascii": False})

    except Exception as e:
        return JsonResponse({
            "success": False,
            "error": str(e),
            "datasets": []
        })
        
 
 
def api_datos_mensuales(request, dispositivo_id):
   
    try:
     
        ano = request.GET.get('ano', timezone.now().year)
        mes = request.GET.get('mes', timezone.now().month)
        

        try:
            ano = int(ano)
            mes = int(mes)
        except (ValueError, TypeError):
            return JsonResponse({
                'success': False,
                'error': 'Año y mes deben ser números válidos'
            })
        
       
        fecha_inicio = timezone.datetime(ano, mes, 1)
        ultimo_dia = (fecha_inicio.replace(month=mes % 12 + 1, day=1) - timedelta(days=1)).day
        fecha_fin = timezone.datetime(ano, mes, ultimo_dia, 23, 59, 59)
        
        print(f"📅 Consultando datos mensuales: {fecha_inicio.date()} a {fecha_fin.date()}")
        
   
        dispositivo = Dispositivo.objects.get(id=dispositivo_id)
        
        
        configuraciones = ConfiguracionParametro.objects.filter(
            dispositivo_id=dispositivo_id
        ).select_related('parametro_maestro', 'unidad_medida')
        

        datos_mensuales = {
            'success': True,
            'dispositivo_id': dispositivo_id,
            'dispositivo_nombre': dispositivo.nombre,
            'ano': ano,
            'mes': mes,
            'fecha_inicio': fecha_inicio.date().isoformat(),
            'fecha_fin': fecha_fin.date().isoformat(),
            'parametros': [],
            'total_parametros': 0,
            'consumo_total_general': 0
        }
        
    
        color_palette = [
            '#3498db', '#e74c3c', '#2ecc71', '#f39c12', '#9b59b6',
            '#1abc9c', '#d35400', '#c0392b', '#16a085', '#8e44ad',
            '#27ae60', '#2980b9', '#8e44ad', '#2c3e50', '#f1c40f',
            '#e67e22', '#e74c3c', '#ecf0f1', '#34495e', '#7f8c8d'
        ]
        
   
        for index, config in enumerate(configuraciones):
            parametro_id = config.parametro_maestro.id
            parametro_nombre = config.parametro_maestro.nombre
            
  
            lecturas = LecturaModbus.objects.filter(
                configuracion_param=config,
                timestamp__range=[fecha_inicio, fecha_fin]
            ).order_by('timestamp')
            
            
            consumo_total = 0
            lecturas_procesadas = []
            valores_originales = []
            valores_filtrados = []
            
            if lecturas.exists():
                for lectura in lecturas:
                   
                    raw_valor = lectura.valor
                    if raw_valor is None:
                      
                        valor_original = 0.0
                    else:
                        try:
                            valor_original = float(raw_valor)
                        except (ValueError, TypeError):
                      
                            valor_original = 0.0
                   
                    
                    valores_originales.append(valor_original)
                    
                    
                    valor_filtrado = _aplicar_filtros_cientificos(valor_original)
                    valores_filtrados.append(valor_filtrado)
                    
          
                    consumo_total += valor_filtrado
                    
                    lecturas_procesadas.append({
                        'timestamp': lectura.timestamp.isoformat(),
                        'valor_original': valor_original,
                        'valor_filtrado': valor_filtrado,
                        'transformado': valor_original != valor_filtrado
                    })
                
      
                dataset_avanzado = filtro_parametros_avanzado([{
                    'parametro_nombre': parametro_nombre,
                    'parametro_id': parametro_id,
                    'valores': valores_filtrados,
                    'valores_originales': valores_originales
                }])
                
                if dataset_avanzado and len(dataset_avanzado) > 0:
                    consumo_total_filtrado = sum(dataset_avanzado[0]['valores'])
                else:
                    consumo_total_filtrado = consumo_total
                
                
                consumo_total_final = _transformar_valor_cientifico_avanzado(consumo_total_filtrado)
                
           
                consumo_total_final = _escalar_valor_cientifico(consumo_total_final)
                
            else:
                consumo_total_final = 0
                lecturas_procesadas = []
            
            color = color_palette[index % len(color_palette)]
            
            parametro_data = {
                'parametro_id': parametro_id,
                'parametro_nombre': parametro_nombre,
                'unidad_medida': config.unidad_medida.simbolo,
                'unidad_nombre': config.unidad_medida.nombre,
                'color': color,
                'consumo_total': consumo_total_final,
                'total_lecturas': len(lecturas),
                'tiene_datos': len(lecturas) > 0,
                'lecturas_procesadas': lecturas_procesadas[:10],  
                'total_lecturas_procesadas': len(lecturas_procesadas)
            }
            
            datos_mensuales['parametros'].append(parametro_data)
            datos_mensuales['consumo_total_general'] += consumo_total_final
        
        datos_mensuales['total_parametros'] = len(datos_mensuales['parametros'])
        
        print(f" Datos mensuales procesados: {datos_mensuales['total_parametros']} parámetros, "
              f"Consumo general: {datos_mensuales['consumo_total_general']}")
        
        return JsonResponse(datos_mensuales)
        
    except Dispositivo.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Dispositivo no encontrado'
        })
    except Exception as e:
        print(f"❌ Error en api_datos_mensuales: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': f'Error al obtener datos mensuales: {str(e)}'
        })





def api_energia_dispositivos(request):
    try:
        import math
        from datetime import datetime, timedelta
        from django.http import JsonResponse

        fecha_str = request.GET.get("fecha")

        try:
            fecha = datetime.strptime(fecha_str, "%Y-%m-%d").date()
        except Exception:
            return JsonResponse({
                "success": False,
                "error": "Formato de fecha inválido. Use YYYY-MM-DD",
                "datasets": []
            })

        inicio = datetime.combine(fecha, datetime.min.time())
        fin = inicio + timedelta(days=1)

        configuraciones = (
            ConfiguracionParametro.objects
            .select_related("dispositivo", "parametro_maestro", "unidad_medida")
            .all()
        )

        datasets = []
        for config in configuraciones:
            nombre_param = config.parametro_maestro.nombre.lower()

          
            es_total_active_power = "total active power" in nombre_param
            es_potencia_activa_total = "potencia activa total" in nombre_param
            es_dc_power = ("dc" in nombre_param) and ("power" in nombre_param)
            es_ac_power = ("ac" in nombre_param) and ("power" in nombre_param)

            if not (es_total_active_power or es_potencia_activa_total or es_dc_power or es_ac_power):
                continue

            lecturas = (
                LecturaModbus.objects
                .filter(
                    configuracion_param=config,
                    timestamp__gte=inicio,
                    timestamp__lt=fin
                )
                .order_by("timestamp")
            )

            datos_horarios = []
            for lectura in lecturas:
                v = lectura.valor
                if v is None or isinstance(v, str):
                    continue
                try:
                    fv = float(v)
                    if math.isnan(fv) or math.isinf(fv):
                        continue
                except Exception:
                    continue

                datos_horarios.append({
                    "hora": lectura.timestamp.strftime("%H:%M:%S"),
                    "valor_final": fv
                })

            datasets.append({
                "dispositivo_id": f"{config.dispositivo.id}_{config.parametro_maestro.id}",
                "dispositivo_nombre": f"{config.dispositivo.nombre} - {config.parametro_maestro.nombre}",
                "parametro_original": config.parametro_maestro.nombre,
                "dispositivo_original": config.dispositivo.nombre,
                "unidad_medida": config.unidad_medida.simbolo if config.unidad_medida else "",
                "tiene_datos": len(datos_horarios) > 0,
                "tipo_dispositivo": "rtu" if config.dispositivo.usar_rs485 else "sma",
                "datos_horarios": datos_horarios
            })

        return JsonResponse({
            "success": True,
            "fecha": fecha_str,
            "datasets": datasets
        }, json_dumps_params={"ensure_ascii": False})

    except Exception as e:
        return JsonResponse({
            "success": False,
            "error": str(e),
            "datasets": []
        })
        

def _aplicar_filtros_cientificos(valor):
    """
    Aplica la cadena completa de filtros científicos a un valor
    """
    try:
       
        valor_transformado = _transformar_valor_cientifico_avanzado(valor)
        return valor_transformado
    except Exception as e:
        print(f"Error aplicando filtros científicos: {e}")
        return valor

def _transformar_valor_cientifico_avanzado(valor):
   
    try:
        if not isinstance(valor, (int, float)):
            return valor
        
        valor_float = float(valor)
        
      
        if valor_float != 0 and (1e-50 <= abs(valor_float) <= 1e-10):
            return _escalar_valor_cientifico(valor_float)
    
        elif isinstance(valor, str) and 'e-' in valor.lower():
            try:
                valor_float = float(valor)
                if 1e-50 <= abs(valor_float) <= 1e-10:
                    return _escalar_valor_cientifico(valor_float)
            except ValueError:
                pass
        
     
        elif valor_float != 0 and abs(valor_float) < 0.001:
            return round(valor_float * 1000, 3) 
        
   
        elif isinstance(valor_float, float):
            return round(valor_float, 3)
        
        return valor_float
        
    except Exception as e:
        print(f"⚠️ Error en transformación avanzada: {e}")
        return valor

def _escalar_valor_cientifico(valor):
   
    exponente = 0
    temp = abs(valor)
    
    while temp < 1 and temp > 0 and exponente < 100: 
        temp *= 10
        exponente += 1
    

    valor_escalado = valor * (10 ** exponente)
    
  
    valor_final = round(valor_escalado, 3)
    
    print(f"   🔬 Científico: {valor} → ×10^{exponente} → {valor_final}")
    
    return valor_final

def filtro_parametros_avanzado(datasets):
   
    try:
        datasets_filtrados = []
        
        for dataset in datasets:
            valores_transformados = []
            valores_originales = dataset['valores']
            transformaciones = []
            
            for i, valor in enumerate(valores_originales):
                valor_orig = valor
                valor = _transformar_valor_cientifico_avanzado(valor)
                valores_transformados.append(valor)
                
               
                if valor_orig != valor:
                    transformaciones.append({
                        'indice': i,
                        'original': valor_orig,
                        'transformado': valor
                    })
            
            dataset_filtrado = dataset.copy()
            dataset_filtrado['valores'] = valores_transformados
            dataset_filtrado['valores_originales'] = valores_originales
            dataset_filtrado['transformaciones'] = transformaciones
            dataset_filtrado['total_transformaciones'] = len(transformaciones)
            
            datasets_filtrados.append(dataset_filtrado)
            
            if transformaciones:
                print(f"🔄 Dataset '{dataset['parametro_nombre']}': {len(transformaciones)} transformaciones aplicadas")
        
        return datasets_filtrados
        
    except Exception as e:
        print(f"❌ Error en filter_parameters_avanzado: {str(e)}")
        return datasets




def obtener_datasets_grafica(dispositivo_id, fecha_inicio=None, fecha_fin=None, aplicar_filtro=True):
  
    if fecha_inicio is None and fecha_fin is None:
        fecha_fin = timezone.now()
        fecha_inicio = fecha_fin - timedelta(hours=24)
        print(f"🕐 Usando período por defecto: últimas 24 horas")
    
    print(f" Buscando datos desde: {fecha_inicio} hasta: {fecha_fin}")
    
  
    resultado = obtener_datasets_por_parametro(dispositivo_id, fecha_inicio, fecha_fin)
    
    if not resultado['success']:
        return resultado
    
   
    datasets_formateados = []
    
    for dataset in resultado['datasets']:
        fechas = [punto['fecha'] for punto in dataset['data']]
        valores = [punto['valor'] for punto in dataset['data']]
        
        datasets_formateados.append({
            'parametro_nombre': dataset['parametro_nombre'],
            'parametro_id': dataset['parametro_id'],
            'unidad_medida': dataset['unidad_medida'],
            'fechas': fechas,
            'valores': valores,
            'puntos_completos': dataset['data'],
            'total_puntos': len(dataset['data'])
        })
    
 
    if aplicar_filtro:
        print("🎛️ Aplicando filtro de parámetros científicos...")
        datasets_filtrados = filter_parameters_avanzado(datasets_formateados)
        
     
        total_transformaciones = sum(ds.get('total_transformaciones', 0) for ds in datasets_filtrados)
        if total_transformaciones > 0:
            print(f"✅ Filtro aplicado: {total_transformaciones} valores transformados")
    else:
        datasets_filtrados = datasets_formateados
        print("ℹ️ Filtro desactivado - usando valores originales")
    
    return {
        'success': True,
        'dispositivo_nombre': resultado['dispositivo_nombre'],
        'dispositivo_id': dispositivo_id,
        'fecha_inicio': fecha_inicio.isoformat() if hasattr(fecha_inicio, 'isoformat') else str(fecha_inicio),
        'fecha_fin': fecha_fin.isoformat() if hasattr(fecha_fin, 'isoformat') else str(fecha_fin),
        'periodo_automatico': fecha_inicio is None and fecha_fin is None,
        'filtro_aplicado': aplicar_filtro,
        'datasets': datasets_filtrados
    }

@never_cache
@login_required(login_url='acceder')
def chartjs_view_dinamico(request):
    
    from configuracion_manual.models import Dispositivo, ParametroMaestro
    
    dispositivos = Dispositivo.objects.all().order_by('nombre')
    

    parametros_metrocontador = ParametroMaestro.objects.filter(
        nombre__in=['Energía Activa Total', 'Corriente', 'Voltaje', 'Factor de Potencia', 'Potencia Trifásica']
    ).order_by('nombre')
    
    parametros_inversor = ParametroMaestro.objects.filter(
        nombre__in=['Potencia AC', 'Potencia DC', 'Corriente DC', 'Voltaje DC', 'Potencia Reactiva', 
                   'Potencia Aparente', 'Rendimiento Diario', 'Estado del Dispositivo']
    ).order_by('nombre')
    
   
    if not parametros_metrocontador.exists():
        parametros_metrocontador = ParametroMaestro.objects.all().order_by('nombre')[:5]
    
    if not parametros_inversor.exists():
        parametros_inversor = ParametroMaestro.objects.all().order_by('nombre')[:8]
    
    context = {
        'dispositivos': dispositivos,
        'parametros_metrocontador': parametros_metrocontador,
        'parametros_inversor': parametros_inversor,
    }
    
    return render(request, 'dashboard_dinamic/chartjs.html', context)
@never_cache
@login_required(login_url='acceder')
def dashboard_view__dinamico(request):
   
    from configuracion_manual.models import Dispositivo
    
    dispositivos = Dispositivo.objects.all().order_by('nombre')
    

    color_palette = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12', '#9b59b6', 
                    '#1abc9c', '#d35400', '#c0392b', '#16a085', '#8e44ad']
    
 
    datos_dispositivos = []
    fecha_actual = timezone.now().date()
    
    for i, dispositivo in enumerate(dispositivos):
        dispositivo.color = color_palette[i % len(color_palette)]
        
    
        try:
           
            lecturas_energia = LecturaModbus.objects.filter(
                dispositivo_id=dispositivo.id,
                parametro__nombre='Energía Activa Total',
                fecha_lectura__date=fecha_actual
            ).order_by('fecha_lectura')
            
            dispositivo.tiene_lecturas = lecturas_energia.exists()
            dispositivo.total_lecturas = lecturas_energia.count()
            
      
            datos_grafica = []
            for lectura in lecturas_energia:
                hora_local = timezone.localtime(lectura.fecha_lectura)
                hora_decimal = hora_local.hour + hora_local.minute / 60 + hora_local.second / 3600
                datos_grafica.append({
                    'x': hora_decimal,
                    'y': float(lectura.valor) if lectura.valor is not None else 0
                })
            
            dispositivo.datos_grafica = datos_grafica
            
        except Exception as e:
            print(f"Error obteniendo datos para {dispositivo.nombre}: {e}")
            dispositivo.tiene_lecturas = False
            dispositivo.datos_grafica = []
    
    dispositivo_default = dispositivos.first()
    
    context = {
        'dispositivos': dispositivos,
        'dispositivo_default': dispositivo_default,
        'fecha_actual': fecha_actual,
    }
    
    return render(request, 'dashboard_dinamic/dashboard.html', context)

    

from django.http import JsonResponse
import json

def api_datos_dispositivo(request, dispositivo_id):

    try:
        fecha = request.GET.get('fecha')
        
      
        resultado = obtener_datasets_grafica(
            dispositivo_id=dispositivo_id,
            fecha_inicio=None, 
            fecha_fin=None,
            aplicar_filtro=True
        )
        
        return JsonResponse(resultado)
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        })

@never_cache
@login_required(login_url='acceder')
def report_view__dinamico(request):
    
    from configuracion_manual.models import Dispositivo, ConfiguracionParametro
    
    dispositivos = Dispositivo.objects.prefetch_related(
        'configuraciones_parametros__parametro_maestro',
        'configuraciones_parametros__unidad_medida'
    ).all().order_by('nombre')
    
    context = {
        'dispositivos': dispositivos,
    }
    
    return render(request, 'dashboard_dinamic/report.html', context)



from django.http import JsonResponse

def obtener_parametros_por_tipo_dispositivo(dispositivo_id):
  
    try:
        dispositivo = Dispositivo.objects.get(id=dispositivo_id)
        
        
        configuraciones = ConfiguracionParametro.objects.filter(
            dispositivo=dispositivo
        ).select_related('parametro_maestro', 'unidad_medida')
        
        parametros = []
        for config in configuraciones:
            parametros.append({
                'id': config.parametro_maestro.id,
                'nombre': config.parametro_maestro.nombre,
                'unidad': config.unidad_medida.simbolo if config.unidad_medida else '',
                'codigo_modbus': config.codigo_modbus
            })
        
      
        parametros.sort(key=lambda x: x['id'])
        
        return {
            'success': True,
            'dispositivo_id': dispositivo_id,
            'dispositivo_nombre': dispositivo.nombre,
            'parametros': parametros,
            'total_parametros': len(parametros)
        }
        
    except Dispositivo.DoesNotExist:
        return {
            'success': False,
            'error': f'Dispositivo con id {dispositivo_id} no encontrado'
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def api_parametros_dispositivo(request, dispositivo_id):
  
    resultado = obtener_parametros_por_tipo_dispositivo(dispositivo_id)
    return JsonResponse(resultado)


