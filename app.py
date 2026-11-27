"""Tienda de Tenis por Pedido — versión en Python (Flask).

Proyecto de Diego Rodriguez Zamora (GitHub: egooxX).
Diego vende tenis por pedido (hoy solo por Instagram, con un proveedor en
el Mercado de San Juan). Esta tienda es su vitrina: el cliente ve el
catálogo, pide un modelo en su talla y Diego confirma disponibilidad y
precio con su proveedor.

Qué hace:
- Catálogo con filtros por marca, búsqueda por modelo y orden por precio.
- Detalle de cada tenis y pedido por encargo con folio (PED-2026-001).
- Consulta de pedido por folio.
- Panel de administración: pedidos y estados, alta/baja/cambio de tenis,
  resumen de pedidos y ventas.

Uso:
    python -m venv .venv
    .venv/bin/pip install -r requirements.txt
    .venv/bin/python seed.py       # (opcional) carga el catálogo real de @dsz_snkr
    .venv/bin/python app.py        # abre http://127.0.0.1:5000

La contraseña del panel de administración se configura con la variable de
entorno ADMIN_PASSWORD. Por defecto es "admin123" SOLO para desarrollo:
cámbiala antes de publicar la tienda (ver README.md).
"""

import os
import secrets
import sqlite3
import time
from datetime import date

from flask import (
    Flask, g, redirect, render_template, request, session, url_for, flash,
)

from pedidos import (
    ESTADOS, calcular_total, formato_mxn, parse_tallas, puede_cambiar,
    siguiente_folio, talla_disponible, tallas_a_texto,
)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "tienda-tenis-dev")
app.config["DATABASE"] = os.path.join(app.instance_path, "tienda.db")
os.makedirs(app.instance_path, exist_ok=True)

ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin123")


# ---------------------------------------------------------------- base de datos
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    with app.open_resource("schema.sql") as f:
        db.executescript(f.read().decode("utf-8"))
    db.commit()


with app.app_context():
    init_db()


def ahora_ms():
    return int(time.time() * 1000)


def hay_ejemplos(db):
    fila = db.execute(
        "SELECT COUNT(*) AS n FROM tenis WHERE es_ejemplo = 1 AND activo = 1"
    ).fetchone()
    return fila["n"] > 0


# ---------------------------------------------------------------------- tienda
@app.route("/")
def catalogo():
    db = get_db()
    marca = request.args.get("marca", "").strip()
    busqueda = request.args.get("q", "").strip()
    orden = request.args.get("orden", "")
    sql = "SELECT * FROM tenis WHERE activo = 1"
    params = []
    if marca:
        sql += " AND marca = ?"
        params.append(marca)
    if busqueda:
        sql += " AND (modelo LIKE ? OR marca LIKE ?)"
        params += [f"%{busqueda}%"] * 2
    if orden == "precio_asc":
        sql += " ORDER BY precio ASC"
    elif orden == "precio_desc":
        sql += " ORDER BY precio DESC"
    else:
        sql += " ORDER BY marca, modelo"
    tenis = db.execute(sql, params).fetchall()
    marcas = db.execute(
        "SELECT DISTINCT marca FROM tenis WHERE activo = 1 ORDER BY marca"
    ).fetchall()
    return render_template(
        "catalogo.html", tenis=tenis, marcas=[m["marca"] for m in marcas],
        marca=marca, busqueda=busqueda, orden=orden,
        es_ejemplo=hay_ejemplos(db),
    )


@app.route("/tenis/<int:tenis_id>")
def detalle_tenis(tenis_id):
    db = get_db()
    tenis = db.execute(
        "SELECT * FROM tenis WHERE id = ? AND activo = 1", (tenis_id,)
    ).fetchone()
    if tenis is None:
        flash("Ese tenis no existe o ya no está disponible.", "error")
        return redirect(url_for("catalogo"))
    return render_template(
        "detalle.html", tenis=tenis, tallas=parse_tallas(tenis["tallas"]),
        es_ejemplo=hay_ejemplos(db),
    )


@app.route("/tenis/<int:tenis_id>/pedir", methods=["GET", "POST"])
def pedir(tenis_id):
    db = get_db()
    tenis = db.execute(
        "SELECT * FROM tenis WHERE id = ? AND activo = 1", (tenis_id,)
    ).fetchone()
    if tenis is None:
        flash("Ese tenis no existe o ya no está disponible.", "error")
        return redirect(url_for("catalogo"))
    tallas = parse_tallas(tenis["tallas"])

    if request.method == "POST":
        talla = request.form.get("talla", "").strip()
        nombre = request.form.get("nombre", "").strip()
        contacto = request.form.get("contacto", "").strip()
        comentarios = request.form.get("comentarios", "").strip()
        if not talla_disponible(tenis["tallas"], talla):
            flash("Elige una talla disponible para este modelo.", "error")
            return render_template("pedir.html", tenis=tenis, tallas=tallas)
        if not nombre or not contacto:
            flash("Escribe tu nombre y tu contacto (Instagram o WhatsApp).", "error")
            return render_template("pedir.html", tenis=tenis, tallas=tallas)
        total = calcular_total(tenis["precio"], 1)
        folio = siguiente_folio(db)
        cur = db.execute(
            """INSERT INTO pedidos
               (folio, tenis_id, modelo, marca, talla, precio_unitario,
                cantidad, total, cliente_nombre, cliente_contacto,
                comentarios, estado, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, 1, ?, ?, ?, ?, 'pendiente', ?, ?)""",
            (folio, tenis["id"], tenis["modelo"], tenis["marca"], talla,
             float(tenis["precio"]), float(total), nombre, contacto,
             comentarios, ahora_ms(), ahora_ms()),
        )
        db.commit()
        return redirect(url_for("confirmacion", folio=folio))

    return render_template("pedir.html", tenis=tenis, tallas=tallas)


@app.route("/pedido/<folio>")
def confirmacion(folio):
    db = get_db()
    pedido = db.execute("SELECT * FROM pedidos WHERE folio = ?", (folio,)).fetchone()
    if pedido is None:
        flash("No encontramos ese folio.", "error")
        return redirect(url_for("consulta"))
    return render_template("confirmacion.html", pedido=pedido)


@app.route("/consulta", methods=["GET", "POST"])
def consulta():
    pedido = None
    if request.method == "POST":
        folio = request.form.get("folio", "").strip().upper()
        if folio:
            db = get_db()
            pedido = db.execute(
                "SELECT * FROM pedidos WHERE folio = ?", (folio,)
            ).fetchone()
            if pedido is None:
                flash(f"No encontramos el pedido {folio}. Revisa el folio.", "error")
    return render_template("consulta.html", pedido=pedido)


# ------------------------------------------------------------- administración
def requiere_admin(func):
    from functools import wraps

    @wraps(func)
    def envuelta(*args, **kwargs):
        if not session.get("admin"):
            flash("Entra al panel de administración primero.", "error")
            return redirect(url_for("admin_login"))
        return func(*args, **kwargs)

    return envuelta


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        clave = request.form.get("password", "")
        if secrets.compare_digest(clave, ADMIN_PASSWORD):
            session["admin"] = True
            return redirect(url_for("admin_panel"))
        flash("Contraseña incorrecta.", "error")
    return render_template("admin_login.html")


@app.route("/admin/salir")
def admin_salir():
    session.pop("admin", None)
    return redirect(url_for("catalogo"))


@app.route("/admin")
@requiere_admin
def admin_panel():
    db = get_db()
    pedidos = db.execute("SELECT * FROM pedidos ORDER BY created_at DESC").fetchall()
    tenis = db.execute("SELECT * FROM tenis ORDER BY marca, modelo").fetchall()
    total_pedidos = len(pedidos)
    ventas = sum(
        float(p["total"]) for p in pedidos if p["estado"] in ("pagado", "entregado")
    )
    por_estado = {e: 0 for e in ESTADOS}
    for p in pedidos:
        por_estado[p["estado"]] += 1
    return render_template(
        "admin.html", pedidos=pedidos, tenis=tenis,
        total_pedidos=total_pedidos, ventas=ventas, por_estado=por_estado,
        estados=ESTADOS,
    )


@app.route("/admin/pedidos/<int:pedido_id>/estado", methods=["POST"])
@requiere_admin
def cambiar_estado(pedido_id):
    db = get_db()
    pedido = db.execute("SELECT * FROM pedidos WHERE id = ?", (pedido_id,)).fetchone()
    if pedido is None:
        flash("Pedido no encontrado.", "error")
        return redirect(url_for("admin_panel"))
    nuevo = request.form.get("estado", "")
    if puede_cambiar(pedido["estado"], nuevo):
        db.execute(
            "UPDATE pedidos SET estado = ?, updated_at = ? WHERE id = ?",
            (nuevo, ahora_ms(), pedido_id),
        )
        db.commit()
        flash(f"Pedido {pedido['folio']} ahora está {nuevo}.", "ok")
    else:
        flash(
            f"No se puede pasar de {pedido['estado']} a {nuevo}.", "error"
        )
    return redirect(url_for("admin_panel"))


@app.route("/admin/tenis/nuevo", methods=["GET", "POST"])
@requiere_admin
def nuevo_tenis():
    if request.method == "POST":
        marca = request.form.get("marca", "").strip()
        modelo = request.form.get("modelo", "").strip()
        if not marca or not modelo:
            flash("La marca y el modelo son obligatorios.", "error")
            return render_template("admin_tenis.html", tenis=None)
        db = get_db()
        db.execute(
            """INSERT INTO tenis
               (marca, modelo, descripcion, precio, tallas, color, activo,
                es_ejemplo, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, 0, ?)""",
            (marca, modelo, request.form.get("descripcion", "").strip(),
             float(request.form.get("precio", 0) or 0),
             tallas_a_texto(parse_tallas(request.form.get("tallas", ""))),
             request.form.get("color", "#3b82f6") or "#3b82f6",
             1 if request.form.get("activo") else 0, ahora_ms()),
        )
        db.commit()
        flash(f"{marca} {modelo} agregado al catálogo.", "ok")
        return redirect(url_for("admin_panel"))
    return render_template("admin_tenis.html", tenis=None)


@app.route("/admin/tenis/<int:tenis_id>/editar", methods=["GET", "POST"])
@requiere_admin
def editar_tenis(tenis_id):
    db = get_db()
    tenis = db.execute("SELECT * FROM tenis WHERE id = ?", (tenis_id,)).fetchone()
    if tenis is None:
        flash("Tenis no encontrado.", "error")
        return redirect(url_for("admin_panel"))
    if request.method == "POST":
        marca = request.form.get("marca", "").strip()
        modelo = request.form.get("modelo", "").strip()
        if not marca or not modelo:
            flash("La marca y el modelo son obligatorios.", "error")
            return render_template("admin_tenis.html", tenis=tenis)
        db.execute(
            """UPDATE tenis SET marca = ?, modelo = ?, descripcion = ?,
               precio = ?, tallas = ?, color = ?, activo = ? WHERE id = ?""",
            (marca, modelo, request.form.get("descripcion", "").strip(),
             float(request.form.get("precio", 0) or 0),
             tallas_a_texto(parse_tallas(request.form.get("tallas", ""))),
             request.form.get("color", "#3b82f6") or "#3b82f6",
             1 if request.form.get("activo") else 0, tenis_id),
        )
        db.commit()
        flash(f"{marca} {modelo} actualizado.", "ok")
        return redirect(url_for("admin_panel"))
    return render_template("admin_tenis.html", tenis=tenis)


@app.route("/admin/tenis/<int:tenis_id>/eliminar", methods=["POST"])
@requiere_admin
def eliminar_tenis(tenis_id):
    db = get_db()
    tenis = db.execute("SELECT * FROM tenis WHERE id = ?", (tenis_id,)).fetchone()
    if tenis:
        db.execute("DELETE FROM tenis WHERE id = ?", (tenis_id,))
        db.commit()
        flash(f"{tenis['marca']} {tenis['modelo']} eliminado del catálogo.", "ok")
    return redirect(url_for("admin_panel"))


@app.template_filter("mxn")
def filtro_mxn(valor):
    return formato_mxn(valor)


@app.template_filter("fecha")
def filtro_fecha(ms):
    from datetime import datetime

    return datetime.fromtimestamp(ms / 1000).strftime("%d/%m/%Y %H:%M")


if __name__ == "__main__":
    app.run(debug=True)
