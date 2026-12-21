---
name: project-versioning
description: Cierra el ciclo de versionado SemVer 2.0.0 de proyectos gestionados por SYSTEM-ENGINEERING: clasifica el cambio (fix/feature/breaking), elige el bump (patch/minor/major), actualiza PROJECT.json.version y CHANGELOG.md (Keep a Changelog) con `se close`, y verifica con `se validate`/`se reconcile` sin tocar el VERSION del Master System. Usar al cerrar tareas o preparar releases de un proyecto.
metadata:
  system: system-engineering
  schema_version: "1"
  adapter: opencode
---

# project-versioning

## purpose

Mantener el versionado de cada proyecto gestionado (`PROJECT.json.version`) y su
`CHANGELOG.md` sincronizados con el cambio real, mediante un solo comando
determinista (`se close`), sin tocar el `VERSION` del Master System ni saltar
gates. El esquema de SE es SemVer 2.0.0 (`X.Y.Z`); CalVer u otro esquema
requeriría un ADR y un cambio de esquema, no se improvisa.

## when_to_use

- Al cerrar una tarea o sesión de un proyecto y hay que decidir si sube `version`.
- Al preparar un release de proyecto y se necesita un `CHANGELOG.md` consistente.
- Cuando el equipo pregunta "¿esto es patch, minor o major?" o "¿qué versión toca?".
- Al auditar por qué un proyecto está en `0.1.7` o por qué falta una entrada de changelog.

## when_not_to_use

- Para versionar el Master System (`VERSION`): usar `SCRIPTS/release_master.py` y
  `DOCS/reference/versioning-strategy.md`.
- Para crear o aprobar un registro `REL-*` (gate G7): usar `se release` y el flujo de gates.
- Para cerrar solo memoria sin tocar versión: usar `se memory add` o `se close --no-bump`.
- Para documentación histórica: no reescribir entradas antiguas del changelog.

## inputs

- Proyecto gestionado con `PROJECT.json` (`version`, `lifecycle_state`, `master_system_version`).
- Tarea/RUN que se cierra (`TASK-XXXX`, `RUN-XXXX`) y resumen del cambio.
- Clasificación del cambio: fix, feature, breaking, security, docs/chore u otro.
- `CHANGELOG.md` existente (si falta, `se close` lo crea con cabecera Keep a Changelog).

## preconditions

- `PROJECT.json` existe y valida; el proyecto no está bloqueado para escritura.
- Autorización para modificar el proyecto (la Skill es procedimiento; la escritura
  la ejecuta el comando `se close` dentro del alcance autorizado).
- Rama de trabajo, nunca `main`, si el cambio se va a publicar por PR.

## procedure

1. **Clasificar el cambio y decidir el bump (SemVer 2.0.0).**
   - Bug fix compatible hacia atrás → `patch` (changelog `Fixed`).
   - Nueva capacidad compatible hacia atrás → `minor` (changelog `Added`).
   - Cambio incompatible de API/contrato → `major` (changelog `Changed`); mientras
     el proyecto esté en `0.x`, SemVer permite que un cambio incompatible vaya en
     `minor`, salvo que se declare explícitamente `1.0.0`.
   - Cambio de seguridad → `patch` con sección `Security`.
   - Solo documentación/chore sin cambio de comportamiento → `none` (no bumpear).
   - Si hay duda, tratarlo como `patch` y dejar constancia; nunca inflar la versión.
2. **Verificar el estado antes de escribir.**
   - `python SCRIPTS/se.py close --project PROJECTS/<p> --bump <kind> --dry-run --json`
     (o `se reconcile --project ... --json` y `se validate --project ... --json`).
   - Confirmar `version` actual, que el `TASK`/`RUN` existe y que el `CHANGELOG.md`
     está en el estado esperado.
3. **Ejecutar el cierre determinista (un solo disparo).**
   - `python SCRIPTS/se.py close --project PROJECTS/<p> --task TASK-XXXX --bump <patch|minor|major|none> --summary "<cambio>" --next "<siguiente paso>" --by agent:<id> --json`
   - `se close` hace: bump de `PROJECT.json.version`, entrada nueva en `CHANGELOG.md`
     (cabecera Keep a Changelog, fecha ISO, sección derivada del bump o `--section`),
     `TASK`→`DONE` / cierre de `RUN`, `se.reconcile/1` read-only y una memoria
     `session` con `topic_key` confirmada por query.
   - Si el flujo ya estaba cerrado y no se pasa `--bump`, no hay bump (idempotente).
4. **Verificar y dejar evidencia.**
   - `se validate --project PROJECTS/<p>` y `se reconcile --project PROJECTS/<p>`.
   - Revisar `PROJECT.json.version`, `CHANGELOG.md` y el sobre `se.close/1`.
   - No duplicar entradas ni reescribir versiones históricas.
5. **Release gobernado (cuando corresponda).**
   - Crear el registro `REL-*` con `se release --project ... --version <X.Y.Z> --scope "..." --approve --by ...`
     usando la misma versión del proyecto; no saltar G7 ni aprobar gates manualmente.
   - Etiquetar `vX.Y.Z` solo si el repositorio del proyecto tiene un proceso de
     release que lo autorice; en SYSTEM-ENGINEERING los tags se crean tras el
     release gobernado, nunca por `se close`.
6. **Cerrar la sesión.**
   - Confirmar la memoria de cierre con `se memory query`/`se memory get`; si `se close`
     no pudo confirmarla, reportar `BLOCKED`, no asumir cierre.

## evidence

- Sobre `se.close/1` (`version.before/after/kind`, `changelog`, `flows`, `documentation`,
  `memory.confirmed`, `errors`).
- Diff de `PROJECT.json` y `CHANGELOG.md`; salida de `se validate` y `se reconcile`.
- `memory_id` confirmado por query; en release, `REL-*` y aprobación registrada.

## validation

- PASS solo si: el bump corresponde al tipo de cambio; `PROJECT.json.version` es
  SemVer `X.Y.Z`; `CHANGELOG.md` tiene la entrada en la sección y fecha correctas
  sin duplicar ni reescribir historia; los flujos quedaron cerrados; `se validate`
  y `se reconcile` pasan; la memoria se confirmó; `VERSION` del Master System intacto.
- PARTIAL/BLOCKED si falta evidencia, autorización o confirmación de memoria.
- Un fallo de validación de `se close` no debe mutar el proyecto; corregir la causa
  (id inexistente, estado inválido, versión no SemVer) antes de reintentar.

## failure_modes

- Subir `patch` para una feature o un breaking change (o `major` sin justificarlo).
- Bumpear de nuevo al re-cerrar una tarea ya cerrada (rompe idempotencia).
- Duplicar secciones o entradas en `CHANGELOG.md`, o reescribir entradas antiguas.
- Tocar `VERSION`/`MASTER SYSTEM` desde un cierre de proyecto (es governance de `release_master.py`).
- Saltar gates o aprobar `REL-*` sin autorización; hacer push/merge a `main` sin pedirlo.
- Declarar cierre sin confirmar la memoria o sin evidencia de validación.

## outputs

- `PROJECT.json` con `version` actualizada (o intacta si `none`).
- `CHANGELOG.md` con la entrada de la versión (Keep a Changelog 1.1.0).
- `TASK` en `DONE` y/o `RUN` en estado final, si se pasaron ids.
- Sobre `se.close/1` y memoria `session` confirmada.
- Opcionalmente `REL-*` vía `se release` (gate G7).

## restrictions

- NO modificar el `VERSION` del Master System ni ejecutar `release_master.py` desde esta Skill.
- NO auto-aprobar gates ni transiciones; `se transition`/`se orchestrate` siguen siendo explícitos.
- NO reescribir entradas históricas del `CHANGELOG.md` ni inventar versiones/releases.
- NO usar CalVer, pre-release ni build metadata sin ADR y cambio de esquema.
- NO hacer push ni merge a `main` sin autorización explícita.
