"""Carga el catálogo REAL de la tienda de tenis por pedido de Diego.

Uso:  .venv/bin/python seed.py

Carga la mercancía real que Diego vende por pedido en su Instagram
@dsz_snkr: UN producto por cada colorway de las 7 publicaciones,
todos a precio fijo de $1,500 MXN + envío. Modelos, colorways
y tallas verificados en su Instagram el 2026-11-26 (ver
../catalogo-real.md).

Total: 34 productos (5 Jordan Retro 4/5, 5 NB ABZORB 2000, 4 NB 9060,
5 Nike AF1, 2 UGG Tazz Platform, 8 Jordan 13, 5 On Cloud).

Los tenis reales llevan es_ejemplo = 0, así que la tienda ya no muestra
el aviso "Catálogo de ejemplo". El script también borra de la base los
tenis de ejemplo antiguos (es_ejemplo = 1) y los 7 productos agrupados
por modelo de la versión anterior, para que el catálogo sea solo por
colorway.

NOTA: las tallas del Air Jordan Retro 4 y 5 NO estaban publicadas en
Instagram; se pusieron 25-29 (igual que el Jordan 13) como suposición.
Diego debe confirmarlas o corregirlas.

Para agregar, editar o eliminar tenis se usa el panel de administración
(/admin).
"""

import time

from app import app, init_db, get_db

SUFIJO = (" Sobre pedido. Precio fijo $1,500 + envío. Aparta con 50% de"
          " anticipo. Entregas personales en Zamora, Tangancícuaro y"
          " Chilchota.")

# (marca, modelo, descripción, precio MXN, tallas MX, color del mosaico)
# Un producto por colorway. Modelo = modelo base + colorway.
REALES = [
    # 1. Jordan Air Jordan Retro 4 y 5 (tallas supuestas 25-29, ver NOTA)
    ("Jordan", "Air Jordan Retro 4 y 5 - Air Jordan 4 Negro/Rojo",
     "Air Jordan 4 Negro/Rojo." + SUFIJO, 1500, "25,26,27,28,29", "#dc2626"),
    ("Jordan", "Air Jordan Retro 4 y 5 - Air Jordan 4 Blanco/Negro/Rojo",
     "Air Jordan 4 Blanco/Negro/Rojo." + SUFIJO, 1500, "25,26,27,28,29", "#dc2626"),
    ("Jordan", "Air Jordan Retro 4 y 5 - Air Jordan 4 Blanco/Rojo",
     "Air Jordan 4 Blanco/Rojo." + SUFIJO, 1500, "25,26,27,28,29", "#dc2626"),
    ("Jordan", "Air Jordan Retro 4 y 5 - Air Jordan 4 Gris Gamuza",
     "Air Jordan 4 Gris Gamuza." + SUFIJO, 1500, "25,26,27,28,29", "#dc2626"),
    ("Jordan", "Air Jordan Retro 4 y 5 - Air Jordan 5 Blanco/Gris/Azul",
     "Air Jordan 5 Blanco/Gris/Azul." + SUFIJO, 1500, "25,26,27,28,29", "#dc2626"),
    # 2. New Balance ABZORB 2000 (unisex, 23-29)
    ("New Balance", "ABZORB 2000 - Plata/Gris Metálico",
     "Plata/Gris Metálico. Unisex." + SUFIJO, 1500, "23,24,25,26,27,28,29", "#6b7280"),
    ("New Balance", "ABZORB 2000 - Blanco",
     "Blanco. Unisex." + SUFIJO, 1500, "23,24,25,26,27,28,29", "#6b7280"),
    ("New Balance", "ABZORB 2000 - Gris/Lila Metálico",
     "Gris/Lila Metálico. Unisex." + SUFIJO, 1500, "23,24,25,26,27,28,29", "#6b7280"),
    ("New Balance", "ABZORB 2000 - Gris Oscuro/Negro",
     "Gris Oscuro/Negro. Unisex." + SUFIJO, 1500, "23,24,25,26,27,28,29", "#6b7280"),
    ("New Balance", "ABZORB 2000 - Rosa/Vino",
     "Rosa/Vino. Unisex." + SUFIJO, 1500, "23,24,25,26,27,28,29", "#6b7280"),
    # 3. New Balance 9060 (unisex, 22.5-26)
    ("New Balance", "9060 - Beige/Crema con N Turquesa",
     "Beige/Crema con N Turquesa. Unisex." + SUFIJO, 1500,
     "22.5,23,23.5,24,24.5,25,25.5,26", "#16a34a"),
    ("New Balance", "9060 - Blanco/Crema con N Negra",
     "Blanco/Crema con N Negra. Unisex." + SUFIJO, 1500,
     "22.5,23,23.5,24,24.5,25,25.5,26", "#16a34a"),
    ("New Balance", "9060 - Café/Taupe",
     "Café/Taupe. Unisex." + SUFIJO, 1500,
     "22.5,23,23.5,24,24.5,25,25.5,26", "#16a34a"),
    ("New Balance", "9060 - Gris/Azul Claro",
     "Gris/Azul Claro. Unisex." + SUFIJO, 1500,
     "22.5,23,23.5,24,24.5,25,25.5,26", "#16a34a"),
    # 4. Nike Air Force 1 (ediciones y colaboraciones, con caja y extras)
    ("Nike", "Air Force 1 - AF1 x UNDEFEATED Beige/Negro",
     "AF1 x UNDEFEATED Beige/Negro. Edición/colaboración, incluye caja"
     " y extras." + SUFIJO, 1500, "25,26,27,28,29", "#2563eb"),
    ("Nike", "Air Force 1 - AF1 Gris Gamuza con Suela Negra",
     "AF1 Gris Gamuza con Suela Negra. Edición/colaboración, incluye"
     " caja y extras." + SUFIJO, 1500, "25,26,27,28,29", "#2563eb"),
    ("Nike", "Air Force 1 - AF1 x Stüssy Blanco/Negro/Gris",
     "AF1 x Stüssy Blanco/Negro/Gris. Edición/colaboración, incluye"
     " caja y extras." + SUFIJO, 1500, "25,26,27,28,29", "#2563eb"),
    ("Nike", "Air Force 1 - AF1 Negro/Blanco con Suela Azul",
     "AF1 Negro/Blanco con Suela Azul. Edición/colaboración, incluye"
     " caja y extras." + SUFIJO, 1500, "25,26,27,28,29", "#2563eb"),
    ("Nike", "Air Force 1 - AF1 Azul/Blanco",
     "AF1 Azul/Blanco. Edición/colaboración, incluye caja y extras."
     + SUFIJO, 1500, "25,26,27,28,29", "#2563eb"),
    # 5. UGG Tazz Platform (22-26). Solo 2 colorways: la 3a foto es un
    # detalle del beige con costura vino, no un colorway distinto.
    ("UGG", "Tazz Platform - Beige",
     "Beige." + SUFIJO, 1500, "22,22.5,23,23.5,24,24.5,25,25.5,26", "#f59e0b"),
    ("UGG", "Tazz Platform - Taupe/Grisáceo",
     "Taupe/Grisáceo." + SUFIJO, 1500, "22,22.5,23,23.5,24,24.5,25,25.5,26", "#f59e0b"),
    # 6. Jordan Air Jordan 13 (25-29)
    ("Jordan", "Air Jordan 13 - Azul/Negro",
     "Azul/Negro." + SUFIJO, 1500, "25,26,27,28,29", "#0f172a"),
    ("Jordan", "Air Jordan 13 - Blanco/Azul Marino",
     "Blanco/Azul Marino." + SUFIJO, 1500, "25,26,27,28,29", "#0f172a"),
    ("Jordan", "Air Jordan 13 - Blanco/Gris/Rojo",
     "Blanco/Gris/Rojo." + SUFIJO, 1500, "25,26,27,28,29", "#0f172a"),
    ("Jordan", "Air Jordan 13 - Blanco/Azul Claro",
     "Blanco/Azul Claro." + SUFIJO, 1500, "25,26,27,28,29", "#0f172a"),
    ("Jordan", "Air Jordan 13 - Negro/Blanco/Rojo",
     "Negro/Blanco/Rojo." + SUFIJO, 1500, "25,26,27,28,29", "#0f172a"),
    ("Jordan", "Air Jordan 13 - Negro/Turquesa",
     "Negro/Turquesa." + SUFIJO, 1500, "25,26,27,28,29", "#0f172a"),
    ("Jordan", "Air Jordan 13 - Blanco/Rojo",
     "Blanco/Rojo." + SUFIJO, 1500, "25,26,27,28,29", "#0f172a"),
    ("Jordan", "Air Jordan 13 - Blanco/Negro",
     "Blanco/Negro." + SUFIJO, 1500, "25,26,27,28,29", "#0f172a"),
    # 7. On Cloud (25-29)
    ("On", "Cloud - Negro Total",
     "Negro Total." + SUFIJO, 1500, "25,26,27,28,29", "#0891b2"),
    ("On", "Cloud - Gris/Beige",
     "Gris/Beige." + SUFIJO, 1500, "25,26,27,28,29", "#0891b2"),
    ("On", "Cloud - Beige con Rosa",
     "Beige con Rosa." + SUFIJO, 1500, "25,26,27,28,29", "#0891b2"),
    ("On", "Cloud - Café/Moca",
     "Café/Moca." + SUFIJO, 1500, "25,26,27,28,29", "#0891b2"),
    ("On", "Cloud - Blanco/Plata",
     "Blanco/Plata." + SUFIJO, 1500, "25,26,27,28,29", "#0891b2"),
]

# Los 7 productos agrupados por modelo de la versión anterior (se borran
# para que el catálogo quede solo por colorway).
AGRUPADOS_VIEJOS = [
    ("Jordan", "Air Jordan Retro 4 y 5"),
    ("New Balance", "ABZORB 2000"),
    ("New Balance", "9060"),
    ("Nike", "Air Force 1"),
    ("UGG", "Tazz Platform"),
    ("Jordan", "Air Jordan 13"),
    ("On", "Cloud"),
]

with app.app_context():
    init_db()
    db = get_db()
    # Borra los tenis de ejemplo antiguos para que el catálogo sea 100% real.
    borrados = db.execute("DELETE FROM tenis WHERE es_ejemplo = 1")
    db.commit()
    if borrados.rowcount:
        print(f"Se borraron {borrados.rowcount} tenis de ejemplo antiguos.")
    # Borra los 7 productos agrupados de la versión anterior.
    borrados_agrupados = 0
    for marca, modelo in AGRUPADOS_VIEJOS:
        cur = db.execute(
            "DELETE FROM tenis WHERE marca = ? AND modelo = ?",
            (marca, modelo),
        )
        borrados_agrupados += cur.rowcount
    db.commit()
    if borrados_agrupados:
        print(f"Se borraron {borrados_agrupados} productos agrupados viejos.")
    ahora = int(time.time() * 1000)
    for marca, modelo, desc, precio, tallas, color in REALES:
        existe = db.execute(
            "SELECT id FROM tenis WHERE marca = ? AND modelo = ?",
            (marca, modelo),
        ).fetchone()
        if existe:
            continue
        db.execute(
            "INSERT INTO tenis (marca, modelo, descripcion, precio, tallas,"
            " color, activo, es_ejemplo, created_at)"
            " VALUES (?, ?, ?, ?, ?, ?, 1, 0, ?)",
            (marca, modelo, desc, precio, tallas, color, ahora),
        )
    db.commit()
    n = db.execute("SELECT COUNT(*) AS n FROM tenis").fetchone()["n"]
    print(f"Catálogo real cargado: {n} tenis. Abre http://127.0.0.1:5000")
