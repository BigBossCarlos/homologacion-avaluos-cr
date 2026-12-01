"""Homologación de lotes por cociente de funciones g.

Cada característica del lote se mide con una función g. El factor de un comparable es

    F_j = g_j(sujeto) / g_j(comparable)          G = Π F_j

Un cociente es recíproco (homologar A contra B y luego B contra A devuelve el valor inicial) y componible
(F(A,C) = F(A,B) · F(B,C)). Un esquema de porcentajes sumados no cumple ninguna de las dos propiedades.

Un lote es un dict con:
    area         m² del terreno (obligatorio)
    frente       m (opcional)
    fondo        m (opcional)
    forma        "Regular" | "Irregular" (por defecto "Regular")
    segmento     "Residencial" | "Comercial" (por defecto "Residencial")
    ubicacion    "Medianero" | "Esquinero" | "Servidumbre"
    via          "A" | "B" | "C" | "D"
    pendiente    % (opcional)
    afectada     m² afectados (servidumbre, retiro, zona de protección), opcional
    valor_afectada  valor relativo del área afectada, 0 a 1 (por defecto 0)
"""

import math

FACTORES = ("area", "regularidad", "proporcion", "ubicacion", "via", "pendiente")


def _nucleo(lote: dict, p: dict) -> dict:
    """Núcleo regular, proporción y área ponderada W. Elige el núcleo de mayor t·W (continuo en las medidas)."""
    U = lote["area"] - lote.get("afectada", 0.0)
    rmax = p["rmax_comercial"] if lote.get("segmento") == "Comercial" else p["rmax_residencial"]
    F, L = lote.get("frente"), lote.get("fondo")
    if lote.get("forma", "Regular") == "Regular":
        if F and not L:
            L = U / F
        elif L and not F:
            F = U / L
    if not (F and L):
        # Sin medidas: el lote se trata como regular y proporcionado (dato faltante, no castiga).
        return {"U": U, "N": U, "r": None, "t": 1.0, "W": U, "sin_medidas": True}

    def opcion(frente, fondo):
        N = min(frente * fondo, U)
        r = fondo / frente
        t = min(1.0, (rmax / r) ** p["gamma"])
        W = N + p["c_res"] * (U - N)
        return {"U": U, "N": N, "r": r, "t": t, "W": W, "sin_medidas": False}

    candidatos = [opcion(F, L)]
    if L / F > rmax:  # núcleo truncado al fondo máximo sin castigo
        candidatos.append(opcion(F, rmax * F))
    return max(candidatos, key=lambda c: c["t"] * c["W"])


def funciones_g(lote: dict, p: dict) -> dict:
    """Valores g de cada factor y el área equivalente E (m² de valor pleno)."""
    nu = _nucleo(lote, p)
    H = lote.get("afectada", 0.0) * lote.get("valor_afectada", 0.0)
    E = nu["U"] + H
    W, t = nu["W"], nu["t"]
    u = p["ubicacion"][lote.get("ubicacion", "Medianero")]
    # Un premio de ubicación pesa menos en un lote mucho mayor que el típico; un castigo no se diluye.
    g_ubic = 1 + (u - 1) * min(1.0, p["area_tipo"] / E) if u > 1 else u
    m = lote.get("pendiente")
    g_pend = 1.0 if m is None else math.exp(-p["lambda_pendiente"] * max(0.0, m - p["pendiente_libre"]))
    return {
        "E": E,
        "nucleo": nu,
        "g": {
            "area": (E / p["area_tipo"]) ** (-p["epsilon"]),
            "regularidad": (W + H) / E,
            "proporcion": (t * W + H) / (W + H),
            "ubicacion": g_ubic,
            "via": p["via"][lote.get("via", "A")],
            "pendiente": g_pend,
        },
    }


def homologar(sujeto: dict, comp: dict, p: dict) -> dict:
    """Valor unitario homologado de un comparable (por m² equivalente del sujeto).

    comp además del lote trae:
        precio   precio total
        tipo     "Venta" | "Oferta"
        f        factor de negociación anotado (opcional; una oferta sin dato usa p["f_oferta"])
        T        factor de tiempo anotado (opcional; por defecto 1)
    """
    gs, gc = funciones_g(sujeto, p), funciones_g(comp, p)
    F = {j: gs["g"][j] / gc["g"][j] for j in FACTORES}
    lnF = {j: math.log(F[j]) for j in FACTORES}
    G = math.prod(F.values())
    if comp.get("f") is not None:
        f = comp["f"]
    else:
        f = p["f_oferta"] if comp.get("tipo") == "Oferta" else 1.0
    T = comp.get("T", 1.0)
    pu = comp["precio"] / gc["E"]
    V = pu * f * T * G
    AB = sum(abs(x) for x in lnF.values())
    alertas = [f"factor {j} fuera de rango ({F[j]:.3f})" for j in FACTORES if abs(lnF[j]) > p["corte_factor"]]
    if AB > p["corte_acumulado"]:
        alertas.append(f"ajuste acumulado alto (AB = {AB:.3f})")
    return {
        "F": F, "lnF": lnF, "G": G, "f": f, "T": T, "precio_unitario": pu, "V": V, "AB": AB, "alertas": alertas,
        "E_sujeto": gs["E"], "E_comp": gc["E"], "sin_medidas": gc["nucleo"]["sin_medidas"],
    }
