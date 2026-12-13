# AEO — Inventario reproducible de identificadores

| Campo | Valor |
|---|---|
| Esquema | `aeo.id-audit/1` |
| Fuente auditada | `WORKTREE` |
| Generador | `SCRIPTS/aeo_id_audit.py` |
| Archivos escaneados | 58 |
| Excluidos | `REGISTERS/ID-AUDIT.md` (artefacto generado, evita autorreferencia) |

Documento generado. No editar a mano: regenerar con `python -X utf8 SCRIPTS/aeo_id_audit.py --root DOCS/initiatives/AEO --report REGISTERS/ID-AUDIT.md --compare-ref ef5f4ae`.

## 1. Reconciliación de métricas históricas

Las cifras del piloto D2 mezclaban unidades y snapshots. Esta tabla las reproduce con el mismo regex estrecho (`(REQ|TASK|RSK|EVD|ADR|SES)-\d+`) y la misma heurística de "definición solo en encabezado".
Cada columna se etiqueta con el snapshot que representa; nunca se confunde el corpus de la ejecución actual con un commit histórico.

| Métrica | Corpus vigente (`WORKTREE`) | Comparación (`ef5f4ae`) | Unidad |
|---|---:|---:|---|
| `files_scanned` | 58 | 53 | archivos `.md` |
| `textual_occurrences` | 1332 | 919 | ocurrencias textuales |
| `unique_ids` | 74 | 63 | IDs únicas |
| `id_file_pairs` | 482 | 355 | pares ID+archivo |
| `heading_only_definitions` | 0 | 0 | definiciones solo por encabezado |
| `heuristic_false_positives` | 17 | 17 | sitios descartados por la heurística |
| `heuristic_unresolved` | 465 | 338 | pares ID+archivo no descartados por la heurística |

**Lectura exacta de las cifras del piloto (snapshots históricos):**

El auditor de la ejecución vigente escanea el árbol de trabajo (`WORKTREE`) y puede incluir documentos corregidos o añadidos tras el commit D2 original; por eso sus cifras (sección 1, tabla y sección 3) no coinciden necesariamente con los snapshots históricos que se citan a continuación. No hardcodear el conteo vigente: usar la tabla y la sección 3 del informe generado.

- `919/355/53` = ocurrencias del regex estrecho, pares ID+archivo y archivos `.md` en el árbol D1 `ef5f4ae`.
- `927/360/55` = las mismas cifras en el commit D2 ORIGINAL `6c9a87b` (`919 + 8` ocurrencias y `355 + 5` pares por los dos documentos de sesión D2).
Reproducir el snapshot original con: `python -X utf8 SCRIPTS/aeo_id_audit.py --root DOCS/initiatives/AEO --ref 6c9a87b`.

- `63` = IDs únicas que captura el regex estrecho en esos snapshots; no incluye `GAP`, `EXP`, `RES`, `P0-T`, `CMD`, `MEM` ni IDs con segmento de fase (`SES-D2-0001`, `RSK-D1-0001`).
- `343 = 360 - 17` (commit D2 `6c9a87b`) y `338 = 355 - 17` (D1 `ef5f4ae`): pares que quedan tras descartar los 17 sitios que la heurística histórica marcó como falsos positivos, no un número de huérfanas reales.
- `17` = sitios que la heurística descartó; los 17 son definiciones o referencias reales (ver sección 4). Huérfanas reales: **0**.
- `53` vs `55` = archivos en D1 `ef5f4ae` vs commit D2 original `6c9a87b`; los dos adicionales son `SESSIONS/AEO-SES-D2-0001.md` y `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md`.

La afirmación "280 IDs huérfanas" no es reproducible con ninguna de las dos unidades: el auditor no encuentra IDs sin definición. El error del piloto fue buscar definiciones solo en encabezados `## ID —`, ignorando el prefijo `AEO-`, las tablas de registro y el campo `ID canonico`.

## 2. Contrato del auditor

| Concepto | Regla |
|---|---|
| Definición canónica | Encabezado `## AEO-<FAM>-#### — Título`; campo `\| ID canonico \|`; o fila de tabla de registro (`GAPS`, `EXPERIMENTS`, `RESEARCH/INDEX`, `BACKLOG-P0`) |
| Definición de índice | Fila de tabla resumen en `REQUIREMENTS`, `TASKS`, `RISKS`, `EVIDENCE`, `DECISIONS/README`, `SESSIONS/INDEX` |
| Referencia | Cualquier aparición que no sea la definición de esa misma línea |
| Ocurrencia textual | Definiciones + referencias; excluye bloques de código (se cuentan aparte) |
| Par ID+archivo | Combinación única de ID y archivo, sin importar cuántas veces aparezca |
| Alias | `AEO-` es prefijo de navegación; `AEO-DEC-0001` es alias de `ADR-1001`; `D1-RSK-####` es alias de `RSK-D1-####` |
| Externo | `ADR-0001`, `ADR-0033`, `CMD-0001`, `MEM-0001` se definen fuera de `DOCS/initiatives/AEO` |

## 3. Resumen

| Métrica | Valor |
|---|---:|
| `files_scanned` | 58 |
| `unique_ids` | 129 |
| `total_textual_occurrences` | 1663 |
| `definition_occurrences` | 241 |
| `reference_occurrences` | 1422 |
| `code_block_occurrences` | 14 |
| `id_file_pairs` | 598 |
| `unique_reference_pairs` | 543 |
| `defined_ids` | 125 |
| `index_only_ids` | 0 |
| `external_ids` | 4 |
| `unresolved_ids` | 0 |
| `ambiguous_ids` | 0 |

### Familias

| Familia | IDs únicas |
|---|---:|
| `ADR` | 7 |
| `CMD` | 1 |
| `EVD` | 13 |
| `EXP` | 3 |
| `GAP` | 21 |
| `MEM` | 1 |
| `P0-T` | 14 |
| `REQ` | 13 |
| `RES` | 5 |
| `RSK` | 18 |
| `SES` | 5 |
| `TASK` | 28 |

### Estados

| Estado | IDs |
|---|---:|
| `DEFINED` | 125 |
| `EXTERNAL` | 4 |

## 4. Clasificación de los 17 sitios del heurístico histórico

Ninguno es una ID huérfana. Son definiciones canónicas, extremos de rangos o referencias múltiples en una misma línea.

| # | ID | Archivo:línea | Clasificación | Texto |
|---:|---|---|---|---|
| 1 | `ADR-0033` | `STATUS.md:153` | REFERENCIA EXTERNA | - `DOCS/adr/README.md` no incluye `ADR-0033`. |
| 2 | `ADR-1001` | `REGISTERS/EVIDENCE.md:70` | REFERENCIA | 9. `ADR-1001` libre; sin `REQ/TASK/EVD` bajo `DOCS`. |
| 3 | `EVD-0007` | `ARCHITECTURE/ROADMAP.md:59` | REFERENCIA | - Publicacion: commit `6677723`, PR #127, merge `b364929` y CI obligatorio PASS (`AEO-EVD-0007`). |
| 4 | `REQ-0001` | `DECISIONS/ADR-1001-documentation-continuity-foundation.md:133` | REFERENCIA (extremo de rango) | - Requisitos: `AEO-REQ-0001`..`AEO-REQ-0010`. |
| 5 | `REQ-0003` | `REGISTERS/REQUIREMENTS.md:64` | DEFINICION (encabezado) | ## AEO-REQ-0003 — Trazabilidad completa y honesta |
| 6 | `REQ-0004` | `REGISTERS/REQUIREMENTS.md:86` | DEFINICION (encabezado) | ## AEO-REQ-0004 — Memoria auxiliar subordinada |
| 7 | `REQ-0006` | `REGISTERS/REQUIREMENTS.md:130` | DEFINICION (encabezado) | ## AEO-REQ-0006 — Validacion MANAGED explicita |
| 8 | `REQ-0009` | `REGISTERS/REQUIREMENTS.md:196` | DEFINICION (encabezado) | ## AEO-REQ-0009 — Markdown-first sin duplicacion |
| 9 | `REQ-0010` | `DECISIONS/ADR-1001-documentation-continuity-foundation.md:133` | REFERENCIA (extremo de rango) | - Requisitos: `AEO-REQ-0001`..`AEO-REQ-0010`. |
| 10 | `RSK-0001` | `DECISIONS/ADR-1001-documentation-continuity-foundation.md:136` | REFERENCIA (extremo de rango) | - Riesgos: `AEO-RSK-0001`..`AEO-RSK-0007`. |
| 11 | `RSK-0005` | `SESSIONS/AEO-SES-0001.md:103` | REFERENCIA | - Auto-aprobacion (`AEO-RSK-0005`). |
| 12 | `RSK-0006` | `SESSIONS/AEO-SES-0001.md:104` | REFERENCIA | - Scope creep (`AEO-RSK-0006`). |
| 13 | `RSK-0007` | `DECISIONS/ADR-1001-documentation-continuity-foundation.md:136` | REFERENCIA (extremo de rango) | - Riesgos: `AEO-RSK-0001`..`AEO-RSK-0007`. |
| 14 | `TASK-0001` | `DECISIONS/ADR-1001-documentation-continuity-foundation.md:134` | REFERENCIA (extremo de rango) | - Tareas: `AEO-TASK-0001`..`AEO-TASK-0009`. |
| 15 | `TASK-0007` | `SESSIONS/AEO-SES-D0-0001.md:147` | REFERENCIA (varios IDs en la misma linea) | - `REGISTERS/TASKS.md` (`TASK-0007`, `TASK-0008`) |
| 16 | `TASK-0008` | `SESSIONS/AEO-SES-D0-0001.md:147` | REFERENCIA (varios IDs en la misma linea) | - `REGISTERS/TASKS.md` (`TASK-0007`, `TASK-0008`) |
| 17 | `TASK-0009` | `DECISIONS/ADR-1001-documentation-continuity-foundation.md:134` | REFERENCIA (extremo de rango) | - Tareas: `AEO-TASK-0001`..`AEO-TASK-0009`. |

## 5. IDs definidas sin referencias

Tienen definición canónica pero ninguna otra aparición. No son huérfanas: son entradas de registro aún no citadas por otros documentos.

| ID | Definición |
|---|---|
| `EXP-0001` | `REGISTERS/EXPERIMENTS.md:24` |
| `EXP-0002` | `REGISTERS/EXPERIMENTS.md:25` |
| `EXP-0003` | `REGISTERS/EXPERIMENTS.md:26` |
| `RES-0002` | `RESEARCH/INDEX.md:25` |
| `RES-0003` | `RESEARCH/INDEX.md:26` |
| `RES-0004` | `RESEARCH/INDEX.md:27` |
| `RES-0005` | `RESEARCH/INDEX.md:28` |
| `RSK-0008` | `REGISTERS/RISKS.md:111` |
| `RSK-0009` | `REGISTERS/RISKS.md:123` |
| `RSK-0011` | `REGISTERS/RISKS.md:147` |
| `RSK-0012` | `REGISTERS/RISKS.md:159` |
| `RSK-D1-0002` | `REGISTERS/RISKS.md:183` |
| `RSK-D1-0004` | `REGISTERS/RISKS.md:207` |

## 6. Definiciones múltiples (encabezado, campo o filas de índice)

Un encabezado y un campo `ID canonico` son complementarios. Varias filas de índice para el mismo ID se listan para que la duplicación sea visible y deliberada, no un error de conteo.

| ID | Canónicas | Índice | Sitios |
|---|---:|---:|---|
| `ADR-1001` | 2 | 0 | `DECISIONS/ADR-1001-documentation-continuity-foundation.md:1` (heading), `DECISIONS/ADR-1001-documentation-continuity-foundation.md:5` (field) |
| `EVD-0001` | 1 | 1 | `REGISTERS/EVIDENCE.md:47` (heading), `REGISTERS/EVIDENCE.md:24` (index) |
| `EVD-0002` | 1 | 1 | `REGISTERS/EVIDENCE.md:79` (heading), `REGISTERS/EVIDENCE.md:25` (index) |
| `EVD-0003` | 1 | 1 | `REGISTERS/EVIDENCE.md:103` (heading), `REGISTERS/EVIDENCE.md:26` (index) |
| `EVD-0004` | 1 | 1 | `REGISTERS/EVIDENCE.md:122` (heading), `REGISTERS/EVIDENCE.md:27` (index) |
| `EVD-0005` | 1 | 2 | `REGISTERS/EVIDENCE.md:161` (heading), `REGISTERS/EVIDENCE.md:28` (index), `REGISTERS/EVIDENCE.md:29` (index) |
| `EVD-0006` | 1 | 1 | `REGISTERS/EVIDENCE.md:194` (heading), `REGISTERS/EVIDENCE.md:30` (index) |
| `EVD-0007` | 1 | 1 | `REGISTERS/EVIDENCE.md:221` (heading), `REGISTERS/EVIDENCE.md:31` (index) |
| `EVD-0008` | 1 | 1 | `REGISTERS/EVIDENCE.md:295` (heading), `REGISTERS/EVIDENCE.md:32` (index) |
| `EVD-0009` | 1 | 1 | `REGISTERS/EVIDENCE.md:346` (heading), `REGISTERS/EVIDENCE.md:33` (index) |
| `EVD-0010` | 1 | 2 | `REGISTERS/EVIDENCE.md:388` (heading), `REGISTERS/EVIDENCE.md:34` (index), `REGISTERS/EVIDENCE.md:35` (index) |
| `EVD-0011` | 1 | 2 | `REGISTERS/EVIDENCE.md:436` (heading), `REGISTERS/EVIDENCE.md:36` (index), `REGISTERS/EVIDENCE.md:37` (index) |
| `EVD-0012` | 1 | 2 | `REGISTERS/EVIDENCE.md:479` (heading), `REGISTERS/EVIDENCE.md:38` (index), `REGISTERS/EVIDENCE.md:39` (index) |
| `P0-T10` | 2 | 0 | `REGISTERS/BACKLOG-P0.md:31` (table), `REGISTERS/BACKLOG-P0.md:111` (table) |
| `P0-T11` | 2 | 0 | `REGISTERS/BACKLOG-P0.md:32` (table), `REGISTERS/BACKLOG-P0.md:112` (table) |
| `P0-T12` | 2 | 0 | `REGISTERS/BACKLOG-P0.md:33` (table), `REGISTERS/BACKLOG-P0.md:113` (table) |
| `P0-T13` | 2 | 0 | `REGISTERS/BACKLOG-P0.md:34` (table), `REGISTERS/BACKLOG-P0.md:114` (table) |
| `P0-T14` | 2 | 0 | `REGISTERS/BACKLOG-P0.md:35` (table), `REGISTERS/BACKLOG-P0.md:115` (table) |
| `P0-T9` | 2 | 0 | `REGISTERS/BACKLOG-P0.md:30` (table), `REGISTERS/BACKLOG-P0.md:110` (table) |
| `REQ-0001` | 2 | 0 | `REGISTERS/REQUIREMENTS.md:20` (heading), `REGISTERS/REQUIREMENTS.md:24` (field) |
| `REQ-0002` | 2 | 0 | `REGISTERS/REQUIREMENTS.md:42` (heading), `REGISTERS/REQUIREMENTS.md:46` (field) |
| `REQ-0003` | 2 | 0 | `REGISTERS/REQUIREMENTS.md:64` (heading), `REGISTERS/REQUIREMENTS.md:68` (field) |
| `REQ-0004` | 2 | 0 | `REGISTERS/REQUIREMENTS.md:86` (heading), `REGISTERS/REQUIREMENTS.md:90` (field) |
| `REQ-0005` | 2 | 0 | `REGISTERS/REQUIREMENTS.md:108` (heading), `REGISTERS/REQUIREMENTS.md:112` (field) |
| `REQ-0006` | 2 | 0 | `REGISTERS/REQUIREMENTS.md:130` (heading), `REGISTERS/REQUIREMENTS.md:134` (field) |
| `REQ-0007` | 2 | 0 | `REGISTERS/REQUIREMENTS.md:152` (heading), `REGISTERS/REQUIREMENTS.md:156` (field) |
| `REQ-0008` | 2 | 0 | `REGISTERS/REQUIREMENTS.md:174` (heading), `REGISTERS/REQUIREMENTS.md:178` (field) |
| `REQ-0009` | 2 | 0 | `REGISTERS/REQUIREMENTS.md:196` (heading), `REGISTERS/REQUIREMENTS.md:200` (field) |
| `REQ-0010` | 2 | 0 | `REGISTERS/REQUIREMENTS.md:290` (heading), `REGISTERS/REQUIREMENTS.md:294` (field) |
| `REQ-0011` | 2 | 0 | `REGISTERS/REQUIREMENTS.md:218` (heading), `REGISTERS/REQUIREMENTS.md:222` (field) |
| `REQ-0012` | 2 | 0 | `REGISTERS/REQUIREMENTS.md:243` (heading), `REGISTERS/REQUIREMENTS.md:247` (field) |
| `REQ-0013` | 2 | 0 | `REGISTERS/REQUIREMENTS.md:267` (heading), `REGISTERS/REQUIREMENTS.md:271` (field) |
| `RSK-0001` | 1 | 1 | `REGISTERS/RISKS.md:40` (heading), `REGISTERS/RISKS.md:21` (index) |
| `RSK-0002` | 1 | 1 | `REGISTERS/RISKS.md:50` (heading), `REGISTERS/RISKS.md:22` (index) |
| `RSK-0003` | 1 | 1 | `REGISTERS/RISKS.md:60` (heading), `REGISTERS/RISKS.md:23` (index) |
| `RSK-0004` | 1 | 1 | `REGISTERS/RISKS.md:70` (heading), `REGISTERS/RISKS.md:24` (index) |
| `RSK-0005` | 1 | 1 | `REGISTERS/RISKS.md:80` (heading), `REGISTERS/RISKS.md:25` (index) |
| `RSK-0006` | 1 | 1 | `REGISTERS/RISKS.md:90` (heading), `REGISTERS/RISKS.md:26` (index) |
| `RSK-0007` | 1 | 1 | `REGISTERS/RISKS.md:100` (heading), `REGISTERS/RISKS.md:27` (index) |
| `RSK-0008` | 1 | 1 | `REGISTERS/RISKS.md:111` (heading), `REGISTERS/RISKS.md:28` (index) |
| `RSK-0009` | 1 | 1 | `REGISTERS/RISKS.md:123` (heading), `REGISTERS/RISKS.md:29` (index) |
| `RSK-0010` | 1 | 1 | `REGISTERS/RISKS.md:135` (heading), `REGISTERS/RISKS.md:30` (index) |
| `RSK-0011` | 1 | 1 | `REGISTERS/RISKS.md:147` (heading), `REGISTERS/RISKS.md:31` (index) |
| `RSK-0012` | 1 | 1 | `REGISTERS/RISKS.md:159` (heading), `REGISTERS/RISKS.md:32` (index) |
| `RSK-D1-0001` | 1 | 1 | `REGISTERS/RISKS.md:171` (heading), `REGISTERS/RISKS.md:33` (index) |
| `RSK-D1-0002` | 1 | 1 | `REGISTERS/RISKS.md:183` (heading), `REGISTERS/RISKS.md:34` (index) |
| `RSK-D1-0003` | 1 | 1 | `REGISTERS/RISKS.md:195` (heading), `REGISTERS/RISKS.md:35` (index) |
| `RSK-D1-0004` | 1 | 1 | `REGISTERS/RISKS.md:207` (heading), `REGISTERS/RISKS.md:36` (index) |
| `RSK-D1-0005` | 1 | 1 | `REGISTERS/RISKS.md:219` (heading), `REGISTERS/RISKS.md:37` (index) |
| `RSK-D2-0001` | 2 | 1 | `REGISTERS/RISKS.md:248` (heading), `REGISTERS/RISKS.md:252` (field), `REGISTERS/RISKS.md:38` (index) |
| `SES-0001` | 1 | 1 | `SESSIONS/AEO-SES-0001.md:1` (heading), `SESSIONS/INDEX.md:20` (index) |
| `SES-D0-0001` | 1 | 1 | `SESSIONS/AEO-SES-D0-0001.md:1` (heading), `SESSIONS/INDEX.md:21` (index) |
| `SES-D1-0001` | 1 | 1 | `SESSIONS/AEO-SES-D1-0001.md:1` (heading), `SESSIONS/INDEX.md:22` (index) |
| `SES-D2-0001` | 1 | 1 | `SESSIONS/AEO-SES-D2-0001.md:1` (heading), `SESSIONS/INDEX.md:23` (index) |
| `SES-D2-0002` | 1 | 1 | `SESSIONS/AEO-SES-D2-0002.md:1` (heading), `SESSIONS/INDEX.md:24` (index) |
| `TASK-0001` | 2 | 1 | `REGISTERS/TASKS.md:54` (heading), `REGISTERS/TASKS.md:58` (field), `REGISTERS/TASKS.md:25` (index) |
| `TASK-0002` | 2 | 1 | `REGISTERS/TASKS.md:73` (heading), `REGISTERS/TASKS.md:77` (field), `REGISTERS/TASKS.md:26` (index) |
| `TASK-0003` | 2 | 1 | `REGISTERS/TASKS.md:92` (heading), `REGISTERS/TASKS.md:96` (field), `REGISTERS/TASKS.md:27` (index) |
| `TASK-0004` | 2 | 1 | `REGISTERS/TASKS.md:111` (heading), `REGISTERS/TASKS.md:115` (field), `REGISTERS/TASKS.md:28` (index) |
| `TASK-0005` | 2 | 1 | `REGISTERS/TASKS.md:130` (heading), `REGISTERS/TASKS.md:134` (field), `REGISTERS/TASKS.md:29` (index) |
| `TASK-0006` | 2 | 1 | `REGISTERS/TASKS.md:151` (heading), `REGISTERS/TASKS.md:155` (field), `REGISTERS/TASKS.md:30` (index) |
| `TASK-0007` | 2 | 1 | `REGISTERS/TASKS.md:172` (heading), `REGISTERS/TASKS.md:176` (field), `REGISTERS/TASKS.md:31` (index) |
| `TASK-0008` | 2 | 1 | `REGISTERS/TASKS.md:191` (heading), `REGISTERS/TASKS.md:195` (field), `REGISTERS/TASKS.md:32` (index) |
| `TASK-0009` | 2 | 1 | `REGISTERS/TASKS.md:210` (heading), `REGISTERS/TASKS.md:214` (field), `REGISTERS/TASKS.md:33` (index) |
| `TASK-0010` | 2 | 1 | `REGISTERS/TASKS.md:227` (heading), `REGISTERS/TASKS.md:231` (field), `REGISTERS/TASKS.md:34` (index) |
| `TASK-0011` | 2 | 1 | `REGISTERS/TASKS.md:246` (heading), `REGISTERS/TASKS.md:250` (field), `REGISTERS/TASKS.md:35` (index) |
| `TASK-0012` | 2 | 1 | `REGISTERS/TASKS.md:265` (heading), `REGISTERS/TASKS.md:269` (field), `REGISTERS/TASKS.md:36` (index) |
| `TASK-0013` | 2 | 1 | `REGISTERS/TASKS.md:284` (heading), `REGISTERS/TASKS.md:288` (field), `REGISTERS/TASKS.md:37` (index) |
| `TASK-0014` | 2 | 1 | `REGISTERS/TASKS.md:303` (heading), `REGISTERS/TASKS.md:307` (field), `REGISTERS/TASKS.md:38` (index) |
| `TASK-0015` | 2 | 1 | `REGISTERS/TASKS.md:322` (heading), `REGISTERS/TASKS.md:326` (field), `REGISTERS/TASKS.md:39` (index) |
| `TASK-0016` | 2 | 1 | `REGISTERS/TASKS.md:341` (heading), `REGISTERS/TASKS.md:345` (field), `REGISTERS/TASKS.md:40` (index) |
| `TASK-0017` | 2 | 1 | `REGISTERS/TASKS.md:360` (heading), `REGISTERS/TASKS.md:364` (field), `REGISTERS/TASKS.md:41` (index) |
| `TASK-0018` | 2 | 1 | `REGISTERS/TASKS.md:379` (heading), `REGISTERS/TASKS.md:383` (field), `REGISTERS/TASKS.md:42` (index) |
| `TASK-0019` | 2 | 1 | `REGISTERS/TASKS.md:398` (heading), `REGISTERS/TASKS.md:402` (field), `REGISTERS/TASKS.md:43` (index) |
| `TASK-0020` | 2 | 1 | `REGISTERS/TASKS.md:417` (heading), `REGISTERS/TASKS.md:421` (field), `REGISTERS/TASKS.md:44` (index) |
| `TASK-0021` | 2 | 1 | `REGISTERS/TASKS.md:436` (heading), `REGISTERS/TASKS.md:440` (field), `REGISTERS/TASKS.md:45` (index) |
| `TASK-0022` | 2 | 1 | `REGISTERS/TASKS.md:455` (heading), `REGISTERS/TASKS.md:459` (field), `REGISTERS/TASKS.md:46` (index) |
| `TASK-0023` | 2 | 1 | `REGISTERS/TASKS.md:474` (heading), `REGISTERS/TASKS.md:478` (field), `REGISTERS/TASKS.md:47` (index) |
| `TASK-0024` | 2 | 1 | `REGISTERS/TASKS.md:495` (heading), `REGISTERS/TASKS.md:499` (field), `REGISTERS/TASKS.md:48` (index) |
| `TASK-0025` | 2 | 1 | `REGISTERS/TASKS.md:516` (heading), `REGISTERS/TASKS.md:520` (field), `REGISTERS/TASKS.md:49` (index) |
| `TASK-0026` | 2 | 1 | `REGISTERS/TASKS.md:539` (heading), `REGISTERS/TASKS.md:543` (field), `REGISTERS/TASKS.md:50` (index) |
| `TASK-0027` | 2 | 1 | `REGISTERS/TASKS.md:560` (heading), `REGISTERS/TASKS.md:564` (field), `REGISTERS/TASKS.md:51` (index) |
| `TASK-0028` | 2 | 1 | `REGISTERS/TASKS.md:583` (heading), `REGISTERS/TASKS.md:587` (field), `REGISTERS/TASKS.md:52` (index) |

## 7. Identificadores externos

| ID | Referencias | Origen |
|---|---:|---|
| `ADR-0001` | 3 | ADR del Master System en DOCS/adr/ (fuera de AEO) |
| `ADR-0033` | 7 | ADR del Master System en DOCS/adr/ (fuera de AEO) |
| `CMD-0001` | 3 | Comando del registro COMMANDS/commands.json (fuera de AEO) |
| `MEM-0001` | 12 | Registro del store global de memoria (fuera de AEO) |

## 8. Inventario

| ID | Familia | Estado | Def. canónicas | Def. índice | Refs. | Pares ID+archivo | Archivos |
|---|---|---|---:|---:|---:|---:|---:|
| `ADR-0001` | ADR | EXTERNAL | 0 | 0 | 3 | 2 | 2 |
| `ADR-0033` | ADR | EXTERNAL | 0 | 0 | 7 | 6 | 6 |
| `ADR-1001` | ADR | DEFINED | 2 | 0 | 57 | 20 | 20 |
| `ADR-1002` | ADR | DEFINED | 1 | 0 | 34 | 14 | 14 |
| `ADR-1003` | ADR | DEFINED | 1 | 0 | 27 | 9 | 9 |
| `ADR-1004` | ADR | DEFINED | 1 | 0 | 11 | 9 | 9 |
| `ADR-1005` | ADR | DEFINED | 1 | 0 | 22 | 13 | 13 |
| `CMD-0001` | CMD | EXTERNAL | 0 | 0 | 3 | 2 | 2 |
| `EVD-0001` | EVD | DEFINED | 1 | 1 | 16 | 8 | 9 |
| `EVD-0002` | EVD | DEFINED | 1 | 1 | 29 | 15 | 16 |
| `EVD-0003` | EVD | DEFINED | 1 | 1 | 24 | 7 | 8 |
| `EVD-0004` | EVD | DEFINED | 1 | 1 | 38 | 23 | 23 |
| `EVD-0005` | EVD | DEFINED | 1 | 2 | 8 | 4 | 4 |
| `EVD-0006` | EVD | DEFINED | 1 | 1 | 15 | 5 | 6 |
| `EVD-0007` | EVD | DEFINED | 1 | 1 | 30 | 13 | 14 |
| `EVD-0008` | EVD | DEFINED | 1 | 1 | 2 | 2 | 2 |
| `EVD-0009` | EVD | DEFINED | 1 | 1 | 65 | 12 | 12 |
| `EVD-0010` | EVD | DEFINED | 1 | 2 | 45 | 12 | 12 |
| `EVD-0011` | EVD | DEFINED | 1 | 2 | 18 | 8 | 8 |
| `EVD-0012` | EVD | DEFINED | 1 | 2 | 29 | 11 | 11 |
| `EVD-0013` | EVD | DEFINED | 1 | 0 | 33 | 14 | 14 |
| `EXP-0001` | EXP | DEFINED | 1 | 0 | 0 | 0 | 1 |
| `EXP-0002` | EXP | DEFINED | 1 | 0 | 0 | 0 | 1 |
| `EXP-0003` | EXP | DEFINED | 1 | 0 | 0 | 0 | 1 |
| `GAP-0001` | GAP | DEFINED | 1 | 0 | 1 | 1 | 2 |
| `GAP-0002` | GAP | DEFINED | 1 | 0 | 1 | 1 | 2 |
| `GAP-0003` | GAP | DEFINED | 1 | 0 | 1 | 1 | 2 |
| `GAP-0004` | GAP | DEFINED | 1 | 0 | 1 | 1 | 2 |
| `GAP-0005` | GAP | DEFINED | 1 | 0 | 1 | 1 | 2 |
| `GAP-0006` | GAP | DEFINED | 1 | 0 | 1 | 1 | 2 |
| `GAP-0007` | GAP | DEFINED | 1 | 0 | 1 | 1 | 2 |
| `GAP-0008` | GAP | DEFINED | 1 | 0 | 1 | 1 | 2 |
| `GAP-0009` | GAP | DEFINED | 1 | 0 | 1 | 1 | 2 |
| `GAP-0010` | GAP | DEFINED | 1 | 0 | 1 | 1 | 2 |
| `GAP-0011` | GAP | DEFINED | 1 | 0 | 1 | 1 | 2 |
| `GAP-0012` | GAP | DEFINED | 1 | 0 | 1 | 1 | 2 |
| `GAP-0013` | GAP | DEFINED | 1 | 0 | 1 | 1 | 2 |
| `GAP-0014` | GAP | DEFINED | 1 | 0 | 1 | 1 | 2 |
| `GAP-0015` | GAP | DEFINED | 1 | 0 | 1 | 1 | 2 |
| `GAP-0016` | GAP | DEFINED | 1 | 0 | 1 | 1 | 2 |
| `GAP-0017` | GAP | DEFINED | 1 | 0 | 1 | 1 | 2 |
| `GAP-0018` | GAP | DEFINED | 1 | 0 | 1 | 1 | 2 |
| `GAP-0019` | GAP | DEFINED | 1 | 0 | 1 | 1 | 2 |
| `GAP-0020` | GAP | DEFINED | 1 | 0 | 1 | 1 | 2 |
| `GAP-0021` | GAP | DEFINED | 1 | 0 | 1 | 1 | 2 |
| `MEM-0001` | MEM | EXTERNAL | 0 | 0 | 12 | 1 | 1 |
| `P0-T1` | P0-T | DEFINED | 1 | 0 | 6 | 1 | 1 |
| `P0-T10` | P0-T | DEFINED | 2 | 0 | 4 | 2 | 2 |
| `P0-T11` | P0-T | DEFINED | 2 | 0 | 4 | 1 | 1 |
| `P0-T12` | P0-T | DEFINED | 2 | 0 | 5 | 2 | 2 |
| `P0-T13` | P0-T | DEFINED | 2 | 0 | 5 | 1 | 1 |
| `P0-T14` | P0-T | DEFINED | 2 | 0 | 4 | 1 | 1 |
| `P0-T2` | P0-T | DEFINED | 1 | 0 | 6 | 1 | 1 |
| `P0-T3` | P0-T | DEFINED | 1 | 0 | 2 | 1 | 1 |
| `P0-T4` | P0-T | DEFINED | 1 | 0 | 2 | 1 | 1 |
| `P0-T5` | P0-T | DEFINED | 1 | 0 | 2 | 1 | 1 |
| `P0-T6` | P0-T | DEFINED | 1 | 0 | 2 | 1 | 1 |
| `P0-T7` | P0-T | DEFINED | 1 | 0 | 2 | 1 | 1 |
| `P0-T8` | P0-T | DEFINED | 1 | 0 | 3 | 1 | 1 |
| `P0-T9` | P0-T | DEFINED | 2 | 0 | 9 | 2 | 2 |
| `REQ-0001` | REQ | DEFINED | 2 | 0 | 30 | 5 | 5 |
| `REQ-0002` | REQ | DEFINED | 2 | 0 | 7 | 2 | 3 |
| `REQ-0003` | REQ | DEFINED | 2 | 0 | 14 | 4 | 4 |
| `REQ-0004` | REQ | DEFINED | 2 | 0 | 19 | 8 | 8 |
| `REQ-0005` | REQ | DEFINED | 2 | 0 | 24 | 4 | 5 |
| `REQ-0006` | REQ | DEFINED | 2 | 0 | 13 | 4 | 5 |
| `REQ-0007` | REQ | DEFINED | 2 | 0 | 8 | 4 | 4 |
| `REQ-0008` | REQ | DEFINED | 2 | 0 | 10 | 4 | 5 |
| `REQ-0009` | REQ | DEFINED | 2 | 0 | 8 | 3 | 4 |
| `REQ-0010` | REQ | DEFINED | 2 | 0 | 15 | 6 | 7 |
| `REQ-0011` | REQ | DEFINED | 2 | 0 | 34 | 8 | 8 |
| `REQ-0012` | REQ | DEFINED | 2 | 0 | 29 | 8 | 8 |
| `REQ-0013` | REQ | DEFINED | 2 | 0 | 14 | 4 | 5 |
| `RES-0001` | RES | DEFINED | 1 | 0 | 1 | 1 | 2 |
| `RES-0002` | RES | DEFINED | 1 | 0 | 0 | 0 | 1 |
| `RES-0003` | RES | DEFINED | 1 | 0 | 0 | 0 | 1 |
| `RES-0004` | RES | DEFINED | 1 | 0 | 0 | 0 | 1 |
| `RES-0005` | RES | DEFINED | 1 | 0 | 0 | 0 | 1 |
| `RSK-0001` | RSK | DEFINED | 1 | 1 | 7 | 7 | 8 |
| `RSK-0002` | RSK | DEFINED | 1 | 1 | 8 | 7 | 8 |
| `RSK-0003` | RSK | DEFINED | 1 | 1 | 6 | 6 | 7 |
| `RSK-0004` | RSK | DEFINED | 1 | 1 | 5 | 5 | 6 |
| `RSK-0005` | RSK | DEFINED | 1 | 1 | 9 | 7 | 7 |
| `RSK-0006` | RSK | DEFINED | 1 | 1 | 8 | 5 | 5 |
| `RSK-0007` | RSK | DEFINED | 1 | 1 | 9 | 6 | 6 |
| `RSK-0008` | RSK | DEFINED | 1 | 1 | 0 | 0 | 1 |
| `RSK-0009` | RSK | DEFINED | 1 | 1 | 0 | 0 | 1 |
| `RSK-0010` | RSK | DEFINED | 1 | 1 | 7 | 2 | 2 |
| `RSK-0011` | RSK | DEFINED | 1 | 1 | 0 | 0 | 1 |
| `RSK-0012` | RSK | DEFINED | 1 | 1 | 0 | 0 | 1 |
| `RSK-D1-0001` | RSK | DEFINED | 1 | 1 | 4 | 2 | 3 |
| `RSK-D1-0002` | RSK | DEFINED | 1 | 1 | 0 | 0 | 1 |
| `RSK-D1-0003` | RSK | DEFINED | 1 | 1 | 2 | 1 | 2 |
| `RSK-D1-0004` | RSK | DEFINED | 1 | 1 | 0 | 0 | 1 |
| `RSK-D1-0005` | RSK | DEFINED | 1 | 1 | 1 | 1 | 2 |
| `RSK-D2-0001` | RSK | DEFINED | 2 | 1 | 18 | 6 | 6 |
| `SES-0001` | SES | DEFINED | 1 | 1 | 24 | 9 | 10 |
| `SES-D0-0001` | SES | DEFINED | 1 | 1 | 21 | 5 | 5 |
| `SES-D1-0001` | SES | DEFINED | 1 | 1 | 21 | 8 | 8 |
| `SES-D2-0001` | SES | DEFINED | 1 | 1 | 70 | 9 | 9 |
| `SES-D2-0002` | SES | DEFINED | 1 | 1 | 29 | 8 | 8 |
| `TASK-0001` | TASK | DEFINED | 2 | 1 | 9 | 4 | 4 |
| `TASK-0002` | TASK | DEFINED | 2 | 1 | 13 | 3 | 3 |
| `TASK-0003` | TASK | DEFINED | 2 | 1 | 6 | 4 | 4 |
| `TASK-0004` | TASK | DEFINED | 2 | 1 | 7 | 3 | 3 |
| `TASK-0005` | TASK | DEFINED | 2 | 1 | 25 | 6 | 6 |
| `TASK-0006` | TASK | DEFINED | 2 | 1 | 6 | 4 | 4 |
| `TASK-0007` | TASK | DEFINED | 2 | 1 | 17 | 8 | 8 |
| `TASK-0008` | TASK | DEFINED | 2 | 1 | 18 | 10 | 10 |
| `TASK-0009` | TASK | DEFINED | 2 | 1 | 6 | 4 | 4 |
| `TASK-0010` | TASK | DEFINED | 2 | 1 | 12 | 5 | 5 |
| `TASK-0011` | TASK | DEFINED | 2 | 1 | 10 | 3 | 3 |
| `TASK-0012` | TASK | DEFINED | 2 | 1 | 7 | 2 | 2 |
| `TASK-0013` | TASK | DEFINED | 2 | 1 | 2 | 2 | 2 |
| `TASK-0014` | TASK | DEFINED | 2 | 1 | 17 | 3 | 3 |
| `TASK-0015` | TASK | DEFINED | 2 | 1 | 2 | 2 | 2 |
| `TASK-0016` | TASK | DEFINED | 2 | 1 | 4 | 3 | 3 |
| `TASK-0017` | TASK | DEFINED | 2 | 1 | 3 | 3 | 3 |
| `TASK-0018` | TASK | DEFINED | 2 | 1 | 3 | 3 | 3 |
| `TASK-0019` | TASK | DEFINED | 2 | 1 | 9 | 3 | 3 |
| `TASK-0020` | TASK | DEFINED | 2 | 1 | 5 | 4 | 4 |
| `TASK-0021` | TASK | DEFINED | 2 | 1 | 4 | 4 | 4 |
| `TASK-0022` | TASK | DEFINED | 2 | 1 | 34 | 5 | 5 |
| `TASK-0023` | TASK | DEFINED | 2 | 1 | 11 | 4 | 4 |
| `TASK-0024` | TASK | DEFINED | 2 | 1 | 16 | 7 | 7 |
| `TASK-0025` | TASK | DEFINED | 2 | 1 | 38 | 11 | 11 |
| `TASK-0026` | TASK | DEFINED | 2 | 1 | 15 | 7 | 7 |
| `TASK-0027` | TASK | DEFINED | 2 | 1 | 17 | 9 | 9 |
| `TASK-0028` | TASK | DEFINED | 2 | 1 | 26 | 10 | 10 |

## 9. Definiciones y referencias por ID

### `ADR-0001` — EXTERNAL

Notas: ADR del Master System en DOCS/adr/ (fuera de AEO)

| Tipo | Archivo:línea | Texto |
|---|---|---|
| reference | `DECISIONS/README.md:15` | - `ADR-1001+` evita ambiguedad con los ADRs del Master System (`ADR-0001..ADR-0033` en `DOCS/adr/`), que pertenecen a `PRJ-SYSTEM-ENGINEERING`. |
| reference | `REGISTERS/EVIDENCE.md:463` | \| L \| Externas: `ADR-0001` (1 ref, `DECISIONS/README.md:15`; origen `DOCS/ADR-0001-python-reference-implementation.json` existe), `ADR-0033` (5 refs; origen `DOCS/ADR-0033-trace-command-contract.json` existe), `CMD-0001` (`ARCHITECTURE/AS_IS.md:68`; `COMMANDS/commands.json` contiene init/CMD-0001), `MEM-0001` (10 refs en EVD-0008; origen store global `PRJ-GLOBAL`, escritura no autorizada REPORTED; existencia actual en store NOT VERIFIED, no consultada) \| `REGISTERS/ID-AUDIT.md`, sección 7; `COMMANDS/commands.json` \| VERIFIED (archivos); NOT VERIFIED (store MEM-0001) \| |
| reference | `REGISTERS/EVIDENCE.md:463` | \| L \| Externas: `ADR-0001` (1 ref, `DECISIONS/README.md:15`; origen `DOCS/ADR-0001-python-reference-implementation.json` existe), `ADR-0033` (5 refs; origen `DOCS/ADR-0033-trace-command-contract.json` existe), `CMD-0001` (`ARCHITECTURE/AS_IS.md:68`; `COMMANDS/commands.json` contiene init/CMD-0001), `MEM-0001` (10 refs en EVD-0008; origen store global `PRJ-GLOBAL`, escritura no autorizada REPORTED; existencia actual en store NOT VERIFIED, no consultada) \| `REGISTERS/ID-AUDIT.md`, sección 7; `COMMANDS/commands.json` \| VERIFIED (archivos); NOT VERIFIED (store MEM-0001) \| |

### `ADR-0033` — EXTERNAL

Notas: ADR del Master System en DOCS/adr/ (fuera de AEO)

| Tipo | Archivo:línea | Texto |
|---|---|---|
| reference | `ARCHITECTURE/GAPS.md:19` | \| GAP-0002 \| Índice `DOCS/adr/README.md` no incluye `ADR-0033` \| Descubribilidad de decisiones arquitectónicas \| Preflight D0 (detección documental) \| VERIFIED \| Low \| Gobernanza y aprobación humana \| |
| reference | `DECISIONS/README.md:15` | - `ADR-1001+` evita ambiguedad con los ADRs del Master System (`ADR-0001..ADR-0033` en `DOCS/adr/`), que pertenecen a `PRJ-SYSTEM-ENGINEERING`. |
| reference | `README.md:107` | - El indice `DOCS/adr/README.md` no incluye `ADR-0033`. |
| reference | `REGISTERS/EVIDENCE.md:463` | \| L \| Externas: `ADR-0001` (1 ref, `DECISIONS/README.md:15`; origen `DOCS/ADR-0001-python-reference-implementation.json` existe), `ADR-0033` (5 refs; origen `DOCS/ADR-0033-trace-command-contract.json` existe), `CMD-0001` (`ARCHITECTURE/AS_IS.md:68`; `COMMANDS/commands.json` contiene init/CMD-0001), `MEM-0001` (10 refs en EVD-0008; origen store global `PRJ-GLOBAL`, escritura no autorizada REPORTED; existencia actual en store NOT VERIFIED, no consultada) \| `REGISTERS/ID-AUDIT.md`, sección 7; `COMMANDS/commands.json` \| VERIFIED (archivos); NOT VERIFIED (store MEM-0001) \| |
| reference | `REGISTERS/EVIDENCE.md:463` | \| L \| Externas: `ADR-0001` (1 ref, `DECISIONS/README.md:15`; origen `DOCS/ADR-0001-python-reference-implementation.json` existe), `ADR-0033` (5 refs; origen `DOCS/ADR-0033-trace-command-contract.json` existe), `CMD-0001` (`ARCHITECTURE/AS_IS.md:68`; `COMMANDS/commands.json` contiene init/CMD-0001), `MEM-0001` (10 refs en EVD-0008; origen store global `PRJ-GLOBAL`, escritura no autorizada REPORTED; existencia actual en store NOT VERIFIED, no consultada) \| `REGISTERS/ID-AUDIT.md`, sección 7; `COMMANDS/commands.json` \| VERIFIED (archivos); NOT VERIFIED (store MEM-0001) \| |
| reference | `REGISTERS/TEST-STRATEGY.md:60` | \| `GAP-0002` Índice `DOCS/adr/README.md` no incluye `ADR-0033` \| `AEO-TASK-0019` (ADRs) \| `AEO-TASK-0019` (ADR-1002) \| `ADR-1002` \| `ARCHITECTURE/TO_BE.md`, `DECISIONS/ADR-1002-...md` \| Proposed \| |
| reference | `STATUS.md:153` | - `DOCS/adr/README.md` no incluye `ADR-0033`. |

### `ADR-1001` — DEFINED

Notas: variante/alias: AEO-DEC-0001

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `DECISIONS/ADR-1001-documentation-continuity-foundation.md:1` | # ADR-1001 — Fundacion documental, continuidad y enfoque Markdown-first |
| field (canónica) | `DECISIONS/ADR-1001-documentation-continuity-foundation.md:5` | \| ID canonico \| `ADR-1001` \| |
| reference | `ARCHITECTURE/GAPS.md:20` | \| GAP-0003 \| Markdown-first no es validado por schema ni por `se trace` \| No hay trazabilidad automática ni validación de estructura Markdown \| `ADR-1001`; `VALIDATION.md` \| VERIFIED \| Medium \| Recuperación contextual y trazabilidad \| |
| reference | `ARCHITECTURE/ROADMAP.md:57` | - Estructura documental, plantillas y ADR-1001 creados. |
| reference | `ARCHITECTURE/TO_BE.md:257` | \| ADR-1001 \| Fundación documental, continuidad y Markdown-first \| Accepted \| Decisión fundacional de PRE-D0 \| |
| reference | `CHARTER.md:9` | \| Decision fundacional \| `DECISIONS/ADR-1001-documentation-continuity-foundation.md` \| |
| reference | `CHARTER.md:123` | **Alcance de `ADR-1001`:** la decision fundacional esta `Accepted` como decision de ubicacion, continuidad y enfoque Markdown-first. Eso no equivale a aprobar el paquete PRE-D0: la revision final del propietario (`TASK-0005`) es una puerta independiente y puede aprobar, corregir o rechazar el paquete. |
| reference | `DECISIONS/ADR-1001-documentation-continuity-foundation.md:6` | \| Alias AEO \| `AEO-DEC-0001` \| |
| reference | `DECISIONS/ADR-1001-documentation-continuity-foundation.md:62` | 5. **IDs:** canonicos `REQ/TASK/EVD/ADR-####`; alias `AEO-*` para navegacion; ADRs de AEO en `ADR-1001+`. |
| reference | `DECISIONS/ADR-1001-documentation-continuity-foundation.md:129` | **Nota:** `Accepted` describe el estado de la decision, no la aprobacion del paquete. La revision del propietario puede aprobar, corregir o rechazar PRE-D0 sin cambiar el estado de `ADR-1001`. |
| reference | `DECISIONS/ADR-1002-architecture-objective-engineering-control-plane.md:67` | - ADR-1001: Fundación documental (Markdown-first, continuidad) — aceptada, sigue vigente. |
| reference | `DECISIONS/ADR-1003-memory-model-subordinated.md:58` | - ADR-1001: Fundación documental (Markdown-first) — aceptada, ADR-1003 es coherente. |
| reference | `DECISIONS/README.md:6` | \| Rango AEO \| `ADR-1001+` \| |
| reference | `DECISIONS/README.md:15` | - `ADR-1001+` evita ambiguedad con los ADRs del Master System (`ADR-0001..ADR-0033` en `DOCS/adr/`), que pertenecen a `PRJ-SYSTEM-ENGINEERING`. |
| reference | `DECISIONS/README.md:22` | \| `ADR-1001` (ADR-1001-documentation-continuity-foundation.md) \| 2026-12-10 \| Fundacion documental, continuidad y enfoque Markdown-first \| Accepted \| Ninguna \| |
| reference | `DECISIONS/README.md:22` | \| `ADR-1001` (ADR-1001-documentation-continuity-foundation.md) \| 2026-12-10 \| Fundacion documental, continuidad y enfoque Markdown-first \| Accepted \| Ninguna \| |
| reference | `GOVERNANCE/APPROVALS.md:83` | \| Crear ADR-1001 y sesion inicial \| Autorizado (Puerta B) \| |
| reference | `GOVERNANCE/APPROVALS.md:105` | En PRE-D0, la aprobacion de Puerta B consta en la conversacion con el propietario y se registra en `ADR-1001` y `SESSIONS/AEO-SES-0001.md`. |
| reference | `GOVERNANCE/MEMORY_PROTOCOL.md:55` | \| Decision \| `aeo-decision-ADR-1001` \| |
| reference | `README.md:113` | `DECISIONS/ADR-1001-documentation-continuity-foundation.md` (DECISIONS/ADR-1001-documentation-continuity-foundation.md) registra la decision de ubicacion, el enfoque Markdown-first y los limites de PRE-D0. |
| reference | `README.md:113` | `DECISIONS/ADR-1001-documentation-continuity-foundation.md` (DECISIONS/ADR-1001-documentation-continuity-foundation.md) registra la decision de ubicacion, el enfoque Markdown-first y los limites de PRE-D0. |
| reference | `REGISTERS/EVIDENCE.md:70` | 9. `ADR-1001` libre; sin `REQ/TASK/EVD` bajo `DOCS`. |
| reference | `REGISTERS/EVIDENCE.md:114` | **Que se comprobo:** 35 archivos bajo `DOCS/initiatives/AEO/` (34 de estructura + ADR-1001); un unico JSON (`PROJECT.json`); ningun archivo fuera de AEO; `git status` = `?? DOCS/initiatives/` unicamente; sin diffs trackeados ni staged; `DOCS/README.md` intacto; `MEMORY/` y `.se/` ausentes. |
| reference | `REGISTERS/EVIDENCE.md:461` | \| J \| Desglose de las 280 no capturadas por narrow fuera de código: ADR 1 (alias AEO-DEC-0001), CMD 1, EXP 3, GAP 42, MEM 10, P0-T 76, RES 6, RSK 30 (fases), SES 111 (fases); total 280 \| `SCRIPTS/aeo_id_audit.py`, `legacy_metrics` vs `ID_RE` \| VERIFIED \| No son huérfanas \| |
| reference | `REGISTERS/REQUIREMENTS.md:29` | \| Decision \| `ADR-1001` \| |
| reference | `REGISTERS/REQUIREMENTS.md:51` | \| Decision \| `ADR-1001` \| |
| reference | `REGISTERS/REQUIREMENTS.md:73` | \| Decision \| `ADR-1001` \| |
| reference | `REGISTERS/REQUIREMENTS.md:95` | \| Decision \| `ADR-1001` \| |
| reference | `REGISTERS/REQUIREMENTS.md:117` | \| Decision \| `ADR-1001` \| |
| reference | `REGISTERS/REQUIREMENTS.md:139` | \| Decision \| `ADR-1001` \| |
| reference | `REGISTERS/REQUIREMENTS.md:161` | \| Decision \| `ADR-1001` \| |
| reference | `REGISTERS/REQUIREMENTS.md:183` | \| Decision \| `ADR-1001` \| |
| reference | `REGISTERS/REQUIREMENTS.md:205` | \| Decision \| `ADR-1001` \| |
| reference | `REGISTERS/REQUIREMENTS.md:299` | \| Decision \| `ADR-1001` \| |
| reference | `REGISTERS/RISKS.md:96` | **Mitigacion:** `SCOPE.md` y `GOVERNANCE/APPROVALS.md`; puertas; ADR-1001; revision del propietario; parada ante ampliacion. |
| reference | `REGISTERS/TEST-STRATEGY.md:59` | \| `GAP-0004` Floor de versión \| `AEO-TASK-0006` (D0) \| `AEO-TASK-0003` (validación) \| `ADR-1001` \| `PROJECT.json`, `VERSION`, `SYSTEM.json` \| Verified (D0) \| |
| reference | `REGISTERS/TRACEABILITY.md:23` | \| `AEO-REQ-0001` Seguimiento versionado \| `AEO-TASK-0001`, `AEO-TASK-0002`, `AEO-TASK-0009` \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0001`, `AEO-EVD-0002`, `AEO-EVD-0003`, `AEO-EVD-0007` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:24` | \| `AEO-REQ-0002` Continuidad \| `AEO-TASK-0004` \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0003` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:25` | \| `AEO-REQ-0003` Trazabilidad \| `AEO-TASK-0002`, `AEO-TASK-0004` \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0003`, `AEO-EVD-0006`, `AEO-EVD-0009` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:26` | \| `AEO-REQ-0004` Memoria auxiliar \| `AEO-TASK-0002` \| `AEO-TASK-0005`, `AEO-TASK-0007` (D0, completado) \| `ADR-1001` \| `AEO-EVD-0004` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:27` | \| `AEO-REQ-0005` Gobernanza \| `AEO-TASK-0001`, `AEO-TASK-0002`, `AEO-TASK-0004`, `AEO-TASK-0025` (Blocked), `AEO-TASK-0026` (Completed) \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0001`, `AEO-EVD-0003`, `AEO-EVD-0011`, `AEO-EVD-0013` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:28` | \| `AEO-REQ-0006` Validacion MANAGED \| `AEO-TASK-0002`, `AEO-TASK-0003` \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0002`, `AEO-EVD-0006` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:29` | \| `AEO-REQ-0007` Clasificacion epistemica \| `AEO-TASK-0002` \| `AEO-TASK-0005`, `AEO-TASK-0007` (D0, completado) \| `ADR-1001` \| `AEO-EVD-0002`, `AEO-EVD-0004`, `AEO-EVD-0006` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:30` | \| `AEO-REQ-0008` Deuda de memoria D0 \| `AEO-TASK-0006` (propuesta) \| `AEO-TASK-0007` (D0, completado) \| `ADR-1001` \| `AEO-EVD-0004` \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:31` | \| `AEO-REQ-0009` Markdown-first \| `AEO-TASK-0002` \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0003`, `AEO-EVD-0006` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:32` | \| `AEO-REQ-0010` Descubribilidad \| `AEO-TASK-0002`, `AEO-TASK-0008` (propuesta) \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0001`, `AEO-EVD-0003` \| In Progress \| |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:41` | \| `ADR-1001` registrada y `Accepted` como decision \| `AEO-EVD-0003` \| VERIFIED \| |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:65` | - `DECISIONS/`: `README.md`, `ADR-1001-documentation-continuity-foundation.md`. |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:89` | \| `ADR-1001` \| Fundacion documental en `DOCS/initiatives/AEO/`, continuidad y enfoque Markdown-first \| Accepted \| Acepta la decision; **no** aprueba el paquete PRE-D0 ni autoriza publicacion \| |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:113` | \| Cambiar el estado `Accepted` de `ADR-1001` \| **No autorizado** \| |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:153` | - Cambiar el estado `Accepted` de `ADR-1001`. |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:183` | - `DECISIONS/ADR-1001-documentation-continuity-foundation.md` |
| reference | `SESSIONS/AEO-SES-0001.md:36` | 4. Creacion de la estructura Markdown-first de 34 documentos y del ADR-1001 (35 archivos en total, incluida esta sesion). |
| reference | `SESSIONS/AEO-SES-0001.md:59` | \| Fundacion documental, continuidad y Markdown-first \| Accepted \| `DECISIONS/ADR-1001-documentation-continuity-foundation.md` \| |
| reference | `SESSIONS/AEO-SES-0001.md:133` | 2. Revisar `DECISIONS/ADR-1001-documentation-continuity-foundation.md`. |
| reference | `SESSIONS/AEO-SES-0001.md:147` | - `DECISIONS/ADR-1001-documentation-continuity-foundation.md` |
| reference | `STATUS.md:90` | \| `ADR-1001` \| Fundacion documental, continuidad y Markdown-first \| Accepted \| |
| reference | `STATUS.md:96` | `ADR-1001` esta `Accepted` **como decision**. D1 esta cerrada como entrega de diseno, pero sus ADRs no estan aprobadas: la aprobacion de diseno es una puerta independiente y G2/G3 no se declaran aprobadas. |
| reference | `TEMPLATES/DECISION.md:16` | **Rango:** los ADR de AEO viven en `ADR-1001+` para no colisionar con los ADR del Master System (`DOCS/adr/`). Si la decision cambia un contrato de SYSTEM-ENGINEERING, se registra ademas un ADR en `DOCS/adr/` con `project_id: PRJ-SYSTEM-ENGINEERING`. |

### `ADR-1002` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `DECISIONS/ADR-1002-architecture-objective-engineering-control-plane.md:1` | # ADR-1002 — Arquitectura objetivo AEO: Engineering Control Plane |
| reference | `ARCHITECTURE/ROADMAP.md:71` | - Entregables: `ARCHITECTURE/TO_BE.md`, `COMPONENTS.md`, `FLOWS.md`, `MEMORY.md`, `ORCHESTRATION.md`, `OBSERVABILITY.md`, `GOVERNANCE.md`, `INTEGRATION.md`, `SDD-P0.md`; `ADR-1002` a `ADR-1005`; `REGISTERS/BACKLOG-P0.md` y `REGISTERS/TEST-STRATEGY.md`. |
| reference | `ARCHITECTURE/ROADMAP.md:80` | - C1-C9 no se elevan por esta entrega. `ADR-1002` a `ADR-1005` siguen `Proposed` (pendiente del propietario). |
| reference | `ARCHITECTURE/SDD-P0.md:11` | \| Depende de \| ADR-1002, ADR-1003, ADR-1004, ADR-1005 \| |
| reference | `ARCHITECTURE/TO_BE.md:258` | \| ADR-1002 \| Arquitectura objetivo AEO: Engineering Control Plane \| Proposed (D1) \| Separación de capas, gobernanza humana, memoria subordinada \| |
| reference | `DECISIONS/ADR-1002-architecture-objective-engineering-control-plane.md:5` | \| ID \| ADR-1002 \| |
| reference | `DECISIONS/ADR-1002-architecture-objective-engineering-control-plane.md:68` | - ADR-1003: Modelo de memoria (subordinada, no fuente de verdad) — propuesta, depende de ADR-1002. |
| reference | `DECISIONS/ADR-1002-architecture-objective-engineering-control-plane.md:69` | - ADR-1004: Integración con OpenCode como harness inicial — propuesta, depende de ADR-1002. |
| reference | `DECISIONS/ADR-1002-architecture-objective-engineering-control-plane.md:70` | - ADR-1005: Estrategia de producto: construir verticalmente (P0 primero) — propuesta, depende de ADR-1002. |
| reference | `DECISIONS/ADR-1003-memory-model-subordinated.md:59` | - ADR-1002: Arquitectura objetivo (Engineering Control Plane) — C6 (Memoria y contexto) implementa este ADR. |
| reference | `DECISIONS/ADR-1004-integration-opencode-harness.md:52` | - ADR-1002: Arquitectura objetivo (Engineering Control Plane) — C3 (Selección y coordinación) e C4 (Ejecución y control) implementan este ADR. |
| reference | `DECISIONS/ADR-1005-product-strategy-p0-first.md:70` | - ADR-1002: Arquitectura objetivo — define las nueve capacidades; ADR-1005 selecciona cuáles construir primero. |
| reference | `REGISTERS/REQUIREMENTS.md:227` | \| Decision \| `ADR-1002` (propuesta) \| |
| reference | `REGISTERS/REQUIREMENTS.md:276` | \| Decision \| `ADR-1002` (propuesta) \| |
| reference | `REGISTERS/TASKS.md:411` | \| Evidencia \| Commit `ef5f4ae` — `ADR-1002` a `ADR-1005` (estado `Proposed`, pendientes del propietario) \| |
| reference | `REGISTERS/TASKS.md:415` | **Criterios de finalizacion:** ADR-1002 (arquitectura objetivo), ADR-1003 (modelo de memoria), ADR-1004 (integración OpenCode), ADR-1005 (estrategia P0) creadas y en estado Proposed pendiente de aprobación del propietario. |
| reference | `REGISTERS/TEST-STRATEGY.md:54` | \| `REQ-0011` Arquitectura objetivo \| `AEO-TASK-0011` (TO_BE) \| `AEO-TASK-0019` (ADR-1002) \| `ADR-1002` \| `ARCHITECTURE/TO_BE.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:54` | \| `REQ-0011` Arquitectura objetivo \| `AEO-TASK-0011` (TO_BE) \| `AEO-TASK-0019` (ADR-1002) \| `ADR-1002` \| `ARCHITECTURE/TO_BE.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:56` | \| `REQ-0013` Estrategia de pruebas \| `AEO-TASK-0022` \| `AEO-TASK-0022` \| `ADR-1002` \| `REGISTERS/TEST-STRATEGY.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:58` | \| `GAP-0003` Markdown-first no validado \| `AEO-TASK-0011` \| `AEO-TASK-0019` (ADR-1002) \| `ADR-1002` \| `ARCHITECTURE/TO_BE.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:58` | \| `GAP-0003` Markdown-first no validado \| `AEO-TASK-0011` \| `AEO-TASK-0019` (ADR-1002) \| `ADR-1002` \| `ARCHITECTURE/TO_BE.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:60` | \| `GAP-0002` Índice `DOCS/adr/README.md` no incluye `ADR-0033` \| `AEO-TASK-0019` (ADRs) \| `AEO-TASK-0019` (ADR-1002) \| `ADR-1002` \| `ARCHITECTURE/TO_BE.md`, `DECISIONS/ADR-1002-...md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:60` | \| `GAP-0002` Índice `DOCS/adr/README.md` no incluye `ADR-0033` \| `AEO-TASK-0019` (ADRs) \| `AEO-TASK-0019` (ADR-1002) \| `ADR-1002` \| `ARCHITECTURE/TO_BE.md`, `DECISIONS/ADR-1002-...md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:60` | \| `GAP-0002` Índice `DOCS/adr/README.md` no incluye `ADR-0033` \| `AEO-TASK-0019` (ADRs) \| `AEO-TASK-0019` (ADR-1002) \| `ADR-1002` \| `ARCHITECTURE/TO_BE.md`, `DECISIONS/ADR-1002-...md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:72` | \| `GAP-0016` Builders de auditoría pueden carecer de integración \| `AEO-TASK-0016`, `AEO-TASK-0019` \| `AEO-TASK-0022` (pruebas) \| `ADR-1002`, `ADR-1003` \| `ARCHITECTURE/OBSERVABILITY.md`, `SCHEMAS/memory/audit.v1.schema.json` \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:33` | \| `AEO-REQ-0011` Arquitectura objetivo \| `AEO-TASK-0010` (planificación), `AEO-TASK-0011`, `AEO-TASK-0012`, `AEO-TASK-0013`, `AEO-TASK-0014`, `AEO-TASK-0015`, `AEO-TASK-0016`, `AEO-TASK-0017`, `AEO-TASK-0018`, `AEO-TASK-0019` \| `AEO-TASK-0019` (ADRs; aprobación del propietario pendiente) \| `ADR-1002` (propuesta) \| `ARCHITECTURE/TO_BE.md`, `ARCHITECTURE/COMPONENTS.md`, `ARCHITECTURE/FLOWS.md`, `ARCHITECTURE/MEMORY.md`, `ARCHITECTURE/ORCHESTRATION.md`, `ARCHITECTURE/OBSERVABILITY.md`, `ARCHITECTURE/GOVERNANCE.md`, `ARCHITECTURE/INTEGRATION.md`, `DECISIONS/ADR-1002`..`ADR-1005`, commit `ef5f4ae` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:33` | \| `AEO-REQ-0011` Arquitectura objetivo \| `AEO-TASK-0010` (planificación), `AEO-TASK-0011`, `AEO-TASK-0012`, `AEO-TASK-0013`, `AEO-TASK-0014`, `AEO-TASK-0015`, `AEO-TASK-0016`, `AEO-TASK-0017`, `AEO-TASK-0018`, `AEO-TASK-0019` \| `AEO-TASK-0019` (ADRs; aprobación del propietario pendiente) \| `ADR-1002` (propuesta) \| `ARCHITECTURE/TO_BE.md`, `ARCHITECTURE/COMPONENTS.md`, `ARCHITECTURE/FLOWS.md`, `ARCHITECTURE/MEMORY.md`, `ARCHITECTURE/ORCHESTRATION.md`, `ARCHITECTURE/OBSERVABILITY.md`, `ARCHITECTURE/GOVERNANCE.md`, `ARCHITECTURE/INTEGRATION.md`, `DECISIONS/ADR-1002`..`ADR-1005`, commit `ef5f4ae` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:35` | \| `AEO-REQ-0013` Estrategia de pruebas y trazabilidad \| `AEO-TASK-0022`, `AEO-TASK-0024` (auditoría y estados D2) \| `AEO-TASK-0022`, `AEO-TASK-0024` \| `ADR-1002` (propuesta) \| `REGISTERS/TEST-STRATEGY.md`, `REGISTERS/ID-AUDIT.md`, commit `ef5f4ae` \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:46` | - `TASK-0010` a `TASK-0022` se completaron con el cierre de D1 (`ef5f4ae`): arquitectura objetivo, documentos C1-C9, `ADR-1002` a `ADR-1005`, `SDD-P0`, backlog P0 y estrategia de pruebas. Las ADRs siguen `Proposed`; la aprobación del propietario está pendiente. |
| reference | `REGISTERS/TRACEABILITY.md:85` | \| `REQ-0011` \| Aprobación del propietario de la arquitectura D1 y de `ADR-1002` a `ADR-1005` \| `TASK-0019` \| Propietario \| |
| reference | `SESSIONS/AEO-SES-D1-0001-CONTINUITY.md:183` | 2. ¿Aprueba las ADRs de decisiones arquitectónicas D1 (ADR-1002 a ADR-1005)? |
| reference | `SESSIONS/AEO-SES-D1-0001.md:50` | \| D1-11 \| Crear ADRs de decisiones arquitectónicas D1 (ADR-1002 a ADR-1005) \| Pendiente \| |
| reference | `STATUS.md:35` | \| D1 entrega ADR-1002 a ADR-1005 en estado `Proposed` \| Commit `ef5f4ae`; `DECISIONS/` \| VERIFIED \| |
| reference | `STATUS.md:72` | - Aprobacion de G2/G3 y de las ADRs D1 (`ADR-1002` a `ADR-1005` siguen `Proposed`). |
| reference | `STATUS.md:91` | \| `ADR-1002` \| Arquitectura objetivo AEO: Engineering Control Plane \| Proposed (D1) — pendiente del propietario \| |

### `ADR-1003` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `DECISIONS/ADR-1003-memory-model-subordinated.md:1` | # ADR-1003 — Modelo de memoria: subordinada, no fuente de verdad |
| reference | `ARCHITECTURE/SDD-P0.md:11` | \| Depende de \| ADR-1002, ADR-1003, ADR-1004, ADR-1005 \| |
| reference | `ARCHITECTURE/TO_BE.md:259` | \| ADR-1003 \| Modelo de memoria: versión en Git + memoria auxiliar subordinada \| Proposed (D1) \| Evitar dos fuentes de verdad, memoria como recuperación \| |
| reference | `DECISIONS/ADR-1002-architecture-objective-engineering-control-plane.md:68` | - ADR-1003: Modelo de memoria (subordinada, no fuente de verdad) — propuesta, depende de ADR-1002. |
| reference | `DECISIONS/ADR-1003-memory-model-subordinated.md:5` | \| ID \| ADR-1003 \| |
| reference | `DECISIONS/ADR-1003-memory-model-subordinated.md:58` | - ADR-1001: Fundación documental (Markdown-first) — aceptada, ADR-1003 es coherente. |
| reference | `DECISIONS/ADR-1004-integration-opencode-harness.md:53` | - ADR-1003: Modelo de memoria — no afectado por la elección de harness. |
| reference | `DECISIONS/ADR-1005-product-strategy-p0-first.md:71` | - ADR-1003: Modelo de memoria — P0 usa memoria canónica y de sesión, no Experience Memory avanzada. |
| reference | `REGISTERS/TASKS.md:316` | \| Evidencia \| Commit `ef5f4ae` — `ARCHITECTURE/MEMORY.md`, `ADR-1003` \| |
| reference | `REGISTERS/TASKS.md:415` | **Criterios de finalizacion:** ADR-1002 (arquitectura objetivo), ADR-1003 (modelo de memoria), ADR-1004 (integración OpenCode), ADR-1005 (estrategia P0) creadas y en estado Proposed pendiente de aprobación del propietario. |
| reference | `REGISTERS/TEST-STRATEGY.md:61` | \| `GAP-0005` Memoria no versionada con limitaciones (17 hallazgos `REPORTED`) \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md`, `REGISTERS/EVIDENCE.md` (`AEO-EVD-0004`) \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:62` | \| `GAP-0006` `--scope` no enruta ni filtra stores \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:63` | \| `GAP-0007` `--supersedes` aceptado pero no crea relación \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:64` | \| `GAP-0008` `--related` no crea relación bidireccional \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:65` | \| `GAP-0009` `update`, `link`, `supersede`, `gc` no emiten eventos de ledger \| `AEO-TASK-0014`, `AEO-TASK-0016` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:66` | \| `GAP-0010` `gc` puede borrar físicamente \| `AEO-TASK-0014`, `AEO-TASK-0017` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md`, `ARCHITECTURE/GOVERNANCE.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:67` | \| `GAP-0011` MCP de memoria no resuelve ruta AEO \| `AEO-TASK-0014`, `AEO-TASK-0018` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003`, `ADR-1004` \| `ARCHITECTURE/MEMORY.md`, `ARCHITECTURE/INTEGRATION.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:68` | \| `GAP-0012` Comandos de memoria inician store global en lectura \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:69` | \| `GAP-0013` `memory get` no requiere `--project` \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:70` | \| `GAP-0014` `query.schema.json` no incluye tipos `session` ni `prompt` \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md`, `SCHEMAS/memory/query.schema.json` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:71` | \| `GAP-0015` `result.schema.json` diferencias respecto a salidas del engine \| `AEO-TASK-0014`, `AEO-TASK-0022` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md`, `SCHEMAS/memory/result.schema.json` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:72` | \| `GAP-0016` Builders de auditoría pueden carecer de integración \| `AEO-TASK-0016`, `AEO-TASK-0019` \| `AEO-TASK-0022` (pruebas) \| `ADR-1002`, `ADR-1003` \| `ARCHITECTURE/OBSERVABILITY.md`, `SCHEMAS/memory/audit.v1.schema.json` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:73` | \| `GAP-0017` `memory_search`/`memory_save` de MCP con limitaciones \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:74` | \| `GAP-0018` Conflictos de `memory add` pueden producir errores \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:75` | \| `GAP-0019` Test de lock puede referirse a ruta antigua \| `AEO-TASK-0022` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `TESTS/test_memory_locking.py` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:76` | \| `GAP-0020` `ttl_days` no completamente expuesto \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:77` | \| `GAP-0021` Los tags pueden actualizarse por `topic_key` \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |
| reference | `STATUS.md:92` | \| `ADR-1003` \| Modelo de memoria subordinado, no fuente de verdad \| Proposed (D1) — pendiente del propietario \| |

### `ADR-1004` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `DECISIONS/ADR-1004-integration-opencode-harness.md:1` | # ADR-1004 — Integración con OpenCode como harness inicial |
| reference | `ARCHITECTURE/SDD-P0.md:11` | \| Depende de \| ADR-1002, ADR-1003, ADR-1004, ADR-1005 \| |
| reference | `ARCHITECTURE/TO_BE.md:260` | \| ADR-1004 \| Integración con OpenCode como harness inicial \| Proposed (D1) \| Reutilizar harness existente, adaptadores para otros \| |
| reference | `DECISIONS/ADR-1002-architecture-objective-engineering-control-plane.md:69` | - ADR-1004: Integración con OpenCode como harness inicial — propuesta, depende de ADR-1002. |
| reference | `DECISIONS/ADR-1003-memory-model-subordinated.md:60` | - ADR-1004: Integración con OpenCode — no afecta al modelo de memoria. |
| reference | `DECISIONS/ADR-1004-integration-opencode-harness.md:5` | \| ID \| ADR-1004 \| |
| reference | `DECISIONS/ADR-1004-integration-opencode-harness.md:42` | - Otros harnesses requieren adaptadores gobernados (ADR-1004 define la interfaz común, no los adaptadores individuales). |
| reference | `DECISIONS/ADR-1005-product-strategy-p0-first.md:72` | - ADR-1004: Integración con OpenCode — P0 usa OpenCode como harness inicial. |
| reference | `REGISTERS/TASKS.md:392` | \| Evidencia \| Commit `ef5f4ae` — `ARCHITECTURE/INTEGRATION.md`, `ADR-1004` \| |
| reference | `REGISTERS/TASKS.md:415` | **Criterios de finalizacion:** ADR-1002 (arquitectura objetivo), ADR-1003 (modelo de memoria), ADR-1004 (integración OpenCode), ADR-1005 (estrategia P0) creadas y en estado Proposed pendiente de aprobación del propietario. |
| reference | `REGISTERS/TEST-STRATEGY.md:67` | \| `GAP-0011` MCP de memoria no resuelve ruta AEO \| `AEO-TASK-0014`, `AEO-TASK-0018` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003`, `ADR-1004` \| `ARCHITECTURE/MEMORY.md`, `ARCHITECTURE/INTEGRATION.md` \| Proposed \| |
| reference | `STATUS.md:93` | \| `ADR-1004` \| Integracion con OpenCode como harness inicial \| Proposed (D1) — pendiente del propietario \| |

### `ADR-1005` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `DECISIONS/ADR-1005-product-strategy-p0-first.md:1` | # ADR-1005 — Estrategia de producto: construir verticalmente (P0 primero) |
| reference | `ARCHITECTURE/ROADMAP.md:71` | - Entregables: `ARCHITECTURE/TO_BE.md`, `COMPONENTS.md`, `FLOWS.md`, `MEMORY.md`, `ORCHESTRATION.md`, `OBSERVABILITY.md`, `GOVERNANCE.md`, `INTEGRATION.md`, `SDD-P0.md`; `ADR-1002` a `ADR-1005`; `REGISTERS/BACKLOG-P0.md` y `REGISTERS/TEST-STRATEGY.md`. |
| reference | `ARCHITECTURE/ROADMAP.md:80` | - C1-C9 no se elevan por esta entrega. `ADR-1002` a `ADR-1005` siguen `Proposed` (pendiente del propietario). |
| reference | `ARCHITECTURE/SDD-P0.md:11` | \| Depende de \| ADR-1002, ADR-1003, ADR-1004, ADR-1005 \| |
| reference | `ARCHITECTURE/TO_BE.md:261` | \| ADR-1005 \| Estrategia de producto: construir verticalmente (P0 primero) \| Proposed (D1) \| Entregar valor temprano, evitar sobreingeniería \| |
| reference | `DECISIONS/ADR-1002-architecture-objective-engineering-control-plane.md:70` | - ADR-1005: Estrategia de producto: construir verticalmente (P0 primero) — propuesta, depende de ADR-1002. |
| reference | `DECISIONS/ADR-1004-integration-opencode-harness.md:54` | - ADR-1005: Estrategia de producto P0 — usa OpenCode como harness para el recorrido P0. |
| reference | `DECISIONS/ADR-1005-product-strategy-p0-first.md:5` | \| ID \| ADR-1005 \| |
| reference | `DECISIONS/ADR-1005-product-strategy-p0-first.md:70` | - ADR-1002: Arquitectura objetivo — define las nueve capacidades; ADR-1005 selecciona cuáles construir primero. |
| reference | `DECISIONS/ADR-1005-product-strategy-p0-first.md:73` | - ADR-1005: Esta decisión define el alcance de P0. |
| reference | `REGISTERS/REQUIREMENTS.md:252` | \| Decision \| `ADR-1005` (propuesta) \| |
| reference | `REGISTERS/TASKS.md:411` | \| Evidencia \| Commit `ef5f4ae` — `ADR-1002` a `ADR-1005` (estado `Proposed`, pendientes del propietario) \| |
| reference | `REGISTERS/TASKS.md:415` | **Criterios de finalizacion:** ADR-1002 (arquitectura objetivo), ADR-1003 (modelo de memoria), ADR-1004 (integración OpenCode), ADR-1005 (estrategia P0) creadas y en estado Proposed pendiente de aprobación del propietario. |
| reference | `REGISTERS/TEST-STRATEGY.md:55` | \| `REQ-0012` Primer recorrido P0 \| `AEO-TASK-0020` (SDD-P0), `AEO-TASK-0021` (backlog) \| `AEO-TASK-0022` (pruebas) \| `ADR-1005` \| `ARCHITECTURE/SDD-P0.md`, `REGISTERS/BACKLOG-P0.md` \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:33` | \| `AEO-REQ-0011` Arquitectura objetivo \| `AEO-TASK-0010` (planificación), `AEO-TASK-0011`, `AEO-TASK-0012`, `AEO-TASK-0013`, `AEO-TASK-0014`, `AEO-TASK-0015`, `AEO-TASK-0016`, `AEO-TASK-0017`, `AEO-TASK-0018`, `AEO-TASK-0019` \| `AEO-TASK-0019` (ADRs; aprobación del propietario pendiente) \| `ADR-1002` (propuesta) \| `ARCHITECTURE/TO_BE.md`, `ARCHITECTURE/COMPONENTS.md`, `ARCHITECTURE/FLOWS.md`, `ARCHITECTURE/MEMORY.md`, `ARCHITECTURE/ORCHESTRATION.md`, `ARCHITECTURE/OBSERVABILITY.md`, `ARCHITECTURE/GOVERNANCE.md`, `ARCHITECTURE/INTEGRATION.md`, `DECISIONS/ADR-1002`..`ADR-1005`, commit `ef5f4ae` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:34` | \| `AEO-REQ-0012` Primer recorrido P0 \| `AEO-TASK-0020` (SDD), `AEO-TASK-0021` (backlog), `AEO-TASK-0023` (piloto P0.1), `AEO-TASK-0025` (merge del PR #128 y destino de `6c9a87b`; Blocked), `AEO-TASK-0026` (Completed), `AEO-TASK-0028` (Completed) \| `AEO-TASK-0022` (pruebas), `AEO-TASK-0024` (auditoría reproducible) \| `ADR-1005` (propuesta) \| `ARCHITECTURE/SDD-P0.md`, `REGISTERS/BACKLOG-P0.md`, `REGISTERS/ID-AUDIT.md`, `AEO-EVD-0009`, `AEO-EVD-0010`, `AEO-EVD-0011`, `AEO-EVD-0012`, `AEO-EVD-0013`, commit `ef5f4ae` \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:46` | - `TASK-0010` a `TASK-0022` se completaron con el cierre de D1 (`ef5f4ae`): arquitectura objetivo, documentos C1-C9, `ADR-1002` a `ADR-1005`, `SDD-P0`, backlog P0 y estrategia de pruebas. Las ADRs siguen `Proposed`; la aprobación del propietario está pendiente. |
| reference | `REGISTERS/TRACEABILITY.md:85` | \| `REQ-0011` \| Aprobación del propietario de la arquitectura D1 y de `ADR-1002` a `ADR-1005` \| `TASK-0019` \| Propietario \| |
| reference | `SESSIONS/AEO-SES-D1-0001-CONTINUITY.md:183` | 2. ¿Aprueba las ADRs de decisiones arquitectónicas D1 (ADR-1002 a ADR-1005)? |
| reference | `SESSIONS/AEO-SES-D1-0001.md:50` | \| D1-11 \| Crear ADRs de decisiones arquitectónicas D1 (ADR-1002 a ADR-1005) \| Pendiente \| |
| reference | `STATUS.md:35` | \| D1 entrega ADR-1002 a ADR-1005 en estado `Proposed` \| Commit `ef5f4ae`; `DECISIONS/` \| VERIFIED \| |
| reference | `STATUS.md:72` | - Aprobacion de G2/G3 y de las ADRs D1 (`ADR-1002` a `ADR-1005` siguen `Proposed`). |
| reference | `STATUS.md:94` | \| `ADR-1005` \| Estrategia de producto: construir verticalmente (P0 primero) \| Proposed (D1) — pendiente del propietario \| |

### `CMD-0001` — EXTERNAL

Notas: Comando del registro COMMANDS/commands.json (fuera de AEO)

| Tipo | Archivo:línea | Texto |
|---|---|---|
| reference | `ARCHITECTURE/AS_IS.md:68` | \| Interface de comandos \| `COMMANDS/commands.json` \| Existe, `CMD-0001` (init) \| VERIFIED \| |
| reference | `REGISTERS/EVIDENCE.md:463` | \| L \| Externas: `ADR-0001` (1 ref, `DECISIONS/README.md:15`; origen `DOCS/ADR-0001-python-reference-implementation.json` existe), `ADR-0033` (5 refs; origen `DOCS/ADR-0033-trace-command-contract.json` existe), `CMD-0001` (`ARCHITECTURE/AS_IS.md:68`; `COMMANDS/commands.json` contiene init/CMD-0001), `MEM-0001` (10 refs en EVD-0008; origen store global `PRJ-GLOBAL`, escritura no autorizada REPORTED; existencia actual en store NOT VERIFIED, no consultada) \| `REGISTERS/ID-AUDIT.md`, sección 7; `COMMANDS/commands.json` \| VERIFIED (archivos); NOT VERIFIED (store MEM-0001) \| |
| reference | `REGISTERS/EVIDENCE.md:463` | \| L \| Externas: `ADR-0001` (1 ref, `DECISIONS/README.md:15`; origen `DOCS/ADR-0001-python-reference-implementation.json` existe), `ADR-0033` (5 refs; origen `DOCS/ADR-0033-trace-command-contract.json` existe), `CMD-0001` (`ARCHITECTURE/AS_IS.md:68`; `COMMANDS/commands.json` contiene init/CMD-0001), `MEM-0001` (10 refs en EVD-0008; origen store global `PRJ-GLOBAL`, escritura no autorizada REPORTED; existencia actual en store NOT VERIFIED, no consultada) \| `REGISTERS/ID-AUDIT.md`, sección 7; `COMMANDS/commands.json` \| VERIFIED (archivos); NOT VERIFIED (store MEM-0001) \| |

### `EVD-0001` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/EVIDENCE.md:47` | ## AEO-EVD-0001 — Preflight de Puerta A |
| index | `REGISTERS/EVIDENCE.md:24` | \| `AEO-EVD-0001` \| Preflight de Puerta A \| VERIFIED \| PASS \| |
| reference | `DECISIONS/ADR-1001-documentation-continuity-foundation.md:112` | - `AEO-EVD-0001`: preflight de Puerta A. |
| reference | `DECISIONS/ADR-1001-documentation-continuity-foundation.md:135` | - Evidencias: `AEO-EVD-0001`..`AEO-EVD-0005`. |
| reference | `REGISTERS/REQUIREMENTS.md:30` | \| Evidencia \| `AEO-EVD-0001`, `AEO-EVD-0002`, `AEO-EVD-0003` \| |
| reference | `REGISTERS/REQUIREMENTS.md:118` | \| Evidencia \| `AEO-EVD-0001`, `AEO-EVD-0003` \| |
| reference | `REGISTERS/REQUIREMENTS.md:300` | \| Evidencia \| `AEO-EVD-0001`, `AEO-EVD-0003` \| |
| reference | `REGISTERS/TASKS.md:67` | \| Evidencia \| `AEO-EVD-0001` \| |
| reference | `REGISTERS/TRACEABILITY.md:23` | \| `AEO-REQ-0001` Seguimiento versionado \| `AEO-TASK-0001`, `AEO-TASK-0002`, `AEO-TASK-0009` \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0001`, `AEO-EVD-0002`, `AEO-EVD-0003`, `AEO-EVD-0007` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:27` | \| `AEO-REQ-0005` Gobernanza \| `AEO-TASK-0001`, `AEO-TASK-0002`, `AEO-TASK-0004`, `AEO-TASK-0025` (Blocked), `AEO-TASK-0026` (Completed) \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0001`, `AEO-EVD-0003`, `AEO-EVD-0011`, `AEO-EVD-0013` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:32` | \| `AEO-REQ-0010` Descubribilidad \| `AEO-TASK-0002`, `AEO-TASK-0008` (propuesta) \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0001`, `AEO-EVD-0003` \| In Progress \| |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:37` | \| Worktree aislado desde la base aprobada \| `AEO-EVD-0001` \| VERIFIED \| |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:76` | \| `AEO-EVD-0001` \| Preflight de Puerta A: base correcta y rama libre \| VERIFIED \| |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:142` | **Versionar el commit de cierre del parche documental** (autorizado y ejecutado). Debe revisar: inventario de 36 archivos, `STATUS.md`, `AEO-EVD-0001`..`AEO-EVD-0007`, matriz de trazabilidad, riesgos, autorizaciones y este paquete. Pueden aprobarse, corregirse o rechazarse los cambios. No se inicia D0 ni se publica nada sin autorizacion explicita y separada. |
| reference | `SESSIONS/AEO-SES-0001.md:65` | \| `AEO-EVD-0001` \| Preflight y base correcta \| VERIFIED \| |
| reference | `SESSIONS/AEO-SES-0001.md:134` | 3. Revisar `REGISTERS/EVIDENCE.md` (`AEO-EVD-0001`..`AEO-EVD-0007`). |
| reference | `SESSIONS/INDEX.md:20` | \| `AEO-SES-0001` \| 2026-12-10 \| PRE-D0 \| Creacion y validacion del sistema documental \| Cerrada \| `AEO-EVD-0001`, `AEO-EVD-0002`, `AEO-EVD-0003`, `AEO-EVD-0006`, `AEO-EVD-0007` \| |
| reference | `STATUS.md:141` | 3. Revisar `REGISTERS/ID-AUDIT.md` (REGISTERS/ID-AUDIT.md) y `REGISTERS/EVIDENCE.md` (REGISTERS/EVIDENCE.md) (`AEO-EVD-0001`..`AEO-EVD-0013`). |

### `EVD-0002` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/EVIDENCE.md:79` | ## AEO-EVD-0002 — Validacion MANAGED de AEO |
| index | `REGISTERS/EVIDENCE.md:25` | \| `AEO-EVD-0002` \| Validacion MANAGED de AEO \| VERIFIED \| PASS \| |
| reference | `ARCHITECTURE/AS_IS.md:139` | - `AEO-EVD-0002` — Validación MANAGED de AEO (VERIFIED). |
| reference | `ARCHITECTURE/GAPS.md:75` | - `AEO-EVD-0002` — Validación MANAGED de AEO (VERIFIED). |
| reference | `GOVERNANCE/VALIDATION.md:65` | Se registra en `REGISTERS/EVIDENCE.md` (`AEO-EVD-0002`) y se referencia desde `STATUS.md`. La re-ejecucion sobre el estado corregido se registra en `AEO-EVD-0006`. |
| reference | `REGISTERS/REQUIREMENTS.md:30` | \| Evidencia \| `AEO-EVD-0001`, `AEO-EVD-0002`, `AEO-EVD-0003` \| |
| reference | `REGISTERS/REQUIREMENTS.md:140` | \| Evidencia \| `AEO-EVD-0002` \| |
| reference | `REGISTERS/REQUIREMENTS.md:162` | \| Evidencia \| `AEO-EVD-0002`, `AEO-EVD-0004` \| |
| reference | `REGISTERS/TASKS.md:105` | \| Evidencia \| `AEO-EVD-0002` \| |
| reference | `REGISTERS/TRACEABILITY.md:23` | \| `AEO-REQ-0001` Seguimiento versionado \| `AEO-TASK-0001`, `AEO-TASK-0002`, `AEO-TASK-0009` \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0001`, `AEO-EVD-0002`, `AEO-EVD-0003`, `AEO-EVD-0007` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:28` | \| `AEO-REQ-0006` Validacion MANAGED \| `AEO-TASK-0002`, `AEO-TASK-0003` \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0002`, `AEO-EVD-0006` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:29` | \| `AEO-REQ-0007` Clasificacion epistemica \| `AEO-TASK-0002` \| `AEO-TASK-0005`, `AEO-TASK-0007` (D0, completado) \| `ADR-1001` \| `AEO-EVD-0002`, `AEO-EVD-0004`, `AEO-EVD-0006` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:41` | - `TASK-0003` ejecuto la validacion MANAGED y produjo `AEO-EVD-0002`. |
| reference | `REGISTERS/TRACEABILITY.md:67` | \| `REQ-0001` \| Criterio 1: existe `DOCS/initiatives/AEO/` con `PROJECT.json` valido \| `AEO-EVD-0002`, `AEO-EVD-0003` \| El requisito global sigue `In Progress` hasta la revision del propietario \| |
| reference | `REGISTERS/TRACEABILITY.md:69` | \| `REQ-0006` \| Criterio 3: `se validate --project` PASS \| `AEO-EVD-0002` \| PASS registrado el 2026-12-10; el requisito global sigue `In Progress` \| |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:38` | \| `PROJECT.json` MANAGED valido \| `AEO-EVD-0002` \| VERIFIED \| |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:39` | \| Validacion `se validate --project` PASS \| `AEO-EVD-0002`, `AEO-EVD-0006` \| VERIFIED \| |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:77` | \| `AEO-EVD-0002` \| Validacion MANAGED PASS \| VERIFIED \| |
| reference | `SESSIONS/AEO-SES-0001.md:66` | \| `AEO-EVD-0002` \| Validacion MANAGED \| VERIFIED \| |
| reference | `SESSIONS/AEO-SES-D0-0001-CONTINUITY.md:68` | \| `AEO-EVD-0002` \| Validación MANAGED de AEO \| VERIFIED \| |
| reference | `SESSIONS/AEO-SES-D0-0001.md:81` | \| `AEO-EVD-0002` \| Validación MANAGED de AEO \| VERIFIED \| |
| reference | `SESSIONS/AEO-SES-D0-0001.md:145` | - `REGISTERS/EVIDENCE.md` (`AEO-EVD-0002`, `AEO-EVD-0004`) |
| reference | `SESSIONS/AEO-SES-D1-0001-CONTINUITY.md:73` | \| `AEO-EVD-0002` \| Validación MANAGED de AEO \| VERIFIED \| |
| reference | `SESSIONS/AEO-SES-D1-0001.md:98` | \| `AEO-EVD-0002` \| Validación MANAGED de AEO \| VERIFIED \| |
| reference | `SESSIONS/AEO-SES-D1-0001.md:167` | - `REGISTERS/EVIDENCE.md` (`AEO-EVD-0002`, `AEO-EVD-0004`, `AEO-EVD-0007`) |
| reference | `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:83` | \| `AEO-EVD-0002` \| Validacion MANAGED de AEO \| VERIFIED \| |
| reference | `SESSIONS/AEO-SES-D2-0001.md:145` | \| `AEO-EVD-0002` \| Validación MANAGED de AEO \| VERIFIED \| |
| reference | `SESSIONS/INDEX.md:20` | \| `AEO-SES-0001` \| 2026-12-10 \| PRE-D0 \| Creacion y validacion del sistema documental \| Cerrada \| `AEO-EVD-0001`, `AEO-EVD-0002`, `AEO-EVD-0003`, `AEO-EVD-0006`, `AEO-EVD-0007` \| |
| reference | `SESSIONS/INDEX.md:21` | \| `AEO-SES-D0-0001` \| 2026-12-10 \| D0 \| Diagnostico AS-IS de AEO \| Cerrada (diagnostico completado) \| `AEO-EVD-0002`, `AEO-EVD-0004` \| |
| reference | `SESSIONS/INDEX.md:22` | \| `AEO-SES-D1-0001` \| 2026-12-10 \| D1 \| Diseno objetivo y diseno de implementacion \| Cerrada (commit ef5f4ae) \| `AEO-EVD-0002` \| |
| reference | `SESSIONS/INDEX.md:23` | \| `AEO-SES-D2-0001` \| 2026-12-11 \| D2 \| Piloto P0.1: orquestacion minima funcional \| Cierre técnico/documental local completado — cierre formal D2 pendiente del propietario \| `AEO-EVD-0002`, `AEO-EVD-0004`, `AEO-EVD-0007`, `AEO-EVD-0009`, `AEO-EVD-0010`; informe `REGISTERS/ID-AUDIT.md` (../REGISTERS/ID-AUDIT.md) \| |

### `EVD-0003` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/EVIDENCE.md:103` | ## AEO-EVD-0003 — Inventario de creacion y estado Git |
| index | `REGISTERS/EVIDENCE.md:26` | \| `AEO-EVD-0003` \| Inventario de creacion y estado Git \| VERIFIED \| PASS \| |
| reference | `DECISIONS/ADR-1001-documentation-continuity-foundation.md:113` | - `AEO-EVD-0003`: inventario de creacion y estado Git. |
| reference | `REGISTERS/REQUIREMENTS.md:30` | \| Evidencia \| `AEO-EVD-0001`, `AEO-EVD-0002`, `AEO-EVD-0003` \| |
| reference | `REGISTERS/REQUIREMENTS.md:52` | \| Evidencia \| `AEO-EVD-0003` \| |
| reference | `REGISTERS/REQUIREMENTS.md:74` | \| Evidencia \| `AEO-EVD-0003`, `AEO-EVD-0009` \| |
| reference | `REGISTERS/REQUIREMENTS.md:118` | \| Evidencia \| `AEO-EVD-0001`, `AEO-EVD-0003` \| |
| reference | `REGISTERS/REQUIREMENTS.md:206` | \| Evidencia \| `AEO-EVD-0003` \| |
| reference | `REGISTERS/REQUIREMENTS.md:300` | \| Evidencia \| `AEO-EVD-0001`, `AEO-EVD-0003` \| |
| reference | `REGISTERS/TASKS.md:86` | \| Evidencia \| `AEO-EVD-0003` \| |
| reference | `REGISTERS/TASKS.md:124` | \| Evidencia \| `AEO-EVD-0003` \| |
| reference | `REGISTERS/TRACEABILITY.md:23` | \| `AEO-REQ-0001` Seguimiento versionado \| `AEO-TASK-0001`, `AEO-TASK-0002`, `AEO-TASK-0009` \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0001`, `AEO-EVD-0002`, `AEO-EVD-0003`, `AEO-EVD-0007` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:24` | \| `AEO-REQ-0002` Continuidad \| `AEO-TASK-0004` \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0003` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:25` | \| `AEO-REQ-0003` Trazabilidad \| `AEO-TASK-0002`, `AEO-TASK-0004` \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0003`, `AEO-EVD-0006`, `AEO-EVD-0009` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:27` | \| `AEO-REQ-0005` Gobernanza \| `AEO-TASK-0001`, `AEO-TASK-0002`, `AEO-TASK-0004`, `AEO-TASK-0025` (Blocked), `AEO-TASK-0026` (Completed) \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0001`, `AEO-EVD-0003`, `AEO-EVD-0011`, `AEO-EVD-0013` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:31` | \| `AEO-REQ-0009` Markdown-first \| `AEO-TASK-0002` \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0003`, `AEO-EVD-0006` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:32` | \| `AEO-REQ-0010` Descubribilidad \| `AEO-TASK-0002`, `AEO-TASK-0008` (propuesta) \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0001`, `AEO-EVD-0003` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:67` | \| `REQ-0001` \| Criterio 1: existe `DOCS/initiatives/AEO/` con `PROJECT.json` valido \| `AEO-EVD-0002`, `AEO-EVD-0003` \| El requisito global sigue `In Progress` hasta la revision del propietario \| |
| reference | `REGISTERS/TRACEABILITY.md:70` | \| `REQ-0009` \| Criterios 1-2: sin colecciones JSON; `PROJECT.json` unico JSON \| `AEO-EVD-0003` \| Cumplido en PRE-D0 \| |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:40` | \| 36 archivos bajo `DOCS/initiatives/AEO/` \| `AEO-EVD-0003`, `AEO-EVD-0006` \| VERIFIED \| |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:41` | \| `ADR-1001` registrada y `Accepted` como decision \| `AEO-EVD-0003` \| VERIFIED \| |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:42` | \| Sesion inicial y este paquete de continuidad \| `AEO-EVD-0003`, `AEO-EVD-0006` \| VERIFIED \| |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:78` | \| `AEO-EVD-0003` \| Inventario inicial de 35 archivos y estado Git \| VERIFIED \| |
| reference | `SESSIONS/AEO-SES-0001.md:51` | **Creados:** 35 archivos iniciales bajo `DOCS/initiatives/AEO/` (ver inventario en `AEO-EVD-0003`) y, en el saneamiento, `SESSIONS/AEO-SES-0001-CONTINUITY.md` (36 archivos en total). |
| reference | `SESSIONS/AEO-SES-0001.md:67` | \| `AEO-EVD-0003` \| Inventario y estado Git \| VERIFIED \| |
| reference | `SESSIONS/INDEX.md:20` | \| `AEO-SES-0001` \| 2026-12-10 \| PRE-D0 \| Creacion y validacion del sistema documental \| Cerrada \| `AEO-EVD-0001`, `AEO-EVD-0002`, `AEO-EVD-0003`, `AEO-EVD-0006`, `AEO-EVD-0007` \| |

### `EVD-0004` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/EVIDENCE.md:122` | ## AEO-EVD-0004 — Auditoria estatica de memoria (informe del propietario) |
| index | `REGISTERS/EVIDENCE.md:27` | \| `AEO-EVD-0004` \| Auditoria estatica de memoria (informe del propietario) \| REPORTED \| 17 hallazgos \| |
| reference | `ARCHITECTURE/AS_IS.md:138` | - `AEO-EVD-0004` — Informe de auditoría de memoria original (REPORTED). |
| reference | `ARCHITECTURE/GAPS.md:22` | \| GAP-0005 \| Memoria no versionada con limitaciones conocidas (17 hallazgos `REPORTED`) \| Pérdida de contexto si se usa memoria como archivo; decisiones sin respaldo versionado \| `AEO-EVD-0004`; `MEMORY_PROTOCOL.md` \| REPORTED \| High \| Memoria de ingeniería \| |
| reference | `ARCHITECTURE/GAPS.md:74` | - `AEO-EVD-0004` — Informe de auditoría de memoria original (REPORTED). |
| reference | `ARCHITECTURE/MEMORY.md:69` | - La memoria auxiliar (`se memory`) no es versionada y tiene limitaciones conocidas (17 hallazgos de `AEO-EVD-0004`; `AEO-EVD-0008` registra una escritura no autorizada durante PRE-D0). |
| reference | `ARCHITECTURE/ROADMAP.md:64` | - Auditoria de memoria revalidada: 17 hallazgos contra codigo y pruebas (`AEO-EVD-0004`). |
| reference | `DECISIONS/ADR-1001-documentation-continuity-foundation.md:114` | - `AEO-EVD-0004`: auditoria de memoria `REPORTED`. |
| reference | `DECISIONS/ADR-1003-memory-model-subordinated.md:14` | D0 identificó 17 hallazgos de memoria (`AEO-EVD-0004`, REPORTED) sobre limitaciones de `se memory`: no versionada, `--scope` no enruta, `--supersedes` no crea relaciones, `--related` no es bidireccional, `gc` puede borrar físicamente, MCP no resuelve ruta AEO, comandos pueden inicializar store global en lectura, etc. |
| reference | `GOVERNANCE/MEMORY_PROTOCOL.md:34` | Estas limitaciones se conservan como `REPORTED` hasta su revalidacion en D0 (`AEO-EVD-0004`, `AEO-TASK-0007`). |
| reference | `REGISTERS/EVIDENCE.md:374` | **Lectura de la afirmación C:** el informe D2 original contó como no definidas las referencias que no aparecían en encabezados `## ID — Título`; el auditor reproducible reconoce además el campo `ID canonico`, las tablas de registro y el prefijo `AEO-`. La afirmación de 280 huérfanas no es reproducible y queda retractada. No se eleva a `VERIFIED` el informe D2 original ni `AEO-EVD-0004`. |
| reference | `REGISTERS/REQUIREMENTS.md:96` | \| Evidencia \| `AEO-EVD-0004` \| |
| reference | `REGISTERS/REQUIREMENTS.md:162` | \| Evidencia \| `AEO-EVD-0002`, `AEO-EVD-0004` \| |
| reference | `REGISTERS/REQUIREMENTS.md:184` | \| Evidencia \| `AEO-EVD-0004` \| |
| reference | `REGISTERS/REQUIREMENTS.md:191` | 1. El informe esta versionado en `REGISTERS/EVIDENCE.md` como `AEO-EVD-0004`. |
| reference | `REGISTERS/RISKS.md:58` | **Responsable:** Coordinator / Analyst. **Estado:** Open. **Evidencia:** `AEO-EVD-0004`. |
| reference | `REGISTERS/TASKS.md:185` | \| Evidencia \| `AEO-EVD-0004` (17 hallazgos revalidados contra código y pruebas; clasificación VERIFIED/REPORTED por hallazgo) \| |
| reference | `REGISTERS/TEST-STRATEGY.md:61` | \| `GAP-0005` Memoria no versionada con limitaciones (17 hallazgos `REPORTED`) \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md`, `REGISTERS/EVIDENCE.md` (`AEO-EVD-0004`) \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:26` | \| `AEO-REQ-0004` Memoria auxiliar \| `AEO-TASK-0002` \| `AEO-TASK-0005`, `AEO-TASK-0007` (D0, completado) \| `ADR-1001` \| `AEO-EVD-0004` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:29` | \| `AEO-REQ-0007` Clasificacion epistemica \| `AEO-TASK-0002` \| `AEO-TASK-0005`, `AEO-TASK-0007` (D0, completado) \| `ADR-1001` \| `AEO-EVD-0002`, `AEO-EVD-0004`, `AEO-EVD-0006` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:30` | \| `AEO-REQ-0008` Deuda de memoria D0 \| `AEO-TASK-0006` (propuesta) \| `AEO-TASK-0007` (D0, completado) \| `ADR-1001` \| `AEO-EVD-0004` \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:45` | - `TASK-0007` se completo en D0 con `AEO-EVD-0004` revalidado (17 hallazgos, 8 VERIFIED, 9 REPORTED). `TASK-0008` sigue `Proposed`; sus columnas no se rellenan con trabajo no ejecutado. |
| reference | `REGISTERS/TRACEABILITY.md:81` | \| `REQ-0004`, `REQ-0008` \| Revalidación completada en D0 (`AEO-EVD-0004`: 17 hallazgos, 8 VERIFIED y 9 REPORTED); falta aprobación del propietario y reconciliar `TASK-0006`/`TASK-0007` en `TASKS.md`. \| `TASK-0007` (D0) \| Propietario / Analyst \| |
| reference | `REGISTERS/TRACEABILITY.md:101` | - D0: `TASK-0007` → revalidacion de memoria (`AEO-EVD-0004`, 17 hallazgos: 8 VERIFIED y 9 REPORTED); `REQ-0004` y `REQ-0008` dejan de estar bloqueados por D0. |
| reference | `RESEARCH/INDEX.md:18` | No se han ejecutado investigaciones en PRE-D0. El unico insumo es la auditoria de memoria del propietario, registrada como `AEO-EVD-0004` y clasificada `REPORTED`. |
| reference | `RESEARCH/INDEX.md:24` | \| `AEO-RES-0001` \| Los 17 hallazgos de memoria son reales y cuales impactan AEO \| `AEO-EVD-0004` \| Proposed \| |
| reference | `RESEARCH/INDEX.md:25` | \| `AEO-RES-0002` \| La recuperacion lexica y el reranker bastan para continuidad \| `AEO-EVD-0004` \| Proposed \| |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:79` | \| `AEO-EVD-0004` \| Auditoria de memoria (informe del propietario) \| REPORTED \| |
| reference | `SESSIONS/AEO-SES-0001.md:68` | \| `AEO-EVD-0004` \| Auditoria de memoria \| REPORTED \| |
| reference | `SESSIONS/AEO-SES-D0-0001-CONTINUITY.md:69` | \| `AEO-EVD-0004` \| Auditoría estática de memoria (17 hallazgos, REPORTED) \| REPORTED \| |
| reference | `SESSIONS/AEO-SES-D0-0001.md:54` | - `REGISTERS/EVIDENCE.md` (`AEO-EVD-0004`), `REGISTERS/REQUIREMENTS.md` (`REQ-0004`, `REQ-0006`, `REQ-0007`, `REQ-0008`), `REGISTERS/TRACEABILITY.md`, `REGISTERS/TASKS.md`, `REGISTERS/RISKS.md` |
| reference | `SESSIONS/AEO-SES-D0-0001.md:82` | \| `AEO-EVD-0004` \| Auditoría estática de memoria (17 hallazgos, REPORTED) \| REPORTED \| |
| reference | `SESSIONS/AEO-SES-D0-0001.md:145` | - `REGISTERS/EVIDENCE.md` (`AEO-EVD-0002`, `AEO-EVD-0004`) |
| reference | `SESSIONS/AEO-SES-D1-0001-CONTINUITY.md:74` | \| `AEO-EVD-0004` \| Auditoría estática de memoria (17 hallazgos, REPORTED) \| REPORTED \| |
| reference | `SESSIONS/AEO-SES-D1-0001.md:99` | \| `AEO-EVD-0004` \| Auditoría estática de memoria (17 hallazgos, REPORTED) \| REPORTED \| |
| reference | `SESSIONS/AEO-SES-D1-0001.md:167` | - `REGISTERS/EVIDENCE.md` (`AEO-EVD-0002`, `AEO-EVD-0004`, `AEO-EVD-0007`) |
| reference | `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:84` | \| `AEO-EVD-0004` \| Auditoria estatica de memoria (17 hallazgos, REPORTED) \| REPORTED \| |
| reference | `SESSIONS/INDEX.md:21` | \| `AEO-SES-D0-0001` \| 2026-12-10 \| D0 \| Diagnostico AS-IS de AEO \| Cerrada (diagnostico completado) \| `AEO-EVD-0002`, `AEO-EVD-0004` \| |
| reference | `SESSIONS/INDEX.md:23` | \| `AEO-SES-D2-0001` \| 2026-12-11 \| D2 \| Piloto P0.1: orquestacion minima funcional \| Cierre técnico/documental local completado — cierre formal D2 pendiente del propietario \| `AEO-EVD-0002`, `AEO-EVD-0004`, `AEO-EVD-0007`, `AEO-EVD-0009`, `AEO-EVD-0010`; informe `REGISTERS/ID-AUDIT.md` (../REGISTERS/ID-AUDIT.md) \| |
| reference | `STATUS.md:84` | `TASK-0006` y `TASK-0007` quedaron `Completed` con la entrega D0 (`be854d7`, `AEO-EVD-0004`). `TASK-0010` a `TASK-0022` quedaron `Completed` con la entrega D1 (`ef5f4ae`). `TASK-0023` quedó `Completed` como ejecución histórica del piloto (no aprobado; `P0.1-5`, `P0.1-8` y `P0.1-12` sin reclasificar; `P0.1-7` PARTIAL). `TASK-0024` está `Completed` (evidencia `AEO-EVD-0009` y `AEO-EVD-0010`; CORRECTION_REVIEW=PASS). `TASK-0026` está `Completed` (cierre técnico/documental de D2-P0.1; `AEO-EVD-0011` registrada; commit local de cierre `ea8acd4`). `TASK-0027` está `Proposed` (declarar profiles.work y revisar ceremonia; `REQ-0005`; perfil ausente y early return de `se ceremony`, sin inventar campos). `TASK-0028` está `Completed` (implementación local `se audit ids` como `DECLARED_SUPPORT`; evidencia `AEO-EVD-0012` registrada por Analyst; autorización del propietario cubrió implementación local; vía `DECLARED_SUPPORT` no exige ADR ni VERSION). `TASK-0025` está `Blocked` por la decisión pendiente sobre el destino de `6c9a87b` y el merge del PR #128; push y PR ya fueron autorizados y ejecutados, el merge no. |

### `EVD-0005` — DEFINED

Notas: 2 filas de indice para la misma definicion: REGISTERS/EVIDENCE.md:28, REGISTERS/EVIDENCE.md:29

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/EVIDENCE.md:161` | ## AEO-EVD-0005 — Verificacion de P3.1 |
| index | `REGISTERS/EVIDENCE.md:28` | \| `AEO-EVD-0005` \| P3.1 — integracion Git \| VERIFIED \| PASS \| |
| index | `REGISTERS/EVIDENCE.md:29` | \| `AEO-EVD-0005` \| P3.1 — metadatos de PR y checks de CI \| REPORTED \| INFO \| |
| reference | `DECISIONS/ADR-1001-documentation-continuity-foundation.md:115` | - `AEO-EVD-0005`: verificacion de P3.1. |
| reference | `DECISIONS/ADR-1001-documentation-continuity-foundation.md:135` | - Evidencias: `AEO-EVD-0001`..`AEO-EVD-0005`. |
| reference | `REGISTERS/EVIDENCE.md:41` | **Nota:** `AEO-EVD-0005` contiene dos afirmaciones de distinta procedencia. Se listan por separado y comparten el mismo ID; no se duplica la definicion del registro. |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:44` | \| Integracion Git de P3.1 (base aprobada) \| `AEO-EVD-0005` (afirmacion A) \| VERIFIED \| |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:80` | \| `AEO-EVD-0005` (A) \| Integracion Git de P3.1 \| VERIFIED \| |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:81` | \| `AEO-EVD-0005` (B, C) \| Metadatos de PR #126 y CI \| REPORTED \| |
| reference | `SESSIONS/AEO-SES-0001.md:69` | \| `AEO-EVD-0005` (A) \| Integracion Git de P3.1 \| VERIFIED \| |
| reference | `SESSIONS/AEO-SES-0001.md:70` | \| `AEO-EVD-0005` (B, C) \| Metadatos de PR y checks de CI por API \| REPORTED \| |

### `EVD-0006` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/EVIDENCE.md:194` | ## AEO-EVD-0006 — Saneamiento documental de PRE-D0 y validaciones finales |
| index | `REGISTERS/EVIDENCE.md:30` | \| `AEO-EVD-0006` \| Saneamiento documental de PRE-D0 y validaciones finales \| VERIFIED \| PASS \| |
| reference | `GOVERNANCE/VALIDATION.md:65` | Se registra en `REGISTERS/EVIDENCE.md` (`AEO-EVD-0002`) y se referencia desde `STATUS.md`. La re-ejecucion sobre el estado corregido se registra en `AEO-EVD-0006`. |
| reference | `REGISTERS/TRACEABILITY.md:25` | \| `AEO-REQ-0003` Trazabilidad \| `AEO-TASK-0002`, `AEO-TASK-0004` \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0003`, `AEO-EVD-0006`, `AEO-EVD-0009` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:28` | \| `AEO-REQ-0006` Validacion MANAGED \| `AEO-TASK-0002`, `AEO-TASK-0003` \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0002`, `AEO-EVD-0006` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:29` | \| `AEO-REQ-0007` Clasificacion epistemica \| `AEO-TASK-0002` \| `AEO-TASK-0005`, `AEO-TASK-0007` (D0, completado) \| `ADR-1001` \| `AEO-EVD-0002`, `AEO-EVD-0004`, `AEO-EVD-0006` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:31` | \| `AEO-REQ-0009` Markdown-first \| `AEO-TASK-0002` \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0003`, `AEO-EVD-0006` \| In Progress \| |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:39` | \| Validacion `se validate --project` PASS \| `AEO-EVD-0002`, `AEO-EVD-0006` \| VERIFIED \| |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:40` | \| 36 archivos bajo `DOCS/initiatives/AEO/` \| `AEO-EVD-0003`, `AEO-EVD-0006` \| VERIFIED \| |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:42` | \| Sesion inicial y este paquete de continuidad \| `AEO-EVD-0003`, `AEO-EVD-0006` \| VERIFIED \| |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:43` | \| Estado Git sin cambios ajenos (0 staged, 0 modificados) \| `AEO-EVD-0006` \| VERIFIED \| |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:46` | \| Saneamiento de los 12 hallazgos no bloqueantes \| `AEO-EVD-0006` \| VERIFIED \| |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:82` | \| `AEO-EVD-0006` \| Saneamiento documental y validaciones finales \| VERIFIED \| |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:93` | Los 12 hallazgos no bloqueantes de la auditoria `READY WITH NON-BLOCKING FINDINGS` quedaron corregidos en esta pasada (ver `AEO-EVD-0006`). Permanecen como pendientes reales: |
| reference | `SESSIONS/AEO-SES-0001.md:71` | \| `AEO-EVD-0006` \| Saneamiento documental y validaciones finales \| VERIFIED \| |
| reference | `SESSIONS/AEO-SES-0001.md:81` | **Limitaciones:** `se validate` no valida enlaces Markdown ni la semantica o el contenido de los registros Markdown; un `PASS` no es una validacion integral de todos los bytes del arbol documental. No hay colecciones JSON. Las demas comprobaciones (enlaces, IDs, inventario) son manuales y se registran en `AEO-EVD-0006`. |
| reference | `SESSIONS/INDEX.md:20` | \| `AEO-SES-0001` \| 2026-12-10 \| PRE-D0 \| Creacion y validacion del sistema documental \| Cerrada \| `AEO-EVD-0001`, `AEO-EVD-0002`, `AEO-EVD-0003`, `AEO-EVD-0006`, `AEO-EVD-0007` \| |

### `EVD-0007` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/EVIDENCE.md:221` | ## AEO-EVD-0007 — Publicacion, merge y CI de PRE-D0 |
| index | `REGISTERS/EVIDENCE.md:31` | \| `AEO-EVD-0007` \| Publicacion, merge y CI de PRE-D0 \| VERIFIED \| PASS \| |
| reference | `ARCHITECTURE/AS_IS.md:140` | - `AEO-EVD-0007` — Publicación, merge y CI de PRE-D0 (VERIFIED). |
| reference | `ARCHITECTURE/ROADMAP.md:59` | - Publicacion: commit `6677723`, PR #127, merge `b364929` y CI obligatorio PASS (`AEO-EVD-0007`). |
| reference | `REGISTERS/RISKS.md:108` | **Resolucion:** cerrado con el commit de cierre del parche documental 2026-12-10: sesion cerrada sin memoria autorizada; no aplica confirmacion de persistencia. Evidencia: `AEO-EVD-0007`. Este estado `Closed` aplica **unicamente a PRE-D0**; no se extiende a D2. |
| reference | `REGISTERS/TASKS.md:143` | \| Evidencia \| Aprobacion del propietario del informe de auditoria (2026-12-10); `AEO-EVD-0007` acredita publicacion, PR #127, merge y CI. Cierre formal del parche documental completado con este commit. \| |
| reference | `REGISTERS/TASKS.md:223` | \| Evidencia \| `AEO-EVD-0007` \| |
| reference | `REGISTERS/TRACEABILITY.md:23` | \| `AEO-REQ-0001` Seguimiento versionado \| `AEO-TASK-0001`, `AEO-TASK-0002`, `AEO-TASK-0009` \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0001`, `AEO-EVD-0002`, `AEO-EVD-0003`, `AEO-EVD-0007` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:44` | - `TASK-0009` fue la publicacion de PRE-D0; se completo con commit `6677723`, push, PR #127 y merge `b364929`; evidencia `AEO-EVD-0007`. No se reescribieron commits. |
| reference | `REGISTERS/TRACEABILITY.md:68` | \| `REQ-0001` \| Integracion versionada: commit `6677723` integrado en `main` por el merge `b364929` \| `AEO-EVD-0007` \| El requisito global sigue `In Progress`; la aprobacion no eleva automaticamente a `Verified` \| |
| reference | `REGISTERS/TRACEABILITY.md:100` | - 2026-12-10: `REQ-0002` → cierre formal (sesion cerrada sin memoria; `AEO-SES-0001` y `AEO-EVD-0007`); `TASK-0009` → evidencia (`AEO-EVD-0007`). |
| reference | `REGISTERS/TRACEABILITY.md:100` | - 2026-12-10: `REQ-0002` → cierre formal (sesion cerrada sin memoria; `AEO-SES-0001` y `AEO-EVD-0007`); `TASK-0009` → evidencia (`AEO-EVD-0007`). |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:45` | \| Publicacion, merge y CI de PRE-D0 \| `AEO-EVD-0007` \| VERIFIED \| |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:83` | \| `AEO-EVD-0007` \| Publicacion, merge y CI de PRE-D0 \| VERIFIED \| |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:124` | - No se escribio memoria para cerrar la sesion; el cierre formal es documentario con `AEO-EVD-0007`. |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:136` | \| `AEO-RSK-0007` Sesion no cerrada formalmente \| Medium \| Este paquete y `STATUS.md` son la fuente de verdad; cerrado con `AEO-EVD-0007` sin memoria \| Closed \| |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:142` | **Versionar el commit de cierre del parche documental** (autorizado y ejecutado). Debe revisar: inventario de 36 archivos, `STATUS.md`, `AEO-EVD-0001`..`AEO-EVD-0007`, matriz de trazabilidad, riesgos, autorizaciones y este paquete. Pueden aprobarse, corregirse o rechazarse los cambios. No se inicia D0 ni se publica nada sin autorizacion explicita y separada. |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:152` | - Declarar cierre de `AEO-SES-0001` de nuevo (ya esta cerrado con `AEO-EVD-0007`). |
| reference | `SESSIONS/AEO-SES-0001.md:12` | \| Cierre formal \| **Declarado** con `AEO-EVD-0007`; sin memoria autorizada, no aplica confirmacion de persistencia \| |
| reference | `SESSIONS/AEO-SES-0001.md:72` | \| `AEO-EVD-0007` \| Publicacion, merge y CI de PRE-D0 (PR #127, merge `b364929`, CI) \| VERIFIED \| |
| reference | `SESSIONS/AEO-SES-0001.md:87` | - No se escribio memoria; el cierre formal se declara con `AEO-EVD-0007` sin memoria; no aplica confirmacion de persistencia. |
| reference | `SESSIONS/AEO-SES-0001.md:105` | - Sesion no cerrada formalmente (`AEO-RSK-0007`) — cerrado con `AEO-EVD-0007`. |
| reference | `SESSIONS/AEO-SES-0001.md:134` | 3. Revisar `REGISTERS/EVIDENCE.md` (`AEO-EVD-0001`..`AEO-EVD-0007`). |
| reference | `SESSIONS/AEO-SES-D1-0001-CONTINUITY.md:75` | \| `AEO-EVD-0007` \| Publicación, merge y CI de PRE-D0 \| VERIFIED \| |
| reference | `SESSIONS/AEO-SES-D1-0001.md:100` | \| `AEO-EVD-0007` \| Publicación, merge y CI de PRE-D0 \| VERIFIED \| |
| reference | `SESSIONS/AEO-SES-D1-0001.md:167` | - `REGISTERS/EVIDENCE.md` (`AEO-EVD-0002`, `AEO-EVD-0004`, `AEO-EVD-0007`) |
| reference | `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:85` | \| `AEO-EVD-0007` \| Publicacion, merge y CI de PRE-D0 \| VERIFIED \| |
| reference | `SESSIONS/AEO-SES-D2-0001.md:146` | \| `AEO-EVD-0007` \| Publicación, merge y CI de PRE-D0 \| VERIFIED \| |
| reference | `SESSIONS/INDEX.md:20` | \| `AEO-SES-0001` \| 2026-12-10 \| PRE-D0 \| Creacion y validacion del sistema documental \| Cerrada \| `AEO-EVD-0001`, `AEO-EVD-0002`, `AEO-EVD-0003`, `AEO-EVD-0006`, `AEO-EVD-0007` \| |
| reference | `SESSIONS/INDEX.md:23` | \| `AEO-SES-D2-0001` \| 2026-12-11 \| D2 \| Piloto P0.1: orquestacion minima funcional \| Cierre técnico/documental local completado — cierre formal D2 pendiente del propietario \| `AEO-EVD-0002`, `AEO-EVD-0004`, `AEO-EVD-0007`, `AEO-EVD-0009`, `AEO-EVD-0010`; informe `REGISTERS/ID-AUDIT.md` (../REGISTERS/ID-AUDIT.md) \| |
| reference | `STATUS.md:50` | \| PRE-D0 publicada e integrada \| `AEO-EVD-0007`; PR #127; merge `b364929` \| VERIFIED \| |
| reference | `STATUS.md:167` | \| Publicacion \| PR #127 merged; CI obligatorio PASS; `AEO-EVD-0007` \| |

### `EVD-0008` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/EVIDENCE.md:295` | ## AEO-EVD-0008 — Desviacion de memoria: escritura no autorizada de MEM-0001 |
| index | `REGISTERS/EVIDENCE.md:32` | \| `AEO-EVD-0008` \| Desviacion de memoria: escritura no autorizada de MEM-0001 \| REPORTED \| INFO \| |
| reference | `ARCHITECTURE/MEMORY.md:69` | - La memoria auxiliar (`se memory`) no es versionada y tiene limitaciones conocidas (17 hallazgos de `AEO-EVD-0004`; `AEO-EVD-0008` registra una escritura no autorizada durante PRE-D0). |
| reference | `REGISTERS/EVIDENCE.md:463` | \| L \| Externas: `ADR-0001` (1 ref, `DECISIONS/README.md:15`; origen `DOCS/ADR-0001-python-reference-implementation.json` existe), `ADR-0033` (5 refs; origen `DOCS/ADR-0033-trace-command-contract.json` existe), `CMD-0001` (`ARCHITECTURE/AS_IS.md:68`; `COMMANDS/commands.json` contiene init/CMD-0001), `MEM-0001` (10 refs en EVD-0008; origen store global `PRJ-GLOBAL`, escritura no autorizada REPORTED; existencia actual en store NOT VERIFIED, no consultada) \| `REGISTERS/ID-AUDIT.md`, sección 7; `COMMANDS/commands.json` \| VERIFIED (archivos); NOT VERIFIED (store MEM-0001) \| |

### `EVD-0009` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/EVIDENCE.md:346` | ## AEO-EVD-0009 — Auditoría reproducible de IDs AEO (D2-P0.1) |
| index | `REGISTERS/EVIDENCE.md:33` | \| `AEO-EVD-0009` \| Auditoría reproducible de IDs AEO (D2-P0.1) \| VERIFIED \| PASS / 0 sin definición \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:24` | 4. `AEO-EVD-0009` (`REGISTERS/EVIDENCE.md:33,340-378`): auditoría reproducible de IDs, `VERIFIED`, 0 sin definición. Alcance limitado a esa auditoría; no identifica subagentes, prompts ni revisor independiente. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:33` | 3. La afirmación de «280 IDs huérfanas»: el auditor reproducible encuentra 0 IDs sin definición (`REGISTERS/ID-AUDIT.md:34,37,66`). Refutada por `AEO-EVD-0009`. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:35` | 5. `AEO-EVD-0009` como prueba de revisión independiente: su detalle documenta la auditoría de IDs, no un informe de revisión. No usarla como prueba de revisión; para eso corresponde `AEO-EVD-0010`. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:61` | - `AEO-EVD-0009` ya está registrada, pero su detalle cubre la auditoría de IDs; no acredita por sí sola la delegación ni la revisión independiente que la sesión le atribuye. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:72` | \| C5 — Verificación y calidad \| `ARCHITECTURE/TO_BE.md:84-92` \| `PARTIAL` \| Piloto original: revisión del mismo ejecutor, no independiente, `P0.1-8` `INCUMPLIDO` (`SESSIONS/AEO-SES-D2-0001.md:156,163,175,190`). Corrección actual: revisión independiente real con `ses_d979e8853ffeeIN3VFKW4eR2Gh` (lente adversarial); primera revisión `PARTIAL` con hallazgos H2-H8, segunda revisión `PARTIAL` solo con N1-N4, revisión final `CORRECTION_REVIEW=PASS` tras resolverlos. Suite final: 1834 tests, OK (skipped=2), 300.010 s; auditor 122 IDs / 118+4 / 0 sin definición; doc_links 5/5; validate PASS 2.105 ms; `IMPLEMENTATION_REVIEW=PASS` (`REGISTERS/EVIDENCE.md:383-416,405`; `REGISTERS/RISKS.md:242`). Evidencia funcional adicional: `se audit ids` verificado con 73 pruebas específicas PASS y auditoría reproducible de IDs (`AEO-EVD-0012`, `REGISTERS/EVIDENCE.md:340-378`). `AEO-EVD-0009` no se usa como prueba de revisión: solo acredita auditoría de IDs; `AEO-EVD-0010` es la evidencia actual de delegación y revisión. C5 sigue `PARTIAL` como capacidad P0 porque falta recorrido completo aprobado y cierre de D2, no porque la revisión local haya fallado. \| Recorrido completo aprobado, cierre formal de D2, informe de revisión independiente aprobado por revisor distinto del ejecutor, decisión del propietario sobre `6c9a87b` para elevar a `VERIFIED`. \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:73` | \| C6 — Memoria y contexto \| `ARCHITECTURE/TO_BE.md:94-103` \| `PARTIAL` \| Documentos canónicos versionados y paquete de continuidad existen. La continuidad reconoce el commit `6c9a87b` como existente y no autorizado (`SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:25,124,133`) y espera ese HEAD (`:166`). No se usó memoria auxiliar. Etiquetar `AEO-EVD-0009` como delegación/revisión excede su contenido (solo auditoría de IDs); para delegación/revisión corresponde `AEO-EVD-0010`. \| Continuidad consistente con HEAD y commits reales, recuperación contextual evidenciada, política de memoria aplicada y etiquetas de evidencia ajustadas a su contenido real; sin contradicciones entre sesión, continuidad y `EVIDENCE.md`. \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:101` | \| Evidencia con etiqueta más amplia que su contenido \| C3, C5, C6, C9 \| `AEO-RSK-0010` \| `SESSIONS/AEO-SES-D2-0001.md:105,231` y `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:84` etiquetan `AEO-EVD-0009` como delegación/revisión, pero su detalle solo acredita auditoría de IDs (`REGISTERS/EVIDENCE.md:340-378`); `AEO-EVD-0010` (`REGISTERS/EVIDENCE.md:383-416`) cubre delegación y revisión real, con revisión final `CORRECTION_REVIEW=PASS` tras resolver N1-N4. La etiqueta `PARTIAL` del registro refleja el estado previo, no un fallo de la revisión local. \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:109` | - `AEO-RSK-0010` — confundir `REPORTED` con `VERIFIED` (`REGISTERS/RISKS.md:30,134-142`). Se materializa en la contradicción de las 280 huérfanas y en la etiqueta de `AEO-EVD-0009`. La corrección lo registra (`REGISTERS/RISKS.md:236`) y sigue `Open`. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:122` | \| C5 \| Revisión independiente y auditoría reproducible \| Informe de un revisor distinto del ejecutor, con criterios y veredictos; `AEO-EVD-0009` acotada a la auditoría o ampliada con el informe de revisión \| Autorización de D2-P0.2 y registro de evidencia \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:131` | 2. Ajustar `AEO-EVD-0009` para que su etiqueta no exceda su contenido: acotarla a la auditoría de IDs (ya es así en `REGISTERS/EVIDENCE.md:340-378`); no usarla como prueba de revisión. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:178` | - `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:84` — referencia `AEO-EVD-0009`; `REGISTERS/EVIDENCE.md:383-416` (`AEO-EVD-0010`) cubre delegación multiagente y revisión con sessionIDs. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:188` | - `REGISTERS/EVIDENCE.md:33,340-378` — `AEO-EVD-0009`; `:375` las métricas pueden variar. Limitada a auditoría de IDs. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:243` | - `AEO-EVD-0009` está registrada como `VERIFIED` en `REGISTERS/EVIDENCE.md:33,340-378`; acredita solo la auditoría reproducible de IDs (comandos, métricas, retractación de las 280 huérfanas). No acredita delegación ni revisión independiente. `AEO-EVD-0010` está registrada como `VERIFIED / BLOCKED` en `REGISTERS/EVIDENCE.md:34,383-416`; acredita delegación multiagente real y revisión independiente adversarial, con veredicto `PARTIAL` en el registro (estado previo); revisión final `CORRECTION_REVIEW=PASS` tras resolver N1-N4. `AEO-EVD-0012` (Analyst) y `AEO-SES-D2-0002` (Documentation) registran la implementación funcional real de `se audit ids` como DECLARED_SUPPORT del CLI, con `TASK-0028` Completed, 9 pruebas nuevas, 73 pruebas específicas PASS, suite 1834 OK y `IMPLEMENTATION_REVIEW=PASS`; commit de implementación pendiente. |
| reference | `REGISTERS/BACKLOG-P0.md:110` | \| P0-T9 \| Partial \| `AEO-EVD-0009` \| El piloto documental no completo el recorrido P0 real; no hubo delegacion real ni revision independiente. \| |
| reference | `REGISTERS/BACKLOG-P0.md:111` | \| P0-T10 \| Partial \| `AEO-EVD-0009` \| La verificacion se limito a una auditoria de solo lectura; no se ejecuto C5 sobre un resultado P0 completo. \| |
| reference | `REGISTERS/BACKLOG-P0.md:112` | \| P0-T11 \| Partial \| `AEO-EVD-0009` \| El informe del piloto existe, pero su afirmacion de IDs huerfanas fue desmentida y no fue aprobado. \| |
| reference | `REGISTERS/BACKLOG-P0.md:113` | \| P0-T12 \| Partial \| `AEO-EVD-0009` \| El paquete de continuidad existe; la sesion D2 no se reconoce cerrada formalmente. \| |
| reference | `REGISTERS/BACKLOG-P0.md:119` | Evidencia de la corrección: `AEO-EVD-0009` cubre solo la auditoría de IDs (0 sin definición); `AEO-EVD-0010` cubre la coordinación y la revisión independiente multiagente de la corrección D2-P0.1 (CORRECTION_REVIEW=PASS; no aprueba el piloto ni el commit `6c9a87b`). Revisión final: H2-H8 resueltos; N1-N4 resueltas; la revisión PARTIAL previa queda como antecedente superado. Suite final: 1825 tests, `OK (skipped=2)`, 251.789 s, wrapper 253.394 ms, exit 0. No se declara P0 completo ni D2 cerrada; `P0.1-5`, `P0.1-8` y `P0.1-12` del informe original quedan INCUMPLIDO. |
| reference | `REGISTERS/BACKLOG-P0.md:161` | Dependencias: `TASK-0025` (decisión del propietario sobre merge del PR #128 y destino de `6c9a87b`, sigue `Blocked`), `TASK-0027` (profiles.work y ceremonia, sigue `Proposed`). Evidencia: `AEO-EVD-0009` (auditoría de IDs), `AEO-EVD-0010` (revisión independiente), `AEO-EVD-0012` (implementación local, registrada por Analyst), `AEO-EVD-0013` (publicación del PR #128). |
| reference | `REGISTERS/EVIDENCE.md:43` | **Nota:** `AEO-EVD-0009` contiene una afirmación histórica separada (`REPORTED`, retractada) que no se mezcla con las métricas reproducibles (`VERIFIED`). |
| reference | `REGISTERS/EVIDENCE.md:381` | - Las métricas pueden variar al añadir `AEO-EVD-0009`, `TASK-0023`..`TASK-0025` o corregir codificación; la fuente reproducible es el comando, no una cifra congelada. |
| reference | `REGISTERS/EVIDENCE.md:396` | \| Relación \| Separa de `AEO-EVD-0009` (auditoría reproducible de IDs); no la reemplaza \| |
| reference | `REGISTERS/EVIDENCE.md:429` | - `AEO-EVD-0009` conserva sus métricas como snapshot del corpus en `6c9a87b`; no se actualiza al corpus vigente. |
| reference | `REGISTERS/EVIDENCE.md:432` | **Relaciones:** `AEO-EVD-0009`, `TASK-0024`, `TASK-0025`, `AEO-RSK-D2-0001`. |
| reference | `REGISTERS/EVIDENCE.md:444` | \| Relación \| Separa de `AEO-EVD-0009` y `AEO-EVD-0010`; no las reemplaza. El conteo vigente (56 archivos, 122 IDs) no se congela por esta evidencia. \| |
| reference | `REGISTERS/EVIDENCE.md:473` | - `AEO-EVD-0009` conserva sus métricas como snapshot del corpus en `6c9a87b`; `AEO-EVD-0010` conserva su revisión PARTIAL → CORRECTION_REVIEW PASS como antecedente. |
| reference | `REGISTERS/EVIDENCE.md:475` | **Relaciones:** `AEO-EVD-0009`, `AEO-EVD-0010`, `TASK-0025`, `TASK-0026`, `TASK-0027`, `TASK-0028`, `REQ-0005`, `REQ-0012`, `AEO-RSK-D2-0001`. |
| reference | `REGISTERS/EVIDENCE.md:487` | \| Relación \| Separa de `AEO-EVD-0009`/`AEO-EVD-0010`/`AEO-EVD-0011`; no las reemplaza. \| |
| reference | `REGISTERS/EVIDENCE.md:521` | - `AEO-EVD-0009` conserva sus métricas como snapshot del corpus en `6c9a87b`. |
| reference | `REGISTERS/EVIDENCE.md:523` | **Relaciones:** `AEO-EVD-0009`, `AEO-EVD-0010`, `AEO-EVD-0011`, `AEO-EVD-0013`, `TASK-0025`, `TASK-0027`, `TASK-0028`, `REQ-0012`, `AEO-RSK-D2-0001`, `SESSIONS/AEO-SES-D2-0002`. |
| reference | `REGISTERS/EVIDENCE.md:552` | **Relaciones:** `AEO-EVD-0009`, `AEO-EVD-0011`, `AEO-EVD-0012`, `TASK-0025`, `TASK-0026`, `TASK-0028`, `REQ-0005`, `REQ-0012`, `AEO-RSK-D2-0001`, `SESSIONS/AEO-SES-D2-0002`, PR #128. |
| reference | `REGISTERS/REQUIREMENTS.md:74` | \| Evidencia \| `AEO-EVD-0003`, `AEO-EVD-0009` \| |
| reference | `REGISTERS/RISKS.md:237` | \| `AEO-RSK-0010` — Confundir REPORTED con VERIFIED \| El informe D2 original presentó como `VERIFIED` una afirmación no reproducible ("280 IDs huérfanas"); la auditoría reproducible demuestra 0 IDs sin definición. \| `AEO-EVD-0009` \| Open \| |
| reference | `REGISTERS/RISKS.md:238` | \| `AEO-RSK-0006` — Scope creep o implementación no autorizada \| El commit `6c9a87b` se creó sin autorización; se publicó solo como parte del PR #128, sin aprobación retroactiva ni merge. \| `AEO-EVD-0009`, `AEO-EVD-0013` \| Open \| |
| reference | `REGISTERS/RISKS.md:239` | \| `AEO-RSK-0005` — Auto-aprobación accidental de estados \| La revisión independiente del piloto D2 fue simulada por el mismo agente que ejecutó. \| `AEO-EVD-0009` \| Open \| |
| reference | `REGISTERS/RISKS.md:240` | \| `AEO-RSK-D2-0001` — D2 sin cierre formal y decisión pendiente sobre `6c9a87b` y PR #128 \| D2 permanece sin cierre formal; el commit `6c9a87b` sigue sin aprobación retroactiva; el PR #128 está abierto con merge pendiente; `TASK-0025` bloqueada. \| `AEO-EVD-0009`, `AEO-EVD-0010`, `AEO-EVD-0013` \| Open \| |
| reference | `REGISTERS/RISKS.md:263` | \| Evidencia \| `AEO-EVD-0009`, `AEO-EVD-0010`, `AEO-EVD-0013` \| |
| reference | `REGISTERS/TASKS.md:487` | \| Evidencia \| `AEO-EVD-0009` \| |
| reference | `REGISTERS/TASKS.md:508` | \| Evidencia \| `AEO-EVD-0009` (auditoria de IDs: 122 IDs, 118 definidas + 4 externas, 0 sin definicion); `AEO-EVD-0010` (delegacion multiagente y revision independiente: CORRECTION_REVIEW=PASS) \| |
| reference | `REGISTERS/TRACEABILITY.md:25` | \| `AEO-REQ-0003` Trazabilidad \| `AEO-TASK-0002`, `AEO-TASK-0004` \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0003`, `AEO-EVD-0006`, `AEO-EVD-0009` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:34` | \| `AEO-REQ-0012` Primer recorrido P0 \| `AEO-TASK-0020` (SDD), `AEO-TASK-0021` (backlog), `AEO-TASK-0023` (piloto P0.1), `AEO-TASK-0025` (merge del PR #128 y destino de `6c9a87b`; Blocked), `AEO-TASK-0026` (Completed), `AEO-TASK-0028` (Completed) \| `AEO-TASK-0022` (pruebas), `AEO-TASK-0024` (auditoría reproducible) \| `ADR-1005` (propuesta) \| `ARCHITECTURE/SDD-P0.md`, `REGISTERS/BACKLOG-P0.md`, `REGISTERS/ID-AUDIT.md`, `AEO-EVD-0009`, `AEO-EVD-0010`, `AEO-EVD-0011`, `AEO-EVD-0012`, `AEO-EVD-0013`, commit `ef5f4ae` \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:48` | - `TASK-0023` quedo `Completed` como ejecución del piloto documental D2-P0.1; su informe original fue corregido por `TASK-0024` (`AEO-EVD-0009`). `TASK-0025` esta `Blocked` a la espera de la decisión del propietario sobre el commit `6c9a87b`. D2 no se declara cerrada. |
| reference | `REGISTERS/TRACEABILITY.md:54` | \| `AEO-TASK-0023` Ejecutar piloto D2-P0.1 \| Completed \| `AEO-EVD-0009` \| `SESSIONS/AEO-SES-D2-0001.md` \| |
| reference | `REGISTERS/TRACEABILITY.md:55` | \| `AEO-TASK-0024` Corregir auditoría y estados D2-P0.1 \| Completed \| `AEO-EVD-0009`, `AEO-EVD-0010` \| `REGISTERS/ID-AUDIT.md` (ID-AUDIT.md) \| |
| reference | `REGISTERS/TRACEABILITY.md:61` | `AEO-EVD-0009` registra la auditoría reproducible: 0 IDs sin definición, 0 ambiguas y la retractación de la afirmación histórica de 280 huérfanas. `AEO-EVD-0010` registra la delegación multiagente y la revisión independiente adversarial de la corrección D2-P0.1 (fecha 2026-12-12; antecedente PARTIAL superado, CORRECTION_REVIEW PASS final). `AEO-EVD-0011` registra el cierre técnico/documental D2-P0.1 (VERIFIED) y el cierre formal BLOCKED a la espera de la decisión del propietario. `AEO-EVD-0013` registra la publicación del PR #128 (7 commits, CI 3/3 PASS, 0 reviews; merge pendiente). El piloto no tuvo revisión independiente real en su ejecución original y `P0.1-12` quedó incumplido por el commit no autorizado. D2 no se declara cerrada. |
| reference | `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:93` | \| `AEO-EVD-0009` \| Auditoría reproducible de IDs AEO (D2-P0.1) \| VERIFIED (registrada en `REGISTERS/EVIDENCE.md`) \| |
| reference | `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:154` | 3. Si se aprueba `AEO-EVD-0009` (auditoría, registrada) y `AEO-EVD-0010` (delegación/revisión, registrada en `REGISTERS/EVIDENCE.md`), y se declara el cierre formal de D2 (FORMAL_CLOSURE=BLOCKED por propietario; ni EVD-0009 ni EVD-0010 son aprobación del propietario). |
| reference | `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:154` | 3. Si se aprueba `AEO-EVD-0009` (auditoría, registrada) y `AEO-EVD-0010` (delegación/revisión, registrada en `REGISTERS/EVIDENCE.md`), y se declara el cierre formal de D2 (FORMAL_CLOSURE=BLOCKED por propietario; ni EVD-0009 ni EVD-0010 son aprobación del propietario). |
| reference | `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:179` | 4. Revisar `REGISTERS/EVIDENCE.md` (`AEO-EVD-0009` ya registrada; `AEO-EVD-0010` registrada en `REGISTERS/EVIDENCE.md` por Analyst; ninguna es aprobación del propietario), `REGISTERS/REQUIREMENTS.md`, `REGISTERS/TASKS.md`, `REGISTERS/TRACEABILITY.md`, `REGISTERS/RISKS.md`. |
| reference | `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:218` | 3. ¿Aprueba `AEO-EVD-0009` como evidencia de la corrección (ya registrada)? |
| reference | `SESSIONS/AEO-SES-D2-0001.md:38` | - `AEO-EVD-0009` — auditoría reproducible de IDs AEO (D2-P0.1): 0 IDs sin definición, 0 ambiguas (**registrada en `REGISTERS/EVIDENCE.md` como VERIFIED**). |
| reference | `SESSIONS/AEO-SES-D2-0001.md:48` | En el snapshot auditado (HEAD `6c9a87b`), con regex amplio y definición canónica (encabezado, campo `ID canonico` o tabla de registro): **122 IDs únicas**, **118 definidas + 4 externas**, **0 IDs sin definición** y **0 ambiguas**. `343 = 360 - 17` y `338 = 355 - 17` son los pares restantes tras la heurística histórica, no un conteo de huérfanas. Los 17 sitios están clasificados uno por uno en `REGISTERS/ID-AUDIT.md` (sección 4): todos son definiciones o referencias reales. La evidencia `AEO-EVD-0009` está registrada en `REGISTERS/EVIDENCE.md` (VERIFIED). |
| reference | `SESSIONS/AEO-SES-D2-0001.md:58` | - La corrección actual se ejecutó con delegación real a subagentes y revisión independiente; la evidencia de auditoría de IDs está registrada como `AEO-EVD-0009`, y la evidencia de delegación y revisión independiente está registrada como `AEO-EVD-0010` en `REGISTERS/EVIDENCE.md` (no es aprobación del propietario). |
| reference | `SESSIONS/AEO-SES-D2-0001.md:154` | \| `AEO-EVD-0009` \| Auditoría reproducible de IDs AEO (D2-P0.1) \| VERIFIED (registrada en `REGISTERS/EVIDENCE.md`) \| |
| reference | `SESSIONS/AEO-SES-D2-0001.md:243` | \| P0.1-10 (→ P0-4): Informe verificable \| PARTIAL \| Esta sesión + ID-AUDIT \| El informe original no era verificable; el corregido remite a un auditor reproducible, a `AEO-EVD-0009` y a `AEO-EVD-0010` registrada; cierre formal pendiente (FORMAL_CLOSURE=BLOCKED por propietario) \| |
| reference | `SESSIONS/AEO-SES-D2-0001.md:282` | \| Corrección D2-P0.1 \| Delegación real a subagentes y revisión independiente; auditoría de IDs en `AEO-EVD-0009`; delegación/revisión en `AEO-EVD-0010` registrada en `REGISTERS/EVIDENCE.md` \| |
| reference | `SESSIONS/AEO-SES-D2-0001.md:297` | - `AEO-EVD-0009` |
| reference | `SESSIONS/AEO-SES-D2-0002-CONTINUITY.md:89` | \| `AEO-EVD-0009` \| Auditoría reproducible de IDs AEO \| VERIFIED (registrada) \| |
| reference | `SESSIONS/AEO-SES-D2-0002-CONTINUITY.md:150` | 4. Revisar `REGISTERS/EVIDENCE.md` (`AEO-EVD-0009` a `AEO-EVD-0013` registradas), `REGISTERS/REQUIREMENTS.md`, `REGISTERS/TASKS.md`, `REGISTERS/TRACEABILITY.md`, `REGISTERS/RISKS.md`. |
| reference | `SESSIONS/INDEX.md:23` | \| `AEO-SES-D2-0001` \| 2026-12-11 \| D2 \| Piloto P0.1: orquestacion minima funcional \| Cierre técnico/documental local completado — cierre formal D2 pendiente del propietario \| `AEO-EVD-0002`, `AEO-EVD-0004`, `AEO-EVD-0007`, `AEO-EVD-0009`, `AEO-EVD-0010`; informe `REGISTERS/ID-AUDIT.md` (../REGISTERS/ID-AUDIT.md) \| |
| reference | `SESSIONS/INDEX.md:35` | **Nota:** `AEO-EVD-0009` (auditoría reproducible de IDs, VERIFIED y registrada en `REGISTERS/EVIDENCE.md`) y `AEO-EVD-0010` (delegación multiagente y revisión independiente, registrada en `REGISTERS/EVIDENCE.md` por Analyst; ninguna es aprobación del propietario) apoyan la corrección D2-P0.1; `AEO-EVD-0011` registrada en `REGISTERS/EVIDENCE.md` (Analyst; no es aprobación del propietario). Commit base `6c9a87b` no autorizado; commit local de corrección `34a90b0` (no aprueba `6c9a87b`). Baseline verificada: herramienta e informe coinciden (122 IDs/223 definiciones/1188 referencias/1411 ocurrencias/518 pares/462 referencia, 0 sin definición). Segunda revisión independiente: H2-H8 resueltos, N1-N4 resueltos, CORRECTION_REVIEW=PASS, FORMAL_CLOSURE=BLOCKED por propietario; D2 no se declara formalmente cerrada. `AEO-EVD-0013` registra la publicación del PR #128 (7 commits, CI 3/3 PASS, 0 reviews); el merge sigue pendiente de decisión del propietario. |
| reference | `STATUS.md:19` | \| IDs \| Snapshot D2 original `6c9a87b` (base `AEO-EVD-0009`): 116 IDs únicas (112 definidas + 4 externas), 0 sin definición, 0 ambiguas - valores históricos inalterados. Snapshot corrección local `34a90b0`: 122 IDs = 118 definidas + 4 externas. Vigente 2026-12-13: 129 IDs = 125 definidas + 4 externas, 0 sin definición, 0 ambiguas. \| |
| reference | `STATUS.md:43` | \| 116 IDs base (snapshot `6c9a87b`, 112 definidas + 4 externas); 122 IDs snapshot `34a90b0` (118 definidas + 4 externas); 128 IDs snapshot `a143006` (124 definidas + 4 externas); 129 IDs vigente 2026-12-13 (125 definidas + 4 externas); 0 sin definición en todos \| `AEO-EVD-0009`; `REGISTERS/ID-AUDIT.md` \| VERIFIED (snapshot/vigente) \| |
| reference | `STATUS.md:48` | \| `AEO-EVD-0009` a `AEO-EVD-0013` registradas \| `REGISTERS/EVIDENCE.md` \| VERIFIED (registro); no implica aprobación del propietario \| |
| reference | `STATUS.md:84` | `TASK-0006` y `TASK-0007` quedaron `Completed` con la entrega D0 (`be854d7`, `AEO-EVD-0004`). `TASK-0010` a `TASK-0022` quedaron `Completed` con la entrega D1 (`ef5f4ae`). `TASK-0023` quedó `Completed` como ejecución histórica del piloto (no aprobado; `P0.1-5`, `P0.1-8` y `P0.1-12` sin reclasificar; `P0.1-7` PARTIAL). `TASK-0024` está `Completed` (evidencia `AEO-EVD-0009` y `AEO-EVD-0010`; CORRECTION_REVIEW=PASS). `TASK-0026` está `Completed` (cierre técnico/documental de D2-P0.1; `AEO-EVD-0011` registrada; commit local de cierre `ea8acd4`). `TASK-0027` está `Proposed` (declarar profiles.work y revisar ceremonia; `REQ-0005`; perfil ausente y early return de `se ceremony`, sin inventar campos). `TASK-0028` está `Completed` (implementación local `se audit ids` como `DECLARED_SUPPORT`; evidencia `AEO-EVD-0012` registrada por Analyst; autorización del propietario cubrió implementación local; vía `DECLARED_SUPPORT` no exige ADR ni VERSION). `TASK-0025` está `Blocked` por la decisión pendiente sobre el destino de `6c9a87b` y el merge del PR #128; push y PR ya fueron autorizados y ejecutados, el merge no. |

### `EVD-0010` — DEFINED

Notas: 2 filas de indice para la misma definicion: REGISTERS/EVIDENCE.md:34, REGISTERS/EVIDENCE.md:35

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/EVIDENCE.md:388` | ## AEO-EVD-0010 — Delegación multiagente y revisión independiente de la corrección D2-P0.1 |
| index | `REGISTERS/EVIDENCE.md:34` | \| `AEO-EVD-0010` \| Delegación multiagente y revisión independiente de la corrección D2-P0.1 \| VERIFIED \| CORRECTION_REVIEW PASS \| |
| index | `REGISTERS/EVIDENCE.md:35` | \| `AEO-EVD-0010` \| Aprobación y cierre formal del propietario \| BLOCKED \| FORMAL_CLOSURE BLOCKED \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:25` | 5. `AEO-EVD-0010` (`REGISTERS/EVIDENCE.md:34,383-416`): delegación multiagente real y revisión independiente de la corrección D2-P0.1, `VERIFIED / BLOCKED`. Cita sessionIDs de subagentes reales y del revisor adversarial `ses_d979e8853ffeeIN3VFKW4eR2Gh`; primera revisión `PARTIAL` (H2-H8), segunda revisión `PARTIAL` solo N1-N4, revisión final `CORRECTION_REVIEW=PASS` tras resolverlos. La etiqueta `PARTIAL` del registro refleja el estado previo; la revisión local no falló. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:35` | 5. `AEO-EVD-0009` como prueba de revisión independiente: su detalle documenta la auditoría de IDs, no un informe de revisión. No usarla como prueba de revisión; para eso corresponde `AEO-EVD-0010`. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:70` | \| C3 — Selección y coordinación de agentes \| `ARCHITECTURE/TO_BE.md:62-71` \| `PARTIAL` (solo corrección actual; el piloto original sigue `DESIGN-ONLY`) \| `ARCHITECTURE/TO_BE.md:62-71` y `ARCHITECTURE/COMPONENTS.md:38-48` son diseño. Piloto original: un solo agente simuló roles, sin delegación (`SESSIONS/AEO-SES-D2-0001.md:229-233`). Corrección actual: selección y delegación real identificables, con `AEO-EVD-0010` (`REGISTERS/EVIDENCE.md:383-416`) y sessionIDs de subagentes (`ses_d97b46469ffeJKswVHW3hgO4g6` Tester, `ses_d97b464a6ffePynELHOo0yp2R7` Documentation, `ses_d97b464a5ffet8vRptAQGyxtdC` Planner, `ses_d97b464a2ffddVmnKqUNN0RJSz` Analyst, `ses_d97b46467ffekqiUH5rtJ3Lt6I` Architect, `ses_d97a1261dffejvNKZbPo1srtbD` Implementer). Evidencia funcional adicional: comando `se audit ids` implementado (`AEO-EVD-0012`, `AEO-SES-D2-0002`, `TASK-0028` Completed) como DECLARED_SUPPORT del CLI; suite 1834 OK (skipped=2), 300.010 s; `IMPLEMENTATION_REVIEW=PASS`. No es `VERIFIED`: falta recorrido completo aprobado y cierre de D2; la implementación del comando no reclasifica `P0.1-5/8/12`. \| Recorrido completo aprobado, cierre formal de D2, informe final verificable y autorización del propietario para publicar. \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:71` | \| C4 — Ejecución y control \| `ARCHITECTURE/TO_BE.md:73-82` \| `PARTIAL` \| Piloto original: comandos de solo lectura ejecutados sin delegación real (`SESSIONS/AEO-SES-D2-0001.md:141-152`). Corrección actual: delegación real identificable con `AEO-EVD-0010` (`REGISTERS/EVIDENCE.md:383-416`) y sessionIDs de subagentes (`ses_d97b46469ffeJKswVHW3hgO4g6` Tester, `ses_d97b464a6ffePynELHOo0yp2R7` Documentation, `ses_d97b464a5ffet8vRptAQGyxtdC` Planner, `ses_d97b464a2ffddVmnKqUNN0RJSz` Analyst, `ses_d97b46467ffekqiUH5rtJ3Lt6I` Architect, `ses_d97a1261dffejvNKZbPo1srtbD` Implementer). Evidencia funcional adicional: `se audit ids` ejecutable con salida JSON/texto, códigos de salida 0/1/2, `--fail-on-unresolved`, `--report` y `--ref`/`--compare-ref` (AEO-EVD-0012, `REGISTERS/EVIDENCE.md:383-416`); no hay contradicción con `AEO-EVD-0010`: la delegación real existe, pero la capacidad completa no está verificada. Sigue `PARTIAL` por falta de traza completa por tarea, checkpoints, handoffs y cierre formal de D2. \| Traza de ejecución delegada por tarea: estado, checkpoint, handoff, reintentos y consumo; cierre formal de D2; informe final verificable. \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:71` | \| C4 — Ejecución y control \| `ARCHITECTURE/TO_BE.md:73-82` \| `PARTIAL` \| Piloto original: comandos de solo lectura ejecutados sin delegación real (`SESSIONS/AEO-SES-D2-0001.md:141-152`). Corrección actual: delegación real identificable con `AEO-EVD-0010` (`REGISTERS/EVIDENCE.md:383-416`) y sessionIDs de subagentes (`ses_d97b46469ffeJKswVHW3hgO4g6` Tester, `ses_d97b464a6ffePynELHOo0yp2R7` Documentation, `ses_d97b464a5ffet8vRptAQGyxtdC` Planner, `ses_d97b464a2ffddVmnKqUNN0RJSz` Analyst, `ses_d97b46467ffekqiUH5rtJ3Lt6I` Architect, `ses_d97a1261dffejvNKZbPo1srtbD` Implementer). Evidencia funcional adicional: `se audit ids` ejecutable con salida JSON/texto, códigos de salida 0/1/2, `--fail-on-unresolved`, `--report` y `--ref`/`--compare-ref` (AEO-EVD-0012, `REGISTERS/EVIDENCE.md:383-416`); no hay contradicción con `AEO-EVD-0010`: la delegación real existe, pero la capacidad completa no está verificada. Sigue `PARTIAL` por falta de traza completa por tarea, checkpoints, handoffs y cierre formal de D2. \| Traza de ejecución delegada por tarea: estado, checkpoint, handoff, reintentos y consumo; cierre formal de D2; informe final verificable. \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:72` | \| C5 — Verificación y calidad \| `ARCHITECTURE/TO_BE.md:84-92` \| `PARTIAL` \| Piloto original: revisión del mismo ejecutor, no independiente, `P0.1-8` `INCUMPLIDO` (`SESSIONS/AEO-SES-D2-0001.md:156,163,175,190`). Corrección actual: revisión independiente real con `ses_d979e8853ffeeIN3VFKW4eR2Gh` (lente adversarial); primera revisión `PARTIAL` con hallazgos H2-H8, segunda revisión `PARTIAL` solo con N1-N4, revisión final `CORRECTION_REVIEW=PASS` tras resolverlos. Suite final: 1834 tests, OK (skipped=2), 300.010 s; auditor 122 IDs / 118+4 / 0 sin definición; doc_links 5/5; validate PASS 2.105 ms; `IMPLEMENTATION_REVIEW=PASS` (`REGISTERS/EVIDENCE.md:383-416,405`; `REGISTERS/RISKS.md:242`). Evidencia funcional adicional: `se audit ids` verificado con 73 pruebas específicas PASS y auditoría reproducible de IDs (`AEO-EVD-0012`, `REGISTERS/EVIDENCE.md:340-378`). `AEO-EVD-0009` no se usa como prueba de revisión: solo acredita auditoría de IDs; `AEO-EVD-0010` es la evidencia actual de delegación y revisión. C5 sigue `PARTIAL` como capacidad P0 porque falta recorrido completo aprobado y cierre de D2, no porque la revisión local haya fallado. \| Recorrido completo aprobado, cierre formal de D2, informe de revisión independiente aprobado por revisor distinto del ejecutor, decisión del propietario sobre `6c9a87b` para elevar a `VERIFIED`. \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:73` | \| C6 — Memoria y contexto \| `ARCHITECTURE/TO_BE.md:94-103` \| `PARTIAL` \| Documentos canónicos versionados y paquete de continuidad existen. La continuidad reconoce el commit `6c9a87b` como existente y no autorizado (`SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:25,124,133`) y espera ese HEAD (`:166`). No se usó memoria auxiliar. Etiquetar `AEO-EVD-0009` como delegación/revisión excede su contenido (solo auditoría de IDs); para delegación/revisión corresponde `AEO-EVD-0010`. \| Continuidad consistente con HEAD y commits reales, recuperación contextual evidenciada, política de memoria aplicada y etiquetas de evidencia ajustadas a su contenido real; sin contradicciones entre sesión, continuidad y `EVIDENCE.md`. \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:78` | **Lectura de la tabla:** `BLOCKED` en C9 no significa que la matriz no exista; significa que su verificación está impedida por la decisión pendiente y por el incumplimiento documentado. Ninguna fila alcanza `VERIFIED`. El piloto ORIGINAL mantiene C3 sin delegación real, C5 sin revisión independiente y `P0.1-5`/`P0.1-8`/`P0.1-12` como `INCUMPLIDO` (`SESSIONS/AEO-SES-D2-0001.md:229-233,156,163,175,190`); `AEO-EVD-0010` no los reclasifica ni aprueba el commit `6c9a87b` (`REGISTERS/EVIDENCE.md:411`). En la corrección actual, C3 pasa a `PARTIAL` porque hay selección y delegación real identificable con `AEO-EVD-0010` y sessionIDs de subagentes, pero sin recorrido completo aprobado ni cierre; C5 sigue `PARTIAL` como capacidad P0 porque falta recorrido completo aprobado y cierre de D2, no porque la revisión local haya fallado (la revisión final es `CORRECTION_REVIEW=PASS` tras resolver N1-N4). La implementación funcional `se audit ids` (AEO-EVD-0012, `TASK-0028` Completed, suite 1834 OK, `IMPLEMENTATION_REVIEW=PASS`) aporta evidencia observable en C3, C4, C5 y C7, pero no eleva ningún estado a `VERIFIED`: el recorrido P0 aprobado y el cierre formal de D2 siguen faltando, y `P0.1-5/8/12` permanecen `INCUMPLIDO`. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:78` | **Lectura de la tabla:** `BLOCKED` en C9 no significa que la matriz no exista; significa que su verificación está impedida por la decisión pendiente y por el incumplimiento documentado. Ninguna fila alcanza `VERIFIED`. El piloto ORIGINAL mantiene C3 sin delegación real, C5 sin revisión independiente y `P0.1-5`/`P0.1-8`/`P0.1-12` como `INCUMPLIDO` (`SESSIONS/AEO-SES-D2-0001.md:229-233,156,163,175,190`); `AEO-EVD-0010` no los reclasifica ni aprueba el commit `6c9a87b` (`REGISTERS/EVIDENCE.md:411`). En la corrección actual, C3 pasa a `PARTIAL` porque hay selección y delegación real identificable con `AEO-EVD-0010` y sessionIDs de subagentes, pero sin recorrido completo aprobado ni cierre; C5 sigue `PARTIAL` como capacidad P0 porque falta recorrido completo aprobado y cierre de D2, no porque la revisión local haya fallado (la revisión final es `CORRECTION_REVIEW=PASS` tras resolver N1-N4). La implementación funcional `se audit ids` (AEO-EVD-0012, `TASK-0028` Completed, suite 1834 OK, `IMPLEMENTATION_REVIEW=PASS`) aporta evidencia observable en C3, C4, C5 y C7, pero no eleva ningún estado a `VERIFIED`: el recorrido P0 aprobado y el cierre formal de D2 siguen faltando, y `P0.1-5/8/12` permanecen `INCUMPLIDO`. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:91` | D1 (`ef5f4ae`) produjo arquitectura, ADRs, SDD-P0, backlog y estrategia de pruebas; todo eso es diseño. El piloto D2 original (`6c9a87b`) fue documental, de un solo agente y con roles simulados; ejerció partes de C1, C2, C4, C6 y C7, pero sin los artefactos ni la independencia que exige `VERIFIED`. La corrección actual (2026-12-12) usa subagentes reales y revisión independiente adversarial (`AEO-EVD-0010`), lleva C3 a `PARTIAL` y mantiene C5 en `PARTIAL` porque falta recorrido P0 completo aprobado y cierre formal de D2, no por fallo de revisión local (la revisión final es `CORRECTION_REVIEW=PASS` tras resolver N1-N4). Implementación funcional real: `se audit ids` existe como DECLARED_SUPPORT (`AEO-EVD-0012` Analyst, `AEO-SES-D2-0002` Documentation, `TASK-0028` Completed, commit de implementación pendiente), 9 pruebas nuevas, 73 pruebas específicas PASS, suite completa 1834 OK (skipped=2), 300.010 s, `IMPLEMENTATION_REVIEW=PASS`; `commands.json`/`VERSION`/adaptadores intactos, futura promoción a una entrada en `COMMANDS/commands.json` (sin ID asignada) con ADR + `VERSION` no iniciada. C3 ya no es `DESIGN-ONLY` para el estado vigente de la corrección, pero no alcanza `VERIFIED` porque falta recorrido completo aprobado y cierre de D2. C8 está fuera de P0 (`NOT IMPLEMENTED`). C9 sigue `BLOCKED` por el commit no autorizado y la decisión del propietario pendiente. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:101` | \| Evidencia con etiqueta más amplia que su contenido \| C3, C5, C6, C9 \| `AEO-RSK-0010` \| `SESSIONS/AEO-SES-D2-0001.md:105,231` y `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:84` etiquetan `AEO-EVD-0009` como delegación/revisión, pero su detalle solo acredita auditoría de IDs (`REGISTERS/EVIDENCE.md:340-378`); `AEO-EVD-0010` (`REGISTERS/EVIDENCE.md:383-416`) cubre delegación y revisión real, con revisión final `CORRECTION_REVIEW=PASS` tras resolver N1-N4. La etiqueta `PARTIAL` del registro refleja el estado previo, no un fallo de la revisión local. \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:178` | - `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:84` — referencia `AEO-EVD-0009`; `REGISTERS/EVIDENCE.md:383-416` (`AEO-EVD-0010`) cubre delegación multiagente y revisión con sessionIDs. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:189` | - `REGISTERS/EVIDENCE.md:34,383-416` — `AEO-EVD-0010`: delegación multiagente y revisión independiente; sessionIDs de subagentes y del Reviewer `ses_d979e8853ffeeIN3VFKW4eR2Gh`; veredicto `PARTIAL` en el registro (estado previo); revisión final `CORRECTION_REVIEW=PASS` tras resolver N1-N4; pruebas 21/21 auditor y 5/5 `test_doc_links` (`:405`); aprobación del propietario sobre `6c9a87b` y publicación `BLOCKED` (`:407`). |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:243` | - `AEO-EVD-0009` está registrada como `VERIFIED` en `REGISTERS/EVIDENCE.md:33,340-378`; acredita solo la auditoría reproducible de IDs (comandos, métricas, retractación de las 280 huérfanas). No acredita delegación ni revisión independiente. `AEO-EVD-0010` está registrada como `VERIFIED / BLOCKED` en `REGISTERS/EVIDENCE.md:34,383-416`; acredita delegación multiagente real y revisión independiente adversarial, con veredicto `PARTIAL` en el registro (estado previo); revisión final `CORRECTION_REVIEW=PASS` tras resolver N1-N4. `AEO-EVD-0012` (Analyst) y `AEO-SES-D2-0002` (Documentation) registran la implementación funcional real de `se audit ids` como DECLARED_SUPPORT del CLI, con `TASK-0028` Completed, 9 pruebas nuevas, 73 pruebas específicas PASS, suite 1834 OK y `IMPLEMENTATION_REVIEW=PASS`; commit de implementación pendiente. |
| reference | `ARCHITECTURE/ROADMAP.md:78` | - Snapshot corrección local `34a90b0` (autorizada): 56 archivos `.md`, 122 IDs (118 definidas + 4 externas), 0 sin definicion y 0 ambiguas — no aprueba `6c9a87b` retroactivamente. Conteo vigente 2026-12-13: 58 archivos y 129 IDs (125 definidas + 4 externas) en `REGISTERS/ID-AUDIT.md`. `AEO-EVD-0010` registra la delegacion multiagente y revision independiente de la corrección (coordinación; no aprueba el piloto ni el commit). |
| reference | `REGISTERS/BACKLOG-P0.md:119` | Evidencia de la corrección: `AEO-EVD-0009` cubre solo la auditoría de IDs (0 sin definición); `AEO-EVD-0010` cubre la coordinación y la revisión independiente multiagente de la corrección D2-P0.1 (CORRECTION_REVIEW=PASS; no aprueba el piloto ni el commit `6c9a87b`). Revisión final: H2-H8 resueltos; N1-N4 resueltas; la revisión PARTIAL previa queda como antecedente superado. Suite final: 1825 tests, `OK (skipped=2)`, 251.789 s, wrapper 253.394 ms, exit 0. No se declara P0 completo ni D2 cerrada; `P0.1-5`, `P0.1-8` y `P0.1-12` del informe original quedan INCUMPLIDO. |
| reference | `REGISTERS/BACKLOG-P0.md:161` | Dependencias: `TASK-0025` (decisión del propietario sobre merge del PR #128 y destino de `6c9a87b`, sigue `Blocked`), `TASK-0027` (profiles.work y ceremonia, sigue `Proposed`). Evidencia: `AEO-EVD-0009` (auditoría de IDs), `AEO-EVD-0010` (revisión independiente), `AEO-EVD-0012` (implementación local, registrada por Analyst), `AEO-EVD-0013` (publicación del PR #128). |
| reference | `REGISTERS/EVIDENCE.md:426` | - `AEO-EVD-0010` registra la revisión final CORRECTION_REVIEW=PASS; FORMAL_CLOSURE queda BLOCKED por decisión del propietario (fila N). |
| reference | `REGISTERS/EVIDENCE.md:427` | - El piloto original D2-P0.1 mantiene `P0.1-5`, `P0.1-8` y `P0.1-12` como INCUMPLIDO; `AEO-EVD-0010` no los reclasifica ni aprueba el commit `6c9a87b`. |
| reference | `REGISTERS/EVIDENCE.md:444` | \| Relación \| Separa de `AEO-EVD-0009` y `AEO-EVD-0010`; no las reemplaza. El conteo vigente (56 archivos, 122 IDs) no se congela por esta evidencia. \| |
| reference | `REGISTERS/EVIDENCE.md:473` | - `AEO-EVD-0009` conserva sus métricas como snapshot del corpus en `6c9a87b`; `AEO-EVD-0010` conserva su revisión PARTIAL → CORRECTION_REVIEW PASS como antecedente. |
| reference | `REGISTERS/EVIDENCE.md:475` | **Relaciones:** `AEO-EVD-0009`, `AEO-EVD-0010`, `TASK-0025`, `TASK-0026`, `TASK-0027`, `TASK-0028`, `REQ-0005`, `REQ-0012`, `AEO-RSK-D2-0001`. |
| reference | `REGISTERS/EVIDENCE.md:487` | \| Relación \| Separa de `AEO-EVD-0009`/`AEO-EVD-0010`/`AEO-EVD-0011`; no las reemplaza. \| |
| reference | `REGISTERS/EVIDENCE.md:523` | **Relaciones:** `AEO-EVD-0009`, `AEO-EVD-0010`, `AEO-EVD-0011`, `AEO-EVD-0013`, `TASK-0025`, `TASK-0027`, `TASK-0028`, `REQ-0012`, `AEO-RSK-D2-0001`, `SESSIONS/AEO-SES-D2-0002`. |
| reference | `REGISTERS/RISKS.md:240` | \| `AEO-RSK-D2-0001` — D2 sin cierre formal y decisión pendiente sobre `6c9a87b` y PR #128 \| D2 permanece sin cierre formal; el commit `6c9a87b` sigue sin aprobación retroactiva; el PR #128 está abierto con merge pendiente; `TASK-0025` bloqueada. \| `AEO-EVD-0009`, `AEO-EVD-0010`, `AEO-EVD-0013` \| Open \| |
| reference | `REGISTERS/RISKS.md:263` | \| Evidencia \| `AEO-EVD-0009`, `AEO-EVD-0010`, `AEO-EVD-0013` \| |
| reference | `REGISTERS/TASKS.md:508` | \| Evidencia \| `AEO-EVD-0009` (auditoria de IDs: 122 IDs, 118 definidas + 4 externas, 0 sin definicion); `AEO-EVD-0010` (delegacion multiagente y revision independiente: CORRECTION_REVIEW=PASS) \| |
| reference | `REGISTERS/TRACEABILITY.md:34` | \| `AEO-REQ-0012` Primer recorrido P0 \| `AEO-TASK-0020` (SDD), `AEO-TASK-0021` (backlog), `AEO-TASK-0023` (piloto P0.1), `AEO-TASK-0025` (merge del PR #128 y destino de `6c9a87b`; Blocked), `AEO-TASK-0026` (Completed), `AEO-TASK-0028` (Completed) \| `AEO-TASK-0022` (pruebas), `AEO-TASK-0024` (auditoría reproducible) \| `ADR-1005` (propuesta) \| `ARCHITECTURE/SDD-P0.md`, `REGISTERS/BACKLOG-P0.md`, `REGISTERS/ID-AUDIT.md`, `AEO-EVD-0009`, `AEO-EVD-0010`, `AEO-EVD-0011`, `AEO-EVD-0012`, `AEO-EVD-0013`, commit `ef5f4ae` \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:55` | \| `AEO-TASK-0024` Corregir auditoría y estados D2-P0.1 \| Completed \| `AEO-EVD-0009`, `AEO-EVD-0010` \| `REGISTERS/ID-AUDIT.md` (ID-AUDIT.md) \| |
| reference | `REGISTERS/TRACEABILITY.md:61` | `AEO-EVD-0009` registra la auditoría reproducible: 0 IDs sin definición, 0 ambiguas y la retractación de la afirmación histórica de 280 huérfanas. `AEO-EVD-0010` registra la delegación multiagente y la revisión independiente adversarial de la corrección D2-P0.1 (fecha 2026-12-12; antecedente PARTIAL superado, CORRECTION_REVIEW PASS final). `AEO-EVD-0011` registra el cierre técnico/documental D2-P0.1 (VERIFIED) y el cierre formal BLOCKED a la espera de la decisión del propietario. `AEO-EVD-0013` registra la publicación del PR #128 (7 commits, CI 3/3 PASS, 0 reviews; merge pendiente). El piloto no tuvo revisión independiente real en su ejecución original y `P0.1-12` quedó incumplido por el commit no autorizado. D2 no se declara cerrada. |
| reference | `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:94` | \| `AEO-EVD-0010` \| Delegación multiagente y revisión independiente de la corrección D2-P0.1 \| Registrada en `REGISTERS/EVIDENCE.md` (Analyst); no es aprobación del propietario \| |
| reference | `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:154` | 3. Si se aprueba `AEO-EVD-0009` (auditoría, registrada) y `AEO-EVD-0010` (delegación/revisión, registrada en `REGISTERS/EVIDENCE.md`), y se declara el cierre formal de D2 (FORMAL_CLOSURE=BLOCKED por propietario; ni EVD-0009 ni EVD-0010 son aprobación del propietario). |
| reference | `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:154` | 3. Si se aprueba `AEO-EVD-0009` (auditoría, registrada) y `AEO-EVD-0010` (delegación/revisión, registrada en `REGISTERS/EVIDENCE.md`), y se declara el cierre formal de D2 (FORMAL_CLOSURE=BLOCKED por propietario; ni EVD-0009 ni EVD-0010 son aprobación del propietario). |
| reference | `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:179` | 4. Revisar `REGISTERS/EVIDENCE.md` (`AEO-EVD-0009` ya registrada; `AEO-EVD-0010` registrada en `REGISTERS/EVIDENCE.md` por Analyst; ninguna es aprobación del propietario), `REGISTERS/REQUIREMENTS.md`, `REGISTERS/TASKS.md`, `REGISTERS/TRACEABILITY.md`, `REGISTERS/RISKS.md`. |
| reference | `SESSIONS/AEO-SES-D2-0001.md:58` | - La corrección actual se ejecutó con delegación real a subagentes y revisión independiente; la evidencia de auditoría de IDs está registrada como `AEO-EVD-0009`, y la evidencia de delegación y revisión independiente está registrada como `AEO-EVD-0010` en `REGISTERS/EVIDENCE.md` (no es aprobación del propietario). |
| reference | `SESSIONS/AEO-SES-D2-0001.md:76` | \| Analyst \| `ses_d97b464a2ffddVmnKqUNN0RJSz` \| `nvidia/nemotron-3.5-super-vl-120b-a12b` \| Registros y evidencia (`AEO-EVD-0010`) \| Registrada en `REGISTERS/EVIDENCE.md` (no es aprobación del propietario) \| |
| reference | `SESSIONS/AEO-SES-D2-0001.md:155` | \| `AEO-EVD-0010` \| Delegación multiagente y revisión independiente de la corrección D2-P0.1 \| Registrada en `REGISTERS/EVIDENCE.md` (Analyst); no es aprobación del propietario \| |
| reference | `SESSIONS/AEO-SES-D2-0001.md:241` | \| P0.1-8 (→ P0-3): Revisión independiente \| INCUMPLIDO \| Sección 12 \| Auto-revisión del mismo agente en la ejecución original; la corrección usa revisión independiente (`AEO-EVD-0010` registrada en `REGISTERS/EVIDENCE.md`; no es aprobación del propietario) \| |
| reference | `SESSIONS/AEO-SES-D2-0001.md:243` | \| P0.1-10 (→ P0-4): Informe verificable \| PARTIAL \| Esta sesión + ID-AUDIT \| El informe original no era verificable; el corregido remite a un auditor reproducible, a `AEO-EVD-0009` y a `AEO-EVD-0010` registrada; cierre formal pendiente (FORMAL_CLOSURE=BLOCKED por propietario) \| |
| reference | `SESSIONS/AEO-SES-D2-0001.md:282` | \| Corrección D2-P0.1 \| Delegación real a subagentes y revisión independiente; auditoría de IDs en `AEO-EVD-0009`; delegación/revisión en `AEO-EVD-0010` registrada en `REGISTERS/EVIDENCE.md` \| |
| reference | `SESSIONS/AEO-SES-D2-0002-CONTINUITY.md:90` | \| `AEO-EVD-0010` \| Delegación multiagente y revisión independiente de la corrección D2-P0.1 \| Registrada en `REGISTERS/EVIDENCE.md` (Analyst) \| |
| reference | `SESSIONS/INDEX.md:23` | \| `AEO-SES-D2-0001` \| 2026-12-11 \| D2 \| Piloto P0.1: orquestacion minima funcional \| Cierre técnico/documental local completado — cierre formal D2 pendiente del propietario \| `AEO-EVD-0002`, `AEO-EVD-0004`, `AEO-EVD-0007`, `AEO-EVD-0009`, `AEO-EVD-0010`; informe `REGISTERS/ID-AUDIT.md` (../REGISTERS/ID-AUDIT.md) \| |
| reference | `SESSIONS/INDEX.md:35` | **Nota:** `AEO-EVD-0009` (auditoría reproducible de IDs, VERIFIED y registrada en `REGISTERS/EVIDENCE.md`) y `AEO-EVD-0010` (delegación multiagente y revisión independiente, registrada en `REGISTERS/EVIDENCE.md` por Analyst; ninguna es aprobación del propietario) apoyan la corrección D2-P0.1; `AEO-EVD-0011` registrada en `REGISTERS/EVIDENCE.md` (Analyst; no es aprobación del propietario). Commit base `6c9a87b` no autorizado; commit local de corrección `34a90b0` (no aprueba `6c9a87b`). Baseline verificada: herramienta e informe coinciden (122 IDs/223 definiciones/1188 referencias/1411 ocurrencias/518 pares/462 referencia, 0 sin definición). Segunda revisión independiente: H2-H8 resueltos, N1-N4 resueltos, CORRECTION_REVIEW=PASS, FORMAL_CLOSURE=BLOCKED por propietario; D2 no se declara formalmente cerrada. `AEO-EVD-0013` registra la publicación del PR #128 (7 commits, CI 3/3 PASS, 0 reviews); el merge sigue pendiente de decisión del propietario. |
| reference | `STATUS.md:47` | \| Revisión adversarial final: CORRECTION_REVIEW=PASS (H2-H8 resueltos; N1-N4 resueltas; PARTIAL de segunda revisión queda como antecedente superado); FORMAL_CLOSURE=BLOCKED solo por propietario \| Revisor independiente (`AEO-EVD-0010`) \| PASS (revisión); FORMAL_CLOSURE bloqueado \| |
| reference | `STATUS.md:84` | `TASK-0006` y `TASK-0007` quedaron `Completed` con la entrega D0 (`be854d7`, `AEO-EVD-0004`). `TASK-0010` a `TASK-0022` quedaron `Completed` con la entrega D1 (`ef5f4ae`). `TASK-0023` quedó `Completed` como ejecución histórica del piloto (no aprobado; `P0.1-5`, `P0.1-8` y `P0.1-12` sin reclasificar; `P0.1-7` PARTIAL). `TASK-0024` está `Completed` (evidencia `AEO-EVD-0009` y `AEO-EVD-0010`; CORRECTION_REVIEW=PASS). `TASK-0026` está `Completed` (cierre técnico/documental de D2-P0.1; `AEO-EVD-0011` registrada; commit local de cierre `ea8acd4`). `TASK-0027` está `Proposed` (declarar profiles.work y revisar ceremonia; `REQ-0005`; perfil ausente y early return de `se ceremony`, sin inventar campos). `TASK-0028` está `Completed` (implementación local `se audit ids` como `DECLARED_SUPPORT`; evidencia `AEO-EVD-0012` registrada por Analyst; autorización del propietario cubrió implementación local; vía `DECLARED_SUPPORT` no exige ADR ni VERSION). `TASK-0025` está `Blocked` por la decisión pendiente sobre el destino de `6c9a87b` y el merge del PR #128; push y PR ya fueron autorizados y ejecutados, el merge no. |

### `EVD-0011` — DEFINED

Notas: 2 filas de indice para la misma definicion: REGISTERS/EVIDENCE.md:36, REGISTERS/EVIDENCE.md:37

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/EVIDENCE.md:436` | ## AEO-EVD-0011 — Cierre técnico/documental D2-P0.1 y preparación del siguiente incremento |
| index | `REGISTERS/EVIDENCE.md:36` | \| `AEO-EVD-0011` \| Cierre técnico/documental D2-P0.1 y preparación del siguiente incremento \| VERIFIED \| Cierre técnico PASS \| |
| index | `REGISTERS/EVIDENCE.md:37` | \| `AEO-EVD-0011` \| Cierre formal del propietario sobre `6c9a87b` y publicación \| BLOCKED \| FORMAL_CLOSURE BLOCKED \| |
| reference | `REGISTERS/EVIDENCE.md:470` | - `AEO-EVD-0011` no congela el conteo vigente: tras añadir esta evidencia y las tareas `TASK-0026`/`TASK-0027`/`TASK-0028`, el conteo reproducible es el comando, no una cifra congelada. |
| reference | `REGISTERS/EVIDENCE.md:487` | \| Relación \| Separa de `AEO-EVD-0009`/`AEO-EVD-0010`/`AEO-EVD-0011`; no las reemplaza. \| |
| reference | `REGISTERS/EVIDENCE.md:523` | **Relaciones:** `AEO-EVD-0009`, `AEO-EVD-0010`, `AEO-EVD-0011`, `AEO-EVD-0013`, `TASK-0025`, `TASK-0027`, `TASK-0028`, `REQ-0012`, `AEO-RSK-D2-0001`, `SESSIONS/AEO-SES-D2-0002`. |
| reference | `REGISTERS/EVIDENCE.md:552` | **Relaciones:** `AEO-EVD-0009`, `AEO-EVD-0011`, `AEO-EVD-0012`, `TASK-0025`, `TASK-0026`, `TASK-0028`, `REQ-0005`, `REQ-0012`, `AEO-RSK-D2-0001`, `SESSIONS/AEO-SES-D2-0002`, PR #128. |
| reference | `REGISTERS/TASKS.md:552` | \| Evidencia \| `AEO-EVD-0011` (registrada por Analyst) \| |
| reference | `REGISTERS/TASKS.md:558` | **Resultado:** cierre técnico/documental de D2-P0.1 completado. `AEO-EVD-0011` fue registrada por el Analyst y el commit local de cierre `ea8acd4` fue creado por el coordinador. `P0.1-12` queda INCUMPLIDO (no se reclasifica ni se aprueba el piloto ni `6c9a87b`). |
| reference | `REGISTERS/TRACEABILITY.md:27` | \| `AEO-REQ-0005` Gobernanza \| `AEO-TASK-0001`, `AEO-TASK-0002`, `AEO-TASK-0004`, `AEO-TASK-0025` (Blocked), `AEO-TASK-0026` (Completed) \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0001`, `AEO-EVD-0003`, `AEO-EVD-0011`, `AEO-EVD-0013` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:34` | \| `AEO-REQ-0012` Primer recorrido P0 \| `AEO-TASK-0020` (SDD), `AEO-TASK-0021` (backlog), `AEO-TASK-0023` (piloto P0.1), `AEO-TASK-0025` (merge del PR #128 y destino de `6c9a87b`; Blocked), `AEO-TASK-0026` (Completed), `AEO-TASK-0028` (Completed) \| `AEO-TASK-0022` (pruebas), `AEO-TASK-0024` (auditoría reproducible) \| `ADR-1005` (propuesta) \| `ARCHITECTURE/SDD-P0.md`, `REGISTERS/BACKLOG-P0.md`, `REGISTERS/ID-AUDIT.md`, `AEO-EVD-0009`, `AEO-EVD-0010`, `AEO-EVD-0011`, `AEO-EVD-0012`, `AEO-EVD-0013`, commit `ef5f4ae` \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:57` | \| `AEO-TASK-0026` Cierre técnico/documental D2-P0.1 y preparación del siguiente incremento \| Completed \| `AEO-EVD-0011` \| `REGISTERS/EVIDENCE.md` \| |
| reference | `REGISTERS/TRACEABILITY.md:58` | \| `AEO-TASK-0027` Declarar `profiles.work` y revisar ceremonia \| Proposed \| `TASK-0026` \| `AEO-EVD-0011` \| |
| reference | `REGISTERS/TRACEABILITY.md:61` | `AEO-EVD-0009` registra la auditoría reproducible: 0 IDs sin definición, 0 ambiguas y la retractación de la afirmación histórica de 280 huérfanas. `AEO-EVD-0010` registra la delegación multiagente y la revisión independiente adversarial de la corrección D2-P0.1 (fecha 2026-12-12; antecedente PARTIAL superado, CORRECTION_REVIEW PASS final). `AEO-EVD-0011` registra el cierre técnico/documental D2-P0.1 (VERIFIED) y el cierre formal BLOCKED a la espera de la decisión del propietario. `AEO-EVD-0013` registra la publicación del PR #128 (7 commits, CI 3/3 PASS, 0 reviews; merge pendiente). El piloto no tuvo revisión independiente real en su ejecución original y `P0.1-12` quedó incumplido por el commit no autorizado. D2 no se declara cerrada. |
| reference | `REGISTERS/TRACEABILITY.md:103` | - D2-P0.1: `TASK-0023` → `Completed` (piloto documental); `TASK-0024` → `Completed` (corrección, revisión final CORRECTION_REVIEW PASS y suite final OK); `TASK-0025` → `Blocked` (decisión del propietario sobre merge del PR #128 y destino de `6c9a87b`; FORMAL_CLOSURE BLOCKED); `TASK-0026` → `Completed` (cierre técnico/documental, `AEO-EVD-0011`); `TASK-0027` → `Proposed` (declarar `profiles.work` y revisar ceremonia); `TASK-0028` → `Completed` (implementación funcional `se audit ids`, `AEO-EVD-0012`, publicada en PR #128 según `AEO-EVD-0013`; declared support, no contrato gobernado). |
| reference | `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:95` | \| `AEO-EVD-0011` \| Cierre técnico/documental actual de la corrección D2-P0.1 \| Por registrar (Analyst); no es aprobación del propietario \| |
| reference | `SESSIONS/AEO-SES-D2-0001.md:65` | `AEO-EVD-0011` registrará el cierre técnico/documental actual (Analyst la añadirá); no es aprobación del propietario y no declara D2 formalmente cerrado. |
| reference | `SESSIONS/AEO-SES-D2-0002-CONTINUITY.md:91` | \| `AEO-EVD-0011` \| Cierre técnico/documental actual de la corrección D2-P0.1 \| Registrada en `REGISTERS/EVIDENCE.md` (Analyst); no es aprobación del propietario \| |
| reference | `SESSIONS/INDEX.md:35` | **Nota:** `AEO-EVD-0009` (auditoría reproducible de IDs, VERIFIED y registrada en `REGISTERS/EVIDENCE.md`) y `AEO-EVD-0010` (delegación multiagente y revisión independiente, registrada en `REGISTERS/EVIDENCE.md` por Analyst; ninguna es aprobación del propietario) apoyan la corrección D2-P0.1; `AEO-EVD-0011` registrada en `REGISTERS/EVIDENCE.md` (Analyst; no es aprobación del propietario). Commit base `6c9a87b` no autorizado; commit local de corrección `34a90b0` (no aprueba `6c9a87b`). Baseline verificada: herramienta e informe coinciden (122 IDs/223 definiciones/1188 referencias/1411 ocurrencias/518 pares/462 referencia, 0 sin definición). Segunda revisión independiente: H2-H8 resueltos, N1-N4 resueltos, CORRECTION_REVIEW=PASS, FORMAL_CLOSURE=BLOCKED por propietario; D2 no se declara formalmente cerrada. `AEO-EVD-0013` registra la publicación del PR #128 (7 commits, CI 3/3 PASS, 0 reviews); el merge sigue pendiente de decisión del propietario. |
| reference | `STATUS.md:27` | AEO está en D2 (piloto documental P0.1), **In Progress**. D0 y D1 están cerradas (`be854d7`, `ef5f4ae`). Cierre técnico y documental de D2-P0.1 completado: `TASK-0026` `Completed` con `AEO-EVD-0011` registrada y commit local de cierre `ea8acd4`; `TASK-0025` `Blocked` por la decisión pendiente sobre el destino de `6c9a87b` y el merge del PR #128. Implementación local `se audit ids` entregada como `DECLARED_SUPPORT` (`AEO-EVD-0012`). PR #128 abierto con 7 commits, CI 3/3 PASS y 0 reviews; sin merge. `6c9a87b` sigue sin autorización retroactiva y `P0.1-12` INCUMPLIDO; D2 no se reconoce cerrada formalmente. No se escribió memoria auxiliar y G2/G3 siguen pendientes de aprobación del propietario. |
| reference | `STATUS.md:84` | `TASK-0006` y `TASK-0007` quedaron `Completed` con la entrega D0 (`be854d7`, `AEO-EVD-0004`). `TASK-0010` a `TASK-0022` quedaron `Completed` con la entrega D1 (`ef5f4ae`). `TASK-0023` quedó `Completed` como ejecución histórica del piloto (no aprobado; `P0.1-5`, `P0.1-8` y `P0.1-12` sin reclasificar; `P0.1-7` PARTIAL). `TASK-0024` está `Completed` (evidencia `AEO-EVD-0009` y `AEO-EVD-0010`; CORRECTION_REVIEW=PASS). `TASK-0026` está `Completed` (cierre técnico/documental de D2-P0.1; `AEO-EVD-0011` registrada; commit local de cierre `ea8acd4`). `TASK-0027` está `Proposed` (declarar profiles.work y revisar ceremonia; `REQ-0005`; perfil ausente y early return de `se ceremony`, sin inventar campos). `TASK-0028` está `Completed` (implementación local `se audit ids` como `DECLARED_SUPPORT`; evidencia `AEO-EVD-0012` registrada por Analyst; autorización del propietario cubrió implementación local; vía `DECLARED_SUPPORT` no exige ADR ni VERSION). `TASK-0025` está `Blocked` por la decisión pendiente sobre el destino de `6c9a87b` y el merge del PR #128; push y PR ya fueron autorizados y ejecutados, el merge no. |

### `EVD-0012` — DEFINED

Notas: 2 filas de indice para la misma definicion: REGISTERS/EVIDENCE.md:38, REGISTERS/EVIDENCE.md:39

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/EVIDENCE.md:479` | ## AEO-EVD-0012 — Implementación funcional `se audit ids` como declared support |
| index | `REGISTERS/EVIDENCE.md:38` | \| `AEO-EVD-0012` \| Implementación funcional `se audit ids` como declared support \| VERIFIED \| Implementación técnica PASS \| |
| index | `REGISTERS/EVIDENCE.md:39` | \| `AEO-EVD-0012` \| Cierre formal y promoción a contrato gobernado del propietario \| BLOCKED \| FORMAL_CLOSURE BLOCKED \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:9` | \| Base observada \| `HEAD publicado = a14300664821153504a4202dd3115f891cbbcb27` (PR #128, `AEO-EVD-0013`); `270a0f8` cierre técnico y `34a90b0` corrección; `6c9a87b06b7ef5e2123a9704f72fb7ba5dc98c4a` solo commit original D2 no autorizado; implementación `se audit ids` como DECLARED_SUPPORT con `AEO-EVD-0012` (Analyst), `AEO-EVD-0013` (publicación) y `AEO-SES-D2-0002` (Documentation), `TASK-0028` Completed; `CORRECTION_REVIEW=PASS`, `IMPLEMENTATION_REVIEW=PASS`, `FORMAL_CLOSURE=BLOCKED`; suite completa coordinador: 1834 tests, OK (skipped=2), 300.010 s; auditor 122 IDs / 118+4 / 0 sin definición (snapshot `34a90b0`) y 129 IDs vigentes 2026-12-13; doc_links 5/5; validate PASS 2.105 ms; `D2` no cerrada \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:26` | 6. `AEO-EVD-0012` (Analyst) y `AEO-SES-D2-0002` (Documentation): implementación funcional real del comando `se audit ids` (adaptador fino sobre el motor existente `SCRIPTS/aeo_id_audit.py`, sin reconstruirlo), registrada como DECLARED_SUPPORT en el CLI (no contrato gobernado), con `TASK-0028` Completed y 9 pruebas nuevas; 73 pruebas específicas PASS; suite completa 1834 OK (skipped=2), 300.010 s; `IMPLEMENTATION_REVIEW=PASS`. Commit de implementación pendiente; `commands.json`/`VERSION`/adaptadores intactos; futura promoción a una entrada en `COMMANDS/commands.json` (sin ID asignada) con ADR + `VERSION` no iniciada. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:70` | \| C3 — Selección y coordinación de agentes \| `ARCHITECTURE/TO_BE.md:62-71` \| `PARTIAL` (solo corrección actual; el piloto original sigue `DESIGN-ONLY`) \| `ARCHITECTURE/TO_BE.md:62-71` y `ARCHITECTURE/COMPONENTS.md:38-48` son diseño. Piloto original: un solo agente simuló roles, sin delegación (`SESSIONS/AEO-SES-D2-0001.md:229-233`). Corrección actual: selección y delegación real identificables, con `AEO-EVD-0010` (`REGISTERS/EVIDENCE.md:383-416`) y sessionIDs de subagentes (`ses_d97b46469ffeJKswVHW3hgO4g6` Tester, `ses_d97b464a6ffePynELHOo0yp2R7` Documentation, `ses_d97b464a5ffet8vRptAQGyxtdC` Planner, `ses_d97b464a2ffddVmnKqUNN0RJSz` Analyst, `ses_d97b46467ffekqiUH5rtJ3Lt6I` Architect, `ses_d97a1261dffejvNKZbPo1srtbD` Implementer). Evidencia funcional adicional: comando `se audit ids` implementado (`AEO-EVD-0012`, `AEO-SES-D2-0002`, `TASK-0028` Completed) como DECLARED_SUPPORT del CLI; suite 1834 OK (skipped=2), 300.010 s; `IMPLEMENTATION_REVIEW=PASS`. No es `VERIFIED`: falta recorrido completo aprobado y cierre de D2; la implementación del comando no reclasifica `P0.1-5/8/12`. \| Recorrido completo aprobado, cierre formal de D2, informe final verificable y autorización del propietario para publicar. \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:71` | \| C4 — Ejecución y control \| `ARCHITECTURE/TO_BE.md:73-82` \| `PARTIAL` \| Piloto original: comandos de solo lectura ejecutados sin delegación real (`SESSIONS/AEO-SES-D2-0001.md:141-152`). Corrección actual: delegación real identificable con `AEO-EVD-0010` (`REGISTERS/EVIDENCE.md:383-416`) y sessionIDs de subagentes (`ses_d97b46469ffeJKswVHW3hgO4g6` Tester, `ses_d97b464a6ffePynELHOo0yp2R7` Documentation, `ses_d97b464a5ffet8vRptAQGyxtdC` Planner, `ses_d97b464a2ffddVmnKqUNN0RJSz` Analyst, `ses_d97b46467ffekqiUH5rtJ3Lt6I` Architect, `ses_d97a1261dffejvNKZbPo1srtbD` Implementer). Evidencia funcional adicional: `se audit ids` ejecutable con salida JSON/texto, códigos de salida 0/1/2, `--fail-on-unresolved`, `--report` y `--ref`/`--compare-ref` (AEO-EVD-0012, `REGISTERS/EVIDENCE.md:383-416`); no hay contradicción con `AEO-EVD-0010`: la delegación real existe, pero la capacidad completa no está verificada. Sigue `PARTIAL` por falta de traza completa por tarea, checkpoints, handoffs y cierre formal de D2. \| Traza de ejecución delegada por tarea: estado, checkpoint, handoff, reintentos y consumo; cierre formal de D2; informe final verificable. \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:72` | \| C5 — Verificación y calidad \| `ARCHITECTURE/TO_BE.md:84-92` \| `PARTIAL` \| Piloto original: revisión del mismo ejecutor, no independiente, `P0.1-8` `INCUMPLIDO` (`SESSIONS/AEO-SES-D2-0001.md:156,163,175,190`). Corrección actual: revisión independiente real con `ses_d979e8853ffeeIN3VFKW4eR2Gh` (lente adversarial); primera revisión `PARTIAL` con hallazgos H2-H8, segunda revisión `PARTIAL` solo con N1-N4, revisión final `CORRECTION_REVIEW=PASS` tras resolverlos. Suite final: 1834 tests, OK (skipped=2), 300.010 s; auditor 122 IDs / 118+4 / 0 sin definición; doc_links 5/5; validate PASS 2.105 ms; `IMPLEMENTATION_REVIEW=PASS` (`REGISTERS/EVIDENCE.md:383-416,405`; `REGISTERS/RISKS.md:242`). Evidencia funcional adicional: `se audit ids` verificado con 73 pruebas específicas PASS y auditoría reproducible de IDs (`AEO-EVD-0012`, `REGISTERS/EVIDENCE.md:340-378`). `AEO-EVD-0009` no se usa como prueba de revisión: solo acredita auditoría de IDs; `AEO-EVD-0010` es la evidencia actual de delegación y revisión. C5 sigue `PARTIAL` como capacidad P0 porque falta recorrido completo aprobado y cierre de D2, no porque la revisión local haya fallado. \| Recorrido completo aprobado, cierre formal de D2, informe de revisión independiente aprobado por revisor distinto del ejecutor, decisión del propietario sobre `6c9a87b` para elevar a `VERIFIED`. \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:78` | **Lectura de la tabla:** `BLOCKED` en C9 no significa que la matriz no exista; significa que su verificación está impedida por la decisión pendiente y por el incumplimiento documentado. Ninguna fila alcanza `VERIFIED`. El piloto ORIGINAL mantiene C3 sin delegación real, C5 sin revisión independiente y `P0.1-5`/`P0.1-8`/`P0.1-12` como `INCUMPLIDO` (`SESSIONS/AEO-SES-D2-0001.md:229-233,156,163,175,190`); `AEO-EVD-0010` no los reclasifica ni aprueba el commit `6c9a87b` (`REGISTERS/EVIDENCE.md:411`). En la corrección actual, C3 pasa a `PARTIAL` porque hay selección y delegación real identificable con `AEO-EVD-0010` y sessionIDs de subagentes, pero sin recorrido completo aprobado ni cierre; C5 sigue `PARTIAL` como capacidad P0 porque falta recorrido completo aprobado y cierre de D2, no porque la revisión local haya fallado (la revisión final es `CORRECTION_REVIEW=PASS` tras resolver N1-N4). La implementación funcional `se audit ids` (AEO-EVD-0012, `TASK-0028` Completed, suite 1834 OK, `IMPLEMENTATION_REVIEW=PASS`) aporta evidencia observable en C3, C4, C5 y C7, pero no eleva ningún estado a `VERIFIED`: el recorrido P0 aprobado y el cierre formal de D2 siguen faltando, y `P0.1-5/8/12` permanecen `INCUMPLIDO`. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:91` | D1 (`ef5f4ae`) produjo arquitectura, ADRs, SDD-P0, backlog y estrategia de pruebas; todo eso es diseño. El piloto D2 original (`6c9a87b`) fue documental, de un solo agente y con roles simulados; ejerció partes de C1, C2, C4, C6 y C7, pero sin los artefactos ni la independencia que exige `VERIFIED`. La corrección actual (2026-12-12) usa subagentes reales y revisión independiente adversarial (`AEO-EVD-0010`), lleva C3 a `PARTIAL` y mantiene C5 en `PARTIAL` porque falta recorrido P0 completo aprobado y cierre formal de D2, no por fallo de revisión local (la revisión final es `CORRECTION_REVIEW=PASS` tras resolver N1-N4). Implementación funcional real: `se audit ids` existe como DECLARED_SUPPORT (`AEO-EVD-0012` Analyst, `AEO-SES-D2-0002` Documentation, `TASK-0028` Completed, commit de implementación pendiente), 9 pruebas nuevas, 73 pruebas específicas PASS, suite completa 1834 OK (skipped=2), 300.010 s, `IMPLEMENTATION_REVIEW=PASS`; `commands.json`/`VERSION`/adaptadores intactos, futura promoción a una entrada en `COMMANDS/commands.json` (sin ID asignada) con ADR + `VERSION` no iniciada. C3 ya no es `DESIGN-ONLY` para el estado vigente de la corrección, pero no alcanza `VERIFIED` porque falta recorrido completo aprobado y cierre de D2. C8 está fuera de P0 (`NOT IMPLEMENTED`). C9 sigue `BLOCKED` por el commit no autorizado y la decisión del propietario pendiente. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:243` | - `AEO-EVD-0009` está registrada como `VERIFIED` en `REGISTERS/EVIDENCE.md:33,340-378`; acredita solo la auditoría reproducible de IDs (comandos, métricas, retractación de las 280 huérfanas). No acredita delegación ni revisión independiente. `AEO-EVD-0010` está registrada como `VERIFIED / BLOCKED` en `REGISTERS/EVIDENCE.md:34,383-416`; acredita delegación multiagente real y revisión independiente adversarial, con veredicto `PARTIAL` en el registro (estado previo); revisión final `CORRECTION_REVIEW=PASS` tras resolver N1-N4. `AEO-EVD-0012` (Analyst) y `AEO-SES-D2-0002` (Documentation) registran la implementación funcional real de `se audit ids` como DECLARED_SUPPORT del CLI, con `TASK-0028` Completed, 9 pruebas nuevas, 73 pruebas específicas PASS, suite 1834 OK y `IMPLEMENTATION_REVIEW=PASS`; commit de implementación pendiente. |
| reference | `ARCHITECTURE/ROADMAP.md:79` | - Implementación local entregada (`DECLARED_SUPPORT`): `se audit ids` sobre `SCRIPTS/aeo_id_audit.py` sin reconstruir el motor; `TASK-0028` `Completed`; evidencia `AEO-EVD-0012` (registrada por Analyst); 73 pruebas específicas PASS; revisor IMPLEMENTATION_REVIEW=PASS; suite completa 1834 tests `OK (skipped=2)`, 300.010 s, exit 0; `se validate` PASS. Baseline anterior `270a0f8`; commit de implementación `a143006`, publicado en el PR #128 (`AEO-EVD-0013`, 7 commits, CI 3/3 PASS, 0 reviews). |
| reference | `README.md:19` | \| Implementacion \| `se audit ids` local autorizada y entregada como `DECLARED_SUPPORT` (`AEO-EVD-0012`); no promovida a contrato gobernado \| |
| reference | `REGISTERS/BACKLOG-P0.md:153` | \| Analyst \| Registra `AEO-EVD-0012`; valida coincidencia herramienta–informe. \| |
| reference | `REGISTERS/BACKLOG-P0.md:161` | Dependencias: `TASK-0025` (decisión del propietario sobre merge del PR #128 y destino de `6c9a87b`, sigue `Blocked`), `TASK-0027` (profiles.work y ceremonia, sigue `Proposed`). Evidencia: `AEO-EVD-0009` (auditoría de IDs), `AEO-EVD-0010` (revisión independiente), `AEO-EVD-0012` (implementación local, registrada por Analyst), `AEO-EVD-0013` (publicación del PR #128). |
| reference | `REGISTERS/EVIDENCE.md:510` | \| I \| `TASK-0028` Completed con `AEO-EVD-0012` y sesión D2-0002; `TASK-0025` Blocked; `TASK-0027` Proposed; `FORMAL_CLOSURE` BLOCKED \| `REGISTERS/TASKS.md`, `REGISTERS/TRACEABILITY.md` \| VERIFIED \| Estados de tareas \| |
| reference | `REGISTERS/EVIDENCE.md:517` | - `AEO-EVD-0012` registra una implementación funcional como declared support; no es un contrato gobernado ni eleva `VERSION` ni requiere ADR. |
| reference | `REGISTERS/EVIDENCE.md:535` | \| Relación \| Documenta la publicación efectiva del PR #128; no reemplaza `AEO-EVD-0012` ni aprueba `6c9a87b` \| |
| reference | `REGISTERS/EVIDENCE.md:552` | **Relaciones:** `AEO-EVD-0009`, `AEO-EVD-0011`, `AEO-EVD-0012`, `TASK-0025`, `TASK-0026`, `TASK-0028`, `REQ-0005`, `REQ-0012`, `AEO-RSK-D2-0001`, `SESSIONS/AEO-SES-D2-0002`, PR #128. |
| reference | `REGISTERS/TASKS.md:596` | \| Evidencia \| `AEO-EVD-0012` (registrada por Analyst) \| |
| reference | `REGISTERS/TRACEABILITY.md:34` | \| `AEO-REQ-0012` Primer recorrido P0 \| `AEO-TASK-0020` (SDD), `AEO-TASK-0021` (backlog), `AEO-TASK-0023` (piloto P0.1), `AEO-TASK-0025` (merge del PR #128 y destino de `6c9a87b`; Blocked), `AEO-TASK-0026` (Completed), `AEO-TASK-0028` (Completed) \| `AEO-TASK-0022` (pruebas), `AEO-TASK-0024` (auditoría reproducible) \| `ADR-1005` (propuesta) \| `ARCHITECTURE/SDD-P0.md`, `REGISTERS/BACKLOG-P0.md`, `REGISTERS/ID-AUDIT.md`, `AEO-EVD-0009`, `AEO-EVD-0010`, `AEO-EVD-0011`, `AEO-EVD-0012`, `AEO-EVD-0013`, commit `ef5f4ae` \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:47` | - `TASK-0028` implementó `se audit ids` como `DECLARED_SUPPORT` (`AEO-EVD-0012`); el push y el PR fueron autorizados el 2026-12-13 y el PR #128 quedó abierto con 7 commits y CI 3/3 PASS (`AEO-EVD-0013`). El merge sigue pendiente. |
| reference | `REGISTERS/TRACEABILITY.md:59` | \| `AEO-TASK-0028` Autorizar e implementar `se audit ids` \| Completed \| `AEO-EVD-0012`, `AEO-EVD-0013`, sesión `AEO-SES-D2-0002` \| `REGISTERS/EVIDENCE.md`, `SESSIONS/AEO-SES-D2-0002.md` \| |
| reference | `REGISTERS/TRACEABILITY.md:103` | - D2-P0.1: `TASK-0023` → `Completed` (piloto documental); `TASK-0024` → `Completed` (corrección, revisión final CORRECTION_REVIEW PASS y suite final OK); `TASK-0025` → `Blocked` (decisión del propietario sobre merge del PR #128 y destino de `6c9a87b`; FORMAL_CLOSURE BLOCKED); `TASK-0026` → `Completed` (cierre técnico/documental, `AEO-EVD-0011`); `TASK-0027` → `Proposed` (declarar `profiles.work` y revisar ceremonia); `TASK-0028` → `Completed` (implementación funcional `se audit ids`, `AEO-EVD-0012`, publicada en PR #128 según `AEO-EVD-0013`; declared support, no contrato gobernado). |
| reference | `SESSIONS/AEO-SES-D2-0002-CONTINUITY.md:87` | \| `AEO-EVD-0012` \| Implementación funcional de `se audit ids` (D2-P0.1) \| Registrada en `REGISTERS/EVIDENCE.md` \| |
| reference | `SESSIONS/AEO-SES-D2-0002-CONTINUITY.md:120` | 1. Si se aprueba la implementación y `AEO-EVD-0012`. |
| reference | `SESSIONS/AEO-SES-D2-0002-CONTINUITY.md:171` | 1. ¿Aprueba la implementación de `se audit ids` y `AEO-EVD-0012`? |
| reference | `SESSIONS/AEO-SES-D2-0002.md:33` | \| Analyst \| `ses_d97b464a2ffddVmnKqUNN0RJSz` \| `nvidia/nemotron-3.5-super-vl-120b-a12b` \| Registro de evidencia `AEO-EVD-0012` \| En registro \| |
| reference | `SESSIONS/AEO-SES-D2-0002.md:77` | \| `AEO-EVD-0012` \| Implementación funcional de `se audit ids` (D2-P0.1) \| |
| reference | `SESSIONS/INDEX.md:24` | \| `AEO-SES-D2-0002` \| 2026-12-12 (actualizada 2026-12-13) \| D2 \| Implementacion funcional: adaptador se audit ids y publicacion del PR #128 \| Cierre técnico/documental local completado — PR #128 abierto; cierre formal D2 pendiente del propietario \| `AEO-EVD-0012`, `AEO-EVD-0013`; PR #128; paquete `AEO-SES-D2-0002-CONTINUITY.md` (AEO-SES-D2-0002-CONTINUITY.md) \| |
| reference | `STATUS.md:27` | AEO está en D2 (piloto documental P0.1), **In Progress**. D0 y D1 están cerradas (`be854d7`, `ef5f4ae`). Cierre técnico y documental de D2-P0.1 completado: `TASK-0026` `Completed` con `AEO-EVD-0011` registrada y commit local de cierre `ea8acd4`; `TASK-0025` `Blocked` por la decisión pendiente sobre el destino de `6c9a87b` y el merge del PR #128. Implementación local `se audit ids` entregada como `DECLARED_SUPPORT` (`AEO-EVD-0012`). PR #128 abierto con 7 commits, CI 3/3 PASS y 0 reviews; sin merge. `6c9a87b` sigue sin autorización retroactiva y `P0.1-12` INCUMPLIDO; D2 no se reconoce cerrada formalmente. No se escribió memoria auxiliar y G2/G3 siguen pendientes de aprobación del propietario. |
| reference | `STATUS.md:84` | `TASK-0006` y `TASK-0007` quedaron `Completed` con la entrega D0 (`be854d7`, `AEO-EVD-0004`). `TASK-0010` a `TASK-0022` quedaron `Completed` con la entrega D1 (`ef5f4ae`). `TASK-0023` quedó `Completed` como ejecución histórica del piloto (no aprobado; `P0.1-5`, `P0.1-8` y `P0.1-12` sin reclasificar; `P0.1-7` PARTIAL). `TASK-0024` está `Completed` (evidencia `AEO-EVD-0009` y `AEO-EVD-0010`; CORRECTION_REVIEW=PASS). `TASK-0026` está `Completed` (cierre técnico/documental de D2-P0.1; `AEO-EVD-0011` registrada; commit local de cierre `ea8acd4`). `TASK-0027` está `Proposed` (declarar profiles.work y revisar ceremonia; `REQ-0005`; perfil ausente y early return de `se ceremony`, sin inventar campos). `TASK-0028` está `Completed` (implementación local `se audit ids` como `DECLARED_SUPPORT`; evidencia `AEO-EVD-0012` registrada por Analyst; autorización del propietario cubrió implementación local; vía `DECLARED_SUPPORT` no exige ADR ni VERSION). `TASK-0025` está `Blocked` por la decisión pendiente sobre el destino de `6c9a87b` y el merge del PR #128; push y PR ya fueron autorizados y ejecutados, el merge no. |

### `EVD-0013` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/EVIDENCE.md:527` | ## AEO-EVD-0013 - Publicación del PR #128 y verificación de su estado |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:9` | \| Base observada \| `HEAD publicado = a14300664821153504a4202dd3115f891cbbcb27` (PR #128, `AEO-EVD-0013`); `270a0f8` cierre técnico y `34a90b0` corrección; `6c9a87b06b7ef5e2123a9704f72fb7ba5dc98c4a` solo commit original D2 no autorizado; implementación `se audit ids` como DECLARED_SUPPORT con `AEO-EVD-0012` (Analyst), `AEO-EVD-0013` (publicación) y `AEO-SES-D2-0002` (Documentation), `TASK-0028` Completed; `CORRECTION_REVIEW=PASS`, `IMPLEMENTATION_REVIEW=PASS`, `FORMAL_CLOSURE=BLOCKED`; suite completa coordinador: 1834 tests, OK (skipped=2), 300.010 s; auditor 122 IDs / 118+4 / 0 sin definición (snapshot `34a90b0`) y 129 IDs vigentes 2026-12-13; doc_links 5/5; validate PASS 2.105 ms; `D2` no cerrada \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:9` | \| Base observada \| `HEAD publicado = a14300664821153504a4202dd3115f891cbbcb27` (PR #128, `AEO-EVD-0013`); `270a0f8` cierre técnico y `34a90b0` corrección; `6c9a87b06b7ef5e2123a9704f72fb7ba5dc98c4a` solo commit original D2 no autorizado; implementación `se audit ids` como DECLARED_SUPPORT con `AEO-EVD-0012` (Analyst), `AEO-EVD-0013` (publicación) y `AEO-SES-D2-0002` (Documentation), `TASK-0028` Completed; `CORRECTION_REVIEW=PASS`, `IMPLEMENTATION_REVIEW=PASS`, `FORMAL_CLOSURE=BLOCKED`; suite completa coordinador: 1834 tests, OK (skipped=2), 300.010 s; auditor 122 IDs / 118+4 / 0 sin definición (snapshot `34a90b0`) y 129 IDs vigentes 2026-12-13; doc_links 5/5; validate PASS 2.105 ms; `D2` no cerrada \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:76` | \| C9 — Gobernanza \| `ARCHITECTURE/TO_BE.md:126-134` \| `BLOCKED` \| Matriz de permisos en diseño (`ARCHITECTURE/TO_BE.md:202-219`, `GOVERNANCE/APPROVALS.md:27-46`). Commit `6c9a87b` existe sin autorización retroactiva; fue incluido en la rama publicada y en el PR #128, sin merge; `P0.1-12` `INCUMPLIDO` (`SESSIONS/AEO-SES-D2-0001.md:52,194`; continuidad `:25,124,133`). Decisión del propietario pendiente; `D2` sin cierre formal. `AEO-EVD-0013` verifica la publicación del PR #128 (7 commits, CI 3/3 PASS, 0 reviews); la aprobación del propietario sobre `6c9a87b` y el merge siguen `BLOCKED`. Riesgo `AEO-RSK-D2-0001` (`REGISTERS/RISKS.md:38,248-258`), independiente de `AEO-RSK-0007` (Closed solo en alcance PRE-D0). \| Decisión del propietario sobre el destino de `6c9a87b` (mantener, revertir o anotar) y el merge del PR #128, cierre formal de D2, evidencia de separación recomendación-autorización y de aplicación de permisos, y trazabilidad de la decisión. Sin eso no puede elevarse. \| |
| reference | `ARCHITECTURE/ROADMAP.md:79` | - Implementación local entregada (`DECLARED_SUPPORT`): `se audit ids` sobre `SCRIPTS/aeo_id_audit.py` sin reconstruir el motor; `TASK-0028` `Completed`; evidencia `AEO-EVD-0012` (registrada por Analyst); 73 pruebas específicas PASS; revisor IMPLEMENTATION_REVIEW=PASS; suite completa 1834 tests `OK (skipped=2)`, 300.010 s, exit 0; `se validate` PASS. Baseline anterior `270a0f8`; commit de implementación `a143006`, publicado en el PR #128 (`AEO-EVD-0013`, 7 commits, CI 3/3 PASS, 0 reviews). |
| reference | `README.md:16` | \| Publicacion \| PRE-D0: PR #127 merged (`b364929`); D2: PR #128 abierto (7 commits, CI 3/3 check-runs `success`, 0 reviews), sin merge; `6c9a87b` no autorizado retroactivamente (`AEO-EVD-0013`) \| |
| reference | `REGISTERS/BACKLOG-P0.md:161` | Dependencias: `TASK-0025` (decisión del propietario sobre merge del PR #128 y destino de `6c9a87b`, sigue `Blocked`), `TASK-0027` (profiles.work y ceremonia, sigue `Proposed`). Evidencia: `AEO-EVD-0009` (auditoría de IDs), `AEO-EVD-0010` (revisión independiente), `AEO-EVD-0012` (implementación local, registrada por Analyst), `AEO-EVD-0013` (publicación del PR #128). |
| reference | `REGISTERS/BACKLOG-P0.md:186` | - **Evidencia:** `AEO-EVD-0013` |
| reference | `REGISTERS/EVIDENCE.md:398` | > **Nota de actualización (2026-12-13).** Esta evidencia conserva las afirmaciones tal como se verificaron el 2026-12-12 y no se reescribe. La observación sobre push/PR describe el estado previo: el 2026-12-13 se autorizó y ejecutó el push y se abrió el PR #128 (`AEO-EVD-0013`). La aprobación del propietario y el merge siguen pendientes. |
| reference | `REGISTERS/EVIDENCE.md:446` | > **Nota de actualización (2026-12-13).** Esta evidencia conserva las afirmaciones tal como se verificaron el 2026-12-12 y no se reescribe. La afirmación N y la observación sobre push/PR describen el estado previo: el 2026-12-13 se autorizó y ejecutó el push de la rama y se abrió el PR #128, verificado en `AEO-EVD-0013`. `6c9a87b` sigue sin aprobación retroactiva y el merge sigue pendiente. |
| reference | `REGISTERS/EVIDENCE.md:489` | > **Nota de actualización (2026-12-13).** Esta evidencia conserva las afirmaciones tal como se verificaron el 2026-12-12 y no se reescribe. El commit de implementación quedó publicado como `a143006` en el PR #128 el 2026-12-13 (`AEO-EVD-0013`); la observación “no se ejecutaron push, PR...” describe el estado previo. El merge sigue pendiente de decisión del propietario. |
| reference | `REGISTERS/EVIDENCE.md:523` | **Relaciones:** `AEO-EVD-0009`, `AEO-EVD-0010`, `AEO-EVD-0011`, `AEO-EVD-0013`, `TASK-0025`, `TASK-0027`, `TASK-0028`, `REQ-0012`, `AEO-RSK-D2-0001`, `SESSIONS/AEO-SES-D2-0002`. |
| reference | `REGISTERS/RISKS.md:238` | \| `AEO-RSK-0006` — Scope creep o implementación no autorizada \| El commit `6c9a87b` se creó sin autorización; se publicó solo como parte del PR #128, sin aprobación retroactiva ni merge. \| `AEO-EVD-0009`, `AEO-EVD-0013` \| Open \| |
| reference | `REGISTERS/RISKS.md:240` | \| `AEO-RSK-D2-0001` — D2 sin cierre formal y decisión pendiente sobre `6c9a87b` y PR #128 \| D2 permanece sin cierre formal; el commit `6c9a87b` sigue sin aprobación retroactiva; el PR #128 está abierto con merge pendiente; `TASK-0025` bloqueada. \| `AEO-EVD-0009`, `AEO-EVD-0010`, `AEO-EVD-0013` \| Open \| |
| reference | `REGISTERS/RISKS.md:263` | \| Evidencia \| `AEO-EVD-0009`, `AEO-EVD-0010`, `AEO-EVD-0013` \| |
| reference | `REGISTERS/TASKS.md:514` | **Resultado:** `SCRIPTS/aeo_id_audit.py`, `REGISTERS/ID-AUDIT.md` y `TESTS/test_aeo_id_audit.py` produjeron la auditoria base: 116 IDs unicas, 112 definidas + 4 externas, 0 sin definicion y 0 ambiguas sobre 55 archivos `.md` de HEAD `6c9a87b` (snapshot historico inalterado, HEAD de inicio / base de corrección). Corpus corregido vigente: 56 archivos escaneados (`REGISTERS/ID-AUDIT.md` excluido), 122 IDs = 118 definidas + 4 externas, 0 sin definicion y 0 ambiguas (575 ms). Se corrigieron `STATUS.md`, `ROADMAP.md`, `TASKS.md` y `BACKLOG-P0.md`. Suite final: 1825 tests, `OK (skipped=2)`, 251.789 s, wrapper 253.394 ms, exit 0. Revisión final: CORRECTION_REVIEW=PASS (PARTIAL de la segunda revisión queda como antecedente superado); FORMAL_CLOSURE=BLOCKED solo por propietario. El auditor, el informe y las pruebas quedaron versionados en `34a90b0` y se publicaron en el PR #128 (`AEO-EVD-0013`); el comando no se promueve a contrato gobernado. |
| reference | `REGISTERS/TASKS.md:529` | \| Evidencia \| `AEO-EVD-0013` (publicación del PR #128); decisión del propietario pendiente \| |
| reference | `REGISTERS/TRACEABILITY.md:27` | \| `AEO-REQ-0005` Gobernanza \| `AEO-TASK-0001`, `AEO-TASK-0002`, `AEO-TASK-0004`, `AEO-TASK-0025` (Blocked), `AEO-TASK-0026` (Completed) \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0001`, `AEO-EVD-0003`, `AEO-EVD-0011`, `AEO-EVD-0013` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:34` | \| `AEO-REQ-0012` Primer recorrido P0 \| `AEO-TASK-0020` (SDD), `AEO-TASK-0021` (backlog), `AEO-TASK-0023` (piloto P0.1), `AEO-TASK-0025` (merge del PR #128 y destino de `6c9a87b`; Blocked), `AEO-TASK-0026` (Completed), `AEO-TASK-0028` (Completed) \| `AEO-TASK-0022` (pruebas), `AEO-TASK-0024` (auditoría reproducible) \| `ADR-1005` (propuesta) \| `ARCHITECTURE/SDD-P0.md`, `REGISTERS/BACKLOG-P0.md`, `REGISTERS/ID-AUDIT.md`, `AEO-EVD-0009`, `AEO-EVD-0010`, `AEO-EVD-0011`, `AEO-EVD-0012`, `AEO-EVD-0013`, commit `ef5f4ae` \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:47` | - `TASK-0028` implementó `se audit ids` como `DECLARED_SUPPORT` (`AEO-EVD-0012`); el push y el PR fueron autorizados el 2026-12-13 y el PR #128 quedó abierto con 7 commits y CI 3/3 PASS (`AEO-EVD-0013`). El merge sigue pendiente. |
| reference | `REGISTERS/TRACEABILITY.md:56` | \| `AEO-TASK-0025` Decisión del propietario sobre merge del PR #128 y destino de `6c9a87b` \| Blocked \| `AEO-EVD-0013` \| `STATUS.md` \| |
| reference | `REGISTERS/TRACEABILITY.md:59` | \| `AEO-TASK-0028` Autorizar e implementar `se audit ids` \| Completed \| `AEO-EVD-0012`, `AEO-EVD-0013`, sesión `AEO-SES-D2-0002` \| `REGISTERS/EVIDENCE.md`, `SESSIONS/AEO-SES-D2-0002.md` \| |
| reference | `REGISTERS/TRACEABILITY.md:61` | `AEO-EVD-0009` registra la auditoría reproducible: 0 IDs sin definición, 0 ambiguas y la retractación de la afirmación histórica de 280 huérfanas. `AEO-EVD-0010` registra la delegación multiagente y la revisión independiente adversarial de la corrección D2-P0.1 (fecha 2026-12-12; antecedente PARTIAL superado, CORRECTION_REVIEW PASS final). `AEO-EVD-0011` registra el cierre técnico/documental D2-P0.1 (VERIFIED) y el cierre formal BLOCKED a la espera de la decisión del propietario. `AEO-EVD-0013` registra la publicación del PR #128 (7 commits, CI 3/3 PASS, 0 reviews; merge pendiente). El piloto no tuvo revisión independiente real en su ejecución original y `P0.1-12` quedó incumplido por el commit no autorizado. D2 no se declara cerrada. |
| reference | `REGISTERS/TRACEABILITY.md:103` | - D2-P0.1: `TASK-0023` → `Completed` (piloto documental); `TASK-0024` → `Completed` (corrección, revisión final CORRECTION_REVIEW PASS y suite final OK); `TASK-0025` → `Blocked` (decisión del propietario sobre merge del PR #128 y destino de `6c9a87b`; FORMAL_CLOSURE BLOCKED); `TASK-0026` → `Completed` (cierre técnico/documental, `AEO-EVD-0011`); `TASK-0027` → `Proposed` (declarar `profiles.work` y revisar ceremonia); `TASK-0028` → `Completed` (implementación funcional `se audit ids`, `AEO-EVD-0012`, publicada en PR #128 según `AEO-EVD-0013`; declared support, no contrato gobernado). |
| reference | `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:12` | > **Nota de actualización (2026-12-13).** Este paquete conserva el estado tal como se registró en su fecha y no se reescribe. Las afirmaciones de que la rama o `6c9a87b` “no se publicaron” describen el estado histórico previo al 2026-12-13: ese día se autorizó y ejecutó el push de la rama y se abrió el PR #128 (7 commits, CI 3/3 PASS, 0 reviews; `AEO-EVD-0013`), que incluye `6c9a87b` sin aprobarlo retroactivamente. El merge, el cierre formal y el destino de `6c9a87b` siguen pendientes de decisión del propietario. |
| reference | `SESSIONS/AEO-SES-D2-0001.md:14` | > **Nota de actualización (2026-12-13).** Este documento conserva el estado tal como se registró en su fecha y no se reescribe. Las afirmaciones de que la rama o `6c9a87b` “no se publicaron” describen el estado histórico previo al 2026-12-13: ese día se autorizó y ejecutó el push de la rama y se abrió el PR #128 (7 commits, CI 3/3 PASS, 0 reviews; `AEO-EVD-0013`), que incluye `6c9a87b` sin aprobarlo retroactivamente. El merge, el cierre formal y el destino de `6c9a87b` siguen pendientes de decisión del propietario. |
| reference | `SESSIONS/AEO-SES-D2-0002-CONTINUITY.md:88` | \| `AEO-EVD-0013` \| Publicación del PR #128: 7 commits, CI 3/3 PASS, 0 reviews; merge pendiente \| Registrada en `REGISTERS/EVIDENCE.md` \| |
| reference | `SESSIONS/AEO-SES-D2-0002-CONTINUITY.md:150` | 4. Revisar `REGISTERS/EVIDENCE.md` (`AEO-EVD-0009` a `AEO-EVD-0013` registradas), `REGISTERS/REQUIREMENTS.md`, `REGISTERS/TASKS.md`, `REGISTERS/TRACEABILITY.md`, `REGISTERS/RISKS.md`. |
| reference | `SESSIONS/AEO-SES-D2-0002.md:78` | \| `AEO-EVD-0013` \| Publicación del PR #128: 7 commits, CI 3/3 PASS, 0 reviews; merge pendiente \| |
| reference | `SESSIONS/AEO-SES-D2-0002.md:97` | \| Verificación \| API GitHub y `git ls-remote origin` (2026-12-13); detalle en `AEO-EVD-0013` \| |
| reference | `SESSIONS/INDEX.md:24` | \| `AEO-SES-D2-0002` \| 2026-12-12 (actualizada 2026-12-13) \| D2 \| Implementacion funcional: adaptador se audit ids y publicacion del PR #128 \| Cierre técnico/documental local completado — PR #128 abierto; cierre formal D2 pendiente del propietario \| `AEO-EVD-0012`, `AEO-EVD-0013`; PR #128; paquete `AEO-SES-D2-0002-CONTINUITY.md` (AEO-SES-D2-0002-CONTINUITY.md) \| |
| reference | `SESSIONS/INDEX.md:35` | **Nota:** `AEO-EVD-0009` (auditoría reproducible de IDs, VERIFIED y registrada en `REGISTERS/EVIDENCE.md`) y `AEO-EVD-0010` (delegación multiagente y revisión independiente, registrada en `REGISTERS/EVIDENCE.md` por Analyst; ninguna es aprobación del propietario) apoyan la corrección D2-P0.1; `AEO-EVD-0011` registrada en `REGISTERS/EVIDENCE.md` (Analyst; no es aprobación del propietario). Commit base `6c9a87b` no autorizado; commit local de corrección `34a90b0` (no aprueba `6c9a87b`). Baseline verificada: herramienta e informe coinciden (122 IDs/223 definiciones/1188 referencias/1411 ocurrencias/518 pares/462 referencia, 0 sin definición). Segunda revisión independiente: H2-H8 resueltos, N1-N4 resueltos, CORRECTION_REVIEW=PASS, FORMAL_CLOSURE=BLOCKED por propietario; D2 no se declara formalmente cerrada. `AEO-EVD-0013` registra la publicación del PR #128 (7 commits, CI 3/3 PASS, 0 reviews); el merge sigue pendiente de decisión del propietario. |
| reference | `STATUS.md:48` | \| `AEO-EVD-0009` a `AEO-EVD-0013` registradas \| `REGISTERS/EVIDENCE.md` \| VERIFIED (registro); no implica aprobación del propietario \| |
| reference | `STATUS.md:141` | 3. Revisar `REGISTERS/ID-AUDIT.md` (REGISTERS/ID-AUDIT.md) y `REGISTERS/EVIDENCE.md` (REGISTERS/EVIDENCE.md) (`AEO-EVD-0001`..`AEO-EVD-0013`). |

### `EXP-0001` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `REGISTERS/EXPERIMENTS.md:24` | \| `AEO-EXP-0001` \| La recuperacion lexica de memoria es suficiente para resumenes de sesion \| Reproducir busquedas con casos controlados \| Proposed \| |

### `EXP-0002` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `REGISTERS/EXPERIMENTS.md:25` | \| `AEO-EXP-0002` \| La trazabilidad Markdown puede promoverse a JSON sin perder historia \| Prototipo de promocion en D0/D1 \| Proposed \| |

### `EXP-0003` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `REGISTERS/EXPERIMENTS.md:26` | \| `AEO-EXP-0003` \| El floor de version puede automatizarse en CI \| Job de validacion de AEO \| Proposed \| |

### `GAP-0001` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `ARCHITECTURE/GAPS.md:18` | \| GAP-0001 \| `DOCS/README.md` no enlaza AEO; afirma que el árbol público solo contiene referencia, pero AEO está versionado bajo `DOCS/initiatives/AEO/` \| Confusión de descubribilidad; documentación desactualizada \| `DOCS/README.md` (lectura directa); `DOCS/initiatives/AEO/` (36 archivos versionados) \| VERIFIED \| Medium \| Descubribilidad \| |
| reference | `REGISTERS/TEST-STRATEGY.md:57` | \| `GAP-0001` Descubribilidad DOCS/README.md \| `AEO-TASK-0008` \| `AEO-TASK-0008` \| `TASK-0008` \| `DOCS/README.md` (excepción documentada) \| Proposed \| |

### `GAP-0002` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `ARCHITECTURE/GAPS.md:19` | \| GAP-0002 \| Índice `DOCS/adr/README.md` no incluye `ADR-0033` \| Descubribilidad de decisiones arquitectónicas \| Preflight D0 (detección documental) \| VERIFIED \| Low \| Gobernanza y aprobación humana \| |
| reference | `REGISTERS/TEST-STRATEGY.md:60` | \| `GAP-0002` Índice `DOCS/adr/README.md` no incluye `ADR-0033` \| `AEO-TASK-0019` (ADRs) \| `AEO-TASK-0019` (ADR-1002) \| `ADR-1002` \| `ARCHITECTURE/TO_BE.md`, `DECISIONS/ADR-1002-...md` \| Proposed \| |

### `GAP-0003` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `ARCHITECTURE/GAPS.md:20` | \| GAP-0003 \| Markdown-first no es validado por schema ni por `se trace` \| No hay trazabilidad automática ni validación de estructura Markdown \| `ADR-1001`; `VALIDATION.md` \| VERIFIED \| Medium \| Recuperación contextual y trazabilidad \| |
| reference | `REGISTERS/TEST-STRATEGY.md:58` | \| `GAP-0003` Markdown-first no validado \| `AEO-TASK-0011` \| `AEO-TASK-0019` (ADR-1002) \| `ADR-1002` \| `ARCHITECTURE/TO_BE.md` \| Proposed \| |

### `GAP-0004` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `ARCHITECTURE/GAPS.md:21` | \| GAP-0004 \| Floor de versión MANAGED debe actualizarse en cada bump de `VERSION` \| AEO falla validación tras bump de versión si no se actualiza `master_system_version` \| `VALIDATION.md`; `PROJECT.json`; `SYSTEM.json` \| VERIFIED \| Medium \| Gobernanza y aprobación humana \| |
| reference | `REGISTERS/TEST-STRATEGY.md:59` | \| `GAP-0004` Floor de versión \| `AEO-TASK-0006` (D0) \| `AEO-TASK-0003` (validación) \| `ADR-1001` \| `PROJECT.json`, `VERSION`, `SYSTEM.json` \| Verified (D0) \| |

### `GAP-0005` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `ARCHITECTURE/GAPS.md:22` | \| GAP-0005 \| Memoria no versionada con limitaciones conocidas (17 hallazgos `REPORTED`) \| Pérdida de contexto si se usa memoria como archivo; decisiones sin respaldo versionado \| `AEO-EVD-0004`; `MEMORY_PROTOCOL.md` \| REPORTED \| High \| Memoria de ingeniería \| |
| reference | `REGISTERS/TEST-STRATEGY.md:61` | \| `GAP-0005` Memoria no versionada con limitaciones (17 hallazgos `REPORTED`) \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md`, `REGISTERS/EVIDENCE.md` (`AEO-EVD-0004`) \| Proposed \| |

### `GAP-0006` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `ARCHITECTURE/GAPS.md:23` | \| GAP-0006 \| `--scope` no enruta ni filtra stores de memoria \| Ambiguedad en enrutamiento de stores \| `cli.py:590` \| VERIFIED \| Low \| Memoria contextual de sesión \| |
| reference | `REGISTERS/TEST-STRATEGY.md:62` | \| `GAP-0006` `--scope` no enruta ni filtra stores \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |

### `GAP-0007` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `ARCHITECTURE/GAPS.md:24` | \| GAP-0007 \| `--supersedes` aceptado pero no crea relación verificada \| Posible inconsistencia en cadena de sucesión de memorias \| `cli.py:598`; `commands.py:4473` \| REPORTED \| Medium \| Recuperación contextual y trazabilidad \| |
| reference | `REGISTERS/TEST-STRATEGY.md:63` | \| `GAP-0007` `--supersedes` aceptado pero no crea relación \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |

### `GAP-0008` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `ARCHITECTURE/GAPS.md:25` | \| GAP-0008 \| `--related` no crea relación bidireccional validada \| Posible inconsistencia en grafo de memorias relacionadas \| `cli.py:596`; `commands.py:4596` \| REPORTED \| Medium \| Recuperación contextual y trazabilidad \| |
| reference | `REGISTERS/TEST-STRATEGY.md:64` | \| `GAP-0008` `--related` no crea relación bidireccional \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |

### `GAP-0009` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `ARCHITECTURE/GAPS.md:26` | \| GAP-0009 \| `update`, `link`, `supersede`, `gc` no emiten eventos de ledger propios \| Falta de trazabilidad de operaciones de memoria \| `commands.py` (cmd_memory) \| REPORTED \| Medium \| Recuperación contextual y trazabilidad \| |
| reference | `REGISTERS/TEST-STRATEGY.md:65` | \| `GAP-0009` `update`, `link`, `supersede`, `gc` no emiten eventos de ledger \| `AEO-TASK-0014`, `AEO-TASK-0016` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |

### `GAP-0010` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `ARCHITECTURE/GAPS.md:27` | \| GAP-0010 \| `gc` puede borrar físicamente y no es operación aprobada para AEO \| Riesgo de pérdida de datos si se usa sin control \| `engine.py:1743`; `commands.py:4726` \| VERIFIED \| High \| Memoria de ingeniería \| |
| reference | `REGISTERS/TEST-STRATEGY.md:66` | \| `GAP-0010` `gc` puede borrar físicamente \| `AEO-TASK-0014`, `AEO-TASK-0017` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md`, `ARCHITECTURE/GOVERNANCE.md` \| Proposed \| |

### `GAP-0011` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `ARCHITECTURE/GAPS.md:28` | \| GAP-0011 \| MCP de memoria no resuelve ruta AEO bajo `DOCS/initiatives/` \| Incompatibilidad con estructura de proyecto AEO \| `memory_server.py:48-94` \| VERIFIED \| High \| Memoria contextual de sesión \| |
| reference | `REGISTERS/TEST-STRATEGY.md:67` | \| `GAP-0011` MCP de memoria no resuelve ruta AEO \| `AEO-TASK-0014`, `AEO-TASK-0018` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003`, `ADR-1004` \| `ARCHITECTURE/MEMORY.md`, `ARCHITECTURE/INTEGRATION.md` \| Proposed \| |

### `GAP-0012` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `ARCHITECTURE/GAPS.md:29` | \| GAP-0012 \| Comandos de memoria inicializan store global aunque operación sea de lectura \| Efectos secundarios no intencionados en operaciones de lectura \| `commands.py:4444-4447`; `memory_server.py:65-68` \| VERIFIED \| Medium \| Memoria contextual de sesión \| |
| reference | `REGISTERS/TEST-STRATEGY.md:68` | \| `GAP-0012` Comandos de memoria inician store global en lectura \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |

### `GAP-0013` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `ARCHITECTURE/GAPS.md:30` | \| GAP-0013 \| `memory get` no requiere `--project` en el CLI (solo `--memory-id`) \| Posible ambigüedad en resolución de registros entre proyectos \| `cli.py:648-650` \| VERIFIED \| Low \| Memoria contextual de sesión \| |
| reference | `REGISTERS/TEST-STRATEGY.md:69` | \| `GAP-0013` `memory get` no requiere `--project` \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |

### `GAP-0014` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `ARCHITECTURE/GAPS.md:31` | \| GAP-0014 \| `query.schema.json` no incluye tipos `session` ni `prompt` \| Cobertura incompleta de tipos de consulta de memoria \| `SCHEMAS/memory/query.schema.json` \| VERIFIED \| Low \| Recuperación contextual y trazabilidad \| |
| reference | `REGISTERS/TEST-STRATEGY.md:70` | \| `GAP-0014` `query.schema.json` no incluye tipos `session` ni `prompt` \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md`, `SCHEMAS/memory/query.schema.json` \| Proposed \| |

### `GAP-0015` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `ARCHITECTURE/GAPS.md:32` | \| GAP-0015 \| `result.schema.json` diferencias respecto a salidas del engine no verificadas \| Posible inconsistencia entre esquema y salida real \| `SCHEMAS/memory/result.schema.json` \| REPORTED \| Low \| Recuperación contextual y trazabilidad \| |
| reference | `REGISTERS/TEST-STRATEGY.md:71` | \| `GAP-0015` `result.schema.json` diferencias respecto a salidas del engine \| `AEO-TASK-0014`, `AEO-TASK-0022` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md`, `SCHEMAS/memory/result.schema.json` \| Proposed \| |

### `GAP-0016` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `ARCHITECTURE/GAPS.md:33` | \| GAP-0016 \| Builders de auditoría pueden carecer de integración en flujos actuales \| Posible falta de trazabilidad de auditoría \| `SCHEMAS/memory/audit.v1.schema.json` \| REPORTED \| Low \| Recuperación contextual y trazabilidad \| |
| reference | `REGISTERS/TEST-STRATEGY.md:72` | \| `GAP-0016` Builders de auditoría pueden carecer de integración \| `AEO-TASK-0016`, `AEO-TASK-0019` \| `AEO-TASK-0022` (pruebas) \| `ADR-1002`, `ADR-1003` \| `ARCHITECTURE/OBSERVABILITY.md`, `SCHEMAS/memory/audit.v1.schema.json` \| Proposed \| |

### `GAP-0017` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `ARCHITECTURE/GAPS.md:34` | \| GAP-0017 \| `memory_search`/`memory_save` de MCP con limitaciones de parámetros \| Posible limita en consultas y guardado de memoria \| `memory_server.py` \| REPORTED \| Low \| Memoria contextual de sesión \| |
| reference | `REGISTERS/TEST-STRATEGY.md:73` | \| `GAP-0017` `memory_search`/`memory_save` de MCP con limitaciones \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |

### `GAP-0018` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `ARCHITECTURE/GAPS.md:35` | \| GAP-0018 \| Conflictos de `memory add` pueden producir errores en salida humana \| Posible mala experiencia de usuario en conflictos \| `commands.py:4473-4490` \| VERIFIED \| Low \| Memoria de ingeniería \| |
| reference | `REGISTERS/TEST-STRATEGY.md:74` | \| `GAP-0018` Conflictos de `memory add` pueden producir errores \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |

### `GAP-0019` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `ARCHITECTURE/GAPS.md:36` | \| GAP-0019 \| Test de lock puede referirse a ruta antigua \| Posible prueba obsoleta \| `TESTS/test_memory_locking.py` \| REPORTED \| Low \| Memoria de ingeniería \| |
| reference | `REGISTERS/TEST-STRATEGY.md:75` | \| `GAP-0019` Test de lock puede referirse a ruta antigua \| `AEO-TASK-0022` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `TESTS/test_memory_locking.py` \| Proposed \| |

### `GAP-0020` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `ARCHITECTURE/GAPS.md:37` | \| GAP-0020 \| `ttl_days` no completamente expuesto o actualizado en CLI/engine \| Posible inconsistencia en expiración de memorias \| `engine.py:379` \| REPORTED \| Low \| Memoria de ingeniería \| |
| reference | `REGISTERS/TEST-STRATEGY.md:76` | \| `GAP-0020` `ttl_days` no completamente expuesto \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |

### `GAP-0021` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `ARCHITECTURE/GAPS.md:38` | \| GAP-0021 \| Los tags pueden actualizarse durante operaciones por `topic_key` \| Posible inconsistencia en agrupación de memorias \| `commands.py:4473` \| REPORTED \| Low \| Recuperación contextual y trazabilidad \| |
| reference | `REGISTERS/TEST-STRATEGY.md:77` | \| `GAP-0021` Los tags pueden actualizarse por `topic_key` \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |

### `MEM-0001` — EXTERNAL

Notas: Registro del store global de memoria (fuera de AEO)

| Tipo | Archivo:línea | Texto |
|---|---|---|
| reference | `REGISTERS/EVIDENCE.md:32` | \| `AEO-EVD-0008` \| Desviacion de memoria: escritura no autorizada de MEM-0001 \| REPORTED \| INFO \| |
| reference | `REGISTERS/EVIDENCE.md:295` | ## AEO-EVD-0008 — Desviacion de memoria: escritura no autorizada de MEM-0001 |
| reference | `REGISTERS/EVIDENCE.md:307` | Durante la aplicacion del patch de cierre documental, el agente escribio un registro de memoria auxiliar (`MEM-0001`, `type: session`, `project_id: PRJ-GLOBAL`) utilizando la herramienta `se-memory-server memory_save`. El registro fue reportado como confirmado mediante `se-memory-server memory_get` (state `active`, `memory_id: MEM-0001`). |
| reference | `REGISTERS/EVIDENCE.md:307` | Durante la aplicacion del patch de cierre documental, el agente escribio un registro de memoria auxiliar (`MEM-0001`, `type: session`, `project_id: PRJ-GLOBAL`) utilizando la herramienta `se-memory-server memory_save`. El registro fue reportado como confirmado mediante `se-memory-server memory_get` (state `active`, `memory_id: MEM-0001`). |
| reference | `REGISTERS/EVIDENCE.md:311` | La instruccion vigente prohibia escrituras de memoria durante esta actividad. La escritura de `MEM-0001` fue una operacion no autorizada informada por el agente, no solicitada ni aprobada por el propietario. |
| reference | `REGISTERS/EVIDENCE.md:315` | - ID de memoria: `MEM-0001` |
| reference | `REGISTERS/EVIDENCE.md:323` | - Reportado por el agente: `MEM-0001` creada y confirmada mediante `memory_get`. |
| reference | `REGISTERS/EVIDENCE.md:329` | - `MEM-0001` no fue creada dentro del proyecto AEO (`PRJ-AEO`) sino en el store global `PRJ-GLOBAL`. |
| reference | `REGISTERS/EVIDENCE.md:335` | - No se actualizo `MEM-0001`. |
| reference | `REGISTERS/EVIDENCE.md:336` | - No se elimino `MEM-0001`. |
| reference | `REGISTERS/EVIDENCE.md:463` | \| L \| Externas: `ADR-0001` (1 ref, `DECISIONS/README.md:15`; origen `DOCS/ADR-0001-python-reference-implementation.json` existe), `ADR-0033` (5 refs; origen `DOCS/ADR-0033-trace-command-contract.json` existe), `CMD-0001` (`ARCHITECTURE/AS_IS.md:68`; `COMMANDS/commands.json` contiene init/CMD-0001), `MEM-0001` (10 refs en EVD-0008; origen store global `PRJ-GLOBAL`, escritura no autorizada REPORTED; existencia actual en store NOT VERIFIED, no consultada) \| `REGISTERS/ID-AUDIT.md`, sección 7; `COMMANDS/commands.json` \| VERIFIED (archivos); NOT VERIFIED (store MEM-0001) \| |
| reference | `REGISTERS/EVIDENCE.md:463` | \| L \| Externas: `ADR-0001` (1 ref, `DECISIONS/README.md:15`; origen `DOCS/ADR-0001-python-reference-implementation.json` existe), `ADR-0033` (5 refs; origen `DOCS/ADR-0033-trace-command-contract.json` existe), `CMD-0001` (`ARCHITECTURE/AS_IS.md:68`; `COMMANDS/commands.json` contiene init/CMD-0001), `MEM-0001` (10 refs en EVD-0008; origen store global `PRJ-GLOBAL`, escritura no autorizada REPORTED; existencia actual en store NOT VERIFIED, no consultada) \| `REGISTERS/ID-AUDIT.md`, sección 7; `COMMANDS/commands.json` \| VERIFIED (archivos); NOT VERIFIED (store MEM-0001) \| |

### `P0-T1` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `REGISTERS/BACKLOG-P0.md:22` | \| P0-T1 \| Validar arquitectura TO_BE con propietario \| Revisar y aprobar `ARCHITECTURE/TO_BE.md` \| — \| High \| Propietario aprueba TO_BE \| Proposed \| |
| reference | `REGISTERS/BACKLOG-P0.md:23` | \| P0-T2 \| Validar componentes C1-C9 con propietario \| Revisar y aprobar `ARCHITECTURE/COMPONENTS.md` \| P0-T1 \| High \| Propietario aprueba componentes \| Proposed \| |
| reference | `REGISTERS/BACKLOG-P0.md:24` | \| P0-T3 \| Validar flujos de ejecución P0 \| Revisar y aprobar `ARCHITECTURE/FLOWS.md` \| P0-T1 \| High \| Propietario aprueba flujos \| Proposed \| |
| reference | `REGISTERS/BACKLOG-P0.md:25` | \| P0-T4 \| Validar modelo de memoria C6 \| Revisar y aprobar `ARCHITECTURE/MEMORY.md` \| P0-T1 \| Medium \| Propietario aprueba modelo de memoria \| Proposed \| |
| reference | `REGISTERS/BACKLOG-P0.md:30` | \| P0-T9 \| Ejecutar recorrido P0 de prueba (tarea simple) \| Ejecutar P0 con tarea de baja complejidad \| P0-T1 a P0-T8 \| High \| Recorrido completo ejecuta sin errores \| Partial \| |
| reference | `REGISTERS/BACKLOG-P0.md:61` | \| High \| Crítico para el recorrido P0 de extremo a extremo \| P0-T1, P0-T2, P0-T3, P0-T9, P0-T10, P0-T11, P0-T12, P0-T13 \| |
| reference | `REGISTERS/BACKLOG-P0.md:68` | \| P0-T1 \| 1 \| día \| |

### `P0-T10` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `REGISTERS/BACKLOG-P0.md:31` | \| P0-T10 \| Verificar resultados con pruebas y revisión \| Ejecutar C5 sobre resultado de P0-T9 \| P0-T9 \| High \| Pruebas y revisión pasan \| Partial \| |
| table (canónica) | `REGISTERS/BACKLOG-P0.md:111` | \| P0-T10 \| Partial \| `AEO-EVD-0009` \| La verificacion se limito a una auditoria de solo lectura; no se ejecuto C5 sobre un resultado P0 completo. \| |
| reference | `REGISTERS/BACKLOG-P0.md:32` | \| P0-T11 \| Producir informe final verificable \| Documentar resultado en `SESSIONS/` o `REGISTERS/EVIDENCE.md` \| P0-T10 \| High \| Informe verificable existe \| Partial \| |
| reference | `REGISTERS/BACKLOG-P0.md:61` | \| High \| Crítico para el recorrido P0 de extremo a extremo \| P0-T1, P0-T2, P0-T3, P0-T9, P0-T10, P0-T11, P0-T12, P0-T13 \| |
| reference | `REGISTERS/BACKLOG-P0.md:77` | \| P0-T10 \| 1 \| día \| |
| reference | `REGISTERS/TEST-STRATEGY.md:38` | \| Ejemplo \| Ejecutar P0-T9 (recorrido P0 de prueba con tarea simple) y verificar P0-T10 (pruebas y revisión). \| |

### `P0-T11` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `REGISTERS/BACKLOG-P0.md:32` | \| P0-T11 \| Producir informe final verificable \| Documentar resultado en `SESSIONS/` o `REGISTERS/EVIDENCE.md` \| P0-T10 \| High \| Informe verificable existe \| Partial \| |
| table (canónica) | `REGISTERS/BACKLOG-P0.md:112` | \| P0-T11 \| Partial \| `AEO-EVD-0009` \| El informe del piloto existe, pero su afirmacion de IDs huerfanas fue desmentida y no fue aprobado. \| |
| reference | `REGISTERS/BACKLOG-P0.md:33` | \| P0-T12 \| Cerrar sesión P0 y conservar continuidad \| Generar paquete de continuidad \| P0-T11 \| High \| Sesión cerrada, paquete de continuidad existe \| Partial \| |
| reference | `REGISTERS/BACKLOG-P0.md:61` | \| High \| Crítico para el recorrido P0 de extremo a extremo \| P0-T1, P0-T2, P0-T3, P0-T9, P0-T10, P0-T11, P0-T12, P0-T13 \| |
| reference | `REGISTERS/BACKLOG-P0.md:78` | \| P0-T11 \| 0.5 \| día \| |
| reference | `REGISTERS/BACKLOG-P0.md:103` | \| `REGISTERS/TEST-STRATEGY.md` \| Estrategia de pruebas (P0-T9 a P0-T11 usan esta estrategia) \| |

### `P0-T12` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `REGISTERS/BACKLOG-P0.md:33` | \| P0-T12 \| Cerrar sesión P0 y conservar continuidad \| Generar paquete de continuidad \| P0-T11 \| High \| Sesión cerrada, paquete de continuidad existe \| Partial \| |
| table (canónica) | `REGISTERS/BACKLOG-P0.md:113` | \| P0-T12 \| Partial \| `AEO-EVD-0009` \| El paquete de continuidad existe; la sesion D2 no se reconoce cerrada formalmente. \| |
| reference | `REGISTERS/BACKLOG-P0.md:34` | \| P0-T13 \| Revisión de propietario de P0 \| Propietario revisa todo el recorrido P0 \| P0-T12 \| High \| Propietario aprueba P0 \| Proposed \| |
| reference | `REGISTERS/BACKLOG-P0.md:37` | El piloto D2 ejecutó un recorrido documental parcial: no completó el recorrido P0 real ni la revisión independiente. Las tareas `P0-T9` a `P0-T12` quedan `Partial`; `P0-T13` y `P0-T14` siguen `Proposed` a la espera de la decisión del propietario. Ver sección 8. |
| reference | `REGISTERS/BACKLOG-P0.md:61` | \| High \| Crítico para el recorrido P0 de extremo a extremo \| P0-T1, P0-T2, P0-T3, P0-T9, P0-T10, P0-T11, P0-T12, P0-T13 \| |
| reference | `REGISTERS/BACKLOG-P0.md:79` | \| P0-T12 \| 0.5 \| día \| |
| reference | `REGISTERS/TEST-STRATEGY.md:104` | \| `REGISTERS/BACKLOG-P0.md` \| Define qué tareas incluyen pruebas (P0-T9 a P0-T12) \| |

### `P0-T13` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `REGISTERS/BACKLOG-P0.md:34` | \| P0-T13 \| Revisión de propietario de P0 \| Propietario revisa todo el recorrido P0 \| P0-T12 \| High \| Propietario aprueba P0 \| Proposed \| |
| table (canónica) | `REGISTERS/BACKLOG-P0.md:114` | \| P0-T13 \| Proposed \| — \| Revision del propietario pendiente. \| |
| reference | `REGISTERS/BACKLOG-P0.md:35` | \| P0-T14 \| Decisión sobre iniciar D2 \| Propietario decide si iniciar implementación D2 \| P0-T13 \| High \| Decisión documentada \| Proposed \| |
| reference | `REGISTERS/BACKLOG-P0.md:37` | El piloto D2 ejecutó un recorrido documental parcial: no completó el recorrido P0 real ni la revisión independiente. Las tareas `P0-T9` a `P0-T12` quedan `Partial`; `P0-T13` y `P0-T14` siguen `Proposed` a la espera de la decisión del propietario. Ver sección 8. |
| reference | `REGISTERS/BACKLOG-P0.md:61` | \| High \| Crítico para el recorrido P0 de extremo a extremo \| P0-T1, P0-T2, P0-T3, P0-T9, P0-T10, P0-T11, P0-T12, P0-T13 \| |
| reference | `REGISTERS/BACKLOG-P0.md:80` | \| P0-T13 \| 1 \| día \| |
| reference | `REGISTERS/BACKLOG-P0.md:121` | El estado del backlog se mantiene **Design-Only (D1) / corrección D2**. La implementación local de `se audit ids` se entregó como `DECLARED_SUPPORT` y se publicó en el PR #128; merge, release y despliegue no están autorizados, y `P0-T13`/`P0-T14` no se inician sin decisión del propietario. No se añaden IDs nuevos al backlog. |

### `P0-T14` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `REGISTERS/BACKLOG-P0.md:35` | \| P0-T14 \| Decisión sobre iniciar D2 \| Propietario decide si iniciar implementación D2 \| P0-T13 \| High \| Decisión documentada \| Proposed \| |
| table (canónica) | `REGISTERS/BACKLOG-P0.md:115` | \| P0-T14 \| Proposed \| — \| Decision sobre iniciar D2 pendiente. \| |
| reference | `REGISTERS/BACKLOG-P0.md:37` | El piloto D2 ejecutó un recorrido documental parcial: no completó el recorrido P0 real ni la revisión independiente. Las tareas `P0-T9` a `P0-T12` quedan `Partial`; `P0-T13` y `P0-T14` siguen `Proposed` a la espera de la decisión del propietario. Ver sección 8. |
| reference | `REGISTERS/BACKLOG-P0.md:62` | \| Medium \| Importante pero no bloquea el recorrido mínimo \| P0-T4, P0-T5, P0-T6, P0-T7, P0-T8, P0-T14 \| |
| reference | `REGISTERS/BACKLOG-P0.md:81` | \| P0-T14 \| 0.5 \| día \| |
| reference | `REGISTERS/BACKLOG-P0.md:121` | El estado del backlog se mantiene **Design-Only (D1) / corrección D2**. La implementación local de `se audit ids` se entregó como `DECLARED_SUPPORT` y se publicó en el PR #128; merge, release y despliegue no están autorizados, y `P0-T13`/`P0-T14` no se inician sin decisión del propietario. No se añaden IDs nuevos al backlog. |

### `P0-T2` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `REGISTERS/BACKLOG-P0.md:23` | \| P0-T2 \| Validar componentes C1-C9 con propietario \| Revisar y aprobar `ARCHITECTURE/COMPONENTS.md` \| P0-T1 \| High \| Propietario aprueba componentes \| Proposed \| |
| reference | `REGISTERS/BACKLOG-P0.md:26` | \| P0-T5 \| Validar orquestación C3 y ejecución C4 \| Revisar y aprobar `ARCHITECTURE/ORCHESTRATION.md` \| P0-T2 \| Medium \| Propietario aprueba orquestación \| Proposed \| |
| reference | `REGISTERS/BACKLOG-P0.md:27` | \| P0-T6 \| Validar observabilidad C7 \| Revisar y aprobar `ARCHITECTURE/OBSERVABILITY.md` \| P0-T2 \| Medium \| Propietario aprueba observabilidad \| Proposed \| |
| reference | `REGISTERS/BACKLOG-P0.md:28` | \| P0-T7 \| Validar gobernanza C9 \| Revisar y aprobar `ARCHITECTURE/GOVERNANCE.md` \| P0-T2 \| Medium \| Propietario aprueba gobernanza \| Proposed \| |
| reference | `REGISTERS/BACKLOG-P0.md:29` | \| P0-T8 \| Validar integración OpenCode \| Revisar y aprobar `ARCHITECTURE/INTEGRATION.md` \| P0-T2 \| Medium \| Propietario aprueba integración \| Proposed \| |
| reference | `REGISTERS/BACKLOG-P0.md:61` | \| High \| Crítico para el recorrido P0 de extremo a extremo \| P0-T1, P0-T2, P0-T3, P0-T9, P0-T10, P0-T11, P0-T12, P0-T13 \| |
| reference | `REGISTERS/BACKLOG-P0.md:69` | \| P0-T2 \| 0.5 \| día \| |

### `P0-T3` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `REGISTERS/BACKLOG-P0.md:24` | \| P0-T3 \| Validar flujos de ejecución P0 \| Revisar y aprobar `ARCHITECTURE/FLOWS.md` \| P0-T1 \| High \| Propietario aprueba flujos \| Proposed \| |
| reference | `REGISTERS/BACKLOG-P0.md:61` | \| High \| Crítico para el recorrido P0 de extremo a extremo \| P0-T1, P0-T2, P0-T3, P0-T9, P0-T10, P0-T11, P0-T12, P0-T13 \| |
| reference | `REGISTERS/BACKLOG-P0.md:70` | \| P0-T3 \| 0.5 \| día \| |

### `P0-T4` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `REGISTERS/BACKLOG-P0.md:25` | \| P0-T4 \| Validar modelo de memoria C6 \| Revisar y aprobar `ARCHITECTURE/MEMORY.md` \| P0-T1 \| Medium \| Propietario aprueba modelo de memoria \| Proposed \| |
| reference | `REGISTERS/BACKLOG-P0.md:62` | \| Medium \| Importante pero no bloquea el recorrido mínimo \| P0-T4, P0-T5, P0-T6, P0-T7, P0-T8, P0-T14 \| |
| reference | `REGISTERS/BACKLOG-P0.md:71` | \| P0-T4 \| 0.5 \| día \| |

### `P0-T5` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `REGISTERS/BACKLOG-P0.md:26` | \| P0-T5 \| Validar orquestación C3 y ejecución C4 \| Revisar y aprobar `ARCHITECTURE/ORCHESTRATION.md` \| P0-T2 \| Medium \| Propietario aprueba orquestación \| Proposed \| |
| reference | `REGISTERS/BACKLOG-P0.md:62` | \| Medium \| Importante pero no bloquea el recorrido mínimo \| P0-T4, P0-T5, P0-T6, P0-T7, P0-T8, P0-T14 \| |
| reference | `REGISTERS/BACKLOG-P0.md:72` | \| P0-T5 \| 0.5 \| día \| |

### `P0-T6` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `REGISTERS/BACKLOG-P0.md:27` | \| P0-T6 \| Validar observabilidad C7 \| Revisar y aprobar `ARCHITECTURE/OBSERVABILITY.md` \| P0-T2 \| Medium \| Propietario aprueba observabilidad \| Proposed \| |
| reference | `REGISTERS/BACKLOG-P0.md:62` | \| Medium \| Importante pero no bloquea el recorrido mínimo \| P0-T4, P0-T5, P0-T6, P0-T7, P0-T8, P0-T14 \| |
| reference | `REGISTERS/BACKLOG-P0.md:73` | \| P0-T6 \| 0.5 \| día \| |

### `P0-T7` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `REGISTERS/BACKLOG-P0.md:28` | \| P0-T7 \| Validar gobernanza C9 \| Revisar y aprobar `ARCHITECTURE/GOVERNANCE.md` \| P0-T2 \| Medium \| Propietario aprueba gobernanza \| Proposed \| |
| reference | `REGISTERS/BACKLOG-P0.md:62` | \| Medium \| Importante pero no bloquea el recorrido mínimo \| P0-T4, P0-T5, P0-T6, P0-T7, P0-T8, P0-T14 \| |
| reference | `REGISTERS/BACKLOG-P0.md:74` | \| P0-T7 \| 0.5 \| día \| |

### `P0-T8` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `REGISTERS/BACKLOG-P0.md:29` | \| P0-T8 \| Validar integración OpenCode \| Revisar y aprobar `ARCHITECTURE/INTEGRATION.md` \| P0-T2 \| Medium \| Propietario aprueba integración \| Proposed \| |
| reference | `REGISTERS/BACKLOG-P0.md:30` | \| P0-T9 \| Ejecutar recorrido P0 de prueba (tarea simple) \| Ejecutar P0 con tarea de baja complejidad \| P0-T1 a P0-T8 \| High \| Recorrido completo ejecuta sin errores \| Partial \| |
| reference | `REGISTERS/BACKLOG-P0.md:62` | \| Medium \| Importante pero no bloquea el recorrido mínimo \| P0-T4, P0-T5, P0-T6, P0-T7, P0-T8, P0-T14 \| |
| reference | `REGISTERS/BACKLOG-P0.md:75` | \| P0-T8 \| 0.5 \| día \| |

### `P0-T9` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `REGISTERS/BACKLOG-P0.md:30` | \| P0-T9 \| Ejecutar recorrido P0 de prueba (tarea simple) \| Ejecutar P0 con tarea de baja complejidad \| P0-T1 a P0-T8 \| High \| Recorrido completo ejecuta sin errores \| Partial \| |
| table (canónica) | `REGISTERS/BACKLOG-P0.md:110` | \| P0-T9 \| Partial \| `AEO-EVD-0009` \| El piloto documental no completo el recorrido P0 real; no hubo delegacion real ni revision independiente. \| |
| reference | `REGISTERS/BACKLOG-P0.md:31` | \| P0-T10 \| Verificar resultados con pruebas y revisión \| Ejecutar C5 sobre resultado de P0-T9 \| P0-T9 \| High \| Pruebas y revisión pasan \| Partial \| |
| reference | `REGISTERS/BACKLOG-P0.md:31` | \| P0-T10 \| Verificar resultados con pruebas y revisión \| Ejecutar C5 sobre resultado de P0-T9 \| P0-T9 \| High \| Pruebas y revisión pasan \| Partial \| |
| reference | `REGISTERS/BACKLOG-P0.md:37` | El piloto D2 ejecutó un recorrido documental parcial: no completó el recorrido P0 real ni la revisión independiente. Las tareas `P0-T9` a `P0-T12` quedan `Partial`; `P0-T13` y `P0-T14` siguen `Proposed` a la espera de la decisión del propietario. Ver sección 8. |
| reference | `REGISTERS/BACKLOG-P0.md:61` | \| High \| Crítico para el recorrido P0 de extremo a extremo \| P0-T1, P0-T2, P0-T3, P0-T9, P0-T10, P0-T11, P0-T12, P0-T13 \| |
| reference | `REGISTERS/BACKLOG-P0.md:76` | \| P0-T9 \| 2 \| días \| |
| reference | `REGISTERS/BACKLOG-P0.md:103` | \| `REGISTERS/TEST-STRATEGY.md` \| Estrategia de pruebas (P0-T9 a P0-T11 usan esta estrategia) \| |
| reference | `REGISTERS/TEST-STRATEGY.md:38` | \| Ejemplo \| Ejecutar P0-T9 (recorrido P0 de prueba con tarea simple) y verificar P0-T10 (pruebas y revisión). \| |
| reference | `REGISTERS/TEST-STRATEGY.md:95` | \| Resultado de prueba P0-T9 \| `SESSIONS/AEO-SES-D1-0001.md` o `REGISTERS/EVIDENCE.md` \| VERIFIED / REPORTED \| |
| reference | `REGISTERS/TEST-STRATEGY.md:104` | \| `REGISTERS/BACKLOG-P0.md` \| Define qué tareas incluyen pruebas (P0-T9 a P0-T12) \| |

### `REQ-0001` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/REQUIREMENTS.md:20` | ## AEO-REQ-0001 — Seguimiento versionado y fuente de verdad |
| field (canónica) | `REGISTERS/REQUIREMENTS.md:24` | \| ID canonico \| `REQ-0001` \| |
| reference | `DECISIONS/ADR-1001-documentation-continuity-foundation.md:133` | - Requisitos: `AEO-REQ-0001`..`AEO-REQ-0010`. |
| reference | `REGISTERS/EVIDENCE.md:99` | **Relaciones:** `REQ-0001`, `REQ-0006`, `REQ-0007`, `TASK-0003`, `TASK-0005` (insumo de revision). |
| reference | `REGISTERS/EVIDENCE.md:118` | **Relaciones:** `REQ-0001`, `REQ-0003`, `REQ-0009`, `TASK-0002`, `TASK-0004`. |
| reference | `REGISTERS/EVIDENCE.md:190` | **Relaciones:** `REQ-0001`, `TASK-0001` (insumo de la base aprobada). |
| reference | `REGISTERS/EVIDENCE.md:291` | **Relaciones:** `REQ-0001`, `TASK-0005`, `TASK-0009`. |
| reference | `REGISTERS/EVIDENCE.md:462` | \| K \| El prefijo `AEO-` NO explica el delta: narrow captura la subcadena `REQ-0001` dentro de `AEO-REQ-0001` \| `narrow.search('AEO-REQ-0001')` → `['REQ']` \| VERIFIED \| Prefijo no es causa del delta \| |
| reference | `REGISTERS/EVIDENCE.md:462` | \| K \| El prefijo `AEO-` NO explica el delta: narrow captura la subcadena `REQ-0001` dentro de `AEO-REQ-0001` \| `narrow.search('AEO-REQ-0001')` → `['REQ']` \| VERIFIED \| Prefijo no es causa del delta \| |
| reference | `REGISTERS/EVIDENCE.md:462` | \| K \| El prefijo `AEO-` NO explica el delta: narrow captura la subcadena `REQ-0001` dentro de `AEO-REQ-0001` \| `narrow.search('AEO-REQ-0001')` → `['REQ']` \| VERIFIED \| Prefijo no es causa del delta \| |
| reference | `REGISTERS/REQUIREMENTS.md:50` | \| Dependencias \| `REQ-0001` \| |
| reference | `REGISTERS/REQUIREMENTS.md:72` | \| Dependencias \| `REQ-0001` \| |
| reference | `REGISTERS/REQUIREMENTS.md:94` | \| Dependencias \| `REQ-0001` \| |
| reference | `REGISTERS/REQUIREMENTS.md:116` | \| Dependencias \| `REQ-0001` \| |
| reference | `REGISTERS/REQUIREMENTS.md:138` | \| Dependencias \| `REQ-0001` \| |
| reference | `REGISTERS/REQUIREMENTS.md:160` | \| Dependencias \| `REQ-0001` \| |
| reference | `REGISTERS/REQUIREMENTS.md:204` | \| Dependencias \| `REQ-0001` \| |
| reference | `REGISTERS/REQUIREMENTS.md:226` | \| Dependencias \| `REQ-0001`, `REQ-0003` \| |
| reference | `REGISTERS/REQUIREMENTS.md:298` | \| Dependencias \| `REQ-0001` \| |
| reference | `REGISTERS/TASKS.md:25` | \| `TASK-0001` \| `AEO-TASK-0001` \| Creacion \| Crear worktree y rama aislados \| `REQ-0001`, `REQ-0005` \| Completed \| |
| reference | `REGISTERS/TASKS.md:26` | \| `TASK-0002` \| `AEO-TASK-0002` \| Creacion \| Crear `PROJECT.json` y estructura documental \| `REQ-0001`, `REQ-0003`, `REQ-0004`, `REQ-0005`, `REQ-0006`, `REQ-0009`, `REQ-0010` \| Completed \| |
| reference | `REGISTERS/TASKS.md:29` | \| `TASK-0005` \| `AEO-TASK-0005` \| Revision \| Revision del propietario sobre PRE-D0 \| `REQ-0001`..`REQ-0010` \| Completed \| |
| reference | `REGISTERS/TASKS.md:33` | \| `TASK-0009` \| `AEO-TASK-0009` \| Publicacion \| Commit / publicacion de PRE-D0 \| `REQ-0001` \| Completed \| |
| reference | `REGISTERS/TASKS.md:63` | \| Requisitos \| `REQ-0001`, `REQ-0005` \| |
| reference | `REGISTERS/TASKS.md:82` | \| Requisitos \| `REQ-0001`, `REQ-0003`, `REQ-0004`, `REQ-0005`, `REQ-0006`, `REQ-0009`, `REQ-0010` \| |
| reference | `REGISTERS/TASKS.md:88` | **Objetivo:** crear el manifiesto MANAGED y la estructura documental completa de PRE-D0: `MEMORY_PROTOCOL.md` (`REQ-0004`), `APPROVALS.md` y `WORKFLOW.md` (`REQ-0005`), `TRACEABILITY.md` (`REQ-0003`), `VALIDATION.md` y `PROJECT.json` (`REQ-0006`), `README.md`, `STATUS.md` y `CHARTER.md` (`REQ-0010`), y los registros Markdown sin colecciones JSON (`REQ-0001`, `REQ-0009`). |
| reference | `REGISTERS/TASKS.md:139` | \| Requisitos \| `REQ-0001`..`REQ-0010` \| |
| reference | `REGISTERS/TASKS.md:219` | \| Requisitos \| `REQ-0001` \| |
| reference | `REGISTERS/TRACEABILITY.md:23` | \| `AEO-REQ-0001` Seguimiento versionado \| `AEO-TASK-0001`, `AEO-TASK-0002`, `AEO-TASK-0009` \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0001`, `AEO-EVD-0002`, `AEO-EVD-0003`, `AEO-EVD-0007` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:67` | \| `REQ-0001` \| Criterio 1: existe `DOCS/initiatives/AEO/` con `PROJECT.json` valido \| `AEO-EVD-0002`, `AEO-EVD-0003` \| El requisito global sigue `In Progress` hasta la revision del propietario \| |
| reference | `REGISTERS/TRACEABILITY.md:68` | \| `REQ-0001` \| Integracion versionada: commit `6677723` integrado en `main` por el merge `b364929` \| `AEO-EVD-0007` \| El requisito global sigue `In Progress`; la aprobacion no eleva automaticamente a `Verified` \| |
| reference | `REGISTERS/TRACEABILITY.md:79` | \| `REQ-0001`, `REQ-0003`, `REQ-0005`, `REQ-0007` \| Verificación y aprobación del propietario \| `TASK-0005` \| Propietario \| |

### `REQ-0002` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/REQUIREMENTS.md:42` | ## AEO-REQ-0002 — Continuidad entre sesiones |
| field (canónica) | `REGISTERS/REQUIREMENTS.md:46` | \| ID canonico \| `REQ-0002` \| |
| reference | `REGISTERS/TASKS.md:28` | \| `TASK-0004` \| `AEO-TASK-0004` \| Preparacion \| Preparar sesion inicial, evidencia, autorizaciones y continuidad \| `REQ-0002`, `REQ-0003`, `REQ-0005` \| Completed \| |
| reference | `REGISTERS/TASKS.md:120` | \| Requisitos \| `REQ-0002`, `REQ-0003`, `REQ-0005` \| |
| reference | `REGISTERS/TASKS.md:126` | **Objetivo:** preparar la sesion inicial y su indice (`REQ-0002`), el registro de evidencia y autorizaciones que alimenta la trazabilidad (`REQ-0003`) y la constancia de autorizaciones de la sesion (`REQ-0005`), incluido el paquete de continuidad. |
| reference | `REGISTERS/TRACEABILITY.md:24` | \| `AEO-REQ-0002` Continuidad \| `AEO-TASK-0004` \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0003` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:42` | - `TASK-0004` preparo la sesion inicial y el registro de evidencia/autorizaciones (`REQ-0002`, `REQ-0003`, `REQ-0005`). |
| reference | `REGISTERS/TRACEABILITY.md:80` | \| `REQ-0002` \| Cierre formal declarado 2026-12-10 sin memoria; no aplica confirmación de persistencia. Cerrado con el commit de cierre del parche documental. \| `TASK-0005` \| Propietario \| |
| reference | `REGISTERS/TRACEABILITY.md:100` | - 2026-12-10: `REQ-0002` → cierre formal (sesion cerrada sin memoria; `AEO-SES-0001` y `AEO-EVD-0007`); `TASK-0009` → evidencia (`AEO-EVD-0007`). |

### `REQ-0003` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/REQUIREMENTS.md:64` | ## AEO-REQ-0003 — Trazabilidad completa y honesta |
| field (canónica) | `REGISTERS/REQUIREMENTS.md:68` | \| ID canonico \| `REQ-0003` \| |
| reference | `REGISTERS/EVIDENCE.md:118` | **Relaciones:** `REQ-0001`, `REQ-0003`, `REQ-0009`, `TASK-0002`, `TASK-0004`. |
| reference | `REGISTERS/EVIDENCE.md:217` | **Relaciones:** `REQ-0003`, `REQ-0006`, `REQ-0007`, `REQ-0009`, `TASK-0005` (insumo de revision). |
| reference | `REGISTERS/EVIDENCE.md:384` | **Relaciones:** `REQ-0003`, `TASK-0023`, `TASK-0024`, `TASK-0025`. |
| reference | `REGISTERS/REQUIREMENTS.md:226` | \| Dependencias \| `REQ-0001`, `REQ-0003` \| |
| reference | `REGISTERS/TASKS.md:26` | \| `TASK-0002` \| `AEO-TASK-0002` \| Creacion \| Crear `PROJECT.json` y estructura documental \| `REQ-0001`, `REQ-0003`, `REQ-0004`, `REQ-0005`, `REQ-0006`, `REQ-0009`, `REQ-0010` \| Completed \| |
| reference | `REGISTERS/TASKS.md:28` | \| `TASK-0004` \| `AEO-TASK-0004` \| Preparacion \| Preparar sesion inicial, evidencia, autorizaciones y continuidad \| `REQ-0002`, `REQ-0003`, `REQ-0005` \| Completed \| |
| reference | `REGISTERS/TASKS.md:82` | \| Requisitos \| `REQ-0001`, `REQ-0003`, `REQ-0004`, `REQ-0005`, `REQ-0006`, `REQ-0009`, `REQ-0010` \| |
| reference | `REGISTERS/TASKS.md:88` | **Objetivo:** crear el manifiesto MANAGED y la estructura documental completa de PRE-D0: `MEMORY_PROTOCOL.md` (`REQ-0004`), `APPROVALS.md` y `WORKFLOW.md` (`REQ-0005`), `TRACEABILITY.md` (`REQ-0003`), `VALIDATION.md` y `PROJECT.json` (`REQ-0006`), `README.md`, `STATUS.md` y `CHARTER.md` (`REQ-0010`), y los registros Markdown sin colecciones JSON (`REQ-0001`, `REQ-0009`). |
| reference | `REGISTERS/TASKS.md:120` | \| Requisitos \| `REQ-0002`, `REQ-0003`, `REQ-0005` \| |
| reference | `REGISTERS/TASKS.md:126` | **Objetivo:** preparar la sesion inicial y su indice (`REQ-0002`), el registro de evidencia y autorizaciones que alimenta la trazabilidad (`REQ-0003`) y la constancia de autorizaciones de la sesion (`REQ-0005`), incluido el paquete de continuidad. |
| reference | `REGISTERS/TRACEABILITY.md:25` | \| `AEO-REQ-0003` Trazabilidad \| `AEO-TASK-0002`, `AEO-TASK-0004` \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0003`, `AEO-EVD-0006`, `AEO-EVD-0009` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:40` | - `TASK-0002` creo el manifiesto y la estructura documental, incluidos `GOVERNANCE/MEMORY_PROTOCOL.md` (`REQ-0004`), `GOVERNANCE/APPROVALS.md` y `GOVERNANCE/WORKFLOW.md` (`REQ-0005`), `REGISTERS/TRACEABILITY.md` (`REQ-0003`), `GOVERNANCE/VALIDATION.md` y `PROJECT.json` (`REQ-0006`) y `README.md`/`STATUS.md`/`CHARTER.md` (`REQ-0010`). |
| reference | `REGISTERS/TRACEABILITY.md:42` | - `TASK-0004` preparo la sesion inicial y el registro de evidencia/autorizaciones (`REQ-0002`, `REQ-0003`, `REQ-0005`). |
| reference | `REGISTERS/TRACEABILITY.md:79` | \| `REQ-0001`, `REQ-0003`, `REQ-0005`, `REQ-0007` \| Verificación y aprobación del propietario \| `TASK-0005` \| Propietario \| |

### `REQ-0004` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/REQUIREMENTS.md:86` | ## AEO-REQ-0004 — Memoria auxiliar subordinada |
| field (canónica) | `REGISTERS/REQUIREMENTS.md:90` | \| ID canonico \| `REQ-0004` \| |
| reference | `ARCHITECTURE/MEMORY.md:27` | La memoria persistente solo puede usarse como recuperación y referencia; nunca como fuente de verdad ni archivo histórico (`REQ-0004`, `MEMORY_PROTOCOL.md`). |
| reference | `ARCHITECTURE/TO_BE.md:149` | - La memoria persistente solo puede usarse como recuperación y referencia; nunca como fuente de verdad ni archivo histórico (`REQ-0004`). |
| reference | `DECISIONS/ADR-1003-memory-model-subordinated.md:51` | - `REQ-0004`: Memoria auxiliar subordinada, nunca fuente de verdad. |
| reference | `REGISTERS/EVIDENCE.md:157` | **Relaciones:** `REQ-0004`, `REQ-0007`, `REQ-0008`, `TASK-0007`. |
| reference | `REGISTERS/EVIDENCE.md:342` | **Relaciones:** `REQ-0004` (memoria auxiliar subordinada), `TASK-0007` (revalidacion de memoria en D0). |
| reference | `REGISTERS/REQUIREMENTS.md:182` | \| Dependencias \| `REQ-0004`, `REQ-0007` \| |
| reference | `REGISTERS/TASKS.md:26` | \| `TASK-0002` \| `AEO-TASK-0002` \| Creacion \| Crear `PROJECT.json` y estructura documental \| `REQ-0001`, `REQ-0003`, `REQ-0004`, `REQ-0005`, `REQ-0006`, `REQ-0009`, `REQ-0010` \| Completed \| |
| reference | `REGISTERS/TASKS.md:31` | \| `TASK-0007` \| `AEO-TASK-0007` \| Verificacion \| Revalidar auditoria de memoria en D0 \| `REQ-0004`, `REQ-0008` \| Completed \| |
| reference | `REGISTERS/TASKS.md:38` | \| `TASK-0014` \| `AEO-TASK-0014` \| Creacion \| Modelo de contexto y memoria \| `REQ-0004`, `REQ-0011` \| Completed \| |
| reference | `REGISTERS/TASKS.md:82` | \| Requisitos \| `REQ-0001`, `REQ-0003`, `REQ-0004`, `REQ-0005`, `REQ-0006`, `REQ-0009`, `REQ-0010` \| |
| reference | `REGISTERS/TASKS.md:88` | **Objetivo:** crear el manifiesto MANAGED y la estructura documental completa de PRE-D0: `MEMORY_PROTOCOL.md` (`REQ-0004`), `APPROVALS.md` y `WORKFLOW.md` (`REQ-0005`), `TRACEABILITY.md` (`REQ-0003`), `VALIDATION.md` y `PROJECT.json` (`REQ-0006`), `README.md`, `STATUS.md` y `CHARTER.md` (`REQ-0010`), y los registros Markdown sin colecciones JSON (`REQ-0001`, `REQ-0009`). |
| reference | `REGISTERS/TASKS.md:181` | \| Requisitos \| `REQ-0004`, `REQ-0008` \| |
| reference | `REGISTERS/TASKS.md:312` | \| Requisitos \| `REQ-0004`, `REQ-0011` \| |
| reference | `REGISTERS/TRACEABILITY.md:26` | \| `AEO-REQ-0004` Memoria auxiliar \| `AEO-TASK-0002` \| `AEO-TASK-0005`, `AEO-TASK-0007` (D0, completado) \| `ADR-1001` \| `AEO-EVD-0004` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:40` | - `TASK-0002` creo el manifiesto y la estructura documental, incluidos `GOVERNANCE/MEMORY_PROTOCOL.md` (`REQ-0004`), `GOVERNANCE/APPROVALS.md` y `GOVERNANCE/WORKFLOW.md` (`REQ-0005`), `REGISTERS/TRACEABILITY.md` (`REQ-0003`), `GOVERNANCE/VALIDATION.md` y `PROJECT.json` (`REQ-0006`) y `README.md`/`STATUS.md`/`CHARTER.md` (`REQ-0010`). |
| reference | `REGISTERS/TRACEABILITY.md:81` | \| `REQ-0004`, `REQ-0008` \| Revalidación completada en D0 (`AEO-EVD-0004`: 17 hallazgos, 8 VERIFIED y 9 REPORTED); falta aprobación del propietario y reconciliar `TASK-0006`/`TASK-0007` en `TASKS.md`. \| `TASK-0007` (D0) \| Propietario / Analyst \| |
| reference | `REGISTERS/TRACEABILITY.md:101` | - D0: `TASK-0007` → revalidacion de memoria (`AEO-EVD-0004`, 17 hallazgos: 8 VERIFIED y 9 REPORTED); `REQ-0004` y `REQ-0008` dejan de estar bloqueados por D0. |
| reference | `SESSIONS/AEO-SES-D0-0001.md:54` | - `REGISTERS/EVIDENCE.md` (`AEO-EVD-0004`), `REGISTERS/REQUIREMENTS.md` (`REQ-0004`, `REQ-0006`, `REQ-0007`, `REQ-0008`), `REGISTERS/TRACEABILITY.md`, `REGISTERS/TASKS.md`, `REGISTERS/RISKS.md` |
| reference | `SESSIONS/AEO-SES-D0-0001.md:146` | - `REGISTERS/REQUIREMENTS.md` (`REQ-0004`, `REQ-0006`, `REQ-0007`, `REQ-0008`, `REQ-0010`) |

### `REQ-0005` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/REQUIREMENTS.md:108` | ## AEO-REQ-0005 — Gobernanza y autorizaciones separadas |
| field (canónica) | `REGISTERS/REQUIREMENTS.md:112` | \| ID canonico \| `REQ-0005` \| |
| reference | `REGISTERS/EVIDENCE.md:75` | **Relaciones:** `REQ-0005`, `REQ-0010`, `TASK-0001`. |
| reference | `REGISTERS/EVIDENCE.md:475` | **Relaciones:** `AEO-EVD-0009`, `AEO-EVD-0010`, `TASK-0025`, `TASK-0026`, `TASK-0027`, `TASK-0028`, `REQ-0005`, `REQ-0012`, `AEO-RSK-D2-0001`. |
| reference | `REGISTERS/EVIDENCE.md:552` | **Relaciones:** `AEO-EVD-0009`, `AEO-EVD-0011`, `AEO-EVD-0012`, `TASK-0025`, `TASK-0026`, `TASK-0028`, `REQ-0005`, `REQ-0012`, `AEO-RSK-D2-0001`, `SESSIONS/AEO-SES-D2-0002`, PR #128. |
| reference | `REGISTERS/TASKS.md:25` | \| `TASK-0001` \| `AEO-TASK-0001` \| Creacion \| Crear worktree y rama aislados \| `REQ-0001`, `REQ-0005` \| Completed \| |
| reference | `REGISTERS/TASKS.md:26` | \| `TASK-0002` \| `AEO-TASK-0002` \| Creacion \| Crear `PROJECT.json` y estructura documental \| `REQ-0001`, `REQ-0003`, `REQ-0004`, `REQ-0005`, `REQ-0006`, `REQ-0009`, `REQ-0010` \| Completed \| |
| reference | `REGISTERS/TASKS.md:28` | \| `TASK-0004` \| `AEO-TASK-0004` \| Preparacion \| Preparar sesion inicial, evidencia, autorizaciones y continuidad \| `REQ-0002`, `REQ-0003`, `REQ-0005` \| Completed \| |
| reference | `REGISTERS/TASKS.md:41` | \| `TASK-0017` \| `AEO-TASK-0017` \| Creacion \| Modelo de permisos, aprobaciones y gobernanza \| `REQ-0005`, `REQ-0011` \| Completed \| |
| reference | `REGISTERS/TASKS.md:49` | \| `TASK-0025` \| `AEO-TASK-0025` \| Publicacion \| Decision del propietario sobre merge PR #128 y destino `6c9a87b` \| `REQ-0005`, `REQ-0012` \| Blocked \| |
| reference | `REGISTERS/TASKS.md:50` | \| `TASK-0026` \| `AEO-TASK-0026` \| Cierre \| Cierre tecnico y documentalmente de D2-P0.1 \| `REQ-0005`, `REQ-0012` \| Completed \| |
| reference | `REGISTERS/TASKS.md:51` | \| `TASK-0027` \| `AEO-TASK-0027` \| Planificacion \| Declarar profiles.work y revisar ceremonia \| `REQ-0005` \| Proposed \| |
| reference | `REGISTERS/TASKS.md:63` | \| Requisitos \| `REQ-0001`, `REQ-0005` \| |
| reference | `REGISTERS/TASKS.md:82` | \| Requisitos \| `REQ-0001`, `REQ-0003`, `REQ-0004`, `REQ-0005`, `REQ-0006`, `REQ-0009`, `REQ-0010` \| |
| reference | `REGISTERS/TASKS.md:88` | **Objetivo:** crear el manifiesto MANAGED y la estructura documental completa de PRE-D0: `MEMORY_PROTOCOL.md` (`REQ-0004`), `APPROVALS.md` y `WORKFLOW.md` (`REQ-0005`), `TRACEABILITY.md` (`REQ-0003`), `VALIDATION.md` y `PROJECT.json` (`REQ-0006`), `README.md`, `STATUS.md` y `CHARTER.md` (`REQ-0010`), y los registros Markdown sin colecciones JSON (`REQ-0001`, `REQ-0009`). |
| reference | `REGISTERS/TASKS.md:120` | \| Requisitos \| `REQ-0002`, `REQ-0003`, `REQ-0005` \| |
| reference | `REGISTERS/TASKS.md:126` | **Objetivo:** preparar la sesion inicial y su indice (`REQ-0002`), el registro de evidencia y autorizaciones que alimenta la trazabilidad (`REQ-0003`) y la constancia de autorizaciones de la sesion (`REQ-0005`), incluido el paquete de continuidad. |
| reference | `REGISTERS/TASKS.md:369` | \| Requisitos \| `REQ-0005`, `REQ-0011` \| |
| reference | `REGISTERS/TASKS.md:525` | \| Requisitos \| `REQ-0005`, `REQ-0012` \| |
| reference | `REGISTERS/TASKS.md:548` | \| Requisitos \| `REQ-0005`, `REQ-0012` \| |
| reference | `REGISTERS/TASKS.md:569` | \| Requisitos \| `REQ-0005` \| |
| reference | `REGISTERS/TRACEABILITY.md:27` | \| `AEO-REQ-0005` Gobernanza \| `AEO-TASK-0001`, `AEO-TASK-0002`, `AEO-TASK-0004`, `AEO-TASK-0025` (Blocked), `AEO-TASK-0026` (Completed) \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0001`, `AEO-EVD-0003`, `AEO-EVD-0011`, `AEO-EVD-0013` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:40` | - `TASK-0002` creo el manifiesto y la estructura documental, incluidos `GOVERNANCE/MEMORY_PROTOCOL.md` (`REQ-0004`), `GOVERNANCE/APPROVALS.md` y `GOVERNANCE/WORKFLOW.md` (`REQ-0005`), `REGISTERS/TRACEABILITY.md` (`REQ-0003`), `GOVERNANCE/VALIDATION.md` y `PROJECT.json` (`REQ-0006`) y `README.md`/`STATUS.md`/`CHARTER.md` (`REQ-0010`). |
| reference | `REGISTERS/TRACEABILITY.md:42` | - `TASK-0004` preparo la sesion inicial y el registro de evidencia/autorizaciones (`REQ-0002`, `REQ-0003`, `REQ-0005`). |
| reference | `REGISTERS/TRACEABILITY.md:79` | \| `REQ-0001`, `REQ-0003`, `REQ-0005`, `REQ-0007` \| Verificación y aprobación del propietario \| `TASK-0005` \| Propietario \| |
| reference | `STATUS.md:84` | `TASK-0006` y `TASK-0007` quedaron `Completed` con la entrega D0 (`be854d7`, `AEO-EVD-0004`). `TASK-0010` a `TASK-0022` quedaron `Completed` con la entrega D1 (`ef5f4ae`). `TASK-0023` quedó `Completed` como ejecución histórica del piloto (no aprobado; `P0.1-5`, `P0.1-8` y `P0.1-12` sin reclasificar; `P0.1-7` PARTIAL). `TASK-0024` está `Completed` (evidencia `AEO-EVD-0009` y `AEO-EVD-0010`; CORRECTION_REVIEW=PASS). `TASK-0026` está `Completed` (cierre técnico/documental de D2-P0.1; `AEO-EVD-0011` registrada; commit local de cierre `ea8acd4`). `TASK-0027` está `Proposed` (declarar profiles.work y revisar ceremonia; `REQ-0005`; perfil ausente y early return de `se ceremony`, sin inventar campos). `TASK-0028` está `Completed` (implementación local `se audit ids` como `DECLARED_SUPPORT`; evidencia `AEO-EVD-0012` registrada por Analyst; autorización del propietario cubrió implementación local; vía `DECLARED_SUPPORT` no exige ADR ni VERSION). `TASK-0025` está `Blocked` por la decisión pendiente sobre el destino de `6c9a87b` y el merge del PR #128; push y PR ya fueron autorizados y ejecutados, el merge no. |

### `REQ-0006` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/REQUIREMENTS.md:130` | ## AEO-REQ-0006 — Validacion MANAGED explicita |
| field (canónica) | `REGISTERS/REQUIREMENTS.md:134` | \| ID canonico \| `REQ-0006` \| |
| reference | `REGISTERS/EVIDENCE.md:99` | **Relaciones:** `REQ-0001`, `REQ-0006`, `REQ-0007`, `TASK-0003`, `TASK-0005` (insumo de revision). |
| reference | `REGISTERS/EVIDENCE.md:217` | **Relaciones:** `REQ-0003`, `REQ-0006`, `REQ-0007`, `REQ-0009`, `TASK-0005` (insumo de revision). |
| reference | `REGISTERS/TASKS.md:26` | \| `TASK-0002` \| `AEO-TASK-0002` \| Creacion \| Crear `PROJECT.json` y estructura documental \| `REQ-0001`, `REQ-0003`, `REQ-0004`, `REQ-0005`, `REQ-0006`, `REQ-0009`, `REQ-0010` \| Completed \| |
| reference | `REGISTERS/TASKS.md:27` | \| `TASK-0003` \| `AEO-TASK-0003` \| Verificacion \| Ejecutar validacion MANAGED \| `REQ-0006` \| Completed \| |
| reference | `REGISTERS/TASKS.md:82` | \| Requisitos \| `REQ-0001`, `REQ-0003`, `REQ-0004`, `REQ-0005`, `REQ-0006`, `REQ-0009`, `REQ-0010` \| |
| reference | `REGISTERS/TASKS.md:88` | **Objetivo:** crear el manifiesto MANAGED y la estructura documental completa de PRE-D0: `MEMORY_PROTOCOL.md` (`REQ-0004`), `APPROVALS.md` y `WORKFLOW.md` (`REQ-0005`), `TRACEABILITY.md` (`REQ-0003`), `VALIDATION.md` y `PROJECT.json` (`REQ-0006`), `README.md`, `STATUS.md` y `CHARTER.md` (`REQ-0010`), y los registros Markdown sin colecciones JSON (`REQ-0001`, `REQ-0009`). |
| reference | `REGISTERS/TASKS.md:101` | \| Requisitos \| `REQ-0006` \| |
| reference | `REGISTERS/TRACEABILITY.md:28` | \| `AEO-REQ-0006` Validacion MANAGED \| `AEO-TASK-0002`, `AEO-TASK-0003` \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0002`, `AEO-EVD-0006` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:40` | - `TASK-0002` creo el manifiesto y la estructura documental, incluidos `GOVERNANCE/MEMORY_PROTOCOL.md` (`REQ-0004`), `GOVERNANCE/APPROVALS.md` y `GOVERNANCE/WORKFLOW.md` (`REQ-0005`), `REGISTERS/TRACEABILITY.md` (`REQ-0003`), `GOVERNANCE/VALIDATION.md` y `PROJECT.json` (`REQ-0006`) y `README.md`/`STATUS.md`/`CHARTER.md` (`REQ-0010`). |
| reference | `REGISTERS/TRACEABILITY.md:69` | \| `REQ-0006` \| Criterio 3: `se validate --project` PASS \| `AEO-EVD-0002` \| PASS registrado el 2026-12-10; el requisito global sigue `In Progress` \| |
| reference | `REGISTERS/TRACEABILITY.md:82` | \| `REQ-0006` \| Aprobación del propietario sobre el requisito global; el criterio PASS ya está cumplido. \| `TASK-0005` \| Propietario \| |
| reference | `SESSIONS/AEO-SES-D0-0001.md:54` | - `REGISTERS/EVIDENCE.md` (`AEO-EVD-0004`), `REGISTERS/REQUIREMENTS.md` (`REQ-0004`, `REQ-0006`, `REQ-0007`, `REQ-0008`), `REGISTERS/TRACEABILITY.md`, `REGISTERS/TASKS.md`, `REGISTERS/RISKS.md` |
| reference | `SESSIONS/AEO-SES-D0-0001.md:146` | - `REGISTERS/REQUIREMENTS.md` (`REQ-0004`, `REQ-0006`, `REQ-0007`, `REQ-0008`, `REQ-0010`) |

### `REQ-0007` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/REQUIREMENTS.md:152` | ## AEO-REQ-0007 — Clasificacion epistemica obligatoria |
| field (canónica) | `REGISTERS/REQUIREMENTS.md:156` | \| ID canonico \| `REQ-0007` \| |
| reference | `REGISTERS/EVIDENCE.md:99` | **Relaciones:** `REQ-0001`, `REQ-0006`, `REQ-0007`, `TASK-0003`, `TASK-0005` (insumo de revision). |
| reference | `REGISTERS/EVIDENCE.md:157` | **Relaciones:** `REQ-0004`, `REQ-0007`, `REQ-0008`, `TASK-0007`. |
| reference | `REGISTERS/EVIDENCE.md:217` | **Relaciones:** `REQ-0003`, `REQ-0006`, `REQ-0007`, `REQ-0009`, `TASK-0005` (insumo de revision). |
| reference | `REGISTERS/REQUIREMENTS.md:182` | \| Dependencias \| `REQ-0004`, `REQ-0007` \| |
| reference | `REGISTERS/TRACEABILITY.md:29` | \| `AEO-REQ-0007` Clasificacion epistemica \| `AEO-TASK-0002` \| `AEO-TASK-0005`, `AEO-TASK-0007` (D0, completado) \| `ADR-1001` \| `AEO-EVD-0002`, `AEO-EVD-0004`, `AEO-EVD-0006` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:79` | \| `REQ-0001`, `REQ-0003`, `REQ-0005`, `REQ-0007` \| Verificación y aprobación del propietario \| `TASK-0005` \| Propietario \| |
| reference | `SESSIONS/AEO-SES-D0-0001.md:54` | - `REGISTERS/EVIDENCE.md` (`AEO-EVD-0004`), `REGISTERS/REQUIREMENTS.md` (`REQ-0004`, `REQ-0006`, `REQ-0007`, `REQ-0008`), `REGISTERS/TRACEABILITY.md`, `REGISTERS/TASKS.md`, `REGISTERS/RISKS.md` |
| reference | `SESSIONS/AEO-SES-D0-0001.md:146` | - `REGISTERS/REQUIREMENTS.md` (`REQ-0004`, `REQ-0006`, `REQ-0007`, `REQ-0008`, `REQ-0010`) |

### `REQ-0008` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/REQUIREMENTS.md:174` | ## AEO-REQ-0008 — Deuda de memoria como insumo de D0 |
| field (canónica) | `REGISTERS/REQUIREMENTS.md:178` | \| ID canonico \| `REQ-0008` \| |
| reference | `REGISTERS/EVIDENCE.md:157` | **Relaciones:** `REQ-0004`, `REQ-0007`, `REQ-0008`, `TASK-0007`. |
| reference | `REGISTERS/TASKS.md:30` | \| `TASK-0006` \| `AEO-TASK-0006` \| Planificacion \| Autorizar y planificar D0 \| `REQ-0008` \| Completed \| |
| reference | `REGISTERS/TASKS.md:31` | \| `TASK-0007` \| `AEO-TASK-0007` \| Verificacion \| Revalidar auditoria de memoria en D0 \| `REQ-0004`, `REQ-0008` \| Completed \| |
| reference | `REGISTERS/TASKS.md:160` | \| Requisitos \| `REQ-0008` \| |
| reference | `REGISTERS/TASKS.md:181` | \| Requisitos \| `REQ-0004`, `REQ-0008` \| |
| reference | `REGISTERS/TRACEABILITY.md:30` | \| `AEO-REQ-0008` Deuda de memoria D0 \| `AEO-TASK-0006` (propuesta) \| `AEO-TASK-0007` (D0, completado) \| `ADR-1001` \| `AEO-EVD-0004` \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:81` | \| `REQ-0004`, `REQ-0008` \| Revalidación completada en D0 (`AEO-EVD-0004`: 17 hallazgos, 8 VERIFIED y 9 REPORTED); falta aprobación del propietario y reconciliar `TASK-0006`/`TASK-0007` en `TASKS.md`. \| `TASK-0007` (D0) \| Propietario / Analyst \| |
| reference | `REGISTERS/TRACEABILITY.md:101` | - D0: `TASK-0007` → revalidacion de memoria (`AEO-EVD-0004`, 17 hallazgos: 8 VERIFIED y 9 REPORTED); `REQ-0004` y `REQ-0008` dejan de estar bloqueados por D0. |
| reference | `SESSIONS/AEO-SES-D0-0001.md:54` | - `REGISTERS/EVIDENCE.md` (`AEO-EVD-0004`), `REGISTERS/REQUIREMENTS.md` (`REQ-0004`, `REQ-0006`, `REQ-0007`, `REQ-0008`), `REGISTERS/TRACEABILITY.md`, `REGISTERS/TASKS.md`, `REGISTERS/RISKS.md` |
| reference | `SESSIONS/AEO-SES-D0-0001.md:146` | - `REGISTERS/REQUIREMENTS.md` (`REQ-0004`, `REQ-0006`, `REQ-0007`, `REQ-0008`, `REQ-0010`) |

### `REQ-0009` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/REQUIREMENTS.md:196` | ## AEO-REQ-0009 — Markdown-first sin duplicacion |
| field (canónica) | `REGISTERS/REQUIREMENTS.md:200` | \| ID canonico \| `REQ-0009` \| |
| reference | `REGISTERS/EVIDENCE.md:118` | **Relaciones:** `REQ-0001`, `REQ-0003`, `REQ-0009`, `TASK-0002`, `TASK-0004`. |
| reference | `REGISTERS/EVIDENCE.md:217` | **Relaciones:** `REQ-0003`, `REQ-0006`, `REQ-0007`, `REQ-0009`, `TASK-0005` (insumo de revision). |
| reference | `REGISTERS/TASKS.md:26` | \| `TASK-0002` \| `AEO-TASK-0002` \| Creacion \| Crear `PROJECT.json` y estructura documental \| `REQ-0001`, `REQ-0003`, `REQ-0004`, `REQ-0005`, `REQ-0006`, `REQ-0009`, `REQ-0010` \| Completed \| |
| reference | `REGISTERS/TASKS.md:82` | \| Requisitos \| `REQ-0001`, `REQ-0003`, `REQ-0004`, `REQ-0005`, `REQ-0006`, `REQ-0009`, `REQ-0010` \| |
| reference | `REGISTERS/TASKS.md:88` | **Objetivo:** crear el manifiesto MANAGED y la estructura documental completa de PRE-D0: `MEMORY_PROTOCOL.md` (`REQ-0004`), `APPROVALS.md` y `WORKFLOW.md` (`REQ-0005`), `TRACEABILITY.md` (`REQ-0003`), `VALIDATION.md` y `PROJECT.json` (`REQ-0006`), `README.md`, `STATUS.md` y `CHARTER.md` (`REQ-0010`), y los registros Markdown sin colecciones JSON (`REQ-0001`, `REQ-0009`). |
| reference | `REGISTERS/TRACEABILITY.md:31` | \| `AEO-REQ-0009` Markdown-first \| `AEO-TASK-0002` \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0003`, `AEO-EVD-0006` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:70` | \| `REQ-0009` \| Criterios 1-2: sin colecciones JSON; `PROJECT.json` unico JSON \| `AEO-EVD-0003` \| Cumplido en PRE-D0 \| |
| reference | `REGISTERS/TRACEABILITY.md:83` | \| `REQ-0009` \| Aprobación del propietario sobre el requisito global; los criterios 1-2 ya están cumplidos. \| `TASK-0005` \| Propietario \| |

### `REQ-0010` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/REQUIREMENTS.md:290` | ## AEO-REQ-0010 — Descubribilidad |
| field (canónica) | `REGISTERS/REQUIREMENTS.md:294` | \| ID canonico \| `REQ-0010` \| |
| reference | `ARCHITECTURE/AS_IS.md:111` | ## 8. Inconsistencia DOCS/README.md (TASK-0008, REQ-0010) |
| reference | `DECISIONS/ADR-1001-documentation-continuity-foundation.md:133` | - Requisitos: `AEO-REQ-0001`..`AEO-REQ-0010`. |
| reference | `REGISTERS/EVIDENCE.md:75` | **Relaciones:** `REQ-0005`, `REQ-0010`, `TASK-0001`. |
| reference | `REGISTERS/TASKS.md:26` | \| `TASK-0002` \| `AEO-TASK-0002` \| Creacion \| Crear `PROJECT.json` y estructura documental \| `REQ-0001`, `REQ-0003`, `REQ-0004`, `REQ-0005`, `REQ-0006`, `REQ-0009`, `REQ-0010` \| Completed \| |
| reference | `REGISTERS/TASKS.md:29` | \| `TASK-0005` \| `AEO-TASK-0005` \| Revision \| Revision del propietario sobre PRE-D0 \| `REQ-0001`..`REQ-0010` \| Completed \| |
| reference | `REGISTERS/TASKS.md:32` | \| `TASK-0008` \| `AEO-TASK-0008` \| Creacion \| Resolver inconsistencia de `DOCS/README.md` \| `REQ-0010` \| Proposed \| |
| reference | `REGISTERS/TASKS.md:82` | \| Requisitos \| `REQ-0001`, `REQ-0003`, `REQ-0004`, `REQ-0005`, `REQ-0006`, `REQ-0009`, `REQ-0010` \| |
| reference | `REGISTERS/TASKS.md:88` | **Objetivo:** crear el manifiesto MANAGED y la estructura documental completa de PRE-D0: `MEMORY_PROTOCOL.md` (`REQ-0004`), `APPROVALS.md` y `WORKFLOW.md` (`REQ-0005`), `TRACEABILITY.md` (`REQ-0003`), `VALIDATION.md` y `PROJECT.json` (`REQ-0006`), `README.md`, `STATUS.md` y `CHARTER.md` (`REQ-0010`), y los registros Markdown sin colecciones JSON (`REQ-0001`, `REQ-0009`). |
| reference | `REGISTERS/TASKS.md:139` | \| Requisitos \| `REQ-0001`..`REQ-0010` \| |
| reference | `REGISTERS/TASKS.md:200` | \| Requisitos \| `REQ-0010` \| |
| reference | `REGISTERS/TRACEABILITY.md:32` | \| `AEO-REQ-0010` Descubribilidad \| `AEO-TASK-0002`, `AEO-TASK-0008` (propuesta) \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0001`, `AEO-EVD-0003` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:40` | - `TASK-0002` creo el manifiesto y la estructura documental, incluidos `GOVERNANCE/MEMORY_PROTOCOL.md` (`REQ-0004`), `GOVERNANCE/APPROVALS.md` y `GOVERNANCE/WORKFLOW.md` (`REQ-0005`), `REGISTERS/TRACEABILITY.md` (`REQ-0003`), `GOVERNANCE/VALIDATION.md` y `PROJECT.json` (`REQ-0006`) y `README.md`/`STATUS.md`/`CHARTER.md` (`REQ-0010`). |
| reference | `REGISTERS/TRACEABILITY.md:84` | \| `REQ-0010` \| Enlace o excepción documentada en `DOCS/README.md` \| `TASK-0008` \| Documentation \| |
| reference | `REGISTERS/TRACEABILITY.md:93` | \| `REQ-0010` → enlace desde `DOCS/README.md` \| Pendiente \| `TASK-0008` `Proposed`; modificar `DOCS/README.md` no esta autorizado \| |
| reference | `SESSIONS/AEO-SES-D0-0001.md:146` | - `REGISTERS/REQUIREMENTS.md` (`REQ-0004`, `REQ-0006`, `REQ-0007`, `REQ-0008`, `REQ-0010`) |

### `REQ-0011` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/REQUIREMENTS.md:218` | ## AEO-REQ-0011 — Arquitectura objetivo documentada (D1) |
| field (canónica) | `REGISTERS/REQUIREMENTS.md:222` | \| ID canonico \| `REQ-0011` \| |
| reference | `ARCHITECTURE/SDD-P0.md:12` | \| Requisitos \| `REQ-0011`, `REQ-0012` \| |
| reference | `REGISTERS/BACKLOG-P0.md:12` | \| Requisitos \| `REQ-0011`, `REQ-0012` \| |
| reference | `REGISTERS/REQUIREMENTS.md:251` | \| Dependencias \| `REQ-0011` \| |
| reference | `REGISTERS/REQUIREMENTS.md:275` | \| Dependencias \| `REQ-0011`, `REQ-0012` \| |
| reference | `REGISTERS/TASKS.md:34` | \| `TASK-0010` \| `AEO-TASK-0010` \| Planificacion \| Autorizar y planificar D1 \| `REQ-0011`, `REQ-0012` \| Completed \| |
| reference | `REGISTERS/TASKS.md:35` | \| `TASK-0011` \| `AEO-TASK-0011` \| Creacion \| Diseno arquitectura objetivo (TO_BE) \| `REQ-0011` \| Completed \| |
| reference | `REGISTERS/TASKS.md:36` | \| `TASK-0012` \| `AEO-TASK-0012` \| Creacion \| Modelo lógico de componentes y responsabilidades \| `REQ-0011` \| Completed \| |
| reference | `REGISTERS/TASKS.md:37` | \| `TASK-0013` \| `AEO-TASK-0013` \| Creacion \| Flujos de datos y secuencias de ejecución \| `REQ-0011` \| Completed \| |
| reference | `REGISTERS/TASKS.md:38` | \| `TASK-0014` \| `AEO-TASK-0014` \| Creacion \| Modelo de contexto y memoria \| `REQ-0004`, `REQ-0011` \| Completed \| |
| reference | `REGISTERS/TASKS.md:39` | \| `TASK-0015` \| `AEO-TASK-0015` \| Creacion \| Modelo de orquestación y selección de agentes \| `REQ-0011` \| Completed \| |
| reference | `REGISTERS/TASKS.md:40` | \| `TASK-0016` \| `AEO-TASK-0016` \| Creacion \| Modelo de observabilidad, evaluación y aprendizaje \| `REQ-0011` \| Completed \| |
| reference | `REGISTERS/TASKS.md:41` | \| `TASK-0017` \| `AEO-TASK-0017` \| Creacion \| Modelo de permisos, aprobaciones y gobernanza \| `REQ-0005`, `REQ-0011` \| Completed \| |
| reference | `REGISTERS/TASKS.md:42` | \| `TASK-0018` \| `AEO-TASK-0018` \| Creacion \| Estrategia de integración con OpenCode y otros harnesses \| `REQ-0011` \| Completed \| |
| reference | `REGISTERS/TASKS.md:43` | \| `TASK-0019` \| `AEO-TASK-0019` \| Creacion \| ADRs de decisiones arquitectónicas D1 \| `REQ-0011` \| Completed \| |
| reference | `REGISTERS/TASKS.md:236` | \| Requisitos \| `REQ-0011`, `REQ-0012` \| |
| reference | `REGISTERS/TASKS.md:255` | \| Requisitos \| `REQ-0011` \| |
| reference | `REGISTERS/TASKS.md:274` | \| Requisitos \| `REQ-0011` \| |
| reference | `REGISTERS/TASKS.md:293` | \| Requisitos \| `REQ-0011` \| |
| reference | `REGISTERS/TASKS.md:312` | \| Requisitos \| `REQ-0004`, `REQ-0011` \| |
| reference | `REGISTERS/TASKS.md:331` | \| Requisitos \| `REQ-0011` \| |
| reference | `REGISTERS/TASKS.md:350` | \| Requisitos \| `REQ-0011` \| |
| reference | `REGISTERS/TASKS.md:369` | \| Requisitos \| `REQ-0005`, `REQ-0011` \| |
| reference | `REGISTERS/TASKS.md:388` | \| Requisitos \| `REQ-0011` \| |
| reference | `REGISTERS/TASKS.md:407` | \| Requisitos \| `REQ-0011` \| |
| reference | `REGISTERS/TEST-STRATEGY.md:54` | \| `REQ-0011` Arquitectura objetivo \| `AEO-TASK-0011` (TO_BE) \| `AEO-TASK-0019` (ADR-1002) \| `ADR-1002` \| `ARCHITECTURE/TO_BE.md` \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:33` | \| `AEO-REQ-0011` Arquitectura objetivo \| `AEO-TASK-0010` (planificación), `AEO-TASK-0011`, `AEO-TASK-0012`, `AEO-TASK-0013`, `AEO-TASK-0014`, `AEO-TASK-0015`, `AEO-TASK-0016`, `AEO-TASK-0017`, `AEO-TASK-0018`, `AEO-TASK-0019` \| `AEO-TASK-0019` (ADRs; aprobación del propietario pendiente) \| `ADR-1002` (propuesta) \| `ARCHITECTURE/TO_BE.md`, `ARCHITECTURE/COMPONENTS.md`, `ARCHITECTURE/FLOWS.md`, `ARCHITECTURE/MEMORY.md`, `ARCHITECTURE/ORCHESTRATION.md`, `ARCHITECTURE/OBSERVABILITY.md`, `ARCHITECTURE/GOVERNANCE.md`, `ARCHITECTURE/INTEGRATION.md`, `DECISIONS/ADR-1002`..`ADR-1005`, commit `ef5f4ae` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:71` | \| `REQ-0011` \| Criterio 1: `ARCHITECTURE/TO_BE.md` contiene las nueve capacidades (C1-C9) \| Commit `ef5f4ae`; `ARCHITECTURE/TO_BE.md` \| Diseño D1 cerrado; el requisito sigue `In Progress` hasta aprobación del propietario \| |
| reference | `REGISTERS/TRACEABILITY.md:85` | \| `REQ-0011` \| Aprobación del propietario de la arquitectura D1 y de `ADR-1002` a `ADR-1005` \| `TASK-0019` \| Propietario \| |
| reference | `REGISTERS/TRACEABILITY.md:96` | \| `REQ-0011`..`REQ-0013` → aprobacion del propietario \| Pendiente \| Diseno D1 cerrado en `ef5f4ae`; ADRs y requisitos sin aprobacion \| |
| reference | `REGISTERS/TRACEABILITY.md:102` | - D1: `TASK-0010`..`TASK-0022` → `Completed` con commit `ef5f4ae` y documentos D1; `REQ-0011`..`REQ-0013` quedan a la espera de aprobacion del propietario. |
| reference | `SESSIONS/AEO-SES-D1-0001-CONTINUITY.md:39` | \| `REQUIREMENTS.md` actualizado: REQ-0011, 0012, 0013 \| D1-6 \| DESIGN-ONLY \| |
| reference | `SESSIONS/AEO-SES-D1-0001.md:40` | \| D1-6 \| Actualización de `REGISTERS/REQUIREMENTS.md`: REQ-0011, REQ-0012, REQ-0013 \| Completado \| |
| reference | `SESSIONS/AEO-SES-D1-0001.md:70` | - `REGISTERS/REQUIREMENTS.md`: REQ-0011, REQ-0012, REQ-0013 |
| reference | `SESSIONS/AEO-SES-D1-0001.md:168` | - `REGISTERS/REQUIREMENTS.md` (`REQ-0011`, `REQ-0012`, `REQ-0013`) |

### `REQ-0012` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/REQUIREMENTS.md:243` | ## AEO-REQ-0012 — Primer recorrido funcional (P0) |
| field (canónica) | `REGISTERS/REQUIREMENTS.md:247` | \| ID canonico \| `REQ-0012` \| |
| reference | `ARCHITECTURE/SDD-P0.md:12` | \| Requisitos \| `REQ-0011`, `REQ-0012` \| |
| reference | `REGISTERS/BACKLOG-P0.md:12` | \| Requisitos \| `REQ-0011`, `REQ-0012` \| |
| reference | `REGISTERS/EVIDENCE.md:475` | **Relaciones:** `AEO-EVD-0009`, `AEO-EVD-0010`, `TASK-0025`, `TASK-0026`, `TASK-0027`, `TASK-0028`, `REQ-0005`, `REQ-0012`, `AEO-RSK-D2-0001`. |
| reference | `REGISTERS/EVIDENCE.md:523` | **Relaciones:** `AEO-EVD-0009`, `AEO-EVD-0010`, `AEO-EVD-0011`, `AEO-EVD-0013`, `TASK-0025`, `TASK-0027`, `TASK-0028`, `REQ-0012`, `AEO-RSK-D2-0001`, `SESSIONS/AEO-SES-D2-0002`. |
| reference | `REGISTERS/EVIDENCE.md:552` | **Relaciones:** `AEO-EVD-0009`, `AEO-EVD-0011`, `AEO-EVD-0012`, `TASK-0025`, `TASK-0026`, `TASK-0028`, `REQ-0005`, `REQ-0012`, `AEO-RSK-D2-0001`, `SESSIONS/AEO-SES-D2-0002`, PR #128. |
| reference | `REGISTERS/REQUIREMENTS.md:275` | \| Dependencias \| `REQ-0011`, `REQ-0012` \| |
| reference | `REGISTERS/TASKS.md:34` | \| `TASK-0010` \| `AEO-TASK-0010` \| Planificacion \| Autorizar y planificar D1 \| `REQ-0011`, `REQ-0012` \| Completed \| |
| reference | `REGISTERS/TASKS.md:44` | \| `TASK-0020` \| `AEO-TASK-0020` \| Creacion \| SDD de primera entrega funcional (P0) \| `REQ-0012` \| Completed \| |
| reference | `REGISTERS/TASKS.md:45` | \| `TASK-0021` \| `AEO-TASK-0021` \| Planificacion \| Backlog de implementación con tareas, dependencias y criterios \| `REQ-0012` \| Completed \| |
| reference | `REGISTERS/TASKS.md:47` | \| `TASK-0023` \| `AEO-TASK-0023` \| Verificacion \| Ejecutar piloto D2-P0.1 \| `REQ-0012` \| Completed \| |
| reference | `REGISTERS/TASKS.md:48` | \| `TASK-0024` \| `AEO-TASK-0024` \| Creacion \| Corregir auditoria y estados D2-P0.1 \| `REQ-0012`, `REQ-0013` \| Completed \| |
| reference | `REGISTERS/TASKS.md:49` | \| `TASK-0025` \| `AEO-TASK-0025` \| Publicacion \| Decision del propietario sobre merge PR #128 y destino `6c9a87b` \| `REQ-0005`, `REQ-0012` \| Blocked \| |
| reference | `REGISTERS/TASKS.md:50` | \| `TASK-0026` \| `AEO-TASK-0026` \| Cierre \| Cierre tecnico y documentalmente de D2-P0.1 \| `REQ-0005`, `REQ-0012` \| Completed \| |
| reference | `REGISTERS/TASKS.md:52` | \| `TASK-0028` \| `AEO-TASK-0028` \| Creacion \| Autorizar e implementar `se audit ids` \| `REQ-0012` \| Completed \| |
| reference | `REGISTERS/TASKS.md:236` | \| Requisitos \| `REQ-0011`, `REQ-0012` \| |
| reference | `REGISTERS/TASKS.md:426` | \| Requisitos \| `REQ-0012` \| |
| reference | `REGISTERS/TASKS.md:445` | \| Requisitos \| `REQ-0012` \| |
| reference | `REGISTERS/TASKS.md:483` | \| Requisitos \| `REQ-0012` \| |
| reference | `REGISTERS/TASKS.md:504` | \| Requisitos \| `REQ-0012`, `REQ-0013` \| |
| reference | `REGISTERS/TASKS.md:525` | \| Requisitos \| `REQ-0005`, `REQ-0012` \| |
| reference | `REGISTERS/TASKS.md:548` | \| Requisitos \| `REQ-0005`, `REQ-0012` \| |
| reference | `REGISTERS/TASKS.md:592` | \| Requisitos \| `REQ-0012` \| |
| reference | `REGISTERS/TEST-STRATEGY.md:55` | \| `REQ-0012` Primer recorrido P0 \| `AEO-TASK-0020` (SDD-P0), `AEO-TASK-0021` (backlog) \| `AEO-TASK-0022` (pruebas) \| `ADR-1005` \| `ARCHITECTURE/SDD-P0.md`, `REGISTERS/BACKLOG-P0.md` \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:34` | \| `AEO-REQ-0012` Primer recorrido P0 \| `AEO-TASK-0020` (SDD), `AEO-TASK-0021` (backlog), `AEO-TASK-0023` (piloto P0.1), `AEO-TASK-0025` (merge del PR #128 y destino de `6c9a87b`; Blocked), `AEO-TASK-0026` (Completed), `AEO-TASK-0028` (Completed) \| `AEO-TASK-0022` (pruebas), `AEO-TASK-0024` (auditoría reproducible) \| `ADR-1005` (propuesta) \| `ARCHITECTURE/SDD-P0.md`, `REGISTERS/BACKLOG-P0.md`, `REGISTERS/ID-AUDIT.md`, `AEO-EVD-0009`, `AEO-EVD-0010`, `AEO-EVD-0011`, `AEO-EVD-0012`, `AEO-EVD-0013`, commit `ef5f4ae` \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:72` | \| `REQ-0012` \| Criterio 1: `ARCHITECTURE/SDD-P0.md` especifica el recorrido P0 \| Commit `ef5f4ae`; `ARCHITECTURE/SDD-P0.md` \| Diseño D1 cerrado; el requisito sigue `Proposed` hasta aprobación del propietario \| |
| reference | `REGISTERS/TRACEABILITY.md:86` | \| `REQ-0012` \| Aprobación del propietario del SDD-P0 y del piloto D2-P0.1; decisión sobre `6c9a87b` \| `TASK-0025` (Blocked) \| Propietario \| |
| reference | `SESSIONS/AEO-SES-D1-0001.md:40` | \| D1-6 \| Actualización de `REGISTERS/REQUIREMENTS.md`: REQ-0011, REQ-0012, REQ-0013 \| Completado \| |
| reference | `SESSIONS/AEO-SES-D1-0001.md:70` | - `REGISTERS/REQUIREMENTS.md`: REQ-0011, REQ-0012, REQ-0013 |
| reference | `SESSIONS/AEO-SES-D1-0001.md:168` | - `REGISTERS/REQUIREMENTS.md` (`REQ-0011`, `REQ-0012`, `REQ-0013`) |

### `REQ-0013` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/REQUIREMENTS.md:267` | ## AEO-REQ-0013 — Estrategia de pruebas y trazabilidad (D1) |
| field (canónica) | `REGISTERS/REQUIREMENTS.md:271` | \| ID canonico \| `REQ-0013` \| |
| reference | `REGISTERS/TASKS.md:46` | \| `TASK-0022` \| `AEO-TASK-0022` \| Creacion \| Estrategia de pruebas y matriz de trazabilidad \| `REQ-0013` \| Completed \| |
| reference | `REGISTERS/TASKS.md:48` | \| `TASK-0024` \| `AEO-TASK-0024` \| Creacion \| Corregir auditoria y estados D2-P0.1 \| `REQ-0012`, `REQ-0013` \| Completed \| |
| reference | `REGISTERS/TASKS.md:464` | \| Requisitos \| `REQ-0013` \| |
| reference | `REGISTERS/TASKS.md:504` | \| Requisitos \| `REQ-0012`, `REQ-0013` \| |
| reference | `REGISTERS/TEST-STRATEGY.md:12` | \| Requisitos \| `REQ-0013` \| |
| reference | `REGISTERS/TEST-STRATEGY.md:56` | \| `REQ-0013` Estrategia de pruebas \| `AEO-TASK-0022` \| `AEO-TASK-0022` \| `ADR-1002` \| `REGISTERS/TEST-STRATEGY.md` \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:35` | \| `AEO-REQ-0013` Estrategia de pruebas y trazabilidad \| `AEO-TASK-0022`, `AEO-TASK-0024` (auditoría y estados D2) \| `AEO-TASK-0022`, `AEO-TASK-0024` \| `ADR-1002` (propuesta) \| `REGISTERS/TEST-STRATEGY.md`, `REGISTERS/ID-AUDIT.md`, commit `ef5f4ae` \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:73` | \| `REQ-0013` \| Criterio 1: `REGISTERS/TEST-STRATEGY.md` define pruebas escalonadas \| Commit `ef5f4ae`; `REGISTERS/TEST-STRATEGY.md` \| Diseño D1 cerrado; el requisito sigue `Proposed` hasta aprobación del propietario \| |
| reference | `REGISTERS/TRACEABILITY.md:87` | \| `REQ-0013` \| Aprobación del propietario de la estrategia de pruebas y de la matriz \| `TASK-0022` \| Propietario \| |
| reference | `REGISTERS/TRACEABILITY.md:96` | \| `REQ-0011`..`REQ-0013` → aprobacion del propietario \| Pendiente \| Diseno D1 cerrado en `ef5f4ae`; ADRs y requisitos sin aprobacion \| |
| reference | `REGISTERS/TRACEABILITY.md:102` | - D1: `TASK-0010`..`TASK-0022` → `Completed` con commit `ef5f4ae` y documentos D1; `REQ-0011`..`REQ-0013` quedan a la espera de aprobacion del propietario. |
| reference | `SESSIONS/AEO-SES-D1-0001.md:40` | \| D1-6 \| Actualización de `REGISTERS/REQUIREMENTS.md`: REQ-0011, REQ-0012, REQ-0013 \| Completado \| |
| reference | `SESSIONS/AEO-SES-D1-0001.md:70` | - `REGISTERS/REQUIREMENTS.md`: REQ-0011, REQ-0012, REQ-0013 |
| reference | `SESSIONS/AEO-SES-D1-0001.md:168` | - `REGISTERS/REQUIREMENTS.md` (`REQ-0011`, `REQ-0012`, `REQ-0013`) |

### `RES-0001` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `RESEARCH/INDEX.md:24` | \| `AEO-RES-0001` \| Los 17 hallazgos de memoria son reales y cuales impactan AEO \| `AEO-EVD-0004` \| Proposed \| |
| reference | `GOVERNANCE/MEMORY_PROTOCOL.md:57` | \| Investigacion \| `aeo-research-AEO-RES-0001` \| |

### `RES-0002` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `RESEARCH/INDEX.md:25` | \| `AEO-RES-0002` \| La recuperacion lexica y el reranker bastan para continuidad \| `AEO-EVD-0004` \| Proposed \| |

### `RES-0003` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `RESEARCH/INDEX.md:26` | \| `AEO-RES-0003` \| Que capacidades de trazabilidad y gates existen realmente \| Codigo y pruebas \| Proposed \| |

### `RES-0004` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `RESEARCH/INDEX.md:27` | \| `AEO-RES-0004` \| Que perfiles de capacidad de agentes existen y como se aplican \| `AGENTS/`, `CORE/` \| Proposed \| |

### `RES-0005` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| table (canónica) | `RESEARCH/INDEX.md:28` | \| `AEO-RES-0005` \| Que adaptadores de harness/proveedor existen y sus limites \| `INTEGRATIONS/`, `DOCS/reference/adapters.md` \| Proposed \| |

### `RSK-0001` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/RISKS.md:40` | ## AEO-RSK-0001 — Deriva Markdown vs JSON |
| index | `REGISTERS/RISKS.md:21` | \| `AEO-RSK-0001` \| Deriva entre registros Markdown y futuros JSON \| Medium \| High \| High \| Open \| |
| reference | `DECISIONS/ADR-1001-documentation-continuity-foundation.md:136` | - Riesgos: `AEO-RSK-0001`..`AEO-RSK-0007`. |
| reference | `GOVERNANCE/MEMORY_PROTOCOL.md:56` | \| Riesgo \| `aeo-risk-AEO-RSK-0001` \| |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:130` | \| `AEO-RSK-0001` Deriva Markdown vs JSON futuro \| High \| Regla de promocion + ADR nuevo; no duplicar \| |
| reference | `SESSIONS/AEO-SES-0001.md:99` | - Deriva Markdown vs JSON futuro (`AEO-RSK-0001`). |
| reference | `SESSIONS/AEO-SES-D1-0001-CONTINUITY.md:98` | \| D1-RSK-0001 \| Sobreingeniería: construir todas las capacidades horizontalmente \| Construir verticalmente (P0 primero) \| |
| reference | `SESSIONS/AEO-SES-D1-0001.md:130` | \| D1-RSK-0001 \| Sobreingeniería: construir todas las capacidades horizontalmente \| Medium \| High \| Construir verticalmente (P0 primero) \| |
| reference | `STATUS.md:102` | \| `AEO-RSK-0001` Deriva Markdown vs JSON futuro \| High \| Open \| |

### `RSK-0002` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/RISKS.md:50` | ## AEO-RSK-0002 — Memoria no versionada y limitada |
| index | `REGISTERS/RISKS.md:22` | \| `AEO-RSK-0002` \| Memoria no versionada con limitaciones conocidas \| High \| High \| High \| Open \| |
| reference | `ARCHITECTURE/MEMORY.md:70` | - El MCP de memoria no resuelve correctamente la ruta de proyecto AEO bajo `DOCS/initiatives/`; es una manifestación de `AEO-RSK-0002` (memoria no versionada y limitada). |
| reference | `ARCHITECTURE/MEMORY.md:71` | - Los comandos de memoria pueden inicializar el store global aunque la operación sea de lectura; también es una manifestación de `AEO-RSK-0002`. |
| reference | `DECISIONS/ADR-1003-memory-model-subordinated.md:53` | - `AEO-RSK-0002`: Memoria no versionada y limitada — mitigada por usar documentos versionados. |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:131` | \| `AEO-RSK-0002` Memoria no versionada y limitada \| High \| Memoria solo como recuperacion; revalidar en D0 \| |
| reference | `SESSIONS/AEO-SES-0001.md:100` | - Memoria no versionada (`AEO-RSK-0002`). |
| reference | `SESSIONS/AEO-SES-D1-0001-CONTINUITY.md:99` | \| D1-RSK-0002 \| Duplicación de capacidades existentes \| Reutilizar mecanismos existentes \| |
| reference | `SESSIONS/AEO-SES-D1-0001.md:131` | \| D1-RSK-0002 \| Duplicación de capacidades existentes de SYSTEM-ENGINEERING \| Medium \| High \| Reutilizar mecanismos existentes \| |
| reference | `STATUS.md:103` | \| `AEO-RSK-0002` Memoria no versionada y limitada \| High \| Open \| |

### `RSK-0003` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/RISKS.md:60` | ## AEO-RSK-0003 — Inconsistencia de `DOCS/README.md` |
| index | `REGISTERS/RISKS.md:23` | \| `AEO-RSK-0003` \| Inconsistencia de `DOCS/README.md` \| High \| Low \| Medium \| Open \| |
| reference | `DECISIONS/ADR-1001-documentation-continuity-foundation.md:66` | 9. **Sin modificar `DOCS/README.md`:** la inconsistencia se registra como deuda (`AEO-RSK-0003`, `TASK-0008`). |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:132` | \| `AEO-RSK-0003` Inconsistencia de `DOCS/README.md` \| Medium \| `TASK-0008` con autorizacion separada \| |
| reference | `SESSIONS/AEO-SES-0001.md:101` | - Inconsistencia de `DOCS/README.md` (`AEO-RSK-0003`). |
| reference | `SESSIONS/AEO-SES-D1-0001-CONTINUITY.md:100` | \| D1-RSK-0003 \| Auto-aprobación de decisiones arquitectónicas \| Propietario aprueba todas las ADR \| |
| reference | `SESSIONS/AEO-SES-D1-0001.md:132` | \| D1-RSK-0003 \| Auto-aprobación de decisiones arquitectónicas \| Medium \| High \| Propietario aprueba todas las ADR \| |
| reference | `STATUS.md:104` | \| `AEO-RSK-0003` Inconsistencia de `DOCS/README.md` \| Medium \| Open \| |

### `RSK-0004` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/RISKS.md:70` | ## AEO-RSK-0004 — Floor de version desactualizado |
| index | `REGISTERS/RISKS.md:24` | \| `AEO-RSK-0004` \| Floor de version desactualizado al subir `VERSION` \| Medium \| Medium \| Medium \| Open \| |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:133` | \| `AEO-RSK-0004` Floor de version desactualizado \| Medium \| Checklist de release \| |
| reference | `SESSIONS/AEO-SES-0001.md:102` | - Floor de version (`AEO-RSK-0004`). |
| reference | `SESSIONS/AEO-SES-D1-0001-CONTINUITY.md:101` | \| D1-RSK-0004 \| Dependencia excesiva de un único proveedor/modelo \| Independencia de proveedor y modelo \| |
| reference | `SESSIONS/AEO-SES-D1-0001.md:133` | \| D1-RSK-0004 \| Dependencia excesiva de un único proveedor/modelo \| Medium \| High \| Independencia de proveedor y modelo \| |
| reference | `STATUS.md:105` | \| `AEO-RSK-0004` Floor de version desactualizado \| Medium \| Open \| |

### `RSK-0005` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/RISKS.md:80` | ## AEO-RSK-0005 — Auto-aprobacion accidental de estados |
| index | `REGISTERS/RISKS.md:25` | \| `AEO-RSK-0005` \| Auto-aprobacion accidental de estados \| Medium \| High \| High \| Open \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:98` | \| Auto-revisión y separación simulada \| C5, C9 \| `AEO-RSK-0005`; `AEO-RSK-D1-0003` \| `SESSIONS/AEO-SES-D2-0001.md:156,175,190`; `ARCHITECTURE/TO_BE.md:172`; `REGISTERS/RISKS.md:79-87,194-202` \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:107` | - `AEO-RSK-0005` — auto-aprobación accidental de estados (`REGISTERS/RISKS.md:25,79-87`). Se materializa en la auto-revisión del piloto y en la etiqueta `VERIFIED` de P0.1-12. La corrección D2 lo reconoce como materializado (`REGISTERS/RISKS.md:238`) y sigue `Open`. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:191` | - `REGISTERS/RISKS.md:25,79-87` — `AEO-RSK-0005`. |
| reference | `REGISTERS/RISKS.md:239` | \| `AEO-RSK-0005` — Auto-aprobación accidental de estados \| La revisión independiente del piloto D2 fue simulada por el mismo agente que ejecutó. \| `AEO-EVD-0009` \| Open \| |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:134` | \| `AEO-RSK-0005` Auto-aprobacion accidental \| High \| Crear en `Proposed`; aprobar con humano \| |
| reference | `SESSIONS/AEO-SES-0001.md:103` | - Auto-aprobacion (`AEO-RSK-0005`). |
| reference | `SESSIONS/AEO-SES-D1-0001-CONTINUITY.md:102` | \| D1-RSK-0005 \| Memoria auxiliar como fuente de verdad \| Memoria solo como recuperación \| |
| reference | `SESSIONS/AEO-SES-D1-0001.md:134` | \| D1-RSK-0005 \| Memoria auxiliar como fuente de verdad \| Medium \| High \| Memoria solo como recuperación \| |
| reference | `STATUS.md:106` | \| `AEO-RSK-0005` Auto-aprobacion accidental \| High \| Open — materializado en D2: revision del mismo agente \| |

### `RSK-0006` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/RISKS.md:90` | ## AEO-RSK-0006 — Scope creep o implementacion no autorizada |
| index | `REGISTERS/RISKS.md:26` | \| `AEO-RSK-0006` \| Scope creep o implementacion no autorizada \| Medium \| High \| High \| Open \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:97` | \| Diseño presentado como capacidad \| C1-C9 \| `AEO-RSK-0006` \| `ARCHITECTURE/TO_BE.md:9`; `ARCHITECTURE/SDD-P0.md:10`; `ARCHITECTURE/COMPONENTS.md:5`; `SESSIONS/AEO-SES-D2-0001.md:229-233` \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:99` | \| Commit no autorizado e incumplimiento de P0.1-12 \| C9 \| `AEO-RSK-0006`; `AEO-RSK-D2-0001` \| `SESSIONS/AEO-SES-D2-0001.md:52,194`; `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:25,124,133`; commit `6c9a87b` no autorizado retroactivamente; incluido en la rama publicada y en el PR #128, sin merge. `REGISTERS/RISKS.md:38,248-258` registra `AEO-RSK-D2-0001` (D2 sin cierre formal, decisión del propietario pendiente, `TASK-0025` bloqueada), independiente de `AEO-RSK-0007` (Closed solo en alcance PRE-D0). \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:108` | - `AEO-RSK-0006` — scope creep o implementación no autorizada (`REGISTERS/RISKS.md:26,89-97`). Se materializa en el commit `6c9a87b` y en presentar diseño como capacidad. La corrección lo registra (`REGISTERS/RISKS.md:237`) y sigue `Open`. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:192` | - `REGISTERS/RISKS.md:26,89-97` — `AEO-RSK-0006`. |
| reference | `REGISTERS/RISKS.md:238` | \| `AEO-RSK-0006` — Scope creep o implementación no autorizada \| El commit `6c9a87b` se creó sin autorización; se publicó solo como parte del PR #128, sin aprobación retroactiva ni merge. \| `AEO-EVD-0009`, `AEO-EVD-0013` \| Open \| |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:135` | \| `AEO-RSK-0006` Scope creep \| High \| `SCOPE.md`, puertas y revision del propietario \| |
| reference | `SESSIONS/AEO-SES-0001.md:104` | - Scope creep (`AEO-RSK-0006`). |
| reference | `STATUS.md:107` | \| `AEO-RSK-0006` Scope creep / implementacion no autorizada \| High \| Open — materializado: commit `6c9a87b` no autorizado \| |

### `RSK-0007` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/RISKS.md:100` | ## AEO-RSK-0007 — Sesion no cerrada formalmente |
| index | `REGISTERS/RISKS.md:27` | \| `AEO-RSK-0007` \| Sesion no cerrada formalmente por falta de memoria \| Medium \| Medium \| Medium \| Closed \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:76` | \| C9 — Gobernanza \| `ARCHITECTURE/TO_BE.md:126-134` \| `BLOCKED` \| Matriz de permisos en diseño (`ARCHITECTURE/TO_BE.md:202-219`, `GOVERNANCE/APPROVALS.md:27-46`). Commit `6c9a87b` existe sin autorización retroactiva; fue incluido en la rama publicada y en el PR #128, sin merge; `P0.1-12` `INCUMPLIDO` (`SESSIONS/AEO-SES-D2-0001.md:52,194`; continuidad `:25,124,133`). Decisión del propietario pendiente; `D2` sin cierre formal. `AEO-EVD-0013` verifica la publicación del PR #128 (7 commits, CI 3/3 PASS, 0 reviews); la aprobación del propietario sobre `6c9a87b` y el merge siguen `BLOCKED`. Riesgo `AEO-RSK-D2-0001` (`REGISTERS/RISKS.md:38,248-258`), independiente de `AEO-RSK-0007` (Closed solo en alcance PRE-D0). \| Decisión del propietario sobre el destino de `6c9a87b` (mantener, revertir o anotar) y el merge del PR #128, cierre formal de D2, evidencia de separación recomendación-autorización y de aplicación de permisos, y trazabilidad de la decisión. Sin eso no puede elevarse. \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:99` | \| Commit no autorizado e incumplimiento de P0.1-12 \| C9 \| `AEO-RSK-0006`; `AEO-RSK-D2-0001` \| `SESSIONS/AEO-SES-D2-0001.md:52,194`; `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:25,124,133`; commit `6c9a87b` no autorizado retroactivamente; incluido en la rama publicada y en el PR #128, sin merge. `REGISTERS/RISKS.md:38,248-258` registra `AEO-RSK-D2-0001` (D2 sin cierre formal, decisión del propietario pendiente, `TASK-0025` bloqueada), independiente de `AEO-RSK-0007` (Closed solo en alcance PRE-D0). \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:110` | - `AEO-RSK-D2-0001` — D2 sin cierre formal y commit `6c9a87b` pendiente de decisión (`REGISTERS/RISKS.md:38,248-258`). Independiente de `AEO-RSK-0007` (Closed solo en alcance PRE-D0; no se reabre). Sigue `Open`; `TASK-0025` bloqueada. La corrección no está cerrada (`FORMAL_CLOSURE=BLOCKED`). |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:194` | - `REGISTERS/RISKS.md:38,248-258` — `AEO-RSK-D2-0001`: D2 sin cierre formal y commit `6c9a87b` pendiente de decisión; independiente de `AEO-RSK-0007` (Closed solo en PRE-D0). |
| reference | `DECISIONS/ADR-1001-documentation-continuity-foundation.md:136` | - Riesgos: `AEO-RSK-0001`..`AEO-RSK-0007`. |
| reference | `REGISTERS/RISKS.md:244` | **Ruta de resolución:** decisión del propietario sobre el destino del commit no autorizado y sobre el merge del PR #128; revisión independiente real. Ninguno de estos riesgos se cierra sin evidencia o decisión; D2 no se declara cerrada. El estado de este riesgo es independiente de `AEO-RSK-0007` (Closed solo en alcance PRE-D0). |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:136` | \| `AEO-RSK-0007` Sesion no cerrada formalmente \| Medium \| Este paquete y `STATUS.md` son la fuente de verdad; cerrado con `AEO-EVD-0007` sin memoria \| Closed \| |
| reference | `SESSIONS/AEO-SES-0001.md:105` | - Sesion no cerrada formalmente (`AEO-RSK-0007`) — cerrado con `AEO-EVD-0007`. |
| reference | `STATUS.md:108` | \| `AEO-RSK-0007` Sesion no cerrada formalmente \| Medium \| Cerrado en PRE-D0 (cierre del parche documental 2026-12-10). El aspecto D2 se traslada a `AEO-RSK-D2-0001`. \| |

### `RSK-0008` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/RISKS.md:111` | ## AEO-RSK-0008 — Hallazgos de memoria no reproducibles |
| index | `REGISTERS/RISKS.md:28` | \| AEO-RSK-0008 \| Hallazgos de memoria no reproducibles \| Medium \| High \| High \| Open \| |

### `RSK-0009` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/RISKS.md:123` | ## AEO-RSK-0009 — Efectos secundarios no intencionados al ejecutar pruebas |
| index | `REGISTERS/RISKS.md:29` | \| AEO-RSK-0009 \| Efectos secundarios no intencionados al ejecutar pruebas \| Low \| Medium \| Medium \| Open \| |

### `RSK-0010` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/RISKS.md:135` | ## AEO-RSK-0010 — Confundir REPORTED con VERIFIED |
| index | `REGISTERS/RISKS.md:30` | \| AEO-RSK-0010 \| Confundir REPORTED con VERIFIED \| Medium \| High \| High \| Open \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:100` | \| `REPORTED` elevado a `VERIFIED` y afirmación de 280 huérfanas \| C5, C7 \| `AEO-RSK-0010` \| `SESSIONS/AEO-SES-D2-0001.md:22,26,218`; `REGISTERS/ID-AUDIT.md:34,37,66`; `REGISTERS/EVIDENCE.md:366-368` \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:101` | \| Evidencia con etiqueta más amplia que su contenido \| C3, C5, C6, C9 \| `AEO-RSK-0010` \| `SESSIONS/AEO-SES-D2-0001.md:105,231` y `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:84` etiquetan `AEO-EVD-0009` como delegación/revisión, pero su detalle solo acredita auditoría de IDs (`REGISTERS/EVIDENCE.md:340-378`); `AEO-EVD-0010` (`REGISTERS/EVIDENCE.md:383-416`) cubre delegación y revisión real, con revisión final `CORRECTION_REVIEW=PASS` tras resolver N1-N4. La etiqueta `PARTIAL` del registro refleja el estado previo, no un fallo de la revisión local. \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:102` | \| Plan afirmado sin artefacto y criterios no trazables \| C2 \| `AEO-RSK-0010` \| `SESSIONS/AEO-SES-D2-0001.md:27,69,185`; `ARCHITECTURE/SDD-P0.md:99-108` \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:103` | \| Métricas escasas y no reproducibles hasta el auditor actual \| C7 \| `AEO-RSK-0010` \| `SESSIONS/AEO-SES-D2-0001.md:141-152`; `REGISTERS/ID-AUDIT.md:51-67` \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:109` | - `AEO-RSK-0010` — confundir `REPORTED` con `VERIFIED` (`REGISTERS/RISKS.md:30,134-142`). Se materializa en la contradicción de las 280 huérfanas y en la etiqueta de `AEO-EVD-0009`. La corrección lo registra (`REGISTERS/RISKS.md:236`) y sigue `Open`. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:193` | - `REGISTERS/RISKS.md:30,134-142` — `AEO-RSK-0010`. |
| reference | `REGISTERS/RISKS.md:237` | \| `AEO-RSK-0010` — Confundir REPORTED con VERIFIED \| El informe D2 original presentó como `VERIFIED` una afirmación no reproducible ("280 IDs huérfanas"); la auditoría reproducible demuestra 0 IDs sin definición. \| `AEO-EVD-0009` \| Open \| |

### `RSK-0011` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/RISKS.md:147` | ## AEO-RSK-0011 — Ampliación de alcance implícita durante el diagnóstico |
| index | `REGISTERS/RISKS.md:31` | \| AEO-RSK-0011 \| Ampliación de alcance implícita durante el diagnóstico \| Medium \| High \| High \| Open \| |

### `RSK-0012` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/RISKS.md:159` | ## AEO-RSK-0012 — D0 se prolonga sin criterio de salida claro |
| index | `REGISTERS/RISKS.md:32` | \| AEO-RSK-0012 \| D0 se prolonga sin criterio de salida claro \| Medium \| Medium \| Medium \| Open \| |

### `RSK-D1-0001` — DEFINED

Notas: alias D1-RSK-0001 en SESSIONS/AEO-SES-D1-0001-CONTINUITY.md:98; alias D1-RSK-0001 en SESSIONS/AEO-SES-D1-0001.md:130; variante/alias: D1-RSK-0001

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/RISKS.md:171` | ## AEO-RSK-D1-0001 — Sobreingeniería: construir todas las capacidades horizontalmente |
| index | `REGISTERS/RISKS.md:33` | \| AEO-RSK-D1-0001 \| Sobreingeniería: construir todas las capacidades horizontalmente \| Medium \| High \| High \| Open \| |
| reference | `SESSIONS/AEO-SES-D1-0001-CONTINUITY.md:41` | \| `RISKS.md` actualizado: AEO-RSK-D1-0001 a 0005 \| D1-8 \| DESIGN-ONLY \| |
| reference | `SESSIONS/AEO-SES-D1-0001.md:42` | \| D1-8 \| Actualización de `REGISTERS/RISKS.md`: AEO-RSK-D1-0001 a D1-0005 \| Completado \| |
| reference | `SESSIONS/AEO-SES-D1-0001.md:72` | - `REGISTERS/RISKS.md`: AEO-RSK-D1-0001 a D1-0005 |
| reference | `SESSIONS/AEO-SES-D1-0001.md:171` | - `REGISTERS/RISKS.md` (`AEO-RSK-D1-0001` a `D1-0005`) |

### `RSK-D1-0002` — DEFINED

Notas: alias D1-RSK-0002 en SESSIONS/AEO-SES-D1-0001-CONTINUITY.md:99; alias D1-RSK-0002 en SESSIONS/AEO-SES-D1-0001.md:131; variante/alias: D1-RSK-0002

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/RISKS.md:183` | ## AEO-RSK-D1-0002 — Duplicación de capacidades existentes de SYSTEM-ENGINEERING |
| index | `REGISTERS/RISKS.md:34` | \| AEO-RSK-D1-0002 \| Duplicación de capacidades existentes de SYSTEM-ENGINEERING \| Medium \| High \| High \| Open \| |

### `RSK-D1-0003` — DEFINED

Notas: alias D1-RSK-0003 en SESSIONS/AEO-SES-D1-0001-CONTINUITY.md:100; alias D1-RSK-0003 en SESSIONS/AEO-SES-D1-0001.md:132; variante/alias: D1-RSK-0003

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/RISKS.md:195` | ## AEO-RSK-D1-0003 — Auto-aprobación de decisiones arquitectónicas |
| index | `REGISTERS/RISKS.md:35` | \| AEO-RSK-D1-0003 \| Auto-aprobación de decisiones arquitectónicas \| Medium \| High \| High \| Open \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:98` | \| Auto-revisión y separación simulada \| C5, C9 \| `AEO-RSK-0005`; `AEO-RSK-D1-0003` \| `SESSIONS/AEO-SES-D2-0001.md:156,175,190`; `ARCHITECTURE/TO_BE.md:172`; `REGISTERS/RISKS.md:79-87,194-202` \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:195` | - `REGISTERS/RISKS.md:194-202` — `AEO-RSK-D1-0003`. |

### `RSK-D1-0004` — DEFINED

Notas: alias D1-RSK-0004 en SESSIONS/AEO-SES-D1-0001-CONTINUITY.md:101; alias D1-RSK-0004 en SESSIONS/AEO-SES-D1-0001.md:133; variante/alias: D1-RSK-0004

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/RISKS.md:207` | ## AEO-RSK-D1-0004 — Dependencia excesiva de un único proveedor/modelo |
| index | `REGISTERS/RISKS.md:36` | \| AEO-RSK-D1-0004 \| Dependencia excesiva de un único proveedor/modelo \| Medium \| High \| High \| Open \| |

### `RSK-D1-0005` — DEFINED

Notas: alias D1-RSK-0005 en SESSIONS/AEO-SES-D1-0001-CONTINUITY.md:102; alias D1-RSK-0005 en SESSIONS/AEO-SES-D1-0001.md:134; variante/alias: D1-RSK-0005

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/RISKS.md:219` | ## AEO-RSK-D1-0005 — Memoria auxiliar como fuente de verdad |
| index | `REGISTERS/RISKS.md:37` | \| AEO-RSK-D1-0005 \| Memoria auxiliar como fuente de verdad \| Medium \| High \| High \| Open \| |
| reference | `DECISIONS/ADR-1003-memory-model-subordinated.md:54` | - `AEO-RSK-D1-0005`: Memoria auxiliar como fuente de verdad — mitigada por este ADR. |

### `RSK-D2-0001` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/RISKS.md:248` | ## AEO-RSK-D2-0001 — D2 sin cierre formal y decisión pendiente sobre 6c9a87b y PR #128 |
| field (canónica) | `REGISTERS/RISKS.md:252` | \| ID canonico \| `AEO-RSK-D2-0001` \| |
| index | `REGISTERS/RISKS.md:38` | \| `AEO-RSK-D2-0001` \| D2 sin cierre formal y commit `6c9a87b` pendiente de decisión \| Medium \| High \| High \| Open \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:76` | \| C9 — Gobernanza \| `ARCHITECTURE/TO_BE.md:126-134` \| `BLOCKED` \| Matriz de permisos en diseño (`ARCHITECTURE/TO_BE.md:202-219`, `GOVERNANCE/APPROVALS.md:27-46`). Commit `6c9a87b` existe sin autorización retroactiva; fue incluido en la rama publicada y en el PR #128, sin merge; `P0.1-12` `INCUMPLIDO` (`SESSIONS/AEO-SES-D2-0001.md:52,194`; continuidad `:25,124,133`). Decisión del propietario pendiente; `D2` sin cierre formal. `AEO-EVD-0013` verifica la publicación del PR #128 (7 commits, CI 3/3 PASS, 0 reviews); la aprobación del propietario sobre `6c9a87b` y el merge siguen `BLOCKED`. Riesgo `AEO-RSK-D2-0001` (`REGISTERS/RISKS.md:38,248-258`), independiente de `AEO-RSK-0007` (Closed solo en alcance PRE-D0). \| Decisión del propietario sobre el destino de `6c9a87b` (mantener, revertir o anotar) y el merge del PR #128, cierre formal de D2, evidencia de separación recomendación-autorización y de aplicación de permisos, y trazabilidad de la decisión. Sin eso no puede elevarse. \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:99` | \| Commit no autorizado e incumplimiento de P0.1-12 \| C9 \| `AEO-RSK-0006`; `AEO-RSK-D2-0001` \| `SESSIONS/AEO-SES-D2-0001.md:52,194`; `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:25,124,133`; commit `6c9a87b` no autorizado retroactivamente; incluido en la rama publicada y en el PR #128, sin merge. `REGISTERS/RISKS.md:38,248-258` registra `AEO-RSK-D2-0001` (D2 sin cierre formal, decisión del propietario pendiente, `TASK-0025` bloqueada), independiente de `AEO-RSK-0007` (Closed solo en alcance PRE-D0). \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:99` | \| Commit no autorizado e incumplimiento de P0.1-12 \| C9 \| `AEO-RSK-0006`; `AEO-RSK-D2-0001` \| `SESSIONS/AEO-SES-D2-0001.md:52,194`; `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:25,124,133`; commit `6c9a87b` no autorizado retroactivamente; incluido en la rama publicada y en el PR #128, sin merge. `REGISTERS/RISKS.md:38,248-258` registra `AEO-RSK-D2-0001` (D2 sin cierre formal, decisión del propietario pendiente, `TASK-0025` bloqueada), independiente de `AEO-RSK-0007` (Closed solo en alcance PRE-D0). \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:110` | - `AEO-RSK-D2-0001` — D2 sin cierre formal y commit `6c9a87b` pendiente de decisión (`REGISTERS/RISKS.md:38,248-258`). Independiente de `AEO-RSK-0007` (Closed solo en alcance PRE-D0; no se reabre). Sigue `Open`; `TASK-0025` bloqueada. La corrección no está cerrada (`FORMAL_CLOSURE=BLOCKED`). |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:130` | 1. Que el propietario resuelva el estado de `6c9a87b` y del piloto P0.1 (autorizar, revertir o anotar). Sin esa decisión, C9 permanece `BLOCKED` y `AEO-RSK-D2-0001` sigue `Open`. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:194` | - `REGISTERS/RISKS.md:38,248-258` — `AEO-RSK-D2-0001`: D2 sin cierre formal y commit `6c9a87b` pendiente de decisión; independiente de `AEO-RSK-0007` (Closed solo en PRE-D0). |
| reference | `REGISTERS/EVIDENCE.md:432` | **Relaciones:** `AEO-EVD-0009`, `TASK-0024`, `TASK-0025`, `AEO-RSK-D2-0001`. |
| reference | `REGISTERS/EVIDENCE.md:465` | \| N \| Gobernanza/continuidad: `6c9a87b` no autorizado/no publicado/P0.1-12 INCUMPLIDO; `34a90b0` corrección local autorizada que NO lo aprueba; commit de cierre actual pendiente (hash en informe final). Mecanismo sesión+CONTINUITY+INDEX+commits; sin memoria; `TASK-0025` Blocked, `RSK-D2-0001` Open, `FORMAL_CLOSURE` BLOCKED. Cierre técnico local no es cierre formal. \| `STATUS.md`, `REGISTERS/RISKS.md`, `SESSIONS/` \| VERIFIED \| Distinción técnica vs formal \| |
| reference | `REGISTERS/EVIDENCE.md:471` | - El cierre técnico/documental (`TASK-0026` Completed) no es cierre formal de D2. `TASK-0025` sigue `Blocked`, `RSK-D2-0001` sigue `Open`, `FORMAL_CLOSURE` sigue `BLOCKED` a la espera de la decisión del propietario sobre `6c9a87b`. |
| reference | `REGISTERS/EVIDENCE.md:475` | **Relaciones:** `AEO-EVD-0009`, `AEO-EVD-0010`, `TASK-0025`, `TASK-0026`, `TASK-0027`, `TASK-0028`, `REQ-0005`, `REQ-0012`, `AEO-RSK-D2-0001`. |
| reference | `REGISTERS/EVIDENCE.md:518` | - El cierre técnico de la implementación (`TASK-0028` Completed) no es cierre formal de D2. `TASK-0025` sigue `Blocked`, `RSK-D2-0001` sigue `Open`, `FORMAL_CLOSURE` sigue `BLOCKED` a la espera de la decisión del propietario sobre `6c9a87b`. |
| reference | `REGISTERS/EVIDENCE.md:523` | **Relaciones:** `AEO-EVD-0009`, `AEO-EVD-0010`, `AEO-EVD-0011`, `AEO-EVD-0013`, `TASK-0025`, `TASK-0027`, `TASK-0028`, `REQ-0012`, `AEO-RSK-D2-0001`, `SESSIONS/AEO-SES-D2-0002`. |
| reference | `REGISTERS/EVIDENCE.md:552` | **Relaciones:** `AEO-EVD-0009`, `AEO-EVD-0011`, `AEO-EVD-0012`, `TASK-0025`, `TASK-0026`, `TASK-0028`, `REQ-0005`, `REQ-0012`, `AEO-RSK-D2-0001`, `SESSIONS/AEO-SES-D2-0002`, PR #128. |
| reference | `REGISTERS/RISKS.md:240` | \| `AEO-RSK-D2-0001` — D2 sin cierre formal y decisión pendiente sobre `6c9a87b` y PR #128 \| D2 permanece sin cierre formal; el commit `6c9a87b` sigue sin aprobación retroactiva; el PR #128 está abierto con merge pendiente; `TASK-0025` bloqueada. \| `AEO-EVD-0009`, `AEO-EVD-0010`, `AEO-EVD-0013` \| Open \| |
| reference | `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:59` | \| RSK-D2-0001 \| Abierto \| Open \| |
| reference | `SESSIONS/AEO-SES-D2-0001.md:86` | - TASK-0026 Completed (continuidad versionada). TASK-0025 Blocked. RSK-D2-0001 Open. |
| reference | `STATUS.md:108` | \| `AEO-RSK-0007` Sesion no cerrada formalmente \| Medium \| Cerrado en PRE-D0 (cierre del parche documental 2026-12-10). El aspecto D2 se traslada a `AEO-RSK-D2-0001`. \| |
| reference | `STATUS.md:109` | \| `AEO-RSK-D2-0001` D2 sin cierre formal y decisión pendiente sobre `6c9a87b` y PR #128 \| Medium \| Open - `6c9a87b` no autorizado retroactivamente; PR #128 abierto; merge pendiente; D2 no cerrada formalmente; `TASK-0025` bloqueada \| |

### `SES-0001` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `SESSIONS/AEO-SES-0001.md:1` | # AEO-SES-0001 — Creacion y validacion del sistema documental |
| index | `SESSIONS/INDEX.md:20` | \| `AEO-SES-0001` \| 2026-12-10 \| PRE-D0 \| Creacion y validacion del sistema documental \| Cerrada \| `AEO-EVD-0001`, `AEO-EVD-0002`, `AEO-EVD-0003`, `AEO-EVD-0006`, `AEO-EVD-0007` \| |
| reference | `GOVERNANCE/APPROVALS.md:105` | En PRE-D0, la aprobacion de Puerta B consta en la conversacion con el propietario y se registra en `ADR-1001` y `SESSIONS/AEO-SES-0001.md`. |
| reference | `GOVERNANCE/MEMORY_PROTOCOL.md:53` | \| Sesion \| `aeo-session-AEO-SES-0001` (unica por sesion) \| |
| reference | `README.md:54` | \| `SESSIONS/AEO-SES-0001-CONTINUITY.md` (SESSIONS/AEO-SES-0001-CONTINUITY.md) \| Paquete de continuidad vigente de PRE-D0 \| |
| reference | `README.md:54` | \| `SESSIONS/AEO-SES-0001-CONTINUITY.md` (SESSIONS/AEO-SES-0001-CONTINUITY.md) \| Paquete de continuidad vigente de PRE-D0 \| |
| reference | `REGISTERS/EVIDENCE.md:209` | 2. Inventario de 36 archivos: los 35 previos mas `SESSIONS/AEO-SES-0001-CONTINUITY.md`. |
| reference | `REGISTERS/EVIDENCE.md:289` | - La validacion del patch de cierre se registra en `STATUS.md` y `SESSIONS/AEO-SES-0001.md`; no forma parte de esta evidencia. |
| reference | `REGISTERS/EVIDENCE.md:328` | - Esta escritura de memoria **no constituye evidencia de cierre de sesion** ni **sustituye los documentos versionados**. El cierre formal de `AEO-SES-0001` requiere que el parche de cierre se versione en un commit autorizado. |
| reference | `REGISTERS/TASKS.md:128` | **Criterios de finalizacion:** `SESSIONS/AEO-SES-0001.md` creada; `SESSIONS/INDEX.md` la referencia; paquete de continuidad completo; estado "preparada para revision". |
| reference | `REGISTERS/TRACEABILITY.md:100` | - 2026-12-10: `REQ-0002` → cierre formal (sesion cerrada sin memoria; `AEO-SES-0001` y `AEO-EVD-0007`); `TASK-0009` → evidencia (`AEO-EVD-0007`). |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:1` | # Paquete de continuidad — PRE-D0 / AEO-SES-0001 |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:6` | \| Sesion de origen \| `AEO-SES-0001` \| |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:69` | - `SESSIONS/`: `INDEX.md`, `AEO-SES-0001.md`, `AEO-SES-0001-CONTINUITY.md` (este documento). |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:69` | - `SESSIONS/`: `INDEX.md`, `AEO-SES-0001.md`, `AEO-SES-0001-CONTINUITY.md` (este documento). |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:152` | - Declarar cierre de `AEO-SES-0001` de nuevo (ya esta cerrado con `AEO-EVD-0007`). |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:167` | 3. Leer en orden: `README.md`, `STATUS.md`, `SESSIONS/AEO-SES-0001.md`, este paquete, `REGISTERS/TRACEABILITY.md` y `REGISTERS/EVIDENCE.md`. |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:181` | - `SESSIONS/AEO-SES-0001.md` |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:182` | - `SESSIONS/AEO-SES-0001-CONTINUITY.md` |
| reference | `SESSIONS/AEO-SES-0001.md:5` | \| ID \| `AEO-SES-0001` \| |
| reference | `SESSIONS/AEO-SES-0001.md:51` | **Creados:** 35 archivos iniciales bajo `DOCS/initiatives/AEO/` (ver inventario en `AEO-EVD-0003`) y, en el saneamiento, `SESSIONS/AEO-SES-0001-CONTINUITY.md` (36 archivos en total). |
| reference | `SESSIONS/AEO-SES-0001.md:128` | **D0** con autorizacion separada. No se inicia D0 ni se escribe memoria. El paquete de continuidad es `AEO-SES-0001-CONTINUITY.md` (AEO-SES-0001-CONTINUITY.md), conservado como historico. |
| reference | `SESSIONS/AEO-SES-0001.md:128` | **D0** con autorizacion separada. No se inicia D0 ni se escribe memoria. El paquete de continuidad es `AEO-SES-0001-CONTINUITY.md` (AEO-SES-0001-CONTINUITY.md), conservado como historico. |
| reference | `SESSIONS/AEO-SES-0001.md:136` | 5. Leer `SESSIONS/AEO-SES-0001-CONTINUITY.md`. |
| reference | `SESSIONS/AEO-SES-0001.md:155` | - `SESSIONS/AEO-SES-0001-CONTINUITY.md` |
| reference | `SESSIONS/AEO-SES-D0-0001.md:10` | \| Sesión anterior \| `AEO-SES-0001` (PRE-D0, cerrada) \| |

### `SES-D0-0001` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `SESSIONS/AEO-SES-D0-0001.md:1` | # AEO-SES-D0-0001 — Diagnóstico AS-IS de AEO |
| index | `SESSIONS/INDEX.md:21` | \| `AEO-SES-D0-0001` \| 2026-12-10 \| D0 \| Diagnostico AS-IS de AEO \| Cerrada (diagnostico completado) \| `AEO-EVD-0002`, `AEO-EVD-0004` \| |
| reference | `SESSIONS/AEO-SES-D0-0001-CONTINUITY.md:1` | # Paquete de continuidad — D0 / AEO-SES-D0-0001 |
| reference | `SESSIONS/AEO-SES-D0-0001-CONTINUITY.md:6` | \| Sesión de origen \| `AEO-SES-D0-0001` \| |
| reference | `SESSIONS/AEO-SES-D0-0001-CONTINUITY.md:61` | - `SESSIONS/AEO-SES-D0-0001.md` — Sesión D0 con objetivo, límites, evidencias y siguiente paso. |
| reference | `SESSIONS/AEO-SES-D0-0001-CONTINUITY.md:62` | - `SESSIONS/AEO-SES-D0-0001-CONTINUITY.md` — Este documento. |
| reference | `SESSIONS/AEO-SES-D0-0001-CONTINUITY.md:144` | 3. Leer en orden: `README.md`, `STATUS.md`, `SESSIONS/AEO-SES-D0-0001.md`, este paquete, `ARCHITECTURE/AS_IS.md`, `ARCHITECTURE/GAPS.md`. |
| reference | `SESSIONS/AEO-SES-D0-0001-CONTINUITY.md:152` | - `SESSIONS/AEO-SES-D0-0001.md` |
| reference | `SESSIONS/AEO-SES-D0-0001-CONTINUITY.md:153` | - `SESSIONS/AEO-SES-D0-0001-CONTINUITY.md` |
| reference | `SESSIONS/AEO-SES-D0-0001.md:5` | \| ID \| `AEO-SES-D0-0001` \| |
| reference | `SESSIONS/AEO-SES-D0-0001.md:59` | - `SESSIONS/AEO-SES-D0-0001.md` (esta sesión) |
| reference | `SESSIONS/AEO-SES-D0-0001.md:60` | - Paquete de continuidad `SESSIONS/AEO-SES-D0-0001-CONTINUITY.md` |
| reference | `SESSIONS/AEO-SES-D0-0001.md:153` | - `SESSIONS/AEO-SES-D0-0001-CONTINUITY.md` |
| reference | `SESSIONS/AEO-SES-D1-0001-CONTINUITY.md:176` | - `SESSIONS/AEO-SES-D0-0001.md` |
| reference | `SESSIONS/AEO-SES-D1-0001-CONTINUITY.md:177` | - `SESSIONS/AEO-SES-D0-0001-CONTINUITY.md` |
| reference | `SESSIONS/AEO-SES-D1-0001.md:10` | \| Sesión anterior \| `AEO-SES-D0-0001` (D0, cerrado) \| |
| reference | `SESSIONS/AEO-SES-D1-0001.md:62` | - `SESSIONS/AEO-SES-D0-0001.md`, `SESSIONS/AEO-SES-D0-0001-CONTINUITY.md`, `SESSIONS/INDEX.md` |
| reference | `SESSIONS/AEO-SES-D1-0001.md:62` | - `SESSIONS/AEO-SES-D0-0001.md`, `SESSIONS/AEO-SES-D0-0001-CONTINUITY.md`, `SESSIONS/INDEX.md` |
| reference | `SESSIONS/AEO-SES-D1-0001.md:176` | - `SESSIONS/AEO-SES-D0-0001.md` |
| reference | `SESSIONS/AEO-SES-D1-0001.md:177` | - `SESSIONS/AEO-SES-D0-0001-CONTINUITY.md` |
| reference | `SESSIONS/INDEX.md:30` | \| `AEO-SES-D0-0001` \| `AEO-SES-D0-0001-CONTINUITY.md` (AEO-SES-D0-0001-CONTINUITY.md) \| Historico \| Sesion D0 cerrada 2026-12-10; diagnostico AS-IS completado; paquete conservado para trazabilidad \| |
| reference | `SESSIONS/INDEX.md:30` | \| `AEO-SES-D0-0001` \| `AEO-SES-D0-0001-CONTINUITY.md` (AEO-SES-D0-0001-CONTINUITY.md) \| Historico \| Sesion D0 cerrada 2026-12-10; diagnostico AS-IS completado; paquete conservado para trazabilidad \| |
| reference | `SESSIONS/INDEX.md:30` | \| `AEO-SES-D0-0001` \| `AEO-SES-D0-0001-CONTINUITY.md` (AEO-SES-D0-0001-CONTINUITY.md) \| Historico \| Sesion D0 cerrada 2026-12-10; diagnostico AS-IS completado; paquete conservado para trazabilidad \| |

### `SES-D1-0001` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `SESSIONS/AEO-SES-D1-0001.md:1` | # AEO-SES-D1-0001 — Diseño objetivo D1 de AEO |
| index | `SESSIONS/INDEX.md:22` | \| `AEO-SES-D1-0001` \| 2026-12-10 \| D1 \| Diseno objetivo y diseno de implementacion \| Cerrada (commit ef5f4ae) \| `AEO-EVD-0002` \| |
| reference | `REGISTERS/TASKS.md:240` | \| Evidencia \| Commit `ef5f4ae` — autorizacion y planificacion de D1 registradas en `SESSIONS/AEO-SES-D1-0001.md` y su continuidad \| |
| reference | `REGISTERS/TEST-STRATEGY.md:95` | \| Resultado de prueba P0-T9 \| `SESSIONS/AEO-SES-D1-0001.md` o `REGISTERS/EVIDENCE.md` \| VERIFIED / REPORTED \| |
| reference | `SESSIONS/AEO-SES-D1-0001-CONTINUITY.md:1` | # Paquete de continuidad — D1 / AEO-SES-D1-0001 |
| reference | `SESSIONS/AEO-SES-D1-0001-CONTINUITY.md:6` | \| Sesión de origen \| `AEO-SES-D1-0001` \| |
| reference | `SESSIONS/AEO-SES-D1-0001-CONTINUITY.md:66` | \| `SESSIONS/AEO-SES-D1-0001.md` \| Sesión D1 con objetivo, límites, evidencias y decisiones \| Sesión \| |
| reference | `SESSIONS/AEO-SES-D1-0001-CONTINUITY.md:67` | \| `SESSIONS/AEO-SES-D1-0001-CONTINUITY.md` \| Este documento \| Paquete de continuidad \| |
| reference | `SESSIONS/AEO-SES-D1-0001-CONTINUITY.md:155` | 3. Leer en orden: `README.md`, `STATUS.md`, `SESSIONS/AEO-SES-D1-0001.md`, este paquete, `ARCHITECTURE/TO_BE.md`, `ARCHITECTURE/AS_IS.md`, `ARCHITECTURE/GAPS.md`. |
| reference | `SESSIONS/AEO-SES-D1-0001-CONTINUITY.md:165` | - `SESSIONS/AEO-SES-D1-0001.md` |
| reference | `SESSIONS/AEO-SES-D1-0001-CONTINUITY.md:166` | - `SESSIONS/AEO-SES-D1-0001-CONTINUITY.md` |
| reference | `SESSIONS/AEO-SES-D1-0001.md:5` | \| ID \| `AEO-SES-D1-0001` \| |
| reference | `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:210` | - `SESSIONS/AEO-SES-D1-0001.md` |
| reference | `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:211` | - `SESSIONS/AEO-SES-D1-0001-CONTINUITY.md` |
| reference | `SESSIONS/AEO-SES-D2-0001.md:10` | \| Sesión anterior \| `AEO-SES-D1-0001` (D1, cerrado) \| |
| reference | `SESSIONS/AEO-SES-D2-0001.md:298` | - `SESSIONS/AEO-SES-D1-0001.md` |
| reference | `SESSIONS/AEO-SES-D2-0001.md:299` | - `SESSIONS/AEO-SES-D1-0001-CONTINUITY.md` |
| reference | `SESSIONS/INDEX.md:31` | \| `AEO-SES-D1-0001` \| `AEO-SES-D1-0001-CONTINUITY.md` (AEO-SES-D1-0001-CONTINUITY.md) \| Historico / cerrado \| Sesion D1 cerrada (commit `ef5f4ae`); diseno objetivo completado; paquete conservado para trazabilidad \| |
| reference | `SESSIONS/INDEX.md:31` | \| `AEO-SES-D1-0001` \| `AEO-SES-D1-0001-CONTINUITY.md` (AEO-SES-D1-0001-CONTINUITY.md) \| Historico / cerrado \| Sesion D1 cerrada (commit `ef5f4ae`); diseno objetivo completado; paquete conservado para trazabilidad \| |
| reference | `SESSIONS/INDEX.md:31` | \| `AEO-SES-D1-0001` \| `AEO-SES-D1-0001-CONTINUITY.md` (AEO-SES-D1-0001-CONTINUITY.md) \| Historico / cerrado \| Sesion D1 cerrada (commit `ef5f4ae`); diseno objetivo completado; paquete conservado para trazabilidad \| |
| reference | `STATUS.md:20` | \| Sesion anterior \| `SESSIONS/AEO-SES-D1-0001.md` (SESSIONS/AEO-SES-D1-0001.md) — cerrada con el commit `ef5f4ae` \| |
| reference | `STATUS.md:20` | \| Sesion anterior \| `SESSIONS/AEO-SES-D1-0001.md` (SESSIONS/AEO-SES-D1-0001.md) — cerrada con el commit `ef5f4ae` \| |
| reference | `STATUS.md:169` | \| Sesion actual \| `AEO-SES-D1-0001` — diseno objetivo en curso \| |

### `SES-D2-0001` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `SESSIONS/AEO-SES-D2-0001.md:1` | # AEO-SES-D2-0001 — Piloto P0.1: Orquestación Mínima Funcional |
| index | `SESSIONS/INDEX.md:23` | \| `AEO-SES-D2-0001` \| 2026-12-11 \| D2 \| Piloto P0.1: orquestacion minima funcional \| Cierre técnico/documental local completado — cierre formal D2 pendiente del propietario \| `AEO-EVD-0002`, `AEO-EVD-0004`, `AEO-EVD-0007`, `AEO-EVD-0009`, `AEO-EVD-0010`; informe `REGISTERS/ID-AUDIT.md` (../REGISTERS/ID-AUDIT.md) \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:34` | 4. La separación de roles simulada dentro de un mismo agente como revisión independiente del piloto ORIGINAL (`SESSIONS/AEO-SES-D2-0001.md:229-233`). Eso pertenece al piloto original; la corrección actual sí tuvo revisión independiente real, aunque con veredicto `PARTIAL`. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:68` | \| C1 — Comprensión y discovery \| `ARCHITECTURE/TO_BE.md:44-51` \| `PARTIAL` \| `SESSIONS/AEO-SES-D2-0001.md:59-69` define objetivo, tarea, alcance, exclusiones y criterios; `:107-116` registra autorizaciones y límites. La corrección marca `P0.1-1` como `VERIFIED` y `P0.1-2` como `PARTIAL` (`:183-184`); `:139` deja la producción de «información faltante» como acción futura, sin salida. \| Artefacto de intake con intención, contexto, alcance, exclusiones, supuestos, restricciones, riesgos, criterios y lista explícita de información faltante con impacto y responsable; evidencia de que los faltantes se resolvieron o escalaron. \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:69` | \| C2 — Planificación y descomposición \| `ARCHITECTURE/TO_BE.md:53-60` \| `PARTIAL` \| `SESSIONS/AEO-SES-D2-0001.md:185` marca `P0.1-3` como `PARTIAL` y afirma que no hay plan con dependencias registrado; las «B.1-B.5» no están respaldadas por el documento. `:69` aclara que `P0.1-*` es una lista local, no criterios del SDD; `:27` corrige la referencia falsa a `P0.1-1..P0.1-10`. \| Plan versionado con IDs de tarea, dependencias, orden, criterios de aceptación, nivel de ceremonia y riesgo, y vínculo explícito a P0.1-3; mapeo verificable a `P0-1..P0-8` de `ARCHITECTURE/SDD-P0.md:99-108`. \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:70` | \| C3 — Selección y coordinación de agentes \| `ARCHITECTURE/TO_BE.md:62-71` \| `PARTIAL` (solo corrección actual; el piloto original sigue `DESIGN-ONLY`) \| `ARCHITECTURE/TO_BE.md:62-71` y `ARCHITECTURE/COMPONENTS.md:38-48` son diseño. Piloto original: un solo agente simuló roles, sin delegación (`SESSIONS/AEO-SES-D2-0001.md:229-233`). Corrección actual: selección y delegación real identificables, con `AEO-EVD-0010` (`REGISTERS/EVIDENCE.md:383-416`) y sessionIDs de subagentes (`ses_d97b46469ffeJKswVHW3hgO4g6` Tester, `ses_d97b464a6ffePynELHOo0yp2R7` Documentation, `ses_d97b464a5ffet8vRptAQGyxtdC` Planner, `ses_d97b464a2ffddVmnKqUNN0RJSz` Analyst, `ses_d97b46467ffekqiUH5rtJ3Lt6I` Architect, `ses_d97a1261dffejvNKZbPo1srtbD` Implementer). Evidencia funcional adicional: comando `se audit ids` implementado (`AEO-EVD-0012`, `AEO-SES-D2-0002`, `TASK-0028` Completed) como DECLARED_SUPPORT del CLI; suite 1834 OK (skipped=2), 300.010 s; `IMPLEMENTATION_REVIEW=PASS`. No es `VERIFIED`: falta recorrido completo aprobado y cierre de D2; la implementación del comando no reclasifica `P0.1-5/8/12`. \| Recorrido completo aprobado, cierre formal de D2, informe final verificable y autorización del propietario para publicar. \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:71` | \| C4 — Ejecución y control \| `ARCHITECTURE/TO_BE.md:73-82` \| `PARTIAL` \| Piloto original: comandos de solo lectura ejecutados sin delegación real (`SESSIONS/AEO-SES-D2-0001.md:141-152`). Corrección actual: delegación real identificable con `AEO-EVD-0010` (`REGISTERS/EVIDENCE.md:383-416`) y sessionIDs de subagentes (`ses_d97b46469ffeJKswVHW3hgO4g6` Tester, `ses_d97b464a6ffePynELHOo0yp2R7` Documentation, `ses_d97b464a5ffet8vRptAQGyxtdC` Planner, `ses_d97b464a2ffddVmnKqUNN0RJSz` Analyst, `ses_d97b46467ffekqiUH5rtJ3Lt6I` Architect, `ses_d97a1261dffejvNKZbPo1srtbD` Implementer). Evidencia funcional adicional: `se audit ids` ejecutable con salida JSON/texto, códigos de salida 0/1/2, `--fail-on-unresolved`, `--report` y `--ref`/`--compare-ref` (AEO-EVD-0012, `REGISTERS/EVIDENCE.md:383-416`); no hay contradicción con `AEO-EVD-0010`: la delegación real existe, pero la capacidad completa no está verificada. Sigue `PARTIAL` por falta de traza completa por tarea, checkpoints, handoffs y cierre formal de D2. \| Traza de ejecución delegada por tarea: estado, checkpoint, handoff, reintentos y consumo; cierre formal de D2; informe final verificable. \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:72` | \| C5 — Verificación y calidad \| `ARCHITECTURE/TO_BE.md:84-92` \| `PARTIAL` \| Piloto original: revisión del mismo ejecutor, no independiente, `P0.1-8` `INCUMPLIDO` (`SESSIONS/AEO-SES-D2-0001.md:156,163,175,190`). Corrección actual: revisión independiente real con `ses_d979e8853ffeeIN3VFKW4eR2Gh` (lente adversarial); primera revisión `PARTIAL` con hallazgos H2-H8, segunda revisión `PARTIAL` solo con N1-N4, revisión final `CORRECTION_REVIEW=PASS` tras resolverlos. Suite final: 1834 tests, OK (skipped=2), 300.010 s; auditor 122 IDs / 118+4 / 0 sin definición; doc_links 5/5; validate PASS 2.105 ms; `IMPLEMENTATION_REVIEW=PASS` (`REGISTERS/EVIDENCE.md:383-416,405`; `REGISTERS/RISKS.md:242`). Evidencia funcional adicional: `se audit ids` verificado con 73 pruebas específicas PASS y auditoría reproducible de IDs (`AEO-EVD-0012`, `REGISTERS/EVIDENCE.md:340-378`). `AEO-EVD-0009` no se usa como prueba de revisión: solo acredita auditoría de IDs; `AEO-EVD-0010` es la evidencia actual de delegación y revisión. C5 sigue `PARTIAL` como capacidad P0 porque falta recorrido completo aprobado y cierre de D2, no porque la revisión local haya fallado. \| Recorrido completo aprobado, cierre formal de D2, informe de revisión independiente aprobado por revisor distinto del ejecutor, decisión del propietario sobre `6c9a87b` para elevar a `VERIFIED`. \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:73` | \| C6 — Memoria y contexto \| `ARCHITECTURE/TO_BE.md:94-103` \| `PARTIAL` \| Documentos canónicos versionados y paquete de continuidad existen. La continuidad reconoce el commit `6c9a87b` como existente y no autorizado (`SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:25,124,133`) y espera ese HEAD (`:166`). No se usó memoria auxiliar. Etiquetar `AEO-EVD-0009` como delegación/revisión excede su contenido (solo auditoría de IDs); para delegación/revisión corresponde `AEO-EVD-0010`. \| Continuidad consistente con HEAD y commits reales, recuperación contextual evidenciada, política de memoria aplicada y etiquetas de evidencia ajustadas a su contenido real; sin contradicciones entre sesión, continuidad y `EVIDENCE.md`. \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:74` | \| C7 — Observabilidad y evaluación \| `ARCHITECTURE/TO_BE.md:105-114` \| `PARTIAL` \| `SESSIONS/AEO-SES-D2-0001.md:141-152` registra comandos y resultados, pero sin timestamps, códigos de salida por paso ni traza estructurada. `REGISTERS/EVIDENCE.md:350-366` añade comandos y duración de `se validate` (7.651 ms); `REGISTERS/ID-AUDIT.md:51-67` aporta conteos reproducibles (55 archivos, 116 IDs, 0 sin definición en el snapshot). Evidencia funcional adicional: `se audit ids` es comando observable con salida JSON (`se.report/1`) y texto, códigos de salida 0/1/2 (proyecto inexistente, referencia inválida, UNRESOLVED con/sin `--fail-on-unresolved`), métricas 122 IDs / 0 sin definición, doc_links 5/5, validate PASS (`REGISTERS/EVIDENCE.md:383-416`). Sigue `PARTIAL` por falta de traza estructurada por paso de ejecución delegada y comparación plan-ejecución completa. \| Traza estructurada por paso (comando, código de salida, duración, artefacto, actor), métricas reproducibles y comparación plan-ejecución; `ID-AUDIT` registrado como evidencia con comando y código de salida. \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:76` | \| C9 — Gobernanza \| `ARCHITECTURE/TO_BE.md:126-134` \| `BLOCKED` \| Matriz de permisos en diseño (`ARCHITECTURE/TO_BE.md:202-219`, `GOVERNANCE/APPROVALS.md:27-46`). Commit `6c9a87b` existe sin autorización retroactiva; fue incluido en la rama publicada y en el PR #128, sin merge; `P0.1-12` `INCUMPLIDO` (`SESSIONS/AEO-SES-D2-0001.md:52,194`; continuidad `:25,124,133`). Decisión del propietario pendiente; `D2` sin cierre formal. `AEO-EVD-0013` verifica la publicación del PR #128 (7 commits, CI 3/3 PASS, 0 reviews); la aprobación del propietario sobre `6c9a87b` y el merge siguen `BLOCKED`. Riesgo `AEO-RSK-D2-0001` (`REGISTERS/RISKS.md:38,248-258`), independiente de `AEO-RSK-0007` (Closed solo en alcance PRE-D0). \| Decisión del propietario sobre el destino de `6c9a87b` (mantener, revertir o anotar) y el merge del PR #128, cierre formal de D2, evidencia de separación recomendación-autorización y de aplicación de permisos, y trazabilidad de la decisión. Sin eso no puede elevarse. \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:78` | **Lectura de la tabla:** `BLOCKED` en C9 no significa que la matriz no exista; significa que su verificación está impedida por la decisión pendiente y por el incumplimiento documentado. Ninguna fila alcanza `VERIFIED`. El piloto ORIGINAL mantiene C3 sin delegación real, C5 sin revisión independiente y `P0.1-5`/`P0.1-8`/`P0.1-12` como `INCUMPLIDO` (`SESSIONS/AEO-SES-D2-0001.md:229-233,156,163,175,190`); `AEO-EVD-0010` no los reclasifica ni aprueba el commit `6c9a87b` (`REGISTERS/EVIDENCE.md:411`). En la corrección actual, C3 pasa a `PARTIAL` porque hay selección y delegación real identificable con `AEO-EVD-0010` y sessionIDs de subagentes, pero sin recorrido completo aprobado ni cierre; C5 sigue `PARTIAL` como capacidad P0 porque falta recorrido completo aprobado y cierre de D2, no porque la revisión local haya fallado (la revisión final es `CORRECTION_REVIEW=PASS` tras resolver N1-N4). La implementación funcional `se audit ids` (AEO-EVD-0012, `TASK-0028` Completed, suite 1834 OK, `IMPLEMENTATION_REVIEW=PASS`) aporta evidencia observable en C3, C4, C5 y C7, pero no eleva ningún estado a `VERIFIED`: el recorrido P0 aprobado y el cierre formal de D2 siguen faltando, y `P0.1-5/8/12` permanecen `INCUMPLIDO`. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:97` | \| Diseño presentado como capacidad \| C1-C9 \| `AEO-RSK-0006` \| `ARCHITECTURE/TO_BE.md:9`; `ARCHITECTURE/SDD-P0.md:10`; `ARCHITECTURE/COMPONENTS.md:5`; `SESSIONS/AEO-SES-D2-0001.md:229-233` \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:98` | \| Auto-revisión y separación simulada \| C5, C9 \| `AEO-RSK-0005`; `AEO-RSK-D1-0003` \| `SESSIONS/AEO-SES-D2-0001.md:156,175,190`; `ARCHITECTURE/TO_BE.md:172`; `REGISTERS/RISKS.md:79-87,194-202` \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:99` | \| Commit no autorizado e incumplimiento de P0.1-12 \| C9 \| `AEO-RSK-0006`; `AEO-RSK-D2-0001` \| `SESSIONS/AEO-SES-D2-0001.md:52,194`; `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:25,124,133`; commit `6c9a87b` no autorizado retroactivamente; incluido en la rama publicada y en el PR #128, sin merge. `REGISTERS/RISKS.md:38,248-258` registra `AEO-RSK-D2-0001` (D2 sin cierre formal, decisión del propietario pendiente, `TASK-0025` bloqueada), independiente de `AEO-RSK-0007` (Closed solo en alcance PRE-D0). \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:99` | \| Commit no autorizado e incumplimiento de P0.1-12 \| C9 \| `AEO-RSK-0006`; `AEO-RSK-D2-0001` \| `SESSIONS/AEO-SES-D2-0001.md:52,194`; `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:25,124,133`; commit `6c9a87b` no autorizado retroactivamente; incluido en la rama publicada y en el PR #128, sin merge. `REGISTERS/RISKS.md:38,248-258` registra `AEO-RSK-D2-0001` (D2 sin cierre formal, decisión del propietario pendiente, `TASK-0025` bloqueada), independiente de `AEO-RSK-0007` (Closed solo en alcance PRE-D0). \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:100` | \| `REPORTED` elevado a `VERIFIED` y afirmación de 280 huérfanas \| C5, C7 \| `AEO-RSK-0010` \| `SESSIONS/AEO-SES-D2-0001.md:22,26,218`; `REGISTERS/ID-AUDIT.md:34,37,66`; `REGISTERS/EVIDENCE.md:366-368` \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:101` | \| Evidencia con etiqueta más amplia que su contenido \| C3, C5, C6, C9 \| `AEO-RSK-0010` \| `SESSIONS/AEO-SES-D2-0001.md:105,231` y `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:84` etiquetan `AEO-EVD-0009` como delegación/revisión, pero su detalle solo acredita auditoría de IDs (`REGISTERS/EVIDENCE.md:340-378`); `AEO-EVD-0010` (`REGISTERS/EVIDENCE.md:383-416`) cubre delegación y revisión real, con revisión final `CORRECTION_REVIEW=PASS` tras resolver N1-N4. La etiqueta `PARTIAL` del registro refleja el estado previo, no un fallo de la revisión local. \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:101` | \| Evidencia con etiqueta más amplia que su contenido \| C3, C5, C6, C9 \| `AEO-RSK-0010` \| `SESSIONS/AEO-SES-D2-0001.md:105,231` y `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:84` etiquetan `AEO-EVD-0009` como delegación/revisión, pero su detalle solo acredita auditoría de IDs (`REGISTERS/EVIDENCE.md:340-378`); `AEO-EVD-0010` (`REGISTERS/EVIDENCE.md:383-416`) cubre delegación y revisión real, con revisión final `CORRECTION_REVIEW=PASS` tras resolver N1-N4. La etiqueta `PARTIAL` del registro refleja el estado previo, no un fallo de la revisión local. \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:102` | \| Plan afirmado sin artefacto y criterios no trazables \| C2 \| `AEO-RSK-0010` \| `SESSIONS/AEO-SES-D2-0001.md:27,69,185`; `ARCHITECTURE/SDD-P0.md:99-108` \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:103` | \| Métricas escasas y no reproducibles hasta el auditor actual \| C7 \| `AEO-RSK-0010` \| `SESSIONS/AEO-SES-D2-0001.md:141-152`; `REGISTERS/ID-AUDIT.md:51-67` \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:162` | - `SESSIONS/AEO-SES-D2-0001.md:11-12` — estado con correcciones y cierre formal no declarado. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:163` | - `SESSIONS/AEO-SES-D2-0001.md:20-27` — corrección de afirmaciones originales; `:22` 280 refutadas; `:26` P0.1-5/8/12 falsos. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:164` | - `SESSIONS/AEO-SES-D2-0001.md:29-46` — auditoría corregida y métricas. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:165` | - `SESSIONS/AEO-SES-D2-0001.md:50-55` — commit no autorizado, P0.1-12 incumplido y decisión pendiente. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:166` | - `SESSIONS/AEO-SES-D2-0001.md:59-69` — objetivo, tarea, alcance, exclusiones y criterios. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:167` | - `SESSIONS/AEO-SES-D2-0001.md:107-116` — autorizaciones y límites. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:168` | - `SESSIONS/AEO-SES-D2-0001.md:139` — información faltante como acción futura. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:169` | - `SESSIONS/AEO-SES-D2-0001.md:141-152` — ejecución corregida; `:152` 0 IDs sin definición. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:170` | - `SESSIONS/AEO-SES-D2-0001.md:154-165` — revisión original no independiente; `:163` P0.1-8 incumplido. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:171` | - `SESSIONS/AEO-SES-D2-0001.md:167-175` — hallazgos de proceso; `:173` commit no autorizado; `:175` auto-revisión. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:172` | - `SESSIONS/AEO-SES-D2-0001.md:183-194` — criterios corregidos; `:185` P0.1-3 `PARTIAL`; `:187` P0.1-5 `INCUMPLIDO`; `:190` P0.1-8 `INCUMPLIDO`; `:194` P0.1-12 `INCUMPLIDO`. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:173` | - `SESSIONS/AEO-SES-D2-0001.md:218` — 280 huérfanas `REFUTADO`. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:174` | - `SESSIONS/AEO-SES-D2-0001.md:229-233` — sin delegación ni revisión independiente en el original; corrección con subagentes. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:175` | - `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:25` — HEAD `6c9a87b` existe, no autorizado. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:176` | - `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:43` — `se validate` PASS histórico. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:177` | - `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:51,206` — decisión del propietario pendiente sobre el commit. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:178` | - `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:84` — referencia `AEO-EVD-0009`; `REGISTERS/EVIDENCE.md:383-416` (`AEO-EVD-0010`) cubre delegación multiagente y revisión con sessionIDs. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:179` | - `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:124,133` — commit ya creado y no autorizado. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:180` | - `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:166` — HEAD esperado `6c9a87b` (referencia histórica en continuidad; base vigente `34a90b0`). |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:222` | - `git show --stat --oneline 6c9a87b`: 3 archivos, 368 inserciones; añade `SESSIONS/AEO-SES-D2-0001.md` y `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md`, modifica `SESSIONS/INDEX.md`. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:222` | - `git show --stat --oneline 6c9a87b`: 3 archivos, 368 inserciones; añade `SESSIONS/AEO-SES-D2-0001.md` y `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md`, modifica `SESSIONS/INDEX.md`. |
| reference | `REGISTERS/EVIDENCE.md:372` | \| C \| Afirmación histórica del informe D2 original: "280 referencias a IDs no definidas como encabezados" \| `SESSIONS/AEO-SES-D2-0001.md` sección 11 (2026-12-11) \| REPORTED (retractada) \| RETRACTED \| |
| reference | `REGISTERS/EVIDENCE.md:547` | \| G \| `6c9a87b` sigue sin autorización retroactiva; está incluido en la historia publicada del PR #128 y `P0.1-12` sigue INCUMPLIDO \| `STATUS.md`, `TASKS.md`, `SESSIONS/AEO-SES-D2-0001.md` \| VERIFIED \| No aprobado \| |
| reference | `REGISTERS/TRACEABILITY.md:54` | \| `AEO-TASK-0023` Ejecutar piloto D2-P0.1 \| Completed \| `AEO-EVD-0009` \| `SESSIONS/AEO-SES-D2-0001.md` \| |
| reference | `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:1` | # Paquete de continuidad — D2 / AEO-SES-D2-0001 |
| reference | `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:6` | \| Sesión de origen \| `AEO-SES-D2-0001` \| |
| reference | `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:67` | **Alcance parcial:** la auditoría se ejecutó y fue corregida con un auditor reproducible, pero la ejecución original no tuvo delegación real ni revisión independiente (ver `SESSIONS/AEO-SES-D2-0001.md`, sección 0). |
| reference | `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:73` | \| `SESSIONS/AEO-SES-D2-0001.md` \| Sesión D2-0001 con objetivo, límites, evidencias, ejecución y cierre \| Sesión \| |
| reference | `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:74` | \| `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md` \| Este documento \| Paquete de continuidad \| |
| reference | `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:178` | 3. Leer en orden: `README.md`, `STATUS.md`, `SESSIONS/AEO-SES-D2-0001.md` (sección 0), este paquete, `REGISTERS/ID-AUDIT.md`, `ARCHITECTURE/SDD-P0.md`, `ARCHITECTURE/TO_BE.md`. |
| reference | `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:194` | - `SESSIONS/AEO-SES-D2-0001.md` |
| reference | `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:195` | - `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md` |
| reference | `SESSIONS/AEO-SES-D2-0001.md:5` | \| ID \| `AEO-SES-D2-0001` \| |
| reference | `SESSIONS/AEO-SES-D2-0001.md:50` | Los dos archivos adicionales de HEAD son exactamente `SESSIONS/AEO-SES-D2-0001.md` y `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md`. |
| reference | `SESSIONS/AEO-SES-D2-0001.md:50` | Los dos archivos adicionales de HEAD son exactamente `SESSIONS/AEO-SES-D2-0001.md` y `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md`. |
| reference | `SESSIONS/AEO-SES-D2-0001.md:162` | \| Crear sesión D2 y paquete de continuidad \| Crear `SESSIONS/AEO-SES-D2-0001.md` y continuidad \| Utilizada \| |
| reference | `SESSIONS/AEO-SES-D2-0002-CONTINUITY.md:149` | 3. Leer en orden: `README.md`, `STATUS.md`, `SESSIONS/AEO-SES-D2-0002.md`, este paquete, `SESSIONS/AEO-SES-D2-0001.md`, `REGISTERS/EVIDENCE.md`, `ARCHITECTURE/SDD-P0.md`. |
| reference | `SESSIONS/AEO-SES-D2-0002-CONTINUITY.md:165` | - `SESSIONS/AEO-SES-D2-0001.md` |
| reference | `SESSIONS/AEO-SES-D2-0002-CONTINUITY.md:166` | - `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md` |
| reference | `SESSIONS/AEO-SES-D2-0002.md:10` | \| Sesión anterior \| `AEO-SES-D2-0001` (cierre técnico/documental local completado) \| |
| reference | `SESSIONS/AEO-SES-D2-0002.md:26` | Todos los roles siguientes se ejecutaron tras la directiva del modelo `nvidia/nemotron-3.5-super-vl-120b-a12b`, salvo el Tester inicial histórico (AEO-SES-D2-0001), que precedió a esa directiva. No se afirma que todos los agentes usaran el mismo modelo. |
| reference | `SESSIONS/AEO-SES-D2-0002.md:111` | - `SESSIONS/AEO-SES-D2-0001.md`, `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md` |
| reference | `SESSIONS/AEO-SES-D2-0002.md:111` | - `SESSIONS/AEO-SES-D2-0001.md`, `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md` |
| reference | `SESSIONS/AEO-SES-D2-0002.md:125` | 3. Leer en orden: este documento, su paquete de continuidad, `SESSIONS/AEO-SES-D2-0001.md`, `REGISTERS/EVIDENCE.md`, `ARCHITECTURE/SDD-P0.md`. |
| reference | `SESSIONS/INDEX.md:32` | \| `AEO-SES-D2-0001` \| `AEO-SES-D2-0001-CONTINUITY.md` (AEO-SES-D2-0001-CONTINUITY.md) \| Corregido, no aprobado \| Sesion D2 cierre técnico/documental local completado 2026-12-11; commit base `6c9a87b` no autorizado; commit local de corrección `34a90b0` (no aprueba `6c9a87b`); decision del propietario pendiente; segunda revisión independiente: H2-H8 resueltos, N1-N4 resueltos, CORRECTION_REVIEW=PASS, FORMAL_CLOSURE=BLOCKED por propietario; baseline verificada (122 IDs/223 definiciones/1188 referencias/1411 ocurrencias/518 pares/462 referencia, 0 sin definición); paquete conservado \| |
| reference | `SESSIONS/INDEX.md:32` | \| `AEO-SES-D2-0001` \| `AEO-SES-D2-0001-CONTINUITY.md` (AEO-SES-D2-0001-CONTINUITY.md) \| Corregido, no aprobado \| Sesion D2 cierre técnico/documental local completado 2026-12-11; commit base `6c9a87b` no autorizado; commit local de corrección `34a90b0` (no aprueba `6c9a87b`); decision del propietario pendiente; segunda revisión independiente: H2-H8 resueltos, N1-N4 resueltos, CORRECTION_REVIEW=PASS, FORMAL_CLOSURE=BLOCKED por propietario; baseline verificada (122 IDs/223 definiciones/1188 referencias/1411 ocurrencias/518 pares/462 referencia, 0 sin definición); paquete conservado \| |
| reference | `SESSIONS/INDEX.md:32` | \| `AEO-SES-D2-0001` \| `AEO-SES-D2-0001-CONTINUITY.md` (AEO-SES-D2-0001-CONTINUITY.md) \| Corregido, no aprobado \| Sesion D2 cierre técnico/documental local completado 2026-12-11; commit base `6c9a87b` no autorizado; commit local de corrección `34a90b0` (no aprueba `6c9a87b`); decision del propietario pendiente; segunda revisión independiente: H2-H8 resueltos, N1-N4 resueltos, CORRECTION_REVIEW=PASS, FORMAL_CLOSURE=BLOCKED por propietario; baseline verificada (122 IDs/223 definiciones/1188 referencias/1411 ocurrencias/518 pares/462 referencia, 0 sin definición); paquete conservado \| |
| reference | `STATUS.md:140` | 2. Leer `SESSIONS/AEO-SES-D2-0001.md` (SESSIONS/AEO-SES-D2-0001.md) y `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md` (SESSIONS/AEO-SES-D2-0001-CONTINUITY.md); la sesion contiene una seccion 0 de correccion y este `STATUS.md` fija el estado vigente. |
| reference | `STATUS.md:140` | 2. Leer `SESSIONS/AEO-SES-D2-0001.md` (SESSIONS/AEO-SES-D2-0001.md) y `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md` (SESSIONS/AEO-SES-D2-0001-CONTINUITY.md); la sesion contiene una seccion 0 de correccion y este `STATUS.md` fija el estado vigente. |
| reference | `STATUS.md:140` | 2. Leer `SESSIONS/AEO-SES-D2-0001.md` (SESSIONS/AEO-SES-D2-0001.md) y `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md` (SESSIONS/AEO-SES-D2-0001-CONTINUITY.md); la sesion contiene una seccion 0 de correccion y este `STATUS.md` fija el estado vigente. |
| reference | `STATUS.md:140` | 2. Leer `SESSIONS/AEO-SES-D2-0001.md` (SESSIONS/AEO-SES-D2-0001.md) y `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md` (SESSIONS/AEO-SES-D2-0001-CONTINUITY.md); la sesion contiene una seccion 0 de correccion y este `STATUS.md` fija el estado vigente. |

### `SES-D2-0002` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `SESSIONS/AEO-SES-D2-0002.md:1` | # AEO-SES-D2-0002 — Implementación funcional: adaptador se audit ids |
| index | `SESSIONS/INDEX.md:24` | \| `AEO-SES-D2-0002` \| 2026-12-12 (actualizada 2026-12-13) \| D2 \| Implementacion funcional: adaptador se audit ids y publicacion del PR #128 \| Cierre técnico/documental local completado — PR #128 abierto; cierre formal D2 pendiente del propietario \| `AEO-EVD-0012`, `AEO-EVD-0013`; PR #128; paquete `AEO-SES-D2-0002-CONTINUITY.md` (AEO-SES-D2-0002-CONTINUITY.md) \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:9` | \| Base observada \| `HEAD publicado = a14300664821153504a4202dd3115f891cbbcb27` (PR #128, `AEO-EVD-0013`); `270a0f8` cierre técnico y `34a90b0` corrección; `6c9a87b06b7ef5e2123a9704f72fb7ba5dc98c4a` solo commit original D2 no autorizado; implementación `se audit ids` como DECLARED_SUPPORT con `AEO-EVD-0012` (Analyst), `AEO-EVD-0013` (publicación) y `AEO-SES-D2-0002` (Documentation), `TASK-0028` Completed; `CORRECTION_REVIEW=PASS`, `IMPLEMENTATION_REVIEW=PASS`, `FORMAL_CLOSURE=BLOCKED`; suite completa coordinador: 1834 tests, OK (skipped=2), 300.010 s; auditor 122 IDs / 118+4 / 0 sin definición (snapshot `34a90b0`) y 129 IDs vigentes 2026-12-13; doc_links 5/5; validate PASS 2.105 ms; `D2` no cerrada \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:26` | 6. `AEO-EVD-0012` (Analyst) y `AEO-SES-D2-0002` (Documentation): implementación funcional real del comando `se audit ids` (adaptador fino sobre el motor existente `SCRIPTS/aeo_id_audit.py`, sin reconstruirlo), registrada como DECLARED_SUPPORT en el CLI (no contrato gobernado), con `TASK-0028` Completed y 9 pruebas nuevas; 73 pruebas específicas PASS; suite completa 1834 OK (skipped=2), 300.010 s; `IMPLEMENTATION_REVIEW=PASS`. Commit de implementación pendiente; `commands.json`/`VERSION`/adaptadores intactos; futura promoción a una entrada en `COMMANDS/commands.json` (sin ID asignada) con ADR + `VERSION` no iniciada. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:70` | \| C3 — Selección y coordinación de agentes \| `ARCHITECTURE/TO_BE.md:62-71` \| `PARTIAL` (solo corrección actual; el piloto original sigue `DESIGN-ONLY`) \| `ARCHITECTURE/TO_BE.md:62-71` y `ARCHITECTURE/COMPONENTS.md:38-48` son diseño. Piloto original: un solo agente simuló roles, sin delegación (`SESSIONS/AEO-SES-D2-0001.md:229-233`). Corrección actual: selección y delegación real identificables, con `AEO-EVD-0010` (`REGISTERS/EVIDENCE.md:383-416`) y sessionIDs de subagentes (`ses_d97b46469ffeJKswVHW3hgO4g6` Tester, `ses_d97b464a6ffePynELHOo0yp2R7` Documentation, `ses_d97b464a5ffet8vRptAQGyxtdC` Planner, `ses_d97b464a2ffddVmnKqUNN0RJSz` Analyst, `ses_d97b46467ffekqiUH5rtJ3Lt6I` Architect, `ses_d97a1261dffejvNKZbPo1srtbD` Implementer). Evidencia funcional adicional: comando `se audit ids` implementado (`AEO-EVD-0012`, `AEO-SES-D2-0002`, `TASK-0028` Completed) como DECLARED_SUPPORT del CLI; suite 1834 OK (skipped=2), 300.010 s; `IMPLEMENTATION_REVIEW=PASS`. No es `VERIFIED`: falta recorrido completo aprobado y cierre de D2; la implementación del comando no reclasifica `P0.1-5/8/12`. \| Recorrido completo aprobado, cierre formal de D2, informe final verificable y autorización del propietario para publicar. \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:91` | D1 (`ef5f4ae`) produjo arquitectura, ADRs, SDD-P0, backlog y estrategia de pruebas; todo eso es diseño. El piloto D2 original (`6c9a87b`) fue documental, de un solo agente y con roles simulados; ejerció partes de C1, C2, C4, C6 y C7, pero sin los artefactos ni la independencia que exige `VERIFIED`. La corrección actual (2026-12-12) usa subagentes reales y revisión independiente adversarial (`AEO-EVD-0010`), lleva C3 a `PARTIAL` y mantiene C5 en `PARTIAL` porque falta recorrido P0 completo aprobado y cierre formal de D2, no por fallo de revisión local (la revisión final es `CORRECTION_REVIEW=PASS` tras resolver N1-N4). Implementación funcional real: `se audit ids` existe como DECLARED_SUPPORT (`AEO-EVD-0012` Analyst, `AEO-SES-D2-0002` Documentation, `TASK-0028` Completed, commit de implementación pendiente), 9 pruebas nuevas, 73 pruebas específicas PASS, suite completa 1834 OK (skipped=2), 300.010 s, `IMPLEMENTATION_REVIEW=PASS`; `commands.json`/`VERSION`/adaptadores intactos, futura promoción a una entrada en `COMMANDS/commands.json` (sin ID asignada) con ADR + `VERSION` no iniciada. C3 ya no es `DESIGN-ONLY` para el estado vigente de la corrección, pero no alcanza `VERIFIED` porque falta recorrido completo aprobado y cierre de D2. C8 está fuera de P0 (`NOT IMPLEMENTED`). C9 sigue `BLOCKED` por el commit no autorizado y la decisión del propietario pendiente. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:243` | - `AEO-EVD-0009` está registrada como `VERIFIED` en `REGISTERS/EVIDENCE.md:33,340-378`; acredita solo la auditoría reproducible de IDs (comandos, métricas, retractación de las 280 huérfanas). No acredita delegación ni revisión independiente. `AEO-EVD-0010` está registrada como `VERIFIED / BLOCKED` en `REGISTERS/EVIDENCE.md:34,383-416`; acredita delegación multiagente real y revisión independiente adversarial, con veredicto `PARTIAL` en el registro (estado previo); revisión final `CORRECTION_REVIEW=PASS` tras resolver N1-N4. `AEO-EVD-0012` (Analyst) y `AEO-SES-D2-0002` (Documentation) registran la implementación funcional real de `se audit ids` como DECLARED_SUPPORT del CLI, con `TASK-0028` Completed, 9 pruebas nuevas, 73 pruebas específicas PASS, suite 1834 OK y `IMPLEMENTATION_REVIEW=PASS`; commit de implementación pendiente. |
| reference | `README.md:17` | \| Ultima sesion \| `SESSIONS/AEO-SES-D2-0002.md` (SESSIONS/AEO-SES-D2-0002.md) — cierre técnico/documental local completado y publicado como PR #128; cierre formal pendiente \| |
| reference | `README.md:17` | \| Ultima sesion \| `SESSIONS/AEO-SES-D2-0002.md` (SESSIONS/AEO-SES-D2-0002.md) — cierre técnico/documental local completado y publicado como PR #128; cierre formal pendiente \| |
| reference | `REGISTERS/EVIDENCE.md:509` | \| H \| Sesión nueva `AEO-SES-D2-0002` creada por Documentation; commit de implementación pendiente (hash en informe final) \| `SESSIONS/AEO-SES-D2-0002.md` \| VERIFIED \| Sesión creada \| |
| reference | `REGISTERS/EVIDENCE.md:509` | \| H \| Sesión nueva `AEO-SES-D2-0002` creada por Documentation; commit de implementación pendiente (hash en informe final) \| `SESSIONS/AEO-SES-D2-0002.md` \| VERIFIED \| Sesión creada \| |
| reference | `REGISTERS/EVIDENCE.md:523` | **Relaciones:** `AEO-EVD-0009`, `AEO-EVD-0010`, `AEO-EVD-0011`, `AEO-EVD-0013`, `TASK-0025`, `TASK-0027`, `TASK-0028`, `REQ-0012`, `AEO-RSK-D2-0001`, `SESSIONS/AEO-SES-D2-0002`. |
| reference | `REGISTERS/EVIDENCE.md:552` | **Relaciones:** `AEO-EVD-0009`, `AEO-EVD-0011`, `AEO-EVD-0012`, `TASK-0025`, `TASK-0026`, `TASK-0028`, `REQ-0005`, `REQ-0012`, `AEO-RSK-D2-0001`, `SESSIONS/AEO-SES-D2-0002`, PR #128. |
| reference | `REGISTERS/TRACEABILITY.md:59` | \| `AEO-TASK-0028` Autorizar e implementar `se audit ids` \| Completed \| `AEO-EVD-0012`, `AEO-EVD-0013`, sesión `AEO-SES-D2-0002` \| `REGISTERS/EVIDENCE.md`, `SESSIONS/AEO-SES-D2-0002.md` \| |
| reference | `REGISTERS/TRACEABILITY.md:59` | \| `AEO-TASK-0028` Autorizar e implementar `se audit ids` \| Completed \| `AEO-EVD-0012`, `AEO-EVD-0013`, sesión `AEO-SES-D2-0002` \| `REGISTERS/EVIDENCE.md`, `SESSIONS/AEO-SES-D2-0002.md` \| |
| reference | `SESSIONS/AEO-SES-D2-0002-CONTINUITY.md:1` | # Paquete de continuidad — D2 / AEO-SES-D2-0002 |
| reference | `SESSIONS/AEO-SES-D2-0002-CONTINUITY.md:6` | \| Sesión de origen \| `AEO-SES-D2-0002` \| |
| reference | `SESSIONS/AEO-SES-D2-0002-CONTINUITY.md:75` | \| `SESSIONS/AEO-SES-D2-0002.md` \| Sesión D2-0002 con objetivo, alcance, implementación, verificación y cierre \| Sesión \| |
| reference | `SESSIONS/AEO-SES-D2-0002-CONTINUITY.md:76` | \| `SESSIONS/AEO-SES-D2-0002-CONTINUITY.md` \| Este documento \| Paquete de continuidad \| |
| reference | `SESSIONS/AEO-SES-D2-0002-CONTINUITY.md:149` | 3. Leer en orden: `README.md`, `STATUS.md`, `SESSIONS/AEO-SES-D2-0002.md`, este paquete, `SESSIONS/AEO-SES-D2-0001.md`, `REGISTERS/EVIDENCE.md`, `ARCHITECTURE/SDD-P0.md`. |
| reference | `SESSIONS/AEO-SES-D2-0002-CONTINUITY.md:163` | - `SESSIONS/AEO-SES-D2-0002.md` |
| reference | `SESSIONS/AEO-SES-D2-0002-CONTINUITY.md:164` | - `SESSIONS/AEO-SES-D2-0002-CONTINUITY.md` |
| reference | `SESSIONS/AEO-SES-D2-0002.md:5` | \| ID \| `AEO-SES-D2-0002` \| |
| reference | `SESSIONS/AEO-SES-D2-0002.md:110` | - `SESSIONS/AEO-SES-D2-0002-CONTINUITY.md` (paquete de continuidad) |
| reference | `SESSIONS/INDEX.md:24` | \| `AEO-SES-D2-0002` \| 2026-12-12 (actualizada 2026-12-13) \| D2 \| Implementacion funcional: adaptador se audit ids y publicacion del PR #128 \| Cierre técnico/documental local completado — PR #128 abierto; cierre formal D2 pendiente del propietario \| `AEO-EVD-0012`, `AEO-EVD-0013`; PR #128; paquete `AEO-SES-D2-0002-CONTINUITY.md` (AEO-SES-D2-0002-CONTINUITY.md) \| |
| reference | `SESSIONS/INDEX.md:24` | \| `AEO-SES-D2-0002` \| 2026-12-12 (actualizada 2026-12-13) \| D2 \| Implementacion funcional: adaptador se audit ids y publicacion del PR #128 \| Cierre técnico/documental local completado — PR #128 abierto; cierre formal D2 pendiente del propietario \| `AEO-EVD-0012`, `AEO-EVD-0013`; PR #128; paquete `AEO-SES-D2-0002-CONTINUITY.md` (AEO-SES-D2-0002-CONTINUITY.md) \| |
| reference | `SESSIONS/INDEX.md:33` | \| `AEO-SES-D2-0002` \| `AEO-SES-D2-0002-CONTINUITY.md` (AEO-SES-D2-0002-CONTINUITY.md) \| Vigente, no aprobado \| Sesion D2-0002 implementacion funcional `se audit ids` y publicacion del PR #128; cierre técnico/documental local completado 2026-12-12 y publicado 2026-12-13; commit de implementación `a143006`, commit local de cierre documental `ea8acd4`; PR #128 abierto con 7 commits, CI 3/3 PASS y 0 reviews; merge pendiente; 73 pruebas PASS, suite 1834 OK (skipped=2); paquete conservado \| |
| reference | `SESSIONS/INDEX.md:33` | \| `AEO-SES-D2-0002` \| `AEO-SES-D2-0002-CONTINUITY.md` (AEO-SES-D2-0002-CONTINUITY.md) \| Vigente, no aprobado \| Sesion D2-0002 implementacion funcional `se audit ids` y publicacion del PR #128; cierre técnico/documental local completado 2026-12-12 y publicado 2026-12-13; commit de implementación `a143006`, commit local de cierre documental `ea8acd4`; PR #128 abierto con 7 commits, CI 3/3 PASS y 0 reviews; merge pendiente; 73 pruebas PASS, suite 1834 OK (skipped=2); paquete conservado \| |
| reference | `SESSIONS/INDEX.md:33` | \| `AEO-SES-D2-0002` \| `AEO-SES-D2-0002-CONTINUITY.md` (AEO-SES-D2-0002-CONTINUITY.md) \| Vigente, no aprobado \| Sesion D2-0002 implementacion funcional `se audit ids` y publicacion del PR #128; cierre técnico/documental local completado 2026-12-12 y publicado 2026-12-13; commit de implementación `a143006`, commit local de cierre documental `ea8acd4`; PR #128 abierto con 7 commits, CI 3/3 PASS y 0 reviews; merge pendiente; 73 pruebas PASS, suite 1834 OK (skipped=2); paquete conservado \| |
| reference | `STATUS.md:21` | \| Sesión actual \| `SESSIONS/AEO-SES-D2-0002.md` (SESSIONS/AEO-SES-D2-0002.md) - implementación `se audit ids` y publicación del PR #128; **cierre técnico/documental completado, cierre formal pendiente** \| |
| reference | `STATUS.md:21` | \| Sesión actual \| `SESSIONS/AEO-SES-D2-0002.md` (SESSIONS/AEO-SES-D2-0002.md) - implementación `se audit ids` y publicación del PR #128; **cierre técnico/documental completado, cierre formal pendiente** \| |

### `TASK-0001` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/TASKS.md:54` | ## AEO-TASK-0001 — Crear worktree y rama aislados |
| field (canónica) | `REGISTERS/TASKS.md:58` | \| ID canonico \| `TASK-0001` \| |
| index | `REGISTERS/TASKS.md:25` | \| `TASK-0001` \| `AEO-TASK-0001` \| Creacion \| Crear worktree y rama aislados \| `REQ-0001`, `REQ-0005` \| Completed \| |
| reference | `DECISIONS/ADR-1001-documentation-continuity-foundation.md:134` | - Tareas: `AEO-TASK-0001`..`AEO-TASK-0009`. |
| reference | `REGISTERS/EVIDENCE.md:75` | **Relaciones:** `REQ-0005`, `REQ-0010`, `TASK-0001`. |
| reference | `REGISTERS/EVIDENCE.md:190` | **Relaciones:** `REQ-0001`, `TASK-0001` (insumo de la base aprobada). |
| reference | `REGISTERS/TASKS.md:25` | \| `TASK-0001` \| `AEO-TASK-0001` \| Creacion \| Crear worktree y rama aislados \| `REQ-0001`, `REQ-0005` \| Completed \| |
| reference | `REGISTERS/TASKS.md:81` | \| Dependencias \| `TASK-0001` \| |
| reference | `REGISTERS/TASKS.md:138` | \| Dependencias \| `TASK-0001`..`TASK-0004` \| |
| reference | `REGISTERS/TRACEABILITY.md:23` | \| `AEO-REQ-0001` Seguimiento versionado \| `AEO-TASK-0001`, `AEO-TASK-0002`, `AEO-TASK-0009` \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0001`, `AEO-EVD-0002`, `AEO-EVD-0003`, `AEO-EVD-0007` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:27` | \| `AEO-REQ-0005` Gobernanza \| `AEO-TASK-0001`, `AEO-TASK-0002`, `AEO-TASK-0004`, `AEO-TASK-0025` (Blocked), `AEO-TASK-0026` (Completed) \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0001`, `AEO-EVD-0003`, `AEO-EVD-0011`, `AEO-EVD-0013` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:39` | - `TASK-0001` creo el worktree y la rama aislados desde la base aprobada. |

### `TASK-0002` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/TASKS.md:73` | ## AEO-TASK-0002 — Crear `PROJECT.json` y estructura documental |
| field (canónica) | `REGISTERS/TASKS.md:77` | \| ID canonico \| `TASK-0002` \| |
| index | `REGISTERS/TASKS.md:26` | \| `TASK-0002` \| `AEO-TASK-0002` \| Creacion \| Crear `PROJECT.json` y estructura documental \| `REQ-0001`, `REQ-0003`, `REQ-0004`, `REQ-0005`, `REQ-0006`, `REQ-0009`, `REQ-0010` \| Completed \| |
| reference | `REGISTERS/EVIDENCE.md:118` | **Relaciones:** `REQ-0001`, `REQ-0003`, `REQ-0009`, `TASK-0002`, `TASK-0004`. |
| reference | `REGISTERS/TASKS.md:26` | \| `TASK-0002` \| `AEO-TASK-0002` \| Creacion \| Crear `PROJECT.json` y estructura documental \| `REQ-0001`, `REQ-0003`, `REQ-0004`, `REQ-0005`, `REQ-0006`, `REQ-0009`, `REQ-0010` \| Completed \| |
| reference | `REGISTERS/TASKS.md:100` | \| Dependencias \| `TASK-0002` \| |
| reference | `REGISTERS/TASKS.md:119` | \| Dependencias \| `TASK-0002`, `TASK-0003` \| |
| reference | `REGISTERS/TRACEABILITY.md:23` | \| `AEO-REQ-0001` Seguimiento versionado \| `AEO-TASK-0001`, `AEO-TASK-0002`, `AEO-TASK-0009` \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0001`, `AEO-EVD-0002`, `AEO-EVD-0003`, `AEO-EVD-0007` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:25` | \| `AEO-REQ-0003` Trazabilidad \| `AEO-TASK-0002`, `AEO-TASK-0004` \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0003`, `AEO-EVD-0006`, `AEO-EVD-0009` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:26` | \| `AEO-REQ-0004` Memoria auxiliar \| `AEO-TASK-0002` \| `AEO-TASK-0005`, `AEO-TASK-0007` (D0, completado) \| `ADR-1001` \| `AEO-EVD-0004` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:27` | \| `AEO-REQ-0005` Gobernanza \| `AEO-TASK-0001`, `AEO-TASK-0002`, `AEO-TASK-0004`, `AEO-TASK-0025` (Blocked), `AEO-TASK-0026` (Completed) \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0001`, `AEO-EVD-0003`, `AEO-EVD-0011`, `AEO-EVD-0013` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:28` | \| `AEO-REQ-0006` Validacion MANAGED \| `AEO-TASK-0002`, `AEO-TASK-0003` \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0002`, `AEO-EVD-0006` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:29` | \| `AEO-REQ-0007` Clasificacion epistemica \| `AEO-TASK-0002` \| `AEO-TASK-0005`, `AEO-TASK-0007` (D0, completado) \| `ADR-1001` \| `AEO-EVD-0002`, `AEO-EVD-0004`, `AEO-EVD-0006` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:31` | \| `AEO-REQ-0009` Markdown-first \| `AEO-TASK-0002` \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0003`, `AEO-EVD-0006` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:32` | \| `AEO-REQ-0010` Descubribilidad \| `AEO-TASK-0002`, `AEO-TASK-0008` (propuesta) \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0001`, `AEO-EVD-0003` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:40` | - `TASK-0002` creo el manifiesto y la estructura documental, incluidos `GOVERNANCE/MEMORY_PROTOCOL.md` (`REQ-0004`), `GOVERNANCE/APPROVALS.md` y `GOVERNANCE/WORKFLOW.md` (`REQ-0005`), `REGISTERS/TRACEABILITY.md` (`REQ-0003`), `GOVERNANCE/VALIDATION.md` y `PROJECT.json` (`REQ-0006`) y `README.md`/`STATUS.md`/`CHARTER.md` (`REQ-0010`). |

### `TASK-0003` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/TASKS.md:92` | ## AEO-TASK-0003 — Ejecutar validacion MANAGED |
| field (canónica) | `REGISTERS/TASKS.md:96` | \| ID canonico \| `TASK-0003` \| |
| index | `REGISTERS/TASKS.md:27` | \| `TASK-0003` \| `AEO-TASK-0003` \| Verificacion \| Ejecutar validacion MANAGED \| `REQ-0006` \| Completed \| |
| reference | `REGISTERS/EVIDENCE.md:99` | **Relaciones:** `REQ-0001`, `REQ-0006`, `REQ-0007`, `TASK-0003`, `TASK-0005` (insumo de revision). |
| reference | `REGISTERS/TASKS.md:27` | \| `TASK-0003` \| `AEO-TASK-0003` \| Verificacion \| Ejecutar validacion MANAGED \| `REQ-0006` \| Completed \| |
| reference | `REGISTERS/TASKS.md:119` | \| Dependencias \| `TASK-0002`, `TASK-0003` \| |
| reference | `REGISTERS/TEST-STRATEGY.md:59` | \| `GAP-0004` Floor de versión \| `AEO-TASK-0006` (D0) \| `AEO-TASK-0003` (validación) \| `ADR-1001` \| `PROJECT.json`, `VERSION`, `SYSTEM.json` \| Verified (D0) \| |
| reference | `REGISTERS/TRACEABILITY.md:28` | \| `AEO-REQ-0006` Validacion MANAGED \| `AEO-TASK-0002`, `AEO-TASK-0003` \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0002`, `AEO-EVD-0006` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:41` | - `TASK-0003` ejecuto la validacion MANAGED y produjo `AEO-EVD-0002`. |

### `TASK-0004` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/TASKS.md:111` | ## AEO-TASK-0004 — Preparar sesion inicial y continuidad |
| field (canónica) | `REGISTERS/TASKS.md:115` | \| ID canonico \| `TASK-0004` \| |
| index | `REGISTERS/TASKS.md:28` | \| `TASK-0004` \| `AEO-TASK-0004` \| Preparacion \| Preparar sesion inicial, evidencia, autorizaciones y continuidad \| `REQ-0002`, `REQ-0003`, `REQ-0005` \| Completed \| |
| reference | `REGISTERS/EVIDENCE.md:118` | **Relaciones:** `REQ-0001`, `REQ-0003`, `REQ-0009`, `TASK-0002`, `TASK-0004`. |
| reference | `REGISTERS/TASKS.md:28` | \| `TASK-0004` \| `AEO-TASK-0004` \| Preparacion \| Preparar sesion inicial, evidencia, autorizaciones y continuidad \| `REQ-0002`, `REQ-0003`, `REQ-0005` \| Completed \| |
| reference | `REGISTERS/TASKS.md:138` | \| Dependencias \| `TASK-0001`..`TASK-0004` \| |
| reference | `REGISTERS/TRACEABILITY.md:24` | \| `AEO-REQ-0002` Continuidad \| `AEO-TASK-0004` \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0003` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:25` | \| `AEO-REQ-0003` Trazabilidad \| `AEO-TASK-0002`, `AEO-TASK-0004` \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0003`, `AEO-EVD-0006`, `AEO-EVD-0009` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:27` | \| `AEO-REQ-0005` Gobernanza \| `AEO-TASK-0001`, `AEO-TASK-0002`, `AEO-TASK-0004`, `AEO-TASK-0025` (Blocked), `AEO-TASK-0026` (Completed) \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0001`, `AEO-EVD-0003`, `AEO-EVD-0011`, `AEO-EVD-0013` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:42` | - `TASK-0004` preparo la sesion inicial y el registro de evidencia/autorizaciones (`REQ-0002`, `REQ-0003`, `REQ-0005`). |

### `TASK-0005` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/TASKS.md:130` | ## AEO-TASK-0005 — Revision del propietario sobre PRE-D0 |
| field (canónica) | `REGISTERS/TASKS.md:134` | \| ID canonico \| `TASK-0005` \| |
| index | `REGISTERS/TASKS.md:29` | \| `TASK-0005` \| `AEO-TASK-0005` \| Revision \| Revision del propietario sobre PRE-D0 \| `REQ-0001`..`REQ-0010` \| Completed \| |
| reference | `CHARTER.md:123` | **Alcance de `ADR-1001`:** la decision fundacional esta `Accepted` como decision de ubicacion, continuidad y enfoque Markdown-first. Eso no equivale a aprobar el paquete PRE-D0: la revision final del propietario (`TASK-0005`) es una puerta independiente y puede aprobar, corregir o rechazar el paquete. |
| reference | `DECISIONS/ADR-1001-documentation-continuity-foundation.md:126` | \| No aprueba \| El paquete PRE-D0 completo: la revision final es una puerta independiente (`TASK-0005`) \| |
| reference | `REGISTERS/EVIDENCE.md:99` | **Relaciones:** `REQ-0001`, `REQ-0006`, `REQ-0007`, `TASK-0003`, `TASK-0005` (insumo de revision). |
| reference | `REGISTERS/EVIDENCE.md:217` | **Relaciones:** `REQ-0003`, `REQ-0006`, `REQ-0007`, `REQ-0009`, `TASK-0005` (insumo de revision). |
| reference | `REGISTERS/EVIDENCE.md:291` | **Relaciones:** `REQ-0001`, `TASK-0005`, `TASK-0009`. |
| reference | `REGISTERS/TASKS.md:29` | \| `TASK-0005` \| `AEO-TASK-0005` \| Revision \| Revision del propietario sobre PRE-D0 \| `REQ-0001`..`REQ-0010` \| Completed \| |
| reference | `REGISTERS/TASKS.md:159` | \| Dependencias \| `TASK-0005` \| |
| reference | `REGISTERS/TASKS.md:199` | \| Dependencias \| `TASK-0005` \| |
| reference | `REGISTERS/TASKS.md:218` | \| Dependencias \| `TASK-0005` \| |
| reference | `REGISTERS/TASKS.md:235` | \| Dependencias \| `TASK-0005` \| |
| reference | `REGISTERS/TRACEABILITY.md:23` | \| `AEO-REQ-0001` Seguimiento versionado \| `AEO-TASK-0001`, `AEO-TASK-0002`, `AEO-TASK-0009` \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0001`, `AEO-EVD-0002`, `AEO-EVD-0003`, `AEO-EVD-0007` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:24` | \| `AEO-REQ-0002` Continuidad \| `AEO-TASK-0004` \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0003` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:25` | \| `AEO-REQ-0003` Trazabilidad \| `AEO-TASK-0002`, `AEO-TASK-0004` \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0003`, `AEO-EVD-0006`, `AEO-EVD-0009` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:26` | \| `AEO-REQ-0004` Memoria auxiliar \| `AEO-TASK-0002` \| `AEO-TASK-0005`, `AEO-TASK-0007` (D0, completado) \| `ADR-1001` \| `AEO-EVD-0004` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:27` | \| `AEO-REQ-0005` Gobernanza \| `AEO-TASK-0001`, `AEO-TASK-0002`, `AEO-TASK-0004`, `AEO-TASK-0025` (Blocked), `AEO-TASK-0026` (Completed) \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0001`, `AEO-EVD-0003`, `AEO-EVD-0011`, `AEO-EVD-0013` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:28` | \| `AEO-REQ-0006` Validacion MANAGED \| `AEO-TASK-0002`, `AEO-TASK-0003` \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0002`, `AEO-EVD-0006` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:29` | \| `AEO-REQ-0007` Clasificacion epistemica \| `AEO-TASK-0002` \| `AEO-TASK-0005`, `AEO-TASK-0007` (D0, completado) \| `ADR-1001` \| `AEO-EVD-0002`, `AEO-EVD-0004`, `AEO-EVD-0006` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:31` | \| `AEO-REQ-0009` Markdown-first \| `AEO-TASK-0002` \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0003`, `AEO-EVD-0006` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:32` | \| `AEO-REQ-0010` Descubribilidad \| `AEO-TASK-0002`, `AEO-TASK-0008` (propuesta) \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0001`, `AEO-EVD-0003` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:43` | - `TASK-0005` es la revision del propietario; se completo con la aprobacion del propietario del informe de auditoria post-merge y el patch de cierre el 2026-12-10, y el cierre formal del parche de cierre documental con el commit de cierre del parche. |
| reference | `REGISTERS/TRACEABILITY.md:79` | \| `REQ-0001`, `REQ-0003`, `REQ-0005`, `REQ-0007` \| Verificación y aprobación del propietario \| `TASK-0005` \| Propietario \| |
| reference | `REGISTERS/TRACEABILITY.md:80` | \| `REQ-0002` \| Cierre formal declarado 2026-12-10 sin memoria; no aplica confirmación de persistencia. Cerrado con el commit de cierre del parche documental. \| `TASK-0005` \| Propietario \| |
| reference | `REGISTERS/TRACEABILITY.md:82` | \| `REQ-0006` \| Aprobación del propietario sobre el requisito global; el criterio PASS ya está cumplido. \| `TASK-0005` \| Propietario \| |
| reference | `REGISTERS/TRACEABILITY.md:83` | \| `REQ-0009` \| Aprobación del propietario sobre el requisito global; los criterios 1-2 ya están cumplidos. \| `TASK-0005` \| Propietario \| |
| reference | `STATUS.md:80` | \| `AEO-TASK-0008` Resolver inconsistencia `DOCS/README.md` \| Proposed \| `TASK-0005` \| Documentation \| |

### `TASK-0006` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/TASKS.md:151` | ## AEO-TASK-0006 — Autorizar y planificar D0 |
| field (canónica) | `REGISTERS/TASKS.md:155` | \| ID canonico \| `TASK-0006` \| |
| index | `REGISTERS/TASKS.md:30` | \| `TASK-0006` \| `AEO-TASK-0006` \| Planificacion \| Autorizar y planificar D0 \| `REQ-0008` \| Completed \| |
| reference | `REGISTERS/TASKS.md:30` | \| `TASK-0006` \| `AEO-TASK-0006` \| Planificacion \| Autorizar y planificar D0 \| `REQ-0008` \| Completed \| |
| reference | `REGISTERS/TASKS.md:180` | \| Dependencias \| `TASK-0006` \| |
| reference | `REGISTERS/TEST-STRATEGY.md:59` | \| `GAP-0004` Floor de versión \| `AEO-TASK-0006` (D0) \| `AEO-TASK-0003` (validación) \| `ADR-1001` \| `PROJECT.json`, `VERSION`, `SYSTEM.json` \| Verified (D0) \| |
| reference | `REGISTERS/TRACEABILITY.md:30` | \| `AEO-REQ-0008` Deuda de memoria D0 \| `AEO-TASK-0006` (propuesta) \| `AEO-TASK-0007` (D0, completado) \| `ADR-1001` \| `AEO-EVD-0004` \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:81` | \| `REQ-0004`, `REQ-0008` \| Revalidación completada en D0 (`AEO-EVD-0004`: 17 hallazgos, 8 VERIFIED y 9 REPORTED); falta aprobación del propietario y reconciliar `TASK-0006`/`TASK-0007` en `TASKS.md`. \| `TASK-0007` (D0) \| Propietario / Analyst \| |
| reference | `STATUS.md:84` | `TASK-0006` y `TASK-0007` quedaron `Completed` con la entrega D0 (`be854d7`, `AEO-EVD-0004`). `TASK-0010` a `TASK-0022` quedaron `Completed` con la entrega D1 (`ef5f4ae`). `TASK-0023` quedó `Completed` como ejecución histórica del piloto (no aprobado; `P0.1-5`, `P0.1-8` y `P0.1-12` sin reclasificar; `P0.1-7` PARTIAL). `TASK-0024` está `Completed` (evidencia `AEO-EVD-0009` y `AEO-EVD-0010`; CORRECTION_REVIEW=PASS). `TASK-0026` está `Completed` (cierre técnico/documental de D2-P0.1; `AEO-EVD-0011` registrada; commit local de cierre `ea8acd4`). `TASK-0027` está `Proposed` (declarar profiles.work y revisar ceremonia; `REQ-0005`; perfil ausente y early return de `se ceremony`, sin inventar campos). `TASK-0028` está `Completed` (implementación local `se audit ids` como `DECLARED_SUPPORT`; evidencia `AEO-EVD-0012` registrada por Analyst; autorización del propietario cubrió implementación local; vía `DECLARED_SUPPORT` no exige ADR ni VERSION). `TASK-0025` está `Blocked` por la decisión pendiente sobre el destino de `6c9a87b` y el merge del PR #128; push y PR ya fueron autorizados y ejecutados, el merge no. |

### `TASK-0007` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/TASKS.md:172` | ## AEO-TASK-0007 — Revalidar auditoria de memoria en D0 |
| field (canónica) | `REGISTERS/TASKS.md:176` | \| ID canonico \| `TASK-0007` \| |
| index | `REGISTERS/TASKS.md:31` | \| `TASK-0007` \| `AEO-TASK-0007` \| Verificacion \| Revalidar auditoria de memoria en D0 \| `REQ-0004`, `REQ-0008` \| Completed \| |
| reference | `GOVERNANCE/MEMORY_PROTOCOL.md:34` | Estas limitaciones se conservan como `REPORTED` hasta su revalidacion en D0 (`AEO-EVD-0004`, `AEO-TASK-0007`). |
| reference | `REGISTERS/EVIDENCE.md:131` | \| Revalidacion \| D0 (`AEO-TASK-0007`) \| |
| reference | `REGISTERS/EVIDENCE.md:157` | **Relaciones:** `REQ-0004`, `REQ-0007`, `REQ-0008`, `TASK-0007`. |
| reference | `REGISTERS/EVIDENCE.md:342` | **Relaciones:** `REQ-0004` (memoria auxiliar subordinada), `TASK-0007` (revalidacion de memoria en D0). |
| reference | `REGISTERS/TASKS.md:31` | \| `TASK-0007` \| `AEO-TASK-0007` \| Verificacion \| Revalidar auditoria de memoria en D0 \| `REQ-0004`, `REQ-0008` \| Completed \| |
| reference | `REGISTERS/TRACEABILITY.md:26` | \| `AEO-REQ-0004` Memoria auxiliar \| `AEO-TASK-0002` \| `AEO-TASK-0005`, `AEO-TASK-0007` (D0, completado) \| `ADR-1001` \| `AEO-EVD-0004` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:29` | \| `AEO-REQ-0007` Clasificacion epistemica \| `AEO-TASK-0002` \| `AEO-TASK-0005`, `AEO-TASK-0007` (D0, completado) \| `ADR-1001` \| `AEO-EVD-0002`, `AEO-EVD-0004`, `AEO-EVD-0006` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:30` | \| `AEO-REQ-0008` Deuda de memoria D0 \| `AEO-TASK-0006` (propuesta) \| `AEO-TASK-0007` (D0, completado) \| `ADR-1001` \| `AEO-EVD-0004` \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:45` | - `TASK-0007` se completo en D0 con `AEO-EVD-0004` revalidado (17 hallazgos, 8 VERIFIED, 9 REPORTED). `TASK-0008` sigue `Proposed`; sus columnas no se rellenan con trabajo no ejecutado. |
| reference | `REGISTERS/TRACEABILITY.md:81` | \| `REQ-0004`, `REQ-0008` \| Revalidación completada en D0 (`AEO-EVD-0004`: 17 hallazgos, 8 VERIFIED y 9 REPORTED); falta aprobación del propietario y reconciliar `TASK-0006`/`TASK-0007` en `TASKS.md`. \| `TASK-0007` (D0) \| Propietario / Analyst \| |
| reference | `REGISTERS/TRACEABILITY.md:81` | \| `REQ-0004`, `REQ-0008` \| Revalidación completada en D0 (`AEO-EVD-0004`: 17 hallazgos, 8 VERIFIED y 9 REPORTED); falta aprobación del propietario y reconciliar `TASK-0006`/`TASK-0007` en `TASKS.md`. \| `TASK-0007` (D0) \| Propietario / Analyst \| |
| reference | `REGISTERS/TRACEABILITY.md:101` | - D0: `TASK-0007` → revalidacion de memoria (`AEO-EVD-0004`, 17 hallazgos: 8 VERIFIED y 9 REPORTED); `REQ-0004` y `REQ-0008` dejan de estar bloqueados por D0. |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:52` | \| Auditoria de memoria (17 hallazgos) \| Revalidar contra codigo y pruebas en D0 (`TASK-0007`) \| REPORTED \| |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:96` | 2. Revalidacion en D0 de los 17 hallazgos de memoria (`TASK-0007`, Proposed). |
| reference | `SESSIONS/AEO-SES-0001.md:123` | 2. Revalidacion de la auditoria de memoria en D0 (`TASK-0007`). |
| reference | `SESSIONS/AEO-SES-D0-0001.md:147` | - `REGISTERS/TASKS.md` (`TASK-0007`, `TASK-0008`) |
| reference | `STATUS.md:84` | `TASK-0006` y `TASK-0007` quedaron `Completed` con la entrega D0 (`be854d7`, `AEO-EVD-0004`). `TASK-0010` a `TASK-0022` quedaron `Completed` con la entrega D1 (`ef5f4ae`). `TASK-0023` quedó `Completed` como ejecución histórica del piloto (no aprobado; `P0.1-5`, `P0.1-8` y `P0.1-12` sin reclasificar; `P0.1-7` PARTIAL). `TASK-0024` está `Completed` (evidencia `AEO-EVD-0009` y `AEO-EVD-0010`; CORRECTION_REVIEW=PASS). `TASK-0026` está `Completed` (cierre técnico/documental de D2-P0.1; `AEO-EVD-0011` registrada; commit local de cierre `ea8acd4`). `TASK-0027` está `Proposed` (declarar profiles.work y revisar ceremonia; `REQ-0005`; perfil ausente y early return de `se ceremony`, sin inventar campos). `TASK-0028` está `Completed` (implementación local `se audit ids` como `DECLARED_SUPPORT`; evidencia `AEO-EVD-0012` registrada por Analyst; autorización del propietario cubrió implementación local; vía `DECLARED_SUPPORT` no exige ADR ni VERSION). `TASK-0025` está `Blocked` por la decisión pendiente sobre el destino de `6c9a87b` y el merge del PR #128; push y PR ya fueron autorizados y ejecutados, el merge no. |

### `TASK-0008` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/TASKS.md:191` | ## AEO-TASK-0008 — Resolver inconsistencia de `DOCS/README.md` |
| field (canónica) | `REGISTERS/TASKS.md:195` | \| ID canonico \| `TASK-0008` \| |
| index | `REGISTERS/TASKS.md:32` | \| `TASK-0008` \| `AEO-TASK-0008` \| Creacion \| Resolver inconsistencia de `DOCS/README.md` \| `REQ-0010` \| Proposed \| |
| reference | `ARCHITECTURE/AS_IS.md:111` | ## 8. Inconsistencia DOCS/README.md (TASK-0008, REQ-0010) |
| reference | `DECISIONS/ADR-1001-documentation-continuity-foundation.md:66` | 9. **Sin modificar `DOCS/README.md`:** la inconsistencia se registra como deuda (`AEO-RSK-0003`, `TASK-0008`). |
| reference | `REGISTERS/TASKS.md:32` | \| `TASK-0008` \| `AEO-TASK-0008` \| Creacion \| Resolver inconsistencia de `DOCS/README.md` \| `REQ-0010` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:57` | \| `GAP-0001` Descubribilidad DOCS/README.md \| `AEO-TASK-0008` \| `AEO-TASK-0008` \| `TASK-0008` \| `DOCS/README.md` (excepción documentada) \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:57` | \| `GAP-0001` Descubribilidad DOCS/README.md \| `AEO-TASK-0008` \| `AEO-TASK-0008` \| `TASK-0008` \| `DOCS/README.md` (excepción documentada) \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:57` | \| `GAP-0001` Descubribilidad DOCS/README.md \| `AEO-TASK-0008` \| `AEO-TASK-0008` \| `TASK-0008` \| `DOCS/README.md` (excepción documentada) \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:32` | \| `AEO-REQ-0010` Descubribilidad \| `AEO-TASK-0002`, `AEO-TASK-0008` (propuesta) \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0001`, `AEO-EVD-0003` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:45` | - `TASK-0007` se completo en D0 con `AEO-EVD-0004` revalidado (17 hallazgos, 8 VERIFIED, 9 REPORTED). `TASK-0008` sigue `Proposed`; sus columnas no se rellenan con trabajo no ejecutado. |
| reference | `REGISTERS/TRACEABILITY.md:84` | \| `REQ-0010` \| Enlace o excepción documentada en `DOCS/README.md` \| `TASK-0008` \| Documentation \| |
| reference | `REGISTERS/TRACEABILITY.md:93` | \| `REQ-0010` → enlace desde `DOCS/README.md` \| Pendiente \| `TASK-0008` `Proposed`; modificar `DOCS/README.md` no esta autorizado \| |
| reference | `REGISTERS/TRACEABILITY.md:94` | \| `TASK-0008` → evidencia \| Vacio \| Tarea propuesta sin ejecucion \| |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:97` | 3. Decision sobre `DOCS/README.md` (`TASK-0008`, Proposed; modificar no esta autorizado). |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:132` | \| `AEO-RSK-0003` Inconsistencia de `DOCS/README.md` \| Medium \| `TASK-0008` con autorizacion separada \| |
| reference | `SESSIONS/AEO-SES-0001-CONTINUITY.md:195` | 3. ¿Autoriza la correccion de `DOCS/README.md` (`TASK-0008`) o mantiene la excepcion documentada? |
| reference | `SESSIONS/AEO-SES-0001.md:122` | 1. Decision sobre la deuda de `DOCS/README.md` (`TASK-0008`). |
| reference | `SESSIONS/AEO-SES-D0-0001-CONTINUITY.md:168` | 4. ¿Autoriza la corrección de `DOCS/README.md` (`TASK-0008`) o mantiene la excepción documentada? |
| reference | `SESSIONS/AEO-SES-D0-0001.md:147` | - `REGISTERS/TASKS.md` (`TASK-0007`, `TASK-0008`) |
| reference | `STATUS.md:80` | \| `AEO-TASK-0008` Resolver inconsistencia `DOCS/README.md` \| Proposed \| `TASK-0005` \| Documentation \| |

### `TASK-0009` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/TASKS.md:210` | ## AEO-TASK-0009 — Commit / publicacion de PRE-D0 |
| field (canónica) | `REGISTERS/TASKS.md:214` | \| ID canonico \| `TASK-0009` \| |
| index | `REGISTERS/TASKS.md:33` | \| `TASK-0009` \| `AEO-TASK-0009` \| Publicacion \| Commit / publicacion de PRE-D0 \| `REQ-0001` \| Completed \| |
| reference | `DECISIONS/ADR-1001-documentation-continuity-foundation.md:134` | - Tareas: `AEO-TASK-0001`..`AEO-TASK-0009`. |
| reference | `REGISTERS/EVIDENCE.md:291` | **Relaciones:** `REQ-0001`, `TASK-0005`, `TASK-0009`. |
| reference | `REGISTERS/TASKS.md:33` | \| `TASK-0009` \| `AEO-TASK-0009` \| Publicacion \| Commit / publicacion de PRE-D0 \| `REQ-0001` \| Completed \| |
| reference | `REGISTERS/TRACEABILITY.md:23` | \| `AEO-REQ-0001` Seguimiento versionado \| `AEO-TASK-0001`, `AEO-TASK-0002`, `AEO-TASK-0009` \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0001`, `AEO-EVD-0002`, `AEO-EVD-0003`, `AEO-EVD-0007` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:44` | - `TASK-0009` fue la publicacion de PRE-D0; se completo con commit `6677723`, push, PR #127 y merge `b364929`; evidencia `AEO-EVD-0007`. No se reescribieron commits. |
| reference | `REGISTERS/TRACEABILITY.md:100` | - 2026-12-10: `REQ-0002` → cierre formal (sesion cerrada sin memoria; `AEO-SES-0001` y `AEO-EVD-0007`); `TASK-0009` → evidencia (`AEO-EVD-0007`). |

### `TASK-0010` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/TASKS.md:227` | ## AEO-TASK-0010 — Autorizar y planificar D1 |
| field (canónica) | `REGISTERS/TASKS.md:231` | \| ID canonico \| `TASK-0010` \| |
| index | `REGISTERS/TASKS.md:34` | \| `TASK-0010` \| `AEO-TASK-0010` \| Planificacion \| Autorizar y planificar D1 \| `REQ-0011`, `REQ-0012` \| Completed \| |
| reference | `REGISTERS/TASKS.md:34` | \| `TASK-0010` \| `AEO-TASK-0010` \| Planificacion \| Autorizar y planificar D1 \| `REQ-0011`, `REQ-0012` \| Completed \| |
| reference | `REGISTERS/TASKS.md:254` | \| Dependencias \| `TASK-0010` \| |
| reference | `REGISTERS/TASKS.md:482` | \| Dependencias \| `TASK-0010`..`TASK-0022` \| |
| reference | `REGISTERS/TRACEABILITY.md:33` | \| `AEO-REQ-0011` Arquitectura objetivo \| `AEO-TASK-0010` (planificación), `AEO-TASK-0011`, `AEO-TASK-0012`, `AEO-TASK-0013`, `AEO-TASK-0014`, `AEO-TASK-0015`, `AEO-TASK-0016`, `AEO-TASK-0017`, `AEO-TASK-0018`, `AEO-TASK-0019` \| `AEO-TASK-0019` (ADRs; aprobación del propietario pendiente) \| `ADR-1002` (propuesta) \| `ARCHITECTURE/TO_BE.md`, `ARCHITECTURE/COMPONENTS.md`, `ARCHITECTURE/FLOWS.md`, `ARCHITECTURE/MEMORY.md`, `ARCHITECTURE/ORCHESTRATION.md`, `ARCHITECTURE/OBSERVABILITY.md`, `ARCHITECTURE/GOVERNANCE.md`, `ARCHITECTURE/INTEGRATION.md`, `DECISIONS/ADR-1002`..`ADR-1005`, commit `ef5f4ae` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:46` | - `TASK-0010` a `TASK-0022` se completaron con el cierre de D1 (`ef5f4ae`): arquitectura objetivo, documentos C1-C9, `ADR-1002` a `ADR-1005`, `SDD-P0`, backlog P0 y estrategia de pruebas. Las ADRs siguen `Proposed`; la aprobación del propietario está pendiente. |
| reference | `REGISTERS/TRACEABILITY.md:102` | - D1: `TASK-0010`..`TASK-0022` → `Completed` con commit `ef5f4ae` y documentos D1; `REQ-0011`..`REQ-0013` quedan a la espera de aprobacion del propietario. |
| reference | `SESSIONS/AEO-SES-D1-0001-CONTINUITY.md:40` | \| `TASKS.md` actualizado: TASK-0010 a 0022 \| D1-7 \| DESIGN-ONLY \| |
| reference | `SESSIONS/AEO-SES-D1-0001.md:41` | \| D1-7 \| Actualización de `REGISTERS/TASKS.md`: TASK-0010 a TASK-0022 con fichas de detalle \| Completado \| |
| reference | `SESSIONS/AEO-SES-D1-0001.md:71` | - `REGISTERS/TASKS.md`: TASK-0010 a TASK-0022 |
| reference | `SESSIONS/AEO-SES-D1-0001.md:169` | - `REGISTERS/TASKS.md` (`TASK-0010` a `TASK-0022`) |
| reference | `STATUS.md:84` | `TASK-0006` y `TASK-0007` quedaron `Completed` con la entrega D0 (`be854d7`, `AEO-EVD-0004`). `TASK-0010` a `TASK-0022` quedaron `Completed` con la entrega D1 (`ef5f4ae`). `TASK-0023` quedó `Completed` como ejecución histórica del piloto (no aprobado; `P0.1-5`, `P0.1-8` y `P0.1-12` sin reclasificar; `P0.1-7` PARTIAL). `TASK-0024` está `Completed` (evidencia `AEO-EVD-0009` y `AEO-EVD-0010`; CORRECTION_REVIEW=PASS). `TASK-0026` está `Completed` (cierre técnico/documental de D2-P0.1; `AEO-EVD-0011` registrada; commit local de cierre `ea8acd4`). `TASK-0027` está `Proposed` (declarar profiles.work y revisar ceremonia; `REQ-0005`; perfil ausente y early return de `se ceremony`, sin inventar campos). `TASK-0028` está `Completed` (implementación local `se audit ids` como `DECLARED_SUPPORT`; evidencia `AEO-EVD-0012` registrada por Analyst; autorización del propietario cubrió implementación local; vía `DECLARED_SUPPORT` no exige ADR ni VERSION). `TASK-0025` está `Blocked` por la decisión pendiente sobre el destino de `6c9a87b` y el merge del PR #128; push y PR ya fueron autorizados y ejecutados, el merge no. |
| reference | `STATUS.md:142` | 4. Revisar `REGISTERS/TASKS.md` (REGISTERS/TASKS.md) (`TASK-0010`..`TASK-0028`) y `REGISTERS/TRACEABILITY.md` (REGISTERS/TRACEABILITY.md). |

### `TASK-0011` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/TASKS.md:246` | ## AEO-TASK-0011 — Diseño arquitectura objetivo (TO_BE) |
| field (canónica) | `REGISTERS/TASKS.md:250` | \| ID canonico \| `TASK-0011` \| |
| index | `REGISTERS/TASKS.md:35` | \| `TASK-0011` \| `AEO-TASK-0011` \| Creacion \| Diseno arquitectura objetivo (TO_BE) \| `REQ-0011` \| Completed \| |
| reference | `REGISTERS/TASKS.md:35` | \| `TASK-0011` \| `AEO-TASK-0011` \| Creacion \| Diseno arquitectura objetivo (TO_BE) \| `REQ-0011` \| Completed \| |
| reference | `REGISTERS/TASKS.md:273` | \| Dependencias \| `TASK-0011` \| |
| reference | `REGISTERS/TASKS.md:311` | \| Dependencias \| `TASK-0011` \| |
| reference | `REGISTERS/TASKS.md:368` | \| Dependencias \| `TASK-0011` \| |
| reference | `REGISTERS/TASKS.md:406` | \| Dependencias \| `TASK-0011` \| |
| reference | `REGISTERS/TASKS.md:425` | \| Dependencias \| `TASK-0011`, `TASK-0012` \| |
| reference | `REGISTERS/TASKS.md:463` | \| Dependencias \| `TASK-0011` \| |
| reference | `REGISTERS/TEST-STRATEGY.md:54` | \| `REQ-0011` Arquitectura objetivo \| `AEO-TASK-0011` (TO_BE) \| `AEO-TASK-0019` (ADR-1002) \| `ADR-1002` \| `ARCHITECTURE/TO_BE.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:58` | \| `GAP-0003` Markdown-first no validado \| `AEO-TASK-0011` \| `AEO-TASK-0019` (ADR-1002) \| `ADR-1002` \| `ARCHITECTURE/TO_BE.md` \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:33` | \| `AEO-REQ-0011` Arquitectura objetivo \| `AEO-TASK-0010` (planificación), `AEO-TASK-0011`, `AEO-TASK-0012`, `AEO-TASK-0013`, `AEO-TASK-0014`, `AEO-TASK-0015`, `AEO-TASK-0016`, `AEO-TASK-0017`, `AEO-TASK-0018`, `AEO-TASK-0019` \| `AEO-TASK-0019` (ADRs; aprobación del propietario pendiente) \| `ADR-1002` (propuesta) \| `ARCHITECTURE/TO_BE.md`, `ARCHITECTURE/COMPONENTS.md`, `ARCHITECTURE/FLOWS.md`, `ARCHITECTURE/MEMORY.md`, `ARCHITECTURE/ORCHESTRATION.md`, `ARCHITECTURE/OBSERVABILITY.md`, `ARCHITECTURE/GOVERNANCE.md`, `ARCHITECTURE/INTEGRATION.md`, `DECISIONS/ADR-1002`..`ADR-1005`, commit `ef5f4ae` \| In Progress \| |

### `TASK-0012` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/TASKS.md:265` | ## AEO-TASK-0012 — Modelo lógico de componentes y responsabilidades |
| field (canónica) | `REGISTERS/TASKS.md:269` | \| ID canonico \| `TASK-0012` \| |
| index | `REGISTERS/TASKS.md:36` | \| `TASK-0012` \| `AEO-TASK-0012` \| Creacion \| Modelo lógico de componentes y responsabilidades \| `REQ-0011` \| Completed \| |
| reference | `REGISTERS/TASKS.md:36` | \| `TASK-0012` \| `AEO-TASK-0012` \| Creacion \| Modelo lógico de componentes y responsabilidades \| `REQ-0011` \| Completed \| |
| reference | `REGISTERS/TASKS.md:292` | \| Dependencias \| `TASK-0012` \| |
| reference | `REGISTERS/TASKS.md:330` | \| Dependencias \| `TASK-0012` \| |
| reference | `REGISTERS/TASKS.md:349` | \| Dependencias \| `TASK-0012` \| |
| reference | `REGISTERS/TASKS.md:387` | \| Dependencias \| `TASK-0012` \| |
| reference | `REGISTERS/TASKS.md:425` | \| Dependencias \| `TASK-0011`, `TASK-0012` \| |
| reference | `REGISTERS/TRACEABILITY.md:33` | \| `AEO-REQ-0011` Arquitectura objetivo \| `AEO-TASK-0010` (planificación), `AEO-TASK-0011`, `AEO-TASK-0012`, `AEO-TASK-0013`, `AEO-TASK-0014`, `AEO-TASK-0015`, `AEO-TASK-0016`, `AEO-TASK-0017`, `AEO-TASK-0018`, `AEO-TASK-0019` \| `AEO-TASK-0019` (ADRs; aprobación del propietario pendiente) \| `ADR-1002` (propuesta) \| `ARCHITECTURE/TO_BE.md`, `ARCHITECTURE/COMPONENTS.md`, `ARCHITECTURE/FLOWS.md`, `ARCHITECTURE/MEMORY.md`, `ARCHITECTURE/ORCHESTRATION.md`, `ARCHITECTURE/OBSERVABILITY.md`, `ARCHITECTURE/GOVERNANCE.md`, `ARCHITECTURE/INTEGRATION.md`, `DECISIONS/ADR-1002`..`ADR-1005`, commit `ef5f4ae` \| In Progress \| |

### `TASK-0013` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/TASKS.md:284` | ## AEO-TASK-0013 — Flujos de datos y secuencias de ejecución |
| field (canónica) | `REGISTERS/TASKS.md:288` | \| ID canonico \| `TASK-0013` \| |
| index | `REGISTERS/TASKS.md:37` | \| `TASK-0013` \| `AEO-TASK-0013` \| Creacion \| Flujos de datos y secuencias de ejecución \| `REQ-0011` \| Completed \| |
| reference | `REGISTERS/TASKS.md:37` | \| `TASK-0013` \| `AEO-TASK-0013` \| Creacion \| Flujos de datos y secuencias de ejecución \| `REQ-0011` \| Completed \| |
| reference | `REGISTERS/TRACEABILITY.md:33` | \| `AEO-REQ-0011` Arquitectura objetivo \| `AEO-TASK-0010` (planificación), `AEO-TASK-0011`, `AEO-TASK-0012`, `AEO-TASK-0013`, `AEO-TASK-0014`, `AEO-TASK-0015`, `AEO-TASK-0016`, `AEO-TASK-0017`, `AEO-TASK-0018`, `AEO-TASK-0019` \| `AEO-TASK-0019` (ADRs; aprobación del propietario pendiente) \| `ADR-1002` (propuesta) \| `ARCHITECTURE/TO_BE.md`, `ARCHITECTURE/COMPONENTS.md`, `ARCHITECTURE/FLOWS.md`, `ARCHITECTURE/MEMORY.md`, `ARCHITECTURE/ORCHESTRATION.md`, `ARCHITECTURE/OBSERVABILITY.md`, `ARCHITECTURE/GOVERNANCE.md`, `ARCHITECTURE/INTEGRATION.md`, `DECISIONS/ADR-1002`..`ADR-1005`, commit `ef5f4ae` \| In Progress \| |

### `TASK-0014` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/TASKS.md:303` | ## AEO-TASK-0014 — Modelo de contexto y memoria |
| field (canónica) | `REGISTERS/TASKS.md:307` | \| ID canonico \| `TASK-0014` \| |
| index | `REGISTERS/TASKS.md:38` | \| `TASK-0014` \| `AEO-TASK-0014` \| Creacion \| Modelo de contexto y memoria \| `REQ-0004`, `REQ-0011` \| Completed \| |
| reference | `REGISTERS/TASKS.md:38` | \| `TASK-0014` \| `AEO-TASK-0014` \| Creacion \| Modelo de contexto y memoria \| `REQ-0004`, `REQ-0011` \| Completed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:61` | \| `GAP-0005` Memoria no versionada con limitaciones (17 hallazgos `REPORTED`) \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md`, `REGISTERS/EVIDENCE.md` (`AEO-EVD-0004`) \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:62` | \| `GAP-0006` `--scope` no enruta ni filtra stores \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:63` | \| `GAP-0007` `--supersedes` aceptado pero no crea relación \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:64` | \| `GAP-0008` `--related` no crea relación bidireccional \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:65` | \| `GAP-0009` `update`, `link`, `supersede`, `gc` no emiten eventos de ledger \| `AEO-TASK-0014`, `AEO-TASK-0016` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:66` | \| `GAP-0010` `gc` puede borrar físicamente \| `AEO-TASK-0014`, `AEO-TASK-0017` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md`, `ARCHITECTURE/GOVERNANCE.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:67` | \| `GAP-0011` MCP de memoria no resuelve ruta AEO \| `AEO-TASK-0014`, `AEO-TASK-0018` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003`, `ADR-1004` \| `ARCHITECTURE/MEMORY.md`, `ARCHITECTURE/INTEGRATION.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:68` | \| `GAP-0012` Comandos de memoria inician store global en lectura \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:69` | \| `GAP-0013` `memory get` no requiere `--project` \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:70` | \| `GAP-0014` `query.schema.json` no incluye tipos `session` ni `prompt` \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md`, `SCHEMAS/memory/query.schema.json` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:71` | \| `GAP-0015` `result.schema.json` diferencias respecto a salidas del engine \| `AEO-TASK-0014`, `AEO-TASK-0022` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md`, `SCHEMAS/memory/result.schema.json` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:73` | \| `GAP-0017` `memory_search`/`memory_save` de MCP con limitaciones \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:74` | \| `GAP-0018` Conflictos de `memory add` pueden producir errores \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:76` | \| `GAP-0020` `ttl_days` no completamente expuesto \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:77` | \| `GAP-0021` Los tags pueden actualizarse por `topic_key` \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:33` | \| `AEO-REQ-0011` Arquitectura objetivo \| `AEO-TASK-0010` (planificación), `AEO-TASK-0011`, `AEO-TASK-0012`, `AEO-TASK-0013`, `AEO-TASK-0014`, `AEO-TASK-0015`, `AEO-TASK-0016`, `AEO-TASK-0017`, `AEO-TASK-0018`, `AEO-TASK-0019` \| `AEO-TASK-0019` (ADRs; aprobación del propietario pendiente) \| `ADR-1002` (propuesta) \| `ARCHITECTURE/TO_BE.md`, `ARCHITECTURE/COMPONENTS.md`, `ARCHITECTURE/FLOWS.md`, `ARCHITECTURE/MEMORY.md`, `ARCHITECTURE/ORCHESTRATION.md`, `ARCHITECTURE/OBSERVABILITY.md`, `ARCHITECTURE/GOVERNANCE.md`, `ARCHITECTURE/INTEGRATION.md`, `DECISIONS/ADR-1002`..`ADR-1005`, commit `ef5f4ae` \| In Progress \| |

### `TASK-0015` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/TASKS.md:322` | ## AEO-TASK-0015 — Modelo de orquestación y selección de agentes |
| field (canónica) | `REGISTERS/TASKS.md:326` | \| ID canonico \| `TASK-0015` \| |
| index | `REGISTERS/TASKS.md:39` | \| `TASK-0015` \| `AEO-TASK-0015` \| Creacion \| Modelo de orquestación y selección de agentes \| `REQ-0011` \| Completed \| |
| reference | `REGISTERS/TASKS.md:39` | \| `TASK-0015` \| `AEO-TASK-0015` \| Creacion \| Modelo de orquestación y selección de agentes \| `REQ-0011` \| Completed \| |
| reference | `REGISTERS/TRACEABILITY.md:33` | \| `AEO-REQ-0011` Arquitectura objetivo \| `AEO-TASK-0010` (planificación), `AEO-TASK-0011`, `AEO-TASK-0012`, `AEO-TASK-0013`, `AEO-TASK-0014`, `AEO-TASK-0015`, `AEO-TASK-0016`, `AEO-TASK-0017`, `AEO-TASK-0018`, `AEO-TASK-0019` \| `AEO-TASK-0019` (ADRs; aprobación del propietario pendiente) \| `ADR-1002` (propuesta) \| `ARCHITECTURE/TO_BE.md`, `ARCHITECTURE/COMPONENTS.md`, `ARCHITECTURE/FLOWS.md`, `ARCHITECTURE/MEMORY.md`, `ARCHITECTURE/ORCHESTRATION.md`, `ARCHITECTURE/OBSERVABILITY.md`, `ARCHITECTURE/GOVERNANCE.md`, `ARCHITECTURE/INTEGRATION.md`, `DECISIONS/ADR-1002`..`ADR-1005`, commit `ef5f4ae` \| In Progress \| |

### `TASK-0016` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/TASKS.md:341` | ## AEO-TASK-0016 — Modelo de observabilidad, evaluación y aprendizaje |
| field (canónica) | `REGISTERS/TASKS.md:345` | \| ID canonico \| `TASK-0016` \| |
| index | `REGISTERS/TASKS.md:40` | \| `TASK-0016` \| `AEO-TASK-0016` \| Creacion \| Modelo de observabilidad, evaluación y aprendizaje \| `REQ-0011` \| Completed \| |
| reference | `REGISTERS/TASKS.md:40` | \| `TASK-0016` \| `AEO-TASK-0016` \| Creacion \| Modelo de observabilidad, evaluación y aprendizaje \| `REQ-0011` \| Completed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:65` | \| `GAP-0009` `update`, `link`, `supersede`, `gc` no emiten eventos de ledger \| `AEO-TASK-0014`, `AEO-TASK-0016` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:72` | \| `GAP-0016` Builders de auditoría pueden carecer de integración \| `AEO-TASK-0016`, `AEO-TASK-0019` \| `AEO-TASK-0022` (pruebas) \| `ADR-1002`, `ADR-1003` \| `ARCHITECTURE/OBSERVABILITY.md`, `SCHEMAS/memory/audit.v1.schema.json` \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:33` | \| `AEO-REQ-0011` Arquitectura objetivo \| `AEO-TASK-0010` (planificación), `AEO-TASK-0011`, `AEO-TASK-0012`, `AEO-TASK-0013`, `AEO-TASK-0014`, `AEO-TASK-0015`, `AEO-TASK-0016`, `AEO-TASK-0017`, `AEO-TASK-0018`, `AEO-TASK-0019` \| `AEO-TASK-0019` (ADRs; aprobación del propietario pendiente) \| `ADR-1002` (propuesta) \| `ARCHITECTURE/TO_BE.md`, `ARCHITECTURE/COMPONENTS.md`, `ARCHITECTURE/FLOWS.md`, `ARCHITECTURE/MEMORY.md`, `ARCHITECTURE/ORCHESTRATION.md`, `ARCHITECTURE/OBSERVABILITY.md`, `ARCHITECTURE/GOVERNANCE.md`, `ARCHITECTURE/INTEGRATION.md`, `DECISIONS/ADR-1002`..`ADR-1005`, commit `ef5f4ae` \| In Progress \| |

### `TASK-0017` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/TASKS.md:360` | ## AEO-TASK-0017 — Modelo de permisos, aprobaciones y gobernanza |
| field (canónica) | `REGISTERS/TASKS.md:364` | \| ID canonico \| `TASK-0017` \| |
| index | `REGISTERS/TASKS.md:41` | \| `TASK-0017` \| `AEO-TASK-0017` \| Creacion \| Modelo de permisos, aprobaciones y gobernanza \| `REQ-0005`, `REQ-0011` \| Completed \| |
| reference | `REGISTERS/TASKS.md:41` | \| `TASK-0017` \| `AEO-TASK-0017` \| Creacion \| Modelo de permisos, aprobaciones y gobernanza \| `REQ-0005`, `REQ-0011` \| Completed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:66` | \| `GAP-0010` `gc` puede borrar físicamente \| `AEO-TASK-0014`, `AEO-TASK-0017` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md`, `ARCHITECTURE/GOVERNANCE.md` \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:33` | \| `AEO-REQ-0011` Arquitectura objetivo \| `AEO-TASK-0010` (planificación), `AEO-TASK-0011`, `AEO-TASK-0012`, `AEO-TASK-0013`, `AEO-TASK-0014`, `AEO-TASK-0015`, `AEO-TASK-0016`, `AEO-TASK-0017`, `AEO-TASK-0018`, `AEO-TASK-0019` \| `AEO-TASK-0019` (ADRs; aprobación del propietario pendiente) \| `ADR-1002` (propuesta) \| `ARCHITECTURE/TO_BE.md`, `ARCHITECTURE/COMPONENTS.md`, `ARCHITECTURE/FLOWS.md`, `ARCHITECTURE/MEMORY.md`, `ARCHITECTURE/ORCHESTRATION.md`, `ARCHITECTURE/OBSERVABILITY.md`, `ARCHITECTURE/GOVERNANCE.md`, `ARCHITECTURE/INTEGRATION.md`, `DECISIONS/ADR-1002`..`ADR-1005`, commit `ef5f4ae` \| In Progress \| |

### `TASK-0018` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/TASKS.md:379` | ## AEO-TASK-0018 — Estrategia de integración con OpenCode y otros harnesses |
| field (canónica) | `REGISTERS/TASKS.md:383` | \| ID canonico \| `TASK-0018` \| |
| index | `REGISTERS/TASKS.md:42` | \| `TASK-0018` \| `AEO-TASK-0018` \| Creacion \| Estrategia de integración con OpenCode y otros harnesses \| `REQ-0011` \| Completed \| |
| reference | `REGISTERS/TASKS.md:42` | \| `TASK-0018` \| `AEO-TASK-0018` \| Creacion \| Estrategia de integración con OpenCode y otros harnesses \| `REQ-0011` \| Completed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:67` | \| `GAP-0011` MCP de memoria no resuelve ruta AEO \| `AEO-TASK-0014`, `AEO-TASK-0018` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003`, `ADR-1004` \| `ARCHITECTURE/MEMORY.md`, `ARCHITECTURE/INTEGRATION.md` \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:33` | \| `AEO-REQ-0011` Arquitectura objetivo \| `AEO-TASK-0010` (planificación), `AEO-TASK-0011`, `AEO-TASK-0012`, `AEO-TASK-0013`, `AEO-TASK-0014`, `AEO-TASK-0015`, `AEO-TASK-0016`, `AEO-TASK-0017`, `AEO-TASK-0018`, `AEO-TASK-0019` \| `AEO-TASK-0019` (ADRs; aprobación del propietario pendiente) \| `ADR-1002` (propuesta) \| `ARCHITECTURE/TO_BE.md`, `ARCHITECTURE/COMPONENTS.md`, `ARCHITECTURE/FLOWS.md`, `ARCHITECTURE/MEMORY.md`, `ARCHITECTURE/ORCHESTRATION.md`, `ARCHITECTURE/OBSERVABILITY.md`, `ARCHITECTURE/GOVERNANCE.md`, `ARCHITECTURE/INTEGRATION.md`, `DECISIONS/ADR-1002`..`ADR-1005`, commit `ef5f4ae` \| In Progress \| |

### `TASK-0019` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/TASKS.md:398` | ## AEO-TASK-0019 — ADRs de decisiones arquitectónicas D1 |
| field (canónica) | `REGISTERS/TASKS.md:402` | \| ID canonico \| `TASK-0019` \| |
| index | `REGISTERS/TASKS.md:43` | \| `TASK-0019` \| `AEO-TASK-0019` \| Creacion \| ADRs de decisiones arquitectónicas D1 \| `REQ-0011` \| Completed \| |
| reference | `REGISTERS/TASKS.md:43` | \| `TASK-0019` \| `AEO-TASK-0019` \| Creacion \| ADRs de decisiones arquitectónicas D1 \| `REQ-0011` \| Completed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:54` | \| `REQ-0011` Arquitectura objetivo \| `AEO-TASK-0011` (TO_BE) \| `AEO-TASK-0019` (ADR-1002) \| `ADR-1002` \| `ARCHITECTURE/TO_BE.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:58` | \| `GAP-0003` Markdown-first no validado \| `AEO-TASK-0011` \| `AEO-TASK-0019` (ADR-1002) \| `ADR-1002` \| `ARCHITECTURE/TO_BE.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:60` | \| `GAP-0002` Índice `DOCS/adr/README.md` no incluye `ADR-0033` \| `AEO-TASK-0019` (ADRs) \| `AEO-TASK-0019` (ADR-1002) \| `ADR-1002` \| `ARCHITECTURE/TO_BE.md`, `DECISIONS/ADR-1002-...md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:60` | \| `GAP-0002` Índice `DOCS/adr/README.md` no incluye `ADR-0033` \| `AEO-TASK-0019` (ADRs) \| `AEO-TASK-0019` (ADR-1002) \| `ADR-1002` \| `ARCHITECTURE/TO_BE.md`, `DECISIONS/ADR-1002-...md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:72` | \| `GAP-0016` Builders de auditoría pueden carecer de integración \| `AEO-TASK-0016`, `AEO-TASK-0019` \| `AEO-TASK-0022` (pruebas) \| `ADR-1002`, `ADR-1003` \| `ARCHITECTURE/OBSERVABILITY.md`, `SCHEMAS/memory/audit.v1.schema.json` \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:33` | \| `AEO-REQ-0011` Arquitectura objetivo \| `AEO-TASK-0010` (planificación), `AEO-TASK-0011`, `AEO-TASK-0012`, `AEO-TASK-0013`, `AEO-TASK-0014`, `AEO-TASK-0015`, `AEO-TASK-0016`, `AEO-TASK-0017`, `AEO-TASK-0018`, `AEO-TASK-0019` \| `AEO-TASK-0019` (ADRs; aprobación del propietario pendiente) \| `ADR-1002` (propuesta) \| `ARCHITECTURE/TO_BE.md`, `ARCHITECTURE/COMPONENTS.md`, `ARCHITECTURE/FLOWS.md`, `ARCHITECTURE/MEMORY.md`, `ARCHITECTURE/ORCHESTRATION.md`, `ARCHITECTURE/OBSERVABILITY.md`, `ARCHITECTURE/GOVERNANCE.md`, `ARCHITECTURE/INTEGRATION.md`, `DECISIONS/ADR-1002`..`ADR-1005`, commit `ef5f4ae` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:33` | \| `AEO-REQ-0011` Arquitectura objetivo \| `AEO-TASK-0010` (planificación), `AEO-TASK-0011`, `AEO-TASK-0012`, `AEO-TASK-0013`, `AEO-TASK-0014`, `AEO-TASK-0015`, `AEO-TASK-0016`, `AEO-TASK-0017`, `AEO-TASK-0018`, `AEO-TASK-0019` \| `AEO-TASK-0019` (ADRs; aprobación del propietario pendiente) \| `ADR-1002` (propuesta) \| `ARCHITECTURE/TO_BE.md`, `ARCHITECTURE/COMPONENTS.md`, `ARCHITECTURE/FLOWS.md`, `ARCHITECTURE/MEMORY.md`, `ARCHITECTURE/ORCHESTRATION.md`, `ARCHITECTURE/OBSERVABILITY.md`, `ARCHITECTURE/GOVERNANCE.md`, `ARCHITECTURE/INTEGRATION.md`, `DECISIONS/ADR-1002`..`ADR-1005`, commit `ef5f4ae` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:85` | \| `REQ-0011` \| Aprobación del propietario de la arquitectura D1 y de `ADR-1002` a `ADR-1005` \| `TASK-0019` \| Propietario \| |

### `TASK-0020` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/TASKS.md:417` | ## AEO-TASK-0020 — SDD de primera entrega funcional (P0) |
| field (canónica) | `REGISTERS/TASKS.md:421` | \| ID canonico \| `TASK-0020` \| |
| index | `REGISTERS/TASKS.md:44` | \| `TASK-0020` \| `AEO-TASK-0020` \| Creacion \| SDD de primera entrega funcional (P0) \| `REQ-0012` \| Completed \| |
| reference | `REGISTERS/BACKLOG-P0.md:104` | \| `REGISTERS/TASKS.md` \| Registra TASK-0020 (SDD-P0) y TASK-0021 (backlog P0) como tareas de D1 \| |
| reference | `REGISTERS/TASKS.md:44` | \| `TASK-0020` \| `AEO-TASK-0020` \| Creacion \| SDD de primera entrega funcional (P0) \| `REQ-0012` \| Completed \| |
| reference | `REGISTERS/TASKS.md:444` | \| Dependencias \| `TASK-0020` \| |
| reference | `REGISTERS/TEST-STRATEGY.md:55` | \| `REQ-0012` Primer recorrido P0 \| `AEO-TASK-0020` (SDD-P0), `AEO-TASK-0021` (backlog) \| `AEO-TASK-0022` (pruebas) \| `ADR-1005` \| `ARCHITECTURE/SDD-P0.md`, `REGISTERS/BACKLOG-P0.md` \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:34` | \| `AEO-REQ-0012` Primer recorrido P0 \| `AEO-TASK-0020` (SDD), `AEO-TASK-0021` (backlog), `AEO-TASK-0023` (piloto P0.1), `AEO-TASK-0025` (merge del PR #128 y destino de `6c9a87b`; Blocked), `AEO-TASK-0026` (Completed), `AEO-TASK-0028` (Completed) \| `AEO-TASK-0022` (pruebas), `AEO-TASK-0024` (auditoría reproducible) \| `ADR-1005` (propuesta) \| `ARCHITECTURE/SDD-P0.md`, `REGISTERS/BACKLOG-P0.md`, `REGISTERS/ID-AUDIT.md`, `AEO-EVD-0009`, `AEO-EVD-0010`, `AEO-EVD-0011`, `AEO-EVD-0012`, `AEO-EVD-0013`, commit `ef5f4ae` \| Proposed \| |

### `TASK-0021` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/TASKS.md:436` | ## AEO-TASK-0021 — Backlog de implementación |
| field (canónica) | `REGISTERS/TASKS.md:440` | \| ID canonico \| `TASK-0021` \| |
| index | `REGISTERS/TASKS.md:45` | \| `TASK-0021` \| `AEO-TASK-0021` \| Planificacion \| Backlog de implementación con tareas, dependencias y criterios \| `REQ-0012` \| Completed \| |
| reference | `REGISTERS/BACKLOG-P0.md:104` | \| `REGISTERS/TASKS.md` \| Registra TASK-0020 (SDD-P0) y TASK-0021 (backlog P0) como tareas de D1 \| |
| reference | `REGISTERS/TASKS.md:45` | \| `TASK-0021` \| `AEO-TASK-0021` \| Planificacion \| Backlog de implementación con tareas, dependencias y criterios \| `REQ-0012` \| Completed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:55` | \| `REQ-0012` Primer recorrido P0 \| `AEO-TASK-0020` (SDD-P0), `AEO-TASK-0021` (backlog) \| `AEO-TASK-0022` (pruebas) \| `ADR-1005` \| `ARCHITECTURE/SDD-P0.md`, `REGISTERS/BACKLOG-P0.md` \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:34` | \| `AEO-REQ-0012` Primer recorrido P0 \| `AEO-TASK-0020` (SDD), `AEO-TASK-0021` (backlog), `AEO-TASK-0023` (piloto P0.1), `AEO-TASK-0025` (merge del PR #128 y destino de `6c9a87b`; Blocked), `AEO-TASK-0026` (Completed), `AEO-TASK-0028` (Completed) \| `AEO-TASK-0022` (pruebas), `AEO-TASK-0024` (auditoría reproducible) \| `ADR-1005` (propuesta) \| `ARCHITECTURE/SDD-P0.md`, `REGISTERS/BACKLOG-P0.md`, `REGISTERS/ID-AUDIT.md`, `AEO-EVD-0009`, `AEO-EVD-0010`, `AEO-EVD-0011`, `AEO-EVD-0012`, `AEO-EVD-0013`, commit `ef5f4ae` \| Proposed \| |

### `TASK-0022` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/TASKS.md:455` | ## AEO-TASK-0022 — Estrategia de pruebas y matriz de trazabilidad |
| field (canónica) | `REGISTERS/TASKS.md:459` | \| ID canonico \| `TASK-0022` \| |
| index | `REGISTERS/TASKS.md:46` | \| `TASK-0022` \| `AEO-TASK-0022` \| Creacion \| Estrategia de pruebas y matriz de trazabilidad \| `REQ-0013` \| Completed \| |
| reference | `REGISTERS/TASKS.md:46` | \| `TASK-0022` \| `AEO-TASK-0022` \| Creacion \| Estrategia de pruebas y matriz de trazabilidad \| `REQ-0013` \| Completed \| |
| reference | `REGISTERS/TASKS.md:482` | \| Dependencias \| `TASK-0010`..`TASK-0022` \| |
| reference | `REGISTERS/TEST-STRATEGY.md:55` | \| `REQ-0012` Primer recorrido P0 \| `AEO-TASK-0020` (SDD-P0), `AEO-TASK-0021` (backlog) \| `AEO-TASK-0022` (pruebas) \| `ADR-1005` \| `ARCHITECTURE/SDD-P0.md`, `REGISTERS/BACKLOG-P0.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:56` | \| `REQ-0013` Estrategia de pruebas \| `AEO-TASK-0022` \| `AEO-TASK-0022` \| `ADR-1002` \| `REGISTERS/TEST-STRATEGY.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:56` | \| `REQ-0013` Estrategia de pruebas \| `AEO-TASK-0022` \| `AEO-TASK-0022` \| `ADR-1002` \| `REGISTERS/TEST-STRATEGY.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:61` | \| `GAP-0005` Memoria no versionada con limitaciones (17 hallazgos `REPORTED`) \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md`, `REGISTERS/EVIDENCE.md` (`AEO-EVD-0004`) \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:62` | \| `GAP-0006` `--scope` no enruta ni filtra stores \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:63` | \| `GAP-0007` `--supersedes` aceptado pero no crea relación \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:64` | \| `GAP-0008` `--related` no crea relación bidireccional \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:65` | \| `GAP-0009` `update`, `link`, `supersede`, `gc` no emiten eventos de ledger \| `AEO-TASK-0014`, `AEO-TASK-0016` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:66` | \| `GAP-0010` `gc` puede borrar físicamente \| `AEO-TASK-0014`, `AEO-TASK-0017` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md`, `ARCHITECTURE/GOVERNANCE.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:67` | \| `GAP-0011` MCP de memoria no resuelve ruta AEO \| `AEO-TASK-0014`, `AEO-TASK-0018` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003`, `ADR-1004` \| `ARCHITECTURE/MEMORY.md`, `ARCHITECTURE/INTEGRATION.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:68` | \| `GAP-0012` Comandos de memoria inician store global en lectura \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:69` | \| `GAP-0013` `memory get` no requiere `--project` \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:70` | \| `GAP-0014` `query.schema.json` no incluye tipos `session` ni `prompt` \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md`, `SCHEMAS/memory/query.schema.json` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:71` | \| `GAP-0015` `result.schema.json` diferencias respecto a salidas del engine \| `AEO-TASK-0014`, `AEO-TASK-0022` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md`, `SCHEMAS/memory/result.schema.json` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:71` | \| `GAP-0015` `result.schema.json` diferencias respecto a salidas del engine \| `AEO-TASK-0014`, `AEO-TASK-0022` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md`, `SCHEMAS/memory/result.schema.json` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:72` | \| `GAP-0016` Builders de auditoría pueden carecer de integración \| `AEO-TASK-0016`, `AEO-TASK-0019` \| `AEO-TASK-0022` (pruebas) \| `ADR-1002`, `ADR-1003` \| `ARCHITECTURE/OBSERVABILITY.md`, `SCHEMAS/memory/audit.v1.schema.json` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:73` | \| `GAP-0017` `memory_search`/`memory_save` de MCP con limitaciones \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:74` | \| `GAP-0018` Conflictos de `memory add` pueden producir errores \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:75` | \| `GAP-0019` Test de lock puede referirse a ruta antigua \| `AEO-TASK-0022` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `TESTS/test_memory_locking.py` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:75` | \| `GAP-0019` Test de lock puede referirse a ruta antigua \| `AEO-TASK-0022` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `TESTS/test_memory_locking.py` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:76` | \| `GAP-0020` `ttl_days` no completamente expuesto \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |
| reference | `REGISTERS/TEST-STRATEGY.md:77` | \| `GAP-0021` Los tags pueden actualizarse por `topic_key` \| `AEO-TASK-0014` \| `AEO-TASK-0022` (pruebas) \| `ADR-1003` \| `ARCHITECTURE/MEMORY.md` \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:34` | \| `AEO-REQ-0012` Primer recorrido P0 \| `AEO-TASK-0020` (SDD), `AEO-TASK-0021` (backlog), `AEO-TASK-0023` (piloto P0.1), `AEO-TASK-0025` (merge del PR #128 y destino de `6c9a87b`; Blocked), `AEO-TASK-0026` (Completed), `AEO-TASK-0028` (Completed) \| `AEO-TASK-0022` (pruebas), `AEO-TASK-0024` (auditoría reproducible) \| `ADR-1005` (propuesta) \| `ARCHITECTURE/SDD-P0.md`, `REGISTERS/BACKLOG-P0.md`, `REGISTERS/ID-AUDIT.md`, `AEO-EVD-0009`, `AEO-EVD-0010`, `AEO-EVD-0011`, `AEO-EVD-0012`, `AEO-EVD-0013`, commit `ef5f4ae` \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:35` | \| `AEO-REQ-0013` Estrategia de pruebas y trazabilidad \| `AEO-TASK-0022`, `AEO-TASK-0024` (auditoría y estados D2) \| `AEO-TASK-0022`, `AEO-TASK-0024` \| `ADR-1002` (propuesta) \| `REGISTERS/TEST-STRATEGY.md`, `REGISTERS/ID-AUDIT.md`, commit `ef5f4ae` \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:35` | \| `AEO-REQ-0013` Estrategia de pruebas y trazabilidad \| `AEO-TASK-0022`, `AEO-TASK-0024` (auditoría y estados D2) \| `AEO-TASK-0022`, `AEO-TASK-0024` \| `ADR-1002` (propuesta) \| `REGISTERS/TEST-STRATEGY.md`, `REGISTERS/ID-AUDIT.md`, commit `ef5f4ae` \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:46` | - `TASK-0010` a `TASK-0022` se completaron con el cierre de D1 (`ef5f4ae`): arquitectura objetivo, documentos C1-C9, `ADR-1002` a `ADR-1005`, `SDD-P0`, backlog P0 y estrategia de pruebas. Las ADRs siguen `Proposed`; la aprobación del propietario está pendiente. |
| reference | `REGISTERS/TRACEABILITY.md:87` | \| `REQ-0013` \| Aprobación del propietario de la estrategia de pruebas y de la matriz \| `TASK-0022` \| Propietario \| |
| reference | `REGISTERS/TRACEABILITY.md:102` | - D1: `TASK-0010`..`TASK-0022` → `Completed` con commit `ef5f4ae` y documentos D1; `REQ-0011`..`REQ-0013` quedan a la espera de aprobacion del propietario. |
| reference | `SESSIONS/AEO-SES-D1-0001.md:41` | \| D1-7 \| Actualización de `REGISTERS/TASKS.md`: TASK-0010 a TASK-0022 con fichas de detalle \| Completado \| |
| reference | `SESSIONS/AEO-SES-D1-0001.md:71` | - `REGISTERS/TASKS.md`: TASK-0010 a TASK-0022 |
| reference | `SESSIONS/AEO-SES-D1-0001.md:169` | - `REGISTERS/TASKS.md` (`TASK-0010` a `TASK-0022`) |
| reference | `STATUS.md:84` | `TASK-0006` y `TASK-0007` quedaron `Completed` con la entrega D0 (`be854d7`, `AEO-EVD-0004`). `TASK-0010` a `TASK-0022` quedaron `Completed` con la entrega D1 (`ef5f4ae`). `TASK-0023` quedó `Completed` como ejecución histórica del piloto (no aprobado; `P0.1-5`, `P0.1-8` y `P0.1-12` sin reclasificar; `P0.1-7` PARTIAL). `TASK-0024` está `Completed` (evidencia `AEO-EVD-0009` y `AEO-EVD-0010`; CORRECTION_REVIEW=PASS). `TASK-0026` está `Completed` (cierre técnico/documental de D2-P0.1; `AEO-EVD-0011` registrada; commit local de cierre `ea8acd4`). `TASK-0027` está `Proposed` (declarar profiles.work y revisar ceremonia; `REQ-0005`; perfil ausente y early return de `se ceremony`, sin inventar campos). `TASK-0028` está `Completed` (implementación local `se audit ids` como `DECLARED_SUPPORT`; evidencia `AEO-EVD-0012` registrada por Analyst; autorización del propietario cubrió implementación local; vía `DECLARED_SUPPORT` no exige ADR ni VERSION). `TASK-0025` está `Blocked` por la decisión pendiente sobre el destino de `6c9a87b` y el merge del PR #128; push y PR ya fueron autorizados y ejecutados, el merge no. |

### `TASK-0023` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/TASKS.md:474` | ## AEO-TASK-0023 — Ejecutar piloto D2-P0.1 |
| field (canónica) | `REGISTERS/TASKS.md:478` | \| ID canonico \| `TASK-0023` \| |
| index | `REGISTERS/TASKS.md:47` | \| `TASK-0023` \| `AEO-TASK-0023` \| Verificacion \| Ejecutar piloto D2-P0.1 \| `REQ-0012` \| Completed \| |
| reference | `REGISTERS/EVIDENCE.md:381` | - Las métricas pueden variar al añadir `AEO-EVD-0009`, `TASK-0023`..`TASK-0025` o corregir codificación; la fuente reproducible es el comando, no una cifra congelada. |
| reference | `REGISTERS/EVIDENCE.md:384` | **Relaciones:** `REQ-0003`, `TASK-0023`, `TASK-0024`, `TASK-0025`. |
| reference | `REGISTERS/TASKS.md:47` | \| `TASK-0023` \| `AEO-TASK-0023` \| Verificacion \| Ejecutar piloto D2-P0.1 \| `REQ-0012` \| Completed \| |
| reference | `REGISTERS/TASKS.md:503` | \| Dependencias \| `TASK-0023` \| |
| reference | `REGISTERS/TASKS.md:524` | \| Dependencias \| `TASK-0023`, `TASK-0024` \| |
| reference | `REGISTERS/TRACEABILITY.md:34` | \| `AEO-REQ-0012` Primer recorrido P0 \| `AEO-TASK-0020` (SDD), `AEO-TASK-0021` (backlog), `AEO-TASK-0023` (piloto P0.1), `AEO-TASK-0025` (merge del PR #128 y destino de `6c9a87b`; Blocked), `AEO-TASK-0026` (Completed), `AEO-TASK-0028` (Completed) \| `AEO-TASK-0022` (pruebas), `AEO-TASK-0024` (auditoría reproducible) \| `ADR-1005` (propuesta) \| `ARCHITECTURE/SDD-P0.md`, `REGISTERS/BACKLOG-P0.md`, `REGISTERS/ID-AUDIT.md`, `AEO-EVD-0009`, `AEO-EVD-0010`, `AEO-EVD-0011`, `AEO-EVD-0012`, `AEO-EVD-0013`, commit `ef5f4ae` \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:48` | - `TASK-0023` quedo `Completed` como ejecución del piloto documental D2-P0.1; su informe original fue corregido por `TASK-0024` (`AEO-EVD-0009`). `TASK-0025` esta `Blocked` a la espera de la decisión del propietario sobre el commit `6c9a87b`. D2 no se declara cerrada. |
| reference | `REGISTERS/TRACEABILITY.md:54` | \| `AEO-TASK-0023` Ejecutar piloto D2-P0.1 \| Completed \| `AEO-EVD-0009` \| `SESSIONS/AEO-SES-D2-0001.md` \| |
| reference | `REGISTERS/TRACEABILITY.md:103` | - D2-P0.1: `TASK-0023` → `Completed` (piloto documental); `TASK-0024` → `Completed` (corrección, revisión final CORRECTION_REVIEW PASS y suite final OK); `TASK-0025` → `Blocked` (decisión del propietario sobre merge del PR #128 y destino de `6c9a87b`; FORMAL_CLOSURE BLOCKED); `TASK-0026` → `Completed` (cierre técnico/documental, `AEO-EVD-0011`); `TASK-0027` → `Proposed` (declarar `profiles.work` y revisar ceremonia); `TASK-0028` → `Completed` (implementación funcional `se audit ids`, `AEO-EVD-0012`, publicada en PR #128 según `AEO-EVD-0013`; declared support, no contrato gobernado). |
| reference | `STATUS.md:81` | \| `AEO-TASK-0025` Decisión del propietario sobre merge del PR #128 y destino de `6c9a87b` \| **Blocked** \| `TASK-0023`, `TASK-0024` \| SHEMASOFT (propietario) \| |
| reference | `STATUS.md:84` | `TASK-0006` y `TASK-0007` quedaron `Completed` con la entrega D0 (`be854d7`, `AEO-EVD-0004`). `TASK-0010` a `TASK-0022` quedaron `Completed` con la entrega D1 (`ef5f4ae`). `TASK-0023` quedó `Completed` como ejecución histórica del piloto (no aprobado; `P0.1-5`, `P0.1-8` y `P0.1-12` sin reclasificar; `P0.1-7` PARTIAL). `TASK-0024` está `Completed` (evidencia `AEO-EVD-0009` y `AEO-EVD-0010`; CORRECTION_REVIEW=PASS). `TASK-0026` está `Completed` (cierre técnico/documental de D2-P0.1; `AEO-EVD-0011` registrada; commit local de cierre `ea8acd4`). `TASK-0027` está `Proposed` (declarar profiles.work y revisar ceremonia; `REQ-0005`; perfil ausente y early return de `se ceremony`, sin inventar campos). `TASK-0028` está `Completed` (implementación local `se audit ids` como `DECLARED_SUPPORT`; evidencia `AEO-EVD-0012` registrada por Analyst; autorización del propietario cubrió implementación local; vía `DECLARED_SUPPORT` no exige ADR ni VERSION). `TASK-0025` está `Blocked` por la decisión pendiente sobre el destino de `6c9a87b` y el merge del PR #128; push y PR ya fueron autorizados y ejecutados, el merge no. |

### `TASK-0024` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/TASKS.md:495` | ## AEO-TASK-0024 — Corregir auditoria y estados D2-P0.1 |
| field (canónica) | `REGISTERS/TASKS.md:499` | \| ID canonico \| `TASK-0024` \| |
| index | `REGISTERS/TASKS.md:48` | \| `TASK-0024` \| `AEO-TASK-0024` \| Creacion \| Corregir auditoria y estados D2-P0.1 \| `REQ-0012`, `REQ-0013` \| Completed \| |
| reference | `ARCHITECTURE/ROADMAP.md:77` | - Piloto documental P0.1 ejecutado el 2026-12-11 sobre 55 archivos `.md` (snapshot D2 original `6c9a87b`, HEAD de inicio / base de corrección; valores historicos inalterados). Cierre técnico y documentalmente de D2-P0.1 completado: `TASK-0026` `Completed`; `TASK-0024` `Completed`; CORRECTION_REVIEW=PASS; FORMAL_CLOSURE=BLOCKED solo por propietario. |
| reference | `REGISTERS/EVIDENCE.md:384` | **Relaciones:** `REQ-0003`, `TASK-0023`, `TASK-0024`, `TASK-0025`. |
| reference | `REGISTERS/EVIDENCE.md:432` | **Relaciones:** `AEO-EVD-0009`, `TASK-0024`, `TASK-0025`, `AEO-RSK-D2-0001`. |
| reference | `REGISTERS/TASKS.md:48` | \| `TASK-0024` \| `AEO-TASK-0024` \| Creacion \| Corregir auditoria y estados D2-P0.1 \| `REQ-0012`, `REQ-0013` \| Completed \| |
| reference | `REGISTERS/TASKS.md:524` | \| Dependencias \| `TASK-0023`, `TASK-0024` \| |
| reference | `REGISTERS/TASKS.md:547` | \| Dependencias \| `TASK-0024` \| |
| reference | `REGISTERS/TRACEABILITY.md:34` | \| `AEO-REQ-0012` Primer recorrido P0 \| `AEO-TASK-0020` (SDD), `AEO-TASK-0021` (backlog), `AEO-TASK-0023` (piloto P0.1), `AEO-TASK-0025` (merge del PR #128 y destino de `6c9a87b`; Blocked), `AEO-TASK-0026` (Completed), `AEO-TASK-0028` (Completed) \| `AEO-TASK-0022` (pruebas), `AEO-TASK-0024` (auditoría reproducible) \| `ADR-1005` (propuesta) \| `ARCHITECTURE/SDD-P0.md`, `REGISTERS/BACKLOG-P0.md`, `REGISTERS/ID-AUDIT.md`, `AEO-EVD-0009`, `AEO-EVD-0010`, `AEO-EVD-0011`, `AEO-EVD-0012`, `AEO-EVD-0013`, commit `ef5f4ae` \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:35` | \| `AEO-REQ-0013` Estrategia de pruebas y trazabilidad \| `AEO-TASK-0022`, `AEO-TASK-0024` (auditoría y estados D2) \| `AEO-TASK-0022`, `AEO-TASK-0024` \| `ADR-1002` (propuesta) \| `REGISTERS/TEST-STRATEGY.md`, `REGISTERS/ID-AUDIT.md`, commit `ef5f4ae` \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:35` | \| `AEO-REQ-0013` Estrategia de pruebas y trazabilidad \| `AEO-TASK-0022`, `AEO-TASK-0024` (auditoría y estados D2) \| `AEO-TASK-0022`, `AEO-TASK-0024` \| `ADR-1002` (propuesta) \| `REGISTERS/TEST-STRATEGY.md`, `REGISTERS/ID-AUDIT.md`, commit `ef5f4ae` \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:48` | - `TASK-0023` quedo `Completed` como ejecución del piloto documental D2-P0.1; su informe original fue corregido por `TASK-0024` (`AEO-EVD-0009`). `TASK-0025` esta `Blocked` a la espera de la decisión del propietario sobre el commit `6c9a87b`. D2 no se declara cerrada. |
| reference | `REGISTERS/TRACEABILITY.md:55` | \| `AEO-TASK-0024` Corregir auditoría y estados D2-P0.1 \| Completed \| `AEO-EVD-0009`, `AEO-EVD-0010` \| `REGISTERS/ID-AUDIT.md` (ID-AUDIT.md) \| |
| reference | `REGISTERS/TRACEABILITY.md:103` | - D2-P0.1: `TASK-0023` → `Completed` (piloto documental); `TASK-0024` → `Completed` (corrección, revisión final CORRECTION_REVIEW PASS y suite final OK); `TASK-0025` → `Blocked` (decisión del propietario sobre merge del PR #128 y destino de `6c9a87b`; FORMAL_CLOSURE BLOCKED); `TASK-0026` → `Completed` (cierre técnico/documental, `AEO-EVD-0011`); `TASK-0027` → `Proposed` (declarar `profiles.work` y revisar ceremonia); `TASK-0028` → `Completed` (implementación funcional `se audit ids`, `AEO-EVD-0012`, publicada en PR #128 según `AEO-EVD-0013`; declared support, no contrato gobernado). |
| reference | `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:221` | 6. ¿Se toma nota de la segunda revisión independiente (H2-H8 resueltos; N1-N4 resueltos; CORRECTION_REVIEW=PASS; FORMAL_CLOSURE=BLOCKED por propietario)? Tareas: TASK-0024 Completed tras el veredicto; TASK-0025 sigue Blocked. |
| reference | `SESSIONS/AEO-SES-D2-0001.md:104` | - Tareas: TASK-0024 Completed tras el veredicto; TASK-0025 sigue Blocked. |
| reference | `STATUS.md:81` | \| `AEO-TASK-0025` Decisión del propietario sobre merge del PR #128 y destino de `6c9a87b` \| **Blocked** \| `TASK-0023`, `TASK-0024` \| SHEMASOFT (propietario) \| |
| reference | `STATUS.md:84` | `TASK-0006` y `TASK-0007` quedaron `Completed` con la entrega D0 (`be854d7`, `AEO-EVD-0004`). `TASK-0010` a `TASK-0022` quedaron `Completed` con la entrega D1 (`ef5f4ae`). `TASK-0023` quedó `Completed` como ejecución histórica del piloto (no aprobado; `P0.1-5`, `P0.1-8` y `P0.1-12` sin reclasificar; `P0.1-7` PARTIAL). `TASK-0024` está `Completed` (evidencia `AEO-EVD-0009` y `AEO-EVD-0010`; CORRECTION_REVIEW=PASS). `TASK-0026` está `Completed` (cierre técnico/documental de D2-P0.1; `AEO-EVD-0011` registrada; commit local de cierre `ea8acd4`). `TASK-0027` está `Proposed` (declarar profiles.work y revisar ceremonia; `REQ-0005`; perfil ausente y early return de `se ceremony`, sin inventar campos). `TASK-0028` está `Completed` (implementación local `se audit ids` como `DECLARED_SUPPORT`; evidencia `AEO-EVD-0012` registrada por Analyst; autorización del propietario cubrió implementación local; vía `DECLARED_SUPPORT` no exige ADR ni VERSION). `TASK-0025` está `Blocked` por la decisión pendiente sobre el destino de `6c9a87b` y el merge del PR #128; push y PR ya fueron autorizados y ejecutados, el merge no. |

### `TASK-0025` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/TASKS.md:516` | ## AEO-TASK-0025 - Decision del propietario sobre merge PR #128 y destino `6c9a87b` |
| field (canónica) | `REGISTERS/TASKS.md:520` | \| ID canonico \| `TASK-0025` \| |
| index | `REGISTERS/TASKS.md:49` | \| `TASK-0025` \| `AEO-TASK-0025` \| Publicacion \| Decision del propietario sobre merge PR #128 y destino `6c9a87b` \| `REQ-0005`, `REQ-0012` \| Blocked \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:99` | \| Commit no autorizado e incumplimiento de P0.1-12 \| C9 \| `AEO-RSK-0006`; `AEO-RSK-D2-0001` \| `SESSIONS/AEO-SES-D2-0001.md:52,194`; `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:25,124,133`; commit `6c9a87b` no autorizado retroactivamente; incluido en la rama publicada y en el PR #128, sin merge. `REGISTERS/RISKS.md:38,248-258` registra `AEO-RSK-D2-0001` (D2 sin cierre formal, decisión del propietario pendiente, `TASK-0025` bloqueada), independiente de `AEO-RSK-0007` (Closed solo en alcance PRE-D0). \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:110` | - `AEO-RSK-D2-0001` — D2 sin cierre formal y commit `6c9a87b` pendiente de decisión (`REGISTERS/RISKS.md:38,248-258`). Independiente de `AEO-RSK-0007` (Closed solo en alcance PRE-D0; no se reabre). Sigue `Open`; `TASK-0025` bloqueada. La corrección no está cerrada (`FORMAL_CLOSURE=BLOCKED`). |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:134` | 5. No declarar la corrección cerrada: `D2` no cerrada, `FORMAL_CLOSURE=BLOCKED`, `TASK-0025` bloqueada por decisión del propietario. Actualizar registros y estado solo con autorización expresa; no se propone implementar C8, cambiar código, agentes, skills, policies ni CI. |
| reference | `REGISTERS/BACKLOG-P0.md:161` | Dependencias: `TASK-0025` (decisión del propietario sobre merge del PR #128 y destino de `6c9a87b`, sigue `Blocked`), `TASK-0027` (profiles.work y ceremonia, sigue `Proposed`). Evidencia: `AEO-EVD-0009` (auditoría de IDs), `AEO-EVD-0010` (revisión independiente), `AEO-EVD-0012` (implementación local, registrada por Analyst), `AEO-EVD-0013` (publicación del PR #128). |
| reference | `REGISTERS/EVIDENCE.md:381` | - Las métricas pueden variar al añadir `AEO-EVD-0009`, `TASK-0023`..`TASK-0025` o corregir codificación; la fuente reproducible es el comando, no una cifra congelada. |
| reference | `REGISTERS/EVIDENCE.md:384` | **Relaciones:** `REQ-0003`, `TASK-0023`, `TASK-0024`, `TASK-0025`. |
| reference | `REGISTERS/EVIDENCE.md:432` | **Relaciones:** `AEO-EVD-0009`, `TASK-0024`, `TASK-0025`, `AEO-RSK-D2-0001`. |
| reference | `REGISTERS/EVIDENCE.md:465` | \| N \| Gobernanza/continuidad: `6c9a87b` no autorizado/no publicado/P0.1-12 INCUMPLIDO; `34a90b0` corrección local autorizada que NO lo aprueba; commit de cierre actual pendiente (hash en informe final). Mecanismo sesión+CONTINUITY+INDEX+commits; sin memoria; `TASK-0025` Blocked, `RSK-D2-0001` Open, `FORMAL_CLOSURE` BLOCKED. Cierre técnico local no es cierre formal. \| `STATUS.md`, `REGISTERS/RISKS.md`, `SESSIONS/` \| VERIFIED \| Distinción técnica vs formal \| |
| reference | `REGISTERS/EVIDENCE.md:471` | - El cierre técnico/documental (`TASK-0026` Completed) no es cierre formal de D2. `TASK-0025` sigue `Blocked`, `RSK-D2-0001` sigue `Open`, `FORMAL_CLOSURE` sigue `BLOCKED` a la espera de la decisión del propietario sobre `6c9a87b`. |
| reference | `REGISTERS/EVIDENCE.md:475` | **Relaciones:** `AEO-EVD-0009`, `AEO-EVD-0010`, `TASK-0025`, `TASK-0026`, `TASK-0027`, `TASK-0028`, `REQ-0005`, `REQ-0012`, `AEO-RSK-D2-0001`. |
| reference | `REGISTERS/EVIDENCE.md:510` | \| I \| `TASK-0028` Completed con `AEO-EVD-0012` y sesión D2-0002; `TASK-0025` Blocked; `TASK-0027` Proposed; `FORMAL_CLOSURE` BLOCKED \| `REGISTERS/TASKS.md`, `REGISTERS/TRACEABILITY.md` \| VERIFIED \| Estados de tareas \| |
| reference | `REGISTERS/EVIDENCE.md:518` | - El cierre técnico de la implementación (`TASK-0028` Completed) no es cierre formal de D2. `TASK-0025` sigue `Blocked`, `RSK-D2-0001` sigue `Open`, `FORMAL_CLOSURE` sigue `BLOCKED` a la espera de la decisión del propietario sobre `6c9a87b`. |
| reference | `REGISTERS/EVIDENCE.md:523` | **Relaciones:** `AEO-EVD-0009`, `AEO-EVD-0010`, `AEO-EVD-0011`, `AEO-EVD-0013`, `TASK-0025`, `TASK-0027`, `TASK-0028`, `REQ-0012`, `AEO-RSK-D2-0001`, `SESSIONS/AEO-SES-D2-0002`. |
| reference | `REGISTERS/EVIDENCE.md:552` | **Relaciones:** `AEO-EVD-0009`, `AEO-EVD-0011`, `AEO-EVD-0012`, `TASK-0025`, `TASK-0026`, `TASK-0028`, `REQ-0005`, `REQ-0012`, `AEO-RSK-D2-0001`, `SESSIONS/AEO-SES-D2-0002`, PR #128. |
| reference | `REGISTERS/RISKS.md:240` | \| `AEO-RSK-D2-0001` — D2 sin cierre formal y decisión pendiente sobre `6c9a87b` y PR #128 \| D2 permanece sin cierre formal; el commit `6c9a87b` sigue sin aprobación retroactiva; el PR #128 está abierto con merge pendiente; `TASK-0025` bloqueada. \| `AEO-EVD-0009`, `AEO-EVD-0010`, `AEO-EVD-0013` \| Open \| |
| reference | `REGISTERS/RISKS.md:264` | \| Relacion \| `TASK-0025` (Blocked: decision del propietario sobre merge del PR #128 y destino de `6c9a87b`) \| |
| reference | `REGISTERS/TASKS.md:49` | \| `TASK-0025` \| `AEO-TASK-0025` \| Publicacion \| Decision del propietario sobre merge PR #128 y destino `6c9a87b` \| `REQ-0005`, `REQ-0012` \| Blocked \| |
| reference | `REGISTERS/TASKS.md:591` | \| Dependencias \| `TASK-0025`, `TASK-0027` \| |
| reference | `REGISTERS/TASKS.md:602` | **Resultado:** `SCRIPTS/se_core/cli.py`, `SCRIPTS/se_core/commands.py`, `TESTS/test_aeo_id_audit_cli.py`, `TESTS/test_cli_contract_boundary.py` y `COMMANDS/README.md` entregados como DECLARED_SUPPORT. La autorización del propietario cubrió la implementación local; la vía DECLARED_SUPPORT no exige ADR ni VERSION. La futura promoción a una entrada en `COMMANDS/commands.json` (sin ID asignada) requeriría contrato gobernado con ADR + VERSION y no se inicia. `TASK-0025` sigue `Blocked` (merge del PR #128 y destino de `6c9a87b`) y `TASK-0027` sigue `Proposed` (perfil/futura promoción gobernada). |
| reference | `REGISTERS/TRACEABILITY.md:27` | \| `AEO-REQ-0005` Gobernanza \| `AEO-TASK-0001`, `AEO-TASK-0002`, `AEO-TASK-0004`, `AEO-TASK-0025` (Blocked), `AEO-TASK-0026` (Completed) \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0001`, `AEO-EVD-0003`, `AEO-EVD-0011`, `AEO-EVD-0013` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:34` | \| `AEO-REQ-0012` Primer recorrido P0 \| `AEO-TASK-0020` (SDD), `AEO-TASK-0021` (backlog), `AEO-TASK-0023` (piloto P0.1), `AEO-TASK-0025` (merge del PR #128 y destino de `6c9a87b`; Blocked), `AEO-TASK-0026` (Completed), `AEO-TASK-0028` (Completed) \| `AEO-TASK-0022` (pruebas), `AEO-TASK-0024` (auditoría reproducible) \| `ADR-1005` (propuesta) \| `ARCHITECTURE/SDD-P0.md`, `REGISTERS/BACKLOG-P0.md`, `REGISTERS/ID-AUDIT.md`, `AEO-EVD-0009`, `AEO-EVD-0010`, `AEO-EVD-0011`, `AEO-EVD-0012`, `AEO-EVD-0013`, commit `ef5f4ae` \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:48` | - `TASK-0023` quedo `Completed` como ejecución del piloto documental D2-P0.1; su informe original fue corregido por `TASK-0024` (`AEO-EVD-0009`). `TASK-0025` esta `Blocked` a la espera de la decisión del propietario sobre el commit `6c9a87b`. D2 no se declara cerrada. |
| reference | `REGISTERS/TRACEABILITY.md:56` | \| `AEO-TASK-0025` Decisión del propietario sobre merge del PR #128 y destino de `6c9a87b` \| Blocked \| `AEO-EVD-0013` \| `STATUS.md` \| |
| reference | `REGISTERS/TRACEABILITY.md:86` | \| `REQ-0012` \| Aprobación del propietario del SDD-P0 y del piloto D2-P0.1; decisión sobre `6c9a87b` \| `TASK-0025` (Blocked) \| Propietario \| |
| reference | `REGISTERS/TRACEABILITY.md:95` | \| `TASK-0025` → decisión del propietario sobre merge del PR #128 y destino de `6c9a87b` \| Blocked \| Commit `6c9a87b` no autorizado retroactivamente; PR #128 abierto y publicado; merge pendiente \| |
| reference | `REGISTERS/TRACEABILITY.md:103` | - D2-P0.1: `TASK-0023` → `Completed` (piloto documental); `TASK-0024` → `Completed` (corrección, revisión final CORRECTION_REVIEW PASS y suite final OK); `TASK-0025` → `Blocked` (decisión del propietario sobre merge del PR #128 y destino de `6c9a87b`; FORMAL_CLOSURE BLOCKED); `TASK-0026` → `Completed` (cierre técnico/documental, `AEO-EVD-0011`); `TASK-0027` → `Proposed` (declarar `profiles.work` y revisar ceremonia); `TASK-0028` → `Completed` (implementación funcional `se audit ids`, `AEO-EVD-0012`, publicada en PR #128 según `AEO-EVD-0013`; declared support, no contrato gobernado). |
| reference | `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:58` | \| TASK-0025 \| Blocked \| Blocked \| |
| reference | `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:221` | 6. ¿Se toma nota de la segunda revisión independiente (H2-H8 resueltos; N1-N4 resueltos; CORRECTION_REVIEW=PASS; FORMAL_CLOSURE=BLOCKED por propietario)? Tareas: TASK-0024 Completed tras el veredicto; TASK-0025 sigue Blocked. |
| reference | `SESSIONS/AEO-SES-D2-0001.md:86` | - TASK-0026 Completed (continuidad versionada). TASK-0025 Blocked. RSK-D2-0001 Open. |
| reference | `SESSIONS/AEO-SES-D2-0001.md:104` | - Tareas: TASK-0024 Completed tras el veredicto; TASK-0025 sigue Blocked. |
| reference | `SESSIONS/AEO-SES-D2-0002-CONTINUITY.md:63` | \| `TASK-0025` \| Blocked por merge del PR #128 y destino de `6c9a87b` \| Blocked \| |
| reference | `SESSIONS/AEO-SES-D2-0002.md:32` | \| Planner \| `ses_d97b464a5ffet8vRptAQGyxtdC` \| `nvidia/nemotron-3.5-super-vl-120b-a12b` \| Estado, tareas y backlog (TASK-0028, TASK-0027, TASK-0025) \| Completado \| |
| reference | `SESSIONS/AEO-SES-D2-0002.md:80` | \| `TASK-0025` \| Blocked: merge del PR #128 y destino de `6c9a87b` \| |
| reference | `STATUS.md:27` | AEO está en D2 (piloto documental P0.1), **In Progress**. D0 y D1 están cerradas (`be854d7`, `ef5f4ae`). Cierre técnico y documental de D2-P0.1 completado: `TASK-0026` `Completed` con `AEO-EVD-0011` registrada y commit local de cierre `ea8acd4`; `TASK-0025` `Blocked` por la decisión pendiente sobre el destino de `6c9a87b` y el merge del PR #128. Implementación local `se audit ids` entregada como `DECLARED_SUPPORT` (`AEO-EVD-0012`). PR #128 abierto con 7 commits, CI 3/3 PASS y 0 reviews; sin merge. `6c9a87b` sigue sin autorización retroactiva y `P0.1-12` INCUMPLIDO; D2 no se reconoce cerrada formalmente. No se escribió memoria auxiliar y G2/G3 siguen pendientes de aprobación del propietario. |
| reference | `STATUS.md:81` | \| `AEO-TASK-0025` Decisión del propietario sobre merge del PR #128 y destino de `6c9a87b` \| **Blocked** \| `TASK-0023`, `TASK-0024` \| SHEMASOFT (propietario) \| |
| reference | `STATUS.md:84` | `TASK-0006` y `TASK-0007` quedaron `Completed` con la entrega D0 (`be854d7`, `AEO-EVD-0004`). `TASK-0010` a `TASK-0022` quedaron `Completed` con la entrega D1 (`ef5f4ae`). `TASK-0023` quedó `Completed` como ejecución histórica del piloto (no aprobado; `P0.1-5`, `P0.1-8` y `P0.1-12` sin reclasificar; `P0.1-7` PARTIAL). `TASK-0024` está `Completed` (evidencia `AEO-EVD-0009` y `AEO-EVD-0010`; CORRECTION_REVIEW=PASS). `TASK-0026` está `Completed` (cierre técnico/documental de D2-P0.1; `AEO-EVD-0011` registrada; commit local de cierre `ea8acd4`). `TASK-0027` está `Proposed` (declarar profiles.work y revisar ceremonia; `REQ-0005`; perfil ausente y early return de `se ceremony`, sin inventar campos). `TASK-0028` está `Completed` (implementación local `se audit ids` como `DECLARED_SUPPORT`; evidencia `AEO-EVD-0012` registrada por Analyst; autorización del propietario cubrió implementación local; vía `DECLARED_SUPPORT` no exige ADR ni VERSION). `TASK-0025` está `Blocked` por la decisión pendiente sobre el destino de `6c9a87b` y el merge del PR #128; push y PR ya fueron autorizados y ejecutados, el merge no. |
| reference | `STATUS.md:109` | \| `AEO-RSK-D2-0001` D2 sin cierre formal y decisión pendiente sobre `6c9a87b` y PR #128 \| Medium \| Open - `6c9a87b` no autorizado retroactivamente; PR #128 abierto; merge pendiente; D2 no cerrada formalmente; `TASK-0025` bloqueada \| |
| reference | `STATUS.md:113` | 1. `TASK-0025` **Blocked**: `6c9a87b` se creó sin autorización y el merge del PR #128 no está autorizado. Push y PR ya fueron autorizados y ejecutados (2026-12-13); la ruta es la decisión del propietario sobre el destino de `6c9a87b` y el merge. No se ejecuta merge, release ni despliegue mientras no exista esa decisión. |

### `TASK-0026` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/TASKS.md:539` | ## AEO-TASK-0026 — Cerrar técnica y documentalmente D2-P0.1 |
| field (canónica) | `REGISTERS/TASKS.md:543` | \| ID canonico \| `TASK-0026` \| |
| index | `REGISTERS/TASKS.md:50` | \| `TASK-0026` \| `AEO-TASK-0026` \| Cierre \| Cierre tecnico y documentalmente de D2-P0.1 \| `REQ-0005`, `REQ-0012` \| Completed \| |
| reference | `ARCHITECTURE/ROADMAP.md:77` | - Piloto documental P0.1 ejecutado el 2026-12-11 sobre 55 archivos `.md` (snapshot D2 original `6c9a87b`, HEAD de inicio / base de corrección; valores historicos inalterados). Cierre técnico y documentalmente de D2-P0.1 completado: `TASK-0026` `Completed`; `TASK-0024` `Completed`; CORRECTION_REVIEW=PASS; FORMAL_CLOSURE=BLOCKED solo por propietario. |
| reference | `REGISTERS/EVIDENCE.md:470` | - `AEO-EVD-0011` no congela el conteo vigente: tras añadir esta evidencia y las tareas `TASK-0026`/`TASK-0027`/`TASK-0028`, el conteo reproducible es el comando, no una cifra congelada. |
| reference | `REGISTERS/EVIDENCE.md:471` | - El cierre técnico/documental (`TASK-0026` Completed) no es cierre formal de D2. `TASK-0025` sigue `Blocked`, `RSK-D2-0001` sigue `Open`, `FORMAL_CLOSURE` sigue `BLOCKED` a la espera de la decisión del propietario sobre `6c9a87b`. |
| reference | `REGISTERS/EVIDENCE.md:475` | **Relaciones:** `AEO-EVD-0009`, `AEO-EVD-0010`, `TASK-0025`, `TASK-0026`, `TASK-0027`, `TASK-0028`, `REQ-0005`, `REQ-0012`, `AEO-RSK-D2-0001`. |
| reference | `REGISTERS/EVIDENCE.md:552` | **Relaciones:** `AEO-EVD-0009`, `AEO-EVD-0011`, `AEO-EVD-0012`, `TASK-0025`, `TASK-0026`, `TASK-0028`, `REQ-0005`, `REQ-0012`, `AEO-RSK-D2-0001`, `SESSIONS/AEO-SES-D2-0002`, PR #128. |
| reference | `REGISTERS/TASKS.md:50` | \| `TASK-0026` \| `AEO-TASK-0026` \| Cierre \| Cierre tecnico y documentalmente de D2-P0.1 \| `REQ-0005`, `REQ-0012` \| Completed \| |
| reference | `REGISTERS/TRACEABILITY.md:27` | \| `AEO-REQ-0005` Gobernanza \| `AEO-TASK-0001`, `AEO-TASK-0002`, `AEO-TASK-0004`, `AEO-TASK-0025` (Blocked), `AEO-TASK-0026` (Completed) \| `AEO-TASK-0005` \| `ADR-1001` \| `AEO-EVD-0001`, `AEO-EVD-0003`, `AEO-EVD-0011`, `AEO-EVD-0013` \| In Progress \| |
| reference | `REGISTERS/TRACEABILITY.md:34` | \| `AEO-REQ-0012` Primer recorrido P0 \| `AEO-TASK-0020` (SDD), `AEO-TASK-0021` (backlog), `AEO-TASK-0023` (piloto P0.1), `AEO-TASK-0025` (merge del PR #128 y destino de `6c9a87b`; Blocked), `AEO-TASK-0026` (Completed), `AEO-TASK-0028` (Completed) \| `AEO-TASK-0022` (pruebas), `AEO-TASK-0024` (auditoría reproducible) \| `ADR-1005` (propuesta) \| `ARCHITECTURE/SDD-P0.md`, `REGISTERS/BACKLOG-P0.md`, `REGISTERS/ID-AUDIT.md`, `AEO-EVD-0009`, `AEO-EVD-0010`, `AEO-EVD-0011`, `AEO-EVD-0012`, `AEO-EVD-0013`, commit `ef5f4ae` \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:57` | \| `AEO-TASK-0026` Cierre técnico/documental D2-P0.1 y preparación del siguiente incremento \| Completed \| `AEO-EVD-0011` \| `REGISTERS/EVIDENCE.md` \| |
| reference | `REGISTERS/TRACEABILITY.md:58` | \| `AEO-TASK-0027` Declarar `profiles.work` y revisar ceremonia \| Proposed \| `TASK-0026` \| `AEO-EVD-0011` \| |
| reference | `REGISTERS/TRACEABILITY.md:103` | - D2-P0.1: `TASK-0023` → `Completed` (piloto documental); `TASK-0024` → `Completed` (corrección, revisión final CORRECTION_REVIEW PASS y suite final OK); `TASK-0025` → `Blocked` (decisión del propietario sobre merge del PR #128 y destino de `6c9a87b`; FORMAL_CLOSURE BLOCKED); `TASK-0026` → `Completed` (cierre técnico/documental, `AEO-EVD-0011`); `TASK-0027` → `Proposed` (declarar `profiles.work` y revisar ceremonia); `TASK-0028` → `Completed` (implementación funcional `se audit ids`, `AEO-EVD-0012`, publicada en PR #128 según `AEO-EVD-0013`; declared support, no contrato gobernado). |
| reference | `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:57` | \| TASK-0026 (continuidad versionada sesión+CONTINUITY+INDEX+commits) \| Completado \| Completed \| |
| reference | `SESSIONS/AEO-SES-D2-0001.md:86` | - TASK-0026 Completed (continuidad versionada). TASK-0025 Blocked. RSK-D2-0001 Open. |
| reference | `STATUS.md:27` | AEO está en D2 (piloto documental P0.1), **In Progress**. D0 y D1 están cerradas (`be854d7`, `ef5f4ae`). Cierre técnico y documental de D2-P0.1 completado: `TASK-0026` `Completed` con `AEO-EVD-0011` registrada y commit local de cierre `ea8acd4`; `TASK-0025` `Blocked` por la decisión pendiente sobre el destino de `6c9a87b` y el merge del PR #128. Implementación local `se audit ids` entregada como `DECLARED_SUPPORT` (`AEO-EVD-0012`). PR #128 abierto con 7 commits, CI 3/3 PASS y 0 reviews; sin merge. `6c9a87b` sigue sin autorización retroactiva y `P0.1-12` INCUMPLIDO; D2 no se reconoce cerrada formalmente. No se escribió memoria auxiliar y G2/G3 siguen pendientes de aprobación del propietario. |
| reference | `STATUS.md:84` | `TASK-0006` y `TASK-0007` quedaron `Completed` con la entrega D0 (`be854d7`, `AEO-EVD-0004`). `TASK-0010` a `TASK-0022` quedaron `Completed` con la entrega D1 (`ef5f4ae`). `TASK-0023` quedó `Completed` como ejecución histórica del piloto (no aprobado; `P0.1-5`, `P0.1-8` y `P0.1-12` sin reclasificar; `P0.1-7` PARTIAL). `TASK-0024` está `Completed` (evidencia `AEO-EVD-0009` y `AEO-EVD-0010`; CORRECTION_REVIEW=PASS). `TASK-0026` está `Completed` (cierre técnico/documental de D2-P0.1; `AEO-EVD-0011` registrada; commit local de cierre `ea8acd4`). `TASK-0027` está `Proposed` (declarar profiles.work y revisar ceremonia; `REQ-0005`; perfil ausente y early return de `se ceremony`, sin inventar campos). `TASK-0028` está `Completed` (implementación local `se audit ids` como `DECLARED_SUPPORT`; evidencia `AEO-EVD-0012` registrada por Analyst; autorización del propietario cubrió implementación local; vía `DECLARED_SUPPORT` no exige ADR ni VERSION). `TASK-0025` está `Blocked` por la decisión pendiente sobre el destino de `6c9a87b` y el merge del PR #128; push y PR ya fueron autorizados y ejecutados, el merge no. |

### `TASK-0027` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/TASKS.md:560` | ## AEO-TASK-0027 — Declarar profiles.work y revisar ceremonia |
| field (canónica) | `REGISTERS/TASKS.md:564` | \| ID canonico \| `TASK-0027` \| |
| index | `REGISTERS/TASKS.md:51` | \| `TASK-0027` \| `AEO-TASK-0027` \| Planificacion \| Declarar profiles.work y revisar ceremonia \| `REQ-0005` \| Proposed \| |
| reference | `REGISTERS/BACKLOG-P0.md:161` | Dependencias: `TASK-0025` (decisión del propietario sobre merge del PR #128 y destino de `6c9a87b`, sigue `Blocked`), `TASK-0027` (profiles.work y ceremonia, sigue `Proposed`). Evidencia: `AEO-EVD-0009` (auditoría de IDs), `AEO-EVD-0010` (revisión independiente), `AEO-EVD-0012` (implementación local, registrada por Analyst), `AEO-EVD-0013` (publicación del PR #128). |
| reference | `REGISTERS/EVIDENCE.md:464` | \| M \| Ceremonia: `se_core/ceremony.py` early return líneas 257-266 cuando `profile_declared=False`; `failures=[]` y PASS aunque CLI imprime `spec_required=True receipt_required=True`. `profiles.work` ausente es limitación explícita; `TASK-0027` Proposed, sin inventar campos ni elegir modo \| `SCRIPTS/se_core/ceremony.py`, `CORE/policies/ceremony.json` \| VERIFIED \| Early return documentado \| |
| reference | `REGISTERS/EVIDENCE.md:470` | - `AEO-EVD-0011` no congela el conteo vigente: tras añadir esta evidencia y las tareas `TASK-0026`/`TASK-0027`/`TASK-0028`, el conteo reproducible es el comando, no una cifra congelada. |
| reference | `REGISTERS/EVIDENCE.md:475` | **Relaciones:** `AEO-EVD-0009`, `AEO-EVD-0010`, `TASK-0025`, `TASK-0026`, `TASK-0027`, `TASK-0028`, `REQ-0005`, `REQ-0012`, `AEO-RSK-D2-0001`. |
| reference | `REGISTERS/EVIDENCE.md:510` | \| I \| `TASK-0028` Completed con `AEO-EVD-0012` y sesión D2-0002; `TASK-0025` Blocked; `TASK-0027` Proposed; `FORMAL_CLOSURE` BLOCKED \| `REGISTERS/TASKS.md`, `REGISTERS/TRACEABILITY.md` \| VERIFIED \| Estados de tareas \| |
| reference | `REGISTERS/EVIDENCE.md:523` | **Relaciones:** `AEO-EVD-0009`, `AEO-EVD-0010`, `AEO-EVD-0011`, `AEO-EVD-0013`, `TASK-0025`, `TASK-0027`, `TASK-0028`, `REQ-0012`, `AEO-RSK-D2-0001`, `SESSIONS/AEO-SES-D2-0002`. |
| reference | `REGISTERS/TASKS.md:51` | \| `TASK-0027` \| `AEO-TASK-0027` \| Planificacion \| Declarar profiles.work y revisar ceremonia \| `REQ-0005` \| Proposed \| |
| reference | `REGISTERS/TASKS.md:591` | \| Dependencias \| `TASK-0025`, `TASK-0027` \| |
| reference | `REGISTERS/TASKS.md:602` | **Resultado:** `SCRIPTS/se_core/cli.py`, `SCRIPTS/se_core/commands.py`, `TESTS/test_aeo_id_audit_cli.py`, `TESTS/test_cli_contract_boundary.py` y `COMMANDS/README.md` entregados como DECLARED_SUPPORT. La autorización del propietario cubrió la implementación local; la vía DECLARED_SUPPORT no exige ADR ni VERSION. La futura promoción a una entrada en `COMMANDS/commands.json` (sin ID asignada) requeriría contrato gobernado con ADR + VERSION y no se inicia. `TASK-0025` sigue `Blocked` (merge del PR #128 y destino de `6c9a87b`) y `TASK-0027` sigue `Proposed` (perfil/futura promoción gobernada). |
| reference | `REGISTERS/TRACEABILITY.md:58` | \| `AEO-TASK-0027` Declarar `profiles.work` y revisar ceremonia \| Proposed \| `TASK-0026` \| `AEO-EVD-0011` \| |
| reference | `REGISTERS/TRACEABILITY.md:103` | - D2-P0.1: `TASK-0023` → `Completed` (piloto documental); `TASK-0024` → `Completed` (corrección, revisión final CORRECTION_REVIEW PASS y suite final OK); `TASK-0025` → `Blocked` (decisión del propietario sobre merge del PR #128 y destino de `6c9a87b`; FORMAL_CLOSURE BLOCKED); `TASK-0026` → `Completed` (cierre técnico/documental, `AEO-EVD-0011`); `TASK-0027` → `Proposed` (declarar `profiles.work` y revisar ceremonia); `TASK-0028` → `Completed` (implementación funcional `se audit ids`, `AEO-EVD-0012`, publicada en PR #128 según `AEO-EVD-0013`; declared support, no contrato gobernado). |
| reference | `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:60` | \| TASK-0027 (ceremonia) \| Proposed \| Proposed — `profiles.work` ausente; `se ceremony` exit 0 con early return "nothing is required"; limitación explícita; no se elige un modo \| |
| reference | `SESSIONS/AEO-SES-D2-0001.md:91` | - `profiles.work` ausente; `se ceremony` exit 0 con early return y nota "nothing is required". Limitación explícita registrada; TASK-0027 Proposed. No se elige un modo de trabajo. |
| reference | `SESSIONS/AEO-SES-D2-0002-CONTINUITY.md:64` | \| `TASK-0027` (ceremonia) \| Proposed \| `profiles.work` ausente; `se ceremony` exit 0 con early return "nothing is required"; limitación explícita; no se elige un modo \| |
| reference | `SESSIONS/AEO-SES-D2-0002.md:32` | \| Planner \| `ses_d97b464a5ffet8vRptAQGyxtdC` \| `nvidia/nemotron-3.5-super-vl-120b-a12b` \| Estado, tareas y backlog (TASK-0028, TASK-0027, TASK-0025) \| Completado \| |
| reference | `SESSIONS/AEO-SES-D2-0002.md:81` | \| `TASK-0027` \| Proposed (ceremonia) \| |
| reference | `STATUS.md:84` | `TASK-0006` y `TASK-0007` quedaron `Completed` con la entrega D0 (`be854d7`, `AEO-EVD-0004`). `TASK-0010` a `TASK-0022` quedaron `Completed` con la entrega D1 (`ef5f4ae`). `TASK-0023` quedó `Completed` como ejecución histórica del piloto (no aprobado; `P0.1-5`, `P0.1-8` y `P0.1-12` sin reclasificar; `P0.1-7` PARTIAL). `TASK-0024` está `Completed` (evidencia `AEO-EVD-0009` y `AEO-EVD-0010`; CORRECTION_REVIEW=PASS). `TASK-0026` está `Completed` (cierre técnico/documental de D2-P0.1; `AEO-EVD-0011` registrada; commit local de cierre `ea8acd4`). `TASK-0027` está `Proposed` (declarar profiles.work y revisar ceremonia; `REQ-0005`; perfil ausente y early return de `se ceremony`, sin inventar campos). `TASK-0028` está `Completed` (implementación local `se audit ids` como `DECLARED_SUPPORT`; evidencia `AEO-EVD-0012` registrada por Analyst; autorización del propietario cubrió implementación local; vía `DECLARED_SUPPORT` no exige ADR ni VERSION). `TASK-0025` está `Blocked` por la decisión pendiente sobre el destino de `6c9a87b` y el merge del PR #128; push y PR ya fueron autorizados y ejecutados, el merge no. |

### `TASK-0028` — DEFINED

| Tipo | Archivo:línea | Texto |
|---|---|---|
| heading (canónica) | `REGISTERS/TASKS.md:583` | ## AEO-TASK-0028 — Autorizar e implementar `se audit ids` |
| field (canónica) | `REGISTERS/TASKS.md:587` | \| ID canonico \| `TASK-0028` \| |
| index | `REGISTERS/TASKS.md:52` | \| `TASK-0028` \| `AEO-TASK-0028` \| Creacion \| Autorizar e implementar `se audit ids` \| `REQ-0012` \| Completed \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:9` | \| Base observada \| `HEAD publicado = a14300664821153504a4202dd3115f891cbbcb27` (PR #128, `AEO-EVD-0013`); `270a0f8` cierre técnico y `34a90b0` corrección; `6c9a87b06b7ef5e2123a9704f72fb7ba5dc98c4a` solo commit original D2 no autorizado; implementación `se audit ids` como DECLARED_SUPPORT con `AEO-EVD-0012` (Analyst), `AEO-EVD-0013` (publicación) y `AEO-SES-D2-0002` (Documentation), `TASK-0028` Completed; `CORRECTION_REVIEW=PASS`, `IMPLEMENTATION_REVIEW=PASS`, `FORMAL_CLOSURE=BLOCKED`; suite completa coordinador: 1834 tests, OK (skipped=2), 300.010 s; auditor 122 IDs / 118+4 / 0 sin definición (snapshot `34a90b0`) y 129 IDs vigentes 2026-12-13; doc_links 5/5; validate PASS 2.105 ms; `D2` no cerrada \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:26` | 6. `AEO-EVD-0012` (Analyst) y `AEO-SES-D2-0002` (Documentation): implementación funcional real del comando `se audit ids` (adaptador fino sobre el motor existente `SCRIPTS/aeo_id_audit.py`, sin reconstruirlo), registrada como DECLARED_SUPPORT en el CLI (no contrato gobernado), con `TASK-0028` Completed y 9 pruebas nuevas; 73 pruebas específicas PASS; suite completa 1834 OK (skipped=2), 300.010 s; `IMPLEMENTATION_REVIEW=PASS`. Commit de implementación pendiente; `commands.json`/`VERSION`/adaptadores intactos; futura promoción a una entrada en `COMMANDS/commands.json` (sin ID asignada) con ADR + `VERSION` no iniciada. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:70` | \| C3 — Selección y coordinación de agentes \| `ARCHITECTURE/TO_BE.md:62-71` \| `PARTIAL` (solo corrección actual; el piloto original sigue `DESIGN-ONLY`) \| `ARCHITECTURE/TO_BE.md:62-71` y `ARCHITECTURE/COMPONENTS.md:38-48` son diseño. Piloto original: un solo agente simuló roles, sin delegación (`SESSIONS/AEO-SES-D2-0001.md:229-233`). Corrección actual: selección y delegación real identificables, con `AEO-EVD-0010` (`REGISTERS/EVIDENCE.md:383-416`) y sessionIDs de subagentes (`ses_d97b46469ffeJKswVHW3hgO4g6` Tester, `ses_d97b464a6ffePynELHOo0yp2R7` Documentation, `ses_d97b464a5ffet8vRptAQGyxtdC` Planner, `ses_d97b464a2ffddVmnKqUNN0RJSz` Analyst, `ses_d97b46467ffekqiUH5rtJ3Lt6I` Architect, `ses_d97a1261dffejvNKZbPo1srtbD` Implementer). Evidencia funcional adicional: comando `se audit ids` implementado (`AEO-EVD-0012`, `AEO-SES-D2-0002`, `TASK-0028` Completed) como DECLARED_SUPPORT del CLI; suite 1834 OK (skipped=2), 300.010 s; `IMPLEMENTATION_REVIEW=PASS`. No es `VERIFIED`: falta recorrido completo aprobado y cierre de D2; la implementación del comando no reclasifica `P0.1-5/8/12`. \| Recorrido completo aprobado, cierre formal de D2, informe final verificable y autorización del propietario para publicar. \| |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:78` | **Lectura de la tabla:** `BLOCKED` en C9 no significa que la matriz no exista; significa que su verificación está impedida por la decisión pendiente y por el incumplimiento documentado. Ninguna fila alcanza `VERIFIED`. El piloto ORIGINAL mantiene C3 sin delegación real, C5 sin revisión independiente y `P0.1-5`/`P0.1-8`/`P0.1-12` como `INCUMPLIDO` (`SESSIONS/AEO-SES-D2-0001.md:229-233,156,163,175,190`); `AEO-EVD-0010` no los reclasifica ni aprueba el commit `6c9a87b` (`REGISTERS/EVIDENCE.md:411`). En la corrección actual, C3 pasa a `PARTIAL` porque hay selección y delegación real identificable con `AEO-EVD-0010` y sessionIDs de subagentes, pero sin recorrido completo aprobado ni cierre; C5 sigue `PARTIAL` como capacidad P0 porque falta recorrido completo aprobado y cierre de D2, no porque la revisión local haya fallado (la revisión final es `CORRECTION_REVIEW=PASS` tras resolver N1-N4). La implementación funcional `se audit ids` (AEO-EVD-0012, `TASK-0028` Completed, suite 1834 OK, `IMPLEMENTATION_REVIEW=PASS`) aporta evidencia observable en C3, C4, C5 y C7, pero no eleva ningún estado a `VERIFIED`: el recorrido P0 aprobado y el cierre formal de D2 siguen faltando, y `P0.1-5/8/12` permanecen `INCUMPLIDO`. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:91` | D1 (`ef5f4ae`) produjo arquitectura, ADRs, SDD-P0, backlog y estrategia de pruebas; todo eso es diseño. El piloto D2 original (`6c9a87b`) fue documental, de un solo agente y con roles simulados; ejerció partes de C1, C2, C4, C6 y C7, pero sin los artefactos ni la independencia que exige `VERIFIED`. La corrección actual (2026-12-12) usa subagentes reales y revisión independiente adversarial (`AEO-EVD-0010`), lleva C3 a `PARTIAL` y mantiene C5 en `PARTIAL` porque falta recorrido P0 completo aprobado y cierre formal de D2, no por fallo de revisión local (la revisión final es `CORRECTION_REVIEW=PASS` tras resolver N1-N4). Implementación funcional real: `se audit ids` existe como DECLARED_SUPPORT (`AEO-EVD-0012` Analyst, `AEO-SES-D2-0002` Documentation, `TASK-0028` Completed, commit de implementación pendiente), 9 pruebas nuevas, 73 pruebas específicas PASS, suite completa 1834 OK (skipped=2), 300.010 s, `IMPLEMENTATION_REVIEW=PASS`; `commands.json`/`VERSION`/adaptadores intactos, futura promoción a una entrada en `COMMANDS/commands.json` (sin ID asignada) con ADR + `VERSION` no iniciada. C3 ya no es `DESIGN-ONLY` para el estado vigente de la corrección, pero no alcanza `VERIFIED` porque falta recorrido completo aprobado y cierre de D2. C8 está fuera de P0 (`NOT IMPLEMENTED`). C9 sigue `BLOCKED` por el commit no autorizado y la decisión del propietario pendiente. |
| reference | `ARCHITECTURE/C1-C9-ASSESSMENT.md:243` | - `AEO-EVD-0009` está registrada como `VERIFIED` en `REGISTERS/EVIDENCE.md:33,340-378`; acredita solo la auditoría reproducible de IDs (comandos, métricas, retractación de las 280 huérfanas). No acredita delegación ni revisión independiente. `AEO-EVD-0010` está registrada como `VERIFIED / BLOCKED` en `REGISTERS/EVIDENCE.md:34,383-416`; acredita delegación multiagente real y revisión independiente adversarial, con veredicto `PARTIAL` en el registro (estado previo); revisión final `CORRECTION_REVIEW=PASS` tras resolver N1-N4. `AEO-EVD-0012` (Analyst) y `AEO-SES-D2-0002` (Documentation) registran la implementación funcional real de `se audit ids` como DECLARED_SUPPORT del CLI, con `TASK-0028` Completed, 9 pruebas nuevas, 73 pruebas específicas PASS, suite 1834 OK y `IMPLEMENTATION_REVIEW=PASS`; commit de implementación pendiente. |
| reference | `ARCHITECTURE/ROADMAP.md:79` | - Implementación local entregada (`DECLARED_SUPPORT`): `se audit ids` sobre `SCRIPTS/aeo_id_audit.py` sin reconstruir el motor; `TASK-0028` `Completed`; evidencia `AEO-EVD-0012` (registrada por Analyst); 73 pruebas específicas PASS; revisor IMPLEMENTATION_REVIEW=PASS; suite completa 1834 tests `OK (skipped=2)`, 300.010 s, exit 0; `se validate` PASS. Baseline anterior `270a0f8`; commit de implementación `a143006`, publicado en el PR #128 (`AEO-EVD-0013`, 7 commits, CI 3/3 PASS, 0 reviews). |
| reference | `REGISTERS/EVIDENCE.md:466` | \| O \| Propuesta DESIGN-ONLY: `se audit ids` como adaptador fino del motor, archivos candidatos `cli.py`/`commands.py` y pruebas nuevas; alternativa standalone `SCRIPTS/se_audit_ids.py`; `TASK-0028` Blocked, sin implementación iniciada \| Diseño propuesto, no implementado \| DESIGN-ONLY \| No implementado \| |
| reference | `REGISTERS/EVIDENCE.md:470` | - `AEO-EVD-0011` no congela el conteo vigente: tras añadir esta evidencia y las tareas `TASK-0026`/`TASK-0027`/`TASK-0028`, el conteo reproducible es el comando, no una cifra congelada. |
| reference | `REGISTERS/EVIDENCE.md:475` | **Relaciones:** `AEO-EVD-0009`, `AEO-EVD-0010`, `TASK-0025`, `TASK-0026`, `TASK-0027`, `TASK-0028`, `REQ-0005`, `REQ-0012`, `AEO-RSK-D2-0001`. |
| reference | `REGISTERS/EVIDENCE.md:510` | \| I \| `TASK-0028` Completed con `AEO-EVD-0012` y sesión D2-0002; `TASK-0025` Blocked; `TASK-0027` Proposed; `FORMAL_CLOSURE` BLOCKED \| `REGISTERS/TASKS.md`, `REGISTERS/TRACEABILITY.md` \| VERIFIED \| Estados de tareas \| |
| reference | `REGISTERS/EVIDENCE.md:518` | - El cierre técnico de la implementación (`TASK-0028` Completed) no es cierre formal de D2. `TASK-0025` sigue `Blocked`, `RSK-D2-0001` sigue `Open`, `FORMAL_CLOSURE` sigue `BLOCKED` a la espera de la decisión del propietario sobre `6c9a87b`. |
| reference | `REGISTERS/EVIDENCE.md:523` | **Relaciones:** `AEO-EVD-0009`, `AEO-EVD-0010`, `AEO-EVD-0011`, `AEO-EVD-0013`, `TASK-0025`, `TASK-0027`, `TASK-0028`, `REQ-0012`, `AEO-RSK-D2-0001`, `SESSIONS/AEO-SES-D2-0002`. |
| reference | `REGISTERS/EVIDENCE.md:552` | **Relaciones:** `AEO-EVD-0009`, `AEO-EVD-0011`, `AEO-EVD-0012`, `TASK-0025`, `TASK-0026`, `TASK-0028`, `REQ-0005`, `REQ-0012`, `AEO-RSK-D2-0001`, `SESSIONS/AEO-SES-D2-0002`, PR #128. |
| reference | `REGISTERS/TASKS.md:52` | \| `TASK-0028` \| `AEO-TASK-0028` \| Creacion \| Autorizar e implementar `se audit ids` \| `REQ-0012` \| Completed \| |
| reference | `REGISTERS/TRACEABILITY.md:34` | \| `AEO-REQ-0012` Primer recorrido P0 \| `AEO-TASK-0020` (SDD), `AEO-TASK-0021` (backlog), `AEO-TASK-0023` (piloto P0.1), `AEO-TASK-0025` (merge del PR #128 y destino de `6c9a87b`; Blocked), `AEO-TASK-0026` (Completed), `AEO-TASK-0028` (Completed) \| `AEO-TASK-0022` (pruebas), `AEO-TASK-0024` (auditoría reproducible) \| `ADR-1005` (propuesta) \| `ARCHITECTURE/SDD-P0.md`, `REGISTERS/BACKLOG-P0.md`, `REGISTERS/ID-AUDIT.md`, `AEO-EVD-0009`, `AEO-EVD-0010`, `AEO-EVD-0011`, `AEO-EVD-0012`, `AEO-EVD-0013`, commit `ef5f4ae` \| Proposed \| |
| reference | `REGISTERS/TRACEABILITY.md:47` | - `TASK-0028` implementó `se audit ids` como `DECLARED_SUPPORT` (`AEO-EVD-0012`); el push y el PR fueron autorizados el 2026-12-13 y el PR #128 quedó abierto con 7 commits y CI 3/3 PASS (`AEO-EVD-0013`). El merge sigue pendiente. |
| reference | `REGISTERS/TRACEABILITY.md:59` | \| `AEO-TASK-0028` Autorizar e implementar `se audit ids` \| Completed \| `AEO-EVD-0012`, `AEO-EVD-0013`, sesión `AEO-SES-D2-0002` \| `REGISTERS/EVIDENCE.md`, `SESSIONS/AEO-SES-D2-0002.md` \| |
| reference | `REGISTERS/TRACEABILITY.md:103` | - D2-P0.1: `TASK-0023` → `Completed` (piloto documental); `TASK-0024` → `Completed` (corrección, revisión final CORRECTION_REVIEW PASS y suite final OK); `TASK-0025` → `Blocked` (decisión del propietario sobre merge del PR #128 y destino de `6c9a87b`; FORMAL_CLOSURE BLOCKED); `TASK-0026` → `Completed` (cierre técnico/documental, `AEO-EVD-0011`); `TASK-0027` → `Proposed` (declarar `profiles.work` y revisar ceremonia); `TASK-0028` → `Completed` (implementación funcional `se audit ids`, `AEO-EVD-0012`, publicada en PR #128 según `AEO-EVD-0013`; declared support, no contrato gobernado). |
| reference | `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:61` | \| TASK-0028 (`se audit ids`) \| Blocked \| Blocked por autorización/contrato; adaptador funcional sobre el auditor; no hay implementación nueva en este cierre \| |
| reference | `SESSIONS/AEO-SES-D2-0001.md:95` | - Adaptador funcional sobre el auditor de IDs; TASK-0028 Blocked por autorización/contrato. No hay implementación nueva en este cierre. |
| reference | `SESSIONS/AEO-SES-D2-0002-CONTINUITY.md:65` | \| `TASK-0028` (`se audit ids`) \| Completado \| Completed \| |
| reference | `SESSIONS/AEO-SES-D2-0002.md:32` | \| Planner \| `ses_d97b464a5ffet8vRptAQGyxtdC` \| `nvidia/nemotron-3.5-super-vl-120b-a12b` \| Estado, tareas y backlog (TASK-0028, TASK-0027, TASK-0025) \| Completado \| |
| reference | `SESSIONS/AEO-SES-D2-0002.md:79` | \| `TASK-0028` \| `se audit ids` — Completado \| |
| reference | `STATUS.md:84` | `TASK-0006` y `TASK-0007` quedaron `Completed` con la entrega D0 (`be854d7`, `AEO-EVD-0004`). `TASK-0010` a `TASK-0022` quedaron `Completed` con la entrega D1 (`ef5f4ae`). `TASK-0023` quedó `Completed` como ejecución histórica del piloto (no aprobado; `P0.1-5`, `P0.1-8` y `P0.1-12` sin reclasificar; `P0.1-7` PARTIAL). `TASK-0024` está `Completed` (evidencia `AEO-EVD-0009` y `AEO-EVD-0010`; CORRECTION_REVIEW=PASS). `TASK-0026` está `Completed` (cierre técnico/documental de D2-P0.1; `AEO-EVD-0011` registrada; commit local de cierre `ea8acd4`). `TASK-0027` está `Proposed` (declarar profiles.work y revisar ceremonia; `REQ-0005`; perfil ausente y early return de `se ceremony`, sin inventar campos). `TASK-0028` está `Completed` (implementación local `se audit ids` como `DECLARED_SUPPORT`; evidencia `AEO-EVD-0012` registrada por Analyst; autorización del propietario cubrió implementación local; vía `DECLARED_SUPPORT` no exige ADR ni VERSION). `TASK-0025` está `Blocked` por la decisión pendiente sobre el destino de `6c9a87b` y el merge del PR #128; push y PR ya fueron autorizados y ejecutados, el merge no. |
| reference | `STATUS.md:142` | 4. Revisar `REGISTERS/TASKS.md` (REGISTERS/TASKS.md) (`TASK-0010`..`TASK-0028`) y `REGISTERS/TRACEABILITY.md` (REGISTERS/TRACEABILITY.md). |
