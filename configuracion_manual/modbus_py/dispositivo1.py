# Archivo Modbus generado automáticamente para Inversor Solar
# Archivo Modbus generado automáticamente para Inversor Solar
# Dispositivo ID: 1
# IP: 192.168.36.147
# Unit ID: 1
# Código de Acceso: 1234
# Protocolo: Modbus SMA
# Tipo: Inversor SMA (Requiere desbloqueo)
from pymodbus.client import ModbusTcpClient
from pymodbus.payload import BinaryPayloadDecoder
from pymodbus.constants import Endian
from datetime import datetime
import time
import json

# Parámetros del inversor SMA
INVERTER_PARAMS = {
    'L1VOLTAGE': {'address': 42514, 'type': 'float'},
    'L2VOLTAGE': {'address': 42516, 'type': 'float'},
    'L3VOLTAGE': {'address': 42518, 'type': 'float'},
    'L1CURRENT': {'address': 42530, 'type': 'float'},
    'L2CURRENT': {'address': 42532, 'type': 'float'},
    'L3CURRENT': {'address': 42534, 'type': 'float'},
    'TOTALACTIVEPOWER': {'address': 42544, 'type': 'float'},
    'L1ACTIVEPOWER': {'address': 42546, 'type': 'float'},
    'L2ACTIVEPOWER': {'address': 42548, 'type': 'float'},
    'L3ACTIVEPOWER': {'address': 42550, 'type': 'float'},
    'TOTALPOWERFACTOR': {'address': 42576, 'type': 'float'},
    'APPARENTPOWER': {'address': 42592, 'type': 'float'},
}

# Mapeo de estados del inversor
CONDITION_MAP = {
    35: "fault",
    303: "Off",
    307: "Ok",
    455: "warning"
}

class MedidorSMA:
  
    es_inversor_sma = True
    usar_rs485 = false

    def __init__(self, host, port=502):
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

            # Paso 1: Desbloquear registro SMA (código de acceso)
            self.client.write_register(
                address=30529,
                value=1234,
                slave=1
            )

            # Paso 2: Leer registro de 32 bits (2 registros)
            response = self.client.read_holding_registers(
                address=registro,
                count=2,
                slave=1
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
                    # Conversión SMA YIELD Wh → kWh
                    if 'YIELD' in param_name:
                        valor = valor / 1000.0
                    
                    # Crear estructura NORMALIZADA (igual que dispositivo1.py)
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
            print("\n--- MONITOREO SMA SUNNY BOY 2.5 ---")
            print("(Presiona Ctrl+C para detener)\n")
            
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
            print("\nMonitoreo detenido por el usuario")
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
            "unit_id": 1,
            "timestamp": datetime.now().isoformat(),
            "mediciones": datos,
            "es_inversor_sma": True,
            "protocolo": "Modbus TCP"
        }}

def crear_cliente():
    return MedidorSMA(host="192.168.36.147", port=502)

if __name__ == "__main__":
    SMA_IP = "192.168.36.147"

    inversor = MedidorSMA(host=SMA_IP)
    
    try:
        if inversor.conectar_modbus():
            print(f"Conexión establecida con inversor SMA en {{SMA_IP}}")
            
            # Test: Leer todos los parámetros con nueva estructura
            print("\n--- TEST DE LECTURA ---")
            datos = inversor.leer_todos_parametros()
            for nombre, info in datos.items():
                print(f"{{nombre}}: {{info['valor']}} {{info['unidad']}}")
            
            # Test: JSON Django
            print("\n--- TEST JSON DJANGO ---")
            json_django = inversor.obtener_json_medicion_django()
            print(f"Estructura correcta: {{'mediciones' in json_django}}")
            
            inversor.ejecutar_ciclo_medicion(intervalo=0.5)
        else:
            print("Error: No se pudo conectar al inversor")
    except Exception as e:
        print(f"Error crítico: {{e}}")
    finally:
        print("Programa terminado")
