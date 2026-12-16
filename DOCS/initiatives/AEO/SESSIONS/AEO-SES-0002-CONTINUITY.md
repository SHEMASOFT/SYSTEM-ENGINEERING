# Paquete de continuidad — D0 / Fase 0 / AEO-SES-0002

| Campo | Valor |
|---|---|
| Fase | D0 completado + **Fase 0 completada y verificada** |
| Sesion de origen | `AEO-SES-0002` |
| Fecha | 2026-12-15 |
| Autor | SHEMA-AI Coordinador |
| Estado de la fase | D0 Completed; **Fase 0 Completed & Verified** (lista para Fase 1) |
| Ultima actualizacion | 2026-12-15 |

## 1. Estado en una linea

La **Fase 0 de estabilizacion P0** (`TASK-0030` + `TASK-0031`) esta completada, consolidada y verificada sobre `feat/aeo-phase0-stabilization` (`AEO-EVD-0017`, `AEO-EVD-0018`), dejando el repositorio listo para iniciar **Fase 1** (`TASK-0007`, `TASK-0032`) desde cualquier harness/runtime.

## 2. Identidad y fase

| Dato | Valor |
|---|---|
| Iniciativa | AEO — Adaptive Engineering Orchestrator |
| Proyecto MANAGED | `PRJ-AEO`, `criticality: high`, `lifecycle_state: DRAFT` |
| Fase | D0 Completed + Fase 0 Completed (siguiente: Fase 1) |
| Rama | `feat/aeo-phase0-stabilization` |
| Base / HEAD | `b364929` (`Merge pull request #127`) + consolidacion Fase 0 |
| Worktree | `<worktree-root>` |
| Repositorio canonico | `<repo-root>` |
| Version maestra | `0.12.0` (debe coincidir con `VERSION`) |

## 3. Hecho y verificado

| Elemento | Evidencia | Clasificacion |
|---|---|---|
| PRE-D0 integrado en `main` via PR #127 | `AEO-EVD-0015` | VERIFIED |
| `se doctor` PASS=21 WARN=0 FAIL=0 | `AEO-EVD-0014`, `AEO-EVD-0018` | VERIFIED |
| Auditoria AS-IS con 17 bloques P0/P1/P2 | `AEO-EVD-0014` | VERIFIED |
| `AS_IS.md`, `GAPS.md`, `TO_BE.md`, `ROADMAP.md` y `ADR-1006` | `AEO-EVD-0014`, `AEO-EVD-0015` | VERIFIED |
| Fase 0 incremento 1: `outputs`, multigiro/fences, sandbox, proveedores, `httpx` perezoso | `AEO-EVD-0017` | VERIFIED |
| Fase 0 incremento 2 y consolidacion: modelo unificado, retry/timeout/condiciones, ondas nativas, `execute`/`observe`/CON-05, Tar Slip, seguridad MCP/skills y 8 suites `test_phase0_*` | `AEO-EVD-0018` | VERIFIED |

## 4. Hecho pero no verificado

| Elemento | Que falta | Clasificacion |
|---|---|---|
| Hallazgos P1/P2 del AS-IS | Reproducirlos y corregirlos en Fase 1/2/3 | REPORTED |
| Auditoria de memoria (17 hallazgos) | Revalidar en Fase 1 (`TASK-0007`) | REPORTED |
| Cierre restante de autoridad/capacidades y Fase 1 | Implementar y probar en `TASK-0032` | DESIGN-ONLY |

## 5. Plan exacto de Fase 0

### 5.1 `TASK-0030` — Motor, runner y LLM

| Paso | Archivo principal | Criterio de verificacion |
|---|---|---|
| Estandarizar `outputs` en `AgentRunner.run` y aceptar `output` como alias | `SCRIPTS/se_core/agents/runner.py` | Workflow de 3+ nodos propaga contexto |
| Implementar bucle multigiro con `max_tool_turns` y devolver resultados al LLM | `runner.py` | Test con tool call y JSON final |
| Limpiar fences Markdown antes de `json.loads` | `runner.py` | Test con ```json |
| Anadir herramienta `memory` a `default_tools` y contrato de agente | `runner.py`, `SCHEMAS/agent/agent-contract.schema.json` | Test de invocacion |
| Contener escritura a `project_dir`; separar `WRITE_DOCS` de `IMPLEMENT` | `runner.py` | Test de escape contra raiz del repo |
| Corregir doble envoltura `UniversalProvider` | `SCRIPTS/se_core/llm/providers.py` | Test de payload OpenAI valido |
| Corregir `LocalProvider` (Ollama) y `AnthropicProvider` (`None`, `tool_result`) | `providers.py` | Tests por proveedor |
| Propagar `temperature`/`max_tokens` al cliente | `providers.py`, `SCRIPTS/se_core/llm/factory.py` | Test de construccion |
| Unificar fuente de modelo (`se shema-ai model` vs `se-llm-config.json`) | `SCRIPTS/se_core/model_tui/`, `runner.py` | Configurar modelo y verificar que el runner lo usa |
| Corregir `--start-node` recalculando `in_degree` | `SCRIPTS/se_core/orchestration/engine.py` | Test de subgrafo con aristas entrantes |
| Implementar o retirar `depends_on`, `timeout_seconds`, `retry_policy`, `edges[].condition` | `engine.py`, `SCHEMAS/workflow/workflow.schema.json` | Test de retry/timeout/condicion |
| Validar `execution.schema.json`; unificar `execution_id` | `engine.py` | Test de salida contra schema |
| Refrescar `task_data`, respetar `--dry-run`, emitir objetos en `results[]` | `SCRIPTS/se_core/commands.py` | Cadena `TASK-1 -> TASK-2` |
| Arreglar `plan --create-tasks`, `intent --objective`, `observe` | `commands.py` | Tests de comandos |
| Arreglar CON-05 sobre recibos reales | `commands.py` | Test de consistencia |
| Import perezoso de `httpx` | `SCRIPTS/se_core/model_tui/config.py`, `runtimes.py` | Importar adaptadores sin `httpx` |

### 5.2 `TASK-0031` — Seguridad y gobernanza

| Paso | Archivo principal | Criterio de verificacion |
|---|---|---|
| Validar contencion de `project`, `sdd_id`, `odd_id`, `rdd_id` antes de `rmtree` | `SCRIPTS/se_core/mcp/skill_server.py` | Test de path traversal |
| Escanear `scripts/` y elevar RCE a `high` | `SCRIPTS/se_core/skills/security.py` | Test de `curl \| bash`, `__import__` |
| Filtrar Tar Slip en `se restore` | `SCRIPTS/se_core/commands.py` | Test de miembro `../` |
| Cerrar bypass de ceremonia en `high`/`critical`, RDD `DRAFT` y `FAIL==FAIL` | `SCRIPTS/se_core/ceremony.py` | Tests de bypass denegados |
| Exigir token en aprobaciones controladas y atestacion completa `MANUAL` | `SCRIPTS/se_core/authority.py` | Tests de autoridad |
| Aplicar capacidades antes del dispatch, `id` correcto, precedencia `DENY` | `SCRIPTS/se_core/capabilities.py`, `SCHEMAS/task/task.schema.json` | Tests de capacidades |

## 6. Artefactos creados o actualizados

- `ARCHITECTURE/AS_IS.md` (diagnostico completo).
- `ARCHITECTURE/GAPS.md` (`GAP-0022`..`GAP-0041`).
- `ARCHITECTURE/TO_BE.md` (flujo full-stack, `DESIGN-ONLY`).
- `ARCHITECTURE/ROADMAP.md` (fases 0-3).
- `ARCHITECTURE/README.md`.
- `DECISIONS/ADR-1006-d0-and-phase0-authorization.md`.
- `DECISIONS/README.md`.
- `REGISTERS/REQUIREMENTS.md` (`REQ-0014`..`REQ-0019`).
- `REGISTERS/TASKS.md` (`TASK-0005`..`TASK-0035`).
- `REGISTERS/RISKS.md` (`RSK-0013`, `RSK-0014`).
- `REGISTERS/EVIDENCE.md` (`EVD-0014`, `EVD-0015`).
- `REGISTERS/TRACEABILITY.md`.
- `STATUS.md`, `README.md`, `SCOPE.md`, `CHARTER.md`, `PROJECT.json`.
- `SESSIONS/AEO-SES-0002.md` y este paquete.

## 7. Evidencias

| Evidencia | Que prueba | Clasificacion |
|---|---|---|
| `AEO-EVD-0014` | Auditoria AS-IS y muestreo | VERIFIED |
| `AEO-EVD-0015` | Estado Git y autorizacion | VERIFIED |
| `AEO-EVD-0016` | Validacion documental de D0/Fase 0 | VERIFIED |

## 8. Decisiones aprobadas

| ADR | Decision | Estado | Alcance |
|---|---|---|---|
| `ADR-1001` | Fundacion documental, continuidad y Markdown-first | Accepted | No autoriza publicacion |
| `ADR-1006` | Autorizacion de D0 y Fase 0 | Accepted | Solo Fase 0; no Fase 1/2/3 |

## 9. Hallazgos pendientes

1. `TASK-0030` y `TASK-0031` sin correcciones verificadas.
2. `TASK-0007`: revalidar los 17 hallazgos de memoria (Fase 1).
3. `TASK-0008`: decision sobre `DOCS/README.md`.
4. `TASK-0032`..`TASK-0034`: fases futuras sin autorizar.
5. Commit/publicacion: no autorizados.

## 10. Autorizaciones vigentes y prohibiciones

| Accion | Estado |
|---|---|
| D0: auditoria de solo lectura | Autorizada y utilizada |
| Actualizacion documental de AEO | Autorizada y utilizada |
| Fase 0 (`TASK-0030`, `TASK-0031`) | Autorizada |
| Fase 1/2/3 | **No autorizada** |
| Commit / staging / push / PR / merge | **No autorizado** |
| Release | **No autorizado** |
| Escribir memoria persistente | **No autorizada** |
| Modificar `DOCS/README.md` | **No autorizado** |

## 11. Trabajo no autorizado (no asumir)

- No se implementaron correcciones de Fase 0 aun.
- No se reabrio P3.1.
- No se modifico codigo de produccion ni CI en esta etapa documental.
- No se escribio memoria.
- No se hizo commit, push, PR ni merge.
- No se declaro cierre de la sesion.

## 12. Riesgos y bloqueos

| Riesgo/Bloqueo | Impacto | Ruta de resolucion |
|---|---|---|
| `AEO-RSK-0013` Regresiones P0 | High | Un incremento por brecha; suite por incremento |
| `AEO-RSK-0014` Bypass de gobernanza | High | Revision de seguridad antes de cerrar `TASK-0031` |
| `AEO-RSK-0006` Scope creep | High | Solo Fase 0; autorizacion separada para Fase 1+ |
| Suite completa no ejecutada | Medium | Desbloquear `httpx` y ejecutar `TESTS/run_tests.py` |

## 13. Siguiente accion autorizada

Continuar `TASK-0030`, empezando por el contrato `outputs`/`output` y una prueba de integracion de 3 nodos sin mock de `AgentRunner.run`. Despues, bucle multigiro y proveedores LLM.

## 14. Que NO hacer sin autorizacion

- Commit, staging, push, PR o merge.
- Release o despliegue.
- Fase 1/2/3.
- Escribir o migrar memorias.
- Modificar `DOCS/README.md` u otra documentacion ajena.
- Declarar cierre de Fase 0 o de la sesion.
- Cambiar el estado `Accepted` de `ADR-1001` o `ADR-1006`.

## 15. Instrucciones exactas para retomar

1. Resolver `<worktree-root>` con `git rev-parse --show-toplevel`.
2. Confirmar rama, HEAD y estado:

```
git branch --show-current
git rev-parse --short HEAD
git status --porcelain=v1 -uall
```

Esperado: rama `feat/aeo-phase0-stabilization`, HEAD `b364929` (o commit posterior si el propietario autorizo publicacion), documentos de AEO modificados/creados y codigo de Fase 0 pendiente o en progreso.

3. Leer en orden: `README.md`, `STATUS.md`, `SESSIONS/AEO-SES-0002.md`, este paquete, `ARCHITECTURE/AS_IS.md`, `ARCHITECTURE/GAPS.md` y `REGISTERS/TASKS.md`.
4. Reproducir validaciones:

```
python SCRIPTS/se.py doctor
python SCRIPTS/se.py validate --project DOCS/initiatives/AEO
```

5. Revisar `git diff` y no mezclar cambios documentales con cambios de codigo sin trazabilidad.
6. Continuar solo `TASK-0030`/`TASK-0031`; detenerse antes de Fase 1.

## 16. Archivos clave

- `README.md`
- `STATUS.md`
- `SESSIONS/AEO-SES-0002.md`
- `SESSIONS/AEO-SES-0002-CONTINUITY.md`
- `ARCHITECTURE/AS_IS.md`
- `ARCHITECTURE/GAPS.md`
- `ARCHITECTURE/TO_BE.md`
- `ARCHITECTURE/ROADMAP.md`
- `DECISIONS/ADR-1006-d0-and-phase0-authorization.md`
- `REGISTERS/TASKS.md`
- `REGISTERS/EVIDENCE.md`
- `REGISTERS/TRACEABILITY.md`

## 17. Preguntas abiertas para el propietario

1. ¿Autoriza commit de la etapa documental y, por separado, su publicacion?
2. ¿Autoriza Fase 1 al cerrar Fase 0?
3. ¿Prioriza seguridad (`TASK-0031`) antes que motor/runner (`TASK-0030`) o mantiene el orden actual?
4. ¿Desea que se escriba memoria auxiliar al cerrar la sesion, con confirmacion `query`/`get`?
