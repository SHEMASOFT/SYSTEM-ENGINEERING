# EVIDENCE — Indice y detalle de evidencias

| Campo | Valor |
|---|---|
| Fuente de verdad | Este documento (PRE-D0, Markdown-first) |
| Clasificacion | `VERIFIED`, `REPORTED`, `DESIGN-ONLY`, `BLOCKED` (una sola etiqueta por afirmacion) |
| Ultima actualizacion | 2026-12-10 |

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

**Nota:** `AEO-EVD-0005` contiene dos afirmaciones de distinta procedencia. Se listan por separado y comparten el mismo ID; no se duplica la definicion del registro.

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
