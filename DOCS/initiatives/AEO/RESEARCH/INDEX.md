# RESEARCH — Indice de investigaciones

| Campo | Valor |
|---|---|
| Fuente de verdad | Informes de investigacion de esta carpeta |
| Estado | Sin investigaciones ejecutadas en PRE-D0 |
| Ultima actualizacion | 2026-12-10 |

## Reglas

- Cada investigacion tiene ID `AEO-RES-####`.
- Conserva pregunta, alcance, fuentes, fecha de consulta, hallazgos, confianza, limitaciones, implicaciones y decisiones derivadas.
- No se presenta una investigacion como implementacion.
- Las conclusiones que cambian el rumbo se registran como ADR.

## Estado

No se han ejecutado investigaciones en PRE-D0. El unico insumo es la auditoria de memoria del propietario, registrada como `AEO-EVD-0004` y clasificada `REPORTED`.

## Investigaciones previstas para D0 (no iniciadas)

| ID | Pregunta | Insumo | Estado |
|---|---|---|---|
| `AEO-RES-0001` | Los 17 hallazgos de memoria son reales y cuales impactan AEO | `AEO-EVD-0004` | Proposed |
| `AEO-RES-0002` | La recuperacion lexica y el reranker bastan para continuidad | `AEO-EVD-0004` | Proposed |
| `AEO-RES-0003` | Que capacidades de trazabilidad y gates existen realmente | Codigo y pruebas | Proposed |
| `AEO-RES-0004` | Que perfiles de capacidad de agentes existen y como se aplican | `AGENTS/`, `CORE/` | Proposed |
| `AEO-RES-0005` | Que adaptadores de harness/proveedor existen y sus limites | `INTEGRATIONS/`, `DOCS/reference/adapters.md` | Proposed |

**Nota:** todas son `DESIGN-ONLY`/`Proposed`; dependen de autorizacion de D0. No se inicia D0 en PRE-D0.
