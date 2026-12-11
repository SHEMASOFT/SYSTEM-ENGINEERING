# TEST-STRATEGY — Estrategia de pruebas y trazabilidad (D1)

| Campo | Valor |
|---|---|
| ID | TEST-STRATEGY-P0 |
| Título | Estrategia de pruebas y trazabilidad para P0 |
| Estado | Proposed (D1) |
| Fecha | 2026-12-10 |
| Autor | SHEMA-AI Coordinador (rol Tester delegado) |
| Clasificacion | DESIGN-ONLY |
| Depende de | `ARCHITECTURE/SDD-P0.md`, `REGISTERS/BACKLOG-P0.md` |
| Requisitos | `REQ-0013` |

## 1. Proposito

Definir la estrategia de pruebas escalonada y la matriz de trazabilidad para verificar que la primera entrega funcional (P0) de AEO cumple sus criterios de aceptación. La estrategia sigue el principio de escalonamiento: probar primero lo que se acaba de cambiar, luego la integración, y solo luego la suite completa cuando esté justificada.

## 2. Estrategia de pruebas escalonada

### Nivel 1 — Pruebas de lo afectado (unitarias/funcionales puntuales)

| Objetivo | Verificar que un cambio o componente específico funciona correctamente sin afectar el resto del sistema. |
|---|---|
| Cuándo ejecutar | Después de cada cambio o componente nuevo en D1. |
| Qué probar | Componente individual, tarea individual de P0, paso individual del flujo. |
| Cómo ejecutar | Comandos puntuales de SYSTEM-ENGINEERING (`se validate`, comandos específicos), revisión manual de salida. |
| Criterio de PASS | El componente o tarea produce el resultado esperado sin errores. |
| Ejemplo | Ejecutar `se validate --project DOCS/initiatives/AEO` después de modificar `TO_BE.md` o `COMPONENTS.md`. |

### Nivel 2 — Pruebas de integración (regresión limitada)

| Objetivo | Verificar que los componentes integrados funcionan juntos correctamente sin romper lo existente. |
|---|---|
| Cuándo ejecutar | Después de integrar varios componentes de P0, antes de cerrar la sesión. |
| Qué probar | Flujo completo de P0 (recepción → planificación → delegación → ejecución → verificación → cierre), interacción entre componentes C1-C9. |
| Cómo ejecutar | Ejecutar el recorrido P0 con una tarea de prueba completa, verificar cada etapa del flujo. |
| Criterio de PASS | Todo el flujo P0 se completa sin bloqueos no resueltos; el informe final es verificable. |
| Ejemplo | Ejecutar P0-T9 (recorrido P0 de prueba con tarea simple) y verificar P0-T10 (pruebas y revisión). |

### Nivel 3 — Suite completa (solo cuando esté justificada)

| Objetivo | Verificar que todo el sistema funciona correctamente después de cambios transversales o cierres de fase. |
|---|---|
| Cuándo ejecutar | Solo cuando se realicen cambios transversales o se cierre una fase (D1 → D2). No ejecutar en cada cambio menor. |
| Qué probar | Todo el sistema AEO, todas las capacidades C1-C9, integración con SYSTEM-ENGINEERING. |
| Cómo ejecutar | Ejecutar todas las pruebas de SYSTEM-ENGINEERING y de AEO, revisar integración completa. |
| Criterio de PASS | Todas las pruebas pasan, no hay regresiones, integración verificada. |
| Ejemplo | Antes de pasar de D1 a D2, ejecutar suite completa de validación y pruebas. |

## 6. Matriz de trazabilidad P0

| Requisito | Tarea de implementación | Tarea de verificación | Decisión (ADR) | Evidencia | Estado |
|---|---|---|---|---|---|
| `REQ-0011` Arquitectura objetivo | `AEO-TASK-0011` (TO_BE) | `AEO-TASK-0019` (ADR-1002) | `ADR-1002` | `ARCHITECTURE/TO_BE.md` | Proposed |
| `REQ-0012` Primer recorrido P0 | `AEO-TASK-0020` (SDD-P0), `AEO-TASK-0021` (backlog) | `AEO-TASK-0022` (pruebas) | `ADR-1005` | `ARCHITECTURE/SDD-P0.md`, `REGISTERS/BACKLOG-P0.md` | Proposed |
| `REQ-0013` Estrategia de pruebas | `AEO-TASK-0022` | `AEO-TASK-0022` | `ADR-1002` | `REGISTERS/TEST-STRATEGY.md` | Proposed |
| `GAP-0001` Descubribilidad DOCS/README.md | `AEO-TASK-0008` | `AEO-TASK-0008` | `TASK-0008` | `DOCS/README.md` (excepción documentada) | Proposed |
| `GAP-0003` Markdown-first no validado | `AEO-TASK-0011` | `AEO-TASK-0019` (ADR-1002) | `ADR-1002` | `ARCHITECTURE/TO_BE.md` | Proposed |
| `GAP-0004` Floor de versión | `AEO-TASK-0006` (D0) | `AEO-TASK-0003` (validación) | `ADR-1001` | `PROJECT.json`, `VERSION`, `SYSTEM.json` | Verified (D0) |
| `GAP-0002` Índice `DOCS/adr/README.md` no incluye `ADR-0033` | `AEO-TASK-0019` (ADRs) | `AEO-TASK-0019` (ADR-1002) | `ADR-1002` | `ARCHITECTURE/TO_BE.md`, `DECISIONS/ADR-1002-...md` | Proposed |
| `GAP-0005` Memoria no versionada con limitaciones (17 hallazgos `REPORTED`) | `AEO-TASK-0014` | `AEO-TASK-0022` (pruebas) | `ADR-1003` | `ARCHITECTURE/MEMORY.md`, `REGISTERS/EVIDENCE.md` (`AEO-EVD-0004`) | Proposed |
| `GAP-0006` `--scope` no enruta ni filtra stores | `AEO-TASK-0014` | `AEO-TASK-0022` (pruebas) | `ADR-1003` | `ARCHITECTURE/MEMORY.md` | Proposed |
| `GAP-0007` `--supersedes` aceptado pero no crea relación | `AEO-TASK-0014` | `AEO-TASK-0022` (pruebas) | `ADR-1003` | `ARCHITECTURE/MEMORY.md` | Proposed |
| `GAP-0008` `--related` no crea relación bidireccional | `AEO-TASK-0014` | `AEO-TASK-0022` (pruebas) | `ADR-1003` | `ARCHITECTURE/MEMORY.md` | Proposed |
| `GAP-0009` `update`, `link`, `supersede`, `gc` no emiten eventos de ledger | `AEO-TASK-0014`, `AEO-TASK-0016` | `AEO-TASK-0022` (pruebas) | `ADR-1003` | `ARCHITECTURE/MEMORY.md` | Proposed |
| `GAP-0010` `gc` puede borrar físicamente | `AEO-TASK-0014`, `AEO-TASK-0017` | `AEO-TASK-0022` (pruebas) | `ADR-1003` | `ARCHITECTURE/MEMORY.md`, `ARCHITECTURE/GOVERNANCE.md` | Proposed |
| `GAP-0011` MCP de memoria no resuelve ruta AEO | `AEO-TASK-0014`, `AEO-TASK-0018` | `AEO-TASK-0022` (pruebas) | `ADR-1003`, `ADR-1004` | `ARCHITECTURE/MEMORY.md`, `ARCHITECTURE/INTEGRATION.md` | Proposed |
| `GAP-0012` Comandos de memoria inician store global en lectura | `AEO-TASK-0014` | `AEO-TASK-0022` (pruebas) | `ADR-1003` | `ARCHITECTURE/MEMORY.md` | Proposed |
| `GAP-0013` `memory get` no requiere `--project` | `AEO-TASK-0014` | `AEO-TASK-0022` (pruebas) | `ADR-1003` | `ARCHITECTURE/MEMORY.md` | Proposed |
| `GAP-0014` `query.schema.json` no incluye tipos `session` ni `prompt` | `AEO-TASK-0014` | `AEO-TASK-0022` (pruebas) | `ADR-1003` | `ARCHITECTURE/MEMORY.md`, `SCHEMAS/memory/query.schema.json` | Proposed |
| `GAP-0015` `result.schema.json` diferencias respecto a salidas del engine | `AEO-TASK-0014`, `AEO-TASK-0022` | `AEO-TASK-0022` (pruebas) | `ADR-1003` | `ARCHITECTURE/MEMORY.md`, `SCHEMAS/memory/result.schema.json` | Proposed |
| `GAP-0016` Builders de auditoría pueden carecer de integración | `AEO-TASK-0016`, `AEO-TASK-0019` | `AEO-TASK-0022` (pruebas) | `ADR-1002`, `ADR-1003` | `ARCHITECTURE/OBSERVABILITY.md`, `SCHEMAS/memory/audit.v1.schema.json` | Proposed |
| `GAP-0017` `memory_search`/`memory_save` de MCP con limitaciones | `AEO-TASK-0014` | `AEO-TASK-0022` (pruebas) | `ADR-1003` | `ARCHITECTURE/MEMORY.md` | Proposed |
| `GAP-0018` Conflictos de `memory add` pueden producir errores | `AEO-TASK-0014` | `AEO-TASK-0022` (pruebas) | `ADR-1003` | `ARCHITECTURE/MEMORY.md` | Proposed |
| `GAP-0019` Test de lock puede referirse a ruta antigua | `AEO-TASK-0022` | `AEO-TASK-0022` (pruebas) | `ADR-1003` | `TESTS/test_memory_locking.py` | Proposed |
| `GAP-0020` `ttl_days` no completamente expuesto | `AEO-TASK-0014` | `AEO-TASK-0022` (pruebas) | `ADR-1003` | `ARCHITECTURE/MEMORY.md` | Proposed |
| `GAP-0021` Los tags pueden actualizarse por `topic_key` | `AEO-TASK-0014` | `AEO-TASK-0022` (pruebas) | `ADR-1003` | `ARCHITECTURE/MEMORY.md` | Proposed |

## 7. Reglas de pruebas

| Regla | Descripción |
|---|---|
| T-1: Escalonamiento | Probar primero lo afectado, luego integración, luego suite completa solo cuando justificada. |
| T-2: No suites completas por defecto | No ejecutar suites completas en cada cambio menor; reservar para cambios transversales o cierres de fase. |
| T-3: Evidencia requerida | Cada prueba debe registrar comando, resultado, duración y evidencia enlazada. |
| T-4: No declarar PASS sin evidencia | Un informe sin evidencia no puede declarar éxito. |
| T-5: Revisión independiente | Un agente distinto del ejecutor revisa los resultados de pruebas. |
| T-6: Bloqueos documentados | Cualquier prueba que falle debe documentarse como BLOCKED con causa y ruta de resolución. |

## 8. Evidencia de pruebas

| Tipo de evidencia | Dónde se registra | Clasificacion |
|---|---|---|
| Resultado de `se validate` | `REGISTERS/EVIDENCE.md` (nueva entrada EVD) | VERIFIED |
| Resultado de prueba P0-T9 | `SESSIONS/AEO-SES-D1-0001.md` o `REGISTERS/EVIDENCE.md` | VERIFIED / REPORTED |
| Resultado de revisión C5 | `SESSIONS/` o `REGISTERS/EVIDENCE.md` | VERIFIED / REPORTED |
| Informe final P0 | `SESSIONS/` o `REGISTERS/EVIDENCE.md` | VERIFIED |

## 9. Relación con otros documentos

| Documento | Relación |
|---|---|
| `ARCHITECTURE/SDD-P0.md` | Define qué probar en P0 |
| `REGISTERS/BACKLOG-P0.md` | Define qué tareas incluyen pruebas (P0-T9 a P0-T12) |
| `ARCHITECTURE/OBSERVABILITY.md` | Define métricas que las pruebas deben medir |
| `ARCHITECTURE/GOVERNANCE.md` | Define quién aprueba resultados de pruebas |
| `REGISTERS/TRACEABILITY.md` | Matriz de trazabilidad completa (requisito → tarea → decisión → evidencia) |
