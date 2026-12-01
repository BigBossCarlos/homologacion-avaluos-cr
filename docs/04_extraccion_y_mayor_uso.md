# 04 · Terreno por extracción y mayor y mejor uso

## El caso

En muchas zonas urbanas consolidadas no hay lotes baldíos en venta, pero sí casas. Sin comparables de terreno, el
enfoque de costo se queda sin el valor del lote. La extracción lo obtiene del mercado de casas:

> terreno = precio ajustado − costo de reposición depreciado de la construcción − obras complementarias

(`homologacion/extraccion.py`, ejemplo en `ejemplos/ejemplo_extraccion.py`).

## Reglas

| Regla | Razón |
|---|---|
| **Parte mínima de terreno en el precio** | Si la construcción es casi todo el precio, un error de 10 % en su costo se vuelve un error enorme en el residuo. Por debajo del mínimo no se extrae |
| **Varianza adicional proporcional a costo / terreno** | El terreno extraído entra a la conciliación junto a los lotes reales, pero pesa menos cuanto más depende del costo estimado |
| **Mismas reglas que un lote** | El terreno extraído pasa por los mismos factores, alertas, atípicos y controles |
| **Clasificación revisada** | Tipología, edad y estado de la casa los propone quien digita y los valida un perito; sin esa revisión, la casa no se usa para extraer |
| **Casas sin aporte de construcción** | Una casa anunciada "para demoler" o "por el terreno" se marca: su precio es casi todo terreno |
| **En segmento comercial, la vía es obligatoria** | El valor del suelo comercial depende mucho de la jerarquía de la vía; sin ese dato no se extrae |

Los valores de partida de esos umbrales se calibran con casos reales antes de fijarlos.

## Mayor y mejor uso

En un inmueble comercial con construcción, el libro muestra los dos escenarios sin elegir el mayor:

- **Uso actual:** terreno + construcción depreciada.
- **Redesarrollo:** el terreno como si estuviera libre, menos el costo de demolición (construcción = 0).

El perito declara cuál es el uso concluido y lo justifica. La decisión es profesional, no automática: el sistema da
los números y deja trazado el criterio.
