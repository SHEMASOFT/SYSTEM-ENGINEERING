# WORKFLOW — Estados, transiciones y actualizacion

| Campo | Valor |
|---|---|
| Alcance | AEO PRE-D0 |
| Ultima actualizacion | 2026-12-10 |

## 1. Fuente de verdad por categoria

| Informacion | Fuente canonica |
|---|---|
| Identidad del proyecto | `PROJECT.json` |
| Vision y proposito | `CHARTER.md` |
| Alcance | `SCOPE.md` |
| Estado actual | `STATUS.md` |
| Requisitos | `REGISTERS/REQUIREMENTS.md` |
| Tareas | `REGISTERS/TASKS.md` |
| Decisiones | `DECISIONS/` |
| Riesgos | `REGISTERS/RISKS.md` |
| Evidencias | `REGISTERS/EVIDENCE.md` |
| Experimentos | `REGISTERS/EXPERIMENTS.md` |
| Trazabilidad | `REGISTERS/TRACEABILITY.md` |
| Historial de sesiones | `SESSIONS/` |
| Investigaciones | `RESEARCH/` |
| Arquitectura | `ARCHITECTURE/` |
| Proximos hitos | `ARCHITECTURE/ROADMAP.md` |
| Recuperacion rapida | Memoria auxiliar (si esta autorizada) |

Si dos documentos contradicen un mismo dato, prevalece la fuente canonica y se corrige la referencia secundaria.

## 2. Estados semanticos y traduccion a schemas

En PRE-D0 los estados se aplican a documentos Markdown. Si una fase futura crea registros JSON, se usaran estos mapeos.

### Tareas

| Semantico (Markdown) | Enum de schema | Nota |
|---|---|---|
| Proposed | `PENDING` | Tarea identificada, no lista |
| Ready | `READY` | Dependencias resueltas |
| Approved | `READY` | Autorizada; el schema no distingue `APPROVED` |
| In Progress | `IN_PROGRESS` | En ejecucion |
| Blocked | `BLOCKED` | Exige `blocked_reason` y `resolution_path` en JSON |
| In Review | `VERIFYING` | Verificacion o revision |
| Completed | `DONE` | Criterios cumplidos y evidencia |
| Cancelled | `CANCELLED` | Cancelada con razon |
| Superseded | `CANCELLED` | Referencia a la tarea sucesora; el schema no tiene `SUPERSEDED` |

### Requisitos

| Semantico (Markdown) | Enum de schema | Nota |
|---|---|---|
| Proposed | `PROPOSED` | Sin aprobar |
| Approved | `APPROVED` | Aprobado por el propietario |
| In Progress | `IMPLEMENTED` | Implementado, pendiente de verificacion |
| Verified | `VERIFIED` | Verificado con evidencia |
| Rejected | `REJECTED` | Exige `rationale` en JSON |
| Superseded | `DEFERRED` | Exige `rationale` y referencia al sucesor; el schema no tiene `SUPERSEDED` |

### Decisiones

| Semantico (Markdown) | Enum de schema | Nota |
|---|---|---|
| Proposed | `PROPOSED` | Sin aprobar |
| Accepted | `ACCEPTED` | Aprobada |
| Superseded | `SUPERSEDED` | Reemplazada por otra ADR |
| Deprecated | `DEPRECATED` | Ya no aplica, sin reemplazo |
| Rejected | `REJECTED` | Rechazada |

### Fases

Las fases no tienen schema. Se usa: `Not Started`, `In Progress`, `Blocked`, `Ready for Owner Review`, `Approved`, `Closed`.

### Evidencias

`PASS`, `FAIL`, `WARN`, `INFO` para el resultado; `VERIFIED`, `REPORTED`, `DESIGN-ONLY`, `BLOCKED` para la clasificacion epistemica.

## 3. Transiciones

| Transicion | Quien la propone | Quien la aprueba | Evidencia minima |
|---|---|---|---|
| Requisito `Proposed → Approved` | Analyst | Propietario | Criterios de aceptacion y decision |
| Requisito `Approved → In Progress` | Planner/Implementer | Coordinador | Tarea autorizada |
| Requisito `In Progress → Verified` | Tester | Propietario | Evidencia y revision |
| Tarea `Proposed → Ready` | Planner | Coordinador | Dependencias resueltas |
| Tarea `Ready → In Progress` | Implementer | Coordinador | Autorizacion de ejecucion |
| Tarea `In Progress → Completed` | Implementer | Reviewer/Coordinador | Evidencia de criterios |
| Tarea `Ready → Blocked` | Cualquiera | Coordinador | Causa y ruta de resolucion |
| Decision `Proposed → Accepted` | Architect | Propietario | Alternativas, criterios y evidencia |
| Fase `In Progress → Ready for Owner Review` | Coordinador | — | Entregables y validacion |
| Fase `Ready for Owner Review → Approved` | Coordinador | Propietario | Revision formal |
| Fase `Approved → Closed` | Coordinador | Propietario | Cierre y siguiente hito |

Ninguna transicion se aprueba a si misma. Las puertas manuales se atestiguan con humano, fecha y evidencia.

## 4. Apertura de sesion

1. Leer `README.md` y `STATUS.md`.
2. Leer la ultima sesion cerrada o preparada.
3. Revisar tareas, decisiones, riesgos y evidencias abiertas.
4. Confirmar autorizaciones vigentes.
5. Verificar rama, `HEAD` y estado Git.
6. Definir objetivo, limites y criterios de exito de la sesion.
7. Declarar que esta autorizado y que no.

## 5. Cierre de sesion

1. Registrar actividades y cambios.
2. Registrar decisiones y estados.
3. Asociar evidencias.
4. Actualizar riesgos, trazabilidad y `STATUS.md`.
5. Crear la sesion en `SESSIONS/` y actualizar el indice.
6. Generar el paquete de continuidad.
7. Ejecutar la validacion aplicable.
8. Revisar Git y archivos nuevos.
9. Si la memoria esta autorizada, escribir y confirmar con `query`/`get`.
10. Indicar el siguiente paso autorizado.

Si la persistencia falla o no se puede confirmar, la sesion queda `BLOCKED`; los documentos versionados no se alteran por el fallo.

## 6. Cierre de fase

Una fase solo se cierra si:

- Los objetivos estan satisfechos.
- Los requisitos aplicables tienen resultado verificable.
- Las tareas estan cerradas o transferidas con justificacion.
- Las decisiones estan registradas.
- Las evidencias estan enlazadas.
- Los riesgos residuales estan documentados.
- La documentacion esta actualizada.
- Las validaciones pasan.
- No hay bloqueos desconocidos.
- El propietario aprueba el cierre.

## 7. Reglas de actualizacion

- Registrar en el momento del hecho, no reconstruir semanas despues.
- No duplicar informes; enlazar la evidencia.
- Los indices son vistas; no son fuente de verdad.
- Los documentos vivos (`STATUS.md`, `TRACEABILITY.md`, `RISKS.md`) se actualizan.
- Los historicos (sesiones, informes de fase, ADRs aprobadas) no se reescriben.
- Archivar fases cerradas sin perder historial.
- Un cambio de estado se registra con fecha, causa y evidencia.

## 8. Markdown-first y promocion futura

- En PRE-D0, solo `PROJECT.json` es JSON.
- No se crean colecciones JSON (`requirements/`, `tasks/`, `evidence/`, `decisions/`) para evitar duplicacion. No estan creadas; `DECISIONS/` es una carpeta Markdown canonica.
- Las plantillas y registros Markdown **no son contratos JSON 1:1**; una conversion futura no puede limitarse a serializarlos.
- Si una fase futura necesita `se trace`, gates automaticos o validacion por schema, se crea un ADR que defina:
  1. Auditoria de los schemas de destino y de su version.
  2. Mapeo explicito de categorias y estados Markdown a los enums de los schemas.
  3. Conservacion de la informacion semantica (contexto, justificacion, criterios, limites e historial).
  4. Contrato de sucesores: cual es la fuente de verdad resultante y como se archiva el Markdown.
  5. Como se evita la duplicacion y se conserva el historial.
  6. Aprobacion del propietario.
- Mientras no exista ese ADR, `se trace` no aplica a AEO y la trazabilidad es la matriz Markdown.
