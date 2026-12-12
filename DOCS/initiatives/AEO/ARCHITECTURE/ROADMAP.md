# ROADMAP — Fases y puertas

| Campo | Valor |
|---|---|
| Iniciativa | AEO |
| Fase actual | D2 — Piloto P0.1 / corrección |
| Estado | In Progress |
| Ultima actualizacion | 2026-12-12 |
| HEAD de inicio / base de corrección | `6c9a87b06b7ef5e2123a9704f72fb7ba5dc98c4a` (no autorizado) |
| Corrección local autorizada (baseline) | `34a90b0cca9c31bf9eb6cc02e0c16162b23b0926` — autorizada; **no aprueba `6c9a87b` retroactivamente** |
| Hash del commit local de cierre | Pendiente: se obtiene con `git rev-parse HEAD` después del commit de cierre y se entrega en el informe final; no se inventa. El coordinador creará ese commit después de la última validación. |
| `origin/main` | `b364929d706a2b4ac287e1a16626adeaeaac3186` |

## 1. Principios

- Cada fase tiene objetivo, entregables, criterios de salida y autorizacion.
- Ninguna fase comienza automaticamente al cerrar la anterior.
- Las puertas G0-G8 de SYSTEM-ENGINEERING se aplican cuando corresponda.
- AEO anade puertas propias cuando el riesgo o el contrato lo exijan.
- Un commit no autorizado no cierra una fase ni equivale a aprobacion.

## 2. Fases

| Fase | Objetivo | Estado | Entrada | Salida | Autorizacion requerida |
|---|---|---|---|---|---|
| PRE-D0 | Documentacion, memoria, trazabilidad y continuidad | **Cerrada e integrada** (merge `b364929`) | Diseno aprobado y Puerta B | Estructura validada + revision del propietario | Aprobacion de PRE-D0 |
| D0 | Diagnostico AS-IS real | **Cerrada** (commit `be854d7`) | PRE-D0 integrada; G0 | `AS_IS.md` y `GAPS.md` verificados | Autorizacion expresa para D0 |
| D1 | Diseno TO-BE | **Cerrada** (commit `ef5f4ae`) | D0 cerrada; G1 | Arquitectura, ADRs, SDD-P0, backlog P0 y estrategia de pruebas | Aprobacion de diseno |
| D2 | Piloto P0.1 documental / corrección | **In Progress** — commit `6c9a87b` no autorizado; implementacion no autorizada | G2 + G3 pendientes de aprobacion | Piloto corregido y decision del propietario sobre publicacion | Decision y autorizacion expresa del propietario |
| D3 | Verificacion | No iniciado | G4 | Evidencia de verificacion | Autorizacion de verificacion |
| D4 | Aceptacion | No iniciado | G5 | Aceptacion formal | Aceptacion del propietario |
| D5 | Release / operacion | No iniciado | G6 + G7 | Release y operacion | Autorizacion de release |

## 3. Puertas SE aplicables

| Puerta | Transicion | Estado AEO |
|---|---|---|
| G0 | DRAFT → DISCOVERY | **Passed** — PRE-D0 integrado en `b364929` |
| G1 | DISCOVERY → PLANNING | **Passed** — D0 cerrada |
| G2 | Requisitos aprobados | **Pendiente de aprobacion del propietario** |
| G3 | Plan aprobado | **Pendiente de aprobacion del propietario** |
| G4 | Implementacion completada | No iniciado |
| G5 | Verificacion completada | No iniciado |
| G6 | Aceptacion | No iniciado |
| G7 | Release autorizado | No iniciado |
| G8 | Operacion | No iniciado |

G2/G3 no se declaran aprobadas: el piloto D2 es documental y su commit no esta autorizado. La aprobacion de requisitos y del plan sigue siendo una decision del propietario.

## 4. Estado de PRE-D0, D0, D1 y D2

### PRE-D0 — cerrada e integrada

- Worktree y rama creados desde la base aprobada.
- `PROJECT.json` MANAGED creado y validado.
- Estructura documental, plantillas y ADR-1001 creados.
- Revision del propietario completada.
- Publicacion: commit `6677723`, PR #127, merge `b364929` y CI obligatorio PASS (`AEO-EVD-0007`).

### D0 — cerrada

- Diagnostico AS-IS y GAPS producidos.
- Auditoria de memoria revalidada: 17 hallazgos contra codigo y pruebas (`AEO-EVD-0004`).
- Cierre en el commit `be854d7`.
- G1 pasado como consecuencia del cierre de D0.

### D1 — cerrada

- 53 archivos `.md` entregados en el commit `ef5f4ae`.
- Entregables: `ARCHITECTURE/TO_BE.md`, `COMPONENTS.md`, `FLOWS.md`, `MEMORY.md`, `ORCHESTRATION.md`, `OBSERVABILITY.md`, `GOVERNANCE.md`, `INTEGRATION.md`, `SDD-P0.md`; `ADR-1002` a `ADR-1005`; `REGISTERS/BACKLOG-P0.md` y `REGISTERS/TEST-STRATEGY.md`.
- Las ADRs D1 siguen en estado `Proposed`: el cierre de D1 no equivale a aprobacion de diseno.
- G2/G3 permanecen pendientes de aprobacion del propietario.

### D2 — In Progress

- Piloto documental P0.1 ejecutado el 2026-12-11 sobre 55 archivos `.md` (snapshot D2 original `6c9a87b`, HEAD de inicio / base de corrección; valores historicos inalterados). Cierre técnico y documentalmente de D2-P0.1 completado tras esta edición: `TASK-0026` `Completed`; `TASK-0024` `Completed`; CORRECTION_REVIEW=PASS; FORMAL_CLOSURE=BLOCKED solo por propietario.
- Snapshot corrección local `34a90b0` (autorizada): 56 archivos `.md`, 122 IDs (118 definidas + 4 externas), 0 sin definicion y 0 ambiguas — no aprueba `6c9a87b` retroactivamente. El conteo vigente se remite al informe `REGISTERS/ID-AUDIT.md` regenerado porque las nuevas tareas/evidencia cambian el conteo. `AEO-EVD-0010` registra la delegacion multiagente y revision independiente de la corrección (coordinación; no aprueba el piloto ni el commit).
- Validacion `python -X utf8 SCRIPTS/se.py validate --project DOCS/initiatives/AEO` PASS, 7.651 ms, 2026-12-11; revisión final: auditor 122 IDs / 118 definidas + 4 externas / 0 sin definición (575 ms); auditor 22/22 (4.927 s revisor; 4.323 s coordinador), `test_doc_links` 5/5 (0.262 s), `se validate` PASS (2.105 ms), `git diff --check` PASS — 2026-12-12. Suite final: 1825 tests, `OK (skipped=2)`, 251.789 s, wrapper 253.394 ms, exit 0. No se declara P0 completo.
- El informe original del piloto afirmo IDs huerfanas; la auditoria reproducible demuestra que no existen IDs sin definicion.
- El piloto no tuvo delegacion real ni revision independiente: `P0.1-12` queda INCUMPLIDO; `P0.1-5`, `P0.1-8` y `P0.1-12` sin reclasificar.
- El commit `6c9a87b` (sesion D2, continuidad e `INDEX.md`) **no esta autorizado ni publicado**. El commit de cierre actual está pendiente (hash en informe final).
- D2 no se reconoce cerrada formalmente; no hay implementacion autorizada. No se declara P0 completo. El próximo incremento (D2-P0.2) está propuesto, no iniciado.

## 5. Regla de salida

**No iniciar D2-P0.2, D3 ni implementacion al terminar el piloto D2.** Se requiere:

1. Decision del propietario sobre el commit `6c9a87b` (autorizar y publicar, corregir o rechazar).
2. Aprobacion de G2/G3 y de las ADRs D1.
3. Autorizacion expresa y separada para el siguiente incremento.

D2 no se considera cerrada hasta que el propietario lo decida y el commit se autorice y publique.
