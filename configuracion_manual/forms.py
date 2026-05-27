from django import forms
from .models import ParametroMaestro, Dispositivo

class ParametroForm(forms.ModelForm):
    class Meta:
        model = ParametroMaestro
        fields = ['nombre', 'unidad_default']

class DispositivoForm(forms.ModelForm):
    class Meta:
        model = Dispositivo
        fields = ['nombre', 'ip_dispositivo', 'unit_id', 'codigo_acceso', 'localizacion','usar_rs485']
