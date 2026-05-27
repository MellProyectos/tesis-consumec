from django.urls import path
from . import views

urlpatterns = [
    path('salir/', views.salir, name='salir'),
    path('dashboard/', views.dashboard_view__dinamico, name='dashboard_dinamico'),
    path('api/datos-dispositivo/<int:dispositivo_id>/', views.api_datos_dispositivo, name='api_datos_dispositivo'),
    path('chartjs_dinamic/', views.chartjs_view_dinamico, name='chartjs_dinamic'),
    path('dashboard_dinamic/', views.dashboard_view__dinamico, name='dashboard_dinamic'),
    path('report_dinamic/', views.report_view__dinamico, name='report_dinamic'),
    path('api/parametros/<int:dispositivo_id>/', views.api_parametros_dispositivo, name='api_parametros_dispositivo'),
    path('api/parametros-dispositivos/', views.api_parametros_dispositivos, name='api_parametros_dispositivos'),
    path('api/datos-reporte/<int:dispositivo_id>/', views.api_datos_reporte, name='api_datos_reporte'),
    path('api/datos-tiempo-real/<int:dispositivo_id>/', views.api_datos_tiempo_real, name='api_datos_tiempo_real'),
    path('api/datos-mensuales/<int:dispositivo_id>/', views.api_datos_mensuales, name='api_datos_mensuales'),
    path('api/energia-dispositivos/', views.api_energia_dispositivos, name='api_energia_dispositivos'),
    path('api/parametros-dispositivo/<int:dispositivo_id>/', views.api_parametros_dispositivo, name='api_parametros_dispositivo'),
   
    path('api/hora-servidor/', views.api_hora_servidor, name='api_hora_servidor'),

]

