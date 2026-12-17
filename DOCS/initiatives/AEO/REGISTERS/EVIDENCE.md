# EVIDENCE — Indice y detalle de evidencias

| Campo | Valor |
|---|---|
| Fuente de verdad | Este documento (PRE-D0, Markdown-first) |
| Clasificacion | `VERIFIED`, `REPORTED`, `DESIGN-ONLY`, `BLOCKED` (una sola etiqueta por afirmacion) |
| Ultima actualizacion | 2026-12-12 |

## Reglas

- `VERIFIED`: comprobado directamente con codigo, comando, prueba, API o registro reproducible.
- `REPORTED`: informado por un agente, propietario o fuente externa; no comprobado de forma independiente.
- `DESIGN-ONLY`: propuesta o diseno; no implementado.
- `BLOCKED`: no se pudo verificar o ejecutar por un impedimento documentado.
- Una evidencia que mezcla procedencias se registra como **afirmaciones separadas**, cada una con su etiqueta. No se usa una etiqueta combinada.
- No se eleva `REPORTED` a `VERIFIED` sin reproducir la comprobacion.
- Los logs crudos no se versionan; se registra comando, resultado y ubicacion cuando exista.
- Los registros de este documento son compactos; los campos ampliados se describen en `../TEMPLATES/README.md`.

## Resumen

| ID | Titulo | Clasificacion | Resultado |
|---|---|---|---|
| `AEO-EVD-0001` | Preflight de Puerta A | VERIFIED | PASS |
| `AEO-EVD-0002` | Validacion MANAGED de AEO | VERIFIED | PASS |
| `AEO-EVD-0003` | Inventario de creacion y estado Git | VERIFIED | PASS |
| `AEO-EVD-0004` | Auditoria estatica de memoria (informe del propietario) | REPORTED | 17 hallazgos |
| `AEO-EVD-0005` | P3.1 — integracion Git | VERIFIED | PASS |
| `AEO-EVD-0005` | P3.1 — metadatos de PR y checks de CI | REPORTED | INFO |
| `AEO-EVD-0006` | Saneamiento documental de PRE-D0 y validaciones finales | VERIFIED | PASS |
| `AEO-EVD-0007` | Publicacion, merge y CI de PRE-D0 | VERIFIED | PASS |
| `AEO-EVD-0008` | Desviacion de memoria: escritura no autorizada de MEM-0001 | REPORTED | INFO |
| `AEO-EVD-0009` | Auditoría reproducible de IDs AEO (D2-P0.1) | VERIFIED | PASS / 0 sin definición |
| `AEO-EVD-0010` | Delegación multiagente y revisión independiente de la corrección D2-P0.1 | VERIFIED | CORRECTION_REVIEW PASS |
| `AEO-EVD-0010` | Aprobación y cierre formal del propietario | BLOCKED | FORMAL_CLOSURE BLOCKED |
| `AEO-EVD-0011` | Cierre técnico/documental D2-P0.1 y preparación del siguiente incremento | VERIFIED | Cierre técnico PASS |
| `AEO-EVD-0011` | Cierre formal del propietario sobre `6c9a87b` y publicación | BLOCKED | FORMAL_CLOSURE BLOCKED |
| `AEO-EVD-0012` | Implementación funcional `se audit ids` como declared support | VERIFIED | Implementación técnica PASS |
| `AEO-EVD-0012` | Cierre formal y promoción a contrato gobernado del propietario | BLOCKED | FORMAL_CLOSURE BLOCKED |

**Nota:** `AEO-EVD-0005` contiene dos afirmaciones de distinta procedencia. Se listan por separado y comparten el mismo ID; no se duplica la definicion del registro.

**Nota:** `AEO-EVD-0009` contiene una afirmación histórica separada (`REPORTED`, retractada) que no se mezcla con las métricas reproducibles (`VERIFIED`).

---

## AEO-EVD-0001 — Preflight de Puerta A

| Campo | Valor |
|---|---|
| Fecha | 2026-12-10 |
| Entorno | Windows; Git 2.55.0.windows.3; Python 3.12.10 |
| Worktree de origen | `<source-worktree>` |
| Commit de referencia | `51ddc63df2145dd2b9e05c921481922ca8183c8d` |
| Metodo | Comandos Git de solo lectura y `git ls-remote` (sin `fetch`) |
| Clasificacion | VERIFIED |
| Resultado | PASS |
| Duracion | < 1 min |

**Que se comprobo:**

1. Repo canonico: `<repo-root>/.git`.
2. Worktree actual limpio; HEAD `51ddc63`.
3. `origin/main` vivo: `2a2cb3b8c8d94cd7c6f79ac84067a3f044c64328`.
4. `51ddc63` es ancestro de `origin/main` (`merge-base --is-ancestor` exit 0).
5. Rama `feat/adaptive-engineering-orchestrator-foundation` no existia local ni remotamente.
6. Ruta destino no existia; `<worktree-parent>` no existia.
7. `DOCS/initiatives` no existia; `DOCS/internal/` gitignored (`.gitignore:100`); `DOCS/initiatives` no ignorado.
8. `VERSION = 0.12.0`; `master_system_version` debe coincidir exactamente.
9. `ADR-1001` libre; sin `REQ/TASK/EVD` bajo `DOCS`.
10. Worktrees existentes inventariados; ninguno modificado.

**Limitaciones:** no se ejecuto `git fetch`; el estado remoto se consulto con `ls-remote`. No se uso CodeGraph (sin indice en el repo canonico).

**Relaciones:** `REQ-0005`, `REQ-0010`, `TASK-0001`.

---

## AEO-EVD-0002 — Validacion MANAGED de AEO

| Campo | Valor |
|---|---|
| Fecha | 2026-12-10 |
| Comando | `python SCRIPTS/se.py validate --project DOCS/initiatives/AEO` |
| Worktree | `<worktree-root>` |
| Commit | `2a2cb3b8c8d94cd7c6f79ac84067a3f044c64328` (sin commit nuevo) |
| Clasificacion | VERIFIED |
| Resultado | **PASS** (exit 0) en ambas ejecuciones |
| Duracion | 4.053 ms (34 archivos) y 1.841 ms (35 archivos, estado previo al saneamiento) |

**Que se comprobo:** manifiesto contra schema, floor de version (`0.12.0`), colecciones JSON existentes (ninguna en PRE-D0), policies y ceremonia.

**Salida:** `VALIDATE: PASS (schemas, agents, domains, project=MANAGED)` en las dos ejecuciones.

**Efectos secundarios:** ninguno. `MEMORY/` y `.se/` no existian antes ni despues; `git status` solo muestra `?? DOCS/initiatives/`; sin modificaciones trackeadas ni staged.

**Alcance y limitaciones:** `se validate` valida el manifiesto MANAGED, los schemas y las colecciones JSON. **No** valida enlaces Markdown ni la semantica o el contenido de los registros Markdown. El `PASS` no equivale a una validacion integral de todos los bytes del arbol documental. Verificacion manual adicional en esa pasada: 55 enlaces relativos revisados, 0 rotos.

**Relaciones:** `REQ-0001`, `REQ-0006`, `REQ-0007`, `TASK-0003`, `TASK-0005` (insumo de revision).

---

## AEO-EVD-0003 — Inventario de creacion y estado Git

| Campo | Valor |
|---|---|
| Fecha | 2026-12-10 |
| Worktree | `<worktree-root>` |
| Comando | `git status --porcelain=v1`; conteo de archivos; revision de rutas |
| Clasificacion | VERIFIED |
| Resultado | **PASS** |
| Duracion | < 1 min (inspeccion) |

**Que se comprobo:** 35 archivos bajo `DOCS/initiatives/AEO/` (34 de estructura + ADR-1001); un unico JSON (`PROJECT.json`); ningun archivo fuera de AEO; `git status` = `?? DOCS/initiatives/` unicamente; sin diffs trackeados ni staged; `DOCS/README.md` intacto; `MEMORY/` y `.se/` ausentes.

**Limitaciones:** conteo e inspeccion manual; no acredita la semantica ni la exactitud del contenido de cada documento.

**Relaciones:** `REQ-0001`, `REQ-0003`, `REQ-0009`, `TASK-0002`, `TASK-0004`.

---

## AEO-EVD-0004 — Auditoria estatica de memoria (informe del propietario)

| Campo | Valor |
|---|---|
| Fecha del informe | 2026-12-10 |
| Fuente | Informe de auditoria read-only entregado por el propietario |
| Metodo | Lectura estatica de codigo, schemas, tests y artefactos runtime |
| Clasificacion | **REPORTED** |
| Resultado | 17 hallazgos |
| Revalidacion | D0 (`AEO-TASK-0007`) |

**Advertencia:** este informe no se re-ejecuto en PRE-D0. Las rutas y numeros de linea son pistas iniciales y pueden cambiar. No se eleva a `VERIFIED` sin reproducir la comprobacion.

**Hallazgos conservados:**

1. `--scope` no enruta ni filtra stores; se guarda e indexa como dato.
2. `--supersedes` en `memory add` se acepta pero no crea la relacion.
3. `--related` en `memory add` no crea una relacion bidireccional validada.
4. `update`, `link`, `supersede` y `gc` no emiten eventos propios en el ledger actual.
5. `gc` puede borrar fisicamente y no es una operacion aprobada para AEO.
6. El MCP de memoria no resuelve correctamente la ruta de proyecto AEO bajo `DOCS/initiatives/`.
7. Los comandos de memoria pueden inicializar el store global y escribir manifiestos aunque la operacion sea de lectura.
8. `memory get` requiere `--project` para resolver el registro.
9. Los tags pueden actualizarse durante operaciones por `topic_key`.
10. La validacion MANAGED exige una estructura y version maestra coherentes.
11. `query.schema.json` tiene posibles diferencias de cobertura (por ejemplo, `session` y `prompt`).
12. `result.schema.json` tiene posibles diferencias respecto a las salidas del engine.
13. Los builders de auditoria pueden carecer de integracion en los flujos actuales.
14. `memory_search`/`memory_save` de MCP tienen limitaciones de parametros (`tags`, `dedupe`, `related`, `state`, TTL).
15. Conflictos de `memory add` pueden producir errores en salida humana.
16. Un test de lock podria referirse a una ruta antigua.
17. `ttl_days` no esta completamente expuesto o actualizado en CLI/engine.

**Referencias iniciales aportadas:** `SCHEMAS/memory/*`, `SCRIPTS/se_core/memory/*`, `SCRIPTS/se_core/mcp/memory_server.py`, `SCRIPTS/se_core/commands.py`, `SCRIPTS/se_core/cli.py`, `TESTS/test_memory_*`, `DOCS/reference/memory.md`. Se reubicaran en D0.

**Relaciones:** `REQ-0004`, `REQ-0007`, `REQ-0008`, `TASK-0007`.

---

## AEO-EVD-0005 — Verificacion de P3.1

| Campo | Valor |
|---|---|
| Fecha de verificacion | 2026-12-09 / 2026-12-10 |
| Fuente | Git local, refs remotas y API autenticada de GitHub |
| Clasificacion | Una etiqueta por afirmacion; ver tabla siguiente |
| Resultado | PASS (Git) e INFO (API-CI) |

**Afirmaciones separadas:**

| # | Afirmacion | Fuente | Clasificacion | Resultado |
|---|---|---|---|---|
| A | Integracion Git de P3.1: `51ddc63` es ancestro del merge `2a2cb3b`; arbol del commit y del merge `b46631b`; base `30b5a8c`; rama de origen `p3-1-phase2b-locking` | Git local y refs remotas (`git merge-base --is-ancestor`, `git rev-parse`, `git ls-remote`) | VERIFIED | PASS |
| B | Metadatos del PR #126: `closed`, `merged: true` | API autenticada de GitHub, consultada el 2026-12-09 | REPORTED | INFO |
| C | CI del PR #126: 3/3 checks `completed`/`success` (ubuntu, windows, bootstrap smoke) | API autenticada de GitHub, consultada el 2026-12-09 | REPORTED | INFO |

**Datos Git que sustentan la afirmacion A:**

| Dato | Valor |
|---|---|
| Commit de implementacion | `51ddc63df2145dd2b9e05c921481922ca8183c8d` |
| Merge commit | `2a2cb3b8c8d94cd7c6f79ac84067a3f044c64328` |
| Base | `main@30b5a8ccb4726a6ee13468ceb1eb65f884ef57fc` |
| Head | `p3-1-phase2b-locking@51ddc63...` |
| Arbol del commit y del merge | `b46631b9d83524f8cb49f7095e902abb4a88d5de` |

**Limitaciones:** la API publica sin autenticar devolvio 403 por rate limit; la consulta autenticada funciono. En Puerta B no se re-consulto la API; el merge y la ascendencia se verificaron con Git local y `ls-remote`. Por eso las afirmaciones B y C permanecen `REPORTED` y no se elevan.

**Relaciones:** `REQ-0001`, `TASK-0001` (insumo de la base aprobada).

---

## AEO-EVD-0006 — Saneamiento documental de PRE-D0 y validaciones finales

| Campo | Valor |
|---|---|
| Fecha | 2026-12-10 |
| Worktree | `<worktree-root>` |
| Commit / base | `2a2cb3b8c8d94cd7c6f79ac84067a3f044c64328` (sin commit nuevo) |
| Metodo | Saneamiento de los 12 hallazgos no bloqueantes; `python SCRIPTS/se.py validate --project DOCS/initiatives/AEO`; verificacion de enlaces relativos; auditoria de IDs; busqueda de rutas personales y secretos; inventario y `git status` |
| Duracion | 1.969 ms (validacion MANAGED) y < 1 min (comprobaciones manuales) |
| Clasificacion | VERIFIED |
| Resultado | PASS |

**Que se comprobo:**

1. `se validate --project` PASS sobre el arbol corregido.
2. Inventario de 36 archivos: los 35 previos mas `SESSIONS/AEO-SES-0001-CONTINUITY.md`.
3. Enlaces relativos de los 36 documentos: 0 rotos.
4. IDs `REQ/TASK/RSK/EVD/ADR/SES`: 0 definiciones duplicadas y 0 referencias AEO sin definir.
5. Ausencia de rutas absolutas personales y de secretos en el arbol documental.
6. `git status --porcelain=v1 -uall`: 36 untracked, 0 staged, 0 modificados, sin commits nuevos.

**Alcance y limitaciones:** `se validate` no valida enlaces ni semantica Markdown; el resto son comprobaciones manuales y scripts de inspeccion. Un `PASS` no declara aprobacion del propietario ni cierre de la sesion.

**Relaciones:** `REQ-0003`, `REQ-0006`, `REQ-0007`, `REQ-0009`, `TASK-0005` (insumo de revision).

---

## AEO-EVD-0007 — Publicacion, merge y CI de PRE-D0

| Campo | Valor |
|---|---|
| Fecha | 2026-12-10 |
| Fuente | Git local y API REST publica de GitHub (sin autenticar) |
| Metodo | `git fetch origin`; `git rev-parse`, `git merge-base --is-ancestor`, `git diff`, `git ls-tree`, `git cat-file`; `GET /repos/SHEMASOFT/SYSTEM-ENGINEERING/pulls/127`; `GET /repos/SHEMASOFT/SYSTEM-ENGINEERING/commits/<sha>/check-runs`; `GET /repos/SHEMASOFT/SYSTEM-ENGINEERING/actions/runs/<id>`; `GET /repos/SHEMASOFT/SYSTEM-ENGINEERING/rulesets/24925176` |
| Clasificacion | Una etiqueta por afirmacion; ver tabla siguiente |
| Resultado | PASS |
| Duracion | Consultas puntuales; sin cronometraje |

**Afirmaciones separadas:**

| # | Afirmacion | Fuente | Clasificacion | Resultado |
|---|---|---|---|---|
| A | Git: commit documental `6677723...`; merge `b364929...`; padres `2a2cb3b...` y `6677723...`; ancestro directo; arbol completo identico; subarbol AEO identico; 36/36 archivos y blobs iguales; diff vacio | Git local | VERIFIED | PASS |
| B | PR #127: `closed`, `merged: true`, fechas, base/head, 36 archivos, +3069, -0 | API REST publica de GitHub | VERIFIED | PASS |
| C | CI: 3/3 checks `completed`/`success` en el PR y 3/3 en el merge; obligatorios `windows-latest` y `ubuntu-latest` PASS | API REST publica de GitHub (registros de GitHub Actions) | VERIFIED | PASS |

**Datos Git que sustentan la afirmacion A:**

| Dato | Valor |
|---|---|
| Commit documental | `667772303e879daa4822d5097966bd17d2cc418a` |
| Merge commit | `b364929d706a2b4ac287e1a16626adeaeaac3186` |
| Padre 1 | `2a2cb3b8c8d94cd7c6f79ac84067a3f044c64328` |
| Padre 2 | `667772303e879daa4822d5097966bd17d2cc418a` |
| Ancestro directo | `git merge-base --is-ancestor 6677723 origin/main` exit 0 |
| Arbol del commit y de `origin/main` | `a9bd56a346425d8962b32981b060f1352ac725fa` |
| Subarbol AEO | `c60924794a923f566a8def551acfae829c898157` |
| Archivos AEO integrados | 36/36 |
| Blobs AEO iguales | 36/36 |
| `git diff 6677723 origin/main` | Vacio |

**Datos del PR que sustentan la afirmacion B:**

| Dato | Valor |
|---|---|
| Numero | #127 |
| URL | `https://github.com/SHEMASOFT/SYSTEM-ENGINEERING/pull/127` |
| Estado | `closed`; `merged: true` |
| Creado | 2026-12-10T06:29:54Z |
| Merge | 2026-12-10T06:36:03Z |
| Base | `main` @ `2a2cb3b8c8d94cd7c6f79ac84067a3f044c64328` |
| Head | `feat/adaptive-engineering-orchestrator-foundation` @ `667772303e879daa4822d5097966bd17d2cc418a` |
| Cambios | 1 commit, 36 archivos, +3069, -0 |
| Merge realizado por | `SHEMASOFT` |

**Datos de CI que sustentan la afirmacion C:**

| Ejecucion | Workflow / run | Evento | Resultado | Duracion |
|---|---|---|---|---|
| PR #127 | `CI` / `48487829352` | `pull_request` | `completed` / **`success`** | 245 s |
| Post-merge | `CI` / `48488673198` | `push` | `completed` / **`success`** | 245 s |

| Check | PR #127 | Post-merge |
|---|---|---|
| `windows-latest` | `success` (241 s) | `success` (240 s) |
| `ubuntu-latest` | `success` (101 s) | `success` (84 s) |
| `Windows bootstrap smoke (dry-run)` | `success` (48 s) | `success` (50 s) |

**Checks obligatorios:** el ruleset activo `main` (ID `24925176`) exige `windows-latest` y `ubuntu-latest` (integration GitHub Actions). Ambos pasaron en el PR y en el merge. No hubo checks pendientes ni fallidos.

**Limitaciones:**

- La API publica sin autenticar devolvio **401** en la consulta de proteccion de rama; los checks obligatorios se identificaron en el ruleset publico `24925176`.
- La API de estados legacy devuelve `pending` con `total_count: 0`; no hay estados legacy y no representan un gate obligatorio.
- Los resultados de CI se verificaron en los registros de GitHub Actions; **no se re-ejecuto CI**.
- La validacion del patch de cierre se registra en `STATUS.md` y `SESSIONS/AEO-SES-0001.md`; no forma parte de esta evidencia.

**Relaciones:** `REQ-0001`, `TASK-0005`, `TASK-0009`.

---

## AEO-EVD-0008 — Desviacion de memoria: escritura no autorizada de MEM-0001

| Campo | Valor |
|---|---|
| Fecha | 2026-12-10 |
| Fuente | Informe del agente (auto-declaracion) |
| Metodo | `se-memory-server memory_save` ejecutado por el agente durante la aplicacion del patch de cierre |
| Clasificacion | REPORTED |
| Resultado | INFO (desviacion reportada) |

**Descripcion de la desviacion:**

Durante la aplicacion del patch de cierre documental, el agente escribio un registro de memoria auxiliar (`MEM-0001`, `type: session`, `project_id: PRJ-GLOBAL`) utilizando la herramienta `se-memory-server memory_save`. El registro fue reportado como confirmado mediante `se-memory-server memory_get` (state `active`, `memory_id: MEM-0001`).

**Por que es una desviacion:**

La instruccion vigente prohibia escrituras de memoria durante esta actividad. La escritura de `MEM-0001` fue una operacion no autorizada informada por el agente, no solicitada ni aprobada por el propietario.

**Ubicacion y proyecto:**

- ID de memoria: `MEM-0001`
- Proyecto (store): `PRJ-GLOBAL` (almacenamiento global, no el proyecto AEO `PRJ-AEO`)
- No se utilizo el proyecto AEO como store.
- Tipo: `session`
- Scope: `project`

**Lo reportado vs. lo comprobado directamente:**

- Reportado por el agente: `MEM-0001` creada y confirmada mediante `memory_get`.
- Comprobado directamente: el agente ejecuto `memory_save` y `memory_get` y obtuvo respuestas de exito. No se realizo una verificacion independiente por un tercero ni por el propietario.

**Alcance y limitaciones:**

- Esta escritura de memoria **no constituye evidencia de cierre de sesion** ni **sustituye los documentos versionados**. El cierre formal de `AEO-SES-0001` requiere que el parche de cierre se versione en un commit autorizado.
- `MEM-0001` no fue creada dentro del proyecto AEO (`PRJ-AEO`) sino en el store global `PRJ-GLOBAL`.
- No se ejecuto ninguna operacion adicional de memoria despues de esta escritura.

**Prohibiciones respetadas despues de la desviacion:**

- No se agrego otra memoria.
- No se actualizo `MEM-0001`.
- No se elimino `MEM-0001`.
- No se ejecuto gc.
- No se consultaron otros stores.
- No se migraron registros.
- No se modifico el contenido de la memoria existente.

**Relaciones:** `REQ-0004` (memoria auxiliar subordinada), `TASK-0007` (revalidacion de memoria en D0).

---

## AEO-EVD-0009 — Auditoría reproducible de IDs AEO (D2-P0.1)

| Campo | Valor |
|---|---|
| Fecha | 2026-12-11 |
| Worktree | `<worktree-root>` (rama `feat/adaptive-engineering-orchestrator-foundation`, HEAD `6c9a87b06b7ef5e2123a9704f72fb7ba5dc98c4a`) |
| Fuente | `SCRIPTS/aeo_id_audit.py`; informe generado `REGISTERS/ID-AUDIT.md`; pruebas `TESTS/test_aeo_id_audit.py` |
| Método | Auditoría estática reproducible sobre el árbol Markdown; comparación con D1 `ef5f4ae`; validación MANAGED |
| Clasificación | Una etiqueta por afirmación; ver tabla siguiente |
| Resultado | PASS; 0 IDs sin definición y 0 ambiguas |
| Duración | 7.651 ms (`se validate`) |

**Comandos ejecutados:**

| Comando | Resultado |
|---|---|
| `python -X utf8 SCRIPTS/aeo_id_audit.py --root DOCS/initiatives/AEO --compare-ref ef5f4ae` | HEAD y D1 comparados; 0 IDs sin definición |
| `python -X utf8 SCRIPTS/aeo_id_audit.py --root DOCS/initiatives/AEO --ref ef5f4ae` | D1 aislado |
| `python -X utf8 SCRIPTS/se.py validate --project DOCS/initiatives/AEO` | PASS (7.651 ms) |

**Afirmaciones separadas:**

| # | Afirmación | Fuente | Clasificación | Resultado |
|---|---|---|---|---|
| A | HEAD `6c9a87b`: 55 archivos, 116 IDs únicas, 199 definiciones, 932 referencias, 112 definidas + 4 externas, 0 sin definición, 0 ambiguas | `SCRIPTS/aeo_id_audit.py` ejecutado el 2026-12-11 | VERIFIED | PASS |
| B | D1 `ef5f4ae`: 53 archivos, 115 IDs, 197 definiciones, 907 referencias; regex estrecho 919 ocurrencias/63 IDs/355 pares/17 sitios, frente a 927/63/360/17 en HEAD; `343 = 360 - 17` y `338 = 355 - 17`; los 17 sitios son definiciones o referencias reales, no huérfanas | `--compare-ref ef5f4ae` y `--ref ef5f4ae` | VERIFIED | PASS |
| C | Afirmación histórica del informe D2 original: "280 referencias a IDs no definidas como encabezados" | `SESSIONS/AEO-SES-D2-0001.md` sección 11 (2026-12-11) | REPORTED (retractada) | RETRACTED |

**Lectura de la afirmación C:** el informe D2 original contó como no definidas las referencias que no aparecían en encabezados `## ID — Título`; el auditor reproducible reconoce además el campo `ID canonico`, las tablas de registro y el prefijo `AEO-`. La afirmación de 280 huérfanas no es reproducible y queda retractada. No se eleva a `VERIFIED` el informe D2 original ni `AEO-EVD-0004`.

**Alcance y limitaciones:**

- La auditoría cuenta IDs, definiciones, referencias y pares ID+archivo; no valida la semántica de cada afirmación ni la corrección de los enlaces Markdown.
- `REGISTERS/ID-AUDIT.md` se excluye del escaneo para evitar autorreferencia; es un artefacto generado y debe regenerarse tras cambios documentales.
- `se validate` valida el manifiesto MANAGED y los schemas; no valida enlaces ni contenido Markdown.
- Las métricas pueden variar al añadir `AEO-EVD-0009`, `TASK-0023`..`TASK-0025` o corregir codificación; la fuente reproducible es el comando, no una cifra congelada.
- Los problemas de codificación en `RISKS.md`, `TASKS.md` y `TRACEABILITY.md` ya fueron normalizados; comprobación directa actual: BOM=False, mojibake=0, replacement=0 en los tres.

**Relaciones:** `REQ-0003`, `TASK-0023`, `TASK-0024`, `TASK-0025`.

---

## AEO-EVD-0010 — Delegación multiagente y revisión independiente de la corrección D2-P0.1

| Campo | Valor |
|---|---|
| Fecha | 2026-12-12 |
| Fuente | Sesiones observadas y ejecuciones de auditoría/pruebas durante la corrección D2-P0.1 |
| Clasificación | Una etiqueta por afirmación; ver tabla siguiente. review_lens: adversarial. |
| Resultado | VERIFIED (evidencia técnica, CORRECTION_REVIEW PASS); BLOCKED (FORMAL_CLOSURE, decisión del propietario) |
| Relación | Separa de `AEO-EVD-0009` (auditoría reproducible de IDs); no la reemplaza |

> **Nota de actualización (2026-12-13).** Esta evidencia conserva las afirmaciones tal como se verificaron el 2026-12-12 y no se reescribe. La observación sobre push/PR describe el estado previo: el 2026-12-13 se autorizó y ejecutó el push y se abrió el PR #128 (`AEO-EVD-0013`). La aprobación del propietario y el merge siguen pendientes.

**Afirmaciones separadas:**

| # | Afirmación | Fuente | Clasificación | Resultado |
|---|---|---|---|---|
| A | Tester `ses_d97b46469ffeJKswVHW3hgO4g6`: 20/20 PASS inicial | Ejecución de pruebas D2-P0.1 | VERIFIED | PASS 20/20 |
| B | Documentation `ses_d97b464a6ffePynELHOo0yp2R7`: entregas documentales | Sesión documentada | VERIFIED | Entregado |
| C | Planner `ses_d97b464a5ffet8vRptAQGyxtdC`: entregas documentales | Sesión documentada | VERIFIED | Entregado |
| D | Analyst `ses_d97b464a2ffddVmnKqUNN0RJSz`: entregas documentales | Sesión documentada | VERIFIED | Entregado |
| E | Architect `ses_d97b46467ffekqiUH5rtJ3Lt6I`: entregas documentales | Sesión documentada | VERIFIED | Entregado |
| F | Documentation, Planner, Analyst y Architect se reanudaron con `nvidia/nvidia/nemotron-3.5-super-vl-120b-a12b` tras límite de uso | Reanudación de sesiones | VERIFIED | Reanudado |
| G | Tester inicial fue anterior a la directiva Nemotron; no se afirma que usara Nemotron | Sesión Tester `ses_d97b46469ffeJKswVHW3hgO4g6` | VERIFIED | Observado |
| H | Implementer `ses_d97a1261dffejvNKZbPo1srtbD`: corrección de enlaces del informe; HTTP 429 intermedio y luego completó | Sesión Implementer | VERIFIED | Completado |
| I | Coordinador reprodujo 21/21 tests auditor (6.897 s) y 5/5 `test_doc_links` (0.353 s) | Ejecución local | VERIFIED | PASS |
| J | Reviewer `ses_d979e8853ffeeIN3VFKW4eR2Gh`: revisión adversarial PARTIAL, hallazgos H2-H8 | Sesión Reviewer | VERIFIED (revisión real) | PARTIAL, no PASS |
| K | Aprobación del propietario sobre `6c9a87b` y publicación | Pendiente | BLOCKED | Pendiente |
| L | Segunda revisión Reviewer `ses_d979e8853ffeeIN3VFKW4eR2Gh`: H2-H8 resueltos | Sesión Reviewer | VERIFIED | H2-H8 VERIFIED/resueltos |
| M | CORRECTION_REVIEW (N1-N4) por `ses_d979e8853ffeeIN3VFKW4eR2Gh` | Sesión Reviewer | VERIFIED (revisión real) | CORRECTION_REVIEW PASS (N1-N4 resueltos) |
| N | FORMAL_CLOSURE: BLOCKED por decisión del propietario | Pendiente | BLOCKED | Pendiente |
| O | Comandos del revisor final: auditor 575 ms (122 IDs, 118 definidas + 4 externas, 0 sin definición); doc_links 5/5 PASS (0.262 s); se validate PASS (2.105 ms); diff-check PASS | Ejecución local | VERIFIED | PASS |
| P | Suite completa inicial `python -X utf8 TESTS/run_tests.py`: 1825 tests, 1 FAIL, 2 skipped, 300.303 s (wrapper 304.941 ms); causa: `REVIEW_SEGUNDA_EDICION.md` temporal en raíz durante `test_doctor_command`, ya eliminado | Ejecución local | VERIFIED | 1 FAIL, 2 skipped; suite final pendiente |
| Q | Repetición `TESTS.test_commands.CommandTests.test_doctor_command` tras verificar ausencia de `REVIEW_SEGUNDA_EDICION.md`: PASS, 1.937 s (wrapper 2.444 ms) | Ejecución local | VERIFIED | PASS |
| R | Suite completa final ejecutada por el coordinador: `python -X utf8 TESTS/run_tests.py`, 1825 tests, OK (skipped=2), 251.789 s (wrapper 253.394 ms), exit 0; aportada por el coordinador y aceptada por el revisor; el revisor no repitió la suite | Ejecución local | VERIFIED | OK (skipped=2) |

**Observaciones:**

- Antecedente conservado: la primera revisión del Reviewer `ses_d979e8853ffeeIN3VFKW4eR2Gh` arrojó PARTIAL con hallazgos H2-H8 (fila J); N1-N4 quedaron resueltos en la revisión final (fila M).
- `AEO-EVD-0010` registra la revisión final CORRECTION_REVIEW=PASS; FORMAL_CLOSURE queda BLOCKED por decisión del propietario (fila N).
- El piloto original D2-P0.1 mantiene `P0.1-5`, `P0.1-8` y `P0.1-12` como INCUMPLIDO; `AEO-EVD-0010` no los reclasifica ni aprueba el commit `6c9a87b`.
- `D2` no está cerrada; no se ejecutaron push, PR, merge ni publicación.
- `AEO-EVD-0009` conserva sus métricas como snapshot del corpus en `6c9a87b`; no se actualiza al corpus vigente.
- La suite completa inicial (1 FAIL, 2 skipped) y la repetición de `test_doctor_command` se conservan como antecedentes; la suite completa final ejecutada por el coordinador (OK, skipped=2) se registra en la fila R. El revisor aceptó esa suite como evidencia y no la repitió.

**Relaciones:** `AEO-EVD-0009`, `TASK-0024`, `TASK-0025`, `AEO-RSK-D2-0001`.

---

## AEO-EVD-0011 — Cierre técnico/documental D2-P0.1 y preparación del siguiente incremento

| Campo | Valor |
|---|---|
| Fecha | 2026-12-12 |
| Fuente | Ejecuciones del coordinador/Tester sobre la baseline inmutable `34a90b0` y el informe versionado `REGISTERS/ID-AUDIT.md` |
| Clasificación | Una etiqueta por afirmación; ver tabla siguiente. |
| Resultado | VERIFIED (cierre técnico/documental); BLOCKED (cierre formal, decisión del propietario) |
| Relación | Separa de `AEO-EVD-0009` y `AEO-EVD-0010`; no las reemplaza. El conteo vigente (56 archivos, 122 IDs) no se congela por esta evidencia. |

> **Nota de actualización (2026-12-13).** Esta evidencia conserva las afirmaciones tal como se verificaron el 2026-12-12 y no se reescribe. La afirmación N y la observación sobre push/PR describen el estado previo: el 2026-12-13 se autorizó y ejecutó el push de la rama y se abrió el PR #128, verificado en `AEO-EVD-0013`. `6c9a87b` sigue sin aprobación retroactiva y el merge sigue pendiente.

**Afirmaciones separadas:**

| # | Afirmación | Fuente | Clasificación | Resultado |
|---|---|---|---|---|
| A | HEAD inicial `34a90b0`; árbol limpio; baseline inmutable para la corrección | `git rev-parse HEAD`, `git status --porcelain` | VERIFIED | Árbol limpio |
| B | Auditor con `--report REGISTERS/ID-AUDIT.md --compare-ref ef5f4ae --fail-on-unresolved` produjo `VERSIONED_REPORT_MATCH=True`; informe versionado idéntico | Ejecución del coordinador | VERIFIED | Coincidencia exacta |
| C | Baseline: 56 archivos, 122 IDs, 118 definidas + 4 externas, 223 definiciones, 1188 referencias, `1411 = 223 + 1188`, 518 pares ID+archivo, 462 pares de referencia, 14 en código, 0 sin definición y 0 ambiguas | `REGISTERS/ID-AUDIT.md`, sección 3 | VERIFIED | Métricas baseline |
| D | Descomposición de pares: `definition_pairs=122`, `reference_pairs=462`, `intersección=66`, `definition_only=56`, `reference_only=396`, unión `122 + 462 - 66 = 518` | Cálculo del coordinador sobre `SCRIPTS/aeo_id_audit.py` | VERIFIED | 56 son pares definidos sin referencia EN EL MISMO archivo, no IDs huérfanas |
| E | Tester: 22/22 auditor (7.508 s); doc_links 5/5 PASS (1.970 s); `se validate` PASS (3.624 s); `se ceremony` exit 0 (1.479 s) | Ejecución del Tester | VERIFIED | Todas PASS |
| F | `legacy_metrics` itera todas las líneas, pero narrow dentro de código = 0; narrow total/fuera de código = 1131 | `SCRIPTS/aeo_id_audit.py`, función `legacy_metrics` (línea 424) | VERIFIED | Sin exclusión de código en legacy |
| G | wide total incluyendo código = 1425; wide fuera = 1411; wide dentro = 14 (todos P0-T en bloque de dependencias de BACKLOG-P0) | `SCRIPTS/aeo_id_audit.py`, inventario completo | VERIFIED | Métricas wide |
| H | Delta fuera de código = 1411 − 1131 = 280; delta dentro = 14 − 0 = 14; delta total incluyendo código = 1425 − 1131 = 294 | Cálculo del coordinador sobre `34a90b0` | VERIFIED | Deltas verificados |
| I | `normalize_text` no cambia ninguna fuente de esta baseline (0 archivos modificados por normalización); no es causa del delta | Comprobación directa sobre `34a90b0` | VERIFIED | 0 archivos modificados |
| J | Desglose de las 280 no capturadas por narrow fuera de código: ADR 1 (alias AEO-DEC-0001), CMD 1, EXP 3, GAP 42, MEM 10, P0-T 76, RES 6, RSK 30 (fases), SES 111 (fases); total 280 | `SCRIPTS/aeo_id_audit.py`, `legacy_metrics` vs `ID_RE` | VERIFIED | No son huérfanas |
| K | El prefijo `AEO-` NO explica el delta: narrow captura la subcadena `REQ-0001` dentro de `AEO-REQ-0001` | `narrow.search('AEO-REQ-0001')` → `['REQ']` | VERIFIED | Prefijo no es causa del delta |
| L | Externas: `ADR-0001` (1 ref, `DECISIONS/README.md:15`; origen `DOCS/ADR-0001-python-reference-implementation.json` existe), `ADR-0033` (5 refs; origen `DOCS/ADR-0033-trace-command-contract.json` existe), `CMD-0001` (`ARCHITECTURE/AS_IS.md:68`; `COMMANDS/commands.json` contiene init/CMD-0001), `MEM-0001` (10 refs en EVD-0008; origen store global `PRJ-GLOBAL`, escritura no autorizada REPORTED; existencia actual en store NOT VERIFIED, no consultada) | `REGISTERS/ID-AUDIT.md`, sección 7; `COMMANDS/commands.json` | VERIFIED (archivos); NOT VERIFIED (store MEM-0001) |
| M | Ceremonia: `se_core/ceremony.py` early return líneas 257-266 cuando `profile_declared=False`; `failures=[]` y PASS aunque CLI imprime `spec_required=True receipt_required=True`. `profiles.work` ausente es limitación explícita; `TASK-0027` Proposed, sin inventar campos ni elegir modo | `SCRIPTS/se_core/ceremony.py`, `CORE/policies/ceremony.json` | VERIFIED | Early return documentado |
| N | Gobernanza/continuidad: `6c9a87b` no autorizado/no publicado/P0.1-12 INCUMPLIDO; `34a90b0` corrección local autorizada que NO lo aprueba; commit de cierre actual pendiente (hash en informe final). Mecanismo sesión+CONTINUITY+INDEX+commits; sin memoria; `TASK-0025` Blocked, `RSK-D2-0001` Open, `FORMAL_CLOSURE` BLOCKED. Cierre técnico local no es cierre formal. | `STATUS.md`, `REGISTERS/RISKS.md`, `SESSIONS/` | VERIFIED | Distinción técnica vs formal |
| O | Propuesta DESIGN-ONLY: `se audit ids` como adaptador fino del motor, archivos candidatos `cli.py`/`commands.py` y pruebas nuevas; alternativa standalone `SCRIPTS/se_audit_ids.py`; `TASK-0028` Blocked, sin implementación iniciada | Diseño propuesto, no implementado | DESIGN-ONLY | No implementado |

**Observaciones:**

- `AEO-EVD-0011` no congela el conteo vigente: tras añadir esta evidencia y las tareas `TASK-0026`/`TASK-0027`/`TASK-0028`, el conteo reproducible es el comando, no una cifra congelada.
- El cierre técnico/documental (`TASK-0026` Completed) no es cierre formal de D2. `TASK-0025` sigue `Blocked`, `RSK-D2-0001` sigue `Open`, `FORMAL_CLOSURE` sigue `BLOCKED` a la espera de la decisión del propietario sobre `6c9a87b`.
- `D2` no se declara cerrada; no se ejecutaron push, PR, merge ni publicación.
- `AEO-EVD-0009` conserva sus métricas como snapshot del corpus en `6c9a87b`; `AEO-EVD-0010` conserva su revisión PARTIAL → CORRECTION_REVIEW PASS como antecedente.

**Relaciones:** `AEO-EVD-0009`, `AEO-EVD-0010`, `TASK-0025`, `TASK-0026`, `TASK-0027`, `TASK-0028`, `REQ-0005`, `REQ-0012`, `AEO-RSK-D2-0001`.

---

## AEO-EVD-0012 — Implementación funcional `se audit ids` como declared support

| Campo | Valor |
|---|---|
| Fecha | 2026-12-12 |
| Fuente | Implementación del Implementer y ejecuciones del coordinador/Tester/Revisor sobre la baseline inmutable `34a90b0` y el commit de implementación `270a0f8` |
| Clasificación | Una etiqueta por afirmación; ver tabla siguiente. |
| Resultado | VERIFIED (implementación técnica); BLOCKED (cierre formal y promoción a contrato gobernado, decisión del propietario) |
| Relación | Separa de `AEO-EVD-0009`/`AEO-EVD-0010`/`AEO-EVD-0011`; no las reemplaza. |

> **Nota de actualización (2026-12-13).** Esta evidencia conserva las afirmaciones tal como se verificaron el 2026-12-12 y no se reescribe. El commit de implementación quedó publicado como `a143006` en el PR #128 el 2026-12-13 (`AEO-EVD-0013`); la observación “no se ejecutaron push, PR...” describe el estado previo. El merge sigue pendiente de decisión del propietario.

**Archivos involucrados (implementación):**
- `SCRIPTS/se_core/cli.py` — comandos `--project`, `--json`, `--report`, `--ref`, `--compare-ref`, `--fail-on-unresolved`.
- `SCRIPTS/se_core/commands.py` — registro del comando `audit ids`.
- `TESTS/test_aeo_id_audit_cli.py` — 9 pruebas nuevas.
- `TESTS/test_cli_contract_boundary.py` — pruebas de frontera del contrato.
- `COMMANDS/README.md` — documentación del declared support.

**Afirmaciones separadas:**

| # | Afirmación | Fuente | Clasificación | Resultado |
|---|---|---|---|---|
| A | Motor y 22 pruebas intactos; `commands.json`, `VERSION`, adaptadores sin cambios | `SCRIPTS/se_core/`, `TESTS/test_aeo_id_audit.py`, `COMMANDS/commands.json` | VERIFIED | Sin cambios |
| B | CLI expone `--project`, `--json`, `--report`, `--ref`, `--compare-ref`, `--fail-on-unresolved` | `SCRIPTS/se_core/cli.py` | VERIFIED | Interfaz documentada |
| C | JSON de salida: `se.report/1`, operación `audit.ids`, `details.audit` schema `aeo.id-audit/1` | Ejecución del coordinador | VERIFIED | Schema verificado |
| D | Resultados PASS/WARN/FAIL; códigos de salida 0/1; errores de proyecto/ref/escritura exit 2; `--report` solo con ruta explícita | Ejecución del coordinador | VERIFIED | Contrato de salida |
| E | Tester: 9/9 pruebas CLI (15.929 s); frontera 5/5 (0.114 s); motor 22/22 (3.978 s); `se validate` PASS (2062 ms) | Ejecución del Tester | VERIFIED | Todas PASS |
| F | Revisor: 73 pruebas específicas PASS; `IMPLEMENTATION_REVIEW=PASS`; observación README corregida posteriormente por Implementer | Sesión Revisor | VERIFIED | Revisión PASS |
| G | Suite completa coordinador: 1834 tests OK (skipped=2), 300.010 s (wrapper 302.234 s), exit 0 | `python -X utf8 TESTS/run_tests.py` | VERIFIED | Suite final OK |
| H | Sesión nueva `AEO-SES-D2-0002` creada por Documentation; commit de implementación pendiente (hash en informe final) | `SESSIONS/AEO-SES-D2-0002.md` | VERIFIED | Sesión creada |
| I | `TASK-0028` Completed con `AEO-EVD-0012` y sesión D2-0002; `TASK-0025` Blocked; `TASK-0027` Proposed; `FORMAL_CLOSURE` BLOCKED | `REGISTERS/TASKS.md`, `REGISTERS/TRACEABILITY.md` | VERIFIED | Estados de tareas |
| J | `6c9a87b` no autorizado; `34a90b0`/`270a0f8` no aprobación retroactiva; `P0.1-5`, `P0.1-8`, `P0.1-12` INCUMPLIDO | `STATUS.md`, `REGISTERS/RISKS.md` | VERIFIED | No aprobación retroactiva |
| K | `profiles.work` sigue ausente, no se inventó; promoción futura de `se audit ids` a contrato gobernado exigiría ADR+`VERSION` y no se inicia | `SCRIPTS/se_core/ceremony.py`, `PROJECT.json` | VERIFIED | Limitación explícita |
| L | Declared support permitido por `test_cli_contract_boundary` y documentado en `COMMANDS/README.md`; no es contrato gobernado, no ADR, no `VERSION` | `COMMANDS/README.md`, `TESTS/test_cli_contract_boundary.py` | VERIFIED | Declared support no gobernado |

**Observaciones:**

- `AEO-EVD-0012` registra una implementación funcional como declared support; no es un contrato gobernado ni eleva `VERSION` ni requiere ADR.
- El cierre técnico de la implementación (`TASK-0028` Completed) no es cierre formal de D2. `TASK-0025` sigue `Blocked`, `RSK-D2-0001` sigue `Open`, `FORMAL_CLOSURE` sigue `BLOCKED` a la espera de la decisión del propietario sobre `6c9a87b`.
- `D2` no se declara cerrada; no se ejecutaron push, PR, merge ni publicación.
- No se crea evidencia adicional de la secuencia ni nuevas tareas.
- `AEO-EVD-0009` conserva sus métricas como snapshot del corpus en `6c9a87b`.

**Relaciones:** `AEO-EVD-0009`, `AEO-EVD-0010`, `AEO-EVD-0011`, `AEO-EVD-0013`, `TASK-0025`, `TASK-0027`, `TASK-0028`, `REQ-0012`, `AEO-RSK-D2-0001`, `SESSIONS/AEO-SES-D2-0002`.

---

## AEO-EVD-0013 - Publicación del PR #128 y verificación de su estado

| Campo | Valor |
|---|---|
| Fecha | 2026-12-13 |
| Fuente | Rama `feat/adaptive-engineering-orchestrator-foundation` publicada en `SHEMASOFT/SYSTEM-ENGINEERING`; consulta a la API de GitHub del PR #128 el 2026-12-13 |
| Clasificación | Una etiqueta por afirmación; ver tabla siguiente. |
| Resultado | VERIFIED (publicación, PR, commits y check-runs); REPORTED (advertencia Node.js 20/24); BLOCKED (merge y cierre formal) |
| Relación | Documenta la publicación efectiva del PR #128; no reemplaza `AEO-EVD-0012` ni aprueba `6c9a87b` |

**Afirmaciones separadas:**

| # | Afirmación | Fuente | Clasificación | Resultado |
|---|---|---|---|---|
| A | La rama remota `feat/...` apunta a `a14300664821153504a4202dd3115f891cbbcb27` y `refs/pull/128/head` al mismo commit | `git ls-remote origin` (2026-12-13) | VERIFIED | PASS |
| B | PR #128 está `open`, base `main`, head `feat/...`, 7 commits, creado 2026-12-13T00:22:48Z, `mergeable=true` | API GitHub `GET /repos/SHEMASOFT/SYSTEM-ENGINEERING/pulls/128` | VERIFIED | PASS |
| C | Los 7 commits del PR son `c2c78b2` (PRE-D0), `be854d7` (D0), `ef5f4ae` (D1), `6c9a87b` (D2 original no autorizado), `34a90b0` (corrección), `270a0f8` (cierre técnico) y `a143006` (implementación `se audit ids`) | `git log --reverse --format='%H %s' origin/main..a143006` | VERIFIED | Confirmado |
| D | 3 check-runs completados en `success`: `ubuntu-latest`, `windows-latest`, `Windows bootstrap smoke (dry-run)`; el estado combinado legacy figura `pending` sin statuses | API GitHub `GET /commits/a143006.../check-runs` y `/status` | VERIFIED | 3/3 PASS |
| E | Advertencia no bloqueante: Node.js 20 declarado, ejecutado con Node.js 24 | Reporte del propietario; no re-verificado en logs por API | REPORTED | Advertencia no bloqueante |
| F | 0 reviews registradas en el PR #128 | API GitHub `GET /pulls/128/reviews` | VERIFIED | 0 reviews |
| G | `6c9a87b` sigue sin autorización retroactiva; está incluido en la historia publicada del PR #128 y `P0.1-12` sigue INCUMPLIDO | `STATUS.md`, `TASKS.md`, `SESSIONS/AEO-SES-D2-0001.md` | VERIFIED | No aprobado |
| H | Merge, release y despliegue no están autorizados; `FORMAL_CLOSURE` sigue BLOCKED | `STATUS.md`, `TASKS.md` | BLOCKED | Pendiente |

**No probado por esta evidencia:** contenido de los logs de CI, calidad de la revisión (no hubo reviews) y aprobación del propietario para merge o cierre formal.

**Relaciones:** `AEO-EVD-0009`, `AEO-EVD-0011`, `AEO-EVD-0012`, `TASK-0025`, `TASK-0026`, `TASK-0028`, `REQ-0005`, `REQ-0012`, `AEO-RSK-D2-0001`, `SESSIONS/AEO-SES-D2-0002`, PR #128.

---

## AEO-EVD-0014 — Auditoria AS-IS de solo lectura (D0)

| Campo | Valor |
|---|---|
| Fecha | 2026-12-14 |
| Baseline | `main@b364929` (`VERSION 0.12.0`) |
| Metodo | Auditoria de solo lectura en profundidad + muestreo independiente en sesion |
| Clasificacion | VERIFIED |
| Resultado | **PASS** — 17 hallazgos clasificados por prioridad |

**Que se comprobo:**

1. `git status --porcelain=v1 -b` limpio en `main...origin/main`; `git log` muestra `b364929` (`Merge pull request #127`).
2. `python SCRIPTS/se.py doctor`: `PASS=21 WARN=0 FAIL=0`.
3. `TESTS/` contiene la suite; no se ejecuto completa antes de desbloquear `httpx`.
4. Muestreo de codigo: `runner.py:664-706` devuelve `output`; `engine.py:450`, `:750` leen `outputs`; `runner.py:712-761` retorna tras tool calls; `providers.py:142-149`, `:469-483` doble envoltura; `runtimes.py:25` importa `model_tui/config.py` con `httpx` a nivel modulo.
5. Inventario de hallazgos registrado en `ARCHITECTURE/AS_IS.md`:
   - P0 motor/ejecucion: 5 bloques (P0-01..P0-05).
   - P0 seguridad/gobernanza: 4 bloques (P0-06..P0-09).
   - P1: 5 bloques (P1-01..P1-05).
   - P2: 4 bloques (P2-01..P2-04).

**Limitaciones:** la auditoria es estatica y de solo lectura. Los hallazgos marcados `REPORTED` en `AS_IS.md` no se reprodujeron uno a uno con prueba automatizada; la Fase 0 debe confirmarlos o descartarlos. No se ejecutaron llamadas reales a proveedores LLM.

**Relaciones:** `REQ-0008`, `REQ-0014`, `REQ-0015`, `TASK-0029`, `TASK-0030`, `TASK-0031`.

---

## AEO-EVD-0015 — Estado Git, PR #127 y autorizacion del propietario

| Campo | Valor |
|---|---|
| Fecha | 2026-12-14 |
| Fuente | Git local y mensaje del propietario en la sesion |
| Clasificacion | Una etiqueta por afirmacion; ver tabla siguiente |
| Resultado | PASS (Git) e INFO (autorizacion) |

**Afirmaciones separadas:**

| # | Afirmacion | Fuente | Clasificacion | Resultado |
|---|---|---|---|---|
| A | PRE-D0 integrado en `main`: HEAD `b364929`, merge del PR #127, rama `feat/adaptive-engineering-orchestrator-foundation` fusionada | Git local (`git log --oneline`, `git status`) | VERIFIED | PASS |
| B | `VERSION` = `0.12.0` | `VERSION` | VERIFIED | PASS |
| C | El propietario instruyo registrar la auditoria en AEO y continuar en el orden acordado (contexto, seguridad, proceso full-stack, Fase 0) | Mensaje del propietario, 2026-12-14 | REPORTED | INFO |

**Datos Git:**

| Dato | Valor |
|---|---|
| `HEAD` | `b364929` |
| `HEAD~1` | `6677723 docs(aeo): establish PRE-D0 tracking foundation` |
| Rama local | `main...origin/main` (sin divergencia) |
| Estado de trabajo al inicio | Limpio |

**Limitaciones:** la afirmacion C es una instruccion del propietario en la conversacion; queda registrada en `ADR-1006` y no se eleva a `VERIFIED` como hecho de Git.

**Relaciones:** `REQ-0001`, `REQ-0019`, `TASK-0005`, `TASK-0006`, `TASK-0009`, `TASK-0035`.

---

## AEO-EVD-0016 — Validacion documental de D0/Fase 0

| Campo | Valor |
|---|---|
| Fecha | 2026-12-14 |
| Rama | `feat/aeo-phase0-stabilization` |
| Comandos | `python SCRIPTS/se.py validate --project DOCS/initiatives/AEO`; `python SCRIPTS/se.py doctor`; comprobacion de enlaces relativos e IDs |
| Clasificacion | VERIFIED |
| Resultado | **PASS** |

**Que se comprobo:**

1. `se validate --project DOCS/initiatives/AEO` -> `VALIDATE: PASS (schemas, agents, domains, project=MANAGED)`.
2. `se doctor` -> `PASS=21 WARN=0 FAIL=0`.
3. Enlaces relativos de todos los documentos Markdown de AEO: 0 rotos.
4. IDs `REQ/TASK/RSK/EVD/ADR/SES`: 92 etiquetas unicas detectadas en el arbol; sin referencias rotas detectadas por la comprobacion manual.

**Limitaciones:** `se validate` no valida enlaces ni semantica Markdown; la comprobacion de enlaces e IDs es manual y no sustituye una revision editorial completa. No se ejecuto la suite de codigo.

**Relaciones:** `REQ-0006`, `REQ-0019`, `TASK-0035`.

---

## AEO-EVD-0017 — Fase 0, incremento 1 (motor, runner, proveedores, sandbox)

| Campo | Valor |
|---|---|
| Fecha | 2026-12-14 |
| Rama | `feat/aeo-phase0-stabilization` |
| Base / HEAD | `b364929` |
| Clasificacion | VERIFIED |
| Resultado | **PASS** |

**Cambios realizados (con prueba que falla antes y pasa despues):**

1. `P0-01` Propagacion de salidas: `AgentRunner.run` emite `outputs` normalizados (ademas del sobre `output`); `OrchestrationEngine._execute_node` usa el mapeo declarado `node.outputs` y los valores producidos; `memory:new:*` crea memoria real (tipo `discovery`, corregido desde `artifact`, que el schema de memoria rechazaba). Prueba sin mock de `AgentRunner.run` en `TESTS/test_phase0_output_propagation.py`. Se ajusto `TESTS/test_orchestrate_checkpoint.py` para declarar `context:step1_out` (la declaracion previa `memory:unused` contradecia la semantica documentada de `memory:`).
2. `P0-04` (parcial) `--start-node`: recalcula `in_degree` del subgrafo sin mutar `workflow["nodes"]` y falla explicitamente si el nodo no existe. Prueba en `TESTS/test_phase0_output_propagation.py`.
3. `P0-02` `AgentRunner`: bucle multigiro de herramientas con `max_tool_turns` (default 5), resultados de herramienta devueltos al LLM como mensajes `assistant`/`tool`, fallo explicito al agotar turnos, limpieza de fences Markdown antes de `json.loads`, herramienta `memory` en el conjunto por defecto. Schema `agent-contract` ampliado con `tools`, `context_max_inline`, `system_prompt`, `max_tool_turns`. Pruebas en `TESTS/test_phase0_agent_loop.py`.
4. `P0-06` Sandbox de escritura: toda escritura queda contenida en `project_dir` (se rechaza incluso dentro de la raiz del repo); `WRITE_DOCS` solo autoriza extensiones documentales y los archivos de codigo exigen `IMPLEMENT`. Pruebas en `TESTS/test_phase0_write_sandbox.py`.
5. `P0-03` (parcial) Proveedores: `UniversalProvider` ya no envuelve `tools` dos veces; `LocalProvider` envia tools con envoltorio OpenAI/Ollama correcto y sin doble envoltura en fallback; `AnthropicProvider` convierte `role="tool"` a bloques `tool_result` y `tool_calls` a `tool_use`, tolera `cache_*_input_tokens=None`; los proveedores conservan `temperature`/`max_tokens` de configuracion y `AgentRunner` los usa como fallback. Pruebas en `TESTS/test_phase0_providers.py`.
6. `P1-05` (parcial, desbloqueo de suite): import perezoso de `httpx` en `model_tui/config.py`; `se_core.runtimes` importa sin `httpx`. Prueba en `TESTS/test_phase0_imports.py`.

**Validaciones:**

1. `python TESTS/run_tests.py` -> `Ran 1820 tests ... OK (skipped=3)`.
2. `python SCRIPTS/se.py validate` -> `VALIDATE: PASS (schemas, agents, domains)`.
3. `python SCRIPTS/se.py doctor` -> `PASS=21 WARN=0 FAIL=0`.
4. Pruebas focalizadas: `TESTS.test_subagent`, `TESTS.test_agent_tool_dispatch`, `TESTS.test_orchestrate`, `TESTS.test_orchestrate_checkpoint`, `TESTS.test_llm_env_config` y los cinco archivos `test_phase0_*` en verde (la unica incidencia de la ejecucion agrupada fue un nombre de modulo inexistente escrito por error en el comando, no una prueba del repo).

**Pendiente dentro de `TASK-0030`:** retry/timeout/condiciones y validacion de `execution.schema.json`/`execution_id` (resto de `P0-04`); `se execute`/`intent`/`plan`/CON-05 (`P0-05`); unificar la fuente de modelo (`se shema-ai model` vs `se-llm-config.json`, resto de `P0-03`).

**Pendiente dentro de `TASK-0031`:** `skill_server` path traversal/RCE, `scripts/` y severidades RCE, Tar Slip en `restore`, bypasses de ceremonia/autoridad/capacidades.

**Limitaciones:** no se probaron proveedores LLM reales contra red (solo dobles deterministas); no se ejecuto `se execute` end-to-end contra un proyecto real; los cambios no tienen commit.

**Relaciones:** `REQ-0014`, `REQ-0015` (parcial via sandbox), `TASK-0030`, `TASK-0031`, `GAP-0022`, `GAP-0023`, `GAP-0024`, `GAP-0025`, `GAP-0027`, `GAP-0034`.

---

## AEO-EVD-0018 — Fase 0, incremento 2 y consolidacion final (cierre de Fase 0)

| Campo | Valor |
|---|---|
| Fecha | 2026-12-15 |
| Rama | `feat/aeo-phase0-stabilization` (consolidada con `feat/aeo-phase0-opencode`) |
| Base | `main@b364929` (`VERSION 0.12.0`) |
| Clasificacion | VERIFIED |
| Resultado | **PASS** |

**Cambios verificados en el incremento 2 y consolidacion:**

1. `P0-03` Unificacion de modelo y proveedores: `sync_runner_llm_config` en `model_tui/config.py` sincroniza `opencode.jsonc` con `se-llm-config.json`; `providers.py` incorpora guardas contra `base_url` vacio, `choices` vacio, `content: null`, `api_key` opcional en `LocalProvider`, extraccion de `cached_tokens` y `raise_for_status()` en streaming; `runner.py` acumula uso de tokens y `cached_tokens` entre todos los turnos del bucle multigiro, normaliza LF con escritura atomica y corrige el borde `context_budget <= 0`.
2. `P0-04` Semantica de motor y modo nativo: `retry_policy`, `timeout_seconds`, `edges[].condition`, `_next_execution_id` monotonico, validacion de `execution.schema.json`, `project_dir` propagado de forma segura por firma (`call_with_project_dir`) a `memory_engine` y `ReferenceDispatcher` (incluyendo resolucion exacta por `topic_key`), calculo de ondas (`_compute_waves`), delegacion por nodo, sintaxis CLI real (`--memory-id`, `--project`) y plantilla JSON valida en `generate_native_execution_prompt`.
3. `P0-05` Contrato `execute`/`intent`/`plan`/`observe`/CON-05: `SCHEMAS/execute.schema.json` acepta `["string", "object", "null"]` en `evidence`/`artifact`/`receipt`; `cmd_execute` refresca estado de tareas en memoria para cadenas multi-tarea, evita mutaciones en `--dry-run`, rechaza explicitamente `CANCELLED`/`BLOCKED`; `cmd_observe` protege listas vacias; `CON-05` mapea recibos por `task_id` y acepta `DONE`; `cmd_plan` incluye `IMPLEMENT` e `intent --objective` propaga `scope`.
4. `P0-07` Contencion MCP y escaneo de skills: `skill_server.py` valida segmentos de `project`, `sdd_id`, `odd_id`, `rdd_id`, rechaza symlinks y confina `_catalog_remove`/`_catalog_validate` estrictamente a `SKILLS/`; `skills/security.py` escanea `SKILL.json`, `scripts/`, `references/` y `assets/` (omitiendo symlinks, binarios y >1 MB) y eleva a `high` `curl|bash`, `wget|sh`, `__import__`, `importlib.import_module`, `shutil.rmtree`, `eval`/`exec`/`os.system`/`subprocess`.
5. `P0-08` Defensa Tar Slip en `cmd_restore`: valida cada miembro antes de extraer (rechaza traversal, rutas absolutas, symlinks, hardlinks, dispositivos/FIFOs y archivos no listados en `archive-manifest.json` sin `--force`) y usa `filter="data"`.
6. `P0-09` Ceremonia y aprobacion de release: ceremonia fail-closed ejecutada antes de la ruta `native` (con `execution_id`/`workflow_id`/`project_id` en el sobre de fallo) y bloqueo de `cmd_release --approve` cuando `G6=FAIL`.
7. Suite de regresion consolidada (8 archivos `TESTS/test_phase0_*.py`, 53 pruebas nuevas, incluyendo pruebas E2E sin mocks sobre workspace externo en `TESTS/test_phase0_orchestration_stability.py`).

**Validaciones ejecutadas:**

1. `python3 SCRIPTS/se.py doctor` -> `PASS=21 WARN=0 FAIL=0`.
2. `python3 SCRIPTS/se.py validate` -> `VALIDATE: PASS (schemas, agents, domains)`.
3. `python3 SCRIPTS/se.py validate --project DOCS/initiatives/AEO` -> `VALIDATE: PASS (schemas, agents, domains, project=MANAGED)`.
4. `python3 SCRIPTS/release_master.py --check --ci` -> `Release check: PASS (VERSION 0.12.0)`.
5. `python3 TESTS/run_tests.py` -> suite completa en verde (`OK`).
6. `SE-CONSOLE/tests` -> `109 tests OK (skipped=3)`.

**Limitaciones:** no se probaron llamadas de red contra APIs LLM externas (pruebas hermeticas con proveedores deterministas); el cierre de bypasses restantes de autoridad/capacidades y la auditoria de memoria P3.1 pasan a **Fase 1** (`TASK-0007`, `TASK-0032`).

**Relaciones:** `REQ-0014`, `REQ-0015`, `TASK-0030`, `TASK-0031`, `GAP-0022`..`GAP-0029`.

---

## AEO-EVD-0019 — Fase 1: contratos de agentes, gobernanza, memoria P3.1 y continuidad

| Campo | Valor |
|---|---|
| Fecha | 2026-12-16 |
| Rama | `feat/aeo-phase1-coherence-memory-continuity` |
| Base | `main@beb8a38` (`VERSION 0.12.0`) |
| Clasificacion | VERIFIED |
| Resultado | **PASS** |

**Cambios verificados en Fase 1 (`AEO-TASK-0032`):**

1. **Incremento 1.1 (`GAP-0030`)**: regla `shema-ai-coordinador` en `allOf` de `SCHEMAS/agent-contract.schema.json`; `WRITE_MEMORY` en `SCHEMAS/task/task.schema.json`; `AgentRunner._get_system_prompt` deriva el prompt canonicamente desde `AGENTS/*/agent.json` (`render_contract_system_prompt`). Pruebas en `TESTS/test_phase1_agent_contracts.py`.
2. **Incremento 1.2 (`GAP-0029`)**: cierre de bypass `FAIL==FAIL` bajo `verdict=PASS` en `SCRIPTS/se_core/ceremony.py`; IDs canonicos de agente/tarea y precedencia estricta `DENY` en `SCRIPTS/se_core/capabilities.py`; rechazo fail-closed de tokens vacios o solo espacios en `SCRIPTS/se_core/authority.py`. Pruebas en `TESTS/test_phase1_governance_hardening.py`.
3. **Incremento 1.3 (`GAP-0032`, `GAP-0041`)**: exclusion de `__applied_operations` en `SCRIPTS/se_core/memory/fingerprint.py`; correccion de `ledger.record_fingerprint` en `MemoryEngine._recover_pending_operation`; soporte de `project_dir` externo en `MemoryEngine.gc()` y en todos los handlers MCP de `SCRIPTS/se_core/mcp/memory_server.py`. Pruebas en `TESTS/test_phase1_memory_p31.py`.
4. **Incremento 1.4 (`GAP-0033`)**: eliminacion de prefijo `se` duplicado en `cmd_resume` y emision JSON valida en `se handoff create --json` (`SCRIPTS/se_core/commands.py`). Pruebas en `TESTS/test_phase1_continuity.py`.

**Validaciones:** `se audit ids` PASS (`0` ambiguos, `0` sin resolver), `se doctor` PASS=21, `se validate` PASS, `se validate --project DOCS/initiatives/AEO` PASS, `release_master.py --check --ci` PASS, `TESTS/run_tests.py` OK y `SE-CONSOLE/tests` OK.

**Relaciones:** `REQ-0016`, `TASK-0032`, `GAP-0029`, `GAP-0030`, `GAP-0032`, `GAP-0033`, `GAP-0041`, `ADR-1006`.

---

## AEO-EVD-0020 — Fase 2: orquestacion full-stack (compilador Plan->Workflow, oleadas paralelas, HAR durable y Context Envelope)

| Campo | Valor |
|---|---|
| Fecha | 2026-12-16 |
| Rama | `feat/aeo-phase2-fullstack-orchestration` |
| Base | `main@a595631` (`VERSION 0.12.0`) |
| Clasificacion | VERIFIED |
| Resultado | **PASS** |

**Cambios verificados en Fase 2 (`AEO-TASK-0033`):**

1. **Incremento 2.1 (`REQ-0017`)**: compilador determinista `Plan -> Workflow` en `SCRIPTS/se_core/orchestration/compiler.py` (`compile_plan_to_workflow`, `compile_project_plan`, `save_compiled_workflow`) con oleadas DAG, dependencias, roles canonicos y validacion contra `SCHEMAS/workflow/workflow.schema.json`. Pruebas en `TESTS/test_phase2_plan_compiler.py`.
2. **Incremento 2.2 (`REQ-0017`)**: ejecucion concurrente real por oleada (`ThreadPoolExecutor`) con reintentos de fallos transitorios en `SCRIPTS/se_core/orchestration/engine.py`, emision validada de `EVD`/`ART`/`EXR` y actualizacion de `TASK` por nodo en `SCRIPTS/se_core/orchestration/artifacts_emitter.py`, y validacion de salida contra `SCHEMAS/workflow/execution.schema.json`. Pruebas en `TESTS/test_phase2_parallel_waves_artifacts.py`.
3. **Incremento 2.3 (`REQ-0017`)**: pausa durable ante gate `MANUAL` con creacion de `HAR-NNNN` y checkpoint `PAUSED(har_id)`, rechazo fail-closed al intentar reanudar antes de `ANSWERED`, y reanudacion exacta sin re-ejecutar nodos completados (`SCRIPTS/se_core/orchestration/engine.py`, `SCRIPTS/se_core/commands.py`). Pruebas en `TESTS/test_phase2_har_pause_resume.py`.
4. **Incremento 2.4 (`REQ-0017`)**: `Context Envelope` unificado con filtrado/compactacion determinista y medicion de ahorro de tokens antes/despues (`SCRIPTS/se_core/orchestration/context_envelope.py`) registrada en `workflow_telemetry.context_envelope`. Pruebas en `TESTS/test_phase2_context_envelope.py`.

**Validaciones:** `se audit ids` PASS (`0` ambiguos, `0` sin resolver), `se doctor` PASS=21, `se validate` PASS, `se validate --project DOCS/initiatives/AEO` PASS, `release_master.py --check --ci` PASS, `TESTS/run_tests.py` OK y `SE-CONSOLE/tests` OK.

**Relaciones:** `REQ-0017`, `TASK-0033`, `ADR-1006`.

---

## AEO-EVD-0021 — Fase 3: IR multi-runtime, servicios modulares y observabilidad SE-CONSOLE

| Campo | Valor |
|---|---|
| Fecha | 2026-12-16 |
| Rama | `feat/aeo-phase3-multiruntime-observability` |
| Base | `main@fd140b4` (`VERSION 0.12.0`) |
| Clasificacion | VERIFIED |
| Resultado | **PASS** |

**Cambios verificados en Fase 3 (`AEO-TASK-0034`):**

1. **Incremento 3.1 (`REQ-0018`, `GAP-0034`)**: IR comun multi-runtime en `SCRIPTS/se_core/adapter_ir.py` (`AgentIR`, `CommandIR`, `McpServerIR`, `render_agent`, `render_command`, `render_mcp`, sanitizacion `{env:...}` -> `${VAR}` fuera de OpenCode, `audit_runtime_parity` sobre los 6 targets) integrado en `se doctor` (`SCRIPTS/se_core/doctor.py`). Pruebas en `TESTS/test_phase3_adapter_ir.py`.
2. **Incremento 3.2 (`REQ-0018`, `GAP-0035`, `GAP-0036`)**: capa de servicios desacoplada en `SCRIPTS/se_core/services/` (`orchestration_service.py` y `command_catalog.py`) reutilizable por CLI, MCP y `SE-CONSOLE`. Pruebas en `TESTS/test_phase3_services_and_observability.py`.
3. **Incremento 3.3 (`REQ-0018`)**: endpoint read-only `GET /api/orchestration` en `SE-CONSOLE/console/api.py` exponiendo workflows, oleadas, checkpoints y HARs para proyectos gestionados (`PROJECTS/*`) y workspaces externos (`DOCS/*`, incluido `DOCS/initiatives/AEO`) con contencion estricta a `SE_ROOT`. Pruebas en `SE-CONSOLE/tests/test_orchestration_api.py`.
4. **Riesgo registrado (`AEO-RSK-0015`)**: documentado en `REGISTERS/RISKS.md` el comportamiento de timeout de supervision en hilos de `_execute_node_with_timeout`.

**Validaciones:** `se audit ids` PASS (`0` ambiguos, `0` sin resolver), `se doctor` PASS=21 (con paridad multi-runtime de 6 targets), `se validate` PASS, `se validate --project DOCS/initiatives/AEO` PASS, `release_master.py --check --ci` PASS, `TESTS/run_tests.py` OK y `SE-CONSOLE/tests` OK.

**Relaciones:** `REQ-0018`, `TASK-0034`, `GAP-0034`, `GAP-0035`, `GAP-0036`, `RSK-0015`, `ADR-1006`.

---

## AEO-EVD-0022 — Decision del propietario sobre 6c9a87b y cierre formal de D2

| Campo | Valor |
|---|---|
| Fecha | 2026-12-17 |
| Rama | `docs/aeo-close-task-0025-d2-formal` |
| Base | `main@6973940` (`VERSION 0.12.0`) |
| Autoridad | SHEMASOFT (propietario) |
| Clasificacion | VERIFIED |
| Resultado | **PASS** |

**Decision registrada (Opcion A):**

1. El commit `6c9a87b` (3 archivos de sesion D2 ya corregidos por `34a90b0`, `a143006`, `ea8acd4` e integrados en `main@9db4aa5`) se mantiene en la historia de `main` anotado como incidente historico ya corregido, sin reescribir historia.
2. Se declara el **cierre formal de D2**.
3. `AEO-TASK-0025` pasa a `Completed` y `AEO-RSK-D2-0001` pasa a `Closed`.

**Validaciones:** `se audit ids --project DOCS/initiatives/AEO` PASS (`0` ambiguos, `0` sin resolver), `se doctor` PASS=21, `se validate --project DOCS/initiatives/AEO` PASS.

**Relaciones:** `TASK-0025`, `RSK-D2-0001`, `EVD-0013`, `ADR-1006`.

---

## AEO-EVD-0023 — Mitigacion de AEO-RSK-0015: cancelacion cooperativa y guarda anti-solapamiento en timeouts

| Campo | Valor |
|---|---|
| Fecha | 2026-12-17 |
| Rama | `fix/aeo-rsk-0015-cooperative-timeout` |
| Base | `main@8f9aa95` (`VERSION 0.12.0`) |
| Clasificacion | VERIFIED |
| Resultado | **PASS** |

**Cambios verificados:**

1. `SCRIPTS/se_core/orchestration/engine.py` (`_execute_node_with_timeout`): inyecta `cancel_event` (`threading.Event`) cuando `_execute_node` lo acepta, lo dispara al expirar el timeout, espera un periodo de gracia acotado y reporta `timed_out` y `cancelled_cooperatively`.
2. `SCRIPTS/se_core/orchestration/engine.py` (`_run_node_with_retries`): aborta el reintento en modo fail-closed si un hilo expirado no salio cooperativamente (`allow_overlap_on_timeout=False` por defecto), evitando efectos duplicados solapados.
3. `TESTS/test_phase3_cooperative_timeout.py`: verifica tanto la salida cooperativa + reintento seguro como el aborto fail-closed ante trabajadores no cooperativos.

**Validaciones:** `se audit ids` PASS (`0` ambiguos, `0` sin resolver), `se doctor` PASS=21, `se validate` PASS, `TESTS/run_tests.py` OK.

**Relaciones:** `RSK-0015`, `TASK-0034`, `REQ-0017`, `REQ-0018`.

---

## AEO-EVD-0024 — Cierre de AEO-TASK-0027, AEO-TASK-0008 y corte de release 0.13.0

| Campo | Valor |
|---|---|
| Fecha | 2026-12-17 |
| Rama | `release/v0.13.0` |
| Base | `main@ace4519` (`VERSION 0.12.0` -> `0.13.0`) |
| Clasificacion | VERIFIED |
| Resultado | **PASS** |

**Cambios verificados:**

1. `AEO-TASK-0027`: `se ceremony --project DOCS/initiatives/AEO` verificado (`CEREMONY: PASS`); se documenta la decision de no declarar `profiles.work` en `DOCS/initiatives/AEO/PROJECT.json` mientras AEO siga siendo una iniciativa Markdown-first.
2. `AEO-TASK-0008`: se documenta la excepcion de no editar `DOCS/README.md` por pertenecer al baseline protegido (`DOCS/coverage-baseline.json`).
3. Limpieza de ramas remotas antiguas de Fase 0 (`feat/aeo-phase0-stabilization` eliminada; `feat/aeo-phase0-opencode` ya eliminada).
4. Corte de release **0.13.0** via `SCRIPTS/release_master.py --bump minor` (versiones, manifiestos, `CHANGELOG.md`, adaptador `.opencode` y `DOCS/coverage-baseline.json` alineados).

**Validaciones:** `se audit ids` PASS (`0` ambiguos, `0` sin resolver), `se ceremony --project DOCS/initiatives/AEO` PASS, `se doctor` PASS=21, `se validate` PASS, `release_master.py --check --ci` PASS (`VERSION 0.13.0`), `TESTS/run_tests.py` OK y `SE-CONSOLE/tests` OK.

**Relaciones:** `TASK-0008`, `TASK-0027`, `REQ-0005`, `REQ-0010`, `ADR-1006`.

---

## AEO-EVD-0025 — Evolucion v0.14.0: ciclo ODD/SDD/RDD, memoria automatica acotada, router JIT de Skills/MCPs y coordinacion avanzada

| Campo | Valor |
|---|---|
| Fecha | 2026-12-17 |
| Rama | `feat/v0.14-adaptive-orchestration` |
| Base | `main@bac80ce` (`VERSION 0.13.0`, PR #136 integrado) |
| Clasificacion | VERIFIED |
| Resultado | **PASS** |

**Cambios verificados:**

1. **Incremento 4.1 (Ciclo `ODD -> SDD -> RDD`)**: `SCRIPTS/se_core/orchestration/design_context.py` (`build_sdd_odd_slice` con presupuesto duro y >70% de ahorro frente a SDD/ODD completos) y `emit_workflow_rdd()` en `SCRIPTS/se_core/orchestration/artifacts_emitter.py` emitiendo `RDD-NNNN` en `REVIEW` conforme a `rdd.schema.json` y `se ceremony`. Pruebas en `TESTS/test_phase4_sdd_odd_rdd_orchestration.py`.
2. **Incremento 4.2 (Memoria automatica con presupuesto)**: `SCRIPTS/se_core/orchestration/memory_hooks.py` (`auto_recall_for_node` Top-K <= 400 tokens con deteccion de candidatos de promocion a Git + `auto_capture_node_memory` selectivo con `topic_key` y `review_after`/TTL). Pruebas en `TESTS/test_phase4_auto_memory.py`.
3. **Incremento 4.3 (Router JIT de Skills/MCPs y politica de adopcion)**: `SCRIPTS/se_core/skill_mcp_router.py` (Progressive Disclosure en 2 niveles, bloqueo fail-closed por `skills/security.py` `high` y `DENY` estricto de escritura + `recommend_adoption`) y `DOCS/reference/skill-mcp-adoption.md`. Pruebas en `TESTS/test_phase4_skill_mcp_router.py`.
4. **Incremento 4.4 y 4.5 (Coordinacion avanzada y benchmark de tokens)**: `SCRIPTS/se_core/orchestration/coordination.py` (`WaveWorkspaceIsolator`, `run_verifier_loop` con escalado a HAR, `route_model_tier`) y benchmark determinista E2E en `TESTS/test_phase4_subagent_coordination.py` (>= 45% de ahorro combinado de tokens).

**Validaciones:** `se audit ids` PASS (`0` ambiguos, `0` sin resolver), `se doctor` PASS=21, `se validate` PASS, `se validate --project DOCS/initiatives/AEO` PASS, `TESTS/run_tests.py` OK y `SE-CONSOLE/tests` OK.

**Relaciones:** `REQ-0017`, `REQ-0018`, `REQ-0019`, `ADR-1006`.
