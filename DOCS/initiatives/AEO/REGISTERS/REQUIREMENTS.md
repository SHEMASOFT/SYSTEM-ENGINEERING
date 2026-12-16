# REQUIREMENTS — Registro maestro

| Campo | Valor |
|---|---|
| Fuente de verdad | Este documento (PRE-D0, Markdown-first) |
| Estados | Semanticos; traduccion a enums en `../GOVERNANCE/WORKFLOW.md` |
| Ultima actualizacion | 2026-12-12 |

## Reglas

- Cada requisito tiene ID canonico (`REQ-####`) y alias AEO (`AEO-REQ-####`).
- `REQ-####` es la etiqueta canonica para referencias; el alias es navegacion humana.
- Los registros de este documento son **compactos**; los campos ampliados y el nivel detallado se describen en `../TEMPLATES/README.md`.
- Las colecciones JSON `requirements/`, `tasks/`, `evidence/` y `decisions/` **no estan creadas**. `DECISIONS/` es una carpeta Markdown y su contenido actual es canonico para la iniciativa.
- Un requisito `In Progress` esta implementado en documentos pero **no verificado por el propietario**.
- Un requisito solo pasa a `Verified` con evidencia enlazada y revision del propietario.
- `Superseded` se expresa creando un requisito nuevo y marcando el anterior como `Superseded` con rationale y sucesor.
- No se declara cobertura completa si falta requisito, tarea, decision o evidencia.

## AEO-REQ-0001 — Seguimiento versionado y fuente de verdad

| Campo | Valor |
|---|---|
| ID canonico | `REQ-0001` |
| Tipo | REQUIREMENT |
| Prioridad | critical |
| Estado | In Progress (implementado; pendiente de verificacion del propietario) |
| Dependencias | Ninguna |
| Decision | `ADR-1001` |
| Evidencia | `AEO-EVD-0001`, `AEO-EVD-0002`, `AEO-EVD-0003` |

**Descripcion:** AEO debe tener un registro versionado en Git con identidad, estado, requisitos, tareas, decisiones y evidencias recuperables.

**Justificacion:** sin fuente de verdad versionada, el estado se pierde entre conversaciones y se confunde propuesta con implementacion.

**Criterios de aceptacion:**
1. Existe `DOCS/initiatives/AEO/` con `PROJECT.json` valido.
2. Cada documento tiene una responsabilidad y una fuente de verdad declaradas.
3. Los registros maestros viven en Markdown y se referencian entre si.
4. El estado vigente se recupera leyendo `STATUS.md` y la ultima sesion.

## AEO-REQ-0002 — Continuidad entre sesiones

| Campo | Valor |
|---|---|
| ID canonico | `REQ-0002` |
| Tipo | REQUIREMENT |
| Prioridad | critical |
| Estado | In Progress |
| Dependencias | `REQ-0001` |
| Decision | `ADR-1001` |
| Evidencia | `AEO-EVD-0003` |

**Descripcion:** toda sesion debe dejar un paquete de continuidad suficiente para que otro agente retome el trabajo sin leer la conversacion completa.

**Justificacion:** el trabajo durara meses y cambiaran agentes, modelos y conversaciones.

**Criterios de aceptacion:**
1. Existe plantilla de sesion y de paquete de continuidad.
2. `SESSIONS/INDEX.md` registra la sesion inicial.
3. `STATUS.md` indica fase, pendientes, bloqueos y proxima accion.
4. Un agente nuevo puede retomar leyendo README, STATUS, ultima sesion y registros abiertos.

## AEO-REQ-0003 — Trazabilidad completa y honesta

| Campo | Valor |
|---|---|
| ID canonico | `REQ-0003` |
| Tipo | REQUIREMENT |
| Prioridad | high |
| Estado | In Progress |
| Dependencias | `REQ-0001` |
| Decision | `ADR-1001` |
| Evidencia | `AEO-EVD-0003`, `AEO-EVD-0009` |

**Descripcion:** debe existir una matriz navegable requisito → tarea → decision → evidencia → estado.

**Justificacion:** sin trazabilidad no se puede auditar que se hizo ni justificar decisiones.

**Criterios de aceptacion:**
1. `REGISTERS/TRACEABILITY.md` contiene la matriz.
2. Cada tarea referencia al menos un requisito.
3. Cada evidencia relevante referencia requisito o tarea.
4. Los vacios se marcan como vacios; no se declara cobertura completa sin todos los vinculos.

## AEO-REQ-0004 — Memoria auxiliar subordinada

| Campo | Valor |
|---|---|
| ID canonico | `REQ-0004` |
| Tipo | REQUIREMENT |
| Prioridad | high |
| Estado | In Progress |
| Dependencias | `REQ-0001` |
| Decision | `ADR-1001` |
| Evidencia | `AEO-EVD-0004` |

**Descripcion:** la memoria persistente solo puede usarse como recuperacion y referencia; nunca como fuente de verdad ni como archivo historico.

**Justificacion:** la memoria no esta versionada y tiene limitaciones conocidas.

**Criterios de aceptacion:**
1. `GOVERNANCE/MEMORY_PROTOCOL.md` documenta las limitaciones y reglas.
2. No se escriben memorias en PRE-D0.
3. Toda escritura futura exige autorizacion y confirmacion con `query`/`get`.
4. No se usan `--scope`, `--supersedes`, `--related` ni `gc`.

## AEO-REQ-0005 — Gobernanza y autorizaciones separadas

| Campo | Valor |
|---|---|
| ID canonico | `REQ-0005` |
| Tipo | REQUIREMENT |
| Prioridad | critical |
| Estado | In Progress |
| Dependencias | `REQ-0001` |
| Decision | `ADR-1001` |
| Evidencia | `AEO-EVD-0001`, `AEO-EVD-0003` |

**Descripcion:** cada transicion relevante debe tener responsable y autorizacion explicita; ninguna autorizacion implica la siguiente.

**Justificacion:** el propietario conserva la aprobacion final y no se debe inferir permiso.

**Criterios de aceptacion:**
1. `GOVERNANCE/APPROVALS.md` define roles y matriz.
2. Ningun agente aprueba su propio trabajo.
3. Los bloqueos tienen causa y ruta de resolucion.
4. Investigacion, diseno, documentacion, codigo, CI, commit, push, PR, merge y cierre se autorizan por separado.

## AEO-REQ-0006 — Validacion MANAGED explicita

| Campo | Valor |
|---|---|
| ID canonico | `REQ-0006` |
| Tipo | REQUIREMENT |
| Prioridad | high |
| Estado | In Progress |
| Dependencias | `REQ-0001` |
| Decision | `ADR-1001` |
| Evidencia | `AEO-EVD-0002` |

**Descripcion:** AEO debe validarse explicitamente como proyecto MANAGED, sin asumir que Doctor u otros comandos globales lo cubren.

**Justificacion:** AEO vive fuera de `PROJECTS/` y los comandos globales no lo escanean.

**Criterios de aceptacion:**
1. `PROJECT.json` valida contra el schema.
2. `master_system_version` coincide con `VERSION`.
3. `python SCRIPTS/se.py validate --project DOCS/initiatives/AEO` pasa.
4. La ejecucion y su duracion quedan registradas en evidencia.

## AEO-REQ-0007 — Clasificacion epistemica obligatoria

| Campo | Valor |
|---|---|
| ID canonico | `REQ-0007` |
| Tipo | REQUIREMENT |
| Prioridad | high |
| Estado | In Progress |
| Dependencias | `REQ-0001` |
| Decision | `ADR-1001` |
| Evidencia | `AEO-EVD-0002`, `AEO-EVD-0004` |

**Descripcion:** toda afirmacion importante debe clasificarse como `VERIFIED`, `REPORTED`, `DESIGN-ONLY` o `BLOCKED`.

**Justificacion:** evita presentar propuestas o informes como implementacion comprobada.

**Criterios de aceptacion:**
1. Los documentos y evidencias usan la clasificacion.
2. Un hallazgo `REPORTED` no se eleva a `VERIFIED` sin reproducir la comprobacion.
3. La auditoria de memoria permanece `REPORTED` hasta D0.
4. Los informes separan trabajo, evidencia, resultados, limitaciones, decisiones y pendientes.

## AEO-REQ-0008 — Deuda de memoria como insumo de D0

| Campo | Valor |
|---|---|
| ID canonico | `REQ-0008` |
| Tipo | REQUIREMENT |
| Prioridad | medium |
| Estado | Proposed (D0 cerrado; revalidación completada, pendiente de revisión del propietario) |
| Dependencias | `REQ-0004`, `REQ-0007` |
| Decision | `ADR-1001` |
| Evidencia | `AEO-EVD-0004` |

**Descripcion:** los 17 hallazgos de la auditoria de memoria deben conservarse como insumo `REPORTED` y revalidarse en D0 antes de tratarlos como diagnostico definitivo.

**Justificacion:** una auditoria no reproducida en PRE-D0 no puede convertirse en diagnostico ni en base de cambios; D0 necesita partir de hipotesis documentadas y verificables.

**Criterios de aceptacion:**
1. El informe esta versionado en `REGISTERS/EVIDENCE.md` como `AEO-EVD-0004`.
2. Cada hallazgo tiene referencia, hipotesis y metodo de verificacion previsto.
3. No se corrige la deuda en PRE-D0.
4. D0 evalua relevancia, impacto, alternativas y costo antes de proponer cambios.

## AEO-REQ-0009 — Markdown-first sin duplicacion

| Campo | Valor |
|---|---|
| ID canonico | `REQ-0009` |
| Tipo | REQUIREMENT |
| Prioridad | high |
| Estado | In Progress |
| Dependencias | `REQ-0001` |
| Decision | `ADR-1001` |
| Evidencia | `AEO-EVD-0003` |

**Descripcion:** en PRE-D0, la documentacion y los registros son Markdown; solo `PROJECT.json` es JSON. No se crean colecciones JSON duplicadas.

**Justificacion:** evita dos fuentes de verdad y mantiene el costo de PRE-D0 proporcionado.

**Criterios de aceptacion:**
1. No existen `requirements/`, `tasks/`, `evidence/` ni `decisions/` JSON en AEO; no estan creadas y no se crean en PRE-D0. `DECISIONS/` es una carpeta Markdown canonica.
2. `PROJECT.json` es el unico JSON del proyecto.
3. `GOVERNANCE/WORKFLOW.md` documenta la via de promocion a JSON si una fase futura lo requiere.
4. No se declara `se trace` operativo mientras no existan registros JSON.

## AEO-REQ-0011 — Arquitectura objetivo documentada (D1)

| Campo | Valor |
|---|---|
| ID canonico | `REQ-0011` |
| Tipo | REQUIREMENT |
| Prioridad | critical |
| Estado | In Progress |
| Dependencias | `REQ-0001`, `REQ-0003` |
| Decision | `ADR-1002` (propuesta) |
| Evidencia | `ARCHITECTURE/TO_BE.md` (D1, DESIGN-ONLY) |

**Descripcion:** AEO debe tener una arquitectura objetivo documentada que defina componentes, responsabilidades, flujos de datos, modelo de memoria, orquestación, observabilidad, gobernanza y estrategia de integración.

**Justificacion:** sin arquitectura objetivo, el diseño de implementación carece de base y los componentes se duplican o se construyen sin coherencia.

**Criterios de aceptacion:**
1. `ARCHITECTURE/TO_BE.md` contiene la arquitectura objetivo con las nueve capacidades (C1-C9).
2. Cada capacidad tiene responsabilidades y límites claros.
3. Las brechas AS-IS están vinculadas a componentes o decisiones (`GAPS.md`).
4. No existen componentes duplicados sin justificación.
5. Las decisiones relevantes están documentadas en ADRs.

---

## AEO-REQ-0012 — Primer recorrido funcional (P0)

| Campo | Valor |
|---|---|
| ID canonico | `REQ-0012` |
| Tipo | REQUIREMENT |
| Prioridad | critical |
| Estado | Proposed (D1) |
| Dependencias | `REQ-0011` |
| Decision | `ADR-1005` (propuesta) |
| Evidencia | `ARCHITECTURE/SDD-P0.md` (D1, DESIGN-ONLY) |

**Descripcion:** AEO debe definir una primera entrega funcional (P0) que complete un recorrido real de extremo a extremo: recibir tarea, comprender intención, clasificar riesgo, recuperar contexto, planificar, seleccionar agentes, delegar, supervisar, recoger resultados, verificar, detectar bloqueos, producir informe verificable y cerrar sesión.

**Justificacion:** evitar sobreingeniería construyendo todo horizontalmente; entregar valor funcional temprano y evolucionar después.

**Criterios de aceptacion:**
1. `ARCHITECTURE/SDD-P0.md` especifica el recorrido P0 de extremo a extremo.
2. Cada paso del recorrido tiene criterios de aceptación comprobables.
3. El recorrido funciona con capacidades disponibles, sin depender de funcionalidades futuras.
4. El backlog de implementación tiene tareas, dependencias y criterios de aceptación.

---

## AEO-REQ-0013 — Estrategia de pruebas y trazabilidad (D1)

| Campo | Valor |
|---|---|
| ID canonico | `REQ-0013` |
| Tipo | REQUIREMENT |
| Prioridad | high |
| Estado | Proposed (D1) |
| Dependencias | `REQ-0011`, `REQ-0012` |
| Decision | `ADR-1002` (propuesta) |
| Evidencia | `REGISTERS/TEST-STRATEGY.md` (D1, DESIGN-ONLY) |

**Descripcion:** AEO debe definir una estrategia de pruebas escalonada y una matriz de trazabilidad que vincule requisitos, tareas, decisiones, evidencias y estados.

**Justificacion:** sin estrategia de pruebas, no se puede verificar que el diseño se implemente correctamente; sin trazabilidad, no se puede auditar qué se hizo.

**Criterios de aceptacion:**
1. `REGISTERS/TEST-STRATEGY.md` define pruebas escalonadas (afectadas → integración → suite completa).
2. La matriz de trazabilidad vincula requisitos → tareas → decisiones → evidencias → estados.
3. Los vacíos se marcan como `Pendiente` o `N/A`, nunca se inventan.

---

## AEO-REQ-0010 — Descubribilidad

| Campo | Valor |
|---|---|
| ID canonico | `REQ-0010` |
| Tipo | REQUIREMENT |
| Prioridad | medium |
| Estado | In Progress |
| Dependencias | `REQ-0001` |
| Decision | `ADR-1001` |
| Evidencia | `AEO-EVD-0001`, `AEO-EVD-0003` |

**Descripcion:** un agente nuevo debe encontrar AEO por su ruta canonica y su `README.md`, aunque `DOCS/README.md` aun no lo enlace.

**Justificacion:** la iniciativa debe ser localizable sin conocimiento previo de la conversacion.

**Criterios de aceptacion:**
1. `DOCS/initiatives/AEO/README.md` existe y explica que es AEO.
2. La ruta canonica esta declarada en `STATUS.md` y `CHARTER.md`.
3. La inconsistencia de `DOCS/README.md` queda registrada como deuda.
4. No se modifica `DOCS/README.md` sin autorizacion.

---

## AEO-REQ-0014 — Fase 0: motor de orquestacion, runner y capa LLM reales

| Campo | Valor |
|---|---|
| ID canonico | `REQ-0014` |
| Tipo | REQUIREMENT |
| Prioridad | critical |
| Estado | In Progress (Fase 0 autorizada) |
| Dependencias | `REQ-0008`, `ADR-1006` |
| Decision | `ADR-1006` |
| Evidencia | `AEO-EVD-0014` (diagnostico) |

**Descripcion:** el motor de orquestacion y el ejecutor de agentes deben funcionar de extremo a extremo con paso de contexto, herramientas y proveedores LLM reales.

**Justificacion:** sin propagacion de salidas ni bucle multigiro, el sistema no orquesta agentes; solo simula hacerlo.

**Criterios de aceptacion:**
1. Un workflow de 3+ nodos propaga `outputs` y `memory:new:*` sin mock de `AgentRunner.run`.
2. `AgentRunner` ejecuta un bucle multigiro de herramientas con `max_tool_turns`, limpieza de fences JSON y herramienta `memory`.
3. Los proveedores LLM aceptan tools, `temperature` y `max_tokens`; el modelo configurado es el mismo que usa `AgentRunner`.
4. `--start-node`, retry, timeout y condiciones estan implementados o retirados del esquema.
5. `se execute --json` valida contra `execute.schema.json` y CON-05 pasa.
6. `httpx` no bloquea los adaptadores cuando no esta instalado.

## AEO-REQ-0015 — Fase 0: seguridad y gobernanza sin bypasses

| Campo | Valor |
|---|---|
| ID canonico | `REQ-0015` |
| Tipo | REQUIREMENT |
| Prioridad | critical |
| Estado | In Progress (Fase 0 autorizada) |
| Dependencias | `REQ-0014`, `ADR-1006` |
| Decision | `ADR-1006` |
| Evidencia | `AEO-EVD-0014` (diagnostico) |

**Descripcion:** el sandbox de escritura, los MCP de skills, `se restore` y los controles de ceremonia/autoridad/capacidades deben impedir escrituras y aprobaciones fuera de alcance.

**Justificacion:** un escape de sandbox o un bypass de gobernanza invalida la trazabilidad y la seguridad del proceso.

**Criterios de aceptacion:**
1. Toda escritura de agente se contiene a `project_dir`; `WRITE_DOCS` no habilita `IMPLEMENT`.
2. `skill_server` valida contencion de rutas antes de `rmtree`; `security.py` escanea `scripts/` y clasifica RCE como `high`.
3. `se restore` filtra path traversal.
4. Ceremonia, autoridad y capacidades se aplican antes del dispatch; los bypasses conocidos quedan denegados y probados.

## AEO-REQ-0016 — Fase 1: coherencia de contratos, memoria y continuidad

| Campo | Valor |
|---|---|
| ID canonico | `REQ-0016` |
| Tipo | REQUIREMENT |
| Prioridad | high |
| Estado | Proposed (requiere autorizacion separada) |
| Dependencias | `REQ-0014`, `REQ-0015` |
| Decision | `ADR-1006` |
| Evidencia | `AEO-EVD-0004`, `AEO-EVD-0014` |

**Descripcion:** una sola fuente de verdad de agentes, gobernanza completa, memoria P3.1 correcta y continuidad real (`handoff`, HAR, `resume`, `context`).

**Criterios de aceptacion:**
1. `AgentRunner` deriva de `AGENTS/*/agent.json` o se retira la fuente duplicada.
2. `WRITE_MEMORY` existe en `task.schema.json` y las capacidades se aplican en runtime con precedencia `DENY`.
3. `ledger.classify_recovery()` es correcto tras `add`; FTS5 no borra otros proyectos; `topic_key` y `gc` funcionan.
4. `handoff create` acepta tareas `BLOCKED`; HAR -> `answer` -> `resume` funciona; `context` evalua todos los gates.
5. Proyectos externos como `DOCS/initiatives/AEO` se resuelven en MCP/intelligence/discovery.

## AEO-REQ-0017 — Fase 2: orquestacion full-stack

| Campo | Valor |
|---|---|
| ID canonico | `REQ-0017` |
| Tipo | REQUIREMENT |
| Prioridad | high |
| Estado | Proposed (requiere autorizacion separada) |
| Dependencias | `REQ-0014`, `REQ-0016` |
| Decision | `ADR-1006` |
| Evidencia | `AEO-EVD-0014` |

**Descripcion:** unificar `intent -> plan -> workflow -> execute -> verify -> gate -> close` en un pipeline con oleadas paralelas, gates durables y evidencia por tarea.

**Criterios de aceptacion:**
1. Existe un compilador `Plan -> Workflow` con oleadas y dependencias.
2. La ejecucion paralela real reintenta fallos transitorios.
3. Un gate `MANUAL` pausa con HAR y checkpoint `PAUSED(har_id)`; `se resume` reanuda exactamente.
4. Cada nodo actualiza `TASK` y emite `EVD`/`ART`/`EXR`.
5. Se mide el ahorro de tokens antes/despues.
6. `execution.schema.json` valida la salida real.

## AEO-REQ-0018 — Fase 3: AEO, multi-runtime y observabilidad

| Campo | Valor |
|---|---|
| ID canonico | `REQ-0018` |
| Tipo | REQUIREMENT |
| Prioridad | medium |
| Estado | Proposed (requiere autorizacion separada) |
| Dependencias | `REQ-0017` |
| Decision | `ADR-1006` |
| Evidencia | `AEO-EVD-0014` |

**Descripcion:** adaptadores multi-runtime mantenibles, `commands.py` descompuesto y SE-CONSOLE con visibilidad real de orquestacion.

**Criterios de aceptacion:**
1. IR comun de adaptadores con `render_agent`, `render_command` y `render_mcp`; sin fugas `{env:...}`.
2. Paridad multi-runtime auditada por `se doctor`.
3. `commands.py` descompuesto en servicios con CLI delgado.
4. SE-CONSOLE muestra workflows, oleadas, checkpoints, HAR, telemetria y proyectos externos.
5. Documentacion y ADRs formales; `se coverage rebase` limpio.

## AEO-REQ-0019 — Contexto persistente para cualquier harness

| Campo | Valor |
|---|---|
| ID canonico | `REQ-0019` |
| Tipo | REQUIREMENT |
| Prioridad | critical |
| Estado | In Progress |
| Dependencias | `REQ-0001`, `REQ-0002` |
| Decision | `ADR-1001`, `ADR-1006` |
| Evidencia | `AEO-EVD-0014`, `AEO-EVD-0015` |

**Descripcion:** cualquier agente o harness debe poder retomar AEO leyendo documentos versionados, sin depender de la conversacion original ni de memoria no versionada.

**Justificacion:** el trabajo durara meses y cambiaran agentes, modelos y entornos.

**Criterios de aceptacion:**
1. `STATUS.md` refleja el estado real de Git y de la fase.
2. `AS_IS.md`, `GAPS.md`, `TO_BE.md` y `ROADMAP.md` estan actualizados.
3. Existe una sesion y un paquete de continuidad con instrucciones exactas.
4. Un agente nuevo identifica la siguiente accion autorizada y lo que no debe hacer.
