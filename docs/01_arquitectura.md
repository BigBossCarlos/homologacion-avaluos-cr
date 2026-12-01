# 01 · Arquitectura del sistema

Descripción funcional del sistema en producción. Los nombres de archivos, rutas, infraestructura y parámetros
internos se omiten a propósito.

## Componentes

```mermaid
flowchart TB
    subgraph Captura["Captura (oficina)"]
        K1[Libros de digitación<br/>uno por persona]
        K2[Importador de referencias<br/>asistido por IA]
        K3[Libro maestro de casos<br/>consecutivos, peritos, estado]
    end
    subgraph Banco["Banco de comparables"]
        B1[(Lotes)]
        B2[(Casas y apartamentos)]
        B3[(Anuncios por verificar)]
        B4[(Bitácora de selecciones)]
    end
    subgraph Avaluo["Libro del avalúo (perito)"]
        A1[Entradas<br/>sección 0 decide qué filas aplican]
        A2[Referencias<br/>comparables de terreno y de mercado]
        A3[Construcciones<br/>costo de reposición y depreciación]
        A4[Resultado<br/>conciliación y controles]
        A5[Informe PDF]
    end
    K1 & K2 -->|colas| K3
    K3 -->|referencias revisadas| B1 & B2
    B1 & B2 -->|búsqueda| A2
    A1 --> A2 --> A4
    A3 --> A4 --> A5
    A2 -->|guardar en el banco| B4
    A5 -->|registro de emisión| K3
```

| Pieza | Responsabilidad | Decisión de diseño |
|---|---|---|
| **Libro del avalúo** | Un archivo por avalúo, creado desde una plantilla | El perito ve todas las fórmulas: el cálculo es auditable sin abrir código |
| **Sección 0 de Entradas** | Enfoque, tipo de inmueble, régimen y segmento | Decide qué filas se muestran y cuáles se exigen; no bloquea celdas dinámicamente (el libro no se vuelve lento) |
| **Banco de comparables** | Un único registro de la firma, con las mismas columnas que el libro | Un solo diccionario de datos para captura, banco y avalúo: no hay traducción de campos |
| **Búsqueda en el banco** | Propone candidatos del mismo cantón o dentro de un radio, ordenados por idoneidad | La búsqueda es repetible: con el mismo banco devuelve la misma tabla y respeta lo que el perito ya decidió |
| **Bitácora de selecciones** | Registra qué propuso la búsqueda y qué eligió el perito, con motivo | Es el dato que permitirá calibrar el índice de idoneidad contra el criterio experto |
| **Colas** | Los aportes al banco y a los casos se escriben como archivos en una cola y se consolidan después | Varias personas trabajan a la vez sin bloquear un libro abierto todo el día |
| **Emisión** | Botón «Generar avalúo»: bloquea si el avalúo está incompleto, genera el PDF y registra los valores emitidos | El informe para el cliente nunca muestra advertencias internas; muestra las excepciones justificadas por el perito |

## Motor de referencia y paridad

Las fórmulas viven dos veces: en Excel (lo que usa el perito) y en un motor Python (la especificación ejecutable).
Cada versión se valida corriendo los mismos escenarios en ambos y comparando cifra por cifra. Si difieren, la versión
no se entrega. Esto permitió iterar rápido (unas 20 versiones) sin romper lo que ya funcionaba.

```mermaid
flowchart LR
    S[Especificación] --> P[Motor Python]
    S --> G[Generador de libros<br/>Python → .xlsm]
    G --> X[Libros Excel]
    P --> R1[Resultados esperados]
    X -->|recálculo sin interfaz| R2[Resultados del libro]
    R1 & R2 --> C{¿Paridad?}
    C -->|sí| E[Entrega]
    C -->|no| S
```

Los libros no se editan a mano: un generador en Python los construye (hojas, fórmulas, validaciones, formato
condicional, nombres definidos y macros). Así cada versión es reproducible y comparable con la anterior.

## Seguridad y datos

- Los comparables y los avalúos viven en una carpeta compartida con permisos por rol.
- La IA solo recibe anuncios públicos; nunca documentos de clientes, estudios registrales ni avalúos.
- Lo importado no llega al banco sin revisión humana y firma de quien revisó.
- Las referencias sin verificar entran con esa marca y pesan menos.
