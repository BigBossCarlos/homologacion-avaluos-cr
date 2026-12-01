# 05 · Qué enseñó la simulación estadística

Antes de calibrar con datos reales, el método se sometió a un banco de pruebas sintético: casi 2 millones de avalúos
simulados (lotes, casas y apartamentos) con un mercado "verdadero" conocido. Cada réplica inventa un sujeto y sus
comparables, les pone precio con coeficientes desviados de los del modelo y un ruido que ningún factor explica, y mide
el error del valor concluido. Todo lo de este documento es **sintético**; las decisiones finales se tomaron después
con datos reales, que no se publican.

`simulacion/montecarlo.py` reproduce una versión reducida (24,000 réplicas, ~10 s).

## Hallazgos

### 1. Homologar reduce el error a menos de la mitad (si el modelo describe bien el mercado)

| Ruido de mercado | Sin homologar | Homologado (motor) | Mejora |
|---|---:|---:|---:|
| 5 % | 14–16 % | 5–6 % | 62–64 % |
| 10 % | 15–17 % | 7–8 % | 52–57 % |
| 15 % | 16–18 % | 8–10 % | 43–48 % |

Rango según 3 a 6 comparables. Tabla completa en [`simulacion/resultados.md`](../simulacion/resultados.md).

### 2. El lado importa más que la distancia

Cinco comparables 50 % más grandes que el sujeto sesgan el valor entre −3.6 % y +4.5 % si el exponente de área real
difiere del supuesto; dos más grandes y dos más pequeños, menos de 1 %. Con comparables a ambos lados el error del
exponente se cancela. Por eso la banda incluye el **balance** de cada factor y el sistema avisa cuando todos los
comparables quedan del mismo lado.

### 3. Más comparables, menos error

Pasar de 3 a 6 comparables parecidos bajó el error cerca de 28 %. Con 3 comparables y ruido de 15 %, casi uno de cada
tres avalúos falló por más de 10 %.

### 4. Excluir atípicos de forma automática daña los datos sanos

| Ruido | Avalúos con al menos una exclusión (sin atípicos reales) | CV reportado | Error real |
|---|---:|---|---|
| 10 % | 21 % | 10.1 % → 8.9 % | 4.4 % → 5.0 % |
| 15 % | 59 % | 14.7 % → 9.9 % | 6.4 % → 9.0 % |
| 20 % | 82 % | 19.3 % → 10.3 % | 8.6 % → 13.2 % |

Excluir de más **baja el CV y sube el error a la vez**: el avalúo aparenta una precisión que no tiene. Decisión: el
sistema marca y el perito decide. Además, la medida relativa `(V − mediana)/mediana` no es simétrica (detecta mejor un
comparable 1.5 veces arriba que su espejo 0.67 veces abajo); se cambió a logaritmos.

### 5. Ofertas

Con tres ventas, sumar tres ofertas ayuda solo si el descuento supuesto acierta; si el descuento real es mayor, el
valor se sesga hacia arriba. Decisión: con 3 ventas, las ofertas no pesan.

### 6. Un error de signo

En el enfoque de mercado, el exponente de escala documentado en una versión temprana tenía el signo contrario y
duplicaba el error. No estaba en uso (venía en 0), pero la simulación lo encontró antes que un avalúo real.

## Límites

- El mercado simulado tiene la forma del modelo; si el real tiene otra, el error será mayor.
- Los cortes sugeridos dependen del ruido de mercado supuesto, que debe medirse con expedientes reales.
- Ningún parámetro queda validado sin **precios de cierre**: la simulación orienta, no calibra.
