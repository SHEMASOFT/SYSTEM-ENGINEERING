# AS_IS — Situacion existente

| Campo | Valor |
|---|---|
| Estado | **Completado (diagnostico D0)** |
| Fase responsable | D0 — diagnostico AS-IS |
| Autorizacion | Propietario (autorizacion para iniciar D0) |
| Ultima actualizacion | 2026-12-10 |
| Clasificacion global | VERIFIED / REPORTED (por hallazgo) |

## 1. Proposito

Documentar que existe realmente en SYSTEM-ENGINEERING antes de proponer cambios: codigo, agentes, skills, schemas, gates, memoria, CI, comandos y limitaciones comprobadas.

## 2. Estado del diagnostico

El diagnostico se completo en D0. Cada afirmacion lleva una sola etiqueta epistemica: `VERIFIED`, `REPORTED`, `DESIGN-ONLY` o `BLOCKED`.

## 3. Baseline verificado (contexto, no diagnostico)

| Dato | Valor | Clasificacion |
|---|---|---|
| Repositorio canonico | `<repo-root>` | VERIFIED |
| Rama AEO | `feat/adaptive-engineering-orchestrator-foundation` | VERIFIED |
| HEAD AEO | `c2c78b23a85b758f53a2a6b0bf1bd5f167b829c0` | VERIFIED |
| `origin/main` | `b364929d706a2b4ac287e1a16626adeaeaac3186` | VERIFIED |
| `VERSION` | `0.12.0` | VERIFIED |
| `SYSTEM.json` `master_system_version` | `0.12.0` | VERIFIED |
| `AEO/PROJECT.json` `master_system_version` | `0.12.0` | VERIFIED |
| Worktrees existentes | 10 al momento del preflight D0 | VERIFIED |
| Proyecto AEO | `DOCS/initiatives/AEO/`, `PRJ-AEO`, `DRAFT` | VERIFIED |
| Archivos AEO en HEAD | 36 | VERIFIED |

Este baseline sirve para reproducir el entorno; no sustituye el diagnostico.

## 4. Estructura del repositorio (VERIFIED)

Directorios de nivel raiz:

| Directorio | Clasificacion | Nota |
|---|---|---|
| `.github` | VERIFIED | Configuración de GitHub |
| `.opencode` | VERIFIED | Configuración de OpenCode |
| `.pi` | VERIFIED | (pendiente de documentación) |
| `AGENTS` | VERIFIED | Agentes del sistema |
| `CATALOG` | VERIFIED | Catálogo de recursos |
| `COMMANDS` | VERIFIED | Interfaz de comandos (`COMMANDS/commands.json`) |
| `CORE` | VERIFIED | Núcleo: gates, policies, memoria, sesiones |
| `DOCS` | VERIFIED | Documentación de referencia e iniciativas |
| `DOMAINS` | VERIFIED | Dominios del proyecto |
| `INTEGRATIONS` | VERIFIED | Integraciones (incluye CI) |
| `MASTER SYSTEM` | VERIFIED | Sistema maestro |
| `MIGRATIONS` | VERIFIED | Migraciones |
| `POLICIES` | VERIFIED | Políticas (ceremony, permissions) |
| `PROJECTS` | VERIFIED | Proyectos gestionados |
| `SCHEMAS` | VERIFIED | JSON Schemas (20+ categorías) |
| `SCRIPTS` | VERIFIED | Scripts (incluye `se.py`) |
| `SE-CONSOLE` | VERIFIED | Consola SE |
| `SE-INSTALLER` | VERIFIED | Instalador unificado |
| `SKILLS` | VERIFIED | Skills de agentes |
| `TEMPLATES` | VERIFIED | Plantillas |
| `TESTS` | VERIFIED | Pruebas (incluye `test_memory_*`) |

## 5. Comandos, schemas, gates y policies (VERIFIED)

| Elemento | Ruta | Estado | Clasificacion |
|---|---|---|---|
| Interface de comandos | `COMMANDS/commands.json` | Existe, `CMD-0001` (init) | VERIFIED |
| Schemas | `SCHEMAS/` | 20+ categorías (project, task, requirement, decision, evidence, memory, etc.) | VERIFIED |
| Schemas memoria | `SCHEMAS/memory/` | `query.schema.json`, `result.schema.json`, `record.schema.json`, `operation.v1.schema.json`, `audit.v1.schema.json` | VERIFIED |
| Gates | `CORE/gates/gates.json` | Existe | VERIFIED |
| Policies ceremonia | `CORE/policies/ceremony.json` | Existe | VERIFIED |
| Policies permisos | `CORE/policies/permissions.json` | Existe | VERIFIED |
| Script principal | `SCRIPTS/se.py` | Existe | VERIFIED |
| Comandos memoria | `SCRIPTS/se_core/commands.py` | `cmd_memory` (add, query, get, search, index, link, update, supersede, gc) | VERIFIED |
| CLI | `SCRIPTS/se_core/cli.py` | Parser con `--project`, `--scope`, `--supersedes`, `--related`, `--memory-id` | VERIFIED |
| Motor memoria | `SCRIPTS/se_core/memory/engine.py` | `MemoryEngine`, método `gc()`, campos `gc_protected`, `ttl_days` | VERIFIED |
| Servidor MCP memoria | `SCRIPTS/se_core/mcp/memory_server.py` | `_resolve_store`, inicializa store global | VERIFIED |

## 6. Floor de version (VERIFIED)

| Dato | Valor |
|---|---|
| `VERSION` (archivo) | `0.12.0` |
| `SYSTEM.json` `master_system_version` | `0.12.0` |
| `AEO/PROJECT.json` `master_system_version` | `0.12.0` |
| Consistencia | COINCIDEN — floor de version consistente |

## 7. 17 hallazgos de auditoria de memoria — Revalidacion D0 (clasificacion por hallazgo)

| # | Hallazgo | Clasificacion | Evidencia / Metodo | Notas |
|---|---|---|---|---|
| 1 | `--scope` no enruta ni filtra stores; se guarda e indexa como dato | VERIFIED | `cli.py:590` — existe `--scope` con choices `project/global/architecture`, pero no hay evidencia de enrutamiento o filtrado de stores | El parametro existe como atributo de memoria, no como enrutador de stores |
| 2 | `--supersedes` en `memory add` se acepta pero no crea la relacion | REPORTED | `cli.py:598`, `commands.py:4473` — se pasa a `engine.add()`; no se verificó si `engine.add` crea la relación de supersedes | Parametro aceptado, relacion no verificada |
| 3 | `--related` en `memory add` no crea una relacion bidireccional validada | REPORTED | `cli.py:596`, `commands.py:4596` — se pasa como `related_memories` o `relation`; no se verificó bidireccionalidad validada | Parametro aceptado, bidireccionalidad no verificada |
| 4 | `update`, `link`, `supersede` y `gc` no emiten eventos propios en el ledger actual | REPORTED | `commands.py` — `cmd_memory` implementa add, query, get, link, gc; no hay evidencia de emisión de eventos de ledger para estas operaciones | No se observó emisión de eventos de ledger |
| 5 | `gc` puede borrar físicamente y no es una operación aprobada para AEO | VERIFIED | `engine.py:1743` — `def gc()` con lógica de elegibilidad (`gc_protected`); `commands.py:4726` — comando `memory gc` | Existe función GC con borrado físico condicional |
| 6 | El MCP de memoria no resuelve correctamente la ruta de proyecto AEO bajo `DOCS/initiatives/` | VERIFIED | `memory_server.py:48-94` — `_resolve_store` usa `repo / "MEMORY"` o `Path.home() / ".se" / "memory"`; no hay referencia a `DOCS/initiatives/` | No resuelve la ruta AEO específicamente |
| 7 | Los comandos de memoria pueden inicializar el store global y escribir manifiestos aunque la operación sea de lectura | VERIFIED | `commands.py:4444-4447` — si no hay `--project`, usa store global; `memory_server.py:65-68` — `store.mkdir(parents=True, exist_ok=True)` | Se crean directorios incluso en operaciones de lectura |
| 8 | `memory get` requiere `--project` para resolver el registro | REPORTED | `cli.py:648-650` — `p_mem_get` requiere solo `--memory-id`, NO `--project`; llama `_resolve_memory_project(args)` internamente | El CLI no exige `--project`, solo `--memory-id`; el hallazgo original es impreciso |
| 9 | Los tags pueden actualizarse durante operaciones por `topic_key` | REPORTED | `commands.py:4473` — `topic_key=args.topic_key` se pasa a `engine.add()`; `session.py` no tiene `topic_key` | Existe el parámetro, actualización por topic_key no verificada |
| 10 | La validacion MANAGED exige una estructura y version maestra coherentes | VERIFIED | `F6` — `VERSION=0.12.0`, `SYSTEM.json.master_system_version=0.12.0`, `AEO/PROJECT.json.master_system_version=0.12.0` | Floor de version verificado y consistente |
| 11 | `query.schema.json` tiene posibles diferencias de cobertura (por ejemplo, `session` y `prompt`) | VERIFIED | `SCHEMAS/memory/query.schema.json` — tipos: `decision, architecture, discovery, constraint, capability, verification, checkpoint, relationship`; NO incluye `session` ni `prompt` | Faltan tipos `session` y `prompt` |
| 12 | `result.schema.json` tiene posibles diferencias respecto a las salidas del engine | REPORTED | `SCHEMAS/memory/result.schema.json` — esquema definido; no se comparó directamente con salida de engine.get/query | Necesita comparación directa |
| 13 | Los builders de auditoria pueden carecer de integracion en los flujos actuales | REPORTED | `SCHEMAS/memory/audit.v1.schema.json` existe; no se verificó integración en flujos | No se verificó integración |
| 14 | `memory_search`/`memory_save` de MCP tienen limitaciones de parametros (`tags`, `dedupe`, `related`, `state`, TTL) | REPORTED | `memory_server.py` — parámetros de línea 122-152; no se verificó exhaustivamente | No se verificó exhaustivamente |
| 15 | Conflictos de `memory add` pueden producir errores en salida humana | VERIFIED | `commands.py:4473-4490` — bloque `try/except` que imprime `FAIL: memory add failed: {exc}` | Existe manejo de errores de salida humana |
| 16 | Un test de lock podria referirse a una ruta antigua | REPORTED | `TESTS/test_memory_locking.py` existe; no se verificó ruta de prueba | No se verificó ruta de prueba |
| 17 | `ttl_days` no esta completamente expuesto o actualizado en CLI/engine | REPORTED | `engine.py:379` — campo `ttl_days` existe en estructura; no se verificó exposición en CLI | Existe en estructura, exposición no verificada |

## 8. Inconsistencia DOCS/README.md (TASK-0008, REQ-0010)

`DOCS/README.md` afirma: "That directory is not published: it is gitignored and excluded from every check, so the public tree contains only the reference documentation above." (refiriéndose a `DOCS/internal/`).

AEO está versionado bajo `DOCS/initiatives/AEO/` (36 archivos, incluyendo `PROJECT.json`, registros, gobernanza, sesiones). Esto no es una referencia al árbol público de referencia, sino documentación versionada de iniciativa.

**Clasificacion:** VERIFIED (inconsistencia documentada).
**Estado:** Pendiente de decisión del propietario (enlazar AEO desde DOCS/README.md o mantener excepción documentada).

## 9. Metodo utilizado

1. Inventario de estructura real del repositorio y puntos de entrada (F2).
2. Verificación de comandos, schemas, gates, lifecycle y policies contra código y pruebas (F3).
3. Revalidación de los 17 hallazgos de la auditoría de memoria contra código y pruebas (F4).
4. Revisión de agentes, skills, workflows, adapters y CI (F5).
5. Identificación de capacidades reales, limitaciones, deuda y riesgos (F7).
6. Clasificación de cada hallazgo como `VERIFIED`, `REPORTED`, `DESIGN-ONLY` o `BLOCKED` (F7).

## 10. Fuera de alcance del diagnóstico

- Proponer arquitectura objetivo (D1).
- Implementar cambios.
- Corregir deuda detectada.
- Reabrir P3.1.

## 11. Evidencia

- `AEO-EVD-0004` — Informe de auditoría de memoria original (REPORTED).
- `AEO-EVD-0002` — Validación MANAGED de AEO (VERIFIED).
- `AEO-EVD-0007` — Publicación, merge y CI de PRE-D0 (VERIFIED).
- Comandos Git: `git worktree list`, `git ls-tree`, `git rev-parse`.
- Lectura estática de `SCRIPTS/se_core/`, `SCHEMAS/`, `CORE/`, `COMMANDS/`, `TESTS/`, `DOCS/README.md`.

---

## Actualizacion Fase 0 (PR #129, 2026-12-15 / 2026-12-16)

Sobre el baseline D0 historico anterior (`main@9db4aa5`, `VERSION 0.12.0`), la auditoria operativa de 4 capas (`AEO-EVD-0014`) identifico los bloqueos P0 en motor de orquestacion, `AgentRunner`, proveedores LLM, `se execute`/`observe`/CON-05/`restore` y seguridad MCP/skills (`GAP-0022`..`GAP-0029`).

Todos los bloqueos P0 fueron estabilizados y verificados en **Fase 0** (`AEO-TASK-0030`, `AEO-TASK-0031`, `AEO-EVD-0017`, `AEO-EVD-0018`, `ADR-1006`). Ver [`../SESSIONS/AEO-SES-0002-CONTINUITY.md`](../SESSIONS/AEO-SES-0002-CONTINUITY.md).
