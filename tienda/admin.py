from django.contrib import admin
from .models import Categoria, Producto, Orden, ItemOrden


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'slug', 'activa']
    prepopulated_fields = {'slug': ('nombre',)}
    list_filter = ['activa']
    search_fields = ['nombre']


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'categoria', 'precio', 'stock', 'disponible', 'actualizado']
    list_filter = ['disponible', 'categoria']
    list_editable = ['precio', 'stock', 'disponible']
    prepopulated_fields = {'slug': ('nombre',)}
    search_fields = ['nombre', 'descripcion']
    date_hierarchy = 'creado'
    ordering = ['nombre']


class ItemOrdenInline(admin.TabularInline):
    model = ItemOrden
    raw_id_fields = ['producto']
    extra = 0
    readonly_fields = ['subtotal']

    def subtotal(self, obj):
        return f'${obj.subtotal():,.0f}'
    subtotal.short_description = 'Subtotal'


@admin.register(Orden)
class OrdenAdmin(admin.ModelAdmin):
    list_display = ['id', 'usuario', 'estado', 'total', 'creada']
    list_filter = ['estado', 'creada']
    search_fields = ['usuario__username', 'usuario__email']
    inlines = [ItemOrdenInline]
    readonly_fields = ['total', 'creada', 'actualizada']
    date_hierarchy = 'creada'
