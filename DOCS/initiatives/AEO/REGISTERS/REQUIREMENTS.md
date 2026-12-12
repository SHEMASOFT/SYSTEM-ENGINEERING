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
