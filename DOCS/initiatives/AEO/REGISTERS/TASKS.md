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
| `TASK-0010` | `AEO-TASK-0010` | Planificacion | Autorizar y planificar D1 | `REQ-0011`, `REQ-0012` | Proposed |
| `TASK-0011` | `AEO-TASK-0011` | Creacion | Diseno arquitectura objetivo (TO_BE) | `REQ-0011` | In Progress |
| `TASK-0012` | `AEO-TASK-0012` | Creacion | Modelo lógico de componentes y responsabilidades | `REQ-0011` | Proposed |
| `TASK-0013` | `AEO-TASK-0013` | Creacion | Flujos de datos y secuencias de ejecución | `REQ-0011` | Proposed |
| `TASK-0014` | `AEO-TASK-0014` | Creacion | Modelo de contexto y memoria | `REQ-0004`, `REQ-0011` | Proposed |
| `TASK-0015` | `AEO-TASK-0015` | Creacion | Modelo de orquestación y selección de agentes | `REQ-0011` | Proposed |
| `TASK-0016` | `AEO-TASK-0016` | Creacion | Modelo de observabilidad, evaluación y aprendizaje | `REQ-0011` | Proposed |
| `TASK-0017` | `AEO-TASK-0017` | Creacion | Modelo de permisos, aprobaciones y gobernanza | `REQ-0005`, `REQ-0011` | Proposed |
| `TASK-0018` | `AEO-TASK-0018` | Creacion | Estrategia de integración con OpenCode y otros harnesses | `REQ-0011` | Proposed |
| `TASK-0019` | `AEO-TASK-0019` | Creacion | ADRs de decisiones arquitectónicas D1 | `REQ-0011` | Proposed |
| `TASK-0020` | `AEO-TASK-0020` | Creacion | SDD de primera entrega funcional (P0) | `REQ-0012` | Proposed |
| `TASK-0021` | `AEO-TASK-0021` | Planificacion | Backlog de implementación con tareas, dependencias y criterios | `REQ-0012` | Proposed |
| `TASK-0022` | `AEO-TASK-0022` | Creacion | Estrategia de pruebas y matriz de trazabilidad | `REQ-0013` | Proposed |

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

## AEO-TASK-0010 — Autorizar y planificar D1

| Campo | Valor |
|---|---|
| ID canonico | `TASK-0010` |
| Clase | Planificacion |
| Fase | D1 |
| Prioridad | critical |
| Dependencias | `TASK-0005` |
| Requisitos | `REQ-0011`, `REQ-0012` |
| Responsable | SHEMASOFT + SHEMA-AI Coordinador |
| Autorizacion | Requiere autorizacion expresa del propietario |
| Estado | Proposed |
| Evidencia | Pendiente |

**Objetivo:** obtener autorizacion de D1 y aprobar su alcance, metodo y entregables de diseño objetivo.

**Criterios de finalizacion:** autorizacion de D1 registrada; alcance, metodo y entregables de D1 aprobados; G1 evaluado.

## AEO-TASK-0011 — Diseño arquitectura objetivo (TO_BE)

| Campo | Valor |
|---|---|
| ID canonico | `TASK-0011` |
| Clase | Creacion |
| Fase | D1 |
| Prioridad | critical |
| Dependencias | `TASK-0010` |
| Requisitos | `REQ-0011` |
| Responsable | SHEMA-AI Coordinador (Architect delegado) |
| Autorizacion | Requiere autorizacion de D1 |
| Estado | In Progress |
| Evidencia | `ARCHITECTURE/TO_BE.md` (DESIGN-ONLY) |

**Objetivo:** definir la arquitectura objetivo de AEO como Engineering Control Plane con las nueve capacidades (C1-C9).

**Criterios de finalizacion:** `ARCHITECTURE/TO_BE.md` cubre las nueve capacidades con responsabilidades y límites claros; brechas AS-IS vinculadas a componentes; no hay componentes duplicados sin justificación; decisiones documentadas en ADR.

## AEO-TASK-0012 — Modelo lógico de componentes y responsabilidades

| Campo | Valor |
|---|---|
| ID canonico | `TASK-0012` |
| Clase | Creacion |
| Fase | D1 |
| Prioridad | high |
| Dependencias | `TASK-0011` |
| Requisitos | `REQ-0011` |
| Responsable | Architect |
| Autorizacion | Requiere autorizacion de D1 |
| Estado | Proposed |
| Evidencia | Pendiente |

**Objetivo:** definir componentes, responsabilidades, entradas y salidas para cada capacidad (C1-C9).

**Criterios de finalizacion:** modelo lógico completo con mapeo requisito → tarea → componente; sin duplicación injustificada.

## AEO-TASK-0013 — Flujos de datos y secuencias de ejecución

| Campo | Valor |
|---|---|
| ID canonico | `TASK-0013` |
| Clase | Creacion |
| Fase | D1 |
| Prioridad | high |
| Dependencias | `TASK-0012` |
| Requisitos | `REQ-0011` |
| Responsable | Architect |
| Autorizacion | Requiere autorizacion de D1 |
| Estado | Proposed |
| Evidencia | Pendiente |

**Objetivo:** definir flujos de datos y secuencias de ejecución de extremo a extremo para el recorrido P0.

**Criterios de finalizacion:** flujos documentados desde recepción de tarea hasta cierre de sesión; puntos de decisión y handoffs identificados.

## AEO-TASK-0014 — Modelo de contexto y memoria

| Campo | Valor |
|---|---|
| ID canonico | `TASK-0014` |
| Clase | Creacion |
| Fase | D1 |
| Prioridad | high |
| Dependencias | `TASK-0011` |
| Requisitos | `REQ-0004`, `REQ-0011` |
| Responsable | Architect |
| Autorizacion | Requiere autorizacion de D1 |
| Estado | Proposed |
| Evidencia | Pendiente |

**Objetivo:** definir el modelo de memoria con tres capas (contexto de sesión, memoria canónica, Experience Memory) y reglas de recuperación, deduplicación, retención y trazabilidad.

**Criterios de finalizacion:** modelo de memoria sin almacenes paralelos sin justificación; memoria auxiliar subordinada como recuperación, no fuente de verdad.

## AEO-TASK-0015 — Modelo de orquestación y selección de agentes

| Campo | Valor |
|---|---|
| ID canonico | `TASK-0015` |
| Clase | Creacion |
| Fase | D1 |
| Prioridad | high |
| Dependencias | `TASK-0012` |
| Requisitos | `REQ-0011` |
| Responsable | Architect |
| Autorizacion | Requiere autorizacion de D1 |
| Estado | Proposed |
| Evidencia | Pendiente |

**Objetivo:** definir cómo se seleccionan, delegan y coordinan agentes; perfiles de capacidades; control de concurrencia; fallback y recuperación.

**Criterios de finalizacion:** modelo de selección basado en evidencia; un agente no aprueba su propio trabajo; revisión independiente por agente distinto.

## AEO-TASK-0016 — Modelo de observabilidad, evaluación y aprendizaje

| Campo | Valor |
|---|---|
| ID canonico | `TASK-0016` |
| Clase | Creacion |
| Fase | D1 |
| Prioridad | high |
| Dependencias | `TASK-0012` |
| Requisitos | `REQ-0011` |
| Responsable | Architect |
| Autorizacion | Requiere autorizacion de D1 |
| Estado | Proposed |
| Evidencia | Pendiente |

**Objetivo:** definir métricas de observabilidad, ciclo de aprendizaje adaptativo, reglas para propuesta y adopción de cambios.

**Criterios de finalizacion:** métricas definidas con umbrales; ciclo de aprendizaje con aprobación humana; nunca modificar contratos autónomamente.

## AEO-TASK-0017 — Modelo de permisos, aprobaciones y gobernanza

| Campo | Valor |
|---|---|
| ID canonico | `TASK-0017` |
| Clase | Creacion |
| Fase | D1 |
| Prioridad | high |
| Dependencias | `TASK-0011` |
| Requisitos | `REQ-0005`, `REQ-0011` |
| Responsable | Architect |
| Autorizacion | Requiere autorizacion de D1 |
| Estado | Proposed |
| Evidencia | Pendiente |

**Objetivo:** definir matriz de permisos, reglas de gobernanza, separación recomendación-autorización, protección de operaciones destructivas.

**Criterios de finalizacion:** matriz de permisos completa; ningún agente aprueba su propio trabajo; operaciones destructivas protegidas.

## AEO-TASK-0018 — Estrategia de integración con OpenCode y otros harnesses

| Campo | Valor |
|---|---|
| ID canonico | `TASK-0018` |
| Clase | Creacion |
| Fase | D1 |
| Prioridad | high |
| Dependencias | `TASK-0012` |
| Requisitos | `REQ-0011` |
| Responsable | Architect |
| Autorizacion | Requiere autorizacion de D1 |
| Estado | Proposed |
| Evidencia | Pendiente |

**Objetivo:** definir integración con OpenCode como harness inicial y adaptadores gobernados para otros harnesses.

**Criterios de finalizacion:** interfaz común de adaptadores; selección de harness basada en evidencia; sin dependencia de un único proveedor.

## AEO-TASK-0019 — ADRs de decisiones arquitectónicas D1

| Campo | Valor |
|---|---|
| ID canonico | `TASK-0019` |
| Clase | Creacion |
| Fase | D1 |
| Prioridad | critical |
| Dependencias | `TASK-0011` |
| Requisitos | `REQ-0011` |
| Responsable | Architect |
| Autorizacion | Requiere autorizacion de D1 |
| Estado | Proposed |
| Evidencia | Pendiente |

**Objetivo:** registrar decisiones arquitectónicas como ADR con alternativas, criterios y consecuencias.

**Criterios de finalizacion:** ADR-1002 (arquitectura objetivo), ADR-1003 (modelo de memoria), ADR-1004 (integración OpenCode), ADR-1005 (estrategia P0) creadas y en estado Proposed pendiente de aprobación del propietario.

## AEO-TASK-0020 — SDD de primera entrega funcional (P0)

| Campo | Valor |
|---|---|
| ID canonico | `TASK-0020` |
| Clase | Creacion |
| Fase | D1 |
| Prioridad | critical |
| Dependencias | `TASK-0011`, `TASK-0012` |
| Requisitos | `REQ-0012` |
| Responsable | Architect |
| Autorizacion | Requiere autorizacion de D1 |
| Estado | Proposed |
| Evidencia | Pendiente |

**Objetivo:** especificar la primera entrega funcional (P0) que complete el recorrido de extremo a extremo: recibir tarea, comprender, clasificar, recuperar contexto, planificar, seleccionar agentes, delegar, supervisar, recoger resultados, verificar, detectar bloqueos, producir informe verificable y cerrar sesión.

**Criterios de finalizacion:** `ARCHITECTURE/SDD-P0.md` especifica el recorrido P0 con criterios de aceptación comprobables; funciona con capacidades disponibles sin depender de P1/P2.

## AEO-TASK-0021 — Backlog de implementación

| Campo | Valor |
|---|---|
| ID canonico | `TASK-0021` |
| Clase | Planificacion |
| Fase | D1 |
| Prioridad | high |
| Dependencias | `TASK-0020` |
| Requisitos | `REQ-0012` |
| Responsable | Planner |
| Autorizacion | Requiere autorizacion de D1 |
| Estado | Proposed |
| Evidencia | Pendiente |

**Objetivo:** definir el backlog de implementación con tareas, dependencias, prioridades y criterios de aceptación para el primer incremento.

**Criterios de finalizacion:** backlog con tareas ordenadas por valor, dependencias, criterios de aceptación, estrategia de pruebas vinculada.

## AEO-TASK-0022 — Estrategia de pruebas y matriz de trazabilidad

| Campo | Valor |
|---|---|
| ID canonico | `TASK-0022` |
| Clase | Creacion |
| Fase | D1 |
| Prioridad | high |
| Dependencias | `TASK-0011` |
| Requisitos | `REQ-0013` |
| Responsable | Tester |
| Autorizacion | Requiere autorizacion de D1 |
| Estado | Proposed |
| Evidencia | Pendiente |

**Objetivo:** definir estrategia de pruebas escalonada y matriz de trazabilidad que vincule requisitos, tareas, decisiones, evidencias y estados.

**Criterios de finalizacion:** pruebas escalonadas (afectadas → integración → suite completa); matriz de trazabilidad con vacíos marcados como Pendiente o N/A, nunca inventados.

