# Homologación de terrenos para avalúos · Costa Rica

**Motor de demostración y documentación técnica de un sistema de avalúos semiautomáticos de inmuebles urbanos:
homologación de comparables, conciliación estadística, controles de calidad y terreno por extracción.**

> **Aviso.** Este repositorio es una **reimplementación educativa**. No contiene datos de clientes, expedientes,
> precios reales ni los parámetros calibrados del sistema en producción. Todos los datos son **sintéticos**. Los
> parámetros con fuente pública (ONT, Laurent, reglamentos publicados) se citan; los demás son **ilustrativos**
> (`homologacion/parametros.py` dice cuál es cuál). Se publica con autorización de **Consultécnicos LMMS S.A.**, la firma
> donde se desarrolló el sistema. No sustituye el criterio de un perito.

---

## El problema

En un avalúo de terreno, el perito compara el lote con 3 a 6 ventas u ofertas cercanas y ajusta cada una por sus
diferencias (área, forma, frente y fondo, ubicación en la manzana, vía, pendiente). En la práctica ese ajuste suele
hacerse con porcentajes sumados en una hoja de cálculo distinta para cada caso. Eso trae tres problemas:

- **No es coherente:** sumar porcentajes depende del orden y no es recíproco; dos peritos con los mismos datos llegan
  a valores distintos.
- **No mide su incertidumbre:** el informe da un número, pero no dice cuánto confiar en él ni qué comparable lo mueve.
- **No escala:** cada avalúo se arma a mano, y los comparables que la firma ya pagó por investigar no se reutilizan.

## Lo que construí

Un sistema de avalúos de inmuebles urbanos (lotes, casas y apartamentos) para **Consultécnicos LMMS S.A.**, firma
costarricense de avalúos y consultoría técnica, desarrollado en ~20 versiones iterativas con pruebas en cada una:

| Componente | Qué hace |
|---|---|
| **Libro del avalúo** (Excel + VBA) | El perito ingresa el sujeto y los comparables; el libro homologa, concilia, aplica los controles y arma el informe en PDF. Enfoques de costo y de mercado, y el terreno por extracción |
| **Motor de referencia** (Python) | Implementa las mismas fórmulas fuera de Excel. Cada versión se verifica con pruebas de **paridad Python ↔ Excel** sobre cientos de escenarios |
| **Banco de comparables** | Registro único de la firma. Busca candidatos por cercanía e idoneidad y registra qué propuso la búsqueda y qué eligió el perito, con su motivo |
| **Libro de captura** | Digitación de casos y referencias por el personal de oficina, con colas para que varias personas trabajen a la vez sobre una carpeta compartida |
| **Importador asistido por IA** | Una IA extrae los datos de anuncios públicos a una plantilla con contrato fijo; el importador rechaza duplicados y filas incompletas, y una persona revisa antes de que algo llegue al banco ([docs/07](docs/07_captura_con_ia.md)) |

```mermaid
flowchart LR
    A[Anuncios públicos] -->|IA + plantilla| B[Libro de captura]
    O[Oficina] --> B
    B -->|cola revisada| C[(Banco de comparables)]
    C -->|búsqueda por cercanía e idoneidad| D[Libro del avalúo]
    P[Perito] --> D
    D --> E[Homologación · conciliación · controles]
    E --> F[Informe PDF]
    D -->|guardar selección| C
    M[Motor Python] -.paridad.-> E
```

Detalle en [docs/01_arquitectura.md](docs/01_arquitectura.md).

## Este repositorio

El motor de demostración reproduce la **lógica** del sistema (no su configuración de producción) en Python puro:

```
homologacion/
  parametros.py     parámetros con su fuente (pública o ilustrativa)
  terreno.py        funciones g, núcleo regular, factores y valor homologado
  conciliacion.py   pistas ventas/ofertas, pesos por varianza inversa, atípicos, banda 95 %, controles
  extraccion.py     terreno por extracción (método residual con Ross-Heidecke)
  geo.py            distancia (haversine) y variograma de valor por distancia
datos/              generador de datos sintéticos y ejemplos
ejemplos/           ejemplo_terreno.py, ejemplo_extraccion.py
simulacion/         Monte Carlo: homologar frente a promediar
tests/              pruebas de propiedades (reciprocidad, composición, simetría, umbrales)
docs/               metodología, arquitectura, simulación, calidad y captura con IA
```

```bash
pip install -r requirements.txt
python ejemplos/ejemplo_terreno.py       # avalúo de un lote con 6 comparables
python ejemplos/ejemplo_extraccion.py    # terreno a partir de casas vendidas
python simulacion/montecarlo.py          # ~10 s
python -m pytest -q                      # 11 pruebas
```

Salida del ejemplo de terreno (datos sintéticos):

```
Comp. Tipo        Área  Vía    Ubicación  $/m² orig.       G  $/m² hom.    km    Peso  Estado
C01   Venta        443    A    Medianero       225.7   1.113      251.2   0.5   26.5%  admitido
C02   Venta        326    A    Medianero       201.8   1.018      205.4   2.5   17.0%  admitido
C03   Venta        334    A    Medianero       255.5   1.014      259.2   0.2   33.1%  admitido
C04   Venta        328    A    Medianero       218.3   1.036      226.1   0.9   23.4%  admitido
C05   Oferta       374    A    Medianero       261.0   1.053      261.1   1.2    0.0%  no pesa (concluye la pista primaria)
C06   Oferta       248    B    Medianero       310.9   0.967      285.7   0.1    0.0%  no pesa (concluye la pista primaria)

Valor unitario concluido: 239.3 por m² equivalente (banda 95 %: 192.9 a 296.8)
Valor total del terreno: 76,570   ·   valor verdadero (simulado): 78,449   ·   error: -2.4%
```

## Resultado de la simulación

![Error del valor según el método](assets/simulacion_error.png)

En 24,000 avalúos sintéticos, homologar bajó el error típico del valor del terreno **entre 43 % y 64 %** frente a
promediar precios por m², según el ruido del mercado ([tabla completa](simulacion/resultados.md)).

**Cómo leerlo, sin exagerar:** el mercado simulado tiene la misma forma que el modelo (con coeficientes desviados al
azar), así que la simulación muestra el beneficio **cuando el modelo describe bien el mercado**. Con un mercado de otra
forma, la ganancia es menor. La ponderación por varianza inversa apenas mejora a la media simple cuando todos los
comparables son parecidos; su valor está en no dejar que un comparable lejano o muy ajustado domine el resultado.
Solo los precios de cierre reales validan un modelo de avalúo. Ver [docs/05_simulacion.md](docs/05_simulacion.md).

## Decisiones técnicas destacadas

1. **Factores como cocientes de funciones g** (`F = g(sujeto)/g(comparable)`): recíprocos y componibles. Las pruebas
   lo verifican sobre lotes al azar.
2. **Pesos por varianza inversa**: cada comparable pesa según la incertidumbre de sus ajustes, su distancia al sujeto
   y su tipo (venta u oferta), en vez de reglas fijas que podían dar más de la mitad del peso a un solo dato.
3. **La distancia cambia el peso, no el precio**: un variograma exponencial modela cuánto se parecen dos lotes según
   lo lejos que estén.
4. **Atípicos simétricos y sin exclusión automática**: el doble y la mitad cuentan igual (en logaritmos). El sistema
   marca y el perito decide con motivo escrito: excluir de más baja el CV y aparenta una precisión que no existe.
5. **Ventas antes que ofertas**: con 3 ventas admitidas, las ofertas no pesan; si no, el resultado se rotula para
   corroborar.
6. **Banda con t de Student** que no se angosta artificialmente con pocos comparables.
7. **Terreno por extracción con umbral**: si la construcción es casi todo el precio, el residuo no es fiable y no se
   extrae.
8. **Paridad entre dos implementaciones** (Python y Excel) como red de seguridad en cada versión
   ([docs/06](docs/06_calidad_y_pruebas.md)).

## Documentación

| Documento | Tema |
|---|---|
| [01 · Arquitectura](docs/01_arquitectura.md) | Componentes, flujo de datos y trabajo multiusuario |
| [02 · Metodología de terreno](docs/02_metodologia_terreno.md) | Fórmulas, pesos, banda, atípicos y controles |
| [03 · Enfoque de mercado](docs/03_enfoque_mercado.md) | Casas y apartamentos: separar terreno y construcción |
| [04 · Extracción y mayor y mejor uso](docs/04_extraccion_y_mayor_uso.md) | Terreno sin lotes en la zona |
| [05 · Simulación](docs/05_simulacion.md) | Qué enseñó la simulación estadística |
| [06 · Calidad y pruebas](docs/06_calidad_y_pruebas.md) | Paridad, pruebas automáticas y pruebas en Excel |
| [07 · Captura con IA](docs/07_captura_con_ia.md) | Extraer referencias de anuncios con una IA, sin inventar datos |

## Tecnologías

Python (numpy, openpyxl, matplotlib, pytest) · Excel y VBA · LibreOffice sin interfaz para pruebas automáticas de
macros · IA generativa con contrato de datos para la captura · marcos de valuación IVS y referencias del ONT.

## Autor

**Arq. Carlos Piedra Madrigal** · Gerente de Inteligencia de Negocios en Consultécnicos LMMS S.A. · M.Sc. Business
Intelligence & Analytics · MBA · perito valuador con más de 1,000 avalúos bajo IVS. Diseño del criterio de valuación, especificación y dirección del proyecto; implementación con
asistencia de IA.

Licencia: [MIT](LICENSE) para el código de este repositorio.

---

### English summary

Educational re-implementation of a semi-automated **land-appraisal engine** built for Consultécnicos LMMS S.A., a Costa Rican valuation firm
(published with the firm's authorization):
ratio-based comparable adjustments (reciprocal and composable), inverse-variance weighting with a distance
variogram, symmetric log-scale outlier flags, Student-t confidence bands, quality controls, and land value by
extraction (residual method). The production system runs in Excel/VBA with a Python reference engine verified by
Python–Excel parity tests, a shared comparables bank, multi-user capture queues and an AI-assisted listing importer.
**No client data or production parameters are included; all data are synthetic.** In a 24,000-case Monte Carlo
simulation, adjusting comparables cut the land-value error by 43–64 % versus averaging raw price per m², under the
stated assumption that the simulated market shares the model's form.
