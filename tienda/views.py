from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db import transaction
from django.http import JsonResponse
from .models import Categoria, Producto, Orden, ItemOrden
from .forms import ProductoForm, ActualizarCantidadForm


# ─── Helpers ──────────────────────────────────────────────────────────────────

def es_admin(user):
    return user.is_staff or user.is_superuser


# ─── Catálogo ─────────────────────────────────────────────────────────────────

def catalogo(request, slug_categoria=None):
    categorias = Categoria.objects.filter(activa=True)
    productos = Producto.objects.filter(disponible=True).select_related('categoria')
    categoria_activa = None

    if slug_categoria:
        categoria_activa = get_object_or_404(Categoria, slug=slug_categoria, activa=True)
        productos = productos.filter(categoria=categoria_activa)

    q = request.GET.get('q', '').strip()
    if q:
        productos = productos.filter(nombre__icontains=q)

    return render(request, 'tienda/catalogo.html', {
        'productos': productos,
        'categorias': categorias,
        'categoria_activa': categoria_activa,
        'q': q,
    })


def detalle_producto(request, slug):
    producto = get_object_or_404(Producto, slug=slug, disponible=True)
    return render(request, 'tienda/detalle_producto.html', {
        'producto': producto,
    })


# ─── Carrito (basado en sesión) ───────────────────────────────────────────────

def _obtener_carrito(request):
    """Retorna el dict del carrito desde la sesión."""
    return request.session.get('carrito', {})


def _guardar_carrito(request, carrito):
    request.session['carrito'] = carrito
    request.session.modified = True


def ver_carrito(request):
    carrito = _obtener_carrito(request)
    items = []
    total = 0

    for producto_id, datos in carrito.items():
        try:
            producto = Producto.objects.get(pk=producto_id, disponible=True)
            subtotal = producto.precio * datos['cantidad']
            total += subtotal
            items.append({
                'producto': producto,
                'cantidad': datos['cantidad'],
                'subtotal': subtotal,
            })
        except Producto.DoesNotExist:
            pass

    return render(request, 'tienda/carrito.html', {
        'items': items,
        'total': total,
    })


@login_required
def agregar_al_carrito(request, producto_id):
    producto = get_object_or_404(Producto, pk=producto_id, disponible=True)

    if not producto.hay_stock():
        messages.error(request, f'"{producto.nombre}" no tiene stock disponible.')
        return redirect('tienda:catalogo')

    carrito = _obtener_carrito(request)
    pid = str(producto_id)
    cantidad_solicitada = int(request.POST.get('cantidad', 1))

    if cantidad_solicitada < 1:
        messages.error(request, 'La cantidad debe ser al menos 1.')
        return redirect('tienda:detalle_producto', slug=producto.slug)

    cantidad_actual = carrito.get(pid, {}).get('cantidad', 0)
    nueva_cantidad = cantidad_actual + cantidad_solicitada

    if nueva_cantidad > producto.stock:
        messages.warning(
            request,
            f'Solo hay {producto.stock} unidades disponibles de "{producto.nombre}". '
            f'Se ajustó la cantidad.'
        )
        nueva_cantidad = producto.stock

    carrito[pid] = {'cantidad': nueva_cantidad}
    _guardar_carrito(request, carrito)
    messages.success(request, f'"{producto.nombre}" agregado al carrito.')
    return redirect('tienda:ver_carrito')


@login_required
def quitar_del_carrito(request, producto_id):
    carrito = _obtener_carrito(request)
    pid = str(producto_id)
    if pid in carrito:
        del carrito[pid]
        _guardar_carrito(request, carrito)
        messages.success(request, 'Producto eliminado del carrito.')
    return redirect('tienda:ver_carrito')


@login_required
def actualizar_carrito(request, producto_id):
    if request.method != 'POST':
        return redirect('tienda:ver_carrito')

    form = ActualizarCantidadForm(request.POST)
    if not form.is_valid():
        messages.error(request, 'Cantidad inválida.')
        return redirect('tienda:ver_carrito')

    cantidad = form.cleaned_data['cantidad']
    producto = get_object_or_404(Producto, pk=producto_id, disponible=True)
    carrito = _obtener_carrito(request)
    pid = str(producto_id)

    if cantidad < 1:
        if pid in carrito:
            del carrito[pid]
        messages.info(request, f'"{producto.nombre}" eliminado del carrito.')
    elif cantidad > producto.stock:
        carrito[pid] = {'cantidad': producto.stock}
        messages.warning(
            request,
            f'Cantidad ajustada al stock disponible: {producto.stock}.'
        )
    else:
        carrito[pid] = {'cantidad': cantidad}
        messages.success(request, 'Carrito actualizado.')

    _guardar_carrito(request, carrito)
    return redirect('tienda:ver_carrito')


# ─── Checkout / Confirmación ──────────────────────────────────────────────────

@login_required
def checkout(request):
    carrito = _obtener_carrito(request)

    if not carrito:
        messages.warning(request, 'Tu carrito está vacío.')
        return redirect('tienda:ver_carrito')

    # Validar stock y construir items
    items_validos = []
    total = 0

    for producto_id, datos in carrito.items():
        try:
            producto = Producto.objects.get(pk=producto_id, disponible=True)
            cantidad = datos['cantidad']
            if cantidad > producto.stock:
                messages.error(
                    request,
                    f'Stock insuficiente para "{producto.nombre}". '
                    f'Disponible: {producto.stock}.'
                )
                return redirect('tienda:ver_carrito')
            subtotal = producto.precio * cantidad
            total += subtotal
            items_validos.append({
                'producto': producto,
                'cantidad': cantidad,
                'precio_unitario': producto.precio,
                'subtotal': subtotal,
            })
        except Producto.DoesNotExist:
            pass

    if request.method == 'POST':
        return _confirmar_compra(request, items_validos, total)

    return render(request, 'tienda/checkout.html', {
        'items': items_validos,
        'total': total,
    })


@transaction.atomic
def _confirmar_compra(request, items_validos, total):
    """Persiste la orden y descuenta stock."""
    orden = Orden.objects.create(
        usuario=request.user,
        total=total,
        direccion_envio=request.POST.get('direccion', '').strip(),
    )

    for item in items_validos:
        ItemOrden.objects.create(
            orden=orden,
            producto=item['producto'],
            cantidad=item['cantidad'],
            precio_unitario=item['precio_unitario'],
        )
        # Descontar stock
        Producto.objects.filter(pk=item['producto'].pk).update(
            stock=item['producto'].stock - item['cantidad']
        )

    # Limpiar carrito
    request.session['carrito'] = {}
    request.session.modified = True

    messages.success(
        request,
        f'¡Compra confirmada! Tu orden #{orden.pk} fue registrada exitosamente.'
    )
    return redirect('tienda:confirmacion_orden', pk=orden.pk)


@login_required
def confirmacion_orden(request, pk):
    orden = get_object_or_404(Orden, pk=pk, usuario=request.user)
    return render(request, 'tienda/confirmacion_orden.html', {'orden': orden})


@login_required
def mis_ordenes(request):
    ordenes = Orden.objects.filter(usuario=request.user).prefetch_related('items__producto')
    return render(request, 'tienda/mis_ordenes.html', {'ordenes': ordenes})


# ─── Administración de productos (staff) ──────────────────────────────────────

@login_required
@user_passes_test(es_admin, login_url='/')
def admin_productos(request):
    productos = Producto.objects.select_related('categoria').all()
    return render(request, 'tienda/admin/productos.html', {'productos': productos})


@login_required
@user_passes_test(es_admin, login_url='/')
def admin_crear_producto(request):
    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES)
        if form.is_valid():
            producto = form.save()
            messages.success(request, f'Producto "{producto.nombre}" creado exitosamente.')
            return redirect('tienda:admin_productos')
        else:
            messages.error(request, 'Corrige los errores del formulario.')
    else:
        form = ProductoForm()

    return render(request, 'tienda/admin/form_producto.html', {
        'form': form,
        'titulo': 'Crear Producto',
        'accion': 'Crear',
    })


@login_required
@user_passes_test(es_admin, login_url='/')
def admin_editar_producto(request, pk):
    producto = get_object_or_404(Producto, pk=pk)

    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES, instance=producto)
        if form.is_valid():
            form.save()
            messages.success(request, f'Producto "{producto.nombre}" actualizado.')
            return redirect('tienda:admin_productos')
        else:
            messages.error(request, 'Corrige los errores del formulario.')
    else:
        form = ProductoForm(instance=producto)

    return render(request, 'tienda/admin/form_producto.html', {
        'form': form,
        'producto': producto,
        'titulo': f'Editar: {producto.nombre}',
        'accion': 'Guardar cambios',
    })


@login_required
@user_passes_test(es_admin, login_url='/')
def admin_eliminar_producto(request, pk):
    producto = get_object_or_404(Producto, pk=pk)

    if request.method == 'POST':
        nombre = producto.nombre
        producto.delete()
        messages.success(request, f'Producto "{nombre}" eliminado.')
        return redirect('tienda:admin_productos')

    return render(request, 'tienda/admin/confirmar_eliminar.html', {
        'producto': producto,
    })
