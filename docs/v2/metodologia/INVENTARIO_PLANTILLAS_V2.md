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

## 4. Pruebas de regresión (diseño)
Para cada tipo, mismos datos y supuestos en referencia y candidata, recalculo con LibreOffice y comparación de: valor por acción (3 escenarios), WACC/Ke, flujos proyectados, valor terminal, sensibilidades 5×5. Tolerancia: 0,5 % (contrato V2) o igualdad exacta cuando solo se mueven vistas. Casos representativos propuestos (existen en Drive): operativa CMG/BSX/EPAM, alto crecimiento NU/AMD; **faltan casos ya valorados verificados** para exceso de retorno, DDM y holdings (por localizar o aprobar). Además `preservacion.py` en cada candidata.

## 4b. Fase 2 · candidatas v2.1 ejecutadas (3-dic-2026, copias hechas por el conector, SIN AUDITAR)
Decisiones del propietario: incorporar illGE a Holdings; **10 columnas + LTM (11)**; formato aprobado Income Statement / Balance Sheet / Cash Flow Statement (visibles y ordenados); sin gráficos en la plantilla (van en el PDF); trabajo en copias.
Cambios aplicados por `scripts/plantillas/optimizar_plantilla.py` (una columna de período nueva, tres vistas duplicadas eliminadas, siete hojas de ratios → `Ratios`, referencias «período previo» corregidas, etiquetas «FY n» renumeradas, contadores PENDIENTE/N/D y umbral de OK por columna con encabezado, control «Ejercicios consecutivos» para 11 columnas).

| Plantilla | Pestañas antes | Pestañas después | Damodaran idénticas (celdas, fórmulas, comentarios, desplegables, visibilidad) |
|---|---|---|---|
| Operativas · Simple Ginsu | 42 | 33 | 17 / 17 |
| Alto crecimiento · higrowth | 35 | 26 | 10 / 10 |
| Financieras · DDM | 35 | 26 | 9 / 9 |
| Financieras · exceso de retorno | 30 | 21 | 4 / 4 |
| Holdings · SOTP (con illGE incorporado) | 33 | 24 | 6 / 6 |
| Colombia · operativa | 37 | 34 | 17 / 17 |
| Colombia · alto crecimiento | 29 | 26 | 10 / 10 |
| Colombia · DDM | 29 | 26 | 9 / 9 |
| Colombia · exceso de retorno | 24 | 21 | 4 / 4 |
| Colombia · holdings | 27 | 24 | 6 / 6 |

Verificadores: `preservacion.py --col-nueva` (0 diferencias en las 10), `uniformidad.py` (columnas D/E iguales a la vecina trasladada; 0 diferencias en la plantilla probada de Colombia), `regresion.py` (valores recalculados con LibreOffice e iteración; mismos datos CMG inyectados en base y candidata).

**Regresión numérica (celdas comparadas / diferencias):** fin_ddm 51,737 / 0 antes de la corrección de «período previo» (ver nota), Ginsu 117,570 / 0, alto 87,224 / 0, holdings 47,361 / 0 en la pipeline anterior; tras la corrección, las únicas diferencias son las **esperables por la columna nueva vacía** (la segunda columna ahora mide variación contra la nueva, vacía → N/D) y la hoja `Option value`, inestable en el original (#NUM!, convergencia de iteración); clasificación automática en `regresion.py` (`colD`, `derivadas`, `iteracion`, `otras`): **`otras` = 0 en las 10**. Valor por acción, WACC, flujos, valor terminal, escenarios y sensibilidades no presentan diferencias.
**Límite honesto:** con la columna nueva vacía no se puede igualar numéricamente la segunda columna; esa propiedad se prueba por uniformidad de fórmulas, no por valores. La cobertura numérica de las financieras y Holdings es débil (datos CMG operativos inyectados).

**Incidentes abiertos:** (1) los exportadores `scripts/v2-libro-*.py`, `lib/model-sheet.js` y `tests/*` siguen en C:L (10 columnas): hay que pasarlos a C:M junto con `contrato-v2.json` y `CONTRATO_UNICO_LLM.md` (cambio de método: mismo PR); (2) las hojas de gráficos de illGE quedan con rangos vacíos al convertir a Sheets; (3) LibreOffice añade `iterate="true"` al archivo exportado (Damodaran tiene circularidad); (4) la hoja `Option value` es inestable también en el original; (5) comprobar en Drive que la conversión de Google no genere errores nuevos; (6) auditoría independiente pendiente; no se reemplazó ninguna plantilla oficial ni se migró ninguna valoración.

## 5. Estado de entregables del encargo
| Entregable | Estado |
|---|---|
| Inventario consolidado (pestañas antes, Damodaran, fórmulas) | **Hecho** (§1–2) |
| Pestañas después / eliminadas / fórmulas simplificadas / redundancias eliminadas | **Hecho en copias** (§4b); plantillas oficiales intactas |
| Regresión por tipo | **Hecha** (§4b) con límites declarados |
| Documentación (AGENTS/CLAUDE, contrato, prompts) | Parcial: referencia en `CLAUDE.md`; el contrato y los prompts **no** se modifican hasta aprobar §3 |
| Auditoría independiente | Pendiente; ningún reemplazo de plantilla oficial |

## 4c. FASE 1B — cierre de la optimización (4-dic-2026) · estado: CANDIDATAS PARA AUDITORÍA INDEPENDIENTE, NO VIGENTES

### 4c.1 Decisiones y hallazgos de esta fase
1. **Defecto corregido (crítico, afectaba a las diez candidatas v2.1 de la fase 2):** en `Income Statement`, `Balance Sheet`, `Cash Flow Statement` y `Entradas históricas auxiliares` (primera columna de datos = B ↔ `JMR Estados`!C) la columna C apuntaba a `JMR Estados`!E (igual que D), por lo que **el período nuevo (`JMR Estados`!D) no se mostraba nunca** y un período aparecía duplicado; `JMR Flujos detalle` (financieras) saltaba D y tenía 10 columnas. Lo detectó la revisión de referencias por columna (no la regresión, que lo clasificaba como «columna nueva»). Corrección en `optimizar_plantilla.py` (`alinear_base_b`, `JMR Flujos detalle` pasa a ser hoja con período) y **parcheo en las diez candidatas de Drive vía API** (sin copias nuevas). Pruebas añadidas: `uniformidad.py` (compara también C con D), `periodo_nuevo.py` (el dato escrito en `JMR Estados`!D llega a las tres vistas y a Flujos detalle) y mapeo del comparador de regresión.
2. **Pestañas Damodaran:** todas visibles y presentes, igual que en el original (antes la fase 2 las dejó ocultas). `JMR Motor simple` y `Entradas históricas auxiliares` quedan ocultas (soporte de cálculo, no entrada).
3. **Notas:** se recuperó el comentario encadenado de `Country ERP!B1` (divginzu) que las candidatas habían perdido; se restituye como nota clásica con el mismo texto (también en Drive).
4. **Sin número fijo de pestañas:** no existía ninguna exigencia de «35 pestañas» en el contrato ni en el código (solo texto descriptivo en informes publicados de `Modelo-JMR-datos`, que no se modifican). El contrato único recibe la sección «Plantillas maestras» y `contrato-v2.json` la clave `plantillasMaestras` (sin cambio de versión, porque no es vigente hasta la auditoría).
5. **Redundancias evaluadas (dependencias medidas con `dependencias.py`) — no se eliminan más capas:**
   - `Entradas históricas auxiliares`: consumida por `Income Statement` (84 refs.) y `Ratios` (66–660) → se mantiene.
   - `JMR Motor simple`: 96–97 % de las fórmulas; lo leen `JMR Conservador/Base/Optimista` (136–210 refs. cada una), `JMR Sensibilidades` (50–60) y `JMR Inicio` → se mantiene.
   - `JMR Conservador/Base/Optimista`, `JMR Anexos`, `JMR Fuentes` son hojas hoja (ninguna fórmula las consume), pero los exportadores `scripts/v2-libro-*.py`, la transferencia a Floyd y el visor las leen **por nombre**; quitarlas exige cambiar exportadores, contrato y pruebas en el mismo PR y su equivalencia no se puede demostrar hoy → se mantienen.
   - `Ratios` (7 hojas→1) y `JMR Indicadores`: no se fusionan más; `JMR Inicio` lee `JMR Indicadores` (8 refs.).
   - `JMR Estados` (única captura, 236 174 refs. desde el motor en Ginsu) → se mantiene como entrada única; los datos reportados no se duplican (comprobado: ninguna constante coincide entre hojas JMR).
6. **Formato aprobado de Income Statement / Balance Sheet / Cash Flow Statement:** etiquetas, orden y filas idénticas a la maestra en las diez (comparación fila a fila de la columna A); 11 columnas de datos (10 FY + LTM) + una columna de relleno final heredada del original.
7. **Costo de capital dinámico y ajustes financieros:** las pestañas de cálculo del WACC/Ke son las originales de Damodaran (idénticas, fórmulas intactas) y reaccionan a la tasa libre de riesgo (prueba `costo_capital_dinamico.py`: +1 pp en el original y en la candidata cambia el mismo número de celdas —265 Ginsu, 83 higrowth, 121 divginzu, 70 eqexret, 14 SOTP— con 0 diferencias entre ambos). Los ajustes de arrendamientos, I+D y opciones son las hojas originales (`Operating lease converter`, `R& D converter`, `Option value`, etc.).

### 4c.2 Pruebas ejecutadas (todas con LibreOffice 7+ headless; **ninguna con Excel**)
| Prueba | Naturaleza | Resultado en las diez |
|---|---|---|
| `preservacion.py` candidata vs. original Damodaran (celdas, fórmulas, comentarios, validaciones, visibilidad) | libro de Stern original | Solo difieren las celdas de entrada cableadas a JMR (17–33 por hoja de entrada), el desplegable añadido en `ERP calculator` (DDM) y el tipo del comentario de `Country ERP` |
| `paridad_original.py`: con las entradas del original, valores de **todas** las hojas Damodaran = original recalculado | libro original real (JPMorgan, Almarai, etc.) | **0 diferencias** (3 045 – 10 981 celdas por plantilla; higrowth con semilla del círculo de opciones) |
| `regresion.py`: plantilla base vs. optimizada con datos de **CMG** inyectados (datos constantes), todas las hojas, 3 escenarios y sensibilidades | sintética (una empresa real inyectada en todos los motores; no tiene sentido económico en financieras/holdings, solo paridad de cálculo) | 0 diferencias «otras»; solo columna nueva, derivadas e iteración de `Option value` |
| `uniformidad.py` (fórmulas de columnas consecutivas por traslación) | estructural | 0 diferencias en las diez |
| `periodo_nuevo.py` | funcional | el dato de `JMR Estados`!D llega a las tres vistas (en financieras, CFO vía `JMR Flujos detalle` verificado por referencia) |
| `costo_capital_dinamico.py` | funcional por motor | 0 diferencias entre original y candidata tras perturbar la tasa libre |
| Google Sheets vs. LibreOffice | una copia temporal (fin_ddm con datos inyectados, ya enviada a la papelera) | Valor por acción Conservador/Base/Optimista y precio con MOS idénticos a 2 decimales |
Las plantillas de Drive se editaron **en su sitio** por API (visibilidad, orden, colores, notas, columnas C de las vistas, columna D de Flujos detalle); la equivalencia celda a celda entre Drive y el .xlsx solo se comprobó por listas de pestañas, por fórmulas de muestra y por la copia temporal citada.

### 4c.3 Matriz consolidada

| Plantilla (enlace al candidato) | Pestañas antes → después | JMR eliminadas / integradas | Damodaran preservadas | Fórmulas | Comentarios / notas / desplegables | Regresión | Históricos | Incidencias | Dictamen |
|---|---|---|---|---|---|---|---|---|---|
| [Operativas · FCFF Simple Ginsu](https://docs.google.com/spreadsheets/d/1duuokGs2jiIkxXs5m8rETb4chnfgATRQkFJ5eGIcs40) · fcffsimpleginzu | 42 → 33 | 3 vistas resumidas eliminadas; 7 hojas de ratios→`Ratios` | 17/17 | 100 % idénticas salvo entradas cableadas; 0 diferencias de paridad | idénticos; validaciones: idénticos | 0 «otras»; 13 celdas de columna nueva/derivadas | 3 estados con etiquetas idénticas; 11 columnas; plantilla en blanco (N/D = 658 marcadores del formato aprobado) | Option value: 7 celdas inestables en LibreOffice (círculo de opciones; también en el original) | **Candidata apta para auditoría independiente; no vigente** |
| [Alto crecimiento](https://docs.google.com/spreadsheets/d/1GuQZMOjNkMVy6id1h4JqIOxDEHjTgFVnXoI6KnA4Lbw) · higrowth | 35 → 26 | 3 vistas resumidas eliminadas; 7 hojas de ratios→`Ratios` | 10/10 | 100 % idénticas salvo entradas cableadas; 0 diferencias de paridad | idénticos; validaciones: idénticos | 0 «otras»; 13 celdas de columna nueva/derivadas | 3 estados con etiquetas idénticas; 11 columnas; plantilla en blanco (N/D = 658 marcadores del formato aprobado) | Círculo valor↔opciones requiere semilla en LibreOffice (Excel/Sheets iteran) | **Candidata apta para auditoría independiente; no vigente** |
| [Financieras · DDM](https://docs.google.com/spreadsheets/d/1Kl6pC1uofibFJ6cptwb9H3_p-IwPM_g0CM4UKwf78fI) · divginzu | 35 → 26 | 3 vistas resumidas eliminadas; 7 hojas de ratios→`Ratios` | 9/9 | 100 % idénticas salvo entradas cableadas; 0 diferencias de paridad | comentarios idénticos salvo Country ERP (nota); validaciones: desplegable añadido en ERP calculator | 0 «otras»; 73 celdas de columna nueva/derivadas | 3 estados con etiquetas idénticas; 11 columnas; plantilla en blanco (N/D = 708 marcadores del formato aprobado) | Comentario encadenado de Country ERP!B1 convertido a nota clásica | **Candidata apta para auditoría independiente; no vigente** |
| [Financieras · exceso de retorno](https://docs.google.com/spreadsheets/d/155e9R-DkQKepTOMej5KaudLqNGVHCE8gVYZfp7OkDXk) · eqexret | 30 → 21 | 3 vistas resumidas eliminadas; 7 hojas de ratios→`Ratios` | 4/4 | 100 % idénticas salvo entradas cableadas; 0 diferencias de paridad | idénticos; validaciones: idénticos | 0 «otras»; 73 celdas de columna nueva/derivadas | 3 estados con etiquetas idénticas; 11 columnas; plantilla en blanco (N/D = 708 marcadores del formato aprobado) | — | **Candidata apta para auditoría independiente; no vigente** |
| [Holdings · SOTP](https://docs.google.com/spreadsheets/d/1INwMF1wHne2jMPeHb_SK_j7L8kY7XLrUv9k7h_C24Q0) · illGE | 33 → 24 | 3 vistas resumidas eliminadas; 7 hojas de ratios→`Ratios` | 6/6 | 100 % idénticas salvo entradas cableadas; 0 diferencias de paridad | idénticos; validaciones: idénticos | 0 «otras»; 13 celdas de columna nueva/derivadas | 3 estados con etiquetas idénticas; 11 columnas; plantilla en blanco (N/D = 658 marcadores del formato aprobado) | El motor SOTP vive en las 6 pestañas illGE + JMR Negocios; sin comentarios de Damodaran que cotejar | **Candidata apta para auditoría independiente; no vigente** |
| [COLOMBIA · Operativa](https://docs.google.com/spreadsheets/d/19YoCV4p5JVAJ56fG0yOVJ0p7zloOukb-X5kkBfY1N9o) · fcffsimpleginzu | 37 → 34 | 3 vistas resumidas eliminadas | 17/17 | 100 % idénticas salvo entradas cableadas; 0 diferencias de paridad | idénticos; validaciones: idénticos | 0 «otras»; 16 celdas de columna nueva/derivadas | 3 estados con etiquetas idénticas; 11 columnas; plantilla en blanco (N/D = 0 marcadores del formato aprobado) | Igual que Ginsu; `JMR Indicadores` apila un bloque con distinto desfase de columnas (heredado) | **Candidata apta para auditoría independiente; no vigente** |
| [COLOMBIA · Alto crecimiento](https://docs.google.com/spreadsheets/d/1aZ0NTYp1wWK1v284sKKxUXCiPZhFt5MMs1_SydmMMFM) · higrowth | 29 → 26 | 3 vistas resumidas eliminadas | 10/10 | 100 % idénticas salvo entradas cableadas; 0 diferencias de paridad | idénticos; validaciones: idénticos | 0 «otras»; 15 celdas de columna nueva/derivadas | 3 estados con etiquetas idénticas; 11 columnas; plantilla en blanco (N/D = 0 marcadores del formato aprobado) | Igual que higrowth; bloque apilado heredado | **Candidata apta para auditoría independiente; no vigente** |
| [COLOMBIA · Financiera DDM](https://docs.google.com/spreadsheets/d/1wYtGaFU42f7k-7RkYnN5Z_l9C6KbcpxBX5MLADguuRM) · divginzu | 29 → 26 | 3 vistas resumidas eliminadas | 9/9 | 100 % idénticas salvo entradas cableadas; 0 diferencias de paridad | comentarios idénticos salvo Country ERP (nota); validaciones: desplegable añadido en ERP calculator | 0 «otras»; 67 celdas de columna nueva/derivadas | 3 estados con etiquetas idénticas; 11 columnas; plantilla en blanco (N/D = 0 marcadores del formato aprobado) | Nota Country ERP; bloque apilado heredado | **Candidata apta para auditoría independiente; no vigente** |
| [COLOMBIA · Financiera exceso de retorno](https://docs.google.com/spreadsheets/d/15_BHbPOvjcvwzfsellwbA35yWoQ41raTvi8eOaysDeY) · eqexret | 24 → 21 | 3 vistas resumidas eliminadas | 4/4 | 100 % idénticas salvo entradas cableadas; 0 diferencias de paridad | idénticos; validaciones: idénticos | 0 «otras»; 67 celdas de columna nueva/derivadas | 3 estados con etiquetas idénticas; 11 columnas; plantilla en blanco (N/D = 0 marcadores del formato aprobado) | Bloque apilado heredado | **Candidata apta para auditoría independiente; no vigente** |
| [COLOMBIA · Holdings](https://docs.google.com/spreadsheets/d/10Ir0UbNnavZt0meoqOmwxdQH4NQBrT0QPBcl_JRS1wE) · illGE | 27 → 24 | 3 vistas resumidas eliminadas | 6/6 | 100 % idénticas salvo entradas cableadas; 0 diferencias de paridad | idénticos; validaciones: idénticos | 0 «otras»; 15 celdas de columna nueva/derivadas | 3 estados con etiquetas idénticas; 11 columnas; plantilla en blanco (N/D = 0 marcadores del formato aprobado) | Bloque apilado heredado | **Candidata apta para auditoría independiente; no vigente** |

### 4c.4 Incidencias abiertas (no resolubles en esta fase)
1. **No hay pruebas en Excel**: no se declara compatibilidad con Excel. Pendiente en la auditoría independiente.
2. **Exportadores y pruebas Node** (`scripts/v2-libro-*.py`, `lib/model-sheet.js`, `tests/jmr-v2-libro*.test.mjs`) siguen en 10 columnas C:L: migrarlos cambiaría el método y exige la auditoría y el cambio de contrato (`CLAUDE.md`). No se han migrado valoraciones existentes.
3. **Regresión con una sola empresa real (CMG) y datos sintéticos**; no se ha ejecutado una valoración real de banco, aseguradora, holding ni alto crecimiento con estas plantillas.
4. **`Option value` (Ginsu) y círculo valor↔opciones (higrowth)** no convergen desde cero en LibreOffice (siguen el comportamiento del original); Excel/Sheets iteran. No es una pérdida de fidelidad, pero no está demostrado en Excel.
5. **Colombia:** `JMR Indicadores` apila bloques con distinto desfase de columnas (heredado del diseño anterior); funciona pero es una deuda de homogeneidad. Colombia no tiene hoja `Ratios` consolidada.
6. **Comentario encadenado de divginzu** pasa a nota clásica (mismo texto); no existe API de comentarios encadenados.
7. **Orden cronológico:** la columna nueva se inserta como segundo período más antiguo (D de `JMR Estados`); decidir en la auditoría si debe ser el más antiguo (C) o el LTM.
8. **Drive:** editado en su sitio; falta una comparación celda a celda automatizada Drive↔xlsx.
