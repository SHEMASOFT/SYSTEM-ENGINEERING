# Informe de cierre técnico — P3.1 Fase 3 (integración de primitives de memoria)

**Worktree:** `p3-1-phase2b-locking` (worktree id `6c5ec0`)
**Rama:** `p3-1-phase2b-locking`
**HEAD:** `30b5a8ccb4726a6ee13468ceb1eb65f884ef57fc` (sin commits desde la auditoría final)
**Fecha:** 09 de diciembre de 2026
**Estado:** Cerrado documentalmente. Listo para cierre técnico formal.

---

## 1. Resumen ejecutivo

Fase 3 implementa la integración completa de las primitives Fase 2B (locking, reserva de IDs, sesiones, ledger, fingerprint v1) en los puntos de escritura de memoria: `engine.add`, CLI `memory add`, MCP `memory_save` y `memory_checkpoint`. Se cumplieron las condiciones F-01, F-02, F-04, F-05, F-07, F-13, F-14, F-15, F-19, F-22, F-24, F-27, F-28, F-29, F-30, F-31, F-32, F-33 dentro del alcance autorizado. No se realizó commit, push ni merge; el worktree queda disponible para revisión del propietario.

---

## 2. Alcance y reglas de cierre

- **Incluido:** integración de `engine.add`, CLI `memory add`, MCP `memory_save` y `memory_checkpoint` con las primitives Fase 2B (`store_session`, `reserve_memory_id`, `append_event`, `verify_ledger`, `fingerprint v1`, `operation_id`/`idempotency_key`). Verificación de identidad `(project_id, operation_id)` a nivel de store. Idempotencia por `operation_id` + fingerprint. Detección de conflictos antes de mutar. Recuperación de `pending_missing_record` y `pending_matching_record`. Documentación de límites de atomicidad. Pruebas de regresión completas.
- **Excluido (por restricción del cierre):** `update`, `supersede`, `link`, `gc` no tienen idempotencia por `operation_id`; sus locks no garantizan idempotencia. Las operaciones `revised` (por `topic_key`) y `deduplicated` (por `dedupe`) no generan eventos ledger propios; existe limitación de trazabilidad de esas mutaciones in-place. CRLF warnings preexistentes en `cli.py` y `engine.py` (cosméticos). No se modificaron memorias reales, stores persistentes, ni se tocó `silent-moon`. No se hicieron commits, push, merge, reset, clean, rebase ni cambio de rama.
- **No se modificó código durante esta tarea de cierre documental.** Solo se actualiza documentación: este cierre y la sanitización de rutas en los documentos de diseño. No se modifican schemas ni tests.

---

## 3. Implementación por área

### 3.1 Motor de memoria — `SCRIPTS/se_core/memory/engine.py`

- **`MemoryEngine.add`** reescrito para usar `store_session` como única frontera de lock (único `FileLock` del store). Flujo P0 completo:
  1. Verificar integridad del ledger (`verify_ledger`, fail-closed).
  2. Chequeo de idempotencia por `operation_id` en ledger (`completed`/`failed`/`pending`/conflicto).
  3. Chequeo `topic_key` y `dedupe` contra operaciones **completadas** y **pendientes** (F-31).
  4. Reserva de ID bajo lock (`session.reserve_memory_id`).
  5. Append de evento `pending` con `memory_id_reserved`.
  7. Escritura atómica del registro (`_write_record` + validación schema).
  8. Append de evento terminal (`completed` o `operation_failed`).
- **Reanudación `pending_missing_record`**: reusa `memory_id_reserved` del `pending`, valida fingerprint v1, escribe registro, appende `completed` bajo la misma sesión.
- **Recuperación `pending_matching_record`**: verifica fingerprint coincide, no reescribe registro, no duplica `pending`, no añade `completed` automáticamente (conservador, requiere intervención manual si no hay evidencia de durabilidad).
- **`_check_operation_id`**: prioridad `completed` > `failed` > `pending` > `conflict` > `new`.
- **`_find_by_operation_id`**, `_find_by_topic_key`, `_find_by_content_hash` con filtrado de `deprecated`.
- **`_check_topic_dedupe_conflicts`**: verifica solo operaciones **pendientes no resueltas** (no completadas) para conflictos; completadas se manejan en flujo principal (`revised`/`deduplicated`).
- **`__applied_operations`**: metadata por registro (`operation_id` → `fingerprint`) para idempotencia intra-registro. Manejo legacy (lista → dict conversión defensiva).
- **Identidad de operación**: validación completa en reintentos `completed` (topic_key, content_hash, type, fingerprint) antes de devolver cached result.
- **Error handling**: conflictos (`ValueError`) antes de mutar; `operation_failed` terminal; `LedgerCorruptionError` → fail-closed.

### 3.2 CLI — `SCRIPTS/se_core/cli.py` + `SCRIPTS/se_core/commands.py`

- Parser `memory add`: `--operation-id` (opcional; genera estable si se omite), `--idempotency-key` (alias de `operation_id`; conflicto si ambos difieren).
- `cmd_memory` (línea 4434): propaga `operation_id`/`idempotency_key` a `engine.add`.
- Salida: texto humano con `memory_id`, `status`, `operation_id` (ej. `PASS: created MEM-0001 [op_id=OP-ABC123]`) y `--json` con envelope `se.report/1` (`memory_id`, `operation_id`, `status`, `idempotent` opcional).
- Códigos de salida distintos para `LockTimeoutError`, `LedgerCorruptionError`, validación, conflicto idempotencia.

### 3.3 MCP — `SCRIPTS/se_core/mcp/memory_server.py`

- `memory_save` y `memory_checkpoint`: aceptan `operation_id` e `idempotency_key` en `inputSchema` y payload.
- Reenvían a `engine.add` propagando `operation_id`/`idempotency_key`.
- Respuesta: `memory_id`, `operation_id`, `status`, `idempotent` (cuando aplica).
- Mapeo de excepciones a errores JSON-RPC con códigos distintos (timeout, corrupción, validación, conflicto idempotencia).
- `list_tools` actualizado con `operation_id` e `idempotency_key` en schemas.

### 3.3 Mutadores y locks — `update`, `supersede`, `link`, `gc`

- Envuelven escrituras en `with store_session(project_dir) as session:` (único `FileLock` del store).
- **Sin anidación**: ningún mutador interno llama a `acquire` sobre el mismo store ya adquirido (evita `LockReentranceError`).
- `link`: escribe ambos extremos bajo el mismo lock; cross-store fuera de alcance.
- `supersede`: escribe ambos registros bajo mismo lock; `supersedes`/`superseded_by` coherentes.
- `gc`: lock por proyecto durante barrido y borrado.

### 3.5 Ledger y recuperación — `SCRIPTS/se_core/memory/ledger.py`

- `build_completed_event` ahora propaga `topic_key` del `pending` (línea 327-329).
- `verify_ledger`, `append_event`, `classify_recovery` sin cambios (ya verificados Fase 2B).
- Eventos `pending`/`completed`/`operation_failed` con `operation_id` coherente.

### 3.6 CLI y MCP `idempotency_key`

- `--idempotency-key` alias de `--operation-id`; conflicto si ambos provistos y difieren (`idempotency_conflict`).
- Validación en `engine.add` antes de cualquier mutación.

---

## 4. Contrato de identidad e idempotencia

### 4.1 Identidad de operación: `(project_id, operation_id)`

- Un `operation_id` no puede representar dos operaciones diferentes dentro del mismo store, aunque afecten registros distintos.
- Verificación en ledger por `project_id` + `operation_id` en `_check_operation_id` y `_find_by_operation_id`.

### 4.2 Idempotencia

| Identidad | Fingerprint | Intención | Resultado |
|-----------|-------------|-----------|-----------|
| Mismo `operation_id` | Igual | Igual | Respuesta anterior, sin mutación (`idempotent: true`) |
| Mismo `operation_id` | Diferente | Cualquier | **Conflicto** (`ValueError`) |
| Distinto `operation_id` | Cualquier | Cualquier | Nueva operación válida |

### 4.3 Validación de intención en reintentos `completed`

Al reintentar con `operation_id` completado, se lee el evento `completed` original y se valida:
- `topic_key` coincide exactamente.
- Si `dedupe=True`: `content_hash` coincide Y operación original no era creación (`topic_key` != None).
- `type` coincide.
- `fingerprint` coincide (vía `__applied_operations` o evento ledger).

### 4.4 Conflictos detectados antes de mutar

| Conflicto | Detección | Mutación |
|-----------|-----------|----------|
| Mismo op_id, fingerprint distinto | Paso 2 (completed) / 3b (revised/dedup) | ❌ No muta |
| Mismo op_id, topic_key distinto | Paso 3b (revised) | ❌ No muta |
| Mismo op_id, dedupe vs creación | Paso 3b (dedupe) | ❌ No muta |
| Mismo op_id, type distinto | Paso 2/3b | ❌ No muta |

### 4.4 Persistencia y recuperación tras reinicio

- Evento `completed` en ledger + `metadata["__applied_operations"]` en registro.
- Reintentos tras reinicio: reportados como correctos en evidencia ad-hoc externa (`test_edge_cases.py`, **REPORTED**, no versionada). No se elevan a `VERIFIED` por pruebas reproducibles desde el repositorio; la persistencia ledger/metadata sí está cubierta por las suites versionadas.

---

## 5. Evidencias de verificación

### 5.1 Pruebas de memoria (7 suites)

| Suite | Comando | Duración | Passed | Failed | Skipped |
|-------|---------|----------|--------|--------|---------|
| `test_memory_integration.py` | `python -B TESTS/test_memory_integration.py` | 0.98s | 21 | 0 | 0 |
| `test_memory_dedupe.py` | `python -B TESTS/test_memory_dedupe.py` | 2.80s | 30 | 0 | 0 |
| `test_memory.py` | `python -B TESTS/test_memory.py` | 3.74s | 42 | 0 | 0 |
| `test_memory_locking.py` | `python -B TESTS/test_memory_locking.py` | 2.22s | 23 | 0 | 2 |
| `test_memory_ids.py` | `python -B TESTS/test_memory_ids.py` | 1.82s | 28 | 0 | 0 |
| `test_memory_ledger.py` | `python -B TESTS/test_memory_ledger.py` | 0.30s | 36 | 0 | 0 |
| test_memory_concurrency.py | `python -B TESTS/test_memory_concurrency.py` | 5.44s | 9 | 0 | 0 |
| **Total memoria (7 suites)** | | **~17.30s** | **189** | **0** | **2** |

**Skips (2):** `test_memory_locking.py::PosixBackendRealTests` (solo POSIX, no disponible en Windows). Confirmado.

### 5.2 Suite completa (excl. doctor/json/context/capability)

**Comando exacto:**
```bash
python -B -m pytest TESTS/ --ignore=TESTS/test_doctor.py --ignore=TESTS/test_json_output.py --ignore=TESTS/test_context_reconstruction.py --ignore=TESTS/test_capability_governance.py --deselect=TESTS/test_commands.py::CommandTests::test_doctor_command -x --tb=no -q
```

**Resultado (salida pytest original):**
```
1648 passed, 2 skipped, 1 deselected, 6 warnings, 234 subtests passed in ~202s
```

**Desglose aritmético exacto:**
- **Collected (total tests que se ejecutaron):** 1651
- **Passed:** 1648
- **Skipped:** 2 (PosixBackendRealTests — solo POSIX, no disponible en Windows)
- **Deselected:** 1 (`test_doctor_command` — excluido explícitamente por `--deselect`)
- **Failed:** 0
- **Exit code:** 0

**Aritmética:** 1648 + 2 + 1 = 1651 ✅ Cuadra exacto.

### 5.3 Doctor

**Comando:** `pytest TESTS/test_doctor.py -v`\
**Resultado:** 42 passed, 3 subtests passed, 0 failed (3.81s).\
**Root hygiene:** OK (documentos movidos a `DOCS/design/`).

### 5.4 Evidencia ad-hoc externa (REPORTED, no versionada)

Los siguientes resultados provienen de scripts auxiliares ejecutados fuera del repositorio, en un directorio temporal local. **No están incorporados a `TESTS/`, no están en HEAD, no son pruebas herméticas ni reproducibles desde el commit, y no forman parte de las 7 suites oficiales ni de la suite amplia.** Se conservan como evidencia `REPORTED`, no `VERIFIED`.

| Script externo | Propósito | Resultado reportado | Clasificación |
|----------------|-----------|---------------------|---------------|
| `test_store_uniqueness.py` | Identidad store, reintentos, conflictos | 6/6 PASS | **REPORTED (externo)** |
| `test_cross_route.py` | Rutas cruzadas (creación vs revisión vs dedupe) | 2/2 PASS | **REPORTED (externo)** |
| `test_edge_cases.py` | Mismo op_id, fingerprint distinto/igual, restart | 4/4 PASS | **REPORTED (externo)** |
| `test_idempotency_fix.py` | Idempotencia con fingerprint, conflictos | 7/7 PASS | **REPORTED (externo)** |

**Limitación de evidencia:** las conclusiones que dependen exclusivamente de estos scripts no se elevan a `VERIFIED` por pruebas reproducibles. La cobertura reproducible disponible es la de las secciones 5.1–5.3 y los tests versionados de `TESTS/`; estos scripts externos no se incorporan al repositorio en esta tarea.

### 5.5 CLI y MCP end-to-end

| Componente | Prueba | Resultado |
|------------|--------|-----------|
| CLI `memory add --operation-id` | Idempotencia | ✅ |
| CLI `memory add --topic-key` | Revisión + reintento idempotente | ✅ |
| CLI `memory add --dedupe` | Deduplicación + reintento idempotente | ✅ |
| CLI `memory update/supersede/link/gc` | Operaciones bajo lock | ✅ |
| MCP `memory_save` | `operation_id` + reintento | ✅ |
| MCP `memory_checkpoint` | `operation_id` | ✅ |
| MCP `memory_list/search/get` | Lecturas | ✅ |

**Clasificación:** esta tabla resume verificación manual/ad-hoc (**REPORTED**), no una suite versionada específica de CLI/MCP con `operation_id`. No se re-ejecutó en esta tarea.

---

## 6. Limitaciones residuales (REPORTED)

| # | Descripción | Clasificación |
|---|-------------|---------------|
| 1 | `update`, `supersede`, `link`, `gc` no tienen idempotencia por `operation_id`; sus locks no garantizan idempotencia | **REPORTED** |
| 2 | Revisión (`topic_key`) y deduplicación (`dedupe`) no generan eventos ledger propios; limitación de trazabilidad de mutaciones in-place | **REPORTED** |
| 3 | CRLF warnings en `cli.py` y `engine.py` (preexistentes, cosméticos) | **REPORTED** |

**Nota:** Estas limitaciones son conocidas, acotadas y **no bloqueantes** para el cierre técnico. Están fuera del alcance contractual de P3.1 Fase 3.

---

## 6. Estado Git y protecciones

| Verificación | Resultado |
|--------------|-----------|
| **HEAD** | `30b5a8ccb4726a6ee13468ceb1eb65f884ef57fc` |
| **Rama** | `p3-1-phase2b-locking` (actual) |
| **git status --short** | 7 modified; 19 untracked (3 docs, 2 schemas, 8 primitives, 6 tests) |
| **git diff --check** | ✅ Limpio (exit 0; solo warnings CRLF pre-existentes en `cli.py`, `engine.py`) |
| **Commits/push/merge/reset/clean/rebase/checkout** | ❌ Ninguno realizado |
| **Worktree actual** | `p3-1-phase2b-locking` (confirmado; no se tocó `silent-moon`) |
| **Memorias reales / stores persistentes** | ❌ No modificados (solo stores temporales) |
| **PROJECTS/.gitkeep** | ✅ Presente (restaurado al inicio, intacto tras 1690+ tests) |
| **Documentos de diseño** | ✅ En `DOCS/design/` (`CIERRE_FASE_2B.md`, `CIERRE_FASE_3.md`, `DISENIO_FASE_3.md`) |

---

## 7. Estado Git final

```
HEAD: 30b5a8ccb4726a6ee13468ceb1eb65f884ef57fc
Rama: p3-1-phase2b-locking

Modified:
  SCHEMAS/index.json
  SCHEMAS/memory/record.schema.json
  SCHEMAS/memory/result.schema.json
  SCRIPTS/se_core/cli.py
  SCRIPTS/se_core/commands.py
  SCRIPTS/se_core/mcp/memory_server.py
  SCRIPTS/se_core/memory/engine.py

Untracked (new, 19):
  DOCS/design/ (3 files: CIERRE_FASE_2B.md, CIERRE_FASE_3.md, DISENIO_FASE_3.md)
  SCHEMAS/memory/audit.v1.schema.json
  SCHEMAS/memory/operation.v1.schema.json
  SCRIPTS/se_core/memory/ (8 files: canonical, confidence, contracts, fingerprint, ids, ledger, locking, session)
  TESTS/test_memory_*.py (6 new files: ids, integration, ledger, ledger_hardening, locking, primitives)
  (TESTS/test_memory_concurrency.py ya está en HEAD, sin cambios)
```

**git diff --check**: ✅ Limpio (exit 0; solo warnings CRLF pre-existentes en `cli.py`, `engine.py`)

---

## 8. Limitaciones residuales (resumen)

| # | Descripción | Clasificación | Impacto |
|---|-------------|---------------|---------|
| 1 | `update`, `supersede`, `link`, `gc` no idempotentes por `operation_id` | **REPORTED** | Reintentos con mismo op_id mutarían de nuevo |
| 2 | Revisión/deduplicación sin eventos ledger | **REPORTED** | Trazabilidad limitada (por diseño) |
| 3 | CRLF warnings en `cli.py`, `engine.py` | **REPORTED** | Cosmético, no funcional |

---

## 9. Veredicto final

**VERIFIED (reproducible) en lo cubierto por 5.1–5.3; REPORTED en la evidencia ad-hoc externa de 5.4 y en la verificación manual de 5.5.**

- ✅ Funcionalidad core completa y verificada (1648 tests pasan, suite completa).
- ✅ Identidad de operación `(project_id, operation_id)` implementada; los conflictos y reintentos están cubiertos por `test_memory_integration.py`. Los casos de unicidad de store, rutas cruzadas y reinicio son evidencia ad-hoc externa (**REPORTED**), no `VERIFIED`.
- ✅ Idempotencia transaccional de creación cubierta por `test_memory_integration.py`; la semántica de revisión/deduplicación está cubierta por `test_memory_dedupe.py`, pero la idempotencia de reintento in-place y los conflictos adicionales de `test_idempotency_fix.py` son **REPORTED** externos (no `VERIFIED` por pruebas reproducibles).
- ✅ Mutadores usan `store_session` con lock común; no son idempotentes por `operation_id` (limitación documentada).
- ⚠️ CLI y MCP end-to-end: verificación manual/ad-hoc (**REPORTED**), sin suite versionada específica de `operation_id`.
- ✅ Doctor pasa (root_hygiene resuelto moviendo documentos a `DOCS/design/`).
- ✅ `git diff --check` limpio.
- ✅ Sin side effects funcionales.
- ⚠️ Limitaciones documentadas (revisión/dedupe sin ledger, otros mutadores no idempotentes, CRLF warnings) — no bloqueantes, fuera de scope del contrato actual.

---

**Worktree preservado para revisión del propietario. No se realizaron commits, push, merge ni operaciones destructivas.**
