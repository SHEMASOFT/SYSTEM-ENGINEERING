# SDD-P0 — Software Design Document, primera entrega (D1)

| Campo | Valor |
|---|---|
| ID | SDD-P0 |
| Título | Primera entrega funcional AEO: recorrido de extremo a extremo |
| Estado | Proposed (D1) |
| Fecha | 2026-12-10 |
| Autor | SHEMA-AI Coordinador (rol Architect delegado) |
| Clasificacion | DESIGN-ONLY |
| Depende de | ADR-1002, ADR-1003, ADR-1004, ADR-1005 |
| Requisitos | `REQ-0011`, `REQ-0012` |

## 1. Proposito

Especificar la primera entrega funcional (P0) de AEO que complete un recorrido real de extremo a extremo: recibir tarea, comprender intención, clasificar riesgo y complejidad, recuperar contexto, planificar y descomponer, seleccionar agentes, delegar y supervisar ejecución, recoger resultados y evidencias, ejecutar pruebas y revisión independiente, detectar bloqueos y solicitar decisiones humanas, producir informe final verificable, cerrar sesión y conservar continuidad.

El recorrido debe funcionar con capacidades disponibles, sin depender de funcionalidades futuras de P1 o P2.

## 2. Alcance de P0

### Incluido en P0

| Capacidad | Alcance en P0 |
|---|---|
| C1: Comprensión y discovery | Intake de intención, detección de información faltante. No incluye discovery profundo ni análisis de viabilidad extenso. |
| C2: Planificación y descomposición | Clasificación de complejidad y riesgo, descomposición en tareas pequeñas, selección de nivel de ceremonia. No incluye estimación avanzada ni control de alcance complejo. |
| C3: Selección y coordinación de agentes | Selección de agente existente de SYSTEM-ENGINEERING, delegación con contexto mínimo, control de concurrencia básica. No incluye perfiles de capacidades basados en evidencia histórica (ese es P1). |
| C4: Ejecución y control | Ejecución delegada vía OpenCode, monitoreo básico, checkpoints, cierre de sesión. No incluye control de presupuesto/tokens avanzado ni detección de trabajo duplicado sofisticada. |
| C5: Verificación y calidad | Pruebas escalonadas básicas, revisión independiente por agente distinto, verificación de criterios de aceptación. No incluye análisis de seguridad profundo. |
| C6: Memoria y contexto | Memoria contextual de sesión (`SESSIONS/`), memoria canónica del proyecto (`DOCS/initiatives/AEO/`), recuperación contextual básica. No incluye Experience Memory avanzada ni deduplicación sofisticada. |
| C7: Observabilidad y evaluación | Trazas básicas de ejecución, métricas básicas (latencia, éxito/fracaso). No incluye evaluación de planes ni perfiles de confiabilidad avanzada. |
| C8: Aprendizaje adaptativo | No incluido en P0 (se inicia en P1). |
| C9: Gobernanza | Matriz de permisos básica, separación recomendación-autorización, protección de operaciones destructivas. No incluye flujos de aprobación complejos. |

### No incluido en P0

- Perfiles de agentes basados en evidencia histórica (P1).
- Evaluación operacional y aprendizaje adaptativo (P1).
- Integración con otros harnesses (P2, requiere adaptadores).
- Optimización de planificación y selección de agentes basada en evidencia (P1).
- Recuperación contextual avanzada con deduplicación sofisticada (P1/P2).
- Technology radar (P1/P2).

## 3. Modelo de componentes para P0

| Componente | Implementación en P0 | Reutiliza de SYSTEM-ENGINEERING |
|---|---|---|
| C1: Intake de intención | `se init`, `se plan` (comandos existentes) | Sí |
| C2: Clasificación y descomposición | `se plan` (comando existente) | Sí |
| C3: Selección de agente | Agentes existentes de OpenCode (Analyst, Implementer, Tester, Reviewer, etc.) | Sí |
| C4: Ejecución delegada | `subagent` nativo de OpenCode | Sí |
| C5: Verificación | `se validate`, pruebas existentes de SYSTEM-ENGINEERING | Sí |
| C6: Memoria de sesión | `SESSIONS/` (documentos Markdown versionados) | Sí |
| C7: Observabilidad básica | Registros en `SESSIONS/`, `REGISTERS/EVIDENCE.md` | Sí |
| C8: Aprendizaje | No incluido en P0 | N/A |
| C9: Gobernanza básica | Matriz de permisos de `GOVERNANCE/APPROVALS.md` | Sí |

## 4. Secuencia de ejecución P0

```
[Usuario presenta tarea]
     |
[C1: Comprende intención] --> [C2: Clasifica y descompone]
     |                                      |
     |                                      v
     |                              [C3: Selecciona agente]
     |                                      |
     |                                      v
     |                              [C4: Delega y ejecuta]
     |                                      |
     |                                      v
     |                              [C5: Verifica y revisa]
     |                                      |
     |                                      v
     |                              [C7: Observa y registra]
     |                                      |
     |                                      v
     |                              [C4: Cierra sesión]
     |                                      |
     v                                      |
[Informe verificable final] <--------------+
```

## 5. Entradas y salidas de P0

### Entradas
- Tarea del usuario (texto natural).
- Contexto del proyecto (documentos en `DOCS/initiatives/AEO/`).
- Agentes disponibles de SYSTEM-ENGINEERING.

### Salidas
- Informe final verificable (documento en `SESSIONS/` o `REGISTERS/EVIDENCE.md`).
- Paquete de continuidad para reanudar si es necesario.
- Evidencia de ejecución (pruebas, revisiones, decisiones).

## 6. Criterios de aceptación de P0

| # | Criterio | Método de verificación |
|---|---|---|
| P0-1 | El usuario puede presentar una tarea y recibir un plan descompuesto | Revisión manual del plan generado |
| P0-2 | El plan se ejecuta mediante delegación a agentes de SYSTEM-ENGINEERING | Evidencia de ejecución en `SESSIONS/` |
| P0-3 | Los resultados se verifican con pruebas y revisión independiente | Evidencia en `REGISTERS/EVIDENCE.md` |
| P0-4 | Se produce un informe final verificable | Documento en `SESSIONS/` o `REGISTERS/EVIDENCE.md` |
| P0-5 | La sesión se cierra y conserva continuidad | Paquete de continuidad en `SESSIONS/` |
| P0-6 | No se modifica código, agentes, skills, policies, CI de SYSTEM-ENGINEERING | `git diff` en directorios excluidos |
| P0-7 | `se validate --project DOCS/initiatives/AEO` pasa | Comando de validación |
| P0-8 | No se escribe memoria auxiliar sin autorización | Ausencia de `MEMORY/`, `.se/` nuevos |

## 7. Riesgos de P0

| Riesgo | Probabilidad | Impacto | Mitigación |
|---|---|---|---|
| P0-R1: Agente seleccionado no tiene la capacidad necesaria | Medium | Medium | Revisión independiente detecta inadecuación |
| P0-R2: Contexto insuficiente para delegación | Medium | Medium | Contexto mínimo definido explícitamente |
| P0-3: Pruebas insuficientes para verificar resultado | Low | Medium | Revisión independiente como respaldo |
| P0-4: Sesión no se cierra correctamente | Low | Low | Checkpoints en `SESSIONS/` |

## 8. Relación con otros documentos

| Documento | Relación |
|---|---|
| `ARCHITECTURE/TO_BE.md` | Arquitectura objetivo general (P0 es subconjunto) |
| `ARCHITECTURE/COMPONENTS.md` | Modelo lógico de componentes (P0 implementa subconjunto) |
| `ARCHITECTURE/FLOWS.md` | Flujos de ejecución (P0 sigue el flujo principal) |
| `ARCHITECTURE/MEMORY.md` | Modelo de memoria (P0 usa sesión y memoria canónica) |
| `ARCHITECTURE/ORCHESTRATION.md` | Orquestación de agentes (P0 usa agentes existentes) |
| `ARCHITECTURE/OBSERVABILITY.md` | Observabilidad (P0 usa trazado básico) |
| `ARCHITECTURE/GOVERNANCE.md` | Gobernanza (P0 usa matriz de permisos básica) |
| `ARCHITECTURE/INTEGRATION.md` | Integración OpenCode (P0 usa OpenCode como harness) |
| `REGISTERS/BACKLOG-P0.md` | Backlog de tareas para implementar P0 |
| `REGISTERS/TEST-STRATEGY.md` | Estrategia de pruebas para verificar P0 |
