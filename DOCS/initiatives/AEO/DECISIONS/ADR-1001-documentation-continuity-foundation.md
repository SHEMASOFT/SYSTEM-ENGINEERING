# ADR-1001 — Fundacion documental, continuidad y enfoque Markdown-first

| Campo | Valor |
|---|---|
| ID canonico | `ADR-1001` |
| Alias AEO | `AEO-DEC-0001` |
| Fecha | 2026-12-10 |
| Estado | **Accepted** |
| Categoria | process / architecture |
| Proyecto | `PRJ-AEO` |
| Decisor | SHEMASOFT (propietario) |
| Aprobacion | Autorizacion de Puerta B, 2026-12-10 |
| Supersede | Ninguna |
| Superseded por | Ninguna |

## 1. Contexto

SYSTEM-ENGINEERING cerro P3.1 Fase 3 con el merge `2a2cb3b8c8d94cd7c6f79ac84067a3f044c64328` (PR #126) y el commit de implementacion `51ddc63...`. AEO necesita continuidad durante meses, multiples fases, conversaciones, agentes, modelos y harnesses.

El repositorio ya tiene schemas, gates, lifecycle, memoria, skills de cierre y handoff. Sin embargo:

- `DOCS/internal/` esta gitignored y reservado para material de trabajo.
- `PROJECTS/*` esta gitignored.
- `MEMORY/` y `.se/` estan gitignored.
- La memoria persistente tiene limitaciones conocidas y no es fuente de verdad.
- No existe una capa versionada de seguimiento de iniciativas.
- `DOCS/README.md` afirma que el arbol publico solo contiene documentacion de referencia.

## 2. Problema

Sin una fuente de verdad versionada, el estado de AEO se pierde entre conversaciones, las decisiones no se justifican y las propuestas se confunden con implementacion. Si se usa la memoria como archivo, el historial depende de un store no versionado con limitaciones de idempotencia y auditoria.

## 3. Alternativas consideradas

| Alternativa | Pros | Contras |
|---|---|---|
| `DOCS/internal/AEO/` | Ya reservado para trabajo interno; no publica | Gitignored; no cumple trazabilidad en Git |
| `PROJECTS/AEO/` | Tooling SE nativo; validacion MANAGED | Gitignored; no se publica |
| `DOCS/initiatives/AEO/` Markdown-first | Git como fuente de verdad; bajo costo; legible; reutiliza validacion MANAGED | No valida registros Markdown con schema; no usa `se trace` |
| `DOCS/initiatives/AEO/` JSON-first | Validacion por schema; `se trace`; gates | Duplicacion con Markdown; mayor costo y friccion en PRE-D0 |
| Implementar AEO ahora | Avance rapido | Viola la separacion investigacion/diseno/implementacion; sin diagnostico D0 |

## 4. Criterios de evaluacion

1. Trazabilidad y auditabilidad en Git.
2. Una sola fuente de verdad por categoria.
3. Bajo costo y baja duplicacion en PRE-D0.
4. Compatibilidad con schemas y validacion MANAGED.
5. Continuidad entre sesiones y agentes.
6. Reversibilidad y posibilidad de promocion futura.
7. Respeto a las autorizaciones y prohibiciones del propietario.
8. Claridad para un agente nuevo.

## 5. Decision

Se adopta:

1. **Ubicacion canonica:** `DOCS/initiatives/AEO/`.
2. **Enfoque Markdown-first:** los registros maestros son Markdown; `PROJECT.json` es el unico JSON en PRE-D0.
3. **Memoria auxiliar:** la memoria persistente es recuperacion, no fuente de verdad; no se escribe en PRE-D0.
4. **Identidad MANAGED:** `PRJ-AEO`, `criticality: high`, `lifecycle_state: DRAFT`, `master_system_version: 0.12.0`.
5. **IDs:** canonicos `REQ/TASK/EVD/ADR-####`; alias `AEO-*` para navegacion; ADRs de AEO en `ADR-1001+`.
6. **Estados semanticos en Markdown** con tabla de traduccion a los enums de los schemas en `GOVERNANCE/WORKFLOW.md`.
7. **Base:** worktree aislado desde `2a2cb3b8c8d94cd7c6f79ac84067a3f044c64328`; rama `feat/adaptive-engineering-orchestrator-foundation`.
8. **Sin cambios** en codigo, agentes, skills, policies, CI ni documentacion ajena.
9. **Sin modificar `DOCS/README.md`:** la inconsistencia se registra como deuda (`AEO-RSK-0003`, `TASK-0008`).
10. **Sin `DOCS/internal/AEO/`** salvo necesidad concreta.

## 6. Razon

Es la unica alternativa que cumple simultaneamente:

- Git como fuente de verdad.
- Bajo costo y ausencia de duplicacion en PRE-D0.
- Reutilizacion de la validacion MANAGED existente.
- Separacion estricta entre documentacion, diagnostico y diseno.
- Posibilidad de promocion futura a JSON mediante un ADR nuevo.

## 7. Consecuencias

**Positivas:**

- Historial auditable y revisable mediante Git.
- Onboarding rapido de agentes.
- Decisiones y evidencias con contexto.
- Bajo acoplamiento con la memoria no versionada.

**Negativas / costos:**

- `se validate` valida el manifiesto y colecciones JSON, pero no los registros Markdown.
- `se trace` no esta operativo hasta que existan registros JSON.
- La trazabilidad Markdown es manual y requiere disciplina.
- El floor de version obliga a actualizar `master_system_version` en cada bump de `VERSION`.
- `DOCS/README.md` queda inconsistente hasta que se autorice su correccion.

## 8. Trade-offs

Se prioriza **claridad, bajo costo y fuente de verdad unica** sobre **validacion automatica de cada registro**. La validacion automatica se pospone hasta que una fase futura necesite gates o `se trace`; en ese momento se evaluara la promocion a JSON con un ADR nuevo.

## 9. Riesgos

| Riesgo | Mitigacion |
|---|---|
| Deriva Markdown vs JSON futuro | Regla de promocion y ADR nuevo; no duplicar |
| Uso indebido de memoria como archivo | `GOVERNANCE/MEMORY_PROTOCOL.md`; sin escrituras en PRE-D0 |
| Auto-aprobacion de estados | Crear en `Proposed`; aprobar con `--by` humano |
| Scope creep | `SCOPE.md`; puertas; revision del propietario |
| Floor de version desactualizado | Checklist de release; validacion explicita |

## 10. Evidencia

- `AEO-EVD-0001`: preflight de Puerta A.
- `AEO-EVD-0003`: inventario de creacion y estado Git.
- `AEO-EVD-0004`: auditoria de memoria `REPORTED`.
- `AEO-EVD-0005`: verificacion de P3.1.
- Autorizacion del propietario: "Autorizo Puerta B con los valores por defecto", 2026-12-10.

## 11. Aprobacion

| Campo | Valor |
|---|---|
| Aprobador | SHEMASOFT |
| Fecha | 2026-12-10 |
| Mecanismo | Autorizacion expresa de Puerta B |
| Alcance | Acepta la decision de ubicacion, continuidad y Markdown-first; creacion, validacion e informe de PRE-D0; sin commit ni publicacion |
| No aprueba | El paquete PRE-D0 completo: la revision final es una puerta independiente (`TASK-0005`) |
| Revision final | Pendiente sobre el paquete PRE-D0 |

**Nota:** `Accepted` describe el estado de la decision, no la aprobacion del paquete. La revision del propietario puede aprobar, corregir o rechazar PRE-D0 sin cambiar el estado de `ADR-1001`.

## 12. Relaciones

- Requisitos: `AEO-REQ-0001`..`AEO-REQ-0010`.
- Tareas: `AEO-TASK-0001`..`AEO-TASK-0009`.
- Evidencias: `AEO-EVD-0001`..`AEO-EVD-0005`.
- Riesgos: `AEO-RSK-0001`..`AEO-RSK-0007`.
- Decisiones del Master System: ninguna; si AEO cambia un contrato de SE, se creara un ADR en `DOCS/adr/`.

## 13. Que cambiaria esta decision

- Necesidad de `se trace` o gates automaticos sobre registros de AEO.
- Aparicion de requisitos de auditoria que exijan schema por registro.
- Cambio de ubicacion o de fuente de verdad por decision del propietario.
- Aparicion de una capacidad nativa de iniciativas en SYSTEM-ENGINEERING.

En cualquiera de esos casos se creara un ADR nuevo que superseda o complemente este, sin reescribir el historial.
