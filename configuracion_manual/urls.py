from django.urls import path
from . import views



urlpatterns = [
   
    path('dispositivos/', views.lista_dispositivo, name='lista_dispositivo'),
    path('add_dispositivo/', views.add_dispositivo, name='add_dispositivo'),
    path('dispositivos/editar/<int:dispositivo_id>/', views.editar_dispositivo, name='editar_dispositivo'),
     path('dispositivos/parametros/<int:dispositivo_id>/', views.parametros_dispositivo, name='parametros_dispositivo'),
    path('dispositivos/parametros/agregar/<int:dispositivo_id>/', views.agregar_parametro_a_dispositivo, name='agregar_parametro_a_dispositivo'),
      path('dispositivos/parametros/<int:dispositivo_id>/<int:parametro_id_seleccionado>/', views.parametros_dispositivo, name='parametros_dispositivo'),

   ######################PARAMETRO MAESTRO ###################################
   path('crear_parametro_maestro/', views.add_parametro_maestro, name='crear_parametro_maestro'),
   path('parametros_maestros/editar/<int:parametro_id>/', views.editar_parametro_maestro, name='editar_parametro_maestro'),
  path('parametros_maestros/', views.lista_parametros_maestros, name='lista_parametros_maestros'),
  path('parametros/eliminar/<int:parametro_id>/', views.eliminar_parametro_maestro, name='eliminar_parametro_maestro'),
  path('dispositivos/delete/<int:dispositivo_id>/', views.delete_dispositivo, name='delete_dispositivo'),
  path('dispositivos/parametros/<int:dispositivo_id>/', views.parametros_dispositivo, name='parametros_dispositivo'),
  path('dispositivos/parametros/agregar/<int:dispositivo_id>/', views.agregar_parametro_a_dispositivo, name='agregar_parametro_a_dispositivo'),
  path('dispositivos/parametros/eliminar/<int:dispositivo_id>/<int:configuracion_id>/', views.eliminar_parametro_de_dispositivo, name='eliminar_parametro_de_dispositivo'),
  path('dispositivos/generar_modbus/<int:dispositivo_id>/', views.generar_modbus_dispositivo, name='generar_modbus_dispositivo'),
    path('archivos_modbus/', views.lista_archivos_modbus, name='lista_archivos_modbus'),

  ]
