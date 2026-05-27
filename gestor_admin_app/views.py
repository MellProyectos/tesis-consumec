from django.shortcuts import render
from django.contrib.auth.models import User
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.contrib.auth import authenticate, login
from django.contrib.auth.models import Group
from .models import Usuario
from django.contrib.auth.decorators import login_required
from .forms import CustomUserCreationForm 
from django.views.decorators.http import require_http_methods

def register(request):
    error = None
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            
            
            grupo_name = 'admin' if 'permisos' in request.POST else 'usuario_regular'
            grupo, _ = Group.objects.get_or_create(name=grupo_name)
            
            user.groups.add(grupo)
            return redirect('users_app')  
        else:
            error = "Corrige los errores en el formulario."
    else:
        form = CustomUserCreationForm()
        
    return render(request, 'gestor_admin_app/register.html', {
        'form': form,
        'error': error
    })
def users_app_vista(request):
    return render(request, 'gestor_admin_app/users_app.html')

@require_http_methods(["GET"])
def users_app(request):
    usuarios = Usuario.objects.prefetch_related('groups').all()
    
    usuarios_data = [{
        "id": usuario.id,
        "user_name": usuario.user_name,
        "email": usuario.email,
        "grupos": list(usuario.groups.values_list("name", flat=True)),
        "is_active": usuario.is_active
    } for usuario in usuarios]
    
  
    return JsonResponse({"usuarios": usuarios_data}, safe=False)
