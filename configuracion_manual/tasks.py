# configuracion_manual/tasks.py
import os
import json
import statistics
import logging
import math
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Union, Any
import numpy as np

logger = logging.getLogger(__name__)

# ========== CLASE VALIDADOR DE DATOS ELÉCTRICOS ==========

class ElectricalDataValidator:

    
    def __init__(self):
        # Configuración de dispositivos con todas las mediciones eléctricas
        self.DEVICE_CONFIG = {
            # Medidor P20000-T (trifásico industrial)
            'MEDIDOR_P20000_T': {
                'name': "Medidor P20000-T",
                'protocol': "MODBUS_RTU",
                'connection_type': "RTU",
                'voltage_type': "TRIFASICO",
                'max_power': 20000,
                'validations': {
                    # Voltajes
                    'L1VOLTAGE': {'min': 100, 'max': 150, 'unit': "V", 'desc': "Voltaje Fase L1"},
                    'L2VOLTAGE': {'min': 100, 'max': 150, 'unit': "V", 'desc': "Voltaje Fase L2"},
                    'L3VOLTAGE': {'min': 150, 'max': 220, 'unit': "V", 'desc': "Voltaje Fase L3"},
                    
                    # Corrientes
                    'L1CURRENT': {'min': 0, 'max': 100, 'unit': "A", 'desc': "Corriente Fase L1"},
                    'L2CURRENT': {'min': 0, 'max': 100, 'unit': "A", 'desc': "Corriente Fase L2"},
                    'L3CURRENT': {'min': 0, 'max': 100, 'unit': "A", 'desc': "Corriente Fase L3"},
                    'TOTALCURRENT': {'min': 0, 'max': 173, 'unit': "A", 'desc': "Corriente Total"},
                    
                    # Factores de Potencia
                    'TOTALPOWERFACTOR': {'min': 0.1, 'max': 10.3, 'unit': "", 'desc': "Factor de Potencia Total"},
                    'L1POWERFACTOR': {'min': 0, 'max': 200, 'unit': "", 'desc': "FP Fase L1"},
                    'L2POWERFACTOR': {'min': 0, 'max': 200, 'unit': "", 'desc': "FP Fase L2"},
                    'L3POWERFACTOR': {'min': 0, 'max': 200, 'unit': "", 'desc': "FP Fase L3"},
                    
                    # Potencias
                    'TOTALACTIVEPOWER': {'min': 0, 'max': 20000, 'unit': "W", 'desc': "Potencia Activa Total"},
                    'L1ACTIVEPOWER': {'min': 0, 'max': 7000, 'unit': "W", 'desc': "Potencia Activa L1"},
                    'L2ACTIVEPOWER': {'min': 0, 'max': 7000, 'unit': "W", 'desc': "Potencia Activa L2"},
                    'L3ACTIVEPOWER': {'min': 0, 'max': 7000, 'unit': "W", 'desc': "Potencia Activa L3"},
                    
                    'TOTALREACTIVEPOWER': {'min': -10000, 'max': 10000, 'unit': "VAR", 'desc': "Potencia Reactiva Total"},
                    'L1REACTIVEPOWER': {'min': -3500, 'max': 3500, 'unit': "VAR", 'desc': "Potencia Reactiva L1"},
                    'L2REACTIVEPOWER': {'min': -3500, 'max': 3505, 'unit': "VAR", 'desc': "Potencia Reactiva L2"},
                    'L3REACTIVEPOWER': {'min': -3500, 'max': 3500, 'unit': "VAR", 'desc': "Potencia Reactiva L3"},
                    
                    'TOTALAPPARENTPOWER': {'min': 0, 'max': 23000, 'unit': "VA", 'desc': "Potencia Aparente Total"},
                    'L1APPARENTPOWER': {'min': 0, 'max': 8000, 'unit': "VA", 'desc': "Potencia Aparente L1"},
                    'L2APPARENTPOWER': {'min': 0, 'max': 8000, 'unit': "VA", 'desc': "Potencia Aparente L2"},
                    'L3APPARENTPOWER': {'min': 0, 'max': 8000, 'unit': "VA", 'desc': "Potencia Aparente L3"},
                    
                    # Otros parámetros
                    'FREQUENCY': {'min': 50, 'max': 60, 'unit': "Hz", 'desc': "Frecuencia"},
                    'TOTALENERGY': {'min': 0, 'max': 999999, 'unit': "kWh", 'desc': "Energía Total"}
                }
            },
            
            # Inversor SMA SB2.5 VOL-40 (sistema solar)
            'INVERSOR_SMA_SB2_5_VOL40': {
                'name': "Inversor SMA SB2.5 VOL-40",
                'protocol': "SMA_SUNNY_PROTOCOL",
                'connection_type': "ETHERNET",
                'voltage_type': "TRIFASICO",
                'max_power': 2500,
                'validations': {
                    # Voltajes AC
                    'L1VOLTAGE': {'min': 200, 'max': 240, 'unit': "V", 'desc': "Voltaje AC L1"},
                    'L2VOLTAGE': {'min': 200, 'max': 240, 'unit': "V", 'desc': "Voltaje AC L2"},
                    'L3VOLTAGE': {'min': 200, 'max': 240, 'unit': "V", 'desc': "Voltaje AC L3"},
                    
                    # Corrientes AC
                    'L1CURRENT': {'min': 0, 'max': 12, 'unit': "A", 'desc': "Corriente AC L1"},
                    'L2CURRENT': {'min': 0, 'max': 12, 'unit': "A", 'desc': "Corriente AC L2"},
                    'L3CURRENT': {'min': 0, 'max': 12, 'unit': "A", 'desc': "Corriente AC L3"},
                    'TOTALCURRENT': {'min': 0, 'max': 20, 'unit': "A", 'desc': "Corriente AC Total"},
                    
                    # Factores de Potencia
                    'TOTALPOWERFACTOR': {'min': 0.95, 'max': 1, 'unit': "", 'desc': "Factor de Potencia"},
                    'L1POWERFACTOR': {'min': 0.95, 'max': 1, 'unit': "", 'desc': "FP Fase L1"},
                    'L2POWERFACTOR': {'min': 0.95, 'max': 1, 'unit': "", 'desc': "FP Fase L2"},
                    'L3POWERFACTOR': {'min': 0.95, 'max': 1, 'unit': "", 'desc': "FP Fase L3"},
                    
                    # Potencias AC
                    'TOTALACTIVEPOWER': {'min': 0, 'max': 2500, 'unit': "W", 'desc': "Potencia Activa AC"},
                    'L1ACTIVEPOWER': {'min': 0, 'max': 900, 'unit': "W", 'desc': "Potencia Activa L1"},
                    'L2ACTIVEPOWER': {'min': 0, 'max': 900, 'unit': "W", 'desc': "Potencia Activa L2"},
                    'L3ACTIVEPOWER': {'min': 0, 'max': 900, 'unit': "W", 'desc': "Potencia Activa L3"},
                    
                    'TOTALREACTIVEPOWER': {'min': -500, 'max': 500, 'unit': "VAR", 'desc': "Potencia Reactiva AC"},
                    'L1REACTIVEPOWER': {'min': -200, 'max': 200, 'unit': "VAR", 'desc': "Potencia Reactiva L1"},
                    'L2REACTIVEPOWER': {'min': -200, 'max': 200, 'unit': "VAR", 'desc': "Potencia Reactiva L2"},
                    'L3REACTIVEPOWER': {'min': -200, 'max': 200, 'unit': "VAR", 'desc': "Potencia Reactiva L3"},
                    
                    'TOTALAPPARENTPOWER': {'min': 0, 'max': 2600, 'unit': "VA", 'desc': "Potencia Aparente AC"},
                    'L1APPARENTPOWER': {'min': 0, 'max': 950, 'unit': "VA", 'desc': "Potencia Aparente L1"},
                    'L2APPARENTPOWER': {'min': 0, 'max': 950, 'unit': "VA", 'desc': "Potencia Aparente L2"},
                    'L3APPARENTPOWER': {'min': 0, 'max': 950, 'unit': "VA", 'desc': "Potencia Aparente L3"},
                    
                    # Parámetros DC
                    'DCVOLTAGE': {'min': 200, 'max': 600, 'unit': "V", 'desc': "Voltaje DC entrada"},
                    'DCCURRENT': {'min': 0, 'max': 12.5, 'unit': "A", 'desc': "Corriente DC"},
                    'DCPOWER': {'min': 0, 'max': 2500, 'unit': "W", 'desc': "Potencia DC"},
                    
                    # Otros
                    'FREQUENCY': {'min': 59.8, 'max': 60.2, 'unit': "Hz", 'desc': "Frecuencia de red"},
                    'EFFICIENCY': {'min': 90, 'max': 98, 'unit': "%", 'desc': "Eficiencia"},
                    'TEMPERATURE': {'min': -20, 'max': 60, 'unit': "°C", 'desc': "Temperatura interno"}
                }
            },
            
            # Medidor estándar en US (split-phase)
            'MEDIDOR_US': {
                'name': "Medidor US Estándar",
                'protocol': "MODBUS_TCP",
                'connection_type': "ETHERNET",
                'voltage_type': "SPLIT_PHASE",
                'max_power': 10000,
                'validations': {
                    # Voltajes
                    'L1VOLTAGE': {'min': 110, 'max': 120, 'unit': "V", 'desc': "Voltaje L1 (120V)"},
                    'L2VOLTAGE': {'min': 110, 'max': 120, 'unit': "V", 'desc': "Voltaje L2 (120V)"},
                    'L3VOLTAGE': {'min': 220, 'max': 240, 'unit': "V", 'desc': "Voltaje L3 (240V)"},
                    
                    # Corrientes
                    'L1CURRENT': {'min': 0, 'max': 100, 'unit': "A", 'desc': "Corriente L1"},
                    'L2CURRENT': {'min': 0, 'max': 100, 'unit': "A", 'desc': "Corriente L2"},
                    'L3CURRENT': {'min': 0, 'max': 50, 'unit': "A", 'desc': "Corriente L3"},
                    'TOTALCURRENT': {'min': 0, 'max': 150, 'unit': "A", 'desc': "Corriente Total"},
                    
                    # Factores de Potencia
                    'TOTALPOWERFACTOR': {'min': 0.85, 'max': 1, 'unit': "", 'desc': "Factor de Potencia Total"},
                    'L1POWERFACTOR': {'min': 0.8, 'max': 1, 'unit': "", 'desc': "FP Fase L1"},
                    'L2POWERFACTOR': {'min': 0.8, 'max': 1, 'unit': "", 'desc': "FP Fase L2"},
                    'L3POWERFACTOR': {'min': 0.85, 'max': 1, 'unit': "", 'desc': "FP Fase L3"},
                    
                    # Potencias
                    'TOTALACTIVEPOWER': {'min': 0, 'max': 10000, 'unit': "W", 'desc': "Potencia Activa Total"},
                    'L1ACTIVEPOWER': {'min': 0, 'max': 3500, 'unit': "W", 'desc': "Potencia Activa L1"},
                    'L2ACTIVEPOWER': {'min': 0, 'max': 3500, 'unit': "W", 'desc': "Potencia Activa L2"},
                    'L3ACTIVEPOWER': {'min': 0, 'max': 5000, 'unit': "W", 'desc': "Potencia Activa L3"},
                    
                    'TOTALREACTIVEPOWER': {'min': -5000, 'max': 5000, 'unit': "VAR", 'desc': "Potencia Reactiva Total"},
                    'L1REACTIVEPOWER': {'min': -2000, 'max': 2000, 'unit': "VAR", 'desc': "Potencia Reactiva L1"},
                    'L2REACTIVEPOWER': {'min': -2000, 'max': 2000, 'unit': "VAR", 'desc': "Potencia Reactiva L2"},
                    'L3REACTIVEPOWER': {'min': -3000, 'max': 3000, 'unit': "VAR", 'desc': "Potencia Reactiva L3"},
                    
                    'TOTALAPPARENTPOWER': {'min': 0, 'max': 12000, 'unit': "VA", 'desc': "Potencia Aparente Total"},
                    'L1APPARENTPOWER': {'min': 0, 'max': 4000, 'unit': "VA", 'desc': "Potencia Aparente L1"},
                    'L2APPARENTPOWER': {'min': 0, 'max': 4000, 'unit': "VA", 'desc': "Potencia Aparente L2"},
                    'L3APPARENTPOWER': {'min': 0, 'max': 6000, 'unit': "VA", 'desc': "Potencia Aparente L3"},
                    
                    # Otros
                    'FREQUENCY': {'min': 59.5, 'max': 60.5, 'unit': "Hz", 'desc': "Frecuencia"},
                    'TOTALENERGY': {'min': 0, 'max': 999999, 'unit': "kWh", 'desc': "Energía Consumida"}
                }
            }
        }
        
    def get_device_config_by_name(self, device_name: str) -> Optional[Dict]:
        
        device_name_upper = device_name.upper().replace(' ', '_')
        
        # Buscar coincidencias aproximadas
        for config_key, config in self.DEVICE_CONFIG.items():
            if device_name_upper in config_key or config_key in device_name_upper:
                return config
        
        # Si no se encuentra, usar configuración por defecto basada en el nombre
        if 'SMA' in device_name_upper or 'INVERSOR' in device_name_upper:
            return self.DEVICE_CONFIG.get('INVERSOR_SMA_SB2_5_VOL40')
        elif 'P20000' in device_name_upper or 'MEDIDOR' in device_name_upper:
            return self.DEVICE_CONFIG.get('MEDIDOR_P20000_T')
        else:
            return self.DEVICE_CONFIG.get('MEDIDOR_US')

    def validate_value(self, device_name: str, param_name: str, value: float) -> Dict[str, Any]:
    
        config = self.get_device_config_by_name(device_name)
        
        if not config:
            return {
                'valid': True,
                'reason': 'Dispositivo no configurado',
                'device_config': None,
                'param_config': None,
                'within_range': True
            }
        
        param_name_upper = param_name.upper()
        param_config = config['validations'].get(param_name_upper)
        
        if not param_config:
            return {
                'valid': True,
                'reason': f'Parámetro {param_name} no configurado para {device_name}',
                'device_config': config,
                'param_config': None,
                'within_range': True
            }
        
        # Validar el valor
        min_val = param_config['min']
        max_val = param_config['max']
        within_range = min_val <= value <= max_val
        
        return {
            'valid': within_range,
            'reason': 'Dentro del rango esperado' if within_range else f'Fuera del rango [{min_val}, {max_val}]',
            'device_config': config,
            'param_config': param_config,
            'within_range': within_range,
            'min': min_val,
            'max': max_val,
            'unit': param_config['unit'],
            'description': param_config['desc']
        }

# Instancia global del validador
validador_electrico = ElectricalDataValidator()

# ========== CONFIGURACIÓN DE MAPEO DE PARÁMETROS ==========

# Mapeo automático de parámetros del dispositivo a nombres estándar
# CORREGIDO CON LOS NOMBRES EXACTOS QUE ME PROPORCIONASTE
MAPEO_PARAMETROS = {
    # Mapeos para parámetros que vienen con nombres diferentes a los almacenados
    
    # Dispositivo 1 (Medidor Principal)
    "L1VOLTAGE": "L1VOLTAGE",
    "L2VOLTAGE": "L2VOLTAGE", 
    "L3VOLTAGE": "L3VOLTAGE",
    "L1CURRENT": "L1CURRENT",
    "L2CURRENT": "L2CURRENT",
    "L3CURRENT": "L3CURRENT",
    "TOTALACTIVEPOWER": "TOTALACTIVEPOWER",
    "L1ACTIVEPOWER": "L1ACTIVEPOWER",
    "L2ACTIVEPOWER": "L2ACTIVEPOWER",
    "L3ACTIVEPOWER": "L3ACTIVEPOWER",
    "APPARENTPOWER": "APPARENTPOWER",
    "TOTALPOWERFACTOR": "TOTALPOWERFACTOR",
    "L1POWERFACTOR": "L1POWERFACTOR",
    "L2POWERFACTOR": "L2POWERFACTOR",
    "L3POWERFACTOR": "L3POWERFACTOR",
    "IMPORTACTIVEDEMAND": "IMPORTACTIVEDEMAND",
    "EXPORTACTIVEDEMAND": "EXPORTACTIVEDEMAND",
    "IMPORTACTIVEENERGY": "IMPORTACTIVEENERGY",
    "EXPORTACTIVEENERGY": "EXPORTACTIVEENERGY",
    
    # Dispositivo 2 (Inversor)
    "POWER_AC": "POWER",
    "POWER": "POWER",
    "DAILY_YIELD": "DAILY_YIELD",
    "TOTALYIELD": "TOTALYIELD", 
    "DC_POWER": "DC_POWER_INPUT",
    "DC_POWER_INPUT": "DC_POWER_INPUT",
    "REACTIVE_POWER": "REACTIVE_POWER",
    "CONDITION": "CONDITION",
    "TEMPERATURE": "TEMPERATURE",
    "HUMIDITY": "HUMIDITY",
    "AC_VOLTAGE_L1": "AC_VOLTAGE_L1",
    "AC_CURRENT_L1": "AC_CURRENT_L1",
    
    # Mapeos alternativos/compatibilidad
    "VOLTAJE_L1": "L1VOLTAGE",
    "VOLTAJE_L2": "L2VOLTAGE",
    "VOLTAJE_L3": "L3VOLTAGE",
    "CORRIENTE_L1": "L1CURRENT",
    "CORRIENTE_L2": "L2CURRENT",
    "CORRIENTE_L3": "L3CURRENT",
    "POTENCIA_ACTIVA_TOTAL": "TOTALACTIVEPOWER",
    "POTENCIA_ACTIVA_L1": "L1ACTIVEPOWER",
    "POTENCIA_ACTIVA_L2": "L2ACTIVEPOWER",
    "POTENCIA_ACTIVA_L3": "L3ACTIVEPOWER",
    "POTENCIA_APARENTE": "APPARENTPOWER",
    "FACTOR_POTENCIA_TOTAL": "TOTALPOWERFACTOR",
    "FACTOR_POTENCIA_L1": "L1POWERFACTOR",
    "FACTOR_POTENCIA_L2": "L2POWERFACTOR",
    "FACTOR_POTENCIA_L3": "L3POWERFACTOR",
    "DEMANDA_ACTIVA_IMPORTADA": "IMPORTACTIVEDEMAND",
    "DEMANDA_ACTIVA_EXPORTADA": "EXPORTACTIVEDEMAND",
    "ENERGIA_ACTIVA_IMPORTADA": "IMPORTACTIVEENERGY",
    "ENERGIA_ACTIVA_EXPORTADA": "EXPORTACTIVEENERGY",
    "POTENCIA": "POWER",
    "ENERGIA_DIARIA": "DAILY_YIELD",
    "ENERGIA_TOTAL": "TOTALYIELD",
    "POTENCIA_DC": "DC_POWER_INPUT",
    "POTENCIA_REACTIVA": "REACTIVE_POWER",
    "VOLTAJE_AC_L1": "AC_VOLTAGE_L1",
    "CORRIENTE_AC_L1": "AC_CURRENT_L1",
    "ESTADO": "CONDITION",
    
    # Parámetros genéricos
    "TEMPERATURA": "TEMPERATURE",
    "HUMEDAD": "HUMIDITY",
    "PRESION": "PRESION",
    "VOLTAJE": "L1VOLTAGE",
    "CORRIENTE": "L1CURRENT",
    "POTENCIA": "POWER",
    "ENERGIA": "TOTALYIELD"
}

# ========== MÉTODOS BOOTSTRAP PARA INTERVALOS DE CONFIANZA ==========

def calcular_intervalo_bootstrap(valores: List[float], n_bootstrap: int = 1000, confianza: float = 0.95) -> Tuple[float, float]:
    
    try:
        if len(valores) < 100:  # MÍNIMO 100 LECTURAS PARA BOOTSTRAP
            raise ValueError("Insuficientes datos para bootstrap")
        
        valores_array = np.array(valores)
        bootstrap_medias = []
        
        # Generar muestras bootstrap
        for _ in range(n_bootstrap):
            muestra = np.random.choice(valores_array, size=len(valores_array), replace=True)
            bootstrap_medias.append(np.mean(muestra))
        
        # Calcular percentiles para el intervalo de confianza
        alpha = (1 - confianza) / 2
        limite_inferior = np.percentile(bootstrap_medias, alpha * 100)
        limite_superior = np.percentile(bootstrap_medias, (1 - alpha) * 100)
        
        return float(limite_inferior), float(limite_superior)
        
    except Exception as e:
        logger.error(f"[ERROR] Error en bootstrap: {e}")
        # Fallback a método tradicional
        if len(valores) > 1:
            media = statistics.mean(valores)
            desviacion = statistics.stdev(valores)
            margen = 1.96 * (desviacion / (len(valores)**0.5))
            return media - margen, media + margen
        else:
            return valores[0], valores[0]

def validar_lectura_con_intervalo(valor: float, intervalo_min: float, intervalo_max: float) -> Dict:
    
    try:
        es_valido = intervalo_min <= valor <= intervalo_max
        distancia_limite = min(abs(valor - intervalo_min), abs(valor - intervalo_max))
        
        return {
            'es_valido': es_valido,
            'esta_por_encima': valor > intervalo_max,
            'esta_por_debajo': valor < intervalo_min,
            'distancia_limite': distancia_limite,
            'porcentaje_fuera': ((max(intervalo_min - valor, valor - intervalo_max, 0)) / 
                               (intervalo_max - intervalo_min)) * 100 if not es_valido else 0
        }
    except Exception as e:
        logger.error(f"[ERROR] Error validando lectura: {e}")
        return {'es_valido': True, 'error': str(e)}

# ========== GESTIÓN DE DATOS EN TIEMPO REAL ==========

class GestorIntervalosConfianza:
    
    
    def __init__(self):
        self.datos_historicos = {}  # {dispositivo_id: {parametro_id: [valores]}}
        self.intervalos_actuales = {}  # {dispositivo_id: {parametro_id: {min, max, media, etc}}}
        self.intervalos_estaticos = {}  # {dispositivo_id: {parametro_id: {min, max}}}
        self.ultima_actualizacion = None
    
    def agregar_lecturas(self, dispositivo_id: int, dispositivo_nombre: str, parametros_data: Dict):
        
        try:
            if dispositivo_id not in self.datos_historicos:
                self.datos_historicos[dispositivo_id] = {}
            
            # Inicializar intervalos estáticos si no existen
            if dispositivo_id not in self.intervalos_estaticos:
                self.intervalos_estaticos[dispositivo_id] = {}
            
            for nombre_param, datos in parametros_data.items():
                if 'valor' in datos:
                    valor = float(datos['valor'])
                    
                    if nombre_param not in self.datos_historicos[dispositivo_id]:
                        self.datos_historicos[dispositivo_id][nombre_param] = []
                    
                    # Mantener solo las últimas 5000 lecturas para evitar crecimiento excesivo
                    historial = self.datos_historicos[dispositivo_id][nombre_param]
                    if len(historial) >= 5000:
                        historial.pop(0)
                    historial.append(valor)
                    
                    # Configurar intervalo estático si no existe
                    if nombre_param not in self.intervalos_estaticos[dispositivo_id]:
                        validacion = validador_electrico.validate_value(dispositivo_nombre, nombre_param, valor)
                        if validacion['param_config']:
                            self.intervalos_estaticos[dispositivo_id][nombre_param] = {
                                'intervalo_min': validacion['min'],
                                'intervalo_max': validacion['max'],
                                'tipo': 'estatico',
                                'descripcion': validacion['description']
                            }
            
            logger.info(f"[OK] Datos agregados para dispositivo {dispositivo_id}")
            
        except Exception as e:
            logger.error(f"[ERROR] Error agregando lecturas: {e}")
    
    def calcular_intervalos_dispositivo(self, dispositivo_id: int) -> Dict:
       
        try:
            if dispositivo_id not in self.datos_historicos:
                return {'error': 'No hay datos para el dispositivo'}
            
            resultados = {}
            
            for param_id, valores in self.datos_historicos[dispositivo_id].items():
                if len(valores) >= 100:  # MÍNIMO 100 LECTURAS PARA CALCULAR
                    try:
                        # Calcular intervalo con bootstrap
                        intervalo_min, intervalo_max = calcular_intervalo_bootstrap(valores)
                        media = statistics.mean(valores)
                        desviacion = statistics.stdev(valores) if len(valores) > 1 else 0
                        
                        resultados[param_id] = {
                            'intervalo_min': intervalo_min,
                            'intervalo_max': intervalo_max,
                            'media': media,
                            'desviacion_estandar': desviacion,
                            'muestras': len(valores),
                            'ultima_actualizacion': datetime.now().isoformat(),
                            'tipo': 'bootstrap'
                        }
                        
                        # Actualizar intervalos actuales
                        if dispositivo_id not in self.intervalos_actuales:
                            self.intervalos_actuales[dispositivo_id] = {}
                        self.intervalos_actuales[dispositivo_id][param_id] = resultados[param_id]
                        
                        logger.info(f"[INTERVALO] Calculado para {param_id}: [{intervalo_min:.2f}, {intervalo_max:.2f}] ({len(valores)} muestras)")
                        
                    except Exception as e:
                        logger.error(f"[ERROR] Error calculando intervalo para param {param_id}: {e}")
                        # Usar intervalo estático como fallback
                        if (dispositivo_id in self.intervalos_estaticos and 
                            param_id in self.intervalos_estaticos[dispositivo_id]):
                            resultados[param_id] = self.intervalos_estaticos[dispositivo_id][param_id]
                            resultados[param_id]['tipo'] = 'estatico_fallback'
                            resultados[param_id]['muestras'] = len(valores)
                        else:
                            resultados[param_id] = {'error': str(e)}
                else:
                    logger.warning(f"[ADVERTENCIA] Insuficientes datos para {param_id}: {len(valores)}/100")
                    # Usar intervalo estático mientras no hay suficientes datos
                    if (dispositivo_id in self.intervalos_estaticos and 
                        param_id in self.intervalos_estaticos[dispositivo_id]):
                        resultados[param_id] = self.intervalos_estaticos[dispositivo_id][param_id]
                        resultados[param_id]['tipo'] = 'estatico_pendiente'
                        resultados[param_id]['muestras'] = len(valores)
                        resultados[param_id]['muestras_necesarias'] = 100
                    else:
                        resultados[param_id] = {'error': f'Insuficientes datos: {len(valores)}/100'}
            
            self.ultima_actualizacion = datetime.now()
            return resultados
            
        except Exception as e:
            logger.error(f"[ERROR] Error calculando intervalos para dispositivo {dispositivo_id}: {e}")
            return {'error': str(e)}
    
    def obtener_intervalo_actual(self, dispositivo_id: int, param_id: str) -> Optional[Dict]:
        
        try:
            # Primero intentar con intervalo bootstrap calculado
            if (dispositivo_id in self.intervalos_actuales and 
                param_id in self.intervalos_actuales[dispositivo_id]):
                intervalo = self.intervalos_actuales[dispositivo_id][param_id].copy()
                intervalo['tipo'] = 'bootstrap'
                return intervalo
            
            # Si no hay bootstrap, usar intervalo estático
            if (dispositivo_id in self.intervalos_estaticos and 
                param_id in self.intervalos_estaticos[dispositivo_id]):
                intervalo = self.intervalos_estaticos[dispositivo_id][param_id].copy()
                intervalo['tipo'] = 'estatico'
                return intervalo
            
            return None
            
        except Exception as e:
            logger.error(f"[ERROR] Error obteniendo intervalo: {e}")
            return None
    
    def validar_lectura(self, dispositivo_id: int, dispositivo_nombre: str, param_id: str, valor: float) -> Dict:
        
        try:
            intervalo = self.obtener_intervalo_actual(dispositivo_id, param_id)
            
            if not intervalo:
                # No hay intervalo, validar con configuración estática
                validacion_estatica = validador_electrico.validate_value(dispositivo_nombre, param_id, valor)
                
                return {
                    'es_valido': validacion_estatica['within_range'],
                    'motivo': validacion_estatica['reason'],
                    'intervalo_disponible': False,
                    'tipo_validacion': 'estatica',
                    'intervalo_min': validacion_estatica.get('min'),
                    'intervalo_max': validacion_estatica.get('max'),
                    'media_referencia': None
                }
            
            # Validar con el intervalo disponible (bootstrap o estático)
            validacion = validar_lectura_con_intervalo(
                valor, 
                intervalo['intervalo_min'], 
                intervalo['intervalo_max']
            )
            
            validacion.update({
                'intervalo_disponible': True,
                'tipo_validacion': intervalo.get('tipo', 'desconocido'),
                'intervalo_min': intervalo['intervalo_min'],
                'intervalo_max': intervalo['intervalo_max'],
                'media_referencia': intervalo.get('media'),
                'muestras': intervalo.get('muestras', 0)
            })
            
            return validacion
            
        except Exception as e:
            logger.error(f"[ERROR] Error validando lectura: {e}")
            return {'es_valido': True, 'error': str(e)}

# Instancia global del gestor
gestor_intervalos = GestorIntervalosConfianza()

# ========== FUNCIONES AUXILIARES OPTIMIZADAS ==========

def mapear_parametros_dispositivo(parametros_leidos: Dict) -> Dict:
   
    parametros_mapeados = {}
    
    for nombre_original, datos in parametros_leidos.items():
        # Convertir a minúsculas y buscar en el mapeo
        nombre_limpio = nombre_original.upper().strip()
        nombre_mapeado = MAPEO_PARAMETROS.get(nombre_limpio, nombre_limpio)  # Mantener original si no está en mapeo
        parametros_mapeados[nombre_mapeado] = datos
    
    logger.info(f"[MAPEO] Parámetros mapeados: {list(parametros_mapeados.keys())}")
    return parametros_mapeados

# ========== FUNCIONES PARA OBTENER CONFIGURACIÓN DE PARÁMETROS ==========

def obtener_configuracion_parametro(dispositivo_id: int, nombre_parametro: str):
    
    try:
        from .models import ConfiguracionParametro
        
        # Primero: buscar por nombre exacto del parámetro maestro
        try:
            config = ConfiguracionParametro.objects.select_related(
                'parametro_maestro'
            ).get(
                dispositivo_id=dispositivo_id,
                parametro_maestro__nombre=nombre_parametro
            )
            return config
        except ConfiguracionParametro.DoesNotExist:
            # Segundo: buscar por coincidencia parcial
            configs = ConfiguracionParametro.objects.select_related(
                'parametro_maestro'
            ).filter(
                dispositivo_id=dispositivo_id,
                parametro_maestro__nombre__icontains=nombre_parametro
            ).first()
            
            if configs:
                return configs
            
            # Tercero: buscar sin case sensitive
            try:
                config = ConfiguracionParametro.objects.select_related(
                    'parametro_maestro'
                ).get(
                    dispositivo_id=dispositivo_id,
                    parametro_maestro__nombre__iexact=nombre_parametro
                )
                return config
            except ConfiguracionParametro.DoesNotExist:
                logger.warning(f"[ADVERTENCIA] Configuración no encontrada para dispositivo {dispositivo_id} - parámetro {nombre_parametro}")
                return None
            
    except Exception as e:
        logger.error(f"[ERROR] Error obteniendo configuración para {dispositivo_id} - {nombre_parametro}: {e}")
        return None

def inicializar_parametro_faltante(dispositivo_id: int, nombre_parametro: str):
    
    try:
        from .models import Dispositivo, ParametroMaestro, UnidadMedida, ConfiguracionParametro
        
        # Obtener dispositivo
        dispositivo = Dispositivo.objects.get(id=dispositivo_id)
        
        # Determinar unidad por defecto basada en el nombre del parámetro
        unidad_default = None
        if any(word in nombre_parametro.lower() for word in ['voltaje', 'voltage', 'tension']):
            unidad_default, _ = UnidadMedida.objects.get_or_create(
                simbolo='V', 
                defaults={'nombre': 'Voltios'}
            )
        elif any(word in nombre_parametro.lower() for word in ['corriente', 'current', 'amper']):
            unidad_default, _ = UnidadMedida.objects.get_or_create(
                simbolo='A', 
                defaults={'nombre': 'Amperios'}
            )
        elif any(word in nombre_parametro.lower() for word in ['potencia', 'power', 'watt']):
            unidad_default, _ = UnidadMedida.objects.get_or_create(
                simbolo='W', 
                defaults={'nombre': 'Vatios'}
            )
        elif any(word in nombre_parametro.lower() for word in ['energia', 'energy', 'yield']):
            unidad_default, _ = UnidadMedida.objects.get_or_create(
                simbolo='kWh', 
                defaults={'nombre': 'Kilovatio-hora'}
            )
        else:
            unidad_default, _ = UnidadMedida.objects.get_or_create(
                simbolo='V', 
                defaults={'nombre': 'Voltios'}
            )
        
        # Crear parámetro maestro si no existe
        param_maestro, created = ParametroMaestro.objects.get_or_create(
            nombre=nombre_parametro,
            defaults={'unidad_default': unidad_default}
        )
        
        # Crear configuración del parámetro
        # Generar código modbus único basado en el ID del dispositivo y el parámetro
        codigo_modbus = (dispositivo_id * 1000) + ParametroMaestro.objects.count()
        
        ConfiguracionParametro.objects.create(
            dispositivo=dispositivo,
            parametro_maestro=param_maestro,
            codigo_modbus=codigo_modbus,
            unidad_medida=unidad_default
        )
        
        logger.info(f"[INICIALIZADO] Parámetro {nombre_parametro} creado para {dispositivo.nombre}")
        return True
        
    except Exception as e:
        logger.error(f"[ERROR] Error inicializando parámetro {nombre_parametro}: {e}")
        return False

def inicializar_configuracion_bd():
   
    try:
        from .models import ParametroMaestro, UnidadMedida, Dispositivo, ConfiguracionParametro
        
        logger.info("[CONFIG] Inicializando configuración de base de datos...")
        
        # Crear unidades de medida básicas
        unidades_base = {
            'V': 'Voltios',
            'A': 'Amperios', 
            'W': 'Vatios',
            'VA': 'Voltiamperios',
            '°C': 'Grados Celsius',
            '%': 'Porcentaje',
            'hPa': 'Hectopascal',
            'kW': 'Kilovatios',
            'kWh': 'Kilovatio-hora'
        }
        
        for simbolo, nombre in unidades_base.items():
            UnidadMedida.objects.get_or_create(
                simbolo=simbolo, 
                defaults={'nombre': nombre}
            )
        
        # Crear parámetros maestros basados en el mapeo
        parametros_creados = 0
        for nombre_mapeado in set(MAPEO_PARAMETROS.values()):
            try:
                # Determinar unidad por defecto basada en el nombre
                if any(word in nombre_mapeado for word in ['voltaje', 'voltage', 'tension']):
                    unidad_default = UnidadMedida.objects.get(simbolo='V')
                elif any(word in nombre_mapeado for word in ['corriente', 'current', 'amper']):
                    unidad_default = UnidadMedida.objects.get(simbolo='A')
                elif any(word in nombre_mapeado for word in ['potencia', 'power', 'watt']):
                    unidad_default = UnidadMedida.objects.get(simbolo='W')
                elif any(word in nombre_mapeado for word in ['energia', 'energy', 'yield']):
                    unidad_default = UnidadMedida.objects.get(simbolo='kWh')
                else:
                    unidad_default = UnidadMedida.objects.get(simbolo='V')  # Default
                
                ParametroMaestro.objects.get_or_create(
                    nombre=nombre_mapeado,
                    defaults={'unidad_default': unidad_default}
                )
                parametros_creados += 1
                
            except Exception as e:
                logger.warning(f"[ADVERTENCIA] Error creando parámetro {nombre_mapeado}: {e}")
        
        logger.info(f"[OK] {parametros_creados} parámetros maestros inicializados")
        
        # Configurar dispositivos existentes con todos los parámetros maestros
        # dispositivos = Dispositivo.objects.all()
        # for dispositivo in dispositivos:
            # configuraciones_creadas = 0
            
            # for param_maestro in ParametroMaestro.objects.all():
            #     try:
            #         # Verificar si ya existe la configuración
            #         if not ConfiguracionParametro.objects.filter(
            #             dispositivo=dispositivo,
            #             parametro_maestro=param_maestro
            #         ).exists():
                        
            #             # Crear configuración con código único
            #             codigo_modbus = (dispositivo.id * 1000) + param_maestro.id
                        
            #             ConfiguracionParametro.objects.create(
            #                 dispositivo=dispositivo,
            #                 parametro_maestro=param_maestro,
            #                 codigo_modbus=codigo_modbus,
            #                 unidad_medida=param_maestro.unidad_default
            #             )
            #             configuraciones_creadas += 1
                        
            #     except Exception as e:
            #         logger.warning(f"[ADVERTENCIA] Error configurando {param_maestro.nombre} en {dispositivo.nombre}: {e}")
            
            # logger.info(f"[OK] {configuraciones_creadas} configuraciones creadas para {dispositivo.nombre}")
            
        return True
        
    except Exception as e:
        logger.error(f"[ERROR] Error inicializando configuración BD: {e}")
        return False

# ========== FUNCIONES DE PERSISTENCIA CORREGIDAS ==========

def guardar_lectura_valida(dispositivo_id: int, parametro: str, valor: float, datos_completos: Dict, validacion: Dict):
    
    try:
        from .models import LecturaModbus
        
        # Obtener la configuración del parámetro
        config_param = obtener_configuracion_parametro(dispositivo_id, parametro)
        
        # if not config_param:
        #     logger.error(f"[ERROR] No se encontró configuración para dispositivo {dispositivo_id}, parámetro {parametro}")
        #     # Intentar crear configuración automáticamente si no existe
        #     if inicializar_parametro_faltante(dispositivo_id, parametro):
        #         config_param = obtener_configuracion_parametro(dispositivo_id, parametro)
            
        #     if not config_param:
        #         return
        
        if not config_param:
            logger.error(f"[ERROR] No se encontró configuración para dispositivo {dispositivo_id}, parámetro {parametro} — La creación automática está desactivada")
            return
        
        # Guardar lectura - SOLO los campos que existen en el modelo
        LecturaModbus.objects.create(
            configuracion_param=config_param,
            valor=valor,
            timestamp=datetime.now()
        )
        
        logger.debug(f"[GUARDADO] Lectura válida: {config_param.dispositivo.nombre} - {config_param.parametro_maestro.nombre}: {valor}")
        
    except Exception as e:
        logger.error(f"[ERROR] Error guardando lectura válida {parametro}: {e}")

def guardar_lectura_invalida(dispositivo_id: int, parametro: str, valor: float, validacion: Dict):

    try:
        from .models import LecturaModbus
        
        # Obtener la configuración del parámetro
        config_param = obtener_configuracion_parametro(dispositivo_id, parametro)
        
        # if not config_param:
        #     logger.error(f"[ERROR] No se encontró configuración para dispositivo {dispositivo_id}, parámetro {parametro}")
        #     # Intentar crear configuración automáticamente si no existe
        #     if inicializar_parametro_faltante(dispositivo_id, parametro):
        #         config_param = obtener_configuracion_parametro(dispositivo_id, parametro)
            
        #     if not config_param:
        #         return
        if not config_param:
            logger.error(f"[ERROR] No se encontró configuración para dispositivo {dispositivo_id}, parámetro {parametro} — La creación automática está desactivada")
            return
        # Guardar lectura - SOLO los campos que existen en el modelo
        LecturaModbus.objects.create(
            configuracion_param=config_param,
            valor=valor,
            timestamp=datetime.now()
        )
        
        logger.warning(f"[ANOMALIA] Detectada: {config_param.dispositivo.nombre} - {config_param.parametro_maestro.nombre}: {valor}")
        
    except Exception as e:
        logger.error(f"[ERROR] Error guardando lectura inválida {parametro}: {e}")

def guardar_intervalos_bd(dispositivo_id: int, intervalos_calculados: Dict):
   
    try:
        from .models import IntervaloConfianza, Dispositivo, ParametroMaestro, CategoriaConfianza
        
        dispositivo = Dispositivo.objects.get(id=dispositivo_id)
        intervalos_guardados = 0
        
        for param_nombre, datos in intervalos_calculados.items():
            if 'error' not in datos and datos.get('tipo') == 'bootstrap' and datos.get('muestras', 0) >= 100:
                try:
                    # Obtener parámetro maestro
                    config_param = obtener_configuracion_parametro(dispositivo_id, param_nombre)
                    if not config_param:
                        continue
                    
                    parametro_maestro = config_param.parametro_maestro
                    
                    # Calcular categoría basada en coeficiente de variación
                    cv = (datos['desviacion_estandar'] / datos['media']) * 100 if datos['media'] != 0 else 0
                    categoria = CategoriaConfianza.objects.filter(
                        min_valor__lte=cv,
                        max_valor__gte=cv,
                        activo=True
                    ).first()
                    
                    if not categoria:
                        # Crear categoría por defecto si no existe
                        categoria, _ = CategoriaConfianza.objects.get_or_create(
                            nombre="Normal",
                            defaults={
                                'descripcion': "Variación normal",
                                'color': '#28a745',
                                'min_valor': 0,
                                'max_valor': 20,
                                'activo': True
                            }
                        )
                    
                    IntervaloConfianza.objects.update_or_create(
                        dispositivo=dispositivo,
                        parametro_maestro=parametro_maestro,
                        fecha_fin=datetime.now(),
                        defaults={
                            'categoria': categoria,
                            'media': datos['media'],
                            'desviacion_estandar': datos['desviacion_estandar'],
                            'intervalo_min': datos['intervalo_min'],
                            'intervalo_max': datos['intervalo_max'],
                            'nivel_confianza': 0.95,
                            'total_lecturas': datos['muestras'],
                            'fecha_inicio': datetime.now() - timedelta(hours=24),
                        }
                    )
                    intervalos_guardados += 1
                    
                    logger.info(f"[INTERVALO] Guardado bootstrap para {param_nombre}: {datos['muestras']} muestras")
                    
                except Exception as e:
                    logger.error(f"[ERROR] Error guardando intervalo para {param_nombre}: {e}")
        
        if intervalos_guardados > 0:
            logger.info(f"[GUARDADO] {intervalos_guardados} intervalos bootstrap guardados para {dispositivo.nombre}")
        else:
            logger.info(f"[INFO] No hay intervalos bootstrap suficientes para guardar en {dispositivo.nombre}")
        
    except Exception as e:
        logger.error(f"[ERROR] Error guardando intervalos: {e}")

# ========== EJECUCIÓN PRINCIPAL OPTIMIZADA ==========

def ejecutar_ciclo_completo_lecturas():
    
    try:
        from .models import ArchivoModbus, Dispositivo
        
        logger.info("[CICLO] Iniciando ciclo completo de lecturas y análisis")
        
        # ✅ INICIALIZAR CONFIGURACIÓN SI ES NECESARIO
        if not hasattr(ejecutar_ciclo_completo_lecturas, '_config_inicializada'):
            inicializar_configuracion_bd()
            ejecutar_ciclo_completo_lecturas._config_inicializada = True
        
        # Obtener dispositivos configurados desde la base de datos
        archivos_activos = ArchivoModbus.objects.filter(activo=True).select_related('dispositivo')
        
        if not archivos_activos:
            logger.warning("[ADVERTENCIA] No hay dispositivos activos configurados")
            return {
                'timestamp': datetime.now().isoformat(),
                'estado': 'sin_dispositivos',
                'error': 'No hay dispositivos activos'
            }
        
        resultados_finales = {
            'timestamp': datetime.now().isoformat(),
            'dispositivos_procesados': 0,
            'lecturas_totales': 0,
            'lecturas_validas': 0,
            'lecturas_invalidas': 0,
            'anomalias_detectadas': [],
            'intervalos_actualizados': 0
        }
        
        # Fase 1: Ejecutar lecturas de todos los dispositivos
        lecturas_dispositivos = {}
        
        for archivo in archivos_activos:
            try:
                dispositivo_id = archivo.dispositivo.id
                dispositivo_nombre = archivo.dispositivo.nombre
                archivo_path = archivo.ruta_archivo
                
                logger.info(f"[LECTURA] Leyendo dispositivo {dispositivo_id}: {dispositivo_nombre}")
                
                # Leer del dispositivo Modbus
                parametros_leidos = leer_dispositivo_modbus(archivo_path)
                
                if parametros_leidos:
                    # ✅ MAPEAR AUTOMÁTICAMENTE LOS PARÁMETROS
                    parametros_mapeados = mapear_parametros_dispositivo(parametros_leidos)
                    lecturas_dispositivos[dispositivo_id] = {
                        'parametros': parametros_mapeados,
                        'nombre': dispositivo_nombre
                    }
                    resultados_finales['dispositivos_procesados'] += 1
                    resultados_finales['lecturas_totales'] += len(parametros_mapeados)
                    logger.info(f"[OK] Dispositivo {dispositivo_nombre} leído: {len(parametros_mapeados)} parámetros")
                else:
                    logger.error(f"[ERROR] No se pudieron leer parámetros del dispositivo {dispositivo_nombre}")
                
            except Exception as e:
                logger.error(f"[ERROR] Error leyendo dispositivo {archivo.dispositivo.id}: {e}")
        
        # Fase 2: Procesar lecturas con validación en tiempo real
        for dispositivo_id, datos_dispositivo in lecturas_dispositivos.items():
            try:
                dispositivo_nombre = datos_dispositivo['nombre']
                parametros = datos_dispositivo['parametros']
                
                # Agregar datos al gestor para cálculo de intervalos (con nombre del dispositivo)
                gestor_intervalos.agregar_lecturas(dispositivo_id, dispositivo_nombre, parametros)
                
                # Validar cada lectura
                for nombre_param, datos in parametros.items():
                    try:
                        valor = float(datos['valor'])
                        
                        validacion = gestor_intervalos.validar_lectura(
                            dispositivo_id, 
                            dispositivo_nombre, 
                            nombre_param, 
                            valor
                        )
                        
                        if validacion['es_valido']:
                            resultados_finales['lecturas_validas'] += 1
                            # Guardar lectura válida en base de datos
                            guardar_lectura_valida(dispositivo_id, nombre_param, valor, datos, validacion)
                        else:
                            resultados_finales['lecturas_invalidas'] += 1
                            resultados_finales['anomalias_detectadas'].append({
                                'dispositivo_id': dispositivo_id,
                                'dispositivo_nombre': dispositivo_nombre,
                                'parametro': nombre_param,
                                'valor': valor,
                                'intervalo_min': validacion.get('intervalo_min'),
                                'intervalo_max': validacion.get('intervalo_max'),
                                'tipo_validacion': validacion.get('tipo_validacion'),
                                'distancia_limite': validacion.get('distancia_limite')
                            })
                            # Guardar anomalía en base de datos
                            guardar_lectura_invalida(dispositivo_id, nombre_param, valor, validacion)
                            
                    except Exception as e:
                        logger.error(f"[ERROR] Error procesando parámetro {nombre_param}: {e}")
                        
            except Exception as e:
                logger.error(f"[ERROR] Error procesando dispositivo {dispositivo_id}: {e}")
        
        # Fase 3: Recalcular intervalos de confianza solo si hay suficientes datos
        if debe_recalcular_intervalos() and lecturas_dispositivos:
            logger.info("[CALCULO] Recalculando intervalos de confianza")
            
            for dispositivo_id, datos_dispositivo in lecturas_dispositivos.items():
                try:
                    resultado_calculo = gestor_intervalos.calcular_intervalos_dispositivo(dispositivo_id)
                    if resultado_calculo and 'error' not in resultado_calculo:
                        intervalos_ok = len([v for v in resultado_calculo.values() if 'error' not in v])
                        resultados_finales['intervalos_actualizados'] += intervalos_ok
                        
                        # Guardar intervalos en base de datos solo si son de tipo bootstrap
                        intervalos_bootstrap = {
                            k: v for k, v in resultado_calculo.items() 
                            if 'error' not in v and v.get('tipo') == 'bootstrap'
                        }
                        if intervalos_bootstrap:
                            guardar_intervalos_bd(dispositivo_id, intervalos_bootstrap)
                        
                except Exception as e:
                    logger.error(f"[ERROR] Error calculando intervalos para {dispositivo_id}: {e}")
        
        logger.info(f"[OK] Ciclo completado: {resultados_finales['lecturas_validas']} válidas, "
                   f"{resultados_finales['lecturas_invalidas']} inválidas, "
                   f"{resultados_finales['intervalos_actualizados']} intervalos actualizados")
        
        return resultados_finales
        
    except Exception as e:
        logger.error(f"[ERROR] Error en ciclo completo: {e}")
        return {
            'timestamp': datetime.now().isoformat(),
            'estado': 'error',
            'error': str(e)
        }

def debe_recalcular_intervalos() -> bool:
    
    try:
        if not gestor_intervalos.ultima_actualizacion:
            return True
        
        tiempo_desde_actualizacion = datetime.now() - gestor_intervalos.ultima_actualizacion
        return tiempo_desde_actualizacion.total_seconds() >= 3600  # Recalcular cada hora
        
    except Exception as e:
        logger.error(f"[ERROR] Error verificando recalculo: {e}")
        return True

# ========== FUNCIÓN PARA LEER DISPOSITIVO MODBUS ==========

def leer_dispositivo_modbus(archivo_path: str) -> Dict:
    
    try:
        import importlib.util
        
        # Verificar que el archivo existe
        if not os.path.exists(archivo_path):
            logger.error(f"[ERROR] Archivo no encontrado: {archivo_path}")
            return {}
        
        # Dinámicamente importar el módulo del dispositivo
        spec = importlib.util.spec_from_file_location("modulo_dispositivo", archivo_path)
        modulo_dispositivo = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(modulo_dispositivo)
        
        # Crear instancia del cliente Modbus
        cliente = modulo_dispositivo.crear_cliente()
        
        # Conectar y leer parámetros
        if cliente.conectar():
            parametros = cliente.leer_todos_parametros()
            cliente.desconectar()
            return parametros
        else:
            logger.error(f"[ERROR] No se pudo conectar al dispositivo")
            return {}
            
    except Exception as e:
        logger.error(f"[ERROR] Error leyendo dispositivo Modbus {archivo_path}: {e}")
        return {}

# ========== EJECUCIÓN PERIÓDICA ==========

def iniciar_monitoreo_continuo(intervalo_segundos: int = 0.005):
   
    import time
    
    logger.info(f"[INICIO] Monitoreo continuo cada {intervalo_segundos} segundos")
    
    try:
        while True:
            resultado_ciclo = ejecutar_ciclo_completo_lecturas()
            logger.info(f"[ESPERA] Ciclo completado. Esperando {intervalo_segundos} segundos...")
            time.sleep(intervalo_segundos)
            
    except KeyboardInterrupt:
        logger.info("[DETENIDO] Monitoreo detenido por el usuario")
    except Exception as e:
        logger.error(f"[ERROR] Error en monitoreo continuo: {e}")

# ========== EJECUCIÓN MANUAL ==========

def ejecutar_una_vez():
    
    resultado = ejecutar_ciclo_completo_lecturas()
    print("Resultado del ciclo:", json.dumps(resultado, indent=2))
    return resultado

# Ejecutar si se llama directamente
if __name__ == "__main__":
    ejecutar_una_vez()