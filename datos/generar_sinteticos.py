"""Genera los datos de ejemplo. TODO ES SINTÉTICO: no hay precios, lugares ni personas reales.

El "mercado verdadero" tiene la misma forma que el modelo, pero con coeficientes desviados de los del motor, y un
ruido multiplicativo que ningún factor explica. Así se puede medir el error contra un valor verdadero conocido.

Uso:  python datos/generar_sinteticos.py      (escribe ejemplo_lotes.json y ejemplo_casas.json en esta carpeta)
"""

import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from homologacion import parametros, funciones_g  # noqa: E402
from homologacion.extraccion import factor_depreciacion  # noqa: E402

CENTRO = (10.000, -84.000)  # punto ficticio de referencia
VALOR_BASE = 250.0           # USD por m² equivalente de un lote típico (ficticio)


def mercado_verdadero(p: dict, rng: random.Random) -> dict:
    """Coeficientes "reales" del mercado simulado: los del motor desviados al azar."""
    q = dict(p)
    q["epsilon"] = p["epsilon"] * math.exp(rng.gauss(0, 0.33))
    q["gamma"] = p["gamma"] * math.exp(rng.gauss(0, 0.50))
    q["via"] = {k: v ** math.exp(rng.gauss(0, 0.5)) for k, v in p["via"].items()}
    return q


def valor_verdadero(lote: dict, q: dict, nivel_zona: float) -> float:
    g = funciones_g(lote, q)
    return nivel_zona * math.prod(g["g"].values()) * g["E"]


def lote_al_azar(rng: random.Random, dispersion: float, i: int) -> dict:
    area = 300 * math.exp(rng.gauss(0, dispersion))
    frente = max(6.0, math.sqrt(area / 2.5) * math.exp(rng.gauss(0, 0.25)))
    ang, km = rng.uniform(0, 2 * math.pi), abs(rng.gauss(0, 1.5))
    return {
        "id": f"C{i:02d}",
        "area": round(area, 1),
        "frente": round(frente, 2),
        "fondo": round(area / frente, 2),
        "forma": "Regular",
        "ubicacion": rng.choices(["Medianero", "Esquinero", "Servidumbre"], [0.75, 0.15, 0.10])[0],
        "via": rng.choices(["A", "B", "C"], [0.6, 0.3, 0.1])[0],
        "lat": round(CENTRO[0] + km / 111.0 * math.sin(ang), 5),
        "lon": round(CENTRO[1] + km / 111.0 * math.cos(ang), 5),
        "canton": "Cantón Ficticio",
        "distrito": "Distrito A" if km < 1.5 else "Distrito B",
    }


def generar(semilla: int = 7, n: int = 6, ruido: float = 0.10, dispersion: float = 0.35):
    rng = random.Random(semilla)
    p = parametros()
    q = mercado_verdadero(p, rng)
    sujeto = {"id": "SUJETO", "area": 320.0, "frente": 12.0, "fondo": 26.67, "forma": "Regular",
              "ubicacion": "Medianero", "via": "A", "lat": CENTRO[0], "lon": CENTRO[1],
              "canton": "Cantón Ficticio", "distrito": "Distrito A"}
    comps = []
    for i in range(1, n + 1):
        c = lote_al_azar(rng, dispersion, i)
        tipo = "Venta" if i <= n // 2 + 1 else "Oferta"
        precio = valor_verdadero(c, q, VALOR_BASE) * math.exp(rng.gauss(0, ruido))
        if tipo == "Oferta":
            precio /= 0.93  # el oferente pide más de lo que se cierra
        c.update({"tipo": tipo, "precio": round(precio, -2)})
        comps.append(c)
    verdadero = valor_verdadero(sujeto, q, VALOR_BASE)

    # Casas vendidas en la zona (para el ejemplo de extracción)
    casas = []
    for i in range(1, 5):
        lote = lote_al_azar(rng, dispersion, 10 + i)
        ac, edad, estado = round(rng.uniform(90, 220)), rng.randint(3, 35), rng.choice([1.5, 2.0, 2.5, 3.0])
        vrn, vu = 500.0, 60  # USD/m² y años: costo de reposición ficticio
        costo = vrn * ac * factor_depreciacion(edad, vu, estado)
        precio = (valor_verdadero(lote, q, VALOR_BASE) + costo) * math.exp(rng.gauss(0, ruido))
        lote.update({"id": f"K{i:02d}", "tipo": "Venta", "precio": round(precio, -2), "area_construida": ac,
                     "vrn_unitario": vrn, "edad": edad, "vida_util": vu, "estado": estado})
        casas.append(lote)
    return {"sujeto": sujeto, "comparables": comps, "valor_verdadero_sujeto": round(verdadero, 2)}, \
           {"sujeto": sujeto, "casas": casas}


if __name__ == "__main__":
    lotes, casas = generar()
    aqui = Path(__file__).parent
    aviso = "DATOS SINTÉTICOS generados por generar_sinteticos.py. No representan ningún inmueble ni mercado real."
    (aqui / "ejemplo_lotes.json").write_text(json.dumps({"aviso": aviso, **lotes}, ensure_ascii=False, indent=2),
                                             encoding="utf-8")
    (aqui / "ejemplo_casas.json").write_text(json.dumps({"aviso": aviso, **casas}, ensure_ascii=False, indent=2),
                                             encoding="utf-8")
    print("Escritos ejemplo_lotes.json y ejemplo_casas.json")
