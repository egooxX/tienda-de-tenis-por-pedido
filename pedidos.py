"""Lógica de pedidos de la tienda de tenis por pedido.

Proyecto de Diego Rodriguez Zamora (GitHub: egooxX).
Todo el dinero se maneja con Decimal para no perder centavos.
Las tallas son mexicanas (MX), de 25 a 30.
"""

from decimal import Decimal, ROUND_HALF_UP

TALLAS_VALIDAS = [str(t) for t in range(25, 31)]

ESTADOS = ["pendiente", "confirmado", "pagado", "entregado", "cancelado"]

# Transiciones permitidas entre estados de un pedido.
TRANSICIONES = {
    "pendiente": {"confirmado", "cancelado"},
    "confirmado": {"pagado", "cancelado"},
    "pagado": {"entregado", "cancelado"},
    "entregado": set(),
    "cancelado": set(),
}


def a_decimal(valor):
    """Convierte un precio (float, str o Decimal) a Decimal con 2 decimales."""
    return Decimal(str(valor)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def calcular_total(precio_unitario, cantidad=1):
    """Total de un pedido: precio x cantidad, en Decimal."""
    precio = a_decimal(precio_unitario)
    cantidad = int(cantidad)
    if cantidad < 1:
        raise ValueError("La cantidad debe ser al menos 1")
    return (precio * cantidad).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def formato_mxn(valor):
    """$1,899.00"""
    total = a_decimal(valor)
    return f"${total:,.2f}"


def parse_tallas(texto):
    """'25, 26, 27' -> ['25', '26', '27'] (solo tallas MX válidas, sin duplicados)."""
    tallas = []
    for parte in (texto or "").split(","):
        talla = parte.strip()
        if talla in TALLAS_VALIDAS and talla not in tallas:
            tallas.append(talla)
    return tallas


def tallas_a_texto(tallas):
    """['25', '26'] -> '25,26' para guardar en la base."""
    return ",".join(tallas)


def talla_disponible(tallas_texto, talla):
    """¿La talla pedida está entre las disponibles de este tenis?"""
    return str(talla).strip() in parse_tallas(tallas_texto)


def puede_cambiar(estado_actual, estado_nuevo):
    """¿La transición de estado está permitida?"""
    if estado_actual not in TRANSICIONES or estado_nuevo not in ESTADOS:
        return False
    return estado_nuevo in TRANSICIONES[estado_actual]


def siguiente_folio(db):
    """PED-2026-001, consecutivo por año."""
    from datetime import date

    anio = date.today().year
    fila = db.execute(
        "SELECT folio FROM pedidos WHERE folio LIKE ? ORDER BY id DESC LIMIT 1",
        (f"PED-{anio}-%",),
    ).fetchone()
    n = int(fila["folio"].rsplit("-", 1)[1]) + 1 if fila else 1
    return f"PED-{anio}-{n:03d}"
