# Tienda de Tenis por Pedido

Proyecto de Diego Rodriguez Zamora (GitHub: egooxX).

Diego vende tenis por pedido, hoy solo por Instagram, con un proveedor en el
Mercado de San Juan. Esta tienda es su vitrina: el cliente ve el catálogo,
pide un modelo en su talla y Diego confirma disponibilidad y precio con su
proveedor antes de cobrar.

Stack: Python + Flask + SQLite. Sin frameworks de frontend pesados: HTML +
CSS propio. El dinero se maneja con `Decimal` para no perder centavos.

## Qué hace

- **Catálogo**: tenis con marca, modelo, descripción, precio en MXN y tallas
  MX (25–30). Filtros por marca, búsqueda por modelo y orden por precio.
- **Detalle de cada tenis** con sus tallas disponibles.
- **Pedido por encargo**: el cliente elige modelo + talla y deja nombre,
  contacto (Instagram o WhatsApp) y comentarios. El pedido queda registrado
  con folio (ej. `PED-2026-001`), fecha y estado inicial `pendiente`.
  La página de confirmación explica que Diego confirmará disponibilidad y
  precio con su proveedor.
- **Consulta de pedido por folio**: el cliente escribe su folio y ve el estado.
- **Panel de administración** (`/admin`): ver pedidos, cambiar estado
  (pendiente → confirmado → pagado → entregado, o cancelado), agregar /
  editar / eliminar tenis y ver un resumen con total de pedidos y ventas.

## Cómo correrla

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python seed.py   # opcional: carga el catálogo de ejemplo
.venv/bin/python app.py    # abre http://127.0.0.1:5000
```

Pruebas:

```bash
.venv/bin/python -m pytest tests/ -v
```

## Despliegue (Render, plan gratis)

El repo incluye `render.yaml` (Blueprint) y `gunicorn` en
`requirements.txt`. Para publicarla:

1. En https://dashboard.render.com: New -> Web Service -> Build and deploy
   from a Git repository -> `egooxX/tienda-de-tenis-por-pedido` (o "New from
   Blueprint" con `render.yaml`).
2. Antes del primer despliegue, define la variable de entorno
   `ADMIN_PASSWORD` con una clave fuerte (Environment -> Add Environment
   Variable). `SECRET_KEY` se genera sola.
3. El `buildCommand` corre `seed.py`, así que la tienda en vivo arranca
   con los 34 productos reales a $1,500. `seed.py` no borra pedidos.
4. El arranque es `gunicorn app:app --bind 0.0.0.0:$PORT`.

## Contraseña del panel de administración

Se configura con la variable de entorno `ADMIN_PASSWORD`. Por defecto es
`admin123` **solo para desarrollo**: cámbiala antes de publicar la tienda.

```bash
ADMIN_PASSWORD="una-clave-fuerte" .venv/bin/python app.py
```

## ⚠️ Catálogo de ejemplo

El catálogo que carga `seed.py` (8 tenis) es **de ejemplo**: no es el
inventario real de Diego, ni sus modelos ni sus precios reales. La tienda
muestra un aviso "Catálogo de ejemplo" mientras queden tenis de ejemplo.
Para poner el catálogo real, entra al panel de administración (`/admin`),
elimina los ejemplos y agrega los modelos reales con sus precios y tallas.

## Estructura de archivos

```
app.py             # aplicación Flask: rutas de tienda y de administración
pedidos.py         # lógica: totales con Decimal, tallas, estados y folios
schema.sql         # esquema SQLite (tenis y pedidos)
seed.py            # carga el catálogo de ejemplo
requirements.txt   # Flask y pytest
templates/         # HTML (Jinja2): catálogo, detalle, pedido, consulta, admin
static/style.css   # estilos propios
tests/             # pruebas con pytest (usan una base temporal)
instance/          # base de datos SQLite (se crea sola al arrancar)
```

## Estados de un pedido

`pendiente` → `confirmado` → `pagado` → `entregado` (o `cancelado` desde
pendiente, confirmado o pagado). Las transiciones no permitidas se rechazan.
Las ventas del resumen del panel suman los pedidos en `pagado` o `entregado`.
