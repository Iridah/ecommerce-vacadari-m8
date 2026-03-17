from django.urls import path
from . import views

app_name = 'tienda'

urlpatterns = [
    # ── Catálogo público ──────────────────────────────────────────────────
    path('', views.catalogo, name='catalogo'),
    path('categoria/<slug:slug_categoria>/', views.catalogo, name='catalogo_categoria'),
    path('producto/<slug:slug>/', views.detalle_producto, name='detalle_producto'),

    # ── Carrito ───────────────────────────────────────────────────────────
    path('carrito/', views.ver_carrito, name='ver_carrito'),
    path('carrito/agregar/<int:producto_id>/', views.agregar_al_carrito, name='agregar_al_carrito'),
    path('carrito/quitar/<int:producto_id>/', views.quitar_del_carrito, name='quitar_del_carrito'),
    path('carrito/actualizar/<int:producto_id>/', views.actualizar_carrito, name='actualizar_carrito'),

    # ── Checkout ──────────────────────────────────────────────────────────
    path('checkout/', views.checkout, name='checkout'),
    path('orden/<int:pk>/confirmacion/', views.confirmacion_orden, name='confirmacion_orden'),
    path('mis-ordenes/', views.mis_ordenes, name='mis_ordenes'),

    # ── Admin de productos (staff) ────────────────────────────────────────
    path('gestion/productos/', views.admin_productos, name='admin_productos'),
    path('gestion/productos/crear/', views.admin_crear_producto, name='admin_crear_producto'),
    path('gestion/productos/<int:pk>/editar/', views.admin_editar_producto, name='admin_editar_producto'),
    path('gestion/productos/<int:pk>/eliminar/', views.admin_eliminar_producto, name='admin_eliminar_producto'),
]
