"""Conciliación de los comparables homologados: pistas, pesos por varianza inversa, atípicos, banda y controles."""

import math
import statistics

from .geo import distancia, varianza_distancia
from .terreno import FACTORES, homologar

# Cuantil 0.975 de la t de Student por grados de libertad (1 a 30). Más de 30: aproximación normal.
_T975 = [12.706, 4.303, 3.182, 2.776, 2.571, 2.447, 2.365, 2.306, 2.262, 2.228, 2.201, 2.179, 2.160, 2.145, 2.131,
         2.120, 2.110, 2.101, 2.093, 2.086, 2.080, 2.074, 2.069, 2.064, 2.060, 2.056, 2.052, 2.048, 2.045, 2.042]


def t975(gl: int) -> float:
    return _T975[gl - 1] if 1 <= gl <= 30 else 1.960


def marcar_atipicos(valores: list, umbral: float) -> list:
    """Marca atípicos de forma iterativa y simétrica en logaritmos.

    Cada ronda mide al valor más lejano contra la mediana de los DEMÁS (la media se contamina con el propio dato
    dudoso). Es atípico si V/mediana > umbral o < 1/umbral: el doble y la mitad cuentan igual. Solo marca; la
    decisión de excluir es del perito.
    """
    activos = list(range(len(valores)))
    marcados = []
    while len(activos) > 3:
        def lejania(i):
            otros = [valores[k] for k in activos if k != i]
            return abs(math.log(valores[i] / statistics.median(otros)))
        peor = max(activos, key=lejania)
        if lejania(peor) <= math.log(umbral):
            break
        marcados.append(peor)
        activos.remove(peor)
    return marcados


def _varianza(h: dict, comp: dict, km: float, p: dict, es_apoyo: bool) -> float:
    """Varianza de ln V del comparable: ruido de mercado + incertidumbre de los ajustes + oferta + distancia."""
    u2 = sum((p["rho"][j] * h["lnF"][j]) ** 2 for j in FACTORES)
    var = p["sigma0"] ** 2 + u2 + varianza_distancia(km, p)
    if es_apoyo and comp.get("tipo") == "Oferta":
        var += p["sigma_oferta"] ** 2
    var += comp.get("var_extra", 0.0)  # p. ej., la incertidumbre del costo en un terreno extraído
    return var


def conciliar(sujeto: dict, comparables: list, p: dict, excluir: tuple = ()) -> dict:
    """Valor del terreno del sujeto a partir de sus comparables.

    Pistas: con al menos `minimo_comparables` ventas admitidas concluye la pista primaria (solo ventas) y las
    ofertas no pesan; si no, concluye la pista de apoyo (ventas y ofertas), rotulada para corroborar.
    Un comparable con alerta queda «en revisión» y no entra salvo que traiga `excepcion` (motivo escrito).
    `excluir`: índices que el perito decide sacar (p. ej., atípicos marcados).
    """
    filas = []
    for i, c in enumerate(comparables):
        h = homologar(sujeto, c, p)
        km, supuesta = distancia(sujeto, c, p)
        admitido = (not h["alertas"] or bool(c.get("excepcion"))) and i not in excluir
        filas.append({"i": i, "comp": c, "h": h, "km": km, "dist_supuesta": supuesta, "admitido": admitido})

    adm = [f for f in filas if f["admitido"]]
    ventas = [f for f in adm if f["comp"].get("tipo", "Venta") != "Oferta"]
    if len(ventas) >= p["minimo_comparables"]:
        pista, usados, es_apoyo = "primaria (ventas)", ventas, False
    else:
        pista, usados, es_apoyo = "apoyo (ventas y ofertas): corroborar con otro método", adm, True
    n = len(usados)
    if n == 0:
        return {"valor_unitario": None, "valor_total": None, "pista": "sin comparables admitidos", "filas": filas}

    inv = [1 / _varianza(f["h"], f["comp"], f["km"], p, es_apoyo) for f in usados]
    w = [x / sum(inv) for x in inv]
    lnV = [math.log(f["h"]["V"]) for f in usados]
    V = math.exp(sum(wi * x for wi, x in zip(w, lnV)))  # media ponderada en logaritmos

    # Incertidumbre: mezcla la dispersión observada con σ0 (no se angosta artificialmente con pocos datos).
    s2 = statistics.variance(lnV) if n > 1 else 0.0
    sigma2 = (2 * p["sigma0"] ** 2 + (n - 1) * s2) / (n + 1)
    balance = {j: sum(wi * f["h"]["lnF"][j] for wi, f in zip(w, usados)) for j in FACTORES}
    ee2 = (sigma2 * sum(wi ** 2 for wi in w)
           + sum(wi ** 2 * varianza_distancia(f["km"], p) for wi, f in zip(w, usados))
           + sum((p["rho"][j] * balance[j]) ** 2 for j in FACTORES))
    t = t975(n + 1)
    ee = math.sqrt(ee2)

    # Controles
    cv = lambda xs: statistics.pstdev(xs) / statistics.mean(xs) if len(xs) > 1 else 0.0
    cv_antes = cv([f["h"]["precio_unitario"] * f["h"]["f"] for f in usados])
    cv_despues = cv([f["h"]["V"] for f in usados])
    atipicos = [usados[k]["i"] for k in marcar_atipicos([f["h"]["V"] for f in usados], p["umbral_atipico"])]
    controles = {
        "comparables suficientes": n >= p["minimo_comparables"],
        "CV después de homologar ≤ máximo": cv_despues <= p["cv_max"],
        "homologar no aumenta la dispersión (+2 puntos)": cv_despues <= cv_antes + 0.02,
        "sin atípicos sin tratar": not atipicos,
    }
    avisos = [f"comparables desbalanceados en {j} (todos de un mismo lado: {b:+.3f})"
              for j, b in balance.items() if abs(b) > 0.10]
    if n < p["minimo_comparables"]:
        avisos.append(f"EVIDENCIA INSUFICIENTE: se concluye con {n} comparable(s)")

    E = usados[0]["h"]["E_sujeto"]
    return {
        "valor_unitario": V,
        "valor_total": V * E,
        "area_equivalente_sujeto": E,
        "banda_95": (V * math.exp(-t * ee), V * math.exp(t * ee)),
        "pista": pista,
        "n": n,
        "n_efectivo": 1 / sum(wi ** 2 for wi in w),
        "pesos": {f["i"]: wi for f, wi in zip(usados, w)},
        "cv_antes": cv_antes,
        "cv_despues": cv_despues,
        "balance": balance,
        "atipicos_marcados": atipicos,
        "controles": controles,
        "avisos": avisos,
        "filas": filas,
    }
