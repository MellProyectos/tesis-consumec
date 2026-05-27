from django import forms
from django.core.exceptions import ValidationError
from .models import Usuario

class CustomUserCreationForm(forms.ModelForm):
    password1 = forms.CharField(
        label='Contraseña', 
        widget=forms.PasswordInput,
        help_text="Mínimo 8 caracteres."
    )
    password2 = forms.CharField(
        label='Confirmar Contraseña', 
        widget=forms.PasswordInput
    )

    class Meta:
        model = Usuario
        fields = ('user_name', 'email')

    def clean_password2(self):
        # Validar que las contraseñas coincidan
        password1 = self.cleaned_data.get("password1")
        password2 = self.cleaned_data.get("password2")
        if password1 and password2 and password1 != password2:
            raise ValidationError("Las contraseñas no coinciden")
        return password2

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password1"])
        if commit:
            user.save()
        return user