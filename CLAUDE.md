# Claude Code · Modelo JMR Floyd oficial (R1–R6)

> **Para cualquier tarea de JMR V2.0:** leer [CONTRATO_UNICO_LLM.md](docs/v2/metodologia/CONTRATO_UNICO_LLM.md) y [contrato-v2.json](docs/v2/metodologia/contrato-v2.json), no el procedimiento Floyd que sigue. Esta ruta y sus reglas son comunes a ChatGPT, Claude y Gemini. **Publicación en V2 ≠ auditoría ni aprobación**, y Floyd permanece independiente.

> **Optimización de plantillas V2.0 (fase 1B, 4-dic-2026):** diez candidatas «CANDIDATA v2.1 · … · SIN AUDITAR» (10 FY + LTM = 11 columnas C:M). **No hay número fijo de pestañas** (prohibido exigir «35»): cada plantilla conserva TODAS las pestañas de Damodaran de su motor y el mínimo de pestañas JMR necesarias. Estado y matriz en [INVENTARIO_PLANTILLAS_V2.md](docs/v2/metodologia/INVENTARIO_PLANTILLAS_V2.md). **No vigente**: no reemplazar maestras ni migrar valoraciones hasta la auditoría independiente; los exportadores `scripts/v2-libro-*.py` siguen en C:L. Validadores en `scripts/plantillas/` (`preservacion.py`, `uniformidad.py`, `regresion.py`, `paridad_original.py`, `costo_capital_dinamico.py`). Sin prueba en Excel no se declara compatibilidad con Excel.

Este archivo es la entrada de Claude, no un método alternativo. Leer primero [AGENTS.md](AGENTS.md). Mismas reglas para ChatGPT, Claude y Gemini.

## Ruta canónica
1. Leer `modelo/REGLAS_VIGENTES.md` §0R.
2. Leer `docs/CONTRATO_FLOYD_LIBRO_UNICO.md` (**contrato vigente, revisiones nuevas**) y `docs/CONTRATO_REBOOT_JMR.md` (**Floyd actual**, nombre técnico histórico de Reboot; rige las revisiones heredadas).
3. Leer `docs/prompts/ordenes-reboot.md` y `docs/prompts/PROMPT_MAESTRO_REBOOT.md`.
4. Leer `docs/HISTORIAS_A_NUMEROS.md` para R3/R6 y las fuentes editoriales pertinentes para R5.

Usar `main` (la rama `claude/jmr-model-reboot-rnj087` quedó integrada). Antes de ejecutar, comprobar que el ref contiene contrato y reglas. **No usar el Floyd antiguo** como reemplazo del modelo actual. No ejecutar las cuatro fases A-1.2 ni las cinco fases Floyd legado.

**Nombre oficial:** Floyd R1–R6. **Revisiones nuevas: dos archivos** (LIBRO ÚNICO con H, tres motores Damodaran, M, Resumen y Presentación + Doc A); contrato técnico `floyd-libro-unico-v1`. **Heredadas: seis archivos** (H, tres DCF, M, A), `jmr-reboot-3libros-v1`. `perfil_valoracion=Floyd`. Conservar IDs/revisiones `-REBOOT-` existentes como trazabilidad histórica, no duplicar libros.

### Archivo histórico
El antiguo Floyd F1–F5 está en `archivo-v1/` y sus contratos `CONTRATO_EJECUCION_FLOYD.md` y `ordenes-floyd.md` son solo documentos de consulta. No usarlo para seguir UBER: la candidata activa es `UBER-REBOOT-3T26-R1`. No publicar sin controles, ni autocertificar la auditoría R6.

**No afirmar integración, despliegue ni auditoría sin evidencia.**

## Operación reutilizable de nuevas empresas
Leer `docs/OPERACION_FLOYD_NUEVAS_EMPRESAS.md` junto al contrato 1.5. Ejecutar el preflight con URLs reales y por contrato; no usar IDs sintéticos. Coeficientes M B30:D39 son fórmulas. Los controles adicionales están instalados en la maestra (85 pestañas, 12-nov-2026, aprobación expresa); cada copia nueva comienza sin empresa, sellos ni excepciones.

## Bancos, aseguradoras y holdings
Antes de copiar una plantilla, clasificar por actividad y leer `docs/procesos-sectoriales/README.md` y la guía del perfil. Bancos: FCFE/capital a Ke; aseguradoras: equity distribuible/solvencia a Ke; holdings: SOTP atribuible por participadas. Registrar `perfilEmpresa`; ejecutar `Modelo-JMR-datos/scripts/preflight_sectorial.cjs`. No usar Ginsu industrial ni sus múltiplos por defecto. Un proceso definido no certifica plantilla, adaptador de app ni R6; mantener candidato mientras falten controles.
