#!/usr/bin/env python
"""
seed_vts.py
Carga mercaderia real de VTS al ecommerce desde vts_export.csv.

REQUISITO PREVIO
    Haber corrido exportar_vts.py en VTS/mardum y copiado
    vts_export.csv a la raiz de este proyecto.

USO
    python seed_vts.py                   # SQLite
    python seed_vts.py --db postgresql   # PostgreSQL

    # Ruta de imagenes alternativa (si media de VTS no esta en el path default):
    python seed_vts.py --vts-media /ruta/a/VTS/media/productos

MAPEO VTS → ECOMMERCE
    AuditoriaVTS.producto       → Producto.nombre
    AuditoriaVTS.seccion        → Categoria.nombre
    AuditoriaVTS.precio_venta   → Producto.precio
    AuditoriaVTS.inventario_real→ Producto.stock
    AuditoriaVTS.variante       → Producto.descripcion
    AuditoriaVTS.imagen         → Producto.imagen  (copia el .webp)
    estado == 'activo'          → Producto.disponible = stock > 0
"""

import os
import sys
import csv
import shutil
import argparse
import unicodedata
import re
from pathlib import Path

# ─── CONFIGURACION ────────────────────────────────────────────────────────────

CSV_PATH = Path(__file__).parent / 'vts_export.csv'

# Directorio media/productos de VTS en mardum
# exportar_vts.py pone ahi los .webp (upload_to='productos/')
VTS_MEDIA_PRODUCTOS = Path('/home/asilvaq/Programacion/VTS/media/productos')

# PostgreSQL
PG_CONFIG = {
    'NAME':     'vacadari_ecommerce',
    'USER':     'postgres',
    'PASSWORD': 'postgres',
    'HOST':     'localhost',
    'PORT':     '5432',
}

# Columnas del CSV (generadas por exportar_vts.py)
COL_NOMBRE      = 'nombre'
COL_CATEGORIA   = 'categoria'
COL_PRECIO      = 'precio'
COL_STOCK       = 'stock'
COL_DESCRIPCION = 'descripcion'
COL_IMAGEN      = 'imagen'
COL_SKU_VTS     = 'sku_vts'      # referencia, no se usa en ecommerce


# ─── Django setup ─────────────────────────────────────────────────────────────

def configurar_django(usar_postgresql: bool = False) -> None:
    if usar_postgresql:
        os.environ['VACADARI_DB'] = 'postgresql'
        for k, v in PG_CONFIG.items():
            os.environ[f'PG_{k}'] = v
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce_vacadari.settings')
    import django
    django.setup()


# ─── Utilidades ───────────────────────────────────────────────────────────────

def slugify(texto: str) -> str:
    nfd = unicodedata.normalize('NFD', texto.lower().strip())
    sin_tildes = ''.join(c for c in nfd if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]+', '-', sin_tildes).strip('-')


def slug_unico(base: str, usados: set) -> str:
    candidato = slugify(base)
    n = 1
    while candidato in usados:
        candidato = f'{slugify(base)}-{n}'
        n += 1
    usados.add(candidato)
    return candidato


def limpiar_precio(valor) -> int:
    """
    VTS exporta precio_venta como entero CLP ('990', '1290', etc.)
    Acepta igual '$ 1.290' o '1290.00' por si acaso.
    """
    s = str(valor).replace('$', '').replace(' ', '').strip()
    # Formato CLP con punto separador de miles: '1.290' → '1290'
    if '.' in s and len(s.split('.')[-1]) == 3:
        s = s.replace('.', '')
    # Comma decimal: '1290,00' → '1290'
    elif ',' in s:
        s = s.split(',')[0]
    try:
        return max(1, int(float(s)))
    except (ValueError, TypeError):
        return 990


def copiar_imagen(nombre_archivo: str, media_destino: Path) -> str:
    """
    Copia nombre_archivo desde VTS_MEDIA_PRODUCTOS
    a media/productos del ecommerce.
    Retorna path relativo para ImageField o '' si falla.
    """
    if not nombre_archivo or not nombre_archivo.strip():
        return ''

    nombre = Path(nombre_archivo.strip()).name
    origen = VTS_MEDIA_PRODUCTOS / nombre

    if not origen.exists():
        return ''

    destino_dir = media_destino / 'productos'
    destino_dir.mkdir(parents=True, exist_ok=True)
    destino = destino_dir / nombre

    try:
        shutil.copy2(str(origen), str(destino))
        return f'productos/{nombre}'
    except Exception as e:
        print(f'    aviso imagen {nombre}: {e}')
        return ''


# ─── Seed ─────────────────────────────────────────────────────────────────────

def leer_csv() -> list:
    if not CSV_PATH.exists():
        print(f'\n  ERROR: no se encontro {CSV_PATH}')
        print('  Ejecuta primero:')
        print('    cd ~/Programacion/VTS && python exportar_vts.py')
        print('    cp ~/Programacion/VTS/vts_export.csv .')
        sys.exit(1)

    filas = []
    with open(CSV_PATH, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        cols = set(reader.fieldnames or [])

        faltantes = {COL_NOMBRE, COL_PRECIO} - cols
        if faltantes:
            print(f'\n  ERROR: columnas faltantes en CSV: {faltantes}')
            print(f'  Columnas encontradas: {sorted(cols)}')
            sys.exit(1)

        for fila in reader:
            if fila.get(COL_NOMBRE, '').strip():
                filas.append(fila)

    print(f'  CSV leido: {len(filas)} productos')
    return filas


def crear_categorias(filas: list) -> dict:
    """
    Las secciones de VTS se convierten directamente en categorias.
    Secciones conocidas: Abarrotes, Bebe, Boutique, Cuidado Personal,
    Electronica, Ferreteria, Libreria, Limpieza, Menaje
    """
    from tienda.models import Categoria

    nombres = sorted({
        (fila.get(COL_CATEGORIA) or 'General').strip()
        for fila in filas
    })

    slugs_usados = set(Categoria.objects.values_list('slug', flat=True))
    cats = {}

    for nombre in nombres:
        s = slug_unico(nombre, slugs_usados)
        cat, created = Categoria.objects.get_or_create(
            slug=s,
            defaults={'nombre': nombre, 'activa': True}
        )
        cats[nombre] = cat
        print(f'  {"CREADA   " if created else "ya existe"}: {nombre}')

    return cats


def crear_productos(filas: list, categorias: dict) -> tuple:
    from tienda.models import Producto
    from django.conf import settings

    media_root   = Path(settings.MEDIA_ROOT)
    slugs_usados = set(Producto.objects.values_list('slug', flat=True))

    creados = omitidos = imgs = 0

    for fila in filas:
        nombre      = fila.get(COL_NOMBRE, '').strip()
        cat_nombre  = (fila.get(COL_CATEGORIA) or 'General').strip()
        precio      = limpiar_precio(fila.get(COL_PRECIO, 0))
        stock       = max(0, int(fila.get(COL_STOCK, 0) or 0))
        descripcion = (fila.get(COL_DESCRIPCION) or '').strip()
        imagen_src  = (fila.get(COL_IMAGEN) or '').strip()

        # Enriquecer descripcion con SKU VTS como referencia discreta
        sku_vts = (fila.get(COL_SKU_VTS) or '').strip()
        if sku_vts and not descripcion:
            descripcion = f'Ref. {sku_vts}'
        elif sku_vts and descripcion:
            descripcion = f'{descripcion} — Ref. {sku_vts}'

        categoria = categorias.get(cat_nombre) or list(categorias.values())[0]

        imagen_dest = ''
        if imagen_src:
            imagen_dest = copiar_imagen(imagen_src, media_root)
            if imagen_dest:
                imgs += 1

        slug = slug_unico(nombre, slugs_usados)

        try:
            _, created = Producto.objects.get_or_create(
                slug=slug,
                defaults={
                    'nombre':      nombre,
                    'categoria':   categoria,
                    'precio':      precio,
                    'stock':       stock,
                    'descripcion': descripcion,
                    'imagen':      imagen_dest,
                    'disponible':  stock > 0,
                }
            )
            if created:
                creados += 1
                icono = '📷' if imagen_dest else '  '
                print(f'  {icono} {nombre[:46]:<46} ${precio:>8,}  stock {stock:>4}')
            else:
                omitidos += 1

        except Exception as e:
            print(f'  ERROR "{nombre}": {e}')
            omitidos += 1

    return creados, omitidos, imgs


def crear_usuarios() -> None:
    from django.contrib.auth.models import User

    for username, pwd, nombre, apellido, staff, su in [
        ('admin',   'admin1234',   'Administrador', 'Vacadari', True,  True),
        ('cliente', 'cliente1234', 'Cliente',       'Demo',     False, False),
    ]:
        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                'email':        f'{username}@vacadari.cl',
                'first_name':   nombre,
                'last_name':    apellido,
                'is_staff':     staff,
                'is_superuser': su,
            }
        )
        if created:
            user.set_password(pwd)
            user.save()
            rol = 'ADMIN  ' if staff else 'CLIENTE'
            print(f'  [{rol}] CREADO : {username} / {pwd}')
        else:
            print(f'  ya existe : {username}')


# ─── Main ──────────────────────────────────────────────────────────────────────

def main() -> None:
    global VTS_MEDIA_PRODUCTOS, CSV_PATH
    parser = argparse.ArgumentParser(
        description='Seed VTS → Vacadari Ecommerce',
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        '--db', choices=['sqlite', 'postgresql'], default='sqlite',
        help='BD destino (default: sqlite)',
    )
    parser.add_argument(
        '--vts-media', default=None,
        help='Ruta media/productos de VTS',
    )
    args = parser.parse_args()

    if args.vts_media:
        VTS_MEDIA_PRODUCTOS = Path(args.vts_media)

    usar_pg = args.db == 'postgresql'
    ancho   = 60

    print(f'\n{"=" * ancho}')
    print(f'  VACADARI ECOMMERCE — SEED DESDE VTS')
    print(f'  BD         : {"PostgreSQL" if usar_pg else "SQLite"}')
    print(f'  CSV        : {CSV_PATH}')
    print(f'  VTS media  : {VTS_MEDIA_PRODUCTOS}')
    print(f'{"=" * ancho}\n')

    configurar_django(usar_pg)

    print('► Leyendo CSV...')
    filas = leer_csv()

    print('\n► Categorias (secciones VTS)...')
    categorias = crear_categorias(filas)

    print('\n► Productos...')
    creados, omitidos, imgs = crear_productos(filas, categorias)

    print('\n► Usuarios...')
    crear_usuarios()

    from tienda.models import Categoria, Producto
    print(f'\n{"=" * ancho}')
    print(f'  OK  productos creados  : {creados}')
    print(f'  --  ya existian        : {omitidos}')
    print(f'  --  imagenes copiadas  : {imgs}')
    print(f'  --  categorias totales : {Categoria.objects.count()}')
    print(f'  --  productos totales  : {Producto.objects.count()}')
    print(f'{"=" * ancho}')
    print()
    print('  CREDENCIALES')
    print('  admin    / admin1234    (staff + superuser)')
    print('  cliente  / cliente1234')
    print()


if __name__ == '__main__':
    main()
