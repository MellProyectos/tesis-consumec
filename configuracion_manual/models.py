#consumec/configuracion_manual/model.py
from django.db import models

class UnidadMedida(models.Model):
    simbolo = models.CharField(max_length=10, unique=True)
    nombre = models.CharField(max_length=50)

    class Meta:
        verbose_name = "Unidad de Medida"
        verbose_name_plural = "Unidades de Medida"

    def __str__(self):
        return f"{self.nombre} ({self.simbolo})"


class ParametroMaestro(models.Model):
    nombre = models.CharField(max_length=255, unique=True)
    unidad_default = models.ForeignKey(
        UnidadMedida,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="parametros_por_defecto"
    )

    class Meta:
        verbose_name = "Parámetro Maestro"
        verbose_name_plural = "Parámetros Maestros"

    def __str__(self):
        return self.nombre


class Dispositivo(models.Model):
    nombre = models.CharField(max_length=255)
    ip_dispositivo = models.GenericIPAddressField(protocol="both", unpack_ipv4=False, unique=True)
    unit_id=models.IntegerField(blank=True, null=True)
    codigo_acceso = models.CharField(max_length=255, blank=True, null=True)
    localizacion = models.CharField(max_length=255, blank=True, null=True)
    usar_rs485 = models.BooleanField(
        default=False,
        verbose_name="Usar RS485 (RTU over TCP)",
        help_text="Marcar si el dispositivo usa protocolo RTU sobre TCP"
    )
    
    class Meta:
        verbose_name = "Dispositivo"
        verbose_name_plural = "Dispositivos"

    def __str__(self):
        return f"{self.nombre} ({self.ip_dispositivo})"


class ConfiguracionParametro(models.Model):
    dispositivo = models.ForeignKey(
        Dispositivo,
        on_delete=models.CASCADE,
        related_name="configuraciones_parametros"
    )
    parametro_maestro = models.ForeignKey(
        ParametroMaestro,
        on_delete=models.CASCADE,
        related_name="configuraciones_parametros"
    )
    codigo_modbus = models.IntegerField()
    unidad_medida = models.ForeignKey(
        UnidadMedida,
        on_delete=models.CASCADE,
        related_name="configuraciones_parametros"
    )

    class Meta:
        verbose_name = "Configuración de Parámetro"
        verbose_name_plural = "Configuraciones de Parámetros"
        constraints = [
            models.UniqueConstraint(fields=['dispositivo', 'parametro_maestro'], name='unique_dispositivo_parametro')
        ]

    def __str__(self):
        return f"{self.dispositivo} - {self.parametro_maestro}"


class LecturaModbus(models.Model):
    configuracion_param = models.ForeignKey(
        ConfiguracionParametro,
        on_delete=models.CASCADE,
        related_name="lecturas_modbus"
    )
    valor = models.FloatField(null=True, blank=True )
    timestamp = models.DateTimeField()

    class Meta:
        verbose_name = "Lectura Modbus"
        verbose_name_plural = "Lecturas Modbus"

    def __str__(self):
        return f"{self.configuracion_param} - {self.valor} @ {self.timestamp}"


# Añade estos modelos al final de models.py

class ArchivoModbus(models.Model):
    dispositivo = models.OneToOneField(
        Dispositivo,
        on_delete=models.CASCADE,
        related_name="archivo_modbus"
    )
    nombre_archivo = models.CharField(max_length=255)
    ruta_archivo = models.CharField(max_length=500)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Archivo Modbus"
        verbose_name_plural = "Archivos Modbus"

    def __str__(self):
        return f"{self.nombre_archivo} - {self.dispositivo.nombre}"

class ConfiguracionModbus(models.Model):
    archivo_modbus = models.ForeignKey(
        ArchivoModbus,
        on_delete=models.CASCADE,
        related_name="configuraciones"
    )
    parametro = models.ForeignKey(
        ConfiguracionParametro,
        on_delete=models.CASCADE,
        related_name="configuraciones_modbus"
    )
    direccion_modbus = models.IntegerField()
    tipo_dato = models.CharField(
        max_length=20,
        choices=[
            ('int16', 'Entero 16 bits'),
            ('int32', 'Entero 32 bits'),
            ('float', 'Float 32 bits'),
            ('uint16', 'Entero sin signo 16 bits'),
        ],
        default='int16'
    )
    escala = models.FloatField(default=1.0)

    class Meta:
        verbose_name = "Configuración Modbus"
        verbose_name_plural = "Configuraciones Modbus"
        unique_together = ['archivo_modbus', 'parametro']

    def __str__(self):
        return f"{self.archivo_modbus.nombre_archivo} - {self.parametro.parametro_maestro.nombre}"
    
# Agregar al final de models.py

class CategoriaConfianza(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField(blank=True)
    color = models.CharField(max_length=7, default='#007bff')  # Código hex color
    min_valor = models.FloatField(default=0.0)
    max_valor = models.FloatField()
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Categoría de Confianza"
        verbose_name_plural = "Categorías de Confianza"

    def __str__(self):
        return f"{self.nombre} ({self.min_valor}-{self.max_valor})"

class IntervaloConfianza(models.Model):
    dispositivo = models.ForeignKey(
        Dispositivo,
        on_delete=models.CASCADE,
        related_name="intervalos_confianza"
    )
    parametro_maestro = models.ForeignKey(
        ParametroMaestro,
        on_delete=models.CASCADE,
        related_name="intervalos_confianza"
    )
    categoria = models.ForeignKey(
        CategoriaConfianza,
        on_delete=models.CASCADE,
        related_name="intervalos"
    )
    
    # Estadísticas calculadas
    media = models.FloatField()
    desviacion_estandar = models.FloatField()
    intervalo_min = models.FloatField()
    intervalo_max = models.FloatField()
    nivel_confianza = models.FloatField(default=0.95)  # 95% de confianza
    
    # Datos de cálculo
    total_lecturas = models.IntegerField()
    fecha_inicio = models.DateTimeField()
    fecha_fin = models.DateTimeField()
    fecha_calculo = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Intervalo de Confianza"
        verbose_name_plural = "Intervalos de Confianza"
        unique_together = ['dispositivo', 'parametro_maestro', 'fecha_fin']
        indexes = [
            models.Index(fields=['dispositivo', 'parametro_maestro', 'fecha_fin']),
        ]

    def __str__(self):
        return f"{self.dispositivo} - {self.parametro_maestro} - {self.fecha_fin.date()}"

    def esta_en_rango(self, valor):
        """Verifica si un valor está dentro del intervalo de confianza"""
        return self.intervalo_min <= valor <= self.intervalo_max

    def obtener_categoria_actual(self):
        """Obtiene la categoría basada en la desviación estándar"""
        coeficiente_variacion = (self.desviacion_estandar / self.media) * 100 if self.media != 0 else 0
        
        categorias = CategoriaConfianza.objects.filter(activo=True).order_by('min_valor')
        for categoria in categorias:
            if categoria.min_valor <= coeficiente_variacion <= categoria.max_valor:
                return categoria
        return categorias.last() if categorias.exists() else None