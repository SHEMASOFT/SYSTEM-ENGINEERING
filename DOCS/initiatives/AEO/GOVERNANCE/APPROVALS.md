# APPROVALS — Roles, autorizaciones y separacion de poderes

| Campo | Valor |
|---|---|
| Alcance | AEO PRE-D0 |
| Ultima actualizacion | 2026-12-10 |

## 1. Roles

| Rol | Responsabilidad |
|---|---|
| Propietario (`SHEMASOFT`) | Aprueba charter, alcance, fases, implementacion, publicacion y cierre |
| Coordinador (`SHEMA-AI`) | Orquesta, mantiene estado y trazabilidad, aplica puertas; no auto-aprueba |
| Analyst | Requisitos, supuestos, riesgos y evidencia de analisis |
| Architect | Arquitectura, alternativas y ADRs |
| Planner | Descomposicion y dependencias |
| Implementer | Ejecuta tareas autorizadas; no aprueba su trabajo |
| Tester | Verifica y produce evidencia |
| Reviewer | Revision independiente |
| Security | Riesgo y evidencia de seguridad |
| Documentation | Documentacion y notas de release |
| DevOps | Despliegue y operacion autorizados |
| Memoria auxiliar | Recuperacion; no autoridad |

## 2. Matriz de autorizacion

| Accion | Propietario | Coordinador | Agentes |
|---|---|---|---|
| Aprobar charter / alcance / fase | Si | No | No |
| Crear o editar documentos dentro del alcance aprobado | Si | Si | Si (delegado) |
| Crear requirements/tasks/evidence Markdown | Si | Si | Si (delegado) |
| Aprobar un requisito | Si | No | No |
| Aceptar una decision (ADR) | Si | No | No |
| Implementar codigo | Si | No (delega) | Si (tarea autorizada) |
| Verificar / probar | Si | No (delega) | Si (tester/reviewer) |
| Escribir memoria | Si | Si (si esta autorizado) | No sin permiso |
| Migrar memorias | Si | No | No |
| Cambiar agentes/skills/policies | Si | No | No |
| Cambiar CI | Si | No | No |
| Staging | Si | Si (con autorizacion) | No |
| Commit | Si | Si (con autorizacion) | No |
| Push / PR | Si | Si (con autorizacion) | No |
| Merge | Si | No | No |
| Cerrar fase | Si | Propone | No |
| Cierre documental de PRE-D0 (patch aprobado) | Si | Si (aplicado 2026-12-10) | No |
| Commit de cierre del patch documental | Si | Si (autorizado y ejecutado, 2026-12-10) | No |

## 3. Secuencia de autorizacion

Cada autorizacion es independiente y no implica la siguiente:

1. Investigacion.
2. Diseno.
3. Creacion de documentos.
4. Modificacion de codigo.
5. Modificacion de agentes, skills o policies.
6. Instalacion de herramientas.
7. Migracion de datos o memorias.
8. Cambios de CI.
9. Staging.
10. Commit.
11. Push.
12. PR.
13. Merge.
14. Cierre de fase.

## 4. Reglas duras

- Ningun agente aprueba su propio trabajo.
- Ninguna puerta manual se auto-aprueba.
- No se infiere autorizacion por silencio, por urgencia o por costumbre.
- Un `BLOCKED` siempre lleva causa y ruta de resolucion.
- Un informe sin evidencia no puede declarar `PASS`.
- Una autorizacion de documentacion no autoriza codigo, CI, commit ni publicacion.
- El propietario conserva la aprobacion final de cambios relevantes y publicacion.

## 5. Autorizaciones de PRE-D0

| Accion | Estado |
|---|---|
| Crear worktree y rama | Autorizado (Puerta B) |
| Crear estructura y `PROJECT.json` | Autorizado (Puerta B) |
| Crear ADR-1001 y sesion inicial | Autorizado (Puerta B) |
| Ejecutar `se validate` | Autorizado (Puerta B) |
| Saneamiento documental de PRE-D0 (12 hallazgos no bloqueantes) | Autorizado y utilizado |
| Escribir memoria | **No autorizado** |
| Modificar `DOCS/README.md` | **No autorizado** |
| Crear `DOCS/internal/AEO/` | **No autorizado / no necesario** |
| Modificar codigo, agentes, skills, policies, CI | **No autorizado** |
| Commit | **Autorizada y utilizada** (commit `6677723`, PR #127, merge `b364929`) |
| Push / PR / merge | **Autorizada y utilizada** (commit `6677723`, PR #127, merge `b364929`) |
| Cierre documental de PRE-D0 | **Autorizada y utilizada** (commit de cierre del parche documental, 2026-12-10) |
| Commit de cierre del patch documental | **Autorizado y ejecutado** (este commit) |

## 6. Evidencia de aprobacion

Toda aprobacion relevante debe registrar:

- Quien aprobo.
- Cuando.
- Que alcance exacto.
- Que evidencia la respalda.
- Que queda explicitamente fuera.

En PRE-D0, la aprobacion de Puerta B consta en la conversacion con el propietario y se registra en `ADR-1001` y `SESSIONS/AEO-SES-0001.md`.
