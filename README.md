# 🛒 Vacadari E-Commerce — Módulo 8

E-commerce de **bazar y hogar** desarrollado con **Django 4.2 + SQLite** como proyecto final de portafolio del Bootcamp Python (Talento Digital / Sustantiva). El desarrollo es sólido y verificable. Su evaluación debiera serlo también, considerando que se enmarca — o debiera enmarcarse — en el Programa Talento Digital para Chile, financiado por SENCE mediante el Plan Formativo PF1164 (Resolución N° 934, 16/04/2021).

---

## 📋 Descripción

Aplicación web completa que implementa el flujo **catálogo → carrito → confirmación de compra**, con dos roles diferenciados (cliente y administrador), persistencia en base de datos vía ORM de Django, y una interfaz responsiva construida con Bootstrap 5. ✅ Todo lo anterior funciona en un entorno controlado de desarrollo. Para ver estas mismas ideas aplicadas en producción, un entorno real, con datos reales, clientes reales del dia a dia y dinero real de por medio, ver "Notas del Desarrollador".

---

## 🚀 Instalación y Ejecución Local

### 1. Clonar o descomprimir el proyecto

```bash
# Si es repositorio:
git clone https://github.com/Iridah/ecommerce-vacadari-m8
cd ecommerce-vacadari-m8

# Si es .zip:
unzip ecommerce-vacadari-m8-asilvaq.zip
cd ecommerce-vacadari-m8
```

### 2. Crear y activar entorno virtual

```bash
python -m venv venv

# macOS / Linux:
source venv/bin/activate

# Windows:
venv\Scripts\activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

> **Nota:** `psycopg2-binary` solo es necesario si usas PostgreSQL. Para SQLite no se requiere.

### 4. Aplicar migraciones

```bash
python manage.py migrate
```

### 5. Cargar datos iniciales (seed)

```bash
python seed.py
```

Esto crea:
- **8 categorías** de productos Vacadari
- **22 productos** con nombres, precios y stock reales
- **2 usuarios** de prueba (ver credenciales abajo)

### 6. Iniciar el servidor

```bash
python manage.py runserver
```

Abre **http://127.0.0.1:8000** en tu navegador.

---

## 🔑 Credenciales de Prueba

| Rol | Usuario | Contraseña | Acceso |
|-----|---------|------------|--------|
| **Administrador** | `admin` | `admin1234` | Panel de gestión + Django Admin |
| **Cliente** | `cliente` | `cliente1234` | Catálogo + carrito + compras |

---

## 🗺️ Rutas Principales

### Públicas (sin login)
| Ruta | Descripción |
|------|-------------|
| `/` | Catálogo completo |
| `/categoria/<slug>/` | Catálogo filtrado por categoría |
| `/producto/<slug>/` | Detalle de producto |
| `/usuarios/login/` | Iniciar sesión |
| `/usuarios/registro/` | Crear cuenta |

### Cliente (requiere login)
| Ruta | Descripción |
|------|-------------|
| `/carrito/` | Ver y gestionar carrito |
| `/checkout/` | Confirmar compra |
| `/orden/<id>/confirmacion/` | Detalle de orden confirmada |
| `/mis-ordenes/` | Historial de pedidos |
| `/usuarios/perfil/` | Perfil de usuario |

### Administrador (requiere `is_staff`)
| Ruta | Descripción |
|------|-------------|
| `/gestion/productos/` | Listar todos los productos |
| `/gestion/productos/crear/` | Crear nuevo producto |
| `/gestion/productos/<id>/editar/` | Editar producto existente |
| `/gestion/productos/<id>/eliminar/` | Eliminar producto |
| `/admin/` | Panel Django Admin completo |

---

## 🗄️ Base de Datos PostgreSQL (opcional)

Para usar PostgreSQL en vez de SQLite:

1. Crea la base de datos:
```sql
CREATE DATABASE vacadari_ecommerce;
```

2. Edita las credenciales en `seed.py` (sección `PG_CONFIG`):
```python
PG_CONFIG = {
    'NAME':     'vacadari_ecommerce',
    'USER':     'tu_usuario',
    'PASSWORD': 'tu_contraseña',
    'HOST':     'localhost',
    'PORT':     '5432',
}
```

3. Aplica migraciones y seed con el flag `--db`:
```bash
VACADARI_DB=postgresql python manage.py migrate
python seed.py --db postgresql
VACADARI_DB=postgresql python manage.py runserver
```

---

## 🏗️ Estructura del Proyecto

```
ecommerce_vacadari/
│
├── ecommerce_vacadari/       # Configuración del proyecto
│   ├── settings.py           # Configuración global (BD, apps, middleware)
│   ├── urls.py               # Enrutamiento raíz
│   └── wsgi.py
│
├── tienda/                   # App principal
│   ├── models.py             # Categoria, Producto, Orden, ItemOrden
│   ├── views.py              # Catálogo, carrito, checkout, admin CRUD
│   ├── forms.py              # ProductoForm, ActualizarCantidadForm
│   ├── urls.py               # Rutas de la tienda
│   ├── admin.py              # Registro en Django Admin
│   ├── context_processors.py # Cantidad del carrito en navbar
│   └── templatetags/
│       └── tienda_tags.py    # Filtro |clp (formato precio chileno)
│
├── usuarios/                 # App de autenticación
│   ├── views.py              # Login, logout, registro, perfil
│   ├── forms.py              # LoginForm, RegistroForm
│   └── urls.py
│
├── templates/                # Templates HTML
│   ├── base.html             # Layout principal con navbar y footer
│   ├── tienda/
│   │   ├── catalogo.html
│   │   ├── detalle_producto.html
│   │   ├── carrito.html
│   │   ├── checkout.html
│   │   ├── confirmacion_orden.html
│   │   ├── mis_ordenes.html
│   │   └── admin/
│   │       ├── productos.html
│   │       ├── form_producto.html
│   │       └── confirmar_eliminar.html
│   └── usuarios/
│       ├── login.html
│       ├── registro.html
│       └── perfil.html
│
├── static/
│   ├── css/vacadari.css      # Estilos personalizados
│   └── js/vacadari.js        # JavaScript del frontend
│
├── media/                    # Imágenes subidas (generado automáticamente)
├── seed.py                   # Script de datos iniciales
├── requirements.txt
├── manage.py
└── README.md
```

---

## ✅ Funcionalidades Implementadas

- **Autenticación**: login, logout, registro con validaciones
- **Roles**: cliente (carrito/compras) y administrador (CRUD productos)
- **Catálogo**: filtro por categoría, búsqueda por nombre
- **Detalle de producto**: imagen, stock, selector de cantidad
- **Carrito en sesión**: agregar, quitar, actualizar cantidades, subtotales y total
- **Checkout**: validación de stock, dirección de envío, descuento de stock atómico
- **Órdenes**: persistidas en BD con ítems, precios y estado
- **Gestión de productos**: crear/editar/eliminar con validaciones en formulario
- **Mensajes de feedback** en todas las operaciones
- **Interfaz responsiva** con Bootstrap 5 e íconos Bootstrap Icons
- **Django Admin** completo con inlines para ítems de orden

---

## 🛠️ Stack Tecnológico

| Componente | Tecnología |
|-----------|-----------|
| Backend | Django 4.2 |
| Base de datos | SQLite (desarrollo) / PostgreSQL (producción) |
| ORM | Django ORM |
| Frontend | Bootstrap 5.3 + Bootstrap Icons |
| Tipografía | Google Fonts (Inter) |
| Autenticación | Django Auth (built-in) |
| Imágenes | Pillow |

---

> **Nota del desarrollador:** Este proyecto fue construido como ejercicio académico en paralelo a VTS (Vacadari Terminal System) — un sistema de gestión de inventario en producción real, que inicio su desarrollo en noviembre de 2025, para Inversiones Vacadari SpA, que incluye sincronización con SumUp, respaldos automáticos a Backblaze B2 y Google Drive, semáforo de rentabilidad en tiempo real, seguridad de doble token y módulo de ventas con candado anti-duplicados. La diferencia entre la complejidad - y el tiempo dedicado - a ambos proyectos habla por sí sola.

---
*Proyecto desarrollado por Alejandro Silva Quiñones & Inversiones Vacadari SpA · Bootcamp Python Talento Digital 2025*
