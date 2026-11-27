"""Pruebas de la tienda de tenis por pedido.

Uso: .venv/bin/python -m pytest tests/ -v
Usan una base SQLite temporal, no tocan la base real de la tienda.
"""

from decimal import Decimal

import pytest

import app as app_modulo
from pedidos import (
    calcular_total, formato_mxn, puede_cambiar, talla_disponible,
)


@pytest.fixture
def cliente(tmp_path):
    app_modulo.app.config["DATABASE"] = str(tmp_path / "prueba.db")
    app_modulo.app.config["TESTING"] = True
    with app_modulo.app.app_context():
        app_modulo.init_db()
        db = app_modulo.get_db()
        db.execute(
            "INSERT INTO tenis (marca, modelo, descripcion, precio, tallas,"
            " color, activo, es_ejemplo, created_at)"
            " VALUES ('Jordan', 'Air Jordan 1 Mid', 'Ejemplo', 4299,"
            " '26,27,28', '#dc2626', 1, 1, 1)"
        )
        db.execute(
            "INSERT INTO tenis (marca, modelo, descripcion, precio, tallas,"
            " color, activo, es_ejemplo, created_at)"
            " VALUES ('Vans', 'Old Skool', 'Ejemplo', 1599,"
            " '25,26,27,28,29,30', '#0f172a', 1, 1, 1)"
        )
        db.commit()
    yield app_modulo.app.test_client()


def test_calcular_total():
    assert calcular_total(4299, 1) == Decimal("4299.00")
    assert calcular_total(1599, 2) == Decimal("3198.00")
    assert formato_mxn(Decimal("4299.00")) == "$4,299.00"


def test_catalogo_muestra_tenis(cliente):
    r = cliente.get("/")
    assert r.status_code == 200
    assert "Air Jordan 1 Mid" in r.get_data(as_text=True)
    assert "Old Skool" in r.get_data(as_text=True)


def test_busqueda_por_modelo(cliente):
    r = cliente.get("/?q=Jordan")
    texto = r.get_data(as_text=True)
    assert "Air Jordan 1 Mid" in texto
    assert "Old Skool" not in texto


def test_filtro_por_marca_y_orden_precio(cliente):
    r = cliente.get("/?marca=Vans")
    texto = r.get_data(as_text=True)
    assert "Old Skool" in texto
    assert "Air Jordan 1 Mid" not in texto
    r = cliente.get("/?orden=precio_asc")
    texto = r.get_data(as_text=True)
    assert texto.index("Old Skool") < texto.index("Air Jordan 1 Mid")


def test_pedido_talla_valida(cliente):
    r = cliente.post(
        "/tenis/1/pedir",
        data={"talla": "27", "nombre": "Juan Pérez",
              "contacto": "@juanperez", "comentarios": ""},
        follow_redirects=True,
    )
    texto = r.get_data(as_text=True)
    assert r.status_code == 200
    assert "PED-" in texto
    assert "pendiente" in texto
    with app_modulo.app.app_context():
        db = app_modulo.get_db()
        pedido = db.execute("SELECT * FROM pedidos").fetchone()
        assert pedido is not None
        assert pedido["talla"] == "27"
        assert pedido["estado"] == "pendiente"
        assert float(pedido["total"]) == 4299.0


def test_pedido_talla_invalida_no_se_registra(cliente):
    r = cliente.post(
        "/tenis/1/pedir",
        data={"talla": "25", "nombre": "Juan Pérez",
              "contacto": "@juanperez", "comentarios": ""},
        follow_redirects=True,
    )
    assert "Elige una talla disponible" in r.get_data(as_text=True)
    with app_modulo.app.app_context():
        db = app_modulo.get_db()
        n = db.execute("SELECT COUNT(*) AS n FROM pedidos").fetchone()["n"]
        assert n == 0


def test_talla_disponible():
    assert talla_disponible("26,27,28", "27") is True
    assert talla_disponible("26,27,28", "25") is False


def test_cambio_estado_valido_e_invalido(cliente):
    # La regla: pendiente -> confirmado sí; confirmado -> entregado no.
    assert puede_cambiar("pendiente", "confirmado") is True
    assert puede_cambiar("confirmado", "entregado") is False
    assert puede_cambiar("entregado", "pendiente") is False
    assert puede_cambiar("pendiente", "inventado") is False

    cliente.post("/tenis/1/pedir",
                 data={"talla": "28", "nombre": "Ana", "contacto": "WhatsApp"})
    cliente.post("/admin/login", data={"password": "admin123"})
    r = cliente.post("/admin/pedidos/1/estado", data={"estado": "confirmado"},
                     follow_redirects=True)
    assert "ahora está confirmado" in r.get_data(as_text=True)
    r = cliente.post("/admin/pedidos/1/estado", data={"estado": "entregado"},
                     follow_redirects=True)
    assert "No se puede pasar de confirmado a entregado" in r.get_data(as_text=True)


def test_consulta_por_folio(cliente):
    cliente.post("/tenis/2/pedir",
                 data={"talla": "26", "nombre": "Luis", "contacto": "@luis"})
    with app_modulo.app.app_context():
        db = app_modulo.get_db()
        folio = db.execute("SELECT folio FROM pedidos").fetchone()["folio"]
    r = cliente.post("/consulta", data={"folio": folio}, follow_redirects=True)
    texto = r.get_data(as_text=True)
    assert "Old Skool" in texto
    assert "pendiente" in texto
    r = cliente.post("/consulta", data={"folio": "PED-2026-999"},
                     follow_redirects=True)
    assert "No encontramos el pedido" in r.get_data(as_text=True)
