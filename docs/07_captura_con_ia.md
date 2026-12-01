# 07 · Captura de referencias de mercado con una IA

Investigar comparables es la parte más lenta de un avalúo. El sistema usa una IA generativa para pasar anuncios
públicos a una tabla, pero con un **contrato de datos**: una plantilla con columnas, listas y formatos fijos, y un
importador que valida antes de que algo llegue al banco.

## Flujo

```mermaid
flowchart LR
    A[Anuncios públicos<br/>enlaces, texto, capturas] --> B[IA + plantilla vacía]
    B --> C[Plantilla llena .xlsx]
    C --> D{Importador}
    D -->|rechaza| R[Archivo de rechazados<br/>sin ubicación, sin precio,<br/>enlace repetido, posible duplicado]
    D -->|acepta| E[Caso de barrido en la captura]
    E --> F[Revisión humana<br/>abre cada enlace y corrige]
    F -->|firma «Revisado por»| G[(Banco de comparables)]
```

## Reglas de diseño

- **Solo información pública.** A la IA no se le entregan documentos de clientes, estudios registrales, planos ni
  avalúos.
- **Sin datos personales.** El contacto del anunciante no se captura con la IA.
- **No inventar.** Lo que el anuncio no dice queda vacío; las coordenadas solo se anotan si el anuncio publica el
  punto; lo deducido se explica en observaciones.
- **Duplicados.** Se rechaza un enlace ya registrado o una fila a ≤ 30 m de otra con área ±5 % y precio ±10 %.
- **Una oferta sin confirmar** entra con esa marca y pesa menos en el avalúo.
- **Revisión humana obligatoria.** La IA puede leer mal precios, áreas o la ubicación.

## Prompt (versión genérica)

```text
Actúa como asistente de captura de datos de mercado inmobiliario para una firma de avalúos de Costa Rica.

TAREA
Con los anuncios que te doy, llena el archivo adjunto (plantilla de referencias) y devuélvelo como .xlsx.
- Terrenos sin construcción → hoja «Lotes».
- Casas, casas en condominio y apartamentos → hoja «Inmuebles».
- Una fila por anuncio, desde la fila 2. No cambies la fila 1 (claves). No agregues hojas ni columnas.

REGLA PRINCIPAL: NO INVENTAR
- Escribe solo lo que el anuncio dice o muestra. Si un dato no está, deja la celda vacía.
- No estimes coordenadas a partir de la dirección: solo si el anuncio publica el punto, en grados decimales.
- No estimes áreas, edades ni estados. No conviertas monedas.
- Si un dato es dudoso o deducido, explícalo en «observaciones».

COLUMNAS OBLIGATORIAS
tipo («Oferta»; «Venta» solo si el documento prueba un cierre), fecha (aaaa-mm-dd), fuente, enlace,
verificacion («Sin confirmar»), provincia, canton, distrito (nombres oficiales del IGN; si no se puede saber,
vacío), segmento («Residencial» o «Comercial»), moneda («USD» o «CRC»), precio (solo el número).
Lotes: area_terreno y regimen. Inmuebles: tipo_inmueble; casas: area_habitable y area_terreno;
apartamentos: area_privativa y piso.

SOLO SI EL ANUNCIO LO DICE
descripcion (máx. 20 palabras, con tus palabras), direccion, frente, fondo, forma, via, area_construccion,
anio_construccion, estado, habitaciones, banos, parqueos, precio_anterior (si muestra una rebaja), observaciones.
Señal de terreno (solo casas): «Anunciada para negocio», «Anunciada para demoler o por el terreno» o
«Uso actual comercial», copiando en observaciones la frase que la justifica.

NO LLENES
contacto (dato personal), plano o finca (salvo que el anuncio los publique), pendiente, nivel.

FORMATOS
Listas: el valor exacto de la hoja «Listas». Números sin símbolos ni separador de miles, punto decimal.
Un anuncio repetido en dos portales: una sola fila y el otro enlace en observaciones.

AL TERMINAR
Devuelve el .xlsx y una lista corta: filas por hoja, anuncios que dejaste fuera y por qué, y datos deducidos.
```
