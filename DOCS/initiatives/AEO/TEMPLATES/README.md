# TEMPLATES — Plantillas reutilizables

| Plantilla | Uso |
|---|---|
| [`REQUIREMENT.md`](REQUIREMENT.md) | Requisito (`AEO-REQ-####`) |
| [`TASK.md`](TASK.md) | Tarea (`AEO-TASK-####`) |
| [`DECISION.md`](DECISION.md) | Decision arquitectonica (`ADR-####`) |
| [`EVIDENCE.md`](EVIDENCE.md) | Evidencia (`AEO-EVD-####`) |
| [`RISK.md`](RISK.md) | Riesgo (`AEO-RSK-####`) |
| [`EXPERIMENT.md`](EXPERIMENT.md) | Experimento (`AEO-EXP-####`) |
| [`RESEARCH.md`](RESEARCH.md) | Investigacion (`AEO-RES-####`) |
| [`SESSION.md`](SESSION.md) | Sesion (`AEO-SES-####`) |
| [`CONTINUITY_PACKAGE.md`](CONTINUITY_PACKAGE.md) | Paquete de continuidad para transferir trabajo |

## Dos niveles de registro

AEO admite dos niveles. El nivel compacto es obligatorio para todo registro; el detallado es opcional y se usa cuando agrega valor real.

### (a) Registro compacto

Vive dentro del registro maestro (`REGISTERS/REQUIREMENTS.md`, `TASKS.md`, `RISKS.md` y `EVIDENCE.md`). Es la forma por defecto en PRE-D0.

Campos minimos obligatorios por tipo:

| Tipo | Campos minimos |
|---|---|
| REQUIREMENT | ID canonico y alias, tipo, prioridad, estado, descripcion, justificacion, criterios de aceptacion y referencias aplicables (dependencias, decision, evidencia) |
| TASK | ID canonico y alias, fase, clase, prioridad, requisito(s), responsable, autorizacion, estado, objetivo/criterio de finalizacion y evidencia aplicable |
| RISK | ID, probabilidad, impacto, exposicion, estado, causa, efecto, mitigacion, responsable y evidencia cuando exista |
| EVIDENCE | ID, fecha, metodo/comando, resultado, clasificacion epistemica, alcance/limitaciones y relaciones |

En el registro compacto **no se exige `N/A`** para campos que no correspondan al tipo de registro. Si un campo del minimo no aplica de forma genuina, se omite o se declara la razon; no se rellena artificialmente.

### (b) Registro detallado

Usa la plantilla individual cuando se necesite mayor documentacion. Conserva los campos ampliados:

- REQUIREMENT: creado/actualizado, fuera de alcance, historial de estado.
- TASK: objetivo extendido, historial de estado, causa y ruta de resolucion si esta `Blocked`.
- RISK: plan de contingencia, criterio de cierre, historial.
- EVIDENCE: worktree, commit/base, duracion, comandos exactos, salida relevante, evidencia cruda (no versionada), que no prueba.
- SESSION / CONTINUITY_PACKAGE: estado inicial, autorizaciones utilizadas, instrucciones para retomar, preguntas abiertas.

En el nivel detallado los campos de la plantilla se conservan completos; si un campo no aplica, se escribe `N/A` con razon breve.

## Cuando crear un documento individual

Crear un documento individual (nivel detallado) solo si se cumple al menos una condicion:

1. La decision, autorizacion, resultado o evidencia requiere contexto que no cabe razonablemente en el registro compacto.
2. Debe preservarse como historico inmutable (sesiones, ADRs aprobadas, informes de auditoria).
3. Varias tareas o requisitos lo referencian y duplicarlo generaria divergencia.
4. Existe riesgo real de perder informacion necesaria para comprender o reproducir el hecho.

## Reglas

- Copiar la plantilla y reemplazar los marcadores `####` y `<...>`.
- No se omite informacion necesaria para comprender una decision, una autorizacion, un resultado o una evidencia.
- Usar referencias cruzadas (ID y enlace relativo) para evitar duplicacion; el detalle vive en un solo lugar.
- Los estados siguen `GOVERNANCE/WORKFLOW.md` y su traduccion a los enums de los schemas.
- Los IDs no se reutilizan ni se renumeran.
- Los documentos historicos (sesiones, ADRs aprobadas) no se reescriben.
- Las plantillas Markdown son plantillas documentales, no contratos JSON. Ver la seccion siguiente.

## Plantillas Markdown y promocion futura a JSON

Las plantillas Markdown **no son contratos JSON 1:1**. Una conversion futura no puede limitarse a serializar estos documentos: exigira, como minimo:

1. Auditoria de los schemas de destino y de su version.
2. Mapeo explicito de categorias y estados Markdown a los enums de los schemas.
3. Conservacion de la informacion semantica (contexto, justificacion, limites, historial).
4. Contrato de sucesores: que documento queda como fuente de verdad y cual se archiva.
5. Un ADR especifico que registre la decision, las alternativas y las consecuencias.
6. Aprobacion del propietario.

Mientras no exista ese ADR, las plantillas y los registros siguen siendo Markdown. Las notas inline en plantillas (por ejemplo `DECISION.md` o `EVIDENCE.md`) son aclaraciones y no cambian su naturaleza Markdown.
