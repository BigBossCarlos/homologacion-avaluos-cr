"""Simulación Monte Carlo: ¿cuánto mejora la homologación frente a promediar precios por m²?

Cada réplica inventa un mercado (coeficientes desviados de los del motor), un sujeto y n comparables con un ruido
que ningún factor explica, y mide el error del valor concluido contra el valor verdadero del sujeto. Compara:

    1. Sin homologar: media de los precios por m² (con el descuento de negociación de las ofertas).
    2. Homologado, media simple.
    3. Homologado, pesos por varianza inversa (el motor).

Todo es sintético. Uso:  python simulacion/montecarlo.py   (tarda menos de un minuto)
Escribe simulacion/resultados.md y assets/simulacion_error.png
"""

import math
import random
import statistics
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "datos"))
from homologacion import conciliar, homologar, parametros  # noqa: E402
from generar_sinteticos import VALOR_BASE, lote_al_azar, mercado_verdadero, valor_verdadero  # noqa: E402

REPLICAS = 2000
NS = (3, 4, 5, 6)
RUIDOS = (0.05, 0.10, 0.15)
METODOS = ("Sin homologar", "Homologado, media simple", "Homologado, varianza inversa")


def una_replica(rng, n, ruido, p):
    q = mercado_verdadero(p, rng)
    sujeto = lote_al_azar(rng, 0.20, 0)
    sujeto.update({"lat": 10.0, "lon": -84.0, "distrito": "Distrito A"})
    comps = []
    for i in range(n):
        c = lote_al_azar(rng, 0.45, i + 1)
        c.update({"tipo": "Venta", "precio": valor_verdadero(c, q, VALOR_BASE) * math.exp(rng.gauss(0, ruido)),
                  "excepcion": "simulación: todos admitidos"})
        comps.append(c)
    verdadero = valor_verdadero(sujeto, q, VALOR_BASE)
    r = conciliar(sujeto, comps, p)
    E = r["area_equivalente_sujeto"]
    hs = [homologar(sujeto, c, p) for c in comps]
    sin = statistics.mean(c["precio"] / c["area"] for c in comps) * sujeto["area"]
    simple = math.exp(statistics.mean(math.log(h["V"]) for h in hs)) * E
    return [math.log(v / verdadero) for v in (sin, simple, r["valor_total"])]


def rmse(xs):
    return 100 * math.sqrt(sum(x * x for x in xs) / len(xs))


def main():
    rng = random.Random(2026)
    p = parametros()
    tabla = {}
    for ruido in RUIDOS:
        for n in NS:
            errs = [una_replica(rng, n, ruido, p) for _ in range(REPLICAS)]
            tabla[(ruido, n)] = [rmse([e[k] for e in errs]) for k in range(3)]

    lineas = ["# Resultados de la simulación Monte Carlo", "",
              f"{REPLICAS:,} réplicas por celda · error típico (RMSE, %) del valor del terreno frente al valor "
              "verdadero · datos 100 % sintéticos.", "",
              "| Ruido de mercado | Comparables | " + " | ".join(METODOS) + " | Mejora del motor vs. sin homologar |",
              "|---|---:|" + "---:|" * (len(METODOS) + 1)]
    for (ruido, n), v in tabla.items():
        lineas.append(f"| {ruido:.0%} | {n} | " + " | ".join(f"{x:.1f}" for x in v) + f" | {1 - v[2] / v[0]:.0%} |")
    (RAIZ / "simulacion" / "resultados.md").write_text("\n".join(lineas) + "\n", encoding="utf-8")
    print("\n".join(lineas))
    grafico(tabla)


def grafico(tabla, ruido=0.10):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    colores = ("#257de0", "#f47230", "#00b894")  # paleta categórica validada (CVD y visión normal)
    marcas = ("o", "s", "D")
    fig, ax = plt.subplots(figsize=(8, 4.6), dpi=150)
    for k, (nombre, color, m) in enumerate(zip(METODOS, colores, marcas)):
        ys = [tabla[(ruido, n)][k] for n in NS]
        ax.plot(NS, ys, color=color, lw=2, marker=m, ms=7, mec="white", mew=1.5, label=nombre)
        dy = (0, 9, -9)[k]  # las dos curvas homologadas casi coinciden: separa sus rótulos
        ax.annotate(f"{nombre}  {ys[-1]:.1f} %", (NS[-1], ys[-1]), xytext=(10, dy), textcoords="offset points",
                    va="center", fontsize=9, color="#191919")
    ax.set_xticks(NS)
    ax.set_xlabel("Comparables por avalúo", color="#666666")
    ax.set_ylabel("Error típico del valor (RMSE, %)", color="#666666")
    ax.set_ylim(0, None)
    ax.set_xlim(NS[0] - 0.2, NS[-1] + 2.6)
    ax.grid(axis="y", color="#e6e6e6", lw=0.8)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#cccccc")
    ax.tick_params(colors="#666666")
    ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.16), ncol=3, frameon=False, fontsize=9)
    ax.set_title(f"Homologación de terrenos: error frente al valor verdadero (ruido de mercado {ruido:.0%})",
                 loc="left", fontsize=11, color="#191919")
    fig.text(0.01, 0.005, "Simulación Monte Carlo, datos 100 % sintéticos · motor de demostración v1.0",
             fontsize=7.5, color="#666666")
    fig.tight_layout()
    fig.savefig(RAIZ / "assets" / "simulacion_error.png")


if __name__ == "__main__":
    main()
