# AEO-TASK-#### — <Titulo de la tarea>

| Campo | Valor |
|---|---|
| ID canonico | `TASK-####` |
| Fase | PRE-D0 / D0 / D1 / D2 ... |
| Prioridad | critical / high / medium / low |
| Dependencias | `AEO-TASK-####` o `Ninguna` |
| Requisitos | `AEO-REQ-####` |
| Responsable | <rol o agente> |
| Autorizacion | <autorizacion expresa o `No autorizado`> |
| Estado | Proposed / Ready / In Progress / Blocked / In Review / Completed / Cancelled / Superseded |
| Evidencia | `AEO-EVD-####` o `Pendiente` |

**Objetivo:** <resultado concreto esperado>

**Criterios de finalizacion:**
1. <criterio verificable>
2. <criterio verificable>

**Si esta Blocked:**
- Causa: <bloqueo real>
- Ruta de resolucion: <accion y responsable>

**Historial de estado:**

| Fecha | Estado anterior | Estado nuevo | Causa | Autorizacion |
|---|---|---|---|---|
| YYYY-MM-DD | — | Proposed | Creacion | <autorizacion> |

**Si se supersede:** `Superseded por AEO-TASK-####` con razon registrada. El schema no tiene `SUPERSEDED`; se mapea a `CANCELLED` con referencia.
