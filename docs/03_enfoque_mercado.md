# 03 · Enfoque de mercado: casas y apartamentos

El motor de demostración cubre el terreno. Este documento describe cómo el sistema completo homologa casas y
apartamentos. No incluye los parámetros calibrados.

## Por qué reformular el método tradicional

El método de factores multiplicativos que se enseña en la región (área, superficie construida, coeficiente de uso de
suelo, edad, estado, etc.) se auditó matemáticamente con pares de inmuebles generados al azar. Hubo dos hallazgos:

- **No es recíproco ni transitivo** cuando el factor de superficie construida se combina con el de área: homologar A
  con B y B con A no devuelve el valor inicial, y la diferencia crece con el tamaño de los ajustes.
- **Cuenta dos veces el tamaño**: aplicar un ajuste por superficie a todo el precio, y otro por el lote, hace que
  duplicar la casa y el lote casi triplique el valor (×2.9), cuando lo esperable es a lo sumo el doble.

La respuesta fue separar el precio en sus dos componentes y ajustar cada uno con lo que realmente lo mueve.

## Pasos comunes

- **Precio ajustado:** `vp = P × (1 − d si es oferta) × factor de tiempo − anexos con valor propio`.
- **Valor unitario:** `u = vp / SC` (SC = área habitable más otras áreas ponderadas en casas; área privativa en
  apartamentos).
- **Depreciación Ross-Heidecke:** `FD = [1 − ½(x + x²)] × (1 − C/100)`, con `x = edad / vida útil` y `C` según el
  estado de conservación.
- **Calidad:** cociente de valores de reposición por m² según la tipología constructiva (tablas del ONT).
- **Escala:** `(SC_sujeto / SC_comparable)^k`, con `k` negativo: el valor por m² baja con el tamaño. La simulación
  detectó que el signo documentado en una versión temprana invertía el ajuste y duplicaba el error; se corrigió y
  quedó una prueba que lo vigila.

## Modelo A · casas con lote propio

El precio se separa en terreno y construcción mediante la participación del terreno en el precio:

> pvt = valor del lote del comparable / precio ajustado
> Fh = [pvt · f_terreno + (1 − pvt) · f_construcción] × F_otros
> u_homologado = u × Fh

- `f_terreno` ajusta solo el lote (por valores unitarios de terreno, por factores de forma y área, o por regresión).
- `f_construcción = FD_rel × calidad_rel × escala` ajusta solo la casa.
- Cuando el avalúo usa costo y mercado a la vez, el valor del lote del sujeto sale del cálculo de terreno del mismo
  avalúo, con trazabilidad para no aplicar dos veces la misma prima.

## Modelo B · apartamentos

> θ = parte del precio que es construcción (costo depreciado / precio), acotada a [0, 1]
> Fh = [(1 − θ) · R_ubicación + θ · FD_rel · calidad_rel] × F_nivel × F_vista × F_amenidades × F_escala

El terreno común atribuible al apartamento no se homologa como un lote: se refleja en `R_ubicación`.

## Peso y controles

- Peso inversamente proporcional al ajuste bruto del comparable (con un piso, para que comparables casi idénticos
  pesen parecido) y recargos por oferta o por dato clave faltante, con tope de peso por comparable.
- Controles: la homologación no debe aumentar la dispersión; ajuste bruto máximo; participación del terreno en rango;
  θ entre 0 y 1; mínimo de comparables; parámetros sin calibrar declarados; atípicos; CV máximo; y, si se usan ambos
  enfoques, contraste costo–mercado.
- El rango de valor (más o menos un porcentaje) queda en el control interno como indicador de calidad; el informe para
  el cliente lleva el valor puntual concluido.

## Cómo se calibró

Con comparables reales de avalúos emitidos y ofertas de portales, cada comparable se predijo con los demás de su
avalúo (validación dejando uno fuera) y se compararon el método tradicional, el reformulado y "sin homologar". Los
datos y resultados son confidenciales; la conclusión general fue que el método reformulado **no empeora** frente a
no homologar y evita los errores grandes del método multiplicativo completo cuando la superficie o la edad difieren
mucho.
