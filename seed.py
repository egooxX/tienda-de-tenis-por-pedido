"""Carga el catálogo REAL de la tienda de tenis por pedido de Diego.

Uso:  .venv/bin/python seed.py

Carga los 7 tenis reales que Diego vende por pedido en su Instagram
@dsz_snkr, todos a precio fijo de $1,500 MXN + envío. Modelos, colorways
y tallas verificados en su Instagram el 2026-11-26 (ver
../catalogo-real.md).

Los tenis reales llevan es_ejemplo = 0, así que la tienda ya no muestra
el aviso "Catálogo de ejemplo". El script también borra de la base los
tenis de ejemplo antiguos (es_ejemplo = 1) para que no queden mezclados.

Para agregar, editar o eliminar tenis se usa el panel de administración
(/admin).
"""

import time

from app import app, init_db, get_db

# (marca, modelo, descripción, precio MXN, tallas MX, color del mosaico)
REALES = [
    ("Jordan", "Air Jordan Retro 4 y 5",
     "5 colorways: Jordan 4 negro/rojo, blanco/negro/rojo,"
     " blanco/rojo, gris gamuza y Jordan 5 blanco/gris/azul."
     " Sobre pedido. Precio fijo $1,500 + envío. Aparta con 50% de"
     " anticipo. Entregas personales en Zamora, Tangancícuaro y Chilchota.",
     1500, "25,26,27,28,29", "#dc2626"),
    ("New Balance", "ABZORB 2000",
     "Unisex. Sobre pedido. 5 colorways: plata/gris metálico, blanco,"
     " gris/lila metálico, gris oscuro/negro y rosa/vino."
     " Sobre pedido. Precio fijo $1,500 + envío. Aparta con 50% de"
     " anticipo. Entregas personales en Zamora, Tangancícuaro y Chilchota.",
     1500, "23,24,25,26,27,28,29", "#6b7280"),
    ("New Balance", "9060",
     "Unisex. Sobre pedido. 4 colorways: beige/crema con N turquesa,"
     " blanco/crema con N negra, café/taupe y gris/azul claro."
     " Sobre pedido. Precio fijo $1,500 + envío. Aparta con 50% de"
     " anticipo. Entregas personales en Zamora, Tangancícuaro y Chilchota.",
     1500, "22.5,23,23.5,24,24.5,25,25.5,26", "#16a34a"),
    ("Nike", "Air Force 1",
     "Ediciones y colaboraciones, incluye caja y extras. Sobre pedido:"
     " AF1 x UNDEFEATED beige/negro, gris gamuza con suela negra,"
     " AF1 x Stüssy blanco/negro/gris, negro/blanco con suela azul y"
     " azul/blanco."
     " Sobre pedido. Precio fijo $1,500 + envío. Aparta con 50% de"
     " anticipo. Entregas personales en Zamora, Tangancícuaro y Chilchota.",
     1500, "25,26,27,28,29", "#2563eb"),
    ("UGG", "Tazz Platform",
     "Sobre pedido. 3 colorways: beige, taupe/grisáceo y beige con"
     " costura vino."
     " Sobre pedido. Precio fijo $1,500 + envío. Aparta con 50% de"
     " anticipo. Entregas personales en Zamora, Tangancícuaro y Chilchota.",
     1500, "22,22.5,23,23.5,24,24.5,25,25.5,26", "#f59e0b"),
    ("Jordan", "Air Jordan 13",
     "Sobre pedido. 8 colorways: azul/negro, blanco/azul marino,"
     " blanco/gris/rojo, blanco/azul claro, negro/blanco/rojo,"
     " negro/turquesa, blanco/rojo y blanco/negro."
     " Sobre pedido. Precio fijo $1,500 + envío. Aparta con 50% de"
     " anticipo. Entregas personales en Zamora, Tangancícuaro y Chilchota.",
     1500, "25,26,27,28,29", "#0f172a"),
    ("On", "Cloud",
     "Sobre pedido. 5 colorways: negro total, gris/beige, beige con rosa,"
     " café/moca y blanco/plata."
     " Sobre pedido. Precio fijo $1,500 + envío. Aparta con 50% de"
     " anticipo. Entregas personales en Zamora, Tangancícuaro y Chilchota.",
     1500, "25,26,27,28,29", "#0891b2"),
]

with app.app_context():
    init_db()
    db = get_db()
    # Borra los tenis de ejemplo antiguos para que el catálogo sea 100% real.
    borrados = db.execute("DELETE FROM tenis WHERE es_ejemplo = 1")
    db.commit()
    if borrados.rowcount:
        print(f"Se borraron {borrados.rowcount} tenis de ejemplo antiguos.")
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
