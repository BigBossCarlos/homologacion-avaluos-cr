# 06 · Calidad y pruebas

Un avalúo se firma y lo usa un banco para prestar dinero. El sistema se construyó con capas de verificación que se
corren en cada versión.

| Capa | Qué verifica | Cómo |
|---|---|---|
| **Propiedades matemáticas** | Reciprocidad, composición, identidad, monotonía del valor total con el área, simetría de atípicos | Pruebas automáticas sobre lotes al azar (`tests/test_motor.py`) |
| **Pruebas del motor** | Casos con resultado esperado calculado a mano o en la especificación | Python |
| **Paridad Python ↔ Excel** | Que el libro y el motor den la misma cifra | Cientos de escenarios recalculados en LibreOffice sin interfaz y comparados celda por celda |
| **Revisión de fórmulas entre versiones** | Que solo cambió lo que debía cambiar | Diferencia automática de todas las fórmulas de la versión anterior contra la nueva |
| **Macros** | Colas, banco, emisión, importador | Ejecutadas en LibreOffice sin interfaz con escenarios de varios usuarios simultáneos |
| **Prueba de escritorio** | Lo que solo se ve en Excel real (fotos, impresión, avisos de reparación, velocidad) | Lista de pruebas que el usuario corre y firma antes del pase a producción |
| **Validación con casos reales** | Error de predicción con datos de la firma | Validación dejando uno fuera; resultados confidenciales |

## Principios

- **Una especificación ejecutable.** El motor Python es la definición; Excel es la interfaz. Cuando difieren, se
  corrige el que está mal, no se "ajusta" la prueba.
- **Los libros se generan, no se editan.** Un generador construye cada `.xlsm`; dos versiones se pueden comparar
  fórmula por fórmula.
- **Nada inventado.** Un dato que falta queda vacío y declarado; los parámetros sin calibrar se anuncian en el propio
  avalúo.
- **El perito decide lo que es criterio.** El sistema marca atípicos, desbalances y escasez; la exclusión, la excepción
  y el uso concluido los firma una persona con motivo escrito.
- **Cambios pequeños y trazables.** Cada versión tiene su registro de cambios, sus decisiones y sus pruebas.
