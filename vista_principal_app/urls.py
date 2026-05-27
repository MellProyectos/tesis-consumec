from django.urls import path

from vista_principal_app import views

urlpatterns = [
    path('',views.home , name= 'home' ),
    path('acceder/',views.acceder, name='acceder'),
    path('servicios/',views.servicios, name='servicios'),
    path('contacto/',views.contactos, name='contacto'),
   
]