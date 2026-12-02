---
name: session-closure
description: Cerrar una tarea significativa o una sesión persistiendo decisiones, cambios, verificaciones, pendientes y siguiente paso en memoria con `se memory add --type session`, y confirmar la persistencia antes de declarar el cierre. Usar al final de un checkpoint/tarea/sesión o cuando el coordinador deba dejar contexto reutilizable.
metadata:
  system: system-engineering
  schema_version: "1"
  adapter: opencode
  checkpoint: CP-035
---

# session-closure

## purpose

Convertir el cierre de una tarea o sesión en un procedimiento reproducible:
seleccionar qué conocimiento merece persistirse, guardarlo con evidencia
clasificada y **confirmar** que quedó almacenado antes de declarar el cierre.
Evita cierres "de palabra", duplicados y confundir una propuesta con trabajo
terminado.

## when_to_use

- Al finalizar una tarea significativa, un checkpoint o una sesión de trabajo.
- Cuando el coordinador deba dejar contexto reutilizable para la siguiente sesión.
- Antes de reportar cierre, si hay decisiones, verificaciones o pendientes que
  deban sobrevivir a la conversación.

## when_not_to_use

- Para trabajo trivial sin decisiones ni evidencia que reutilizar (no persiste).
- Para guardar trazas detalladas de depuración: usa `dbg-systematic` y persiste
  solo su resumen verificable.
- Para auditar o aprobar el resultado: usa `verification-review` (esta Skill no
  decide PASS/FAIL del trabajo).
- Para guardar evidencia cruda de pruebas o logs completos: persiste solo el
  resumen verificable; los artefactos van al store del proyecto.

## inputs

- Resumen de la tarea/sesión: objetivo, alcance y estado.
- Decisiones tomadas y su justificación.
- Cambios realizados (archivos, artefactos) y verificaciones ejecutadas con su
  resultado.
- Pendientes, riesgos abiertos y el siguiente paso.
- Identidad del proyecto y, si aplica, el store de memoria elegido.

## preconditions

- Existe al menos un hecho persistible (decisión, cambio verificado, pendiente o
  siguiente paso); si no, no se ejecuta el cierre.
- Se conoce el `project` cuando la memoria debe quedar en un proyecto MANAGED.
- Existe autorización de escritura en memoria (`se memory add` disponible).

## procedure

1. **SELECCIONAR QUÉ ES PERSISTIBLE**: incluir decisiones, cambios, verificaciones,
   pendientes/riesgos y siguiente paso. Excluir:
   - lo trivial o efímero que no aporta a la próxima sesión;
   - datos sensibles o credenciales (nunca se persisten);
   - duplicados de una memoria existente;
   - pruebas que no se ejecutaron (no se registran como si se hubieran corrido);
   - suposiciones presentadas como hechos.
2. **CLASIFICAR LA EVIDENCIA**: etiquetar cada verificación como
   - **VERIFIED**: se ejecutó y hay salida reproducible que lo confirma;
   - **REPORTED**: alguien lo reportó, pero no se verificó de forma independiente;
   - **DESIGN-ONLY**: es propuesta/diseño, no implementación terminada.
   Una propuesta nunca se registra como implementación completada.
3. **ELEGIR SCOPE/PROJECT**: si el trabajo pertenece a un proyecto MANAGED, usar
   `--project <P>` para que la memoria viva en ese proyecto; si es conocimiento
   transversal al repo, usar el store global del repo (sin `--project`). No
   mezclar ambos sin justificarlo.
4. **ELEGIR `topic_key` ESTABLE**: usar una clave estable por familia (por
   ejemplo `session-<checkpoint>` o `session-<tema>`). Una misma familia se
   revisa en el mismo registro en vez de acumular copias.
5. **ESCRIBIR EL REGISTRO**:
   ```bash
   se memory add --type session \
     --content '{"title":"...","summary":"...","decisions":[...],"changes":[...],"verifications":[{"claim":"...","status":"VERIFIED"}],"pending":[...],"risks":[...],"next":[...]}' \
     --project <P> --topic-key <K> --by <autor>
   ```
   `--topic-key` ya hace la llamada idempotente: un registro activo con esa clave
   se revisa en sitio (`revision_count++`) en vez de copiarse. **No combines
   `--topic-key` con `--dedupe`**: `topic_key` tiene precedencia y el dedupe por
   contenido no se aplica. Usa `--dedupe` solo para un registro sin `topic_key`
   que deba contar repeticiones idénticas en lugar de duplicarse.
   
   La revisión por `topic_key` actualiza contenido, `updated_at`,
   `revision_count` y `last_seen_at`; no actualiza `confidence` ni `tags`, que
   conservan los del alta. Si cambian, corrígelos aparte con
   `se memory update`.
6. **EVITAR DUPLICADOS**: antes de añadir, buscar el registro de la familia con
   `se memory search --query <tema> --limit 5`; si ya existe, revisarlo con
   `--topic-key` (upsert) en vez de crear otro.
7. **GUARDAR CHECKPOINT** (si aplica): cuando el cierre sea de un checkpoint,
   persistir además un `--type checkpoint` con el identificador (`CP-0xx`), estado
   y siguiente paso, para permitir la reanudación.
8. **CONFIRMAR LA PERSISTENCIA**: verificar lo guardado con
   `se memory query --project <P> --limit <N>` y, si hay proyecto, abrir el
   registro concreto con `se memory get --memory-id <MEM-XXXX> --project <P>`.
   `get` exige scope de proyecto: sin `--project` devuelve
   `FAIL: memory <ID> not found` por diseño, incluso si el registro existe en el
   store global. Para un registro del store global, confirmar con
   `se memory query --limit <N>` o `se memory search --query <tema>`; si se
   quiere abrir con `get`, pasar `--project <ruta-del-store-global>`.
   Sin esta confirmación no hay cierre.
9. **SI EL ALMACENAMIENTO FALLA**: reportar **BLOCKED** con la causa y la ruta de
   resolución. No fingir cierre ni afirmar persistencia que no ocurrió.

## evidence

Evidencia de cierre = salida de `se memory query`/`se memory search` (o de
`se memory get` cuando hay scope de proyecto) mostrando el registro persistido,
más el `topic_key` y el estado (`VERIFIED`/`REPORTED`/`DESIGN-ONLY`) de cada
verificación. Una afirmación de "memoria guardada" sin la consulta de
confirmación no es evidencia.

## validation

- El cierre es válido si: hay al menos un registro persistido y confirmado por
  consulta; cada verificación tiene su etiqueta (`VERIFIED`/`REPORTED`/
  `DESIGN-ONLY`); no se registraron propuestas como implementación terminada; no
  se guardaron datos sensibles ni duplicados.
- Si falta la confirmación, el cierre queda BLOCKED, no PASS.
- "No había nada que persistir" es una decisión explícita, no un cierre vacío
  silencioso.

## failure_modes

- Declarar cierre sin confirmar con `se memory query`/`se memory search`.
- Usar `se memory get` sin `--project` sobre un registro del store global y
  concluir que el registro no existe.
- Guardar credenciales o datos sensibles en memoria.
- Duplicar registros por no usar `topic_key`; o combinar `--topic-key` con
  `--dedupe` esperando dedupe, cuando `topic_key` tiene precedencia.
- Registrar pruebas no ejecutadas como verificadas.
- Presentar una propuesta (`DESIGN-ONLY`) como trabajo terminado.
- Fingir persistencia cuando el almacenamiento falló.

## outputs

- Uno o más registros `--type session` (y `--type checkpoint` si aplica) con
  `topic_key` estable, decisiones, cambios, verificaciones clasificadas,
  pendientes/riesgos y siguiente paso.
- Salida de confirmación (`se memory query` / `se memory get`) como evidencia de
  persistencia, o estado **BLOCKED** con causa y resolución.

## restrictions

- NO inventa evidencia ni confunde `REPORTED`/`DESIGN-ONLY` con `VERIFIED`.
- NO guarda datos sensibles, credenciales ni información que no deba persistir.
- NO modifica código, artefactos ni el estado del proyecto.
- NO declara cierre sin confirmar la persistencia; si falla, reporta BLOCKED.
- Complementa los commands `se memory` y `se verify|gate`; no los reemplaza.
