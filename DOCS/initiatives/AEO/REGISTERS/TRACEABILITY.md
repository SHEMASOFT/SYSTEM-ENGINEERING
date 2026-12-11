# TRACEABILITY â€” Matriz de trazabilidad

| Campo | Valor |
|---|---|
| Fuente de verdad | Este documento (vista derivada de los registros) |
| Alcance | PRE-D0 |
| Ultima actualizacion | 2026-12-10 |

## Reglas

- La matriz es una vista; los registros maestros tienen el detalle.
- La matriz separa la tarea que **crea o prepara** el artefacto de la que lo **verifica o revisa**.
- Una evidencia se atribuye a la tarea que efectivamente la produjo o verifico, no a la que la menciona.
- No se declara cobertura completa si falta requisito, tarea, decision o evidencia.
- Los vacios se marcan como `Pendiente` o `N/A`, nunca se inventan.
- Un requisito puede tener criterios cumplidos y seguir `In Progress`; el estado global no se eleva sin revision del propietario.
- `se trace` no aplica en PRE-D0 porque no hay registros JSON de coleccion.

## Matriz

| Requisito | Tareas de produccion (creacion, preparacion o publicacion) | Tareas de verificacion/revision | Decision | Evidencia | Estado |
|---|---|---|---|---|---|
| `AEO-REQ-0001` Seguimiento versionado | `AEO-TASK-0001`, `AEO-TASK-0002`, `AEO-TASK-0009` | `AEO-TASK-0005` | `ADR-1001` | `AEO-EVD-0001`, `AEO-EVD-0002`, `AEO-EVD-0003`, `AEO-EVD-0007` | In Progress |
| `AEO-REQ-0002` Continuidad | `AEO-TASK-0004` | `AEO-TASK-0005` | `ADR-1001` | `AEO-EVD-0003` | In Progress |
| `AEO-REQ-0003` Trazabilidad | `AEO-TASK-0002`, `AEO-TASK-0004` | `AEO-TASK-0005` | `ADR-1001` | `AEO-EVD-0003`, `AEO-EVD-0006` | In Progress |
| `AEO-REQ-0004` Memoria auxiliar | `AEO-TASK-0002` | `AEO-TASK-0005`, `AEO-TASK-0007` (D0, completado) | `ADR-1001` | `AEO-EVD-0004` | In Progress |
| `AEO-REQ-0005` Gobernanza | `AEO-TASK-0001`, `AEO-TASK-0002`, `AEO-TASK-0004` | `AEO-TASK-0005` | `ADR-1001` | `AEO-EVD-0001`, `AEO-EVD-0003` | In Progress |
| `AEO-REQ-0006` Validacion MANAGED | `AEO-TASK-0002`, `AEO-TASK-0003` | `AEO-TASK-0005` | `ADR-1001` | `AEO-EVD-0002`, `AEO-EVD-0006` | In Progress |
| `AEO-REQ-0007` Clasificacion epistemica | `AEO-TASK-0002` | `AEO-TASK-0005`, `AEO-TASK-0007` (D0, completado) | `ADR-1001` | `AEO-EVD-0002`, `AEO-EVD-0004`, `AEO-EVD-0006` | In Progress |
| `AEO-REQ-0008` Deuda de memoria D0 | `AEO-TASK-0006` (propuesta) | `AEO-TASK-0007` (D0, completado) | `ADR-1001` | `AEO-EVD-0004` | Proposed |
| `AEO-REQ-0009` Markdown-first | `AEO-TASK-0002` | `AEO-TASK-0005` | `ADR-1001` | `AEO-EVD-0003`, `AEO-EVD-0006` | In Progress |
| `AEO-REQ-0010` Descubribilidad | `AEO-TASK-0002`, `AEO-TASK-0008` (propuesta) | `AEO-TASK-0005` | `ADR-1001` | `AEO-EVD-0001`, `AEO-EVD-0003` | In Progress |
| `AEO-REQ-0011` Arquitectura objetivo | `AEO-TASK-0011` | `AEO-TASK-0019` (ADR) | `ADR-1002` (propuesta) | `ARCHITECTURE/TO_BE.md` | In Progress |
| `AEO-REQ-0012` Primer recorrido P0 | `AEO-TASK-0020` (SDD), `AEO-TASK-0021` (backlog) | `AEO-TASK-0022` (pruebas) | `ADR-1005` (propuesta) | `ARCHITECTURE/SDD-P0.md`, `REGISTERS/BACKLOG-P0.md` | Proposed |
| `AEO-REQ-0013` Estrategia de pruebas y trazabilidad | `AEO-TASK-0022` | `AEO-TASK-0022` | `ADR-1002` (propuesta) | `REGISTERS/TEST-STRATEGY.md` | Proposed |

## Metodo

- `TASK-0001` creo el worktree y la rama aislados desde la base aprobada.
- `TASK-0002` creo el manifiesto y la estructura documental, incluidos `GOVERNANCE/MEMORY_PROTOCOL.md` (`REQ-0004`), `GOVERNANCE/APPROVALS.md` y `GOVERNANCE/WORKFLOW.md` (`REQ-0005`), `REGISTERS/TRACEABILITY.md` (`REQ-0003`), `GOVERNANCE/VALIDATION.md` y `PROJECT.json` (`REQ-0006`) y `README.md`/`STATUS.md`/`CHARTER.md` (`REQ-0010`).
- `TASK-0003` ejecuto la validacion MANAGED y produjo `AEO-EVD-0002`.
- `TASK-0004` preparo la sesion inicial y el registro de evidencia/autorizaciones (`REQ-0002`, `REQ-0003`, `REQ-0005`).
- `TASK-0005` es la revision del propietario; se completo con la aprobacion del propietario del informe de auditoria post-merge y el patch de cierre el 2026-12-10, y el cierre formal del parche de cierre documental con el commit de cierre del parche.
- `TASK-0009` fue la publicacion de PRE-D0; se completo con commit `6677723`, push, PR #127 y merge `b364929`; evidencia `AEO-EVD-0007`. No se reescribieron commits.
- `TASK-0007` se completo en D0 con `AEO-EVD-0004` revalidado (17 hallazgos, 8 VERIFIED, 9 REPORTED). `TASK-0008` sigue `Proposed`; sus columnas no se rellenan con trabajo no ejecutado.

## Requisitos cumplidos

| Requisito | Criterio cumplido | Evidencia | Nota |
|---|---|---|---|
| `REQ-0001` | Criterio 1: existe `DOCS/initiatives/AEO/` con `PROJECT.json` valido | `AEO-EVD-0002`, `AEO-EVD-0003` | El requisito global sigue `In Progress` hasta la revision del propietario |
| `REQ-0001` | Integracion versionada: commit `6677723` integrado en `main` por el merge `b364929` | `AEO-EVD-0007` | El requisito global sigue `In Progress`; la aprobacion no eleva automaticamente a `Verified` |
| `REQ-0006` | Criterio 3: `se validate --project` PASS | `AEO-EVD-0002` | PASS registrado el 2026-12-10; el requisito global sigue `In Progress` |
| `REQ-0009` | Criterios 1-2: sin colecciones JSON; `PROJECT.json` unico JSON | `AEO-EVD-0003` | Cumplido en PRE-D0 |

## Requisitos pendientes

| Requisito | Pendiente | Dependencia | Responsable |
|---|---|---|---|
| `REQ-0001`..`REQ-0005`, `REQ-0007`, `REQ-0010` | Verificacion y aprobacion del propietario | `TASK-0005` | Propietario |
| `REQ-0006` | Aprobacion del propietario sobre el requisito global; el criterio PASS ya esta cumplido | `TASK-0005` | Propietario |
| `REQ-0009` | Aprobacion del propietario sobre el requisito global; los criterios 1-2 ya estan cumplidos | `TASK-0005` | Propietario |
| `REQ-0002` | Cierre formal declarado 2026-12-10 sin memoria; no aplica confirmacion de persistencia. Cerrado con el commit de cierre del parche documental. | `TASK-0005` | Propietario |
| `REQ-0004` | Verificacion independiente de las limitaciones de memoria | `TASK-0007` (D0) | Analyst / Tester |
| `REQ-0008` | Revalidacion de los 17 hallazgos y evaluacion de impacto | `TASK-0006`, `TASK-0007` (D0) | Analyst / Tester |
| `REQ-0010` | Enlace o excepcion documentada en `DOCS/README.md` | `TASK-0008` | Documentation |

## Relaciones todavia no trazadas

| Relacion | Estado | Nota |
|---|---|---|
| `REQ-0004` â†’ verificacion independiente de limitaciones | Pendiente | `TASK-0007` esta `Proposed`; D0 no iniciado |
| `REQ-0008` â†’ verificacion de los 17 hallazgos | Pendiente | D0 no iniciado |
| `REQ-0010` â†’ enlace desde `DOCS/README.md` | Pendiente | `TASK-0008` `Proposed`; modificar `DOCS/README.md` no esta autorizado |
| `TASK-0008` â†’ evidencia | Vacio | Tarea propuesta sin ejecucion |
| `REQ-0011` â†’ arquitectura objetivo (TO_BE) | Pendiente | `TASK-0011` a `TASK-0019` en `Proposed` o `In Progress`; D1 en curso |
| `REQ-0012` â†’ primer recorrido P0 | Pendiente | `TASK-0020` a `TASK-0022` en `Proposed`; D1 en curso |
| `REQ-0013` â†’ estrategia de pruebas y trazabilidad | Pendiente | `TASK-0022` en `Proposed`; D1 en curso |
| `TASK-0012` a `TASK-0022` â†’ evidencia | Vacio | Tareas propuestas sin ejecucion |

**Resueltas el 2026-12-10:** `REQ-0002` â†’ cierre formal (sesion cerrada sin memoria; `AEO-SES-0001` y `AEO-EVD-0007`); `TASK-0009` â†’ evidencia (`AEO-EVD-0007`).
## Promocion futura

Si una fase posterior introduce registros JSON canonicos, la matriz se regenerara desde las colecciones y se mantendra este documento como vista o se archivara mediante ADR. No se mantendran dos fuentes de verdad. La conversion exigira auditoria de schemas, mapeo de categorias y estados, conservacion de informacion semantica, contrato de sucesores, ADR especifico y aprobacion del propietario (ver `../TEMPLATES/README.md` y `../GOVERNANCE/WORKFLOW.md`).

