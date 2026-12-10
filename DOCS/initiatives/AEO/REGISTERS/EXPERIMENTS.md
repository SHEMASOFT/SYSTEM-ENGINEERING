# EXPERIMENTS — Experimentos controlados

| Campo | Valor |
|---|---|
| Fuente de verdad | Este documento (PRE-D0, Markdown-first) |
| Estado | Sin experimentos en PRE-D0 |
| Ultima actualizacion | 2026-12-10 |

## Reglas

- Un experimento tiene ID (`AEO-EXP-####`), hipotesis, variables, metodo, criterio de exito, resultados y decision derivada.
- No se ejecuta un experimento sin autorizacion y sin evidencia.
- Un experimento no es una implementacion; si requiere codigo, se somete a las puertas correspondientes.
- Los resultados negativos se conservan.

## Estado

No se han ejecutado experimentos. PRE-D0 es documentacion y continuidad; no hay hipotesis tecnicas que requieran experimentacion.

## Experimentos previstos para D0 (no iniciados)

| ID | Hipotesis | Metodo | Estado |
|---|---|---|---|
| `AEO-EXP-0001` | La recuperacion lexica de memoria es suficiente para resumenes de sesion | Reproducir busquedas con casos controlados | Proposed |
| `AEO-EXP-0002` | La trazabilidad Markdown puede promoverse a JSON sin perder historia | Prototipo de promocion en D0/D1 | Proposed |
| `AEO-EXP-0003` | El floor de version puede automatizarse en CI | Job de validacion de AEO | Proposed |

**Nota:** estos experimentos son `DESIGN-ONLY` y no se ejecutan en PRE-D0. Dependen de autorizacion de D0.
