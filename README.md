# Validador de Compra de Camiseta — Spec-Driven Development (SDD)

Módulo Python que valida si la **compra de una camiseta en una tienda de ropa**
puede procesarse. Implementado siguiendo el paradigma **Spec-Driven Development**.

## Estructura del proyecto

```
compra_camiseta/
├── compra_validator.py        # Módulo principal — función pura validar_compra_camiseta()
├── test_compra_validator.py   # Tests pytest — 45 casos, cobertura 100%
├── .github/
│   └── workflows/
│       └── ci.yml             # GitHub Actions — corre tests en cada push
└── README.md
```

## Especificación de Requisitos

| REQ    | Condición                                          | Error retornado          |
|--------|----------------------------------------------------|--------------------------|
| REQ-01 | Talla no es XS/S/M/L/XL/XXL                       | `TALLA_INVALIDA`         |
| REQ-02 | Cantidad < 1 o > 10                                | `CANTIDAD_INVALIDA`      |
| REQ-03 | Precio < ₡1.000 o > ₡50.000                       | `PRECIO_INVALIDO`        |
| REQ-04 | Método de pago no es efectivo/tarjeta/sinpe        | `METODO_PAGO_INVALIDO`   |
| REQ-05 | Tarjeta con total < ₡5.000                         | `MONTO_MINIMO_TARJETA`   |
| REQ-06 | Hora fuera del rango 08:00–21:00                   | `TIENDA_CERRADA`         |
| REQ-07 | Cliente menor de edad                              | `CLIENTE_MENOR_EDAD`     |
| REQ-08 | Ningún REQ anterior rechaza                        | `APROBADO` ✅            |

## Instalación y ejecución

```bash
git clone https://github.com/TU_USUARIO/compra-camiseta-sdd.git
cd compra-camiseta-sdd
pip install pytest pytest-cov
pytest test_compra_validator.py -v --cov=compra_validator
```

## Ejemplo de uso

```python
from decimal import Decimal
from datetime import datetime
from zoneinfo import ZoneInfo
from compra_validator import validar_compra_camiseta

compra = {
    "talla": "M",
    "cantidad": 2,
    "precio_unitario": Decimal("15000"),
    "metodo_pago": "tarjeta",
    "timestamp": datetime(2024, 8, 10, 10, 0, tzinfo=ZoneInfo("America/Costa_Rica")),
    "cliente_mayor": True,
}

resultado = validar_compra_camiseta(compra)
# {"ok": True, "codigo": "APROBADO", "total": Decimal("30000")}
```
# compra-camiseta-sdd
