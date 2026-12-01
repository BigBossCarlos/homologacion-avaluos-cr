"""Ejemplo: valor del terreno de un sujeto con 6 comparables sintéticos.

Uso:  python ejemplos/ejemplo_terreno.py
"""

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from homologacion import conciliar, parametros  # noqa: E402

d = json.loads((RAIZ / "datos" / "ejemplo_lotes.json").read_text(encoding="utf-8"))
p = parametros()
r = conciliar(d["sujeto"], d["comparables"], p)

print(f"Pista: {r['pista']}\n")
print(f"{'Comp.':6}{'Tipo':8}{'Área':>8}{'Vía':>5}{'Ubicación':>13}{'$/m² orig.':>12}{'G':>8}{'$/m² hom.':>11}"
      f"{'km':>6}{'Peso':>8}  Estado")
for f in r["filas"]:
    c, h = f["comp"], f["h"]
    peso = r["pesos"].get(f["i"])
    estado = "admitido" if f["admitido"] else "en revisión: " + "; ".join(h["alertas"])
    if f["admitido"] and peso is None:
        estado = "no pesa (concluye la pista primaria)"
    print(f"{c['id']:6}{c['tipo']:8}{c['area']:>8.0f}{c['via']:>5}{c['ubicacion']:>13}{h['precio_unitario']:>12.1f}"
          f"{h['G']:>8.3f}{h['V']:>11.1f}{f['km']:>6.1f}{(peso or 0):>8.1%}  {estado}")

lo, hi = r["banda_95"]
print(f"\nValor unitario concluido: {r['valor_unitario']:,.1f} por m² equivalente "
      f"(banda 95 %: {lo:,.1f} a {hi:,.1f})")
print(f"Valor total del terreno: {r['valor_total']:,.0f}   ·   valor verdadero (simulado): "
      f"{d['valor_verdadero_sujeto']:,.0f}   ·   error: {r['valor_total'] / d['valor_verdadero_sujeto'] - 1:+.1%}")
print(f"CV antes / después de homologar: {r['cv_antes']:.1%} / {r['cv_despues']:.1%}   ·   "
      f"comparables efectivos: {r['n_efectivo']:.1f}")
print("Controles:", ", ".join(f"{k}: {'OK' if v else 'FALLA'}" for k, v in r["controles"].items()))
for a in r["avisos"]:
    print("Aviso:", a)
