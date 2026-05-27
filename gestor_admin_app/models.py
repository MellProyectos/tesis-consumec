#gestor_admin_app/models.py
from django.db import models
from django.contrib.auth.models import (
    AbstractBaseUser,
    BaseUserManager,
    PermissionsMixin,
    Group
)

# ------------------- GESTOR DE USUARIOS PERSONALIZADO -------------------
class UsuarioManager(BaseUserManager):
    def _create_user(self, user_name, email, password, is_staff, is_superuser):
        if not email:
            raise ValueError("El usuario debe tener un correo electrónico")
        
        email = self.normalize_email(email)
        user = self.model(
            user_name=user_name,
            email=email,
            is_staff=is_staff,
            is_superuser=is_superuser,
            is_active=True
        )
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, user_name, email, password=None):
        user = self._create_user(user_name, email, password, False, False)
        user.groups.add(Group.objects.get_or_create(name='usuario_regular')[0])
        return user

    def create_superuser(self, user_name, email, password=None):
        user = self._create_user(user_name, email, password, True, True)
        user.groups.add(Group.objects.get_or_create(name='superusuario')[0])
        return user
    
    def create_admin_user(self, user_name, email, password=None):
        user = self._create_user(user_name, email, password, True, False)
        user.groups.add(Group.objects.get_or_create(name='admin')[0])
        return user

# ------------------- MODELO DE USUARIO PERSONALIZADO -------------------
class Usuario(AbstractBaseUser, PermissionsMixin):
    user_name = models.CharField('Nombre de Usuario', unique=True, max_length=15)
    email = models.EmailField('Correo Electrónico', unique=True, max_length=254)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)  # Acceso al admin
    is_superuser = models.BooleanField(default=False)  # Permisos totales

    # Relación con grupos (automáticamente maneja los permisos)
    groups = models.ManyToManyField(
        'auth.Group',
        related_name='consumec_users',
        blank=True,
        verbose_name='grupos',
        help_text='Grupos a los que pertenece el usuario.'
    )
    
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        related_name='consumec_users_permissions',
        blank=True,
        verbose_name='permisos de usuario',
        help_text='Permisos específicos para este usuario.'
    )

    objects = UsuarioManager()

    USERNAME_FIELD = 'user_name'
    REQUIRED_FIELDS = ['email']

    def __str__(self):
        return f'{self.user_name} ({self.email})'