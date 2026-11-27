"""Carga el catálogo de EJEMPLO de la tienda de tenis por pedido.

Uso:  .venv/bin/python seed.py

Carga 8 tenis de ejemplo con marcas, modelos y precios en MXN.
TODO ES DE EJEMPLO: no es el inventario real de Diego, ni sus precios,
ni sus modelos. El catálogo real se carga desde el panel de administración
(/admin) agregando, editando o eliminando tenis, o borrando estos ejemplos.

Los tenis de ejemplo llevan es_ejemplo = 1 y la tienda muestra un aviso
"Catálogo de ejemplo" mientras queden tenis de ejemplo.
"""

import time

from app import app, init_db, get_db

# (marca, modelo, descripción, precio MXN, tallas MX, color del mosaico)
EJEMPLOS = [
    ("Nike", "Air Max SC",
     "Clásico urbano con cámara de aire visible y suela de goma. Para uso diario.",
     1899, "25,26,27,28,29,30", "#e11d48"),
    ("Adidas", "Ultraboost Light",
     "Running con amortiguación ligera y parte superior tejida. Muy cómodo para caminar todo el día.",
     3299, "25,26,27,28,29", "#2563eb"),
    ("Jordan", "Air Jordan 1 Mid",
     "El clásico de básquetbol en corte medio. Piel sintética y suela de alto agarre.",
     4299, "26,27,28,29,30", "#dc2626"),
    ("Puma", "RS-X Reinvention",
     "Retro futurista con suela gruesa y detalles en colores. Estilo llamativo.",
     2199, "25,26,27,28,29,30", "#f59e0b"),
    ("New Balance", "574 Classic",
     "El 574 de siempre: gamuza y malla, suela ENCAP. Cómodo y duradero.",
     2499, "25,26,27,28,29", "#16a34a"),
    ("Vans", "Old Skool",
     "La silueta skate más famosa: lona y gamuza con la franja lateral.",
     1599, "25,26,27,28,29,30", "#0f172a"),
    ("Converse", "Chuck Taylor All Star",
     "El Chuck de lona alta. Un básico que combina con todo.",
     1399, "25,26,27,28,29,30", "#7c3aed"),
    ("Reebok", "Classic Leather",
     "Piel suave, suela de goma y perfil bajo. Clásico de los 80.",
     1799, "25,26,27,28,29", "#0891b2"),
]

with app.app_context():
    init_db()
    db = get_db()
    ahora = int(time.time() * 1000)
    for marca, modelo, desc, precio, tallas, color in EJEMPLOS:
        existe = db.execute(
            "SELECT id FROM tenis WHERE marca = ? AND modelo = ?",
            (marca, modelo),
        ).fetchone()
        if existe:
            continue
        db.execute(
            "INSERT INTO tenis (marca, modelo, descripcion, precio, tallas,"
            " color, activo, es_ejemplo, created_at)"
            " VALUES (?, ?, ?, ?, ?, ?, 1, 1, ?)",
            (marca, modelo, desc, precio, tallas, color, ahora),
        )
    db.commit()
    n = db.execute("SELECT COUNT(*) AS n FROM tenis").fetchone()["n"]
    print(f"Catálogo de ejemplo cargado: {n} tenis. Abre http://127.0.0.1:5000")
