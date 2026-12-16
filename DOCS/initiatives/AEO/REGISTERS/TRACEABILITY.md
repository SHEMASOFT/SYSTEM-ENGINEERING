# TRACEABILITY — Matriz de trazabilidad

| Campo | Valor |
|---|---|
| Fuente de verdad | Este documento (vista derivada de los registros) |
| Alcance | PRE-D0, D0, D1 y D2 |
| Ultima actualizacion | 2026-12-12 |

## Reglas

- La matriz es una vista; los registros maestros tienen el detalle.
- La matriz separa la tarea que **crea o prepara** el artefacto de la que lo **verifica o revisa**.
- Una evidencia se atribuye a la tarea que efectivamente la produjo o verifico, no a la que la menciona.
- No se declara cobertura completa si falta requisito, tarea, decision o evidencia.
- Los vacios se marcan como `Pendiente` o `N/A`, nunca se inventan.
- Un requisito puede tener criterios cumplidos y seguir `In Progress`; el estado global no se eleva sin revision del propietario.
- `se trace` no aplica porque no hay registros JSON de coleccion.

## Matriz

| Requisito | Tareas de produccion (creacion, preparacion o publicacion) | Tareas de verificacion/revision | Decision | Evidencia | Estado |
|---|---|---|---|---|---|
| `AEO-REQ-0001` Seguimiento versionado | `AEO-TASK-0001`, `AEO-TASK-0002`, `AEO-TASK-0009` | `AEO-TASK-0005` | `ADR-1001` | `AEO-EVD-0001`, `AEO-EVD-0002`, `AEO-EVD-0003`, `AEO-EVD-0007` | In Progress |
| `AEO-REQ-0002` Continuidad | `AEO-TASK-0004` | `AEO-TASK-0005` | `ADR-1001` | `AEO-EVD-0003` | In Progress |
| `AEO-REQ-0003` Trazabilidad | `AEO-TASK-0002`, `AEO-TASK-0004` | `AEO-TASK-0005` | `ADR-1001` | `AEO-EVD-0003`, `AEO-EVD-0006`, `AEO-EVD-0009` | In Progress |
| `AEO-REQ-0004` Memoria auxiliar | `AEO-TASK-0002` | `AEO-TASK-0005`, `AEO-TASK-0007` (D0, completado) | `ADR-1001` | `AEO-EVD-0004` | In Progress |
| `AEO-REQ-0005` Gobernanza | `AEO-TASK-0001`, `AEO-TASK-0002`, `AEO-TASK-0004`, `AEO-TASK-0025` (Blocked), `AEO-TASK-0026` (Completed) | `AEO-TASK-0005` | `ADR-1001` | `AEO-EVD-0001`, `AEO-EVD-0003`, `AEO-EVD-0011`, `AEO-EVD-0013` | In Progress |
| `AEO-REQ-0006` Validacion MANAGED | `AEO-TASK-0002`, `AEO-TASK-0003` | `AEO-TASK-0005` | `ADR-1001` | `AEO-EVD-0002`, `AEO-EVD-0006` | In Progress |
| `AEO-REQ-0007` Clasificacion epistemica | `AEO-TASK-0002` | `AEO-TASK-0005`, `AEO-TASK-0007` (D0, completado) | `ADR-1001` | `AEO-EVD-0002`, `AEO-EVD-0004`, `AEO-EVD-0006` | In Progress |
| `AEO-REQ-0008` Deuda de memoria D0 | `AEO-TASK-0006` (propuesta) | `AEO-TASK-0007` (D0, completado) | `ADR-1001` | `AEO-EVD-0004` | Proposed |
| `AEO-REQ-0009` Markdown-first | `AEO-TASK-0002` | `AEO-TASK-0005` | `ADR-1001` | `AEO-EVD-0003`, `AEO-EVD-0006` | In Progress |
| `AEO-REQ-0010` Descubribilidad | `AEO-TASK-0002`, `AEO-TASK-0008` (propuesta) | `AEO-TASK-0005` | `ADR-1001` | `AEO-EVD-0001`, `AEO-EVD-0003` | In Progress |
| `AEO-REQ-0011` Arquitectura objetivo | `AEO-TASK-0010` (planificación), `AEO-TASK-0011`, `AEO-TASK-0012`, `AEO-TASK-0013`, `AEO-TASK-0014`, `AEO-TASK-0015`, `AEO-TASK-0016`, `AEO-TASK-0017`, `AEO-TASK-0018`, `AEO-TASK-0019` | `AEO-TASK-0019` (ADRs; aprobación del propietario pendiente) | `ADR-1002` (propuesta) | `ARCHITECTURE/TO_BE.md`, `ARCHITECTURE/COMPONENTS.md`, `ARCHITECTURE/FLOWS.md`, `ARCHITECTURE/MEMORY.md`, `ARCHITECTURE/ORCHESTRATION.md`, `ARCHITECTURE/OBSERVABILITY.md`, `ARCHITECTURE/GOVERNANCE.md`, `ARCHITECTURE/INTEGRATION.md`, `DECISIONS/ADR-1002`..`ADR-1005`, commit `ef5f4ae` | In Progress |
| `AEO-REQ-0012` Primer recorrido P0 | `AEO-TASK-0020` (SDD), `AEO-TASK-0021` (backlog), `AEO-TASK-0023` (piloto P0.1), `AEO-TASK-0025` (merge del PR #128 y destino de `6c9a87b`; Blocked), `AEO-TASK-0026` (Completed), `AEO-TASK-0028` (Completed) | `AEO-TASK-0022` (pruebas), `AEO-TASK-0024` (auditoría reproducible) | `ADR-1005` (propuesta) | `ARCHITECTURE/SDD-P0.md`, `REGISTERS/BACKLOG-P0.md`, `REGISTERS/ID-AUDIT.md`, `AEO-EVD-0009`, `AEO-EVD-0010`, `AEO-EVD-0011`, `AEO-EVD-0012`, `AEO-EVD-0013`, commit `ef5f4ae` | Proposed |
| `AEO-REQ-0013` Estrategia de pruebas y trazabilidad | `AEO-TASK-0022`, `AEO-TASK-0024` (auditoría y estados D2) | `AEO-TASK-0022`, `AEO-TASK-0024` | `ADR-1002` (propuesta) | `REGISTERS/TEST-STRATEGY.md`, `REGISTERS/ID-AUDIT.md`, commit `ef5f4ae` | Proposed |

## Metodo

- `TASK-0001` creo el worktree y la rama aislados desde la base aprobada.
- `TASK-0002` creo el manifiesto y la estructura documental, incluidos `GOVERNANCE/MEMORY_PROTOCOL.md` (`REQ-0004`), `GOVERNANCE/APPROVALS.md` y `GOVERNANCE/WORKFLOW.md` (`REQ-0005`), `REGISTERS/TRACEABILITY.md` (`REQ-0003`), `GOVERNANCE/VALIDATION.md` y `PROJECT.json` (`REQ-0006`) y `README.md`/`STATUS.md`/`CHARTER.md` (`REQ-0010`).
- `TASK-0003` ejecuto la validacion MANAGED y produjo `AEO-EVD-0002`.
- `TASK-0004` preparo la sesion inicial y el registro de evidencia/autorizaciones (`REQ-0002`, `REQ-0003`, `REQ-0005`).
- `TASK-0005` es la revision del propietario; se completo con la aprobacion del propietario del informe de auditoria post-merge y el patch de cierre el 2026-12-10, y el cierre formal del parche de cierre documental con el commit de cierre del parche.
- `TASK-0009` fue la publicacion de PRE-D0; se completo con commit `6677723`, push, PR #127 y merge `b364929`; evidencia `AEO-EVD-0007`. No se reescribieron commits.
- `TASK-0007` se completo en D0 con `AEO-EVD-0004` revalidado (17 hallazgos, 8 VERIFIED, 9 REPORTED). `TASK-0008` sigue `Proposed`; sus columnas no se rellenan con trabajo no ejecutado.
- `TASK-0010` a `TASK-0022` se completaron con el cierre de D1 (`ef5f4ae`): arquitectura objetivo, documentos C1-C9, `ADR-1002` a `ADR-1005`, `SDD-P0`, backlog P0 y estrategia de pruebas. Las ADRs siguen `Proposed`; la aprobación del propietario está pendiente.
- `TASK-0028` implementó `se audit ids` como `DECLARED_SUPPORT` (`AEO-EVD-0012`); el push y el PR fueron autorizados el 2026-12-13 y el PR #128 quedó abierto con 7 commits y CI 3/3 PASS (`AEO-EVD-0013`). El merge sigue pendiente.
- `TASK-0023` quedo `Completed` como ejecución del piloto documental D2-P0.1; su informe original fue corregido por `TASK-0024` (`AEO-EVD-0009`). `TASK-0025` esta `Blocked` a la espera de la decisión del propietario sobre el commit `6c9a87b`. D2 no se declara cerrada.

## Fase D2 — Piloto P0.1 (2026-12-11)

| Tarea | Estado | Evidencia | Documento |
|---|---|---|---|
| `AEO-TASK-0023` Ejecutar piloto D2-P0.1 | Completed | `AEO-EVD-0009` | `SESSIONS/AEO-SES-D2-0001.md` |
| `AEO-TASK-0024` Corregir auditoría y estados D2-P0.1 | Completed | `AEO-EVD-0009`, `AEO-EVD-0010` | [`REGISTERS/ID-AUDIT.md`](ID-AUDIT.md) |
| `AEO-TASK-0025` Decisión del propietario sobre merge del PR #128 y destino de `6c9a87b` | Blocked | `AEO-EVD-0013` | `STATUS.md` |
| `AEO-TASK-0026` Cierre técnico/documental D2-P0.1 y preparación del siguiente incremento | Completed | `AEO-EVD-0011` | `REGISTERS/EVIDENCE.md` |
| `AEO-TASK-0027` Declarar `profiles.work` y revisar ceremonia | Proposed | `TASK-0026` | `AEO-EVD-0011` |
| `AEO-TASK-0028` Autorizar e implementar `se audit ids` | Completed | `AEO-EVD-0012`, `AEO-EVD-0013`, sesión `AEO-SES-D2-0002` | `REGISTERS/EVIDENCE.md`, `SESSIONS/AEO-SES-D2-0002.md` |

`AEO-EVD-0009` registra la auditoría reproducible: 0 IDs sin definición, 0 ambiguas y la retractación de la afirmación histórica de 280 huérfanas. `AEO-EVD-0010` registra la delegación multiagente y la revisión independiente adversarial de la corrección D2-P0.1 (fecha 2026-12-12; antecedente PARTIAL superado, CORRECTION_REVIEW PASS final). `AEO-EVD-0011` registra el cierre técnico/documental D2-P0.1 (VERIFIED) y el cierre formal BLOCKED a la espera de la decisión del propietario. `AEO-EVD-0013` registra la publicación del PR #128 (7 commits, CI 3/3 PASS, 0 reviews; merge pendiente). El piloto no tuvo revisión independiente real en su ejecución original y `P0.1-12` quedó incumplido por el commit no autorizado. D2 no se declara cerrada.

## Requisitos cumplidos

| Requisito | Criterio cumplido | Evidencia | Nota |
|---|---|---|---|
| `REQ-0001` | Criterio 1: existe `DOCS/initiatives/AEO/` con `PROJECT.json` valido | `AEO-EVD-0002`, `AEO-EVD-0003` | El requisito global sigue `In Progress` hasta la revision del propietario |
| `REQ-0001` | Integracion versionada: commit `6677723` integrado en `main` por el merge `b364929` | `AEO-EVD-0007` | El requisito global sigue `In Progress`; la aprobacion no eleva automaticamente a `Verified` |
| `REQ-0006` | Criterio 3: `se validate --project` PASS | `AEO-EVD-0002` | PASS registrado el 2026-12-10; el requisito global sigue `In Progress` |
| `REQ-0009` | Criterios 1-2: sin colecciones JSON; `PROJECT.json` unico JSON | `AEO-EVD-0003` | Cumplido en PRE-D0 |
| `REQ-0011` | Criterio 1: `ARCHITECTURE/TO_BE.md` contiene las nueve capacidades (C1-C9) | Commit `ef5f4ae`; `ARCHITECTURE/TO_BE.md` | Diseño D1 cerrado; el requisito sigue `In Progress` hasta aprobación del propietario |
| `REQ-0012` | Criterio 1: `ARCHITECTURE/SDD-P0.md` especifica el recorrido P0 | Commit `ef5f4ae`; `ARCHITECTURE/SDD-P0.md` | Diseño D1 cerrado; el requisito sigue `Proposed` hasta aprobación del propietario |
| `REQ-0013` | Criterio 1: `REGISTERS/TEST-STRATEGY.md` define pruebas escalonadas | Commit `ef5f4ae`; `REGISTERS/TEST-STRATEGY.md` | Diseño D1 cerrado; el requisito sigue `Proposed` hasta aprobación del propietario |

## Requisitos pendientes

| Requisito | Pendiente | Dependencia | Responsable |
|---|---|---|---|
| `REQ-0001`, `REQ-0003`, `REQ-0005`, `REQ-0007` | Verificación y aprobación del propietario | `TASK-0005` | Propietario |
| `REQ-0002` | Cierre formal declarado 2026-12-10 sin memoria; no aplica confirmación de persistencia. Cerrado con el commit de cierre del parche documental. | `TASK-0005` | Propietario |
| `REQ-0004`, `REQ-0008` | Revalidación completada en D0 (`AEO-EVD-0004`: 17 hallazgos, 8 VERIFIED y 9 REPORTED); falta aprobación del propietario y reconciliar `TASK-0006`/`TASK-0007` en `TASKS.md`. | `TASK-0007` (D0) | Propietario / Analyst |
| `REQ-0006` | Aprobación del propietario sobre el requisito global; el criterio PASS ya está cumplido. | `TASK-0005` | Propietario |
| `REQ-0009` | Aprobación del propietario sobre el requisito global; los criterios 1-2 ya están cumplidos. | `TASK-0005` | Propietario |
| `REQ-0010` | Enlace o excepción documentada en `DOCS/README.md` | `TASK-0008` | Documentation |
| `REQ-0011` | Aprobación del propietario de la arquitectura D1 y de `ADR-1002` a `ADR-1005` | `TASK-0019` | Propietario |
| `REQ-0012` | Aprobación del propietario del SDD-P0 y del piloto D2-P0.1; decisión sobre `6c9a87b` | `TASK-0025` (Blocked) | Propietario |
| `REQ-0013` | Aprobación del propietario de la estrategia de pruebas y de la matriz | `TASK-0022` | Propietario |

## Relaciones todavia no trazadas

| Relacion | Estado | Nota |
|---|---|---|
| `REQ-0010` → enlace desde `DOCS/README.md` | Pendiente | `TASK-0008` `Proposed`; modificar `DOCS/README.md` no esta autorizado |
| `TASK-0008` → evidencia | Vacio | Tarea propuesta sin ejecucion |
| `TASK-0025` → decisión del propietario sobre merge del PR #128 y destino de `6c9a87b` | Blocked | Commit `6c9a87b` no autorizado retroactivamente; PR #128 abierto y publicado; merge pendiente |
| `REQ-0011`..`REQ-0013` → aprobacion del propietario | Pendiente | Diseno D1 cerrado en `ef5f4ae`; ADRs y requisitos sin aprobacion |
| D2 → cierre formal | Pendiente | D2 no se declara cerrada; requiere decision del propietario y commit autorizado |

**Resueltas:**
- 2026-12-10: `REQ-0002` → cierre formal (sesion cerrada sin memoria; `AEO-SES-0001` y `AEO-EVD-0007`); `TASK-0009` → evidencia (`AEO-EVD-0007`).
- D0: `TASK-0007` → revalidacion de memoria (`AEO-EVD-0004`, 17 hallazgos: 8 VERIFIED y 9 REPORTED); `REQ-0004` y `REQ-0008` dejan de estar bloqueados por D0.
- D1: `TASK-0010`..`TASK-0022` → `Completed` con commit `ef5f4ae` y documentos D1; `REQ-0011`..`REQ-0013` quedan a la espera de aprobacion del propietario.
- D2-P0.1: `TASK-0023` → `Completed` (piloto documental); `TASK-0024` → `Completed` (corrección, revisión final CORRECTION_REVIEW PASS y suite final OK); `TASK-0025` → `Blocked` (decisión del propietario sobre merge del PR #128 y destino de `6c9a87b`; FORMAL_CLOSURE BLOCKED); `TASK-0026` → `Completed` (cierre técnico/documental, `AEO-EVD-0011`); `TASK-0027` → `Proposed` (declarar `profiles.work` y revisar ceremonia); `TASK-0028` → `Completed` (implementación funcional `se audit ids`, `AEO-EVD-0012`, publicada en PR #128 según `AEO-EVD-0013`; declared support, no contrato gobernado).

## Promocion futura

Si una fase posterior introduce registros JSON canonicos, la matriz se regenerara desde las colecciones y se mantendra este documento como vista o se archivara mediante ADR. No se mantendran dos fuentes de verdad. La conversion exigira auditoria de schemas, mapeo de categorias y estados, conservacion de informacion semantica, contrato de sucesores, ADR especifico y aprobacion del propietario (ver `../TEMPLATES/README.md` y `../GOVERNANCE/WORKFLOW.md`).

---

## Fase 0 — Estabilizacion P0 (PR #129, remapeada sobre `main@9db4aa5`)

| Requisito | Brechas | Decision | Tareas | Evidencia | Estado |
|---|---|---|---|---|---|
| `AEO-REQ-0014` | `GAP-0022`, `GAP-0023`, `GAP-0024`, `GAP-0025`, `GAP-0026` | `ADR-1006` | `AEO-TASK-0029`, `AEO-TASK-0030` | `AEO-EVD-0014`, `AEO-EVD-0017`, `AEO-EVD-0018` | Verified |
| `AEO-REQ-0015` | `GAP-0027`, `GAP-0028`, `GAP-0029` | `ADR-1006` | `AEO-TASK-0031` | `AEO-EVD-0017`, `AEO-EVD-0018` | Verified |
| `AEO-REQ-0016` | `GAP-0030`, `GAP-0032`, `GAP-0033`, `GAP-0041` | `ADR-1006` | `AEO-TASK-0032` | Pendiente (Fase 1) | Ready |
| `AEO-REQ-0017` | `GAP-0031` | `ADR-1006` | `AEO-TASK-0033` | Pendiente (Fase 2) | Proposed |
| `AEO-REQ-0018` | `GAP-0034`..`GAP-0038` | `ADR-1006` | `AEO-TASK-0034` | Pendiente (Fase 3) | Proposed |
| `AEO-REQ-0019` | `GAP-0039`, `GAP-0040` | `ADR-1006` | `AEO-TASK-0035` | `AEO-EVD-0015`, `AEO-EVD-0016`, `AEO-EVD-0018` | Verified |
