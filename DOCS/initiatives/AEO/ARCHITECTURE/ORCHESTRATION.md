# ORCHESTRATION — Modelo de orquestación y selección de agentes (D1)

| Campo | Valor |
|---|---|
| Estado | **DESIGN-ONLY** — propuesta de diseño, no implementada |
| Fase | D1 — diseno objetivo |
| Ultima actualizacion | 2026-12-10 |
| Clasificacion | DESIGN-ONLY |

## 1. Proposito

Definir cómo AEO selecciona, delega y coordina agentes especializados para ejecutar tareas, manteniendo separación de responsabilidades, trazabilidad y control humano.

## 2. Flujo de delegación

```
[C2: Descomposición] --> [C3: Selección agente] --> [C4: Delegación] --> [C4: Ejecución]
                                                              |
                                                              v
                                                       [C4: Monitoreo]
                                                              |
                                                              v
                                                       [C5: Verificación]
                                                              |
                                                              v
                                                       [C4: Cierre]
```

## 3. Reglas de selección de agentes

| Regla | Descripción |
|---|---|
| O-1: No auto-aprobación | Un agente no aprueba su propio trabajo; la revisión es realizada por un agente distinto. |
| O-2: Selección por evidencia | La selección de agente se basa en perfiles de capacidades y calidad histórica, no en preferencia. |
| O-3: Contexto mínimo | Las delegaciones envían solo el contexto necesario para reducir tokens y evitar sobrecarga. |
| O-4: Concurrencia controlada | Las tareas concurrentes se secuencializan cuando hay dependencias o conflictos de recursos. |
| O-5: Fallback y recuperación | Si un agente falla, se usa un agente alternativo o se reintenta con política controlada. |
| O-6: No auto-evaluación | Un agente no evalúa su propio resultado; la revisión es independiente (C5). |

## 4. Perfiles de capacidades (plantilla)

| Capacidad | Agentes candidatos | Criterio de selección | Umbral de calidad |
|---|---|---|---|
| Análisis de requisitos | Analyst, Implementer | Experiencia en requisitos | >= 0.8 (confiabilidad) |
| Diseño de arquitectura | Architect | Experiencia en diseño | >= 0.8 |
| Implementación de código | Implementer | Experiencia en lenguaje/stack | >= 0.7 |
| Pruebas y verificación | Tester, Reviewer | Experiencia en pruebas | >= 0.8 |
| Revisión independiente | Reviewer | Independencia del ejecutor | N/A (siempre distinto) |
| Seguridad | Security | Experiencia en seguridad | >= 0.8 |
| Documentación | Documentation | Experiencia en redacción técnica | >= 0.7 |
| DevOps/despliegue | DevOps | Experiencia en despliegue | >= 0.7 |

**Nota:** Los perfiles se poblan con evidencia de ejecuciones reales (C7). No se asumen capacidades sin evidencia.

## 5. Reglas de orquestación

| Regla | Descripción |
|---|---|
| O-7: Tareas pequeñas | Las tareas se descomponen en unidades pequeñas y verificables (C2). |
| O-8: Dependencias respetadas | Las tareas con dependencias no se ejecutan en paralelo (C4). |
| O-9: Bloqueos visibles | Cualquier bloqueo se registra con causa y ruta de resolución (WORKFLOW.md). |
| O-10: Checkpoints | Los puntos de control se registran en `SESSIONS/` para permitir reanudar (C4, C6). |
| O-11: Informe final | Cada sesión produce un informe verificable de resultados (C4, C7). |

## 6. Integración con agentes existentes

AEO no crea nuevos agentes en D1. Reutiliza los agentes existentes de SYSTEM-ENGINEERING:

- **Analyst:** Requisitos, supuestos, riesgos, evidencia de análisis (C1, C2)
- **Architect:** Arquitectura, alternativas, ADRs (C1, C2, C8)
- **Implementer:** Ejecuta tareas autorizadas; no aprueba su trabajo (C4)
- **Tester:** Verifica y produce evidencia (C5)
- **Reviewer:** Revisión independiente (C5)
- **Security:** Riesgo y evidencia de seguridad (C5)
- **Documentation:** Documentación y notas de release (C1, C4)
- **DevOps:** Despliegue y operación autorizados (C4)
- **Planner:** Descomposición y dependencias (C2)
- **Explorer:** Descubrimiento rápido de contexto (C1)
- **General:** Investigación y ejecución multi-paso (C4)
- **Visual:** Entregables visuales y de diseño (C4)

Cada agente se delega con `subagent` usando `agent`, `description`, `prompt` (contexto mínimo) y `background` opcional.
