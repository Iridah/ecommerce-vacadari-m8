from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import LoginForm, RegistroForm


def vista_login(request):
    if request.user.is_authenticated:
        return redirect('tienda:catalogo')

    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                next_url = request.GET.get('next', '/')
                messages.success(request, f'¡Bienvenido, {user.first_name or user.username}!')
                return redirect(next_url)
            else:
                messages.error(request, 'Usuario o contraseña incorrectos.')
    else:
        form = LoginForm()

    return render(request, 'usuarios/login.html', {'form': form})


def vista_logout(request):
    if request.method == 'POST':
        logout(request)
        messages.info(request, 'Sesión cerrada correctamente.')
    return redirect('tienda:catalogo')


def registro(request):
    if request.user.is_authenticated:
        return redirect('tienda:catalogo')

    if request.method == 'POST':
        form = RegistroForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'¡Cuenta creada! Bienvenido, {user.first_name}.')
            return redirect('tienda:catalogo')
        else:
            messages.error(request, 'Revisa los datos del formulario.')
    else:
        form = RegistroForm()

    return render(request, 'usuarios/registro.html', {'form': form})


@login_required
def perfil(request):
    from tienda.models import Orden
    ordenes = Orden.objects.filter(usuario=request.user).prefetch_related('items__producto')[:10]
    return render(request, 'usuarios/perfil.html', {
        'ordenes': ordenes,
    })
