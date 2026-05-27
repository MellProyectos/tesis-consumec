# gestor_admin_app/signals.py
from django.db.models.signals import post_migrate
from django.contrib.auth.models import Group
from django.dispatch import receiver
from .models import Usuario

@receiver(post_migrate)
def create_initial_data(sender, **kwargs):
    # Crear grupos
    Group.objects.get_or_create(name='usuario_regular')
    Group.objects.get_or_create(name='energetico')
    Group.objects.get_or_create(name='superusuario')

    # Crear usuarios iniciales
    if not Usuario.objects.filter(user_name="admin").exists():
        Usuario.objects.create_admin_user(
            user_name="admin",
            email="admin@gmail.com",
            password="admin2025/"
        )
    
    if not Usuario.objects.filter(user_name="superadmin").exists():
        Usuario.objects.create_superuser(
            user_name="superadmin",
            email="superadmin@email.com",
            password="super2025/"
        )