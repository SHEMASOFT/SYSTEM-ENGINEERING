# GAPS — Brechas entre realidad y objetivo

| Campo | Valor |
|---|---|
| Estado | **Completado (identificación D0)** |
| Fases responsables | D0 (identificación) y D1 (priorización) |
| Ultima actualizacion | 2026-12-10 |
| Clasificacion global | VERIFIED / REPORTED (por brecha) |

## 1. Proposito

Registrar diferencias verificadas entre la situacion existente (AS-IS) y la arquitectura objetivo, con impacto, evidencia y prioridad.

## 2. Brechas confirmadas

| ID | Brecha | Impacto | Evidencia | Clasificacion | Prioridad | Capacidad objetivo afectada |
|---|---|---|---|---|---|---|
| GAP-0001 | `DOCS/README.md` no enlaza AEO; afirma que el árbol público solo contiene referencia, pero AEO está versionado bajo `DOCS/initiatives/AEO/` | Confusión de descubribilidad; documentación desactualizada | `DOCS/README.md` (lectura directa); `DOCS/initiatives/AEO/` (36 archivos versionados) | VERIFIED | Medium | Descubribilidad |
| GAP-0002 | Índice `DOCS/adr/README.md` no incluye `ADR-0033` | Descubribilidad de decisiones arquitectónicas | Preflight D0 (detección documental) | VERIFIED | Low | Gobernanza y aprobación humana |
| GAP-0003 | Markdown-first no es validado por schema ni por `se trace` | No hay trazabilidad automática ni validación de estructura Markdown | `ADR-1001`; `VALIDATION.md` | VERIFIED | Medium | Recuperación contextual y trazabilidad |
| GAP-0004 | Floor de versión MANAGED debe actualizarse en cada bump de `VERSION` | AEO falla validación tras bump de versión si no se actualiza `master_system_version` | `VALIDATION.md`; `PROJECT.json`; `SYSTEM.json` | VERIFIED | Medium | Gobernanza y aprobación humana |
| GAP-0005 | Memoria no versionada con limitaciones conocidas (17 hallazgos `REPORTED`) | Pérdida de contexto si se usa memoria como archivo; decisiones sin respaldo versionado | `AEO-EVD-0004`; `MEMORY_PROTOCOL.md` | REPORTED | High | Memoria de ingeniería |
| GAP-0006 | `--scope` no enruta ni filtra stores de memoria | Ambiguedad en enrutamiento de stores | `cli.py:590` | VERIFIED | Low | Memoria contextual de sesión |
| GAP-0007 | `--supersedes` aceptado pero no crea relación verificada | Posible inconsistencia en cadena de sucesión de memorias | `cli.py:598`; `commands.py:4473` | REPORTED | Medium | Recuperación contextual y trazabilidad |
| GAP-0008 | `--related` no crea relación bidireccional validada | Posible inconsistencia en grafo de memorias relacionadas | `cli.py:596`; `commands.py:4596` | REPORTED | Medium | Recuperación contextual y trazabilidad |
| GAP-0009 | `update`, `link`, `supersede`, `gc` no emiten eventos de ledger propios | Falta de trazabilidad de operaciones de memoria | `commands.py` (cmd_memory) | REPORTED | Medium | Recuperación contextual y trazabilidad |
| GAP-0010 | `gc` puede borrar físicamente y no es operación aprobada para AEO | Riesgo de pérdida de datos si se usa sin control | `engine.py:1743`; `commands.py:4726` | VERIFIED | High | Memoria de ingeniería |
| GAP-0011 | MCP de memoria no resuelve ruta AEO bajo `DOCS/initiatives/` | Incompatibilidad con estructura de proyecto AEO | `memory_server.py:48-94` | VERIFIED | High | Memoria contextual de sesión |
| GAP-0012 | Comandos de memoria inicializan store global aunque operación sea de lectura | Efectos secundarios no intencionados en operaciones de lectura | `commands.py:4444-4447`; `memory_server.py:65-68` | VERIFIED | Medium | Memoria contextual de sesión |
| GAP-0013 | `memory get` no requiere `--project` en el CLI (solo `--memory-id`) | Posible ambigüedad en resolución de registros entre proyectos | `cli.py:648-650` | VERIFIED | Low | Memoria contextual de sesión |
| GAP-0014 | `query.schema.json` no incluye tipos `session` ni `prompt` | Cobertura incompleta de tipos de consulta de memoria | `SCHEMAS/memory/query.schema.json` | VERIFIED | Low | Recuperación contextual y trazabilidad |
| GAP-0015 | `result.schema.json` diferencias respecto a salidas del engine no verificadas | Posible inconsistencia entre esquema y salida real | `SCHEMAS/memory/result.schema.json` | REPORTED | Low | Recuperación contextual y trazabilidad |
| GAP-0016 | Builders de auditoría pueden carecer de integración en flujos actuales | Posible falta de trazabilidad de auditoría | `SCHEMAS/memory/audit.v1.schema.json` | REPORTED | Low | Recuperación contextual y trazabilidad |
| GAP-0017 | `memory_search`/`memory_save` de MCP con limitaciones de parámetros | Posible limita en consultas y guardado de memoria | `memory_server.py` | REPORTED | Low | Memoria contextual de sesión |
| GAP-0018 | Conflictos de `memory add` pueden producir errores en salida humana | Posible mala experiencia de usuario en conflictos | `commands.py:4473-4490` | VERIFIED | Low | Memoria de ingeniería |
| GAP-0019 | Test de lock puede referirse a ruta antigua | Posible prueba obsoleta | `TESTS/test_memory_locking.py` | REPORTED | Low | Memoria de ingeniería |
| GAP-0020 | `ttl_days` no completamente expuesto o actualizado en CLI/engine | Posible inconsistencia en expiración de memorias | `engine.py:379` | REPORTED | Low | Memoria de ingeniería |
| GAP-0021 | Los tags pueden actualizarse durante operaciones por `topic_key` | Posible inconsistencia en agrupación de memorias | `commands.py:4473` | REPORTED | Low | Recuperación contextual y trazabilidad |

## 2.1. Criterio de prioridad

| Nivel | Criterio de asignación |
|---|---|
| `High` | Impacto `High`, o Impacto `Medium` con Probabilidad `High` |
| `Medium` | Impacto `Medium` con Probabilidad `Medium` o `Low` |
| `Low` | Impacto `Low` |

La probabilidad y el impacto se derivan de la evidencia registrada en `AS_IS.md` y del juicio del Coordinador/Architect sobre la consecuencia para AEO si la brecha no se mitiga antes de D1.

## 3. Brechas candidatas (no confirmadas)

| ID | Brecha candidata | Origen | Clasificacion | Nota |
|---|---|---|---|---|
| GAP-C0001 | No hay colecciones JSON (`requirements/`, `tasks/`, `evidence/`, `decisions/`) en AEO | `REQUIREMENTS.md` regla 14 | DESIGN-ONLY | Decisión de diseño PRE-D0, no una brecha real |
| GAP-C0002 | `se trace` no aplica en AEO | `WORKFLOW.md` regla 18 | DESIGN-ONLY | Decisión de diseño PRE-D0 |
| GAP-C0003 | No hay `DOCS/internal/AEO/` creado | `SCOPE.md` exclusión | DESIGN-ONLY | No es necesario sin necesidad concreta |

## 4. Metodo utilizado

1. Verificar cada insumo contra código, tests y registros (F3, F4).
2. Clasificarlo como brecha real, deuda menor o falso positivo (F7).
3. Estimar impacto en AEO (F7).
4. Proponer decisión: aceptar, mitigar, corregir o diferir (F7).
5. Priorizar por riesgo y dependencia (F7).
6. Registrar evidencia y decisión asociada (F7).

## 5. Regla

No convertir automáticamente una limitación conocida en una tarea de implementación. Primero evaluar relevancia, impacto, alternativas y costo.

## 6. Evidencia

- `AS_IS.md` — Diagnóstico AS-IS de D0.
- `AEO-EVD-0004` — Informe de auditoría de memoria original (REPORTED).
- `AEO-EVD-0002` — Validación MANAGED de AEO (VERIFIED).
- `SCRIPTS/se_core/commands.py`, `SCRIPTS/se_core/cli.py`, `SCRIPTS/se_core/memory/engine.py`, `SCRIPTS/se_core/mcp/memory_server.py`.
- `SCHEMAS/memory/query.schema.json`, `SCHEMAS/memory/result.schema.json`.
- `TESTS/test_memory_locking.py`.
- `DOCS/README.md`.
- `VALIDATION.md`, `MEMORY_PROTOCOL.md`, `WORKFLOW.md`.

---

## Brechas de estabilizacion Fase 0 y Fases 1-3 (`GAP-0022`..`GAP-0041`, PR #129)

### Brechas P0 (Fase 0 — estabilizacion critica, PR #129) — estabilizacion critica

| ID | Brecha | Hallazgo AS-IS | Impacto | Decision | Fase |
|---|---|---|---|---|---|
| `GAP-0022` | Sin propagacion de salidas entre nodos | P0-01 | El workflow no encadena agentes; `memory:new:*` nunca corre | **Corregido (Fase 0)** con prueba sin mock (`AEO-EVD-0017`) | Fase 0 |
| `GAP-0023` | `AgentRunner` sin bucle multigiro de herramientas | P0-02 | El agente no razona sobre herramientas ni produce JSON final | **Corregido (Fase 0)**: `max_tool_turns`, fences, herramienta `memory`, schema (`AEO-EVD-0017`) | Fase 0 |
| `GAP-0024` | Proveedores LLM rotos con tools y modelos divididos | P0-03 | Llamadas reales fallan; configuracion de modelo sin efecto | **Corregido (Fase 0)**: proveedores, `cached_tokens` y `sync_runner_llm_config` (`AEO-EVD-0017`, `AEO-EVD-0018`) | Fase 0 |
| `GAP-0025` | `--start-node` y primitivas de workflow sin implementar | P0-04 | Subgrafos crashean; retry/timeout/condiciones son decorativos | **Corregido (Fase 0)**: `--start-node`, ondas, retry/timeout/condiciones, `_next_execution_id`, `project_dir` y `execution.schema.json` (`AEO-EVD-0017`, `AEO-EVD-0018`) | Fase 0 |
| `GAP-0026` | `execute`/`intent`/`plan`/CON-05 incoherentes | P0-05 | Cadenas de tareas falsamente PASS; schema violado | **Corregido (Fase 0)**: refresco en memoria, `--dry-run` sin mutacion, `execute.schema.json`, `observe` y CON-05 (`AEO-EVD-0018`) | Fase 0 |
| `GAP-0027` | Escape de sandbox de escritura | P0-06 | Un agente puede escribir fuera de `project_dir` | **Corregido (Fase 0)**: contencion atomica LF a `project_dir` y `WRITE_DOCS` separado de `IMPLEMENT` (`AEO-EVD-0017`, `AEO-EVD-0018`) | Fase 0 |
| `GAP-0028` | Path traversal/RCE en MCP de skills y Tar Slip en `restore` | P0-07, P0-08 | Borrado o escritura arbitraria; ejecucion de scripts no escaneados | **Corregido (Fase 0)**: contencion estricta en `skill_server.py`, escaneo `scripts/`+`SKILL.json` con severidad `high` y defensa Tar Slip/symlinks en `cmd_restore` (`AEO-EVD-0018`) | Fase 0 |
| `GAP-0029` | Bypasses de ceremonia, autoridad y capacidades | P0-09 | La gobernanza se puede omitir; auto-aprobacion | **Parcial (Fase 0)**: ceremonia fail-closed en ruta `native` y bloqueo `G6=FAIL` en `cmd_release` (`AEO-EVD-0018`); cierre restante de autoridad/capacidades en Fase 1 | Fase 0/1 |

### Brechas P1 (coherencia, memoria, continuidad y adaptadores) — coherencia, memoria, continuidad y adaptadores

| ID | Brecha | Hallazgo AS-IS | Impacto | Decision | Fase |
|---|---|---|---|---|---|
| `GAP-0030` | Triple fuente de verdad de agentes | P1-01 | Contratos contradictorios; permisos inconsistentes | Derivar de `AGENTS/*/agent.json` o retirar `personas/`; anadir `shema-ai-coordinador` a `allOf` | Fase 1 |
| `GAP-0031` | Delegacion nativa y economia de tokens defectuosas | P1-02 | Paralelismo declarado pero no ejecutable; tokens mal contados | Imprimir `edges`/`depends_on`, corregir plantilla y sintaxis, separar entrada/salida, propagar cache | Fase 2 |
| `GAP-0032` | Memoria P3.1 rota en recuperacion e indice | P1-03 | Registros nuevos marcados modificados; FTS5 borra otros proyectos; AEO no resuelve | Excluir `__applied_operations` del fingerprint, arreglar recuperacion, indice por proyecto, `topic_key`, `gc` y rutas externas | Fase 1 |
| `GAP-0033` | Continuidad rota (`handoff`, HAR, `resume`, `context`) | P1-04 | No se puede pausar/reanudar ni transferir contexto | Corregir esquema, `se resume`, HAR `STALE`, multi-gate y SDD/ODD/RDD/RUN | Fase 1 |
| `GAP-0034` | Adaptadores multi-runtime fragmentados | P1-05 | 5 adaptadores no arrancan sin `httpx`; permisos y modelos incorrectos | **Parcial (Fase 0)**: import perezoso de `httpx` corregido (`AEO-EVD-0017`); IR comun y adaptadores pendientes en Fase 3 | Fase 3 |

### Brechas P2 (deuda estructural y doctrinal) — deuda estructural y doctrinal

| ID | Brecha | Hallazgo AS-IS | Impacto | Decision | Fase |
|---|---|---|---|---|---|
| `GAP-0035` | `commands.py` monolitico (8.3k lineas) y auto-invocacion | P2-01 | Mantenimiento y pruebas fragiles | Descomponer en `se_core/services/*` + CLI delgado | Fase 3 |
| `GAP-0036` | `COMMANDS/commands.json` divergente de `cli.py` | P2-02 | Contrato de comandos incompleto | Unificar catalogo y validacion | Fase 3 |
| `GAP-0037` | `STATE_POLICY.md` contradice el sistema implementado | P2-03 | Doctrina obsoleta | Actualizar policy o registrar excepcion | Fase 3 |
| `GAP-0038` | ADRs Markdown fuera del formato canonico | P2-04 | Inconsistencia documental | Migrar o registrar excepcion con ADR | Fase 3 |

### Brechas de continuidad AEO (resueltas en Fase 0)

| ID | Brecha | Impacto | Decision |
|---|---|---|---|
| `GAP-0039` | `STATUS.md`/`TASKS.md`/continuidad desactualizados tras PR #127 | Un agente nuevo cree que PRE-D0 no esta integrado | Corregido en esta sesion |
| `GAP-0040` | `AS_IS.md`/`GAPS.md` marcados "No iniciado" pese a auditoria existente | Perdida de contexto | Corregido en esta sesion |
| `GAP-0041` | Auditoria de memoria (17 hallazgos) sin revalidar | Deuda `REPORTED` | `AEO-TASK-0007` en Fase 1 |

### Orden de resolucion (Fases 0-3)

1. **Fase 0 — Estabilizacion P0:** `GAP-0022`..`GAP-0029`; primero motor/runner/LLM, luego seguridad/gobernanza.
2. **Fase 1 — Coherencia P1:** `GAP-0030`, `GAP-0032`, `GAP-0033`, `GAP-0041`.
3. **Fase 2 — Orquestacion full-stack:** `GAP-0031` y compilador `Plan -> Workflow`.
4. **Fase 3 — AEO/multi-runtime/observabilidad:** `GAP-0034`..`GAP-0038`.

### Criterio de cierre (Fase 0-3)

Una brecha se cierra solo con:

1. Cambio autorizado y registrado.
2. Prueba automatizada que reproduce el fallo antes y pasa despues.
3. Evidencia en `REGISTERS/EVIDENCE.md`.
4. Revision independiente cuando afecte contratos, seguridad o gobernanza.
5. Actualizacion de `AS_IS.md` y de este documento.

## 9. Referencias

- [`AS_IS.md`](AS_IS.md)
- [`TO_BE.md`](TO_BE.md)
- [`ROADMAP.md`](ROADMAP.md)
- [`../REGISTERS/TASKS.md`](../REGISTERS/TASKS.md)
- [`../REGISTERS/EVIDENCE.md`](../REGISTERS/EVIDENCE.md)
