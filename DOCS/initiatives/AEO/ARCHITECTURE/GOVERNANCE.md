# GOVERNANCE — Modelo de permisos, aprobaciones y gobernanza (D1)

| Campo | Valor |
|---|---|
| Estado | **DESIGN-ONLY** — propuesta de diseño, no implementada |
| Fase | D1 — diseno objetivo |
| Ultima actualizacion | 2026-12-10 |
| Clasificacion | DESIGN-ONLY |

## 1. Proposito

Definir permisos, aprobaciones y reglas de gobernanza para AEO, manteniendo separación de responsabilidades, protección de operaciones destructivas y control humano sobre decisiones relevantes.

## 2. Matriz de permisos

| Acción | Propietario | Coordinador | Agentes |
|---|---|---|---|
| Aprobar charter / alcance / fase | Sí | No | No |
| Crear o editar documentos dentro del alcance aprobado | Sí | Sí | Sí (delegado) |
| Crear requirements/tasks/evidence Markdown | Sí | Sí | Sí (delegado) |
| Aprobar un requisito | Sí | No | No |
| Aceptar una decisión (ADR) | Sí | No | No |
| Implementar código | Sí | No (delega) | Sí (tarea autorizada) |
| Verificar / probar | Sí | No (delega) | Sí (tester/reviewer) |
| Escribir memoria | Sí | Sí (si autorizado) | No sin permiso |
| Migrar memorias | Sí | No | No |
| Cambiar agentes/skills/policies | Sí | No | No |
| Cambiar CI | Sí | No | No |
| Staging | Sí | Sí (con autorización) | No |
| Commit | Sí | Sí (con autorización) | No |
| Push / PR | Sí | Sí (con autorización) | No |
| Merge | Sí | No | No |
| Cerrar fase | Sí | Propone | No |

## 3. Reglas de gobernanza

| Regla | Descripción |
|---|---|
| G-1: Ningún agente aprueba su propio trabajo | Un agente nunca aprueba sus propias decisiones, implementaciones o pruebas. |
| G-2: Ninguna puerta manual se auto-aprueba | Todas las puertas requieren intervención humana explícita. |
| G-3: No se infiere autorización | No se asume permiso por silencio, urgencia o costumbre. |
| G-4: BLOCKED siempre tiene causa y ruta | Cualquier estado bloqueado documenta causa y cómo resolverlo. |
| G-5: Sin evidencia, no hay PASS | Un informe sin evidencia no puede declarar éxito. |
| G-6: Documentación no autoriza código | Una autorización de documentación no autoriza código, CI, commit ni publicación. |
| G-7: Propietario tiene aprobación final | El propietario conserva la aprobación final de cambios relevantes y publicación. |
| G-8: Operaciones destructivas protegidas | Reset, clean, rebase, commits, push, PR, merge requieren autorización expresa. |
| G-9: Separación recomendación-autorización | Un agente puede recomendar, pero no aprobar su propia recomendación. |

## 4. Puertas de fase (G0-G8)

| Puerta | Transición | Estado AEO | Quién aprueba |
|---|---|---|---|
| G0 | DRAFT → DISCOVERY | Pendiente | Propietario |
| G1 | DISCOVERY → PLANNING | No iniciado | Propietario |
| G2 | Requisitos aprobados | No iniciado | Coordinador |
| G3 | Plan aprobado | No iniciado | Coordinador |
| G4 | Implementación completada | No iniciado | Reviewer/Coordinador |
| G5 | Verificación completada | No iniciado | Propietario |
| G6 | Aceptación | No iniciado | Propietario |
| G7 | Release autorizado | No iniciado | Propietario |
| G8 | Operación | No iniciado | Propietario |

## 5. Operaciones protegidas

Las siguientes operaciones requieren autorización expresa del propietario y nunca se ejecutan automáticamente:

- Commit de cambios en documentos o código
- Push a repositorio remoto
- Creación o actualización de PR
- Merge a ramas principales
- Cambio de CI o políticas
- Escritura de memoria auxiliar
- Cambio de agentes, skills o políticas
- Cierre de fase

## 6. Relación con APPROVALS.md

Este modelo extiende `GOVERNANCE/APPROVALS.md` sin contradecirlo. En caso de conflicto, prevalece `APPROVALS.md` como fuente de verdad de gobernanza de PRE-D0/D1.
