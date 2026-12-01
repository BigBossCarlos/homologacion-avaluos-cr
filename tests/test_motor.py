"""Pruebas de propiedades del motor de demostración.  Uso:  python -m pytest -q"""

import math
import random
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from homologacion import (conciliar, extraer_terreno, factor_depreciacion, homologar, marcar_atipicos,  # noqa: E402
                          parametros)

P = parametros()


def lote(area=300.0, frente=12.0, ubicacion="Medianero", via="A", **kw):
    d = {"area": area, "frente": frente, "fondo": area / frente, "forma": "Regular", "ubicacion": ubicacion,
         "via": via, "precio": 250.0 * area, "tipo": "Venta", "canton": "X", "distrito": "Y"}
    d.update(kw)
    return d


def lotes_al_azar(n, semilla=1):
    rng = random.Random(semilla)
    out = []
    for _ in range(n):
        a = 300 * math.exp(rng.gauss(0, 0.6))
        out.append(lote(a, max(5.0, math.sqrt(a / rng.uniform(1, 6))), rng.choice(["Medianero", "Esquinero",
                        "Servidumbre"]), rng.choice("ABCD"), pendiente=rng.uniform(0, 20)))
    return out


def test_identidad():
    h = homologar(lote(), lote(), P)
    assert h["G"] == pytest.approx(1.0)
    assert h["V"] == pytest.approx(250.0)


def test_reciprocidad():
    for a, b in zip(lotes_al_azar(50, 1), lotes_al_azar(50, 2)):
        assert homologar(a, b, P)["G"] * homologar(b, a, P)["G"] == pytest.approx(1.0)


def test_composicion():
    for a, b, c in zip(lotes_al_azar(50, 3), lotes_al_azar(50, 4), lotes_al_azar(50, 5)):
        assert homologar(a, c, P)["G"] == pytest.approx(homologar(a, b, P)["G"] * homologar(b, c, P)["G"])


def test_mas_area_no_baja_el_valor_total():
    # Con ε < 1 un lote más grande vale más en total, aunque menos por m².
    v = [homologar(lote(a, 12), lote(), P)["V"] * a for a in (200, 300, 450, 700)]
    assert v == sorted(v)


def test_fondo_excesivo_castiga():
    profundo = lote(600, 10)  # r = 6 > 3
    assert homologar(profundo, lote(300, 10), P)["F"]["proporcion"] < 1


def test_atipicos_simetricos():
    base = [100, 102, 98, 101, 99]
    assert marcar_atipicos(base + [100 * 1.6], 1.5) == [5]
    assert marcar_atipicos(base + [100 / 1.6], 1.5) == [5]
    assert marcar_atipicos(base + [110], 1.5) == []


def test_pesos_suman_uno_y_banda_contiene_valor():
    comps = [lote(a, 12, precio=250 * a * m) for a, m in ((280, 1.02), (320, 0.97), (300, 1.05), (350, 0.99))]
    r = conciliar(lote(), comps, P)
    assert sum(r["pesos"].values()) == pytest.approx(1.0)
    lo, hi = r["banda_95"]
    assert lo < r["valor_unitario"] < hi


def test_ofertas_no_pesan_con_tres_ventas():
    comps = [lote(), lote(310, 12), lote(290, 12), lote(300, 12, tipo="Oferta", precio=400 * 300)]
    r = conciliar(lote(), comps, P)
    assert r["pista"].startswith("primaria") and 3 not in r["pesos"]


def test_comparable_con_alerta_queda_en_revision():
    comps = [lote(), lote(310, 12), lote(290, 12), lote(1500, 20)]
    r = conciliar(lote(), comps, P)
    assert not r["filas"][3]["admitido"]
    comps[3]["excepcion"] = "único lote grande de la zona"
    assert conciliar(lote(), comps, P)["filas"][3]["admitido"]


def test_depreciacion():
    assert factor_depreciacion(0, 60, 1.0) == pytest.approx(1.0)
    assert factor_depreciacion(60, 60, 1.0) == pytest.approx(0.0)
    assert factor_depreciacion(20, 60, 3.0) < factor_depreciacion(20, 60, 2.0)


def test_extraccion_y_umbral():
    casa = lote(precio=200_000, area_construida=150, vrn_unitario=500, edad=10, vida_util=60, estado=2.0)
    x = extraer_terreno(casa, P)
    assert x["extraido"] and x["comparable"]["precio"] == pytest.approx(200_000 - x["costo_depreciado"])
    casa["precio"] = 75_000  # casi todo el precio es construcción
    assert not extraer_terreno(casa, P)["extraido"]
