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