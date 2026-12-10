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

## Promocion a JSON

Si una fase futura requiere registros JSON para `se trace`, gates o validacion por schema, se creara un ADR nuevo que defina la promocion, la relacion con estos documentos Markdown y la unica fuente de verdad resultante. No se mantendran dos fuentes de verdad en paralelo.
