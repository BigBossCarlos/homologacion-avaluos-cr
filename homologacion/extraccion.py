"""Terreno por extracción (método residual).

Cuando en la zona no hay lotes en venta pero sí casas, el valor del terreno de cada casa se aísla restando al precio
el costo de reposición depreciado de la construcción:

    terreno = precio · f − VRN_unitario · área_construida · FD − obras

El resultado entra a la conciliación como un comparable de terreno más, con una varianza adicional que crece cuando
el terreno es una parte pequeña del precio (ahí un error del costo pesa mucho en el residuo).
"""

# Heidecke: porcentaje de depreciación por estado de conservación (tabla clásica, estados 1 a 5).
HEIDECKE = {1.0: 0.0, 1.5: 0.032, 2.0: 2.52, 2.5: 8.09, 3.0: 18.10, 3.5: 33.20, 4.0: 52.60, 4.5: 75.20, 5.0: 100.0}


def factor_depreciacion(edad: float, vida_util: float, estado: float) -> float:
    """Ross-Heidecke: FD = [1 − ½(x + x²)] · (1 − C/100), con x = edad / vida útil (acotado a [0, 1])."""
    x = min(max(edad / vida_util, 0.0), 1.0)
    return (1 - 0.5 * (x + x * x)) * (1 - HEIDECKE[estado] / 100)


def extraer_terreno(casa: dict, p: dict) -> dict:
    """Devuelve el comparable de terreno extraído, o el motivo por el que no se extrae.

    casa: precio, tipo ("Venta"/"Oferta"), f (opcional), area_construida, vrn_unitario, edad, vida_util,
          estado (1 a 5, Heidecke), obras (opcional) y los datos del LOTE (area, frente, fondo, ubicacion, via,
          lat, lon, canton, distrito...).
    """
    f = casa.get("f") if casa.get("f") is not None else (p["f_oferta"] if casa.get("tipo") == "Oferta" else 1.0)
    precio_ajustado = casa["precio"] * f
    fd = factor_depreciacion(casa["edad"], casa["vida_util"], casa["estado"])
    costo = casa["vrn_unitario"] * casa["area_construida"] * fd
    terreno = precio_ajustado - costo - casa.get("obras", 0.0)
    parte = terreno / precio_ajustado
    if parte < p["x_min"]:
        return {"extraido": False, "parte_terreno": parte,
                "motivo": f"el terreno sería {parte:.0%} del precio (mínimo {p['x_min']:.0%}): el residuo no es fiable"}
    lote = {k: v for k, v in casa.items()
            if k in ("id", "area", "frente", "fondo", "forma", "segmento", "ubicacion", "via", "pendiente", "afectada",
                     "valor_afectada", "lat", "lon", "provincia", "canton", "distrito")}
    lote.update({
        "precio": terreno,
        "tipo": casa.get("tipo", "Venta"),
        "f": 1.0,  # la negociación ya se aplicó al precio de la casa
        "origen": "Extraído",
        "var_extra": (p["sigma_x"] * costo / terreno) ** 2,
    })
    return {"extraido": True, "parte_terreno": parte, "costo_depreciado": costo, "FD": fd, "comparable": lote}
