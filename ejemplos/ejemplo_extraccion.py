"""Ejemplo: terreno por extracción cuando en la zona solo hay casas vendidas.

Uso:  python ejemplos/ejemplo_extraccion.py
"""

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from homologacion import conciliar, extraer_terreno, parametros  # noqa: E402

d = json.loads((RAIZ / "datos" / "ejemplo_casas.json").read_text(encoding="utf-8"))
p = parametros()

lotes = []
print(f"{'Casa':6}{'Precio':>10}{'Constr. m²':>11}{'Edad':>6}{'FD':>7}{'Costo dep.':>12}{'Terreno':>10}{'% terreno':>11}")
for casa in d["casas"]:
    x = extraer_terreno(casa, p)
    if x["extraido"]:
        c = x["comparable"]
        lotes.append(c)
        print(f"{casa['id']:6}{casa['precio']:>10,.0f}{casa['area_construida']:>11}{casa['edad']:>6}{x['FD']:>7.3f}"
              f"{x['costo_depreciado']:>12,.0f}{c['precio']:>10,.0f}{x['parte_terreno']:>11.0%}")
    else:
        print(f"{casa['id']:6} no se extrae: {x['motivo']}")

r = conciliar(d["sujeto"], lotes, p)
for f in r["filas"]:
    if not f["admitido"]:
        print(f"{f['comp']['id']}: extraído, pero queda en revisión ({'; '.join(f['h']['alertas'])})")
if r["valor_unitario"]:
    print(f"\nTerreno del sujeto por extracción: {r['valor_unitario']:,.1f} por m² equivalente · total "
          f"{r['valor_total']:,.0f} · {r['n']} comparables extraídos · pista {r['pista']}")
    for a in r["avisos"]:
        print("Aviso:", a)
