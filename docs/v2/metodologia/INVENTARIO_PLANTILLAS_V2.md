# Inventario consolidado de plantillas maestras JMR V2.0 — línea base de optimización

**Estado:** FASE 1 (inventario y línea base) · **No es un cambio de método ni sustituye plantillas oficiales.**
**Fecha de corte:** 3-dic-2026 · **Origen:** exportación .xlsx de las plantillas de Drive (`JMR V2 · Estándar 5 FY + LTM · Validación técnica` y `MODELO JMR V2.0 COLOMBIA / COPIA BASE`). Las plantillas de Drive no se modificaron; las exportaciones se conservaron de solo lectura con SHA-256 (ver `SHA256_LINEA_BASE.txt`).
**Medición:** `scripts/plantillas/inventario.py`, `dependencias.py`, `preservacion.py` (reutilizables como validadores comunes).

## 1. Inventario (10 plantillas vigentes)

| Plantilla | Motor Damodaran | Pestañas | Ocultas | Damodaran | JMR (visibles/ocultas) | Fórmulas | Motor simple (fórm.) | Comentarios | Desplegables |
|---|---|--:|--:|--:|--:|--:|--:|--:|--:|
| Operativas · FCFF Simple Ginsu | fcffsimpleginzu | 42 | 20 | 17 | 25 | 121,407 | 117,451 | 77 | 20 |
| Alto crecimiento | higrowth | 35 | 16 | 10 | 25 | 56,155 | 52,788 | 54 | 2 |
| Financieras · DDM | divginzu | 35 | 15 | 9 | 26 | 22,811 | 20,408 | 25 | 4 |
| Financieras · exceso de retorno | eqexret | 30 | 10 | 4 | 26 | 19,670 | 17,783 | 28 | 3 |
| Holdings · SOTP | illGE (SOTP) | 27 | 7 | 0 | 27 | 69,026 | 66,197 | 1 | 2 |
| COLOMBIA · Operativa | fcffsimpleginzu | 37 | 20 | 17 | 20 | 123,290 | 117,451 | 92 | 20 |
| COLOMBIA · Alto crecimiento | higrowth | 29 | 13 | 10 | 19 | 58,018 | 52,788 | 53 | 2 |
| COLOMBIA · Financiera DDM | divginzu | 29 | 14 | 9 | 20 | 24,582 | 20,408 | 24 | 4 |
| COLOMBIA · Financiera exceso de retorno | eqexret | 24 | 9 | 4 | 20 | 21,441 | 17,783 | 27 | 3 |
| COLOMBIA · Holdings | illGE (SOTP) | 21 | 6 | 0 | 21 | 70,889 | 66,197 | 0 | 2 |

Notas de lectura: «JMR» agrupa las capas de este modelo (vistas, estados, indicadores, escenarios, motor simple, auxiliares). Las cifras de Damodaran son las pestañas originales del libro de Stern presentes en la plantilla.

Otras plantillas/candidatas vistas en Drive y **fuera de este alcance de modificación**: `PLANTILLA · JMR V2 · Operativas · diseño simple · EN BLANCO.xlsx`, `PLANTILLA JMR V2 · Operativas · corrección WACC · CANDIDATA EN BLANCO` y las versiones «versión anterior» de Colombia (históricas, conservar como respaldo).

## 2. Hallazgos medidos

### 2.1 Arquitectura de datos (operativa Ginsu; mismo patrón en las demás)
- `JMR Estados` (oculta) es la **única entrada de datos reportados**: ninguna hoja la alimenta y alimenta a todas (236 174 referencias desde `JMR Motor simple`; `Input sheet` la lee en 24 celdas). Esa es la fuente única que se debe conservar.
- **Capas de presentación redundantes** (derivadas de `JMR Estados`, que nadie más consume): `Estado de resultados`, `Balance general`, `Flujo de efectivo` (vistas resumidas, 0 consumidores) **y** `Income Statement`, `Balance Sheet`, `Cash Flow Statement` (patrón AAPL A-1.2). Dos formatos de los mismos tres estados.
- **Siete hojas de ratios** (`Trailing Valuation`, `Forward Valuation`, `Dividendos`, `Márgenes`, `Eficiencia de capital`, `Salud Financiera`, `Por acción`) **más** `JMR Indicadores`: indicadores calculados cinco veces desde las mismas bases. `Forward Valuation` y `Dividendos`/`Márgenes`/`Salud Financiera`/`Por acción`/`Eficiencia de capital` no tienen consumidores internos (son hojas terminales).
- `Entradas históricas auxiliares` (oculta) alimenta `Income Statement`, `Eficiencia de capital` y `Trailing Valuation` y depende de `Balance Sheet`: hay **referencias cruzadas en ambos sentidos entre hojas** (Income Statement ↔ auxiliar ↔ Balance Sheet; no se verificó si es circular a nivel de celda) que complican la auditoría.
- `JMR Conservador/Base/Optimista` son tres copias de 99–110 fórmulas del mismo cálculo, leídas de `JMR Motor simple` (198 referencias cada una); `JMR Motor simple` concentra 96–97 % de las fórmulas (117 451 de 121 407 en Ginsu).
- `JMR Anexos` y `JMR Fuentes` casi no tienen fórmulas (6 y 0 en Ginsu): `JMR Fuentes` está vacía en la operativa (10 celdas, 0 fórmulas) y por tanto la trazabilidad por dato no está automatizada en esa plantilla.
- Las plantillas Colombia reemplazan las 7 hojas de ratios por `JMR Indicadores`/`JMR Estados` ampliados (1 206–1 334 fórmulas vs 72–286) y añaden `JMR Configuración Colombia` (+ `JMR WACC COP - Control` en la operativa). Son dos estándares distintos para lo mismo: **falta de homogeneidad**.

### 2.2 Integridad de Damodaran (prueba `preservacion.py`)
| Par comparado | Resultado |
|---|---|
| Operativa internacional ↔ Colombia | 17/17 pestañas Damodaran idénticas (celdas, fórmulas, comentarios, desplegables, visibilidad) |
| Exceso de retorno ↔ Colombia | 4/4 idénticas |
| DDM ↔ Colombia | 9/9 idénticas |
| Alto crecimiento ↔ Colombia | 10/10 idénticas |
| Holdings ↔ Colombia | **0 pestañas Damodaran en ambas** (ver §2.3, punto 1) |
Prueba negativa del propio comparador: al eliminar una hoja y alterar una celda de una copia, la detecta (código de salida 1).

### 2.3 Incidencias (pendientes de decisión o corrección)
1. **Holdings SOTP no contiene ninguna pestaña del libro Damodaran `illGE`** (`SOTP Valuation`); el motor es `JMR Motor simple` con `JMR Negocios`. Contradice «no eliminar pestañas originales de Damodaran» si se pretende que el motor sea el de Damodaran. `docs/v2/metodologia/FUENTES_DAMODARAN.md` registra que `illGE` se usó en «modo réplica» y que `ill16p6` NO es SOTP. Decisión requerida: incorporar `illGE` íntegro (oculto) como referencia de auditoría o declarar formalmente que el motor SOTP es propio de JMR.
2. **Estándar de períodos:** carpeta y nombres dicen «5 FY + LTM», la capacidad real de `JMR Estados` es 10 columnas de datos (C:L) y el requisito del propietario es **10 FY + LTM (11 columnas)**. Hace falta una columna adicional o el rediseño del selector de período; el expediente CMG ya muestra FY2016–FY2025 + LTM con **LTM duplicado** (dos columnas «LTM 2026-09-30»), un defecto de plantilla.
3. **Dos formatos aprobados de estados** (vistas «Estado de resultados…» vs. patrón AAPL A-1.2). El requisito «mantener el formato original aprobado» exige que el propietario indique cuál prevalece antes de eliminar el otro.
4. **Las plantillas de Drive no son editables vía el conector** (`canEdit=false`, fueron creadas fuera de él): el trabajo se hará en copias creadas por el conector o en .xlsx locales recuperables.
5. **Gráficos:** las exportaciones no contienen gráficos (0 `xl/charts`). No se puede afirmar que Google Sheets los conserve o los haya perdido respecto a los libros de Stern: se debe cotejar con las copias de referencia sin tocar (`fcffsimpleginzu.xlsx`, `divginzu.xlsx`, `eqexret.xls`, `illGE.xlsx`, `higrowth.xls`) antes de la auditoría.

## 3. Propuesta de optimización (a ejecutar en copias, tras aprobación)
1. **Estados:** conservar `JMR Estados` como única captura (10 FY + LTM, partidas y orden del formato aprobado) y una sola presentación visible; eliminar o ocultar la otra.
2. **Indicadores:** consolidar `Trailing Valuation`, `Forward Valuation`, `Dividendos`, `Márgenes`, `Eficiencia de capital`, `Salud Financiera`, `Por acción` y `JMR Indicadores` en **una** hoja `JMR Indicadores` con bloques por tipo de empresa (financieras: sin EBITDA/ROIC industriales; holdings: por participada).
3. **Escenarios:** un solo bloque de escenario activo + tabla de tres columnas; `JMR Conservador/Base/Optimista` pasan a tres columnas de salida del motor (o se mantienen ocultas si el motor las necesita).
4. **Eliminar `Entradas históricas auxiliares`** eliminando las referencias cruzadas estado↔auxiliar (cálculos de capital invertido en `JMR Indicadores`).
5. **`JMR Fuentes`** con fórmulas que listen automáticamente cada dato y su fuente; `JMR Anexos` solo si aporta algo no cubierto.
6. Un único esquema común (colores, protección, controles, `JMR Inicio`) con variantes `internacional/Colombia` por una hoja de configuración, en lugar de dos estándares.
7. **No tocar** ninguna pestaña, fórmula, comentario ni desplegable de Damodaran; no forzar FCFF sobre DDM/exceso de retorno/SOTP.

## 4. Pruebas de regresión (diseño; aún sin ejecutar)
Para cada tipo, mismos datos y supuestos en referencia y candidata, recalculo con LibreOffice y comparación de: valor por acción (3 escenarios), WACC/Ke, flujos proyectados, valor terminal, sensibilidades 5×5. Tolerancia: 0,5 % (contrato V2) o igualdad exacta cuando solo se mueven vistas. Casos representativos propuestos (existen en Drive): operativa CMG/BSX/EPAM, alto crecimiento NU/AMD; **faltan casos ya valorados verificados** para exceso de retorno, DDM y holdings (por localizar o aprobar). Además `preservacion.py` en cada candidata.

## 5. Estado de entregables del encargo
| Entregable | Estado |
|---|---|
| Inventario consolidado (pestañas antes, Damodaran, fórmulas) | **Hecho** (§1–2) |
| Pestañas después / eliminadas / fórmulas simplificadas / redundancias eliminadas | Pendiente: solo propuestas (§3); no se modificó ninguna plantilla |
| Regresión por tipo | Pendiente (§4); validador de preservación hecho y probado |
| Documentación (AGENTS/CLAUDE, contrato, prompts) | Parcial: referencia en `CLAUDE.md`; el contrato y los prompts **no** se modifican hasta aprobar §3 |
| Auditoría independiente | Pendiente; ningún reemplazo de plantilla oficial |
