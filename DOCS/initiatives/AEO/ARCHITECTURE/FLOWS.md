# FLOWS — Flujos de datos y secuencias de ejecución (D1)

| Campo | Valor |
|---|---|
| Estado | **DESIGN-ONLY** — propuesta de diseño, no implementada |
| Fase | D1 — diseno objetivo |
| Ultima actualizacion | 2026-12-10 |
| Clasificacion | DESIGN-ONLY |

## 1. Proposito

Definir los flujos de datos y secuencias de ejecución de extremo a extremo para el recorrido P0 de AEO, desde la recepción de una tarea hasta el cierre de sesión.

## 2. Flujo principal (recorrido P0)

```
[Usuario] --> [C1: Intención] --> [C2: Clasificación] --> [C2: Descomposición]
     |                                      |
     |                                      v
     |                              [C3: Selección agente]
     |                                      |
     |                                      v
     |                              [C4: Ejecución delegada]
     |                                      |
     |                                      v
     |                              [C5: Verificación]
     |                                      |
     |                                      v
     |                              [C7: Observación]
     |                                      |
     |                                      v
     |                              [C8: Aprendizaje]
     |                                      |
     |                                      v
     |                              [C4: Cierre de sesión]
     |                                      |
     v                                      |
[Fin: informe verificable] <---------------+
```

## 3. Secuencias detalladas por etapa

### 3.1. Recepción y comprensión (C1)

| Paso | Actor | Acción | Entrada | Salida |
|---|---|---|---|---|
| 1.1 | Usuario | Presenta tarea | Texto natural | Tarea cruda |
| 1.2 | C1 | Comprende intención y contexto | Tarea cruda | Intención estructurada |
| 1.3 | C1 | Detecta información faltante | Intención estructurada | Preguntas abiertas (si las hay) |

### 3.2. Clasificación y planificación (C2)

| Paso | Actor | Acción | Entrada | Salida |
|---|---|---|---|---|
| 2.1 | C2 | Clasifica complejidad y riesgo | Intención estructurada | Nivel de complejidad, riesgo, ceremonia |
| 2.2 | C2 | Descompone en tareas | Intención estructurada, clasificación | Árbol de tareas, dependencias |
| 2.3 | C2 | Selecciona workflow y ceremonia | Complejidad, riesgo | Workflow, nivel de ceremonia |

### 3.3. Selección y delegación (C3)

| Paso | Actor | Acción | Entrada | Salida |
|---|---|---|---|---|
| 3.1 | C3 | Selecciona agente adecuado | Tarea, perfiles de capacidades | Agente candidato |
| 3.2 | C3 | Prepara contexto mínimo | Tarea, contexto relevante | Paquete de delegación |
| 3.3 | C3 | Delega al agente | Paquete de delegación | Tarea asignada |

### 3.4. Ejecución y control (C4)

| Paso | Actor | Acción | Entrada | Salida |
|---|---|---|---|---|
| 4.1 | C4 | Ejecuta tarea delegada | Paquete de delegación | Resultado de ejecución |
| 4.2 | C4 | Monitorea estado y detecta bloqueos | Ejecución | Estados actualizados, bloqueos |
| 4.3 | C4 | Gestiona reintentos si falla | Fallo detectado | Resultado del reintento |

### 3.5. Verificación y calidad (C5)

| Paso | Actor | Acción | Entrada | Salida |
|---|---|---|---|---|
| 5.1 | C5 | Ejecuta pruebas escalonadas | Resultado de ejecución | Resultados de pruebas |
| 5.2 | C5 | Revisión independiente | Resultado de ejecución | Informe de revisión |
| 5.3 | C5 | Verifica criterios de aceptación | Resultado, criterios | Verificado / No verificado |

### 3.6. Observación y aprendizaje (C7, C8)

| Paso | Actor | Acción | Entrada | Salida |
|---|---|---|---|---|
| 6.1 | C7 | Registra trazas y métricas | Ejecución | Traza estructurada, métricas |
| 6.2 | C8 | Detecta patrones y propone mejoras | Historial de ejecuciones | Propuesta de cambio |
| 6.3 | C8 | Registra decisión de aprendizaje | Propuesta evaluada | Registro versionado |

### 3.7. Cierre de sesión (C4)

| Paso | Actor | Acción | Entrada | Salida |
|---|---|---|---|---|
| 7.1 | C4 | Cierra sesión y conserva continuidad | Resultado final | Informe verificable, paquete de continuidad |

## 4. Puntos de decisión

| Punto | Decisión | Quién decide | Criterio |
|---|---|---|---|
| DP-1 | ¿Hay información faltante? | C1 / Usuario | Si faltan datos críticos, pedir aclaración |
| DP-2 | ¿Nivel de ceremonia? | C2 | Complejidad y riesgo de la tarea |
| DP-3 | ¿Qué agente usar? | C3 | Perfil de capacidades, calidad, confiabilidad |
| DP-4 | ¿Resultado aceptable? | C5 / Revisor independiente | Criterios de aceptación cumplidos |
| DP-5 | ¿Bloqueo detectado? | C4 / Usuario | Si hay bloqueo, escalar o pausar |
| DP-6 | ¿Cerrar sesión? | C4 | Todas las tareas completadas o bloqueadas |

## 5. Reglas de flujo

- **R-1:** Un agente no aprueba su propio trabajo; la revisión es realizada por un agente distinto (C5).
- **R-2:** Si hay un bloqueo no resoluble automáticamente, se pausa y se solicita decisión humana (C4 → Usuario).
- **R-3:** Las tareas concurrentes se secuencializan cuando hay dependencias o conflictos de recursos (C4).
- **R-4:** Si un agente falla, se usa fallback (agente alternativo o reintento) antes de escalar (C4).
- **R-5:** Cierre de sesión solo cuando todas las tareas estén completadas o tengan bloqueo documentado (C4).
