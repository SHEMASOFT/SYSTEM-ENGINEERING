# TASKS â€” Trabajo planificado y ejecutado

| Campo | Valor |
|---|---|
| Fuente de verdad | Este documento (PRE-D0, Markdown-first) |
| Estados | Semanticos; traduccion a enums en `../GOVERNANCE/WORKFLOW.md` |
| Ultima actualizacion | 2026-12-10 |

## Reglas

- Cada tarea referencia al menos un requisito.
- Cada tarea declara su clase: `Creacion`, `Preparacion`, `Verificacion`, `Revision`, `Planificacion` o `Publicacion`.
- Las tareas de `Creacion`/`Preparacion` producen artefactos; las de `Verificacion`/`Revision` producen evidencia sobre artefactos existentes. Una tarea no se registra en ambas clases para el mismo requisito.
- La evidencia se vincula a la tarea que efectivamente la produjo o verifico; no se traslada por conveniencia.
- Una tarea `Completed` exige criterio de finalizacion y evidencia.
- Una tarea `Blocked` exige causa y ruta de resolucion.
- `Superseded` se expresa con una tarea nueva y referencia a la anterior.
- No se declara una tarea completada sin verificacion.
- Los registros de este documento son compactos; los campos ampliados se describen en `../TEMPLATES/README.md`.

## Resumen

| ID | Alias | Clase | Objetivo | Requisitos | Estado |
|---|---|---|---|---|---|
| `TASK-0001` | `AEO-TASK-0001` | Creacion | Crear worktree y rama aislados | `REQ-0001`, `REQ-0005` | Completed |
| `TASK-0002` | `AEO-TASK-0002` | Creacion | Crear `PROJECT.json` y estructura documental | `REQ-0001`, `REQ-0003`, `REQ-0004`, `REQ-0005`, `REQ-0006`, `REQ-0009`, `REQ-0010` | Completed |
| `TASK-0003` | `AEO-TASK-0003` | Verificacion | Ejecutar validacion MANAGED | `REQ-0006` | Completed |
| `TASK-0004` | `AEO-TASK-0004` | Preparacion | Preparar sesion inicial, evidencia, autorizaciones y continuidad | `REQ-0002`, `REQ-0003`, `REQ-0005` | Completed |
| `TASK-0005` | `AEO-TASK-0005` | Revision | Revision del propietario sobre PRE-D0 | `REQ-0001`..`REQ-0010` | Completed |
| `TASK-0006` | `AEO-TASK-0006` | Planificacion | Autorizar y planificar D0 | `REQ-0008` | Proposed |
| `TASK-0007` | `AEO-TASK-0007` | Verificacion | Revalidar auditoria de memoria en D0 | `REQ-0004`, `REQ-0008` | Proposed |
| `TASK-0008` | `AEO-TASK-0008` | Creacion | Resolver inconsistencia de `DOCS/README.md` | `REQ-0010` | Proposed |
| `TASK-0009` | `AEO-TASK-0009` | Publicacion | Commit / publicacion de PRE-D0 | `REQ-0001` | Completed |

## AEO-TASK-0001 â€” Crear worktree y rama aislados

| Campo | Valor |
|---|---|
| ID canonico | `TASK-0001` |
| Clase | Creacion |
| Fase | PRE-D0 |
| Prioridad | critical |
| Dependencias | Ninguna |
| Requisitos | `REQ-0001`, `REQ-0005` |
| Responsable | SHEMA-AI Coordinador |
| Autorizacion | Puerta B, mensaje del propietario del 2026-12-10 |
| Estado | Completed |
| Evidencia | `AEO-EVD-0001` |

**Objetivo:** disponer de un worktree y una rama aislados desde la base aprobada, sin tocar otros worktrees ni ramas.

**Criterios de finalizacion:** worktree en `<worktree-root>`; rama `feat/adaptive-engineering-orchestrator-foundation`; `HEAD` igual a `2a2cb3b8c8d94cd7c6f79ac84067a3f044c64328`; sin tocar otros worktrees.

## AEO-TASK-0002 â€” Crear `PROJECT.json` y estructura documental

| Campo | Valor |
|---|---|
| ID canonico | `TASK-0002` |
| Clase | Creacion |
| Fase | PRE-D0 |
| Prioridad | critical |
| Dependencias | `TASK-0001` |
| Requisitos | `REQ-0001`, `REQ-0003`, `REQ-0004`, `REQ-0005`, `REQ-0006`, `REQ-0009`, `REQ-0010` |
| Responsable | SHEMA-AI Coordinador |
| Autorizacion | Puerta B |
| Estado | Completed |
| Evidencia | `AEO-EVD-0003` |

**Objetivo:** crear el manifiesto MANAGED y la estructura documental completa de PRE-D0: `MEMORY_PROTOCOL.md` (`REQ-0004`), `APPROVALS.md` y `WORKFLOW.md` (`REQ-0005`), `TRACEABILITY.md` (`REQ-0003`), `VALIDATION.md` y `PROJECT.json` (`REQ-0006`), `README.md`, `STATUS.md` y `CHARTER.md` (`REQ-0010`), y los registros Markdown sin colecciones JSON (`REQ-0001`, `REQ-0009`).

**Criterios de finalizacion:** `PROJECT.json` MANAGED valido; 35 archivos creados; sin JSON adicional; sin modificar documentacion ajena.

## AEO-TASK-0003 â€” Ejecutar validacion MANAGED

| Campo | Valor |
|---|---|
| ID canonico | `TASK-0003` |
| Clase | Verificacion |
| Fase | PRE-D0 |
| Prioridad | critical |
| Dependencias | `TASK-0002` |
| Requisitos | `REQ-0006` |
| Responsable | SHEMA-AI Coordinador |
| Autorizacion | Puerta B |
| Estado | Completed |
| Evidencia | `AEO-EVD-0002` |

**Objetivo:** ejecutar y registrar la validacion MANAGED de AEO con comando, duracion y resultado reproducibles.

**Criterios de finalizacion:** `python SCRIPTS/se.py validate --project DOCS/initiatives/AEO` con resultado PASS; comando, duracion y salida registrados; sin efectos sobre datos ajenos.

## AEO-TASK-0004 â€” Preparar sesion inicial y continuidad

| Campo | Valor |
|---|---|
| ID canonico | `TASK-0004` |
| Clase | Preparacion |
| Fase | PRE-D0 |
| Prioridad | high |
| Dependencias | `TASK-0002`, `TASK-0003` |
| Requisitos | `REQ-0002`, `REQ-0003`, `REQ-0005` |
| Responsable | SHEMA-AI Coordinador |
| Autorizacion | Puerta B |
| Estado | Completed |
| Evidencia | `AEO-EVD-0003` |

**Objetivo:** preparar la sesion inicial y su indice (`REQ-0002`), el registro de evidencia y autorizaciones que alimenta la trazabilidad (`REQ-0003`) y la constancia de autorizaciones de la sesion (`REQ-0005`), incluido el paquete de continuidad.

**Criterios de finalizacion:** `SESSIONS/AEO-SES-0001.md` creada; `SESSIONS/INDEX.md` la referencia; paquete de continuidad completo; estado "preparada para revision".

## AEO-TASK-0005 â€” Revision del propietario sobre PRE-D0

| Campo | Valor |
|---|---|
| ID canonico | `TASK-0005` |
| Clase | Revision |
| Fase | PRE-D0 |
| Prioridad | critical |
| Dependencias | `TASK-0001`..`TASK-0004` |
| Requisitos | `REQ-0001`..`REQ-0010` |
| Responsable | SHEMASOFT (propietario) |
| Autorizacion | No requiere; es la revision |
| Estado | Completed |
| Evidencia | Aprobacion del propietario del informe de auditoria (2026-12-10); `AEO-EVD-0007` acredita publicacion, PR #127, merge y CI. Cierre formal del parche documental completado con este commit. |

**Objetivo:** revisar el paquete PRE-D0 completo y decidir si se aprueba, se corrige o se rechaza.

**Criterios de finalizacion:** el propietario revisa inventario, validacion, estado Git y paquete de continuidad; aprueba, corrige o rechaza.

**Resultado:** el propietario aprobo la auditoria post-merge y el patch documental de cierre el 2026-12-10. Cierre formal completado con el commit de cierre del parche.

## AEO-TASK-0006 â€” Autorizar y planificar D0

| Campo | Valor |
|---|---|
| ID canonico | `TASK-0006` |
| Clase | Planificacion |
| Fase | D0 |
| Prioridad | high |
| Dependencias | `TASK-0005` |
| Requisitos | `REQ-0008` |
| Responsable | SHEMASOFT + SHEMA-AI Coordinador |
| Autorizacion | Requiere autorizacion expresa posterior |
| Estado | Proposed |
| Evidencia | Pendiente |

**Objetivo:** obtener autorizacion de D0 y aprobar su alcance, metodo y entregables.

**Criterios de finalizacion:** autorizacion de D0 registrada; alcance, metodo y entregables de D0 aprobados; G0 evaluado.

## AEO-TASK-0007 â€” Revalidar auditoria de memoria en D0

| Campo | Valor |
|---|---|
| ID canonico | `TASK-0007` |
| Clase | Verificacion |
| Fase | D0 |
| Prioridad | medium |
| Dependencias | `TASK-0006` |
| Requisitos | `REQ-0004`, `REQ-0008` |
| Responsable | Analyst / Tester |
| Autorizacion | Requiere autorizacion de D0 |
| Estado | Completed |
| Evidencia | `AEO-EVD-0004` (17 hallazgos revalidados contra código y pruebas; clasificación VERIFIED/REPORTED por hallazgo) |

**Objetivo:** verificar contra codigo y pruebas los 17 hallazgos de memoria y su impacto en AEO.

**Criterios de finalizacion:** cada uno de los 17 hallazgos verificado contra codigo y pruebas; resultado clasificado; impacto y recomendacion propuestos.

## AEO-TASK-0008 â€” Resolver inconsistencia de `DOCS/README.md`

| Campo | Valor |
|---|---|
| ID canonico | `TASK-0008` |
| Clase | Creacion |
| Fase | PRE-D0 o D0 |
| Prioridad | low |
| Dependencias | `TASK-0005` |
| Requisitos | `REQ-0010` |
| Responsable | Documentation |
| Autorizacion | Requiere autorizacion separada |
| Estado | Proposed |
| Evidencia | Pendiente |

**Objetivo:** decidir y aplicar, si se autoriza, el cambio minimo que resuelve la inconsistencia entre `DOCS/README.md` y la ubicacion de AEO.

**Criterios de finalizacion:** decision sobre si se enlaza AEO desde `DOCS/README.md` o se mantiene la excepcion; cambio minimo autorizado y verificado.

## AEO-TASK-0009 â€” Commit / publicacion de PRE-D0

| Campo | Valor |
|---|---|
| ID canonico | `TASK-0009` |
| Clase | Publicacion |
| Fase | PRE-D0 |
| Prioridad | high |
| Dependencias | `TASK-0005` |
| Requisitos | `REQ-0001` |
| Responsable | SHEMA-AI Coordinador |
| Autorizacion | Autorizada y utilizada (staging, commit, push, PR y merge) |
| Estado | Completed |
| Evidencia | `AEO-EVD-0007` |

**Resultado:** commit `667772303e879daa4822d5097966bd17d2cc418a`; push a `feat/adaptive-engineering-orchestrator-foundation`; PR #127 merged; merge `b364929d706a2b4ac287e1a16626adeaeaac3186`; CI obligatorio PASS. No se reescribieron commits. El cierre documental del parche de cierre (commit de cierre del parche) no esta versionado y queda pendiente de autorizacion especifica.

