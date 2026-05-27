# gestoradmin_app/admin.py
from django.contrib import admin
from .models import Usuario
from django.apps import apps
from django.db.models.signals import post_migrate

def create_initial_data(sender, **kwargs):
    # Crear grupos
    from django.contrib.auth.models import Group
    Group.objects.get_or_create(name='usuario_regular')
    Group.objects.get_or_create(name='energetico')
    Group.objects.get_or_create(name='superusuario')

    # Crear usuarios
    from .models import Usuario
    if not Usuario.objects.filter(user_name="admin").exists():
        Usuario.objects.create_admin_user(
            user_name="admin",
            email="admin@gmail.com",
            password="admin2025/"  # Hasheo automático
        )
    
    if not Usuario.objects.filter(user_name="superadmin").exists():
        Usuario.objects.create_superuser(
            user_name="superadmin",
            email="superadmin@email.com",
            password="super2025/"
        )

@admin.register(Usuario)
class UsuarioAdmin(admin.ModelAdmin):
    list_display = ('user_name', 'email', 'is_active', 'is_staff')
    search_fields = ('user_name', 'email')

