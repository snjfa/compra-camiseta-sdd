"""
test_compra_validator.py
Tests para compra_validator — paradigma Spec-Driven Development (SDD)
Cobertura objetivo: 100% de ramas
Un test mínimo por cada REQ-01..REQ-08
"""

import pytest
from decimal import Decimal
from datetime import datetime
from zoneinfo import ZoneInfo

from compra_validator import validar_compra_camiseta

ZONA_CR = ZoneInfo("America/Costa_Rica")


# ─────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────

def ts_cr(hour: int, minute: int = 0) -> datetime:
    """Crea un datetime tz-aware en hora de Costa Rica."""
    return datetime(2024, 8, 10, hour, minute, tzinfo=ZONA_CR)


def compra_base(**overrides) -> dict:
    """Compra válida por defecto; se puede sobrescribir cualquier campo."""
    base = {
        "talla": "M",
        "cantidad": 2,
        "precio_unitario": Decimal("15000"),
        "metodo_pago": "efectivo",
        "timestamp": ts_cr(10),
        "cliente_mayor": True,
    }
    base.update(overrides)
    return base


# ─────────────────────────────────────────────
# REQ-01 — TALLA_INVALIDA
# ─────────────────────────────────────────────

class TestReq01TallaInvalida:

    @pytest.mark.parametrize("talla_mala", [
        "XXXL", "xs", "m", "Grande", "0", "", "Mediana"
    ])
    def test_talla_invalida_rechazada(self, talla_mala: str):
        result = validar_compra_camiseta(compra_base(talla=talla_mala))
        assert result == {"ok": False, "error": "TALLA_INVALIDA"}

    @pytest.mark.parametrize("talla_buena", ["XS", "S", "M", "L", "XL", "XXL"])
    def test_todas_las_tallas_validas_aceptadas(self, talla_buena: str):
        result = validar_compra_camiseta(compra_base(talla=talla_buena))
        assert result.get("error") != "TALLA_INVALIDA"


# ─────────────────────────────────────────────
# REQ-02 — CANTIDAD_INVALIDA
# ─────────────────────────────────────────────

class TestReq02CantidadInvalida:

    def test_cantidad_cero_rechazada(self):
        result = validar_compra_camiseta(compra_base(cantidad=0))
        assert result == {"ok": False, "error": "CANTIDAD_INVALIDA"}

    def test_cantidad_negativa_rechazada(self):
        result = validar_compra_camiseta(compra_base(cantidad=-1))
        assert result == {"ok": False, "error": "CANTIDAD_INVALIDA"}

    def test_cantidad_sobre_maximo_rechazada(self):
        result = validar_compra_camiseta(compra_base(cantidad=11))
        assert result == {"ok": False, "error": "CANTIDAD_INVALIDA"}

    def test_cantidad_uno_aceptada(self):
        result = validar_compra_camiseta(compra_base(cantidad=1))
        assert result.get("error") != "CANTIDAD_INVALIDA"

    def test_cantidad_maxima_aceptada(self):
        result = validar_compra_camiseta(compra_base(cantidad=10))
        assert result.get("error") != "CANTIDAD_INVALIDA"


# ─────────────────────────────────────────────
# REQ-03 — PRECIO_INVALIDO
# ─────────────────────────────────────────────

class TestReq03PrecioInvalido:

    def test_precio_bajo_minimo_rechazado(self):
        result = validar_compra_camiseta(compra_base(precio_unitario=Decimal("999")))
        assert result == {"ok": False, "error": "PRECIO_INVALIDO"}

    def test_precio_sobre_maximo_rechazado(self):
        result = validar_compra_camiseta(compra_base(precio_unitario=Decimal("50001")))
        assert result == {"ok": False, "error": "PRECIO_INVALIDO"}

    def test_precio_en_limite_minimo_aceptado(self):
        result = validar_compra_camiseta(compra_base(precio_unitario=Decimal("1000")))
        assert result.get("error") != "PRECIO_INVALIDO"

    def test_precio_en_limite_maximo_aceptado(self):
        result = validar_compra_camiseta(compra_base(precio_unitario=Decimal("50000")))
        assert result.get("error") != "PRECIO_INVALIDO"


# ─────────────────────────────────────────────
# REQ-04 — METODO_PAGO_INVALIDO
# ─────────────────────────────────────────────

class TestReq04MetodoPagoInvalido:

    @pytest.mark.parametrize("pago_malo", ["bitcoin", "cheque", "EFECTIVO", "", "credito"])
    def test_metodo_pago_invalido_rechazado(self, pago_malo: str):
        result = validar_compra_camiseta(compra_base(metodo_pago=pago_malo))
        assert result == {"ok": False, "error": "METODO_PAGO_INVALIDO"}

    @pytest.mark.parametrize("pago_bueno", ["efectivo", "tarjeta", "sinpe"])
    def test_metodos_validos_aceptados(self, pago_bueno: str):
        result = validar_compra_camiseta(compra_base(metodo_pago=pago_bueno))
        assert result.get("error") != "METODO_PAGO_INVALIDO"


# ─────────────────────────────────────────────
# REQ-05 — MONTO_MINIMO_TARJETA
# ─────────────────────────────────────────────

class TestReq05MontoMinimoTarjeta:

    def test_tarjeta_con_total_bajo_rechazada(self):
        # 1 camiseta × ₡2.000 = ₡2.000 → menor a ₡5.000
        result = validar_compra_camiseta(compra_base(
            cantidad=1,
            precio_unitario=Decimal("2000"),
            metodo_pago="tarjeta",
        ))
        assert result == {"ok": False, "error": "MONTO_MINIMO_TARJETA"}

    def test_tarjeta_con_total_exacto_aceptada(self):
        # 1 camiseta × ₡5.000 = ₡5.000 → exactamente el mínimo
        result = validar_compra_camiseta(compra_base(
            cantidad=1,
            precio_unitario=Decimal("5000"),
            metodo_pago="tarjeta",
        ))
        assert result.get("error") != "MONTO_MINIMO_TARJETA"

    def test_efectivo_sin_restriccion_de_monto(self):
        result = validar_compra_camiseta(compra_base(
            cantidad=1,
            precio_unitario=Decimal("1000"),
            metodo_pago="efectivo",
        ))
        assert result.get("error") != "MONTO_MINIMO_TARJETA"


# ─────────────────────────────────────────────
# REQ-06 — TIENDA_CERRADA
# ─────────────────────────────────────────────

class TestReq06TiendaCerrada:

    def test_compra_antes_apertura_rechazada(self):
        result = validar_compra_camiseta(compra_base(timestamp=ts_cr(7, 59)))
        assert result == {"ok": False, "error": "TIENDA_CERRADA"}

    def test_compra_despues_cierre_rechazada(self):
        result = validar_compra_camiseta(compra_base(timestamp=ts_cr(21, 0)))
        assert result == {"ok": False, "error": "TIENDA_CERRADA"}

    def test_compra_al_abrir_aceptada(self):
        result = validar_compra_camiseta(compra_base(timestamp=ts_cr(8, 0)))
        assert result.get("error") != "TIENDA_CERRADA"

    def test_compra_en_horario_normal_aceptada(self):
        result = validar_compra_camiseta(compra_base(timestamp=ts_cr(14, 30)))
        assert result.get("error") != "TIENDA_CERRADA"

    def test_compra_ultimo_minuto_aceptada(self):
        result = validar_compra_camiseta(compra_base(timestamp=ts_cr(20, 59)))
        assert result.get("error") != "TIENDA_CERRADA"


# ─────────────────────────────────────────────
# REQ-07 — CLIENTE_MENOR_EDAD
# ─────────────────────────────────────────────

class TestReq07ClienteMenorEdad:

    def test_menor_de_edad_rechazado(self):
        result = validar_compra_camiseta(compra_base(cliente_mayor=False))
        assert result == {"ok": False, "error": "CLIENTE_MENOR_EDAD"}

    def test_mayor_de_edad_aceptado(self):
        result = validar_compra_camiseta(compra_base(cliente_mayor=True))
        assert result.get("error") != "CLIENTE_MENOR_EDAD"


# ─────────────────────────────────────────────
# REQ-08 — APROBADO (happy path)
# ─────────────────────────────────────────────

class TestReq08Aprobado:

    def test_compra_basica_aprobada(self):
        result = validar_compra_camiseta(compra_base())
        assert result == {"ok": True, "codigo": "APROBADO", "total": Decimal("30000")}

    def test_total_calculado_correctamente(self):
        result = validar_compra_camiseta(compra_base(
            cantidad=3,
            precio_unitario=Decimal("10000"),
        ))
        assert result["total"] == Decimal("30000")

    def test_compra_con_tarjeta_valida(self):
        result = validar_compra_camiseta(compra_base(
            cantidad=1,
            precio_unitario=Decimal("20000"),
            metodo_pago="tarjeta",
        ))
        assert result == {"ok": True, "codigo": "APROBADO", "total": Decimal("20000")}

    def test_compra_con_sinpe_valida(self):
        result = validar_compra_camiseta(compra_base(metodo_pago="sinpe"))
        assert result["codigo"] == "APROBADO"

    def test_compra_cantidad_maxima_aprobada(self):
        result = validar_compra_camiseta(compra_base(cantidad=10))
        assert result["ok"] is True
        assert result["total"] == Decimal("150000")
