#vista_principal_app/vierws.py
from django.contrib.auth.models import User
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.contrib.auth import authenticate, login
from django.contrib.auth.models import Group
from gestor_admin_app.models import Usuario
from django.urls import reverse
from dashboard_dinamic.views import dashboard_view__dinamico

def home (request):
    return render(request,"vista_principal_app/home.html")

def acceder(request):
    if request.method == 'POST':
        username = request.POST.get('username', '')
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if user is not None:
                login(request, user)
                return JsonResponse({
                    'success': True,
                    'redirect_url': reverse(home)
                })
            else:
                return JsonResponse({
                    'success': False,
                    'error': 'Usuario o contraseña incorrectos'
                }, status=401)
        
       
        if user is not None:
            login(request, user)
            return redirect(dashboard_view__dinamico)
        else:
            return render(request, "vista_principal_app/acceder.html", {'error': 'Credenciales inválidas'})
    
    return render(request, "vista_principal_app/acceder.html")


def servicios(request):
    return render(request, "vista_principal_app/servicios.html")

def contactos(request):
    return render(request, "vista_principal_app/contactos.html")
