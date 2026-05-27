from django.urls import path

from gestor_admin_app import views

urlpatterns = [
    path('admin_registro/', views.register, name='register'),
    path('admin_users_consumec/', views.users_app_vista, name='admin_users_consumec'),
    path('admin_tabla_users_consumec/', views.users_app, name='admin_tabla_users_consumec'),
 
]