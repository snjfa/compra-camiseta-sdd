"""
compra_validator.py
Módulo: Validador de compra de camiseta en tienda de ropa
Paradigma: Spec-Driven Development (SDD)
Spec versión: 1.0
Requisitos cubiertos: REQ-01 al REQ-06
"""

from decimal import Decimal
from datetime import datetime
from zoneinfo import ZoneInfo

ZONA_CR = ZoneInfo("America/Costa_Rica")

TALLAS_VALIDAS = {"XS", "S", "M", "L", "XL", "XXL"}
PRECIO_MINIMO = Decimal("1000")          # ₡1.000 mínimo por camiseta
PRECIO_MAXIMO = Decimal("50000")         # ₡50.000 máximo por camiseta
CANTIDAD_MAXIMA = 10                     # máximo 10 unidades por compra
MONTO_TARJETA_MINIMO = Decimal("5000")  # tarjeta solo si monto >= ₡5.000
HORA_APERTURA = 8                        # 08:00
HORA_CIERRE = 21                         # 21:00 (exclusive → hasta 20:59:59)

METODOS_PAGO_VALIDOS = {"efectivo", "tarjeta", "sinpe"}


def validar_compra_camiseta(compra: dict) -> dict:
    """
    Valida si la compra de una camiseta puede procesarse.

    Parámetros
    ----------
    compra : dict con claves:
        - talla          : str     — talla de la camiseta (XS/S/M/L/XL/XXL)
        - cantidad       : int     — unidades a comprar (1–10)
        - precio_unitario: Decimal — precio por camiseta en colones
        - metodo_pago    : str     — "efectivo", "tarjeta" o "sinpe"
        - timestamp      : datetime — hora de la compra (tz-aware en CR)
        - cliente_mayor  : bool    — True si el cliente tiene 18+ años

    Retorna
    -------
    dict
        {"ok": False, "error": "<CODIGO_ERROR>"}  — si la compra es rechazada
        {"ok": True,  "codigo": "APROBADO", "total": Decimal} — si todo pasa
    """

    talla: str           = compra["talla"]
    cantidad: int        = compra["cantidad"]
    precio_unitario: Decimal = compra["precio_unitario"]
    metodo_pago: str     = compra["metodo_pago"]
    timestamp: datetime  = compra["timestamp"]
    cliente_mayor: bool  = compra["cliente_mayor"]

    # REQ-01: talla inválida
    if talla not in TALLAS_VALIDAS:
        return {"ok": False, "error": "TALLA_INVALIDA"}

    # REQ-02: cantidad fuera de rango
    if not isinstance(cantidad, int) or cantidad < 1 or cantidad > CANTIDAD_MAXIMA:
        return {"ok": False, "error": "CANTIDAD_INVALIDA"}

    # REQ-03: precio fuera del rango permitido
    if precio_unitario < PRECIO_MINIMO or precio_unitario > PRECIO_MAXIMO:
        return {"ok": False, "error": "PRECIO_INVALIDO"}

    # REQ-04: método de pago inválido
    if metodo_pago not in METODOS_PAGO_VALIDOS:
        return {"ok": False, "error": "METODO_PAGO_INVALIDO"}

    # REQ-05: tarjeta solo para montos >= ₡5.000
    total = precio_unitario * cantidad
    if metodo_pago == "tarjeta" and total < MONTO_TARJETA_MINIMO:
        return {"ok": False, "error": "MONTO_MINIMO_TARJETA"}

    # REQ-06: tienda cerrada
    ts_cr = timestamp.astimezone(ZONA_CR) if timestamp.tzinfo else timestamp
    hora = ts_cr.hour
    if not (HORA_APERTURA <= hora < HORA_CIERRE):
        return {"ok": False, "error": "TIENDA_CERRADA"}

    # REQ-07: cliente menor de edad (no puede comprar sin autorización)
    if not cliente_mayor:
        return {"ok": False, "error": "CLIENTE_MENOR_EDAD"}

    # REQ-08: aprobado
    return {"ok": True, "codigo": "APROBADO", "total": total}
