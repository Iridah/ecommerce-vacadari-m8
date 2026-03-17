def carrito_cantidad(request):
    """Inyecta la cantidad total de ítems del carrito en todos los templates."""
    carrito = request.session.get('carrito', {})
    total_items = sum(datos.get('cantidad', 0) for datos in carrito.values())
    return {'carrito_cantidad': total_items}
