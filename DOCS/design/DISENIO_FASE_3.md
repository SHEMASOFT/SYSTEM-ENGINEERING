# Diseño técnico — P3.1 Fase 3 (integración de primitives de memoria)

**Worktree:** `p3-1-phase2b-locking` (worktree id `6c5ec0`)
**Rama:** `p3-1-phase2b-locking`
**HEAD:** `30b5a8ccb4726a6ee13468ceb1eb65f884ef57fc` (sin cambios)
**Estado:** Diseño únicamente. No se implementa. No se modifica código. Esperando autorización expresa para implementar.

---

## 1. Objetivo y alcance

Integrar las primitives Fase 2B (`ids.py`, `locking.py`, `ledger.py`, `session.py`) en los puntos de escritura de memoria:

1. `engine.add` — `SCRIPTS/se_core/memory/engine.py:MemoryEngine.add`
2. CLI `memory add` — `SCRIPTS/se_core/cli.py` → `commands.cmd_memory` (`SCRIPTS/se_core/commands.py:4434`)
3. MCP `memory_save` — `SCRIPTS/se_core/mcp/memory_server.py:MemoryServer._save` (línea 237)
4. MCP `memory_checkpoint` — `SCRIPTS/se_core/mcp/memory_server.py:MemoryServer._checkpoint` (línea 251)
5. Otros mutadores que comparten el lock: `engine.update`, `engine.supersede`, `engine.link`, `engine.gc` (escritura).

**Alcance de P0 (decisión obligatoria F-15):** P0 implementará exclusivamente el camino de **creación de un registro nuevo (`created`)**:

1. Adquirir un único lock.
2. Comprobar integridad del ledger.
3. Reservar ID.
4. Append de `pending`.
5. Escribir registro validado y atómico.
6. Append de `completed`.
7. Liberar lock.

Los caminos `revised` por `topic_key` y `deduplicated` por `dedupe` quedan **fuera de P0** hasta que tengan un contrato de recuperación completo. No se permite que una solicitud de creación idempotente modifique silenciosamente un registro existente por `topic_key` o `dedupe` en P0. No se presentan `revised` ni `deduplicated` como transacciones protegidas por el nuevo ledger en P0. Se especifica una respuesta o error explícito para los caminos fuera de alcance, preservando los registros existentes. Su integración posterior requiere diseño y pruebas propios (P1 o posterior).

No se migran datos, no se crean stores reales, no se toca código durante este diseño.

---

## 2. Estado actual (lectura, sin modificar)

### engine.py (SCRIPTS/se_core/memory/engine.py)
- `MemoryEngine.add(...)` líneas 180-315: usa `_file_lock` (línea 127, lock file `O_CREAT|O_EXCL` en `project_dir/.memory.lock`) y `_generate_memory_id` (línea 857, escanea `memories/*.json` por el número más alto — **no usa `ids.reserve_memory_id` ni el ledger**).
- `_write_record` (línea 892): valida con schema y escribe atómico con `write_json_atomic`.
- `link` (698), `update` (754), `supersede` (781): escriben registros sin un lock compartido consistente.
- `_iter_records` (980): salta archivos corruptos con `print(..., file=stderr)` (no fail-closed).

### CLI (SCRIPTS/se_core/cli.py)
- `memory add` (línea 582) → `commands.cmd_memory` (línea 4434), que llama a `engine.add`.

### MCP (SCRIPTS/se_core/mcp/memory_server.py)
- `memory_save` (línea 237) y `memory_checkpoint` (línea 251) llaman a `engine.add`.
- `_resolve_store` (línea 48): resuelve store global bajo `MEMORY/` (fuera del worktree).

### Primitives Fase 2B (ya implementadas y verificadas)

**`SCRIPTS/se_core/memory/locking.py`**
- `FileLock`: lock no reentrante, kernel-backed, exclusivo por store. La ruta del lock es `<store_root>/.memory/.memory.lock` (`LOCK_DIRNAME = ".memory"`, `LOCK_FILENAME = ".memory.lock"`).
- **No es reentrante**: adquirir una segunda vez (mismo objeto, otro objeto en el mismo proceso, o otro hilo) lanza `LockReentranceError`.
- Un solo `FileLock` por store y por operación; no se anidan adquisiciones del mismo store.

**`SCRIPTS/se_core/memory/ids.py`**
- `MEMORY_ID_PATTERN = r"^MEM-[0-9]{4}$"`, `MAX_MEMORY_ID = 9999`.
- `reserve_memory_id(store_root, *, existing_ids=(), lock: FileLock) -> str`: requiere el lock **ya adquirido**; nunca adquiere un lock por sí mismo y nunca escribe. Devuelve el próximo id libre (máximo entre ledger y registros existentes + 1). Los ids reservados nunca se reutilizan, incluso si la operación falla: su evento `pending` con `memory_id_reserved` permanece en el ledger y se cuenta.
- `next_memory_id(store_root, *, existing_ids=()) -> str`: sin lock; usar bajo el store lock.
- `ledger_memory_ids(store_root) -> set`: todos los ids reservados o completados en el ledger; falla cerrado con `LedgerCorruptionError`.
- **Asignación de IDs ante registros corruptos (F-12)**: el engine debe proveer `existing_ids` a partir de **todos los nombres de archivo existentes** que coincidan con `MEM-####.json` en el store, incluidos aquellos cuyo contenido sea ilegible o corrupto. No se debe depender exclusivamente de `_iter_records`, porque éste omite registros corruptos. La política es fail-closed ante inconsistencias: nunca se permite reutilizar un ID que ya esté ocupado por un archivo existente o por una reserva persistida en el ledger.

**`SCRIPTS/se_core/memory/ledger.py`**
- Ruta canónica del ledger: `<store_root>/.memory/operations.jsonl` (`ledger_path`).
- `append_event(store_root, event, *, record_provider=None) -> None`: valida, lee el ledger estrictamente, rechaza si está corrupto o incoherente, y sólo entonces append de una línea canonical JSONL. Nunca sobrescribe, nunca simula fsync.
- `build_pending_event(...)` y `build_completed_event(pending, ...)`: eventos `operation.v1` con `state: pending` / `completed`. El `completed` copia los campos de identidad del `pending`; `memory_id` default al `memory_id_reserved` reservado.
- `build_audit_event(..., event="operation_failed", ...)`: evento terminal de fallo.
- `verify_ledger(store_root) -> LedgerView`: parsing estricto + coherencia entre eventos; lanza `LedgerCorruptionError` en primera línea mala, cola truncada o incoherencia.
- `classify_recovery(store_root, record_provider) -> RecoveryReport`: **estrictamente read-only**. Nunca escribe, borra, renombra, trunca ni repara. Puede llamarse sin lock para inspección pura. Devuelve estados por operación (`pending_missing_record`, `completed_missing_record`, `failed`, etc.) y `fail_closed`.

**`SCRIPTS/se_core/memory/session.py`**
- `store_session(store_root) -> MemoryStoreSession`: adquiere el lock en `__enter__` y lo libera en `__exit__`. **No reentrante**.
- `session.reserve_memory_id(existing_ids=...)`: reserva bajo el lock ya adquirido.
- `session.append_event(event, ...)`: append de evento ledger bajo el lock ya adquirido.
- `session.classify_recovery(record_provider)`: clasificación read-only.

---

## 3. Flujo atómico transaccional (F-02, F-22, F-28, F-29)

El contrato de escritura mutante se unifica en una secuencia bajo un **único** `FileLock` del store, adquirido una sola vez por operación (no reentrante) a través de `store_session`. La sesión **es** la única frontera de adquisición del lock; no se crea un `FileLock` externo ni se pasa a la sesión.

### 3.1 Flujo principal P0 (`created`)

```
usuario/agente ──► engine.add / memory_save / memory_checkpoint
                      │
                      ▼
              [1] STORE SESSION  (with store_session(store_root) as session)
                      │
                      ▼
              [2] VERIFY LEDGER   (verificar integridad; LedgerCorruptionError si falla)
                      │
                      ▼
              [3] CHECK IDEMPOTENCY  (consultar ledger por operation_id)
                      ├── operation_id ya completed  → devolver resultado anterior
                      ├── operation_id ya failed     → respetar terminal, no completar
                      └── operation_id ya pending    → aplicar protocolo F-27
                      └── fingerprint/identidad incompatible → conflicto explícito
                      │
                      ▼
              [4] CHECK TOPIC_KEY / DEDUPE  (bajo el mismo lock)
                      ├── topic_key existe       → conflict_topic_key (no reserva ID)
                      └── dedupe coincide        → conflict_dedupe (no reserva ID)
                      │
                      ▼
              [5] RESERVE ID    (session.reserve_memory_id(existing_ids=...); NO escribe)
                      │
                      ▼
              [6] APPEND PENDING  (session.append_event(pending con memory_id_reserved),
                                    materializa la reserva en el ledger)
                      │
                      ▼
              [7] WRITE RECORD    (registro JSON atómico validado por schema)
                      │
                      ▼
              [8] APPEND TERMINAL (session.append_event(completed) u operation_failed)
                      │
                      ▼
              [9] SESSION EXIT    (libera lock automáticamente)
                      │
                      ▼
                      ▼
              respuesta al llamador (memory_id, status, operation_id)
```

### 3.2 Flujo de reanudación `pending_missing_record` (F-28)

```
cliente ──► reenvía operation_id + payload
                │
                ▼
       STORE SESSION (with store_session(store_root) as session)
                │
                ▼
       CHECK ledger por operation_id
                │
                ├── pending_missing_record + fingerprint coincide
                │     └── REUSA memory_id_reserved existente
                │     └── write_record (válido) → append completed
                ├── pending_missing_record + fingerprint NO coincide
                │     └── intervención manual
                ├── completed → devolver resultado previo
                ├── operation_failed → no completar (terminal)
                └── payload inválido/ausente → intervención manual
                │
                ▼
       SESSION EXIT (libera lock)
```

### 3.3 Diagrama del flujo transaccional (Mermaid)

```mermaid
stateDiagram-v2
    [*] --> Solicitud
    Solicitud --> StoreSession: with store_session(store_root) as session
    StoreSession --> VerificarLedger: verify_ledger (fail-closed)
    VerificarLedger --> ChecarIdempotencia: consultar ledger por operation_id

    ChecarIdempotencia --> Completado: operation_id ya completed --> DevolverResultado
    ChecarIdempotencia --> Fallido: operation_id ya failed --> RespetarTerminal
    ChecarIdempotencia --> Pendiente: operation_id ya pending --> ProtocoloF27
    ChecarIdempotencia --> Conflicto: fingerprint/identidad incompatible --> ConflictoExplicito

    ChecarIdempotencia --> ChecarTopicDedupe: topic_key/dedupe bajo lock
    ChecarTopicDedupe --> ConflictoTopic: topic_key existe --> ConflictTopicKey
    ChecarTopicDedupe --> ConflictoDedupe: dedupe coincide --> ConflictDedupe

    ChecarTopicDedupe --> ReservarID: session.reserve_memory_id
    ReservarID --> AppendPending: session.append_event pending (memory_id_reserved)
    AppendPending --> EscribirRegistro: write_record atómico (schema válido)
    EscribirRegistro --> Terminal: session.append_event completed
    EscribirRegistro --> TerminalFallo: session.append_event operation_failed (audit)
    Terminal --> SessionExit: __exit__ libera lock automáticamente
    TerminalFallo --> SessionExit: __exit__ libera lock automáticamente
    SessionExit --> Respuesta: devolver memory_id / status / operation_id

    ReservarID --> ErrorLedger: LedgerCorruptionError (ledger corrupto)
    ErrorLedger --> SessionExit: libera lock sin escribir registro
    SessionExit --> Respuesta: propagar error al llamador

    %% Reanudación pending_missing_record (F-28)
    state "Reanudación pending_missing_record" as Recuperacion
    [*] --> Recuperacion: cliente reenvía operation_id + payload
    Recuperacion --> SesionRecuperacion: with store_session(store_root) as session
    SesionRecuperacion --> CheckLedger: consultar ledger por operation_id
    CheckLedger --> Reanudar: pending_missing_record + fingerprint coincide --> ReusaID + write + completed
    CheckLedger --> Conflicto: fingerprint NO coincide --> IntervencionManual
    CheckLedger --> PayloadInvalido: payload inválido/ausente --> IntervencionManual
    CheckLedger --> Completado: ya completed --> DevolverResultado
    CheckLedger --> Fallido: ya failed --> RespetarTerminal
    Recuperacion --> IntervencionManual: payload inválido/ausente
    Recuperacion --> SessionExit: __exit__ libera lock
```

### Punto exacto de cada operación (flujo principal P0)

| Paso | Operación | Contrato real Fase 2B | Qué hace exactamente |
|---|---|---|---|
| 1 | Store session | `with store_session(store_root) as session:` | Adquiere `FileLock` internamente. Una sola frontera por operación. No se pasa lock externo. |
| 2 | Verificar ledger | `ledger.verify_ledger(store_root)` | Lanza `LedgerCorruptionError` si corrupto/incoherente. Fail-closed. |
| 3 | Checar idempotencia | Consultar ledger por `operation_id` | Ver `completed`/`failed`/`pending`/conflicto. |
| 4 | Checar topic_key/dedupe | Buscar bajo el mismo lock | `conflict_topic_key` / `conflict_dedupe` si hay coincidencia. |
| 5 | Reservar ID | `session.reserve_memory_id(existing_ids=...)` | Requiere lock ya adquirido por la sesión. Lee ledger + registros, devuelve el próximo `MEM-####`. **No escribe nada.** |
| 6 | Append pending | `session.append_event(build_pending_event(..., memory_id_reserved=memory_id, ...))` | Persiste la reserva en el ledger como `pending`. Aquí es donde el id reservado se hace durable. |
| 7 | Escribir registro | `engine._write_record(project_dir, record)` | Escribe `<memory_id>.json` atómicamente, validado por schema. Es responsabilidad del engine. |
| 8 | Append terminal | `session.append_event(build_completed_event(pending))` o `session.append_event(build_audit_event(..., event="operation_failed", ...))` | Confirma (`completed`) o declara fallo terminal (`operation_failed`). `operation_failed` es terminal: no hay `completed` después. |
| 9 | Session exit | `session.__exit__` (automático al salir del `with`) | Libera lock automáticamente. |

**Nota clave sobre F-02/F-22:** `session.reserve_memory_id` (paso 2) y el evento `pending` (paso 3) son dos operaciones distintas pero ordenadas: la reserva calcula el id bajo el lock de la sesión; el evento `pending` lo persiste con `memory_id_reserved`. El id solo se considera reservado una vez que el evento `pending` está appendido. No hay un "evento de reserva" separado ni se duplica la reserva. No se invoca `ids.reserve_memory_id` directamente con un lock externo; se usa `session.reserve_memory_id` bajo la sesión. El flujo P0 utiliza `store_session` como única frontera de lock; no se crea ni pasa un `FileLock` externo a la sesión.

---

## 4. Manejo de errores antes y después de persistir el registro (F-07)

### 4.1 Error ANTES de persistir el registro (pasos 1-6)

- Lock no adquirible (timeout): `LockTimeoutError` → error al llamador, no se genera id, no se toca ledger ni registro.
- `reserve_memory_id` o `append_event(pending)` fallan por `LedgerCorruptionError` (ledger corrupto/truncado/incoherente): se propaga sin capturar, se libera el lock, error al llamador, ningún byte del ledger modificado (verificado por `CorruptLedgerTests`).
- `append_event` falla con `LedgerWriteError`: mantener el lock durante la inspección. Inspeccionar el ledger con el parser estricto (`read_events`/`verify_ledger`) y comprobar si el evento quedó persistido por identidad (`operation_id` + `memory_id_reserved`):

  **Estados de durabilidad tras `LedgerWriteError` (F-17):**
  - `complete=False`: **escritura parcial**. El evento no se aceptó completamente. Puede haber una cola truncada; lecturas posteriores fallan cerrado. El id reservado queda como `pending` o no quedó registrado; no se reutiliza automáticamente.
  - `complete=True` + durabilidad confirmada por la primitive: el evento se escribió completamente y la primitive reporta durabilidad confirmada (flush/fsync exitosos). El evento es durable.
  - `complete=True` + durabilidad incierta: el evento se escribió completamente pero su durabilidad (flush/fsync) es incierta (primitive reporta `durability="unknown"`). El evento es visible pero **no necesariamente durable**.
  - **Nunca declarar éxito solo porque el evento se puede leer**. Una lectura exitosa después de `LedgerWriteError` demuestra visibilidad, no necesariamente durabilidad.
  - **Nunca completar automáticamente una operación si no se puede confirmar el estado durable requerido**.
  - Mantener el lock durante inspección y reconciliación.
  - No truncar ni reparar automáticamente.
  - No reutilizar IDs cuya reserva pudo persistirse.
  - Si el resultado no puede probarse, fallar cerrado y requerir intervención manual.
  - No atribuir garantías de fsync que las primitives existentes no proporcionen.
  - Si el ledger está corrupto o incoherente tras el error, detenerse y fallar de forma cerrada (`LedgerCorruptionError`); no escribir nada nuevo hasta que el propietario repare manualmente.

### 4.2 Error DESPUÉS de persistir el registro (pasos 7-8)

- Registro escrito pero `append_event(completed)` falla: el registro existe en disco pero el ledger tiene un `pending` sin terminal correspondiente. Es una **escritura ambigua**: no se asume que la excepción implica ausencia de persistencia, ni que el registro es válido. Debe reconciliarse bajo lock inspeccionando ledger y registro.
- Validación de schema falla en `_write_record`: no se escribe registro; se anota `operation_failed` en ledger (audit terminal) si se puede probar que no existe registro válido para el id reservado; de lo contrario el resultado es ambiguo y requiere intervención manual.
- `operation_failed` es **terminal**: tras un `operation_failed` no puede haber `completed` ni otro evento terminal para esa operación (coherencia verificada por `verify_ledger`).

### 4.3 Contrato de respuesta

Todo mutador devuelve un envelope con `memory_id`, `status` (`created`/`revised`/`deduplicated`/`failed`), `operation_id` y, en error, `error.code` + `error.message`. Nunca se devuelve éxito parcial silencioso.

---

## 5. Recuperación y máquina de estados (F-04)

### 5.1 Máquina de estados del ledger (Fase 2A.1)

Estados terminales respetados estrictamente:
- `completed`: operación finalizada con éxito.
- `operation_failed` (evento de auditoría): operación finalizada con fallo. Es **terminal**.

Restricciones de coherencia (aplicadas por `verify_ledger` / `classify_recovery`):
- No `completed` después de `operation_failed`.
- No `operation_failed` después de `completed`.
- No eventos terminales duplicados para la misma operación.
- No `pending` duplicado para la misma operación.
- No `completed` sin `pending` previo.

**No se introduce `orphaned` como estado o evento persistente** sin un cambio de contrato autorizado por el propietario.

### 5.2 Clasificación read-only vs reconciliación bajo lock

`classify_recovery` (read-only, `session.py`) **nunca escribe**. Puede llamarse fuera del lock para inspección pura. Devuelve, por operación, estados como:
- `pending_missing_record`: pending sin registro todavía (recuperable: el registro aún puede escribirse).
- `pending_matching_record`: pending con registro que coincide (coherente).
- `completed_missing_record`: completed sin registro (conflicto, fail-closed).
- `failed`: pending terminado por `operation_failed` sin registro (terminal; no se pasa a `completed`).
- `failed_matching_record`: `operation_failed` pero existe un registro coincidente (resultado ambiguo, requiere intervención manual).

### 5.3 Contrato exacto de recuperación de `pending_matching_record` (F-30)

Cuando `classify_recovery` devuelve `pending_matching_record` (existe un `pending` y el registro correspondiente coincide con la operación), la reanudación **no** escribe automáticamente `completed`. El comportamiento conservador en P0 es:

1. Revalidar el registro contra `record.schema.json`.
2. Verificar que el registro corresponde a la operación original: mismo `operation_id`, mismo `memory_id_reserved` y fingerprint coincidente.
3. **No** volver a escribir el registro.
4. **No** reservar otro ID.
5. **No** duplicar `pending`.
6. **No** añadir `completed` automáticamente si no puede demostrarse la durabilidad del registro.
6. Requerir intervención manual si no existe evidencia suficiente para finalizar la operación (p. ej. ausencia de confirmación de durabilidad del registro).

La decisión de añadir `completed` requiere confirmación explícita de durabilidad (ver F-17) o intervención manual. `classify_recovery` sigue siendo exclusivamente read-only; cualquier escritura de `completed` debe ejecutarse dentro de `with store_session(...)`.

### 5.3 Contrato exacto de recuperación de `pending_missing_record` (F-08, F-16)

La reanudación de una operación `pending_missing_record` se rige por estas reglas estrictas:

- **Reanudar únicamente con el mismo `operation_id`**: nunca generar un nuevo `operation_id` ni un nuevo evento `pending` para la misma operación. La identidad de la operación original debe preservarse.
- **Exigir coincidencia exacta del fingerprint**: el payload original debe ser fingerprintado con el contrato v1 y coincidir exactamente con el `fingerprint` del evento `pending`.
- **Exigir disponibilidad y validación del payload original**: el contenido original de la operación debe estar disponible y validarse contra `record.schema.json` antes de reanudar.
- **No generar una nueva reserva ni un nuevo evento pending**: si el id ya está reservado en el ledger, no se reserva de nuevo; se reusa el `memory_id_reserved` del evento `pending` existente.
- **Si no puede demostrarse la identidad de la operación original**: detenerse y requerir intervención manual. No se asume identidad por coincidencia parcial de campos.
- **Diferenciar claramente recuperación de lectura y reconciliación con escritura bajo lock**: `classify_recovery` es read-only y puede llamarse sin lock para inspección. Cualquier paso de reconciliación que escriba (por ejemplo, escribir el registro pendiente o marcar `completed`) debe ejecutarse dentro de `with store_session(...)` para mantener el lock. Este módulo no hace escrituras ni reparaciones automáticas.

### 5.4 Flujo de reanudación explícito (F-28)

La reanudación de `pending_missing_record` se ejecuta bajo `with store_session(store_root) as session:` y sigue este protocolo:

1. Entrar en `with store_session(store_root) as session:`.
2. Consultar ledger por `operation_id`.
3. Si `pending_missing_record` y fingerprint coincide: reusa `memory_id_reserved`, escribe registro validado, appende `completed`.
4. Si `pending_missing_record` y fingerprint NO coincide: intervención manual.
5. Si `completed`: devolver resultado previo.
6. Si `operation_failed`: no completar (terminal).
7. Si payload inválido/ausente: intervención manual.
8. Salir de la sesión (libera lock automáticamente).

**Nunca** crear otro `pending` ni reservar otro ID durante la reanudación. `classify_recovery` continúa siendo exclusivamente read-only. La escritura de reanudación se realiza bajo el lock adquirido por `store_session`.

### 5.5 Comprobaciones de `topic_key` y `dedupe` contra operaciones pendientes (F-31)

El flujo de `topic_key` y `dedupe` (paso [4] del flujo principal P0) debe considerar **todas las operaciones pendientes no terminales**, no solo registros ya finalizados.

Escenario de carrera cubierto:
1. Proceso A reserva un ID y persiste `pending`.
3. Proceso A termina abruptamente antes de escribir el registro.
3. Proceso B llega con otro `operation_id`, pero una clave `topic_key` o un contenido que produciría conflicto con A.
4. B **no** debe poder crear silenciosamente un segundo registro incompatible.
5. La reanudación posterior de A tampoco debe producir duplicados.

Política en P0 (conservadora, verificable):
- En el paso [4] (CHECK TOPIC_KEY / DEDUPE), se consultan **todas** las operaciones en el ledger, incluyendo `pending` sin terminal.
- Si existe un `pending` con el mismo `topic_key` (o contenido coincidente para `dedupe`), se devuelve `conflict_topic_key` o `conflict_dedupe` **inmediatamente**, sin esperar a que la operación original termine.
- El `topic_key` **no** se recupera del fingerprint v1 (está excluido deliberadamente, ver sección 7.4). Debe leerse directamente del evento `pending` en el ledger.
- La reanudación posterior de A (protocolo F-28) reusa el `memory_id_reserved` original y no duplica el registro.

Pruebas requeridas (P0):
- `pending_missing_record` con el mismo `topic_key` y otro `operation_id` → `conflict_topic_key`.
- `pending_missing_record` con el mismo contenido/dedupe y otro `operation_id` → `conflict_dedupe`.
- Reanudación de la operación original sin duplicar el registro.
- Dos procesos concurrentes: el segundo detecta el `pending` de A y devuelve conflicto sin crear duplicados.

#### 5.3.1 Disponibilidad del payload original (F-16, F-23, F-27)

La recuperación de `pending_missing_record` en P0 se realiza **exclusivamente mediante reenvío explícito del cliente**. No se implementa un almacén durable independiente de payloads en P0.

**Protocolo de reanudación por reenvío del cliente (P0):**
1. El cliente conserva y reenvía el mismo `operation_id`.
2. Reenvía el payload original completo.
3. El sistema valida el payload contra `record.schema.json`.
4. Calcula el fingerprint v1.
5. Comprueba coincidencia exacta con el fingerprint del evento `pending`.
6. Reutiliza el `memory_id_reserved` existente.
7. No crea otro evento `pending` ni reserva otro ID.
8. La escritura de reanudación ocurre dentro de `with store_session(...)`.

**Si el payload falta, es inválido o no coincide:**
- La operación se detiene y requiere intervención manual.
- No se genera otro `operation_id`.
- No se genera otro evento `pending`.
- No se reutiliza el ID reservado.

**Capacidad futura (fuera de P0):**
- Una fuente durable independiente (p. ej. store de operaciones pendientes durables, log de escrituras confirmadas) puede añadirse en P1+. En ese caso, la recuperación automática desde esa fuente seguiría las mismas reglas de validación. No se confunde con el reenvío del cliente.

### 5.4 Caso ambiguo: registro encontrado tras un `failed`

Un registro persistido para un id cuya operación terminó en `operation_failed` **no autoriza** una transición a `completed`. El resultado es ambiguo y se resuelve inspeccionando el ledger y el registro, sin alterar eventos terminales ni reparar el ledger automáticamente. La decisión de reintentar, marcar como fallido definitivo o limpiar manualmente corresponde al propietario.

---

## 6. Escrituras ambiguas (F-06 de ajustes adicionales)

Se documentan los escenarios de fallo sin asumir que una excepción implica ausencia de persistencia:

| Momento del fallo | Qué puede haber persistido | Acción correcta |
|---|---|---|
| Tras `append_event(pending)` | Evento `pending` en ledger (id reservado) | No hay registro todavía. El id permanece reservado; no se reutiliza. Reintento debe reconciliar bajo lock. |
| Tras `write_record` (registro escrito) | Registro en disco; ledger aún en `pending` | Ambigüedad: no se sabe si `completed` se escribirá. No se asume éxito ni fracaso. Reconciliar bajo lock. |
| Tras `append_event(completed)` | Registro + `completed` en ledger | Operación coherente y terminada. Éxito. |
| Tras `append_event(operation_failed)` | Registro posible + `operation_failed` terminal | Ambigüedad terminal: no pasar a `completed`. Requiere intervención manual. |

---

## 7. Contrato de idempotencia (F-05, F-14, F-19)

### 7.1 Un solo identificador de operación lógica (F-24)

Se adopta **un único identificador**: `operation_id`. El parámetro `idempotency_key`, cuando el llamador lo provea, se trata como un **alias de `operation_id`** (no como identificador separado). **Esta decisión está cerrada**; no se deja como pregunta abierta al propietario.

**El fingerprint v1 no cubre `operation_id`** (contrato inalterado, ver sección 7.4 / F-14). El fingerprint v1 se construye a partir de los campos en `INCLUDED_FIELDS` de `fingerprint.py` (ver sección 7.4). `operation_id` pertenece exclusivamente a la identidad de la operación en el ledger (`operation.v1`).

**Tres conceptos distintos (F-24):**

1. **`operation_id`**: identifica una operación lógica y debe permanecer estable entre sus reintentos.
2. **Fingerprint v1**: compara el contenido proyectado por los campos canónicos de `INCLUDED_FIELDS`; **no identifica por sí solo una operación**.
3. **Campos de identidad del ledger** (`_OPERATION_IDENTITY_FIELDS`): permiten verificar la coherencia entre `pending`, `completed` y la nueva solicitud.

**Separación de identidad de solicitud y `memory_id_reserved` (F-32):**

Al reintentar con un `operation_id` ya visto, el cliente **no** proporciona `memory_id_reserved`. El servidor lo recupera del `pending` original en el ledger. Se distinguen dos grupos:

- **Campos que el cliente envía (identidad de la solicitud)**: `operation_id`, payload completo, `topic_key` (si aplica), campos derivados del contenido para `dedupe`. El cliente **no** proporciona `memory_id_reserved`.
- **Datos recuperados del ledger (identidad de la operación)**: `memory_id_reserved` (del `pending` original), `project_id`, `tipo_operacion`, `type`, `content_hash`, `fingerprint`, `fingerprint_version` (campos de `_OPERATION_IDENTITY_FIELDS`).

Reglas:
- El servidor **nunca** exige al cliente que proporcione `memory_id_reserved`.
- Al reintentar, el servidor busca la operación por `operation_id`, recupera su `pending` y valida que el `memory_id_reserved` original no esté ocupado por otro registro. Si está libre, se reutiliza exclusivamente para esa operación.
- Si el `memory_id_reserved` está ocupado por otro registro, se trata como conflicto explícito (no se reutiliza automáticamente).

Reglas de idempotencia:
- El `operation_id` de una operación lógica permanece **estable entre reintentos**. **No se genera automáticamente un identificador por llamada** (F-19): el cliente que requiera idempotencia debe generar y conservar un `operation_id` estable por operación lógica y reutilizarlo en todos los reintentos. Si el servidor genera el identificador automáticamente, debe devolverlo al cliente. Si el cliente pierde la respuesta antes de recibirlo, no se puede garantizar que un nuevo intento represente la misma operación. No se afirma recuperación idempotente sin identificador estable.
- Mismo `operation_id` y misma identidad de operación: se devuelve el resultado anterior cuando el estado del ledger lo permite (operación ya `completed`).
- Mismo `operation_id` y fingerprint diferente: **conflicto explícito**; se rechaza la escritura en lugar de sobreescribir silenciosamente.
- Reintento después de `LockTimeoutError`: seguro, porque no hubo adquisición del lock ni mutación.
- Reintento después de una escritura ambigua (registro sin terminal, o terminal fallido): se debe reconciliar bajo lock antes de continuar; no se asume que es repetible.
- Una operación cuya terminal del ledger es `operation_failed` **no se afirma como repetible**: el contrato terminal lo impide.

El fingerprint v1 no se modifica. El `operation_id` forma parte de los campos de identidad (`_OPERATION_IDENTITY_FIELDS`) que `verify_ledger` ya comprueba entre `pending` y `completed`.

### 7.2 Conflicto si se proporcionan `operation_id` e `idempotency_key` distintos (F-33)

Si el llamador proporciona ambos parámetros con valores distintos, se rechaza la solicitud **antes de cualquier mutación** con un error explícito de conflicto (`idempotency_conflict`). El formato exacto de `operation_id` puede permanecer pendiente si no es imprescindible para el contrato P0; no se inventa una decisión atribuida al propietario.

### 7.3 Lo que idempotencia NO garantiza

- No garantiza que un `operation_id` fallido pueda reintentarse hasta obtener `completed`: si la terminal es `operation_failed`, la operación está cerrada.
- No elimina la necesidad de reconciliar escrituras ambiguas bajo lock.

### 7.4 Separación entre fingerprint v1 e identidad de operación (F-10)

El contrato de fingerprint v1 se mantiene inalterado. Se documentan por separado:

- **Campos que forman parte del fingerprint v1**: ver sección 7.5 (listado canónico exacto desde `fingerprint.py`). El fingerprint v1 **no incorpora** `operation_id` ni `idempotency_key`. Incorporar `operation_id` al fingerprint v1 requeriría una decisión explícita del propietario y una nueva versión contractual.
- **Campos que identifican una operación**: `operation_id` (y, opcionalmente, `idempotency_key` como alias de `operation_id`). Estos campos pertenecen al evento de ledger (`operation.v1`), no al fingerprint del registro.
- **Reglas para comprobar que un `operation_id` reutilizado corresponde a la misma operación**: al reintentar con un `operation_id` ya visto, se verifica en el ledger que exista una operación con ese `operation_id` y que sus campos de identidad (`project_id`, `tipo_operacion`, `type`, `memory_id_reserved`, `content_hash`, `fingerprint`, `fingerprint_version`) coincidan con los de la nueva solicitud. Coincidencia de fingerprint **no** implica igualdad de identidad de operación: dos operaciones distintas pueden tener registros con mismo contenido (mismo fingerprint) pero distinto `operation_id`.
- **Conflicto cuando el mismo `operation_id` llega con contenido distinto**: si se reutiliza un `operation_id` pero el fingerprint o los campos de identidad difieren de la operación ya registrada, se rechaza como conflicto explícito (`LedgerConflictError`); no se sobreescribe silenciosamente.
- **Cómo conserva el cliente el mismo identificador al reintentar (F-19)**: el cliente genera un `operation_id` estable por operación lógica y lo reusa en cada reintento hasta obtener un estado terminal (`completed` o `operation_failed`). No genera un identificador nuevo por cada intento. Si el servidor genera el `operation_id`, debe devolverlo; si el cliente pierde la respuesta, no hay garantía de idempotencia.

Igualdad de fingerprint ≠ igualdad de identidad de operación.

### 7.5 Contrato canónico de fingerprint v1 (F-14)

El fingerprint v1 se define en `SCRIPTS/se_core/memory/fingerprint.py` y sus campos son exactamente los de `INCLUDED_FIELDS`:

```
fingerprint_version, tipo_operacion, project_id, type, content_hash,
scope, tags, related_memories, metadata, review_after, state,
confidence, ttl_days, gc_protected, revision_count, duplicate_count,
last_seen_at
```

Campos excluidos deliberadamente (`EXCLUDED_FIELDS`): `author`, `source`, `memory_id`, `schema_version`, `created_at`, `updated_at`, `expires_at`, `supersedes`, `superseded_by`, `topic_key`.

El builder rechaza cualquier clave fuera de `_KNOWN_SOURCE_FIELDS` (unión de INCLUDED y EXCLUDED). `tipo_operacion` solo admite `add` en v1. El fingerprint v1 **no incluye** `operation_id` ni `idempotency_key`. Cualquier incorporación requeriría una decisión explícita del propietario y una nueva versión contractual.

---

## 8. Compatibilidad con topic_key y dedupe (F-06, F-09, F-15)

Se preserva el comportamiento existente; no se inventa nueva precedencia:
- `topic_key` prevalece sobre `--dedupe`.
- El fingerprint v1 no se cambia. No se altera la compatibilidad ya definida entre `operation_id`, `topic_key` y `dedupe`.

### 8.1 Resultados de `engine.add` y alcance de P0 (F-15)

**P0 cubre exclusivamente `created` (creación de un registro nuevo).** Los caminos `revised` por `topic_key` y `deduplicated` por `dedupe` quedan **fuera de P0** hasta que tengan un contrato de recuperación completo.

| Resultado | Condición | ¿Reserva ID nuevo? | Registro en el ledger | En P0 |
|---|---|---|---|---|
| `created` | No existe registro con el `topic_key` ni coincidencia de `dedupe` | Sí | `pending` con `memory_id_reserved` → registro escrito → `completed` (o `operation_failed` si falla). | **SÍ** |
| `revised` (por `topic_key`) | Existe registro activo con el `topic_key` en el proyecto | No (se reusa el `memory_id` existente) | `pending` sin `memory_id_reserved` nuevo (se referencia el `memory_id` existente) → registro revisado en place → `completed`. | **NO** (P1+) |
| `deduplicated` (por `dedupe`) | Existe registro activo con mismo contenido (hash) en mismo proyecto+type | No (se reusa el `memory_id` existente) | `pending` sin `memory_id_reserved` nuevo → `completed` sin escribir registro nuevo; solo se incrementa `duplicate_count` y `last_seen_at` del existente. | **NO** (P1+) |

Reglas adicionales:
- Durante P0, **no se permite** que una solicitud de creación idempotente modifique silenciosamente un registro existente por `topic_key` o `dedupe`. Si se detecta coincidencia, se devuelve un error o estado explícito (p. ej. `conflict_topic_key` / `conflict_dedupe`) en lugar de aplicar el camino `revised` o `deduplicated`.
- Los caminos `revised` y `deduplicated` **no se presentan como transacciones protegidas por el nuevo ledger** en P0.
- Su integración posterior requiere diseño y pruebas propios (P1 o posterior).
- Cuando no se genera un ID nuevo (`revised` / `deduplicated`), `reserve_memory_id` no se invoca; el `memory_id` del registro existente se reusa.
- El evento `pending` siempre lleva el `operation_id` de la operación lógica.
- `topic_key` tiene precedencia sobre `dedupe`: si se provee `topic_key` y coincide un registro, se aplica upsert aunque también hubiera coincidencia de contenido por `dedupe`.
- Operaciones que no generan ID nuevo también deben ser idempotentes: mismo `operation_id` en reintento devuelve el resultado previo sin escribir nada nuevo.

---

## 9. Integración por capas

### Capa 1 — API interna de engine (`SCRIPTS/se_core/memory/engine.py`)
- `MemoryEngine.add`: reescribir para usar `store_session` (única frontera de lock) con el flujo completo P0: verificación ledger → chequeo idempotencia (`operation_id`) → chequeo `topic_key`/`dedupe` → `session.reserve_memory_id` → append `pending` → `_write_record` → append terminal (`completed`/`operation_failed`). Eliminar uso directo de `_file_lock`, `_generate_memory_id` y `ids.reserve_memory_id` directa de esta ruta. El flujo P0 usa `store_session` como única frontera de lock; no se crea `FileLock` externo ni se pasa a la sesión.
- `MemoryEngine.add` (reanudación `pending_missing_record`): reusa `memory_id_reserved` del `pending` existente, escribe registro, appende `completed`, bajo la misma sesión.
- `MemoryEngine.update`, `supersede`, `gc`: envolver escrituras en un único `FileLock` del store objetivo. **Sin adquisiciones anidadas**: si un mutador necesita tocar otro registro del mismo store, lo hace dentro de la misma adquisición; no se llama a `acquire` dos veces sobre el mismo store (evitar `LockReentranceError`).
- `MemoryEngine.link`: **restringido a operaciones dentro del mismo store** en P3.1. Escribe ambos extremos de la relación bajo el único `FileLock` de ese store. El soporte cross-store (varios stores) queda fuera de alcance y requiere un protocolo de recuperación distribuida formalmente definido y probado; no se presenta la adquisición ordenada de dos locks como garantía de atomicidad transaccional entre stores.

### Capa 2 — CLI y contratos de salida (`SCRIPTS/se_core/cli.py` + `commands.py`)
- `commands.cmd_memory` (línea 4434): añadir `--operation-id` (opcional; si se omite, se genera uno estable por llamada lógica) e `--idempotency-key` (alias de `operation_id`); `--expected-revision` se deja fuera de P0 como decisión pendiente (sección 11.4). Imprimir `operation_id` en la respuesta; códigos de salida distintos para `LockTimeoutError`, `LedgerCorruptionError` y error de validación.
- Contrato de salida: texto humano + `--json` con envelope `se.report/1` incluyendo `memory_id`, `status`, `operation_id`.

### Capa 3 — Servidor MCP y respuestas (`SCRIPTS/se_core/mcp/memory_server.py`)
- `memory_save` (línea 237) y `memory_checkpoint` (línea 251): aceptar opcional `operation_id` / `idempotency_key`; devolverlos en el resultado; mapear excepciones a errores JSON-RPC con código distinto por tipo (timeout, corrupción, validación, conflicto de idempotencia).
- `list_tools`: actualizar `inputSchema` de `memory_save` y `memory_checkpoint` con los campos opcionales `operation_id` e `idempotency_key`.

### Capa 4 — Gestión de sesiones y locks (`SCRIPTS/se_core/memory/session.py`, `locking.py`)

**API real verificada (F-20):**
- `store_session(store_root, *, timeout: float = DEFAULT_LOCK_TIMEOUT) -> MemoryStoreSession`: crea una sesión que **adquiere internamente su propio `FileLock`** en `__enter__` y lo libera en `__exit__`. No recibe un lock externo. La sesión **es** la única frontera de adquisición del lock para esa operación.
- `MemoryStoreSession.lock` → `FileLock`: propiedad de solo lectura que expone el lock interno.
- `MemoryStoreSession.acquired` → `bool`: indica si el lock está adquirido.
- `session.reserve_memory_id(*, existing_ids=()) -> str`: requiere lock ya adquirido (lanza `SessionNotLockedError` si no).
- `session.append_event(event, *, record_provider=None) -> None`: append de evento ledger bajo el lock ya adquirido.
- `session.classify_recovery(record_provider) -> RecoveryReport`: clasificación read-only (no requiere lock).

**Reglas de uso:**
- Usar `with store_session(store_root) as session:` como **única frontera** de adquisición del lock. No combinar `FileLock` externo y `store_session` (produciría doble adquisición y `LockReentranceError`).
- No existe variante de `store_session` que acepte un `FileLock` externo pre-adquirido. El flujo propuesto debe usar `store_session` como punto de entrada único.
- `FileLock` directo (`locking.FileLock`, `locking.store_lock`) está disponible para casos que no usen la sesión (p. ej. mutadores que no necesiten reserva de ID ni ledger), pero **nunca** junto con `store_session` sobre el mismo store.
- La sesión **no es reentrante**: abrir una sesión anidada o adquirir otro `FileLock` para el mismo store lanza `LockReentranceError`.

### Capa 5 — Compatibilidad con stores globales y de proyecto
- Store de proyecto: `<project_dir>/` con `memories/` y ledger en `<project_dir>/.memory/operations.jsonl`.
- Store global: `global_store` (`MEMORY/` fuera del worktree, resuelto por `_resolve_store` en `memory_server.py` y `_resolve_global_memory_store` en CLI) — mismo flujo, lock del `global_store`.
- `PROJECT.json`: se lee `project_id`; no se escribe.
- `SE_MEMORY_STORE`: si aplica, se respeta como root del store global.

### Capa 6 — Índices derivados y reconstrucción
- El índice de búsqueda (FTS5 / `MemoryIndex`, ADR-0027) es derivado y descartable. Tras cualquier escritura completada, se marca como posiblemente desactualizado; `refresh_index()` lo reconstruye si es necesario. Nunca bloquea la escritura.

---

## 10. Matriz de archivos y funciones afectadas

| Archivo | Función/elemento | Cambio en Fase 3 |
|---|---|---|
| `SCRIPTS/se_core/memory/engine.py` | `MemoryEngine.add` (180-315) | Reescribir: `store_session` (única frontera de lock) con flujo completo P0: verificación ledger → chequeo idempotencia (`operation_id`) → chequeo `topic_key`/`dedupe` → `session.reserve_memory_id` → append `pending` → `_write_record` → append terminal (`completed`/`operation_failed`). Eliminar uso directo de `_file_lock`, `_generate_memory_id` y `ids.reserve_memory_id` directa de esta ruta. |
| `SCRIPTS/se_core/memory/engine.py` | `MemoryEngine.add` (reanudación `pending_missing_record`) | Reusa `memory_id_reserved` del `pending` existente, escribe registro, appende `completed`, bajo la misma sesión. |
| `SCRIPTS/se_core/memory/engine.py` | `MemoryEngine._generate_memory_id` (857-883) | Dejar de usarse en `add`; mantener para compatibilidad o marcar obsoleto. |
| `SCRIPTS/se_core/memory/engine.py` | `MemoryEngine._file_lock` (127-154) | Reemplazado por `locking.FileLock` en la ruta de escritura. |
| `SCRIPTS/se_core/memory/engine.py` | `MemoryEngine.link` (698), `update` (754), `supersede` (781), `gc` (1146) | Envolver escrituras en un único `FileLock` del store; sin anidación. |
| `SCRIPTS/se_core/memory/ledger.py` | `append_event`, `build_pending_event`, `build_completed_event`, `build_audit_event` | Usados para pending / completed / operation_failed con `operation_id`. Sin cambios. |
| `SCRIPTS/se_core/memory/session.py` | `store_session` / `MemoryStoreSession` | Punto de entrada para mutaciones bajo un único lock y `operation_id`. Sin cambios. |
| `SCRIPTS/se_core/memory/locking.py` | `FileLock` | Sin cambios (no reentrante, ya verificado). |
| `SCRIPTS/se_core/memory/ids.py` | `reserve_memory_id`, `next_memory_id` | Sin cambios (ya verificados). |
| `SCRIPTS/se_core/commands.py` | `cmd_memory` (4434) | Añadir `--operation-id`, `--idempotency-key`; salida con `operation_id`. |
| `SCRIPTS/se_core/cli.py` | parser `memory add` (582) | Registrar los nuevos argumentos. |
| `SCRIPTS/se_core/mcp/memory_server.py` | `MemoryServer._save` (237) | Propagar `operation_id`/`idempotency_key`; mapear errores. |
| `SCRIPTS/se_core/mcp/memory_server.py` | `MemoryServer._checkpoint` (251) | Igual que `_save`; definir checkpoint como operación atómica (ver sección 11.2). |
| `SCRIPTS/se_core/mcp/memory_server.py` | `list_tools` (113) | Actualizar `inputSchema` de `memory_save` y `memory_checkpoint`. |

---

## 11. Ajustes adicionales resueltos documentalmente

### 11.1 Alcance del lock para mutadores (sin anidación)

Cada mutador adquiere **un único `FileLock` del store objetivo** y lo mantiene durante toda su escritura:
- `update`: lock del store del registro objetivo; escribe un registro.
- `link`: escribe dos registros (ambos extremos de la relación) bajo el único `FileLock` del **mismo** store. `link` cross-store queda fuera de alcance en P3.1 (ver sección 9.1, Capa 1).
- `supersede`: escribe dos registros (antiguo y nuevo) bajo el mismo lock para que `supersedes`/`superseded_by` nunca discrepen.
- `gc`: lock del store (o del global) durante el barrido y borrado de registros elegibles.

Regla invariable: ninguna función interna llama a `acquire` sobre un `FileLock` del mismo store ya adquirido (evitar `LockReentranceError`).

### 11.2 MCP checkpoint: operación atómica y supuesto pendiente (F-13)

El checkpoint se modela como **una única operación atómica** (`operation_id` único) que genera exactamente un registro de tipo `checkpoint` con `content` conteniendo `summary`, `pending`, `decisions` y `blockers`.

Comportamiento ante fallos parciales:
- Fallo antes de `append_event(pending)`: sin mutación, reintento seguro.
- Fallo tras registro escrito pero antes de terminal: escritura ambigua; reconciliar bajo lock, no marcar `completed` automáticamente.
- `operation_failed` es terminal: no hay `completed` después.
- No se modela el checkpoint como varias operaciones independientes, porque eso requeriría varios `operation_id` y rompería la atomicidad de la intención del punto de control.

**Supuesto pendiente (F-13) — condición de entrada para la integración MCP:** tratar el checkpoint como operación idempotente solo se mantiene si se verifica, antes de implementar:
- Que la implementación MCP real (`MemoryServer._checkpoint`) coincide con el modelo descrito (una sola operación, un solo registro).
- Que no existen escrituras auxiliares fuera de la transacción del ledger.
- Que el contenido persistido y el resultado devuelto pueden recuperarse de forma coherente.

Si no puede verificarse en esta fase documental, el supuesto queda **pendiente** y es condición de entrada para la integración MCP. No se inventa comportamiento.

### 11.3 Rutas y worktrees (root canónico antes del lock)

Antes de adquirir el `FileLock`, se obtiene el **root canónico** del store:
1. Resolver `project_dir` (explícito o vía `PROJECT.json` / `project_id`).
2. Aplicar `os.path.abspath` + `os.path.normcase` para la comparación de igualdad de stores (registro `_HELD` y `ids._same_store`).
3. **Limitación documentada (F-05 de Fase 2B):** esa normalización **no resuelve symlinks, alias 8.3 ni rutas al mismo directorio**. Dos spellings distintas del mismo directorio pueden crear dos `FileLock` distintos en el registro de proceso, pero ambos abren el mismo archivo de lock, por lo que el SO aún serializa (el segundo espera o agota el timeout en lugar de fallar inmediatamente).
4. El `FileLock` se crea sobre `<store_root>/.memory/.memory.lock` donde `store_root` es el root resuelto.

### 11.4 expected_revision (decisión pendiente, fuera de P0)

No hay suficiente fundamento en el contrato Fase 2B para definir `expected_revision` en el flujo de memoria. Se deja **fuera de P0** como decisión pendiente del propietario:
- Qué recurso se verifica (¿`PROJECT.json`, ¿el ledger, ¿el run file?).
- En qué momento exacto (antes de adquirir el lock, bajo el lock, o ambos).

Si se adopta, sería un sha256 del recurso elegido comparado justo antes de escribir, rechazando la mutación si cambió desde lo que el llamador vio.

### 11.5 Reversibilidad (riesgo real)

No se afirma que revertir código a una versión anterior sea seguro sin más. El riesgo es:
- Una versión antigua que no respeta el nuevo `FileLock` puede escribir concurrentemente con la versión Fase 3, rompiendo la exclusión mutua y generando ids duplicados o registros parciales.
- El ledger de Fase 3 (`.memory/operations.jsonl`) es ignorado por una versión antigua, pero sus registros siguen existiendo; la reversión no borra nada, pero tampoco recupera la consistencia perdida durante la coexistencia.
- Mitigación: no desplegar versiones antiguas y nuevas simultáneamente sobre el mismo store; si es necesario revertir, hacerlo con el store detenido (ningún escritor activo).

---

## 12. Migración y compatibilidad

- **No migrar datos.** Los registros existentes (`<memories>/MEM-####.json`) se dejan tal cual.
- **IDs ya utilizados:** `reserve_memory_id` comienza por el máximo entre ledger y registros existentes. El conjunto de registros existentes considera **todos los archivos `MEM-####.json`** del store, incluso los cuyo contenido sea ilegible o corrupto (no solo los parseables por `_iter_records`), para no reutilizar un ID ya ocupado. Si no hay ledger (proyectos existentes sin Fase 2B), el primer `pending` establece el punto de partida; no se reutilizan ids ya en registros ni en archivos existentes.
- **Stores globales y por proyecto:** mismo flujo para ambos; el global usa `global_store` como root del ledger y del lock.
- **`PROJECT.json`:** se lee `project_id`; no se escribe.
- **`SE_MEMORY_STORE`:** si aplica, se respeta como root del store global.
- **Riesgos de rutas y worktrees:** ver sección 11.3 (alias/symlinks no resueltos; canonicalizar antes del lock).

---

## 13. Matriz de riesgos y mitigaciones

| Riesgo | Impacto | Mitigación |
|---|---|---|
| Ledger corrupto bloquea todas las escrituras | Alto (fallo cerrado intencional) | Propagar `LedgerCorruptionError`; reparación manual del propietario; documento claro. |
| Id reservado pero registro nunca escrito (crash) | Medio (id no reutilizable) | El id permanece en `pending`; no se reutiliza automáticamente; reconciliación manual. |
| Dos paths al mismo proyecto → dos locks | Medio (pérdida de fail-fast, no de exclusión) | Canonicalizar path antes del lock; el SO sigue serializando por el mismo archivo de lock. |
| Índice FTS5 desactualizado tras escritura | Bajo (búsqueda inconsistente) | Índice derivado descartable; `refresh_index` bajo demanda; nunca bloquea escritura. |
| `topic_key` / `dedupe` carrera en P0 | Bajo | `FileLock` serializa; el segundo proceso espera el lock, re-comprueba y devuelve `conflict_topic_key` o `conflict_dedupe` sin modificar el registro. `revised`/`deduplicated` fuera de P0. |
| `LockReentranceError` por anidación | Medio | Un solo lock por operación; funciones internas reciben el lock/sesión, no adquieren. |
| EINTR en POSIX real no probado | Medio | Verificado solo por simulación determinista; pendiente de prueba en kernel POSIX real. |
| Archivos `MEM-####.json` corruptos ignorados al asignar IDs | Medio (reutilización de ID) | Proveer `existing_ids` a partir de todos los nombres de archivo `MEM-####.json`, incluidos corruptos; política fail-closed (F-12). |
| Reversión a versión antigua sin el nuevo lock | Alto (concurrencia no protegida) | No desplegar versiones mixtas sobre el mismo store; reversión con store detenido. |

---

## 14. Plan de implementación por etapas

- **P0 — Core transaccional `created` exclusivamente (bloqueante antes de cualquier integración):** `engine.add` **solo para creación de registro nuevo** con `store_session` (única frontera de lock) + `session.reserve_memory_id` + `session.append_event` (pending) + `_write_record` + `session.append_event` (completed / operation_failed). `revised` por `topic_key` y `deduplicated` por `dedupe` **fuera de P0** (devuelven error/estado explícito en P0). Pruebas P0: reserva bajo lock, ledger corrupto → fallo cerrado, registro atómico, `LedgerWriteError` (partial/complete+durability), recuperación read-only `pending_missing_record` **por reenvío del cliente** (mismo `operation_id`, payload válido, fingerprint coincide), IDs ante archivos corruptos, `store_session` API real, `operation_id` estable por cliente, sin `revised`/`deduplicated`.
- **P1 — Mutadores restantes, CLI y caminos `revised`/`deduplicated`:** `link` (mismo store), `update`, `supersede`, `gc` bajo un único lock sin anidación. CLI `memory add`: `--operation-id`, `--idempotency-key`; salida con `operation_id`. Implementación de `revised` (topic_key) y `deduplicated` (dedupe) con contrato de recuperación completo y pruebas propias.
- **P2 — MCP y checkpoints:** `memory_save` y `memory_checkpoint` propagando `operation_id`/`idempotency_key`; mapeo de errores JSON-RPC; `list_tools` actualizado.
- **P3 — Pruebas multiproceso, regresión y documentación operativa:** contención entre procesos, liberación ante muerte, timeout real; seis suites en Windows y WSL2; `git diff --check`; doctor; runbook de ledger corrupto.

No adelantar optimizaciones P2/P3 que no sean necesarias para la integridad de P0.

---

## 15. Pruebas propuestas (stores temporales aislados, nunca memorias reales)

### 15.1 Pruebas P0 (obligatorias para cerrar P0)

| Tipo | Qué verifica | Prioridad |
|---|---|---|
| Unitaria: `reserve_memory_id` bajo lock | Id único, no reutilizado, fallo cerrado con ledger corrupto | P0 |
| Unitaria: `session.append_event` pending/completed/failed | Ledger append-only, `operation_id` propagado, `operation_failed` terminal | P0 |
| Unitaria: `_write_record` atómico | Registro válido o ninguno; no archivos parciales | P0 |
| Unitaria: lock no reentrante | Segunda adquisición lanza `LockReentranceError` | P0 |
| Unitaria: ruta del ledger `.memory/operations.jsonl` | Uniforme en todo el flujo | P0 |
| Unitaria: `store_session` API real | Adquiere lock en `__enter__`, libera en `__exit__`, no acepta lock externo | P0 |
| Fallos inducidos: ledger corrupto | Fallo cerrado, ningún byte modificado | P0 |
| F-17: `LedgerWriteError` complete=False | Escritura parcial detectada; id no reutilizado; no truncar/reparar | P0 |
| F-17: `LedgerWriteError` complete=True durabilidad confirmada | Evento durable verificado; operación puede completarse | P0 |
| F-17: `LedgerWriteError` complete=True durabilidad incierta | Visibilidad ≠ durabilidad; no declarar éxito automático | P0 |
| F-08/F-16/F-27/F-28: reanudación `pending_missing_record` por reenvío | Reusa `memory_id_reserved` existente; no duplica `pending`; payload válido + fingerprint coincide → reanuda bajo lock | P0 |
| F-08/F-16/F-28: reanudación `pending_missing_record` sin payload | Intervención manual requerida; no nuevo ID ni pending | P0 |
| F-28: reanudación con fingerprint diferente | Conflicto explícito; no reutiliza ID | P0 |
| F-29: `operation_id` ya completed | Devuelve resultado anterior sin crear otra operación | P0 |
| F-29: `operation_id` terminalmente fallido | No permite completar; respeta terminal | P0 |
| F-29: conflicto `topic_key` o `dedupe` | No reserva ID ni escribe `pending` | P0 |
| F-29: dos procesos concurrentes misma clave | Segundo vuelve a comprobar bajo lock y no crea operación incompatible | P0 |
| F-21: reserva de IDs ante archivos MEM-####.json corruptos | existing_ids incluye nombres corruptos; fail-closed; ID no reutilizado | P0 |
| F-15: P0 solo created | `revised`/`deduplicated` devuelven error/estado explícito en P0 | P0 |
| F-19: estabilidad operation_id | Cliente genera y reusa operation_id; servidor lo devuelve; sin ID estable → no idempotencia | P0 |
| F-24: operation_id vs fingerprint vs ledger identity | Mismo operation_id + mismo fingerprint = reintento; mismo operation_id + fingerprint distinto = conflicto; mismo fingerprint + operation_id distinto = ops distintas | P0 |
| F-30: `pending_matching_record` → no auto-completed | Revalida registro, no duplica pending, no reserva ID, intervención manual si no hay durabilidad demostrada | P0 |
| F-31: `topic_key`/`dedupe` bloquean pending existente | Segundo proceso detecta pending con mismo topic_key/contenido → conflict_topic_key/conflict_dedupe | P0 |
| F-31: reanudación original tras conflicto | Operación original reanuda sin duplicar registro | P0 |
| F-31: dos procesos concurrentes pending conflict | Segundo detecta pending y devuelve conflicto sin crear duplicados | P0 |
| F-32: cliente no envía memory_id_reserved | Servidor lo recupera del ledger; no exige al cliente | P0 |
| F-32: memory_id_reserved ocupado por otro registro | Conflicto explícito; no reutiliza automáticamente | P0 |
| F-33: operation_id e idempotency_key distintos | Conflicto explícito antes de cualquier mutación | P0 |
| F-33: idempotency_key como alias (pregunta retirada) | No aparece como decisión pendiente | P0 |
| F-21: reserva de IDs ante archivos MEM-####.json corruptos | existing_ids incluye nombres corruptos; fail-closed; ID no reutilizado | P0 |
| F-15: P0 solo created | `revised`/`deduplicated` devuelven error/estado explícito en P0 | P0 |
| F-19: estabilidad operation_id | Cliente genera y reusa operation_id; servidor lo devuelve; sin ID estable → no idempotencia | P0 |
| F-24: operation_id vs fingerprint vs ledger identity | Mismo operation_id + mismo fingerprint = reintento; mismo operation_id + fingerprint distinto = conflicto; mismo fingerprint + operation_id distinto = ops distintas | P0 |
| Regresión: seis suites Windows/WSL2 | Sin regresión en 6 suites base | P0 |

### 15.2 Pruebas P1+ (fuera de P0)

| Tipo | Qué verifica | Prioridad |
|---|---|---|
| Integración CLI `memory add` | `memory_id`, `status`, `operation_id`; códigos de error por tipo | P1 |
| Integración MCP `memory_save`/`memory_checkpoint` | JSON-RPC con `operation_id`; errores mapeados | P1 |
| Multiproceso contención | Dos procesos, uno espera; timeout sin deadlock | P1 |
| Multiproceso muerte de proceso | Lock liberado por SO; pending sin terminal detectable | P1 |
| F-09: ledger para created / revised / deduplicated | Registro correcto en cada caso, incl. operaciones sin ID nuevo; topic_key prevalece | P1 |
| F-10: fingerprint v1 vs identidad de operación | operation_id no en fingerprint v1; mismo operation_id + contenido distinto → conflicto | P1 |
| F-11: link mismo store | link cross-store no se implementa en P3.1; error fuera de alcance | P1 |
| F-13: checkpoint MCP idempotencia | Supuesto pendiente; verificar implementación MCP real | P2 |
| Regresión CLI/MCP | Seis suites + suites existentes sin regresión | P1 |
| Aislamiento entre proyectos | Lock de proyecto A no bloquea proyecto B | P1 |

---

## 16. Criterios verificables de aceptación

### 16.1 Criterios P0 (obligatorios para cerrar P0)

- Toda escritura del camino P0 `engine.add` → `created` debe ejecutarse dentro de una única sesión `store_session` del store objetivo. La sesión adquiere un único lock y lo libera al salir. No se permiten adquisiciones anidadas del mismo store en ese camino. Los caminos `revised`, `deduplicated`, `update`, `supersede`, `link` y `gc` quedan fuera de los criterios de aceptación de P0.
- `reserve_memory_id` bajo `FileLock` nunca devuelve un id ya presente en **cualquiera de estas fuentes (F-21)**: archivos `MEM-####.json` (incluidos corruptos), eventos `pending` con `memory_id_reserved`, eventos `completed`, reservas que terminaron en `operation_failed`, o cualquier otra reserva persistida reconocida por el contrato del ledger. Ante ledger corrupto o inconsistencia, fallo cerrado.
- Ledger corrupto → `LedgerCorruptionError`, ningún byte del ledger modificado, ningún registro escrito.
- `operation_failed` es terminal: no `completed` después, no evento terminal duplicado.
- Ruta del ledger uniforme: `.memory/operations.jsonl` en diagramas, tablas y texto.
- `operation_id` aparece en `pending` y en `completed` / `operation_failed`, y en la respuesta.
- `idempotency_key` tratado como alias de `operation_id` (una sola opción, justificada); si se proporciona junto con `operation_id` con valor distinto, se rechaza antes de mutar (F-33).
- `git diff --check` limpio; `doctor` 21 PASS / 0 WARN / 0 FAIL; no residuos de stores/cachés en el worktree.
- Seis suites pasan en Windows y en WSL2 (kernel POSIX real).
- `LedgerWriteError` (`complete=False`/`complete=True`) manejado según F-17: inspección bajo lock, distinguir escritura parcial / completa con durabilidad confirmada / durabilidad incierta; nunca declarar éxito solo por visibilidad; nunca reutilizar ID cuya reserva pudo persistirse; nunca truncar/reparar automáticamente.
- `pending_missing_record` recuperable solo con mismo `operation_id`, fingerprint exacto y payload reenviado por el cliente (F-08, F-16, F-27); intervención manual si el cliente no reenvía payload válido.
- **F-28: Reanudación `pending_missing_record` reusa `memory_id_reserved` existente; no duplica `pending`; payload válido + fingerprint coincide → reanuda bajo lock; payload inválido/ausente → intervención manual; fingerprint diferente → conflicto.**
- **F-29: Pre-reserva checks — idempotencia: `operation_id` ya completed → devuelve resultado anterior sin crear otra operación; `operation_id` terminalmente fallido → no permite completar; `pending` existente → protocolo F-27; fingerprint/identidad incompatible → conflicto explícito.**
- **F-29: Pre-reserva checks — topic_key/dedupe — bajo lock: coincidencia → `conflict_topic_key`/`conflict_dedupe`; no reserva ID ni escribe `pending`; no modifica registro existente.**
- **F-29: Concurrencia — dos procesos concurrentes con misma clave: segundo vuelve a comprobar bajo lock y no crea segunda operación incompatible.**
- **F-30: `pending_matching_record` no se auto-completa; revalida registro, no duplica pending, no reserva ID, intervención manual si no hay durabilidad demostrada.**
- **F-31: Comprobaciones topic_key/dedupe consideran pendientes no terminales; pending con mismo topic_key/contenido → conflict_topic_key/conflict_dedupe; reanudación original no duplica.**
- **F-32: Cliente no envía `memory_id_reserved`; servidor lo recupera del ledger; si ocupado por otro registro → conflicto explícito.**
- **F-33: `idempotency_key` como alias (pregunta retirada); si `operation_id` e `idempotency_key` difieren → conflicto explícito antes de mutar.**
- Fingerprint v1 inalterado; `operation_id` no incorporado al fingerprint v1 sin decisión explícita y nueva versión contractual; igualdad de fingerprint ≠ igualdad de identidad de operación (F-10, F-14).
- `operation_id`, fingerprint v1 e identidad del ledger son tres conceptos distintos; mismo operation_id + fingerprint distinto = conflicto; mismo fingerprint + operation_id distinto = ops distintas (F-24).
- `link` restringido a mismo store en P3.1; cross-store fuera de alcance (F-11).
- Asignación de IDs considera todos los archivos `MEM-####.json`, incluidos corruptos; nunca reutiliza ID ocupado (F-12, F-21).
- Checkpoint MCP idempotente marcado como supuesto pendiente y condición de entrada para integración MCP (F-13).
- **P0 cubre exclusivamente `created` (F-15)**. `revised` y `deduplicated` no aparecen como criterios cumplidos por P0.

### 16.2 Criterios P1+ (fuera de P0)

- `topic_key` y `dedupe` registran operaciones en el ledger según los tres resultados de `engine.add`, incluyendo operaciones sin ID nuevo; `topic_key` prevalece sobre `dedupe` (F-09).
- `revised` (por `topic_key`) y `deduplicated` (por `dedupe`) implementados con contrato de recuperación completo y pruebas propias.

---

## 17. Decisiones que realmente requieren al propietario

1. ¿Formato exacto de `operation_id` (UUID4 vs `OP-<ts>-<seq>`) y longitud máxima?
2. ¿`expected_revision`: qué recurso se verifica y en qué momento (fuera de P0)?
3. ¿Quién y cómo se repara un ledger corrupto en producción (herramienta manual, runbook)?
4. ¿Se habilita `memory_save`/`memory_checkpoint` en el runtime MCP por defecto o bajo feature flag?
5. ¿Verificación de EINTR en kernel POSIX real como requisito previo a producción, o la simulación determinista es suficiente?

### Supuestos pendientes de verificación (condición de entrada para la implementación)

- **F-07/F-17**: el tratamiento de `LedgerWriteError` (`complete=False`/`complete=True`, inspección bajo lock, distinguir durabilidad, nunca truncar/reparar) está documentado pero requiere verificación en implementación real antes de producción.
- **F-08/F-16/F-27/F-28**: el contrato de `pending_missing_record` (mismo `operation_id`, fingerprint exacto, payload reenviado por el cliente, reusa `memory_id_reserved`, no nueva reserva, intervención manual si no hay reenvío) está documentado pero requiere implementación y prueba.
- **F-09**: el registro en ledger para `revised` (por `topic_key`) y `deduplicated` (por `dedupe`) está documentado pero requiere implementación y prueba de que las operaciones sin ID nuevo se registran correctamente (P1+).
- **F-10/F-14**: la separación fingerprint v1 / identidad de operación está documentada; requiere confirmar que `operation_id` no se incorpora al fingerprint v1 sin nueva versión contractual.
- **F-11**: `link` restringido a mismo store en P3.1; cross-store requiere diseño independiente de recuperación distribuida.
- **F-12/F-21**: la asignación de IDs considerando **todas las fuentes** (archivos `MEM-####.json` corruptos, pending, completed, failed) requiere implementación en el engine (proveedor de `existing_ids`).
- **F-13**: el checkpoint como operación idempotente es un **supuesto pendiente**; condición de entrada para la integración MCP (ver sección 11.2).
- **F-15**: P0 limitado a `created`; `revised` y `deduplicated` fuera de P0 con error/estado explícito.
- **F-19**: estabilidad de `operation_id` — cliente genera y reusa; servidor devuelve; sin ID estable → no idempotencia.
- **F-23**: reanudación P0 por reenvío del cliente (no almacén durable nuevo).
- **F-24**: tres conceptos distintos — operation_id (identidad de operación), fingerprint v1 (comparación de contenido), campos de identidad del ledger (coherencia); fingerprint no identifica operación.
- **F-28**: reanudación `pending_missing_record` reusa `memory_id_reserved`, no duplica `pending`, bajo `store_session`.
- **F-29**: pre-reserva checks — idempotencia (`operation_id` completed/failed/pending), topic_key/dedupe bajo lock, concurrencia.
- **F-30**: `pending_matching_record` no se auto-completa; intervención manual si no hay durabilidad demostrada.
- **F-31**: comprobaciones `topic_key`/`dedupe` incluyen pendientes no terminales; no duplicados en carrera.
- **F-32**: `memory_id_reserved` recuperado del ledger; cliente no lo envía; conflicto si ocupado por otro registro.
- **F-32/F-33**: `idempotency_key` como alias; conflicto si valores distintos; pregunta retirada de decisiones pendientes.

### Riesgos que siguen abiertos

- Escrituras ambiguas del ledger no resueltas automáticamente; requieren reconciliación manual bajo lock.
- `operation_failed` terminal impide reintentos automáticos de operaciones fallidas.
- IDs reservados sin registro (crash tras `pending`) no se reutilizan automáticamente; requieren intervención.
- Reversión a versión antigua sin el nuevo `FileLock` rompe la exclusión mutua si coexisten versiones sobre el mismo store.
- `link` cross-store no tiene atomicidad transaccional garantizada en P3.1.
- No hay fuente durable estándar para payloads de operaciones pendientes; P0 depende de reenvío del cliente (F-16, F-27).
- Visibilidad tras `LedgerWriteError` no garantiza durabilidad; P0 requiere confirmación explícita (F-17).
- `topic_key` / `dedupe` en P0: segundo proceso devuelve conflicto sin upsert; comportamiento P1 pendiente (F-25).
- `pending_matching_record` no se auto-completa; requiere intervención manual si no hay durabilidad demostrada (F-30).
- Comprobaciones `topic_key`/`dedupe` incluyen pendientes no terminales; riesgo de carrera si se omite (F-31).
- `memory_id_reserved` recuperado del ledger; conflicto si ocupado por otro registro (F-32).
- `operation_id` e `idempotency_key` distintos: conflicto explícito antes de mutar (F-33).
- Reanudación `pending_missing_record` sin payload válido: intervención manual (F-28).
- Pre-reserva checks requieren orden estricto para evitar condiciones de carrera (F-29).

---

## 18. Protecciones respetadas en este diseño

- No se implementa Fase 3 (solo diseño).
- No se modifica `engine.py`, `cli.py`, `commands.py`, `memory_server.py`, `locking.py`, `ids.py`, `ledger.py`, `session.py`, esquemas JSON ni tests.
- No se migran ni alteran memorias reales; no se crean stores reales.
- No se toca `silent-moon` ni otros worktrees.
- No se instalan dependencias.
- No commits, push, merge, reset, clean, rebase ni checkout.
- No se modifica código; no se cambia HEAD ni rama.
- Estado Git verificado antes: HEAD `30b5a8c`, rama `p3-1-phase2b-locking`, 20 entradas, sin stores/cachés. Sin cambios tras esta corrección documental (solo `DISENIO_FASE_3.md` se reescribe).

---

**Entregable actualizado:** `DISENIO_FASE_3.md`. Esperando revisión y autorización expresa del propietario para implementar Fase 3.
