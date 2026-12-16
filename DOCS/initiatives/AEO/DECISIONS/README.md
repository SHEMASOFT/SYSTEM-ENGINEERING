# DECISIONS — Indice de decisiones arquitectonicas

| Campo | Valor |
|---|---|
| Fuente de verdad | Documentos ADR de esta carpeta |
| Rango AEO | `ADR-1001+` |
| Ultima actualizacion | 2026-12-10 |

## Reglas

- Una decision aprobada no se sobrescribe ni se elimina.
- Si una decision cambia, se crea una nueva y se registra `supersedes` / `superseded_by`.
- Toda decision incluye contexto, problema, alternativas, criterios, decision, razon, consecuencias, riesgos, evidencia, estado y aprobacion.
- Los estados canonicos del schema son `PROPOSED`, `ACCEPTED`, `SUPERSEDED`, `DEPRECATED`, `REJECTED`; en Markdown se usa su equivalente semantico (`Proposed`, `Accepted`, `Superseded`, `Deprecated`, `Rejected`).
- `ADR-1001+` evita ambiguedad con los ADRs del Master System (`ADR-0001..ADR-0033` en `DOCS/adr/`), que pertenecen a `PRJ-SYSTEM-ENGINEERING`.
- Si una decision de AEO cambia un contrato de SYSTEM-ENGINEERING, se registra ademas un ADR en `DOCS/adr/` con `project_id: PRJ-SYSTEM-ENGINEERING`.

## Indice

| ADR | Fecha | Titulo | Estado | Supersede |
|---|---|---|---|---|
| [`ADR-1001`](ADR-1001-documentation-continuity-foundation.md) | 2026-12-10 | Fundacion documental, continuidad y enfoque Markdown-first | Accepted | Ninguna |
| [`ADR-1002`](ADR-1002-architecture-objective-engineering-control-plane.md) | 2026-12-10 | Arquitectura objetivo AEO: Engineering Control Plane | Proposed | Ninguna |
| [`ADR-1003`](ADR-1003-memory-model-subordinated.md) | 2026-12-10 | Modelo de memoria subordinado, no fuente de verdad | Proposed | Ninguna |
| [`ADR-1004`](ADR-1004-integration-opencode-harness.md) | 2026-12-10 | Integracion con OpenCode como harness inicial | Proposed | Ninguna |
| [`ADR-1005`](ADR-1005-product-strategy-p0-first.md) | 2026-12-10 | Estrategia de producto: construir verticalmente (P0 primero) | Proposed | Ninguna |
| [`ADR-1006`](ADR-1006-d0-and-phase0-authorization.md) | 2026-12-14 | Autorizacion de D0 y estabilizacion Fase 0 | Accepted | Ninguna |

## Promocion a JSON

Si una fase futura requiere registros JSON para `se trace`, gates o validacion por schema, se creara un ADR nuevo que defina la promocion, la relacion con estos documentos Markdown y la unica fuente de verdad resultante. No se mantendran dos fuentes de verdad en paralelo.
