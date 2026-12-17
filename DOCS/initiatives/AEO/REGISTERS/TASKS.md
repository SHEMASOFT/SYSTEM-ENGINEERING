# TASKS — Trabajo planificado y ejecutado

| Campo | Valor |
|---|---|
| Fuente de verdad | Este documento (PRE-D0, Markdown-first) |
| Estados | Semanticos; traduccion a enums en `../GOVERNANCE/WORKFLOW.md` |
| Ultima actualizacion | 2026-12-12 |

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
| `TASK-0006` | `AEO-TASK-0006` | Planificacion | Autorizar y planificar D0 | `REQ-0008` | Completed |
| `TASK-0007` | `AEO-TASK-0007` | Verificacion | Revalidar auditoria de memoria en D0 | `REQ-0004`, `REQ-0008` | Completed |
| `TASK-0008` | `AEO-TASK-0008` | Creacion | Resolver inconsistencia de `DOCS/README.md` | `REQ-0010` | Proposed |
| `TASK-0009` | `AEO-TASK-0009` | Publicacion | Commit / publicacion de PRE-D0 | `REQ-0001` | Completed |
| `TASK-0010` | `AEO-TASK-0010` | Planificacion | Autorizar y planificar D1 | `REQ-0011`, `REQ-0012` | Completed |
| `TASK-0011` | `AEO-TASK-0011` | Creacion | Diseno arquitectura objetivo (TO_BE) | `REQ-0011` | Completed |
| `TASK-0012` | `AEO-TASK-0012` | Creacion | Modelo lógico de componentes y responsabilidades | `REQ-0011` | Completed |
| `TASK-0013` | `AEO-TASK-0013` | Creacion | Flujos de datos y secuencias de ejecución | `REQ-0011` | Completed |
| `TASK-0014` | `AEO-TASK-0014` | Creacion | Modelo de contexto y memoria | `REQ-0004`, `REQ-0011` | Completed |
| `TASK-0015` | `AEO-TASK-0015` | Creacion | Modelo de orquestación y selección de agentes | `REQ-0011` | Completed |
| `TASK-0016` | `AEO-TASK-0016` | Creacion | Modelo de observabilidad, evaluación y aprendizaje | `REQ-0011` | Completed |
| `TASK-0017` | `AEO-TASK-0017` | Creacion | Modelo de permisos, aprobaciones y gobernanza | `REQ-0005`, `REQ-0011` | Completed |
| `TASK-0018` | `AEO-TASK-0018` | Creacion | Estrategia de integración con OpenCode y otros harnesses | `REQ-0011` | Completed |
| `TASK-0019` | `AEO-TASK-0019` | Creacion | ADRs de decisiones arquitectónicas D1 | `REQ-0011` | Completed |
| `TASK-0020` | `AEO-TASK-0020` | Creacion | SDD de primera entrega funcional (P0) | `REQ-0012` | Completed |
| `TASK-0021` | `AEO-TASK-0021` | Planificacion | Backlog de implementación con tareas, dependencias y criterios | `REQ-0012` | Completed |
| `TASK-0022` | `AEO-TASK-0022` | Creacion | Estrategia de pruebas y matriz de trazabilidad | `REQ-0013` | Completed |
| `TASK-0023` | `AEO-TASK-0023` | Verificacion | Ejecutar piloto D2-P0.1 | `REQ-0012` | Completed |
| `TASK-0024` | `AEO-TASK-0024` | Creacion | Corregir auditoria y estados D2-P0.1 | `REQ-0012`, `REQ-0013` | Completed |
| `TASK-0025` | `AEO-TASK-0025` | Publicacion | Decision del propietario sobre merge PR #128 y destino `6c9a87b` | `REQ-0005`, `REQ-0012` | Blocked |
| `TASK-0026` | `AEO-TASK-0026` | Cierre | Cierre tecnico y documentalmente de D2-P0.1 | `REQ-0005`, `REQ-0012` | Completed |
| `TASK-0027` | `AEO-TASK-0027` | Planificacion | Declarar profiles.work y revisar ceremonia | `REQ-0005` | Proposed |
| `TASK-0028` | `AEO-TASK-0028` | Creacion | Autorizar e implementar `se audit ids` | `REQ-0012` | Completed |

## AEO-TASK-0001 — Crear worktree y rama aislados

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

## AEO-TASK-0002 — Crear `PROJECT.json` y estructura documental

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

## AEO-TASK-0003 — Ejecutar validacion MANAGED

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

## AEO-TASK-0004 — Preparar sesion inicial y continuidad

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

## AEO-TASK-0005 — Revision del propietario sobre PRE-D0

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

## AEO-TASK-0006 — Autorizar y planificar D0

| Campo | Valor |
|---|---|
| ID canonico | `TASK-0006` |
| Clase | Planificacion |
| Fase | D0 |
| Prioridad | high |
| Dependencias | `TASK-0005` |
| Requisitos | `REQ-0008` |
| Responsable | SHEMASOFT + SHEMA-AI Coordinador |
| Autorizacion | Autorizada y utilizada (D0, commit `be854d7`) |
| Estado | Completed |
| Evidencia | Commit `be854d7` — diagnostico AS-IS y GAPS de D0 cerrados |

**Objetivo:** obtener autorizacion de D0 y aprobar su alcance, metodo y entregables.

**Criterios de finalizacion:** autorizacion de D0 registrada; alcance, metodo y entregables de D0 aprobados; G0 evaluado.

**Resultado:** D0 cerrada en el commit `be854d7` con `ARCHITECTURE/AS_IS.md` y `ARCHITECTURE/GAPS.md` verificados; G0 pasado como consecuencia del cierre de D0.

## AEO-TASK-0007 — Revalidar auditoria de memoria en D0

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

## AEO-TASK-0008 — Resolver inconsistencia de `DOCS/README.md`

| Campo | Valor |
|---|---|
| ID canonico | `TASK-0008` |
| Clase | Creacion |
| Fase | PRE-D0 o D0 |
| Prioridad | low |
| Dependencias | `TASK-0005` |
| Requisitos | `REQ-0010` |
| Responsable | Documentation |
| Autorizacion | Autorizada por propietario (2026-12-17) |
| Estado | Completed |
| Evidencia | `AEO-EVD-0024` |

**Objetivo:** decidir y aplicar, si se autoriza, el cambio minimo que resuelve la inconsistencia entre `DOCS/README.md` y la ubicacion de AEO.

**Criterios de finalizacion:** decision sobre si se enlaza AEO desde `DOCS/README.md` o se mantiene la excepcion; cambio minimo autorizado y verificado.

**Resolucion (2026-12-17):** se mantiene la excepcion documentada sin modificar `DOCS/README.md` porque pertenece al baseline protegido (`DOCS/coverage-baseline.json`); AEO permanece trazable desde `DOCS/initiatives/AEO/README.md` y `PROJECT.json` (`AEO-EVD-0024`).

## AEO-TASK-0009 — Commit / publicacion de PRE-D0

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
| Autorizacion | Autorizada y utilizada (D1, commit `ef5f4ae`) |
| Estado | Completed |
| Evidencia | Commit `ef5f4ae` — autorizacion y planificacion de D1 registradas en `SESSIONS/AEO-SES-D1-0001.md` y su continuidad |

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
| Autorizacion | Autorizada y utilizada (D1, commit `ef5f4ae`) |
| Estado | Completed |
| Evidencia | Commit `ef5f4ae` — `ARCHITECTURE/TO_BE.md` |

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
| Autorizacion | Autorizada y utilizada (D1, commit `ef5f4ae`) |
| Estado | Completed |
| Evidencia | Commit `ef5f4ae` — `ARCHITECTURE/COMPONENTS.md` |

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
| Autorizacion | Autorizada y utilizada (D1, commit `ef5f4ae`) |
| Estado | Completed |
| Evidencia | Commit `ef5f4ae` — `ARCHITECTURE/FLOWS.md` |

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
| Autorizacion | Autorizada y utilizada (D1, commit `ef5f4ae`) |
| Estado | Completed |
| Evidencia | Commit `ef5f4ae` — `ARCHITECTURE/MEMORY.md`, `ADR-1003` |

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
| Autorizacion | Autorizada y utilizada (D1, commit `ef5f4ae`) |
| Estado | Completed |
| Evidencia | Commit `ef5f4ae` — `ARCHITECTURE/ORCHESTRATION.md` |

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
| Autorizacion | Autorizada y utilizada (D1, commit `ef5f4ae`) |
| Estado | Completed |
| Evidencia | Commit `ef5f4ae` — `ARCHITECTURE/OBSERVABILITY.md` |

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
| Autorizacion | Autorizada y utilizada (D1, commit `ef5f4ae`) |
| Estado | Completed |
| Evidencia | Commit `ef5f4ae` — `ARCHITECTURE/GOVERNANCE.md` |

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
| Autorizacion | Autorizada y utilizada (D1, commit `ef5f4ae`) |
| Estado | Completed |
| Evidencia | Commit `ef5f4ae` — `ARCHITECTURE/INTEGRATION.md`, `ADR-1004` |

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
| Autorizacion | Autorizada y utilizada (D1, commit `ef5f4ae`) |
| Estado | Completed |
| Evidencia | Commit `ef5f4ae` — `ADR-1002` a `ADR-1005` (estado `Proposed`, pendientes del propietario) |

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
| Autorizacion | Autorizada y utilizada (D1, commit `ef5f4ae`) |
| Estado | Completed |
| Evidencia | Commit `ef5f4ae` — `ARCHITECTURE/SDD-P0.md` |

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
| Autorizacion | Autorizada y utilizada (D1, commit `ef5f4ae`) |
| Estado | Completed |
| Evidencia | Commit `ef5f4ae` — `REGISTERS/BACKLOG-P0.md` |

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
| Autorizacion | Autorizada y utilizada (D1, commit `ef5f4ae`) |
| Estado | Completed |
| Evidencia | Commit `ef5f4ae` — `REGISTERS/TEST-STRATEGY.md` |

**Objetivo:** definir estrategia de pruebas escalonada y matriz de trazabilidad que vincule requisitos, tareas, decisiones, evidencias y estados.

**Criterios de finalizacion:** pruebas escalonadas (afectadas → integración → suite completa); matriz de trazabilidad con vacíos marcados como Pendiente o N/A, nunca inventados.

## AEO-TASK-0023 — Ejecutar piloto D2-P0.1

| Campo | Valor |
|---|---|
| ID canonico | `TASK-0023` |
| Clase | Verificacion |
| Fase | D2 |
| Prioridad | high |
| Dependencias | `TASK-0010`..`TASK-0022` |
| Requisitos | `REQ-0012` |
| Responsable | SHEMA-AI Coordinador (Tester delegado) |
| Autorizacion | Piloto P0.1 autorizado (solo lectura); commit no autorizado |
| Estado | Completed |
| Evidencia | `AEO-EVD-0009` |

**Objetivo:** ejecutar el piloto documental D2-P0.1 sobre los documentos de AEO y producir un informe verificable sin modificar codigo de sistema.

**Criterios de finalizacion:** piloto ejecutado con alcance documental; resultados y limitaciones registrados; evidencia reproducible; sin escritura de memoria ni cambios de codigo.

**Resultado:** el piloto se ejecuto y su informe original fue corregido. **No se considera aprobado**: la revision no fue independiente (mismo agente) y `P0.1-12` quedo INCUMPLIDO por el commit `6c9a87b` no autorizado.

## AEO-TASK-0024 — Corregir auditoria y estados D2-P0.1

| Campo | Valor |
|---|---|
| ID canonico | `TASK-0024` |
| Clase | Creacion |
| Fase | D2 |
| Prioridad | critical |
| Dependencias | `TASK-0023` |
| Requisitos | `REQ-0012`, `REQ-0013` |
| Responsable | SHEMA-AI Coordinador (Tester / Reviewer) |
| Autorizacion | Correccion documental autorizada (cuatro archivos); auditor no versionado |
| Estado | Completed |
| Evidencia | `AEO-EVD-0009` (auditoria de IDs: 122 IDs, 118 definidas + 4 externas, 0 sin definicion); `AEO-EVD-0010` (delegacion multiagente y revision independiente: CORRECTION_REVIEW=PASS) |

**Objetivo:** corregir la auditoria del piloto: auditor reutilizable, informe reproducible, pruebas de ejecucion y correcciones documentales de metricas y estados.

**Criterios de finalizacion:** el auditor distingue definiciones canonicas, definiciones de indice, referencias, alias e IDs externas; el informe declara 0 IDs sin definicion; se corrigen los estados y metricas sin inventar tareas; H2-H8 resueltos; N1-N4 resueltas; CORRECTION_REVIEW=PASS; suite final PASS.

**Resultado:** `SCRIPTS/aeo_id_audit.py`, `REGISTERS/ID-AUDIT.md` y `TESTS/test_aeo_id_audit.py` produjeron la auditoria base: 116 IDs unicas, 112 definidas + 4 externas, 0 sin definicion y 0 ambiguas sobre 55 archivos `.md` de HEAD `6c9a87b` (snapshot historico inalterado, HEAD de inicio / base de corrección). Corpus corregido vigente: 56 archivos escaneados (`REGISTERS/ID-AUDIT.md` excluido), 122 IDs = 118 definidas + 4 externas, 0 sin definicion y 0 ambiguas (575 ms). Se corrigieron `STATUS.md`, `ROADMAP.md`, `TASKS.md` y `BACKLOG-P0.md`. Suite final: 1825 tests, `OK (skipped=2)`, 251.789 s, wrapper 253.394 ms, exit 0. Revisión final: CORRECTION_REVIEW=PASS (PARTIAL de la segunda revisión queda como antecedente superado); FORMAL_CLOSURE=BLOCKED solo por propietario. El auditor, el informe y las pruebas quedaron versionados en `34a90b0` y se publicaron en el PR #128 (`AEO-EVD-0013`); el comando no se promueve a contrato gobernado.

## AEO-TASK-0025 - Decision del propietario sobre merge PR #128 y destino `6c9a87b`

| Campo | Valor |
|---|---|
| ID canonico | `TASK-0025` |
| Clase | Publicacion |
| Fase | D2 |
| Prioridad | critical |
| Dependencias | `TASK-0023`, `TASK-0024` |
| Requisitos | `REQ-0005`, `REQ-0012` |
| Responsable | SHEMASOFT (propietario) |
| Autorizacion | Decision explicita del propietario SHEMASOFT (2026-12-17, Opcion A) |
| Estado | Completed |
| Evidencia | `AEO-EVD-0013`, `AEO-EVD-0022` (decision del propietario y cierre formal de D2) |

**Objetivo:** decidir el destino del commit `6c9a87b` (mantener, revertir o anotar) y el cierre formal de D2 (PR #128 ya integrado en `main@9db4aa5` el 2026-12-16).

**Criterios de finalizacion:** decision del propietario documentada sobre el destino de `6c9a87b` y el cierre formal de D2; no se reescribe historia sin autorizacion.

**Resolucion (2026-12-17, SHEMASOFT):** se mantiene `6c9a87b` en la historia de `main` anotado como incidente historico ya corregido (sin reescribir historia) y se declara el **cierre formal de D2** (`AEO-EVD-0022`, `AEO-RSK-D2-0001` cerrado).

## AEO-TASK-0026 — Cerrar técnica y documentalmente D2-P0.1

| Campo | Valor |
|---|---|
| ID canonico | `TASK-0026` |
| Clase | Cierre |
| Fase | D2 |
| Prioridad | critical |
| Dependencias | `TASK-0024` |
| Requisitos | `REQ-0005`, `REQ-0012` |
| Responsable | SHEMA-AI Coordinador (Tester / Reviewer) |
| Autorizacion | Corrección documental autorizada; commit local de cierre `ea8acd4` creado por el coordinador |
| Estado | Completed |
| Evidencia | `AEO-EVD-0011` (registrada por Analyst) |

**Objetivo:** cerrar técnica y documentalmente el piloto D2-P0.1: verificar que la herramienta de auditoría y el informe coincidan, confirmar las pruebas afectadas, ejecutar `se validate` PASS y crear el commit local de cierre.

**Criterios de finalizacion:** verificación herramienta-informe coincidente; pruebas afectadas verificadas; `python -X utf8 SCRIPTS/se.py validate --project DOCS/initiatives/AEO` PASS; `git diff --check` PASS; commit local de cierre creado (`ea8acd4`).

**Resultado:** cierre técnico/documental de D2-P0.1 completado. `AEO-EVD-0011` fue registrada por el Analyst y el commit local de cierre `ea8acd4` fue creado por el coordinador. `P0.1-12` queda INCUMPLIDO (no se reclasifica ni se aprueba el piloto ni `6c9a87b`).

## AEO-TASK-0027 — Declarar profiles.work y revisar ceremonia

| Campo | Valor |
|---|---|
| ID canonico | `TASK-0027` |
| Clase | Planificacion |
| Fase | D2 |
| Prioridad | high |
| Dependencias | Ninguna |
| Requisitos | `REQ-0005` |
| Responsable | SHEMASOFT (propietario) + SHEMA-AI Coordinador |
| Autorizacion | Autorizada por propietario (2026-12-17) |
| Estado | Completed |
| Evidencia | `AEO-EVD-0024` |

**Objetivo:** declarar el perfil `profiles.work` y revisar la ceremonia de `se ceremony` como parte de la gobernanza de D2.

**Criterios de finalizacion:** decision documentada sobre si se declara `profiles.work`; revisión de la ceremonia de `se ceremony` documentada.

**Resolucion (2026-12-17):** `se ceremony --project DOCS/initiatives/AEO` verificado (`CEREMONY: PASS`). Se decide explicitamente no declarar `profiles.work` en `DOCS/initiatives/AEO/PROJECT.json` mientras AEO siga siendo un corpus Markdown-first (declararlo con `criticality: high` exigiria registros JSON `sdds/` y `rdds/` propios de proyectos de entrega JSON, no del corpus documental AEO). Evidencia en `AEO-EVD-0024`.

## AEO-TASK-0028 — Autorizar e implementar `se audit ids`

| Campo | Valor |
|---|---|
| ID canonico | `TASK-0028` |
| Clase | Creacion |
| Fase | D2 |
| Prioridad | high |
| Dependencias | `TASK-0025`, `TASK-0027` |
| Requisitos | `REQ-0012` |
| Responsable | SHEMA-AI Coordinador (Implementer delegado) |
| Autorizacion | Propietario autorizó implementación local (DECLARED_SUPPORT); no exige ADR ni VERSION para esta entrega |
| Estado | Completed |
| Evidencia | `AEO-EVD-0012` (registrada por Analyst) |

**Objetivo:** implementar `se audit ids` como DECLARED_SUPPORT sobre el auditor existente `SCRIPTS/aeo_id_audit.py`, sin reconstruir el motor, sin tocar `commands.json`, `VERSION` ni adaptadores.

**Criterios de finalizacion:** `se audit ids --project <ruta>` implementado con JSON/resumen, `--fail-on-unresolved`, `--ref REF`, `--compare-ref REF`, `--report PATH`; 9 pruebas nuevas + 5 frontera + 37 commands + 22 motor = 73 pruebas específicas PASS; revisor IMPLEMENTATION_REVIEW=PASS; suite completa 1834 tests OK (skipped=2), 300.010 s, exit 0; `se validate` PASS; motor, 22 pruebas, commands.json, VERSION y adaptadores sin cambios.

**Resultado:** `SCRIPTS/se_core/cli.py`, `SCRIPTS/se_core/commands.py`, `TESTS/test_aeo_id_audit_cli.py`, `TESTS/test_cli_contract_boundary.py` y `COMMANDS/README.md` entregados como DECLARED_SUPPORT. La autorización del propietario cubrió la implementación local; la vía DECLARED_SUPPORT no exige ADR ni VERSION. La futura promoción a una entrada en `COMMANDS/commands.json` (sin ID asignada) requeriría contrato gobernado con ADR + VERSION y no se inicia. `TASK-0025` sigue `Blocked` (merge del PR #128 y destino de `6c9a87b`) y `TASK-0027` sigue `Proposed` (perfil/futura promoción gobernada).

---

## AEO-TASK-0029 — Ejecutar auditoria AS-IS de solo lectura (D0)

| Campo | Valor |
|---|---|
| ID canonico | `TASK-0029` |
| Clase | Verificacion |
| Fase | D0 |
| Prioridad | critical |
| Dependencias | `TASK-0005`, `TASK-0006` |
| Requisitos | `REQ-0008`, `REQ-0014` |
| Responsable | SHEMA-AI Coordinador |
| Autorizacion | `ADR-1006` |
| Estado | Completed |
| Evidencia | `AEO-EVD-0014` |

**Objetivo:** diagnosticar el estado real del motor, runner, LLM, MCP, memoria, gobernanza, comandos, pruebas y AEO.

**Criterios de finalizacion:** hallazgos clasificados con archivo:linea; muestreo independiente; `AS_IS.md` y `GAPS.md` actualizados; evidencia registrada.

## AEO-TASK-0030 — Fase 0: motor, runner y capa LLM

| Campo | Valor |
|---|---|
| ID canonico | `TASK-0030` |
| Clase | Implementacion |
| Fase | Fase 0 |
| Prioridad | critical |
| Dependencias | `TASK-0029` |
| Requisitos | `REQ-0014` |
| Responsable | Implementer / Tester |
| Autorizacion | `ADR-1006` |
| Estado | Completed |
| Evidencia | `AEO-EVD-0014` (diagnostico), `AEO-EVD-0017` (incremento 1), `AEO-EVD-0018` (incremento 2 y cierre) |

**Objetivo:** corregir `outputs`/`output`, bucle multigiro, fences JSON, herramienta `memory`, sandbox, proveedores LLM, `--start-node`, `execute`/`intent`/`plan`/CON-05 y el import perezoso de `httpx`.

**Hecho y verificado (`AEO-EVD-0017`, `AEO-EVD-0018`):** `outputs`/`output` + `memory:new:*` + `ReferenceDispatcher` con `project_dir` y prueba E2E sin mock; `--start-node` y ondas paralelas; bucle multigiro con `max_tool_turns`, acumulacion de `cached_tokens`, `context_budget <= 0`, fences JSON, herramienta `memory` y schema de agente; sandbox de escritura atomico LF contenido a `project_dir`; correcciones de `UniversalProvider`, `LocalProvider`, `AnthropicProvider` y sincronizacion de modelo `sync_runner_llm_config`; `retry_policy`, `timeout_seconds`, `edges[].condition` y `_next_execution_id`; `se execute`/`intent`/`plan`/`observe`/CON-05 y `execute.schema.json`; import perezoso de `httpx`.

**Criterios de finalizacion:** pruebas de integracion sin mock de `AgentRunner.run`; `se execute --json` valida contra schema; CON-05 en verde; suite y `se doctor` en verde.

## AEO-TASK-0031 — Fase 0: seguridad y gobernanza

| Campo | Valor |
|---|---|
| ID canonico | `TASK-0031` |
| Clase | Implementacion |
| Fase | Fase 0 |
| Prioridad | critical |
| Dependencias | `TASK-0029` |
| Requisitos | `REQ-0015` |
| Responsable | Security / Implementer |
| Autorizacion | `ADR-1006` |
| Estado | Completed |
| Evidencia | `AEO-EVD-0014` (diagnostico), `AEO-EVD-0017` (sandbox), `AEO-EVD-0018` (seguridad MCP/skills/restore/ceremonia/release) |

**Objetivo:** cerrar escape de sandbox, path traversal/RCE en MCP de skills, Tar Slip en `restore` y bypasses criticos de ceremonia/release.

**Criterios de finalizacion:** pruebas de ataque denegadas; contencion de rutas; severidades RCE correctas; sin regresion de comandos legitimos. Los ajustes remanentes de autoridad/capacidades pasan a `TASK-0032` (Fase 1).

## AEO-TASK-0032 — Fase 1: contratos, memoria y continuidad

| Campo | Valor |
|---|---|
| ID canonico | `TASK-0032` |
| Clase | Implementacion |
| Fase | Fase 1 |
| Prioridad | high |
| Dependencias | `TASK-0030`, `TASK-0031` |
| Requisitos | `REQ-0016` |
| Responsable | Implementer / Tester |
| Autorizacion | Autorizada por el propietario (2026-12-16) |
| Estado | Completed |
| Evidencia | `AEO-EVD-0019` |

**Objetivo:** fuente unica de agentes, gobernanza completa, memoria P3.1 y continuidad (`handoff`, HAR, `resume`, `context`).

## AEO-TASK-0033 — Fase 2: orquestacion full-stack

| Campo | Valor |
|---|---|
| ID canonico | `TASK-0033` |
| Clase | Implementacion |
| Fase | Fase 2 |
| Prioridad | high |
| Dependencias | `TASK-0032` |
| Requisitos | `REQ-0017` |
| Responsable | Architect / Implementer |
| Autorizacion | Autorizada por propietario (2026-12-16) |
| Estado | Completed |
| Evidencia | `AEO-EVD-0020` |

**Objetivo:** compilador `Plan -> Workflow`, oleadas paralelas, retry/timeout, pausa/reanudacion, evidencia por tarea y economia de tokens.

## AEO-TASK-0034 — Fase 3: AEO, multi-runtime y observabilidad

| Campo | Valor |
|---|---|
| ID canonico | `TASK-0034` |
| Clase | Implementacion |
| Fase | Fase 3 |
| Prioridad | medium |
| Dependencias | `TASK-0033` |
| Requisitos | `REQ-0018` |
| Responsable | Architect / DevOps / Visual |
| Autorizacion | Autorizada por propietario (2026-12-16) |
| Estado | Completed |
| Evidencia | `AEO-EVD-0021` |

**Objetivo:** IR de adaptadores, descomposicion de `commands.py`, SE-CONSOLE con workflows/HAR y bucle adaptativo AEO.

## AEO-TASK-0035 — Persistir contexto y continuidad para harnesses

| Campo | Valor |
|---|---|
| ID canonico | `TASK-0035` |
| Clase | Preparacion |
| Fase | D0 |
| Prioridad | critical |
| Dependencias | `TASK-0029` |
| Requisitos | `REQ-0019` |
| Responsable | SHEMA-AI Coordinador |
| Autorizacion | `ADR-1006` |
| Estado | Completed |
| Evidencia | `AEO-EVD-0014`, `AEO-EVD-0015` |

**Objetivo:** actualizar estado, diagnostico, brechas, diseno, roadmap, sesion y paquete de continuidad para que cualquier harness retome sin la conversacion.

**Criterios de finalizacion:** `STATUS.md` real; `AS_IS.md`, `GAPS.md`, `TO_BE.md` y `ROADMAP.md` actualizados; `AEO-SES-0002` y continuidad creados; validacion PASS.
