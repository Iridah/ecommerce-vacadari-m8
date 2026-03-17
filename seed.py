#!/usr/bin/env python
"""
seed.py — Carga datos iniciales en la base de datos de Vacadari E-Commerce.

Uso:
    python seed.py                  # SQLite (por defecto)
    python seed.py --db postgresql  # PostgreSQL

Para PostgreSQL, edita las variables DB_* al inicio del archivo.
"""

import os
import sys
import argparse
import django

# ─── Configuración PostgreSQL ─────────────────────────────────────────────────
PG_CONFIG = {
    'NAME':     'vacadari_ecommerce',
    'USER':     'postgres',
    'PASSWORD': 'postgres',
    'HOST':     'localhost',
    'PORT':     '5432',
}


def configurar_django(usar_postgresql: bool = False):
    """Configura Django con la BD elegida antes de importar modelos."""
    if usar_postgresql:
        os.environ['VACADARI_DB'] = 'postgresql'
        os.environ['PG_NAME']     = PG_CONFIG['NAME']
        os.environ['PG_USER']     = PG_CONFIG['USER']
        os.environ['PG_PASSWORD'] = PG_CONFIG['PASSWORD']
        os.environ['PG_HOST']     = PG_CONFIG['HOST']
        os.environ['PG_PORT']     = PG_CONFIG['PORT']

    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce_vacadari.settings')
    django.setup()


def crear_categorias():
    from tienda.models import Categoria
    datos = [
        ('Limpieza del Hogar',    'limpieza-hogar',    'Productos para mantener tu hogar impecable.'),
        ('Cocina y Comedor',      'cocina-comedor',     'Todo lo que necesitas en la cocina.'),
        ('Organización',          'organizacion',       'Cajas, estantes y soluciones de orden.'),
        ('Higiene Personal',      'higiene-personal',   'Cuidado e higiene para toda la familia.'),
        ('Decoración',            'decoracion',         'Dale vida y estilo a tu hogar.'),
        ('Ferretería Básica',     'ferreteria-basica',  'Herramientas y materiales esenciales.'),
        ('Jardín y Terraza',      'jardin-terraza',     'Productos para espacios al aire libre.'),
        ('Papelería y Oficina',   'papeleria-oficina',  'Material de escritorio y oficina.'),
    ]
    categorias = {}
    for nombre, slug, desc in datos:
        cat, created = Categoria.objects.get_or_create(
            slug=slug,
            defaults={'nombre': nombre, 'descripcion': desc, 'activa': True}
        )
        categorias[slug] = cat
        estado = 'CREADA' if created else 'ya existe'
        print(f'  Categoría [{estado}]: {nombre}')
    return categorias


def crear_productos(categorias):
    from tienda.models import Producto
    productos_data = [
        # (nombre, slug, desc, precio, stock, cat_slug)
        # ── Limpieza ──────────────────────────────────────────────────────────
        ('Trapeador Giratorio 360°', 'trapeador-giratorio-360',
         'Trapeador con centrifugadora manual. Ideal para pisos lisos y cerámicos.',
         8990, 45, 'limpieza-hogar'),
        ('Escoba y Recogedor Premium', 'escoba-recogedor-premium',
         'Escoba de cerdas suaves con recogedor anti-desborde.',
         4990, 60, 'limpieza-hogar'),
        ('Paños Multiuso x10', 'panos-multiuso-x10',
         'Paños de microfibra reutilizables, absorbentes y resistentes.',
         3490, 120, 'limpieza-hogar'),
        ('Balde Plástico 12 Litros', 'balde-plastico-12-litros',
         'Balde resistente con asa metálica reforzada.',
         2490, 80, 'limpieza-hogar'),
        # ── Cocina ────────────────────────────────────────────────────────────
        ('Juego de Bowls x4 Colores', 'juego-bowls-x4',
         'Bowls plásticos de distintos tamaños, apilables y livianos.',
         5990, 35, 'cocina-comedor'),
        ('Tabla para Picar Bambú', 'tabla-picar-bambu',
         'Tabla de bambú antideslizante. Resistente a la humedad.',
         6490, 28, 'cocina-comedor'),
        ('Escurridor de Platos Acero', 'escurridor-platos-acero',
         'Escurridor de platos en acero inoxidable con bandeja.',
         9990, 22, 'cocina-comedor'),
        ('Set Cubiertos 16 Piezas', 'set-cubiertos-16-piezas',
         'Set de cubiertos en acero inoxidable para 4 personas.',
         12990, 15, 'cocina-comedor'),
        # ── Organización ──────────────────────────────────────────────────────
        ('Caja Organizadora c/Tapa 30L', 'caja-organizadora-30l',
         'Caja plástica transparente con tapa segura. Apilable.',
         7490, 50, 'organizacion'),
        ('Organizador Cajón Ajustable', 'organizador-cajon-ajustable',
         'Separadores ajustables para cajones de cocina o closet.',
         4490, 65, 'organizacion'),
        ('Perchero de Pie 8 Ganchos', 'perchero-pie-8-ganchos',
         'Perchero metálico estable con 8 ganchos y base amplia.',
         14990, 12, 'organizacion'),
        # ── Higiene ───────────────────────────────────────────────────────────
        ('Dispensador de Jabón 500ml', 'dispensador-jabon-500ml',
         'Dispensador manual de jabón líquido, estilo nórdico.',
         3990, 90, 'higiene-personal'),
        ('Toallón de Baño Premium', 'toallon-bano-premium',
         'Toallón 100% algodón 500gsm, suave y altamente absorbente.',
         7990, 40, 'higiene-personal'),
        ('Neceser de Viaje Impermeable', 'neceser-viaje-impermeable',
         'Neceser compacto con compartimentos y material impermeable.',
         5490, 30, 'higiene-personal'),
        # ── Decoración ────────────────────────────────────────────────────────
        ('Portavelas Decorativo Set x3', 'portavelas-decorativo-x3',
         'Tres portavelas en vidrio de distintas alturas.',
         8490, 20, 'decoracion'),
        ('Marco Fotos 3 en 1', 'marco-fotos-3en1',
         'Marco triple para pared, tamaños 10x15 cm.',
         5990, 35, 'decoracion'),
        # ── Ferretería ────────────────────────────────────────────────────────
        ('Kit Herramientas 21 Piezas', 'kit-herramientas-21-piezas',
         'Set básico de herramientas en maletín plástico. Ideal para el hogar.',
         18990, 10, 'ferreteria-basica'),
        ('Cinta Adhesiva Doble Faz x3', 'cinta-doble-faz-x3',
         'Pack 3 cintas doble faz para montaje ligero.',
         2990, 100, 'ferreteria-basica'),
        # ── Jardín ────────────────────────────────────────────────────────────
        ('Regadera Plástica 2 Litros', 'regadera-plastica-2l',
         'Regadera liviana con cabezal desmontable.',
         3990, 45, 'jardin-terraza'),
        ('Maceta Colgante x2 Colores', 'maceta-colgante-x2',
         'Par de macetas plásticas colgantes con soporte.',
         4990, 55, 'jardin-terraza'),
        # ── Papelería ─────────────────────────────────────────────────────────
        ('Carpeta Archivadora A4 Negra', 'carpeta-archivadora-a4',
         'Carpeta con palanca doble, lomo 7cm. 300 hojas.',
         2490, 70, 'papeleria-oficina'),
        ('Block de Notas Adhesivas x4', 'block-notas-adhesivas-x4',
         'Pack 4 blocks de notas adhesivas, 100 hojas c/u, colores surtidos.',
         1990, 150, 'papeleria-oficina'),
    ]

    for nombre, slug, desc, precio, stock, cat_slug in productos_data:
        cat = categorias[cat_slug]
        prod, created = Producto.objects.get_or_create(
            slug=slug,
            defaults={
                'nombre': nombre,
                'descripcion': desc,
                'precio': precio,
                'stock': stock,
                'categoria': cat,
                'disponible': True,
            }
        )
        estado = 'CREADO' if created else 'ya existe'
        print(f'  Producto [{estado}]: {nombre} — ${precio:,}')


def crear_usuarios():
    from django.contrib.auth.models import User

    # ── Admin ─────────────────────────────────────────────────────────────────
    admin, created = User.objects.get_or_create(
        username='admin',
        defaults={
            'email':      'admin@vacadari.cl',
            'first_name': 'Administrador',
            'last_name':  'Vacadari',
            'is_staff':   True,
            'is_superuser': True,
        }
    )
    if created:
        admin.set_password('admin1234')
        admin.save()
        print('  Usuario [CREADO]: admin / admin1234  (ADMINISTRADOR)')
    else:
        print('  Usuario [ya existe]: admin')

    # ── Cliente ───────────────────────────────────────────────────────────────
    cliente, created = User.objects.get_or_create(
        username='cliente',
        defaults={
            'email':      'cliente@vacadari.cl',
            'first_name': 'Cliente',
            'last_name':  'Demo',
            'is_staff':   False,
            'is_superuser': False,
        }
    )
    if created:
        cliente.set_password('cliente1234')
        cliente.save()
        print('  Usuario [CREADO]: cliente / cliente1234  (CLIENTE)')
    else:
        print('  Usuario [ya existe]: cliente')


def main():
    parser = argparse.ArgumentParser(description='Seed de datos Vacadari E-Commerce')
    parser.add_argument(
        '--db', choices=['sqlite', 'postgresql'], default='sqlite',
        help='Base de datos objetivo (default: sqlite)'
    )
    args = parser.parse_args()

    usar_pg = args.db == 'postgresql'
    print(f'\n{"="*55}')
    print(f'  VACADARI E-COMMERCE — SEED')
    print(f'  Base de datos: {"PostgreSQL" if usar_pg else "SQLite"}')
    print(f'{"="*55}\n')

    configurar_django(usar_pg)

    print('► Creando categorías...')
    categorias = crear_categorias()

    print('\n► Creando productos...')
    crear_productos(categorias)

    print('\n► Creando usuarios de prueba...')
    crear_usuarios()

    from tienda.models import Categoria, Producto
    print(f'\n{"="*55}')
    print(f'  ✅ Seed completado exitosamente')
    print(f'  📦 Productos: {Producto.objects.count()}')
    print(f'  🏷️  Categorías: {Categoria.objects.count()}')
    print(f'{"="*55}')
    print('\n  CREDENCIALES DE PRUEBA:')
    print('  ┌─────────────────────────────────────────┐')
    print('  │ ADMIN    → admin    / admin1234          │')
    print('  │ CLIENTE  → cliente  / cliente1234        │')
    print('  └─────────────────────────────────────────┘\n')


if __name__ == '__main__':
    main()
