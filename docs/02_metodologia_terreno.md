# 02 · Metodología de homologación de terrenos

Convención: `ln` es logaritmo natural. Los valores numéricos citados son los del motor de demostración
(`homologacion/parametros.py`): públicos cuando se indica la fuente, ilustrativos en los demás casos.

## 1. Idea central: factores como cocientes

Cada característica del lote se mide con una función `g`. El factor de un comparable es

> F_j = g_j(sujeto) / g_j(comparable)      G = Π F_j

Un cociente es **recíproco** (homologar A contra B y luego B contra A devuelve el valor inicial) y **componible**
(F(A,C) = F(A,B)·F(B,C)). Sumar porcentajes no cumple ninguna de las dos cosas y el resultado depende del orden.

## 2. Área equivalente y forma

- Área útil `U` = área − área afectada. `H` = área afectada × valor relativo (0 a 1).
- **Área equivalente `E = U + H`**: los m² "de valor pleno".
- **Núcleo regular**: `N = mín(frente × fondo, U)`; proporción `r = fondo / frente`.
- `t = mín(1, (r_max / r)^γ)`: castiga el fondo excesivo. `r_max` = 3 residencial, 2 comercial (Laurent).
- `W = N + c_res·(U − N)`: el remanente irregular vale `c_res` = 0.50 (reglamento del Estado de México, art. 60-III).
- Si `r > r_max` también se prueba el núcleo truncado y se elige el de mayor `t·W`. Elegir "el núcleo de mayor área"
  crea saltos: un centímetro de diferencia puede mover el valor decenas de por ciento; `t·W` es continuo.

## 3. Funciones g

| Factor | g |
|---|---|
| Área | (E / E_tipo)^(−ε), ε = 0.33 (ONT 2018) |
| Regularidad | (W + H) / E |
| Proporción | (t·W + H) / (W + H) |
| Ubicación en la manzana | premio diluido con el área: 1 + (u − 1)·mín(1, E_tipo/E) si u > 1; u si u ≤ 1 (u del ONT 2018) |
| Vía | tabla por clase de vía |
| Pendiente | exp(−λ·máx(0, m − m₀)), λ = 1/78 (ONT 2018) |

Restricciones de coherencia: `ε + γ < 1` (agregar fondo no reduce el valor total) y `ε ≤ c_res ≤ 1 − γ`.

## 4. Valor homologado

> V = (P / E_comparable) × f × T × G

`f` = negociación (venta = 1; oferta sin dato = 0.95), `T` = tiempo. En el sistema completo se suman además los costos
de adecuación como **monto** y no como porcentaje.

## 5. Alertas por comparable

`L_j = |ln F_j|` y `AB = Σ L_j`. Si un factor supera 0.20 (≈ factor 1.22, cercano al tope de 1.2 del ONT 2018) o el
acumulado supera 0.30, el comparable queda **en revisión** y solo entra con una excepción escrita.

## 6. Conciliación

**Pistas.** Con al menos 3 ventas admitidas concluye la pista primaria y las ofertas no pesan. Si no, concluye la pista
de apoyo (ventas y ofertas) y el resultado se rotula para corroborar. Con 1 o 2 comparables el sistema concluye con una
alerta crítica de evidencia insuficiente que exige justificación.

**Pesos por varianza inversa.**

> var_i = σ₀² + Σ(ρ_j · ln F_ij)² + σ_oferta² (si es oferta en la pista de apoyo) + σ_d²·(1 − e^(−d_i/a))
> w_i = (1/var_i) / Σ(1/var_k)      ln V = Σ w_i · ln V_i

- `σ₀`: ruido de mercado que ningún factor explica.
- `ρ_j`: incertidumbre relativa de cada factor; un ajuste grande hace menos fiable al comparable.
- El último término es un **variograma exponencial**: dos lotes se parecen menos cuanto más lejos están. Sin
  coordenadas se supone una distancia según la división territorial.

**Banda al 95 %.**

> σ² = (2σ₀² + (n − 1)·s²) / (n + 1)      (s = dispersión observada antes de excluir)
> EE² = σ²·Σw² + Σw²·var_dist + Σ(ρ_j·B_j)²,   B_j = Σ w_i · ln F_ij  (balance con signo)
> Banda = V · exp(± t₀.₉₇₅,ₙ₊₁ · EE)

Mezclar `s` con `σ₀` evita bandas irrealmente angostas con 3 comparables muy parecidos por azar. El término de balance
agranda la banda cuando todos los comparables quedan del mismo lado del sujeto (todos más grandes, por ejemplo): ahí el
error de un exponente no se cancela.

## 7. Atípicos

Medida: `V_i` contra la mediana de los **demás** (la media se contamina con el propio dato dudoso), en logaritmos: el
doble y la mitad cuentan igual. Iterativo, mientras queden más de 3. **El sistema marca; el perito decide** forzar su
uso o su exclusión, con motivo. La exclusión automática baja el CV y aparenta una precisión que no existe
([05 · Simulación](05_simulacion.md)).

## 8. Controles

| Control | Regla |
|---|---|
| Comparables suficientes | n ≥ 3 |
| Dispersión | CV después de homologar ≤ máximo |
| Homologar ayuda | CV después ≤ CV antes + 2 puntos |
| Atípicos | ninguno sin tratar |
| Balance | aviso si \|B_j\| > 0.10 en algún factor |

## 9. Índice de idoneidad (banco de comparables)

Para ordenar candidatos del banco el sistema calcula un índice de 0 a 100 que combina diferencia de tamaño, distancia,
antigüedad del dato, calidad de la fuente (venta documentada, oferta confirmada, oferta sin confirmar) y el tamaño de
los ajustes. **No es un peso**: usarlo en la conciliación contaría dos veces lo que la varianza ya castiga. Sirve para
proponer y para advertir. Su fórmula de producción no se publica.
