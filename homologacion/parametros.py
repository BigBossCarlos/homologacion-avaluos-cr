"""Parámetros del motor de demostración.

IMPORTANTE: este repositorio es una reimplementación educativa. Los parámetros con fuente pública (ONT, Laurent,
reglamentos publicados) se citan; todos los demás son ILUSTRATIVOS, elegidos para que el ejemplo sea coherente, y no
son los valores calibrados de ningún sistema en producción. Antes de usar el motor en un avalúo real, cada parámetro
debe calibrarse con datos locales y verificarse contra precios de cierre.

Cada entrada es (valor, fuente).
"""

from copy import deepcopy

PARAMETROS = {
    # --- Terreno: funciones g -------------------------------------------------------------------------------------
    "epsilon": (0.33, "ONT 2018: exponente del ajuste por área"),
    "area_tipo": (300.0, "Ilustrativo: área típica del segmento, m²"),
    "gamma": (0.25, "Ilustrativo: castigo por exceso de fondo"),
    "rmax_residencial": (3.0, "Laurent: lote de referencia 10 × 30 m"),
    "rmax_comercial": (2.0, "Laurent"),
    "c_res": (0.50, "Reglamento de valuación del Estado de México, art. 60-III: remanente irregular"),
    "lambda_pendiente": (1 / 78, "ONT 2018: castigo por punto porcentual de pendiente"),
    "pendiente_libre": (5.0, "Ilustrativo: pendiente sin castigo, %"),
    "ubicacion": ({"Medianero": 1.000, "Esquinero": 1.052, "Servidumbre": 0.926}, "ONT 2018, residencial"),
    "via": ({"A": 1.00, "B": 0.95, "C": 0.88, "D": 0.80}, "Ilustrativo: clase de vía"),
    # --- Precio del comparable ------------------------------------------------------------------------------------
    "f_oferta": (0.95, "Supuesto de partida común: descuento de negociación de una oferta sin respaldo"),
    # --- Pesos e incertidumbre (varianza inversa) -----------------------------------------------------------------
    "sigma0": (0.15, "Ilustrativo: ruido de mercado entre comparables ya homologados (log)"),
    "sigma_oferta": (0.08, "Ilustrativo: incertidumbre adicional de una oferta (log)"),
    "rho": ({"area": 0.35, "regularidad": 0.50, "proporcion": 0.50, "ubicacion": 0.50, "via": 0.50,
             "pendiente": 0.50}, "Ilustrativo: incertidumbre relativa de cada factor"),
    "sigma_dist": (0.20, "Ilustrativo: meseta del variograma de valor por distancia (log)"),
    "alcance_dist": (2.0, "Ilustrativo: alcance del variograma, km"),
    "dist_supuesta": ({"distrito": 1.5, "canton": 4.0, "otro": 8.0}, "Ilustrativo: km si faltan coordenadas"),
    # --- Controles -----------------------------------------------------------------------------------------------
    "corte_factor": (0.20, "Política: |ln F| ≤ 0.20 ≈ factor ≤ 1.22, cercano al tope de 1.2 del ONT 2018"),
    "corte_acumulado": (0.30, "Política: suma de |ln F| del comparable"),
    "umbral_atipico": (1.50, "Ilustrativo: atípico si V / mediana de los demás > 1.5 o < 1/1.5 (simétrico)"),
    "cv_max": (0.20, "Ilustrativo: coeficiente de variación máximo después de homologar"),
    "minimo_comparables": (3, "Práctica usual de valuación"),
    # --- Terreno por extracción ----------------------------------------------------------------------------------
    "x_min": (0.25, "Ilustrativo: parte mínima del precio que debe ser terreno para extraer"),
    "sigma_x": (0.10, "Ilustrativo: incertidumbre relativa del costo depreciado"),
}


def parametros() -> dict:
    """Copia editable de los valores (sin la fuente)."""
    return {k: deepcopy(v[0]) for k, v in PARAMETROS.items()}


def fuentes() -> dict:
    """Fuente o carácter (público / ilustrativo) de cada parámetro."""
    return {k: v[1] for k, v in PARAMETROS.items()}
