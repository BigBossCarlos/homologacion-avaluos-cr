"""Motor de demostración de homologación de terrenos (reimplementación educativa, datos y parámetros ilustrativos)."""

from .parametros import parametros, fuentes
from .terreno import homologar, funciones_g, FACTORES
from .conciliacion import conciliar, marcar_atipicos
from .extraccion import extraer_terreno, factor_depreciacion

__all__ = ["parametros", "fuentes", "homologar", "funciones_g", "FACTORES", "conciliar", "marcar_atipicos",
           "extraer_terreno", "factor_depreciacion"]
__version__ = "1.0.0"
