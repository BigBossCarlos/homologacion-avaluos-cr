"""Distancia entre el sujeto y un comparable."""

import math

RADIO_TIERRA_KM = 6371.0088


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Distancia de gran círculo en km entre dos puntos en grados decimales."""
    f1, f2 = math.radians(lat1), math.radians(lat2)
    df, dl = f2 - f1, math.radians(lon2 - lon1)
    a = math.sin(df / 2) ** 2 + math.cos(f1) * math.cos(f2) * math.sin(dl / 2) ** 2
    return 2 * RADIO_TIERRA_KM * math.asin(math.sqrt(a))


def distancia(sujeto: dict, comp: dict, p: dict) -> tuple:
    """(km, supuesta). Usa coordenadas si ambos las tienen; si no, una distancia supuesta según la división
    territorial (mismo distrito, mismo cantón u otro cantón). La distancia no cambia el valor: solo el peso."""
    if all(k in d and d[k] is not None for d in (sujeto, comp) for k in ("lat", "lon")):
        return haversine_km(sujeto["lat"], sujeto["lon"], comp["lat"], comp["lon"]), False
    ds = p["dist_supuesta"]
    if comp.get("canton") == sujeto.get("canton"):
        if comp.get("distrito") == sujeto.get("distrito"):
            return ds["distrito"], True
        return ds["canton"], True
    return ds["otro"], True


def varianza_distancia(km: float, p: dict) -> float:
    """Variograma exponencial: la diferencia de valor entre dos lotes crece con la distancia hasta una meseta."""
    return p["sigma_dist"] ** 2 * (1 - math.exp(-km / p["alcance_dist"]))
