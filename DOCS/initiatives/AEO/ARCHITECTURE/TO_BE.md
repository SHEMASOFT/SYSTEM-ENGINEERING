# TO_BE — Arquitectura objetivo AEO

| Campo | Valor |
|---|---|
| Estado | **In Progress** — diseño objetivo en curso (D1) |
| Fase responsable | D1 — diseño objetivo |
| Dependencias | D0 aprobado (`AS_IS.md`, `GAPS.md`), requisitos y brechas verificados |
| Ultima actualizacion | 2026-12-10 |
| Clasificacion | DESIGN-ONLY (propuesta de arquitectura, no implementada) |

## 1. Proposito

Definir la arquitectura objetivo de AEO a partir del diagnostico AS-IS (`AS_IS.md`), los requisitos aprobados (`REQUIREMENTS.md`) y las brechas verificadas (`GAPS.md`). AEO debe convertirse en un Engineering Control Plane: un coordinador experto del ciclo de vida completo del desarrollo de software, capaz de planificar, orquestar agentes especializados, evaluar resultados, conservar aprendizaje y mentorear técnicamente, sin perder trazabilidad ni control humano.

## 2. Principios arquitectónicos

1. **Independencia de proveedor y modelo:** AEO no depende de un único proveedor de IA ni de un único harness. OpenCode es el harness inicial; otros (Claude Code, Codex, DeepSeek Harness, Pi, Hermes) se integran mediante adaptadores gobernados (`ADAPTERS/`).
2. **Reutilización primero:** cada componente nuevo debe justificar qué problema resuelve y por qué no puede resolverse reutilizando mecanismos existentes de SYSTEM-ENGINEERING (agentes, skills, schemas, comandos, gates, lifecycle, políticas).
3. **Markdown-first sin duplicación:** solo `PROJECT.json` es JSON en AEO. Las colecciones JSON (`requirements/`, `tasks/`, `evidence/`, `decisions/`) no se crean salvo que un ADR futuro defina la promoción con auditoría de schemas.
4. **Separación de responsabilidades:** datos, políticas, orquestación, ejecución y observabilidad son capas distintas con interfaces estables.
5. **Gobernanza humana:** ninguna decisión relevante se auto-aprueba; el propietario conserva la aprobación final de cambios relevantes y publicación.
6. **Memoria subordinada:** la memoria es recuperación, nunca fuente de verdad. No se escriben memorias sin autorización y confirmación con `query`/`get`.
7. **Ceremonia proporcional:** el nivel de ceremonia depende del tipo, escala, riesgo y criticidad del trabajo (reglas de `ceremony.json`).
8. **Fall-closed:** sin evidencia no hay PASS; si la persistencia falla, se reporta `BLOCKED`.

## 3. Áreas de arquitectura (desde `TO_BE.md` original, ahora especificadas)

| Área | Descripción | Capacidad relacionada | Estado en D1 |
|---|---|---|---|
| Memoria contextual de sesión | Checkpoints y recuperación de contexto por sesión | C6 (Memoria y contexto) | Especificada |
| Memoria de ingeniería | Registro versionado de decisiones, diseños, evidencias del proyecto | C6 (Memoria y contexto) | Especificada |
| Memoria de experiencia | Delegaciones, agentes, decisiones, resultados, errores, retrabajo, recursos | C6 (Memoria y contexto) + C8 (Aprendizaje adaptativo) | Especificada |
| Recuperación contextual y trazabilidad | Búsqueda, relevancia, deduplicación, retención de memoria | C6 (Memoria y contexto) | Especificada |
| Evaluación y observabilidad del trabajo de agentes | Trazas, resultados, calidad, confiabilidad, retrabajo | C7 (Observabilidad y evaluación) | Especificada |
| Perfiles de capacidad de agentes | Calidad y confiabilidad respaldadas por evidencia, selección de modelos | C3 (Selección y coordinación) | Especificada |
| Planificación adaptativa | Clasificación de complejidad, descomposición, estimación, control de alcance | C2 (Planificación y descomposición) | Especificada |
| Mentoría técnica | Explicaciones, trade-offs registrados, mejor criterio del propietario | C8 (Aprendizaje adaptativo) | Especificada |
| Technology radar | Evaluación de tecnologías por adecuación y evidencia | C8 (Aprendizaje adaptativo) | Especificada |
| Adaptadores de harness y proveedores | OpenCode inicial; extensible a otros harnesses | C4 (Ejecución y control) | Especificada |
| Gobernanza y aprobación humana | Permisos, límites, separaciones, auditoría | C9 (Gobernanza) | Especificada |

## 4. Modelo lógico de componentes y responsabilidades

### C1 — Comprensión y discovery
| Componente | Responsabilidad | Entrada | Salida |
|---|---|---|---|
| Intake de intención | Comprender intención y contexto del usuario | Mensaje del usuario | Intención estructurada, contexto inicial |
| Discovery e investigación | Investigación y análisis de viabilidad | Intención, contexto | Hallazgos, opciones, viabilidad |
| Análisis de requisitos | Requisitos funcionales y no funcionales | Hallazgos | Requisitos con criterios de aceptación |
| Análisis de supuestos y riesgos | Supuestos, restricciones, dependencias, riesgos | Requisitos | Registro de supuestos, restricciones, dependencias, riesgos |
| Detección de información faltante | Identificar gaps de información | Requisitos, contexto | Lista de preguntas abiertas, información faltante |

### C2 — Planificación y descomposición
| Componente | Responsabilidad | Entrada | Salida |
|---|---|---|---|
| Clasificación de complejidad y riesgo | Clasificar tarea por complejidad y riesgo | Requisitos | Nivel de complejidad, nivel de riesgo, nivel de ceremonia |
| Descomposición de tareas | Descomponer en tareas pequeñas y verificables | Requisitos, clasificación | Árbol de tareas, dependencias |
| Análisis de dependencias | Identificar dependencias, paralelismo, orden | Tareas | Grafo de dependencias, ruta crítica |
| Selección de workflow y ceremonia | Seleccionar nivel de ceremonia según reglas | Complejidad, riesgo | Workflow, nivel de ceremonia |
| Estimación y control de alcance | Estimar esfuerzo, controlar alcance | Tareas, dependencias | Estimación, alcance aprobado |

### C3 — Selección y coordinación de agentes
| Componente | Responsabilidad | Entrada | Salida |
|---|---|---|---|
| Perfiles de capacidades | Catálogo de capacidades de agentes | Registros de agentes | Perfil de capacidades |
| Compatibilidad tarea-agente | Emparejar tarea con agente adecuado | Tarea, perfiles | Agente(s) candidato(s) |
| Calidad y confiabilidad | Evaluar calidad y confiabilidad por evidencia | Historial de ejecuciones | Puntuación de calidad, confiabilidad |
| Selección de modelos y proveedores | Elegir modelo/proveedor por tarea | Requisitos, restricciones | Modelo, proveedor, configuración |
| Delegación con contexto mínimo | Enviar contexto suficiente al agente | Tarea, contexto relevante | Paquete de delegación |
| Control de concurrencia | Gestionar ejecución concurrente sin conflictos | Tareas concurrentes | Plan de ejecución secuencializada/paralela |
| Fallback y recuperación | Manejar fallos de agente | Fallo detectado | Agente alternativo, reintento, escalación |

### C4 — Ejecución y control
| Componente | Responsabilidad | Entrada | Salida |
|---|---|---|---|
| Coordinación del trabajo | Orquestar ejecución delegada | Plan de ejecución | Estados de tareas en tiempo real |
| Seguimiento de estados y bloqueos | Monitorear progreso, detectar bloqueos | Ejecución | Estados actualizados, bloqueos reportados |
| Checkpoints y handoffs | Puntos de control y transferencia de trabajo | Transiciones de fase | Checkpoint registrado, handoff documentado |
| Reintentos controlados | Reintentar operaciones fallidas | Fallo, política de reintento | Resultado del reintento |
| Detección de trabajo duplicado | Evitar duplicación de esfuerzo | Tareas en curso | Alertas de duplicación |
| Control de presupuesto, tokens, tiempo | Monitorear consumo de recursos | Ejecución | Métricas de consumo, alertas de presupuesto |
| Integración con harness existente | Conectar con OpenCode (harness inicial) | Tarea delegada | Resultado de ejecución del harness |

### C5 — Verificación y calidad
| Componente | Responsabilidad | Entrada | Salida |
|---|---|---|---|
| Pruebas escalonadas | Ejecutar pruebas por nivel (afectadas → integración → suite) | Código, cambios | Resultados de pruebas |
| Revisión independiente | Revisar trabajo por agente distinto del ejecutor | Resultado de ejecución | Informe de revisión, aprobado/rechazado |
| Seguridad y análisis de impacto | Evaluar riesgos de seguridad y impacto | Cambios, arquitectura | Informe de seguridad, mitigaciones |
| Verificación de criterios de aceptación | Confirmar que se cumplen los criterios | Resultado, criterios | Verificado / No verificado |
| Evidencias y recibos de ejecución | Registrar prueba de ejecución | Ejecución | EVID-#### con evidencia |
| Detección de resultados incompletos | Identificar resultados no reproducibles o incompletos | Resultado de ejecución | Marcado BLOCKED o REPORTED |

### C6 — Memoria y contexto
| Componente | Responsabilidad | Entrada | Salida |
|---|---|---|---|
| Memoria contextual de sesión | Checkpoints y recuperación de contexto por sesión | Sesión, checkpoints | Contexto recuperable para reanudar |
| Memoria canónica del proyecto | Registro versionado de decisiones, diseños, evidencias | Decisiones, diseños, evidencias | Archivo versionado en Git |
| Experience Memory | Delegaciones, agentes, decisiones, resultados, errores, retrabajo | Ejecuciones, decisiones | Registro de experiencia para aprendizaje |
| Recuperación contextual mínima | Buscar y retornar contexto relevante sin sobrecargar | Consulta, contexto actual | Contexto mínimo suficiente |
| Relevancia y actualización | Mantener memoria relevante y actualizada | Nuevas ejecuciones | Memoria actualizada, desfasada archivada |
| Deduplicación y retención | Evitar duplicados, definir política de retención | Memoria existente | Memoria deduplicada, política de retención |
| Trazabilidad de memoria | Vincular memoria a decisiones, tareas, evidencias | Memoria, registros | Enlaces trazables |

### C7 — Observabilidad y evaluación
| Componente | Responsabilidad | Entrada | Salida |
|---|---|---|---|
| Trazas de ejecución | Registrar trazas de cada paso de ejecución | Ejecución de agentes | Traza estructurada |
| Resultados por tarea y agente | Agregar resultados por tarea y agente | Ejecuciones | Tablero de resultados |
| Calidad y confiabilidad | Medir calidad y confiabilidad de agentes | Resultados históricos | Puntuaciones de calidad, confiabilidad |
| Retrabajo | Detectar y medir retrabajo | Ejecuciones repetidas | Métricas de retrabajo |
| Latencia, tokens y costos | Medir consumo de recursos | Ejecución | Métricas de latencia, tokens, costo |
| Evaluación de planes y delegaciones | Comparar plan vs. ejecución real | Plan, resultados | Desviaciones, lecciones |
| Comparación antes/después | Medir mejoras tras cambios | Métricas antes, métricas después | Informe de mejora o degradación |

### C8 — Aprendizaje adaptativo
| Componente | Responsabilidad | Entrada | Salida |
|---|---|---|---|
| Detección de patrones | Identificar patrones recurrentes en ejecuciones | Historial de ejecuciones | Patrones detectados |
| Propuesta de mejoras | Proponer cambios en prompts, skills, perfiles, políticas | Patrones, evaluaciones | Propuesta de cambio con rationale |
| Evaluación de candidatos | Evaluar candidatos antes de adoptarlos | Propuesta, criterios | Aceptado / Rechazado / Pendiente |
| Historial y evidencia | Mantener historial de cambios adoptados | Cambios aceptados | Registro versionado de cambios |
| Aprobación y reversibilidad | Requirer aprobación humana, permitir reversión | Cambio aprobado | Cambio aplicado o revertido |
| Mentoría técnica | Proveer explicaciones y trade-offs al propietario | Decisiones, arquitectura | Informe de mentoría, criterios de decisión |

### C9 — Gobernanza
| Componente | Responsabilidad | Entrada | Salida |
|---|---|---|---|
| Permisos y límites | Definir qué puede hacer cada agente | Rol, tarea | Matriz de permisos |
| Aprobaciones humanas | Gestionar solicitudes de aprobación | Solicitud de aprobación | Aprobado / Rechazado / Pendiente |
| Separación recomendación-autorización | Evitar que un agente apruebe su propio trabajo | Recomendación | Decisión separada (humano) |
| Protección de operaciones destructivas | Bloquear reset, clean, rebase, commits sin autorización | Intención de operación | Permitido / Bloqueado |
| Control de Git, publicación y releases | Gestionar commits, push, PR, merge | Solicitud de publicación | Autorizado / No autorizado |
| Auditoría y trazabilidad de decisiones | Registrar quién, cuándo, qué, por qué | Decisión tomada | Registro de decisión con evidencia |

## 5. Modelo de contexto y memoria (C6)

### Capas de memoria

| Capa | Propósito | Almacenamiento | Persistencia | Autorización requerida |
|---|---|---|---|---|
| Memoria contextual de sesión | Checkpoints y recuperación rápida por sesión | `SESSIONS/`, checkpoints | Versionado en Git | No (documento versionado) |
| Memoria canónica del proyecto | Decisiones, diseños, evidencias del proyecto | `DOCS/initiatives/AEO/` | Versionado en Git | No (documento versionado) |
| Experience Memory | Delegaciones, resultados, errores, retrabajo | `REGISTERS/`, `SESSIONS/`, `DECISIONS/` | Versionado en Git | No (documento versionado) |
| Memoria auxiliar (`se memory`) | Recuperación rápida, punteros | Store global `PRJ-GLOBAL` | No versionado | Sí (escritura prohibida sin autorización) |

### Reglas de memoria

- La memoria persistente solo puede usarse como recuperación y referencia; nunca como fuente de verdad ni archivo histórico (`REQ-0004`).
- No se escriben memorias sin autorización y confirmación con `query`/`get`.
- No se usan `--scope`, `--supersedes`, `--related` ni `gc` sin autorización.
- Los almacenes paralelos no se crean sin necesidad demostrada.
- `MEMORY/`, `PROJECTS/*` y `.se/` están gitignored; no son fuente de verdad.

## 6. Modelo de orquestación y selección de agentes (C3, C4)

### Flujo de delegación

1. **Recepción:** C1 recibe la tarea del usuario y produce intención estructurada.
2. **Clasificación:** C2 clasifica complejidad y riesgo, determina nivel de ceremonia.
3. **Descomposición:** C2 descompone en tareas pequeñas y verificables con dependencias.
4. **Selección:** C3 empareja cada tarea con el agente adecuado usando perfiles de capacidades.
5. **Delegación:** C3 envía contexto mínimo suficiente al agente seleccionado.
6. **Ejecución:** C4 coordina la ejecución, monitorea estados y detecta bloqueos.
7. **Verificación:** C5 ejecuta pruebas y revisión independiente según nivel de ceremonia.
8. **Observación:** C7 registra trazas, resultados y métricas.
9. **Aprendizaje:** C8 detecta patrones y propone mejoras.
10. **Cierre:** C4 cierra la sesión y conserva continuidad.

### Reglas de selección de agentes

- Un agente no aprueba su propio trabajo.
- La revisión independiente es realizada por un agente distinto del ejecutor.
- La selección de modelo y proveedor se basa en evidencia de calidad y confiabilidad, no en popularidad.
- Las delegaciones usan contexto mínimo suficiente para reducir tokens.

## 7. Modelo de observabilidad, evaluación y aprendizaje (C7, C8)

### Métricas de observabilidad

| Métrica | Descripción | Umbral de alerta |
|---|---|---|
| Latencia de ejecución | Tiempo desde inicio hasta final de tarea | Según nivel de ceremonia |
| Consumo de tokens | Tokens usados por ejecución | Según presupuesto asignado |
| Costo de ejecución | Costo estimado por ejecución | Según presupuesto asignado |
| Calidad de resultado | Puntuación de calidad por revisión independiente | Umbral definido por tarea |
| Confiabilidad de agente | Tasa de éxito histórica del agente | Umbral definido por rol |
| Retrabajo | Número de repeticiones de tarea | Umbral definido por fase |
| Desviación plan-ejecución | Diferencia entre plan estimado y real | Umbral definido por fase |

### Ciclo de aprendizaje adaptativo

1. **Detectar:** C7 identifica patrones y desviaciones en ejecuciones.
2. **Proponer:** C8 propone cambios en prompts, skills, perfiles y políticas.
3. **Evaluar:** C8 evalúa candidatos antes de adoptarlos (pruebas, simulaciones).
4. **Aprobar:** El propietario aprueba o rechaza el cambio.
5. **Registrar:** El cambio adoptado se registra con historial, evidencia, aprobación y reversibilidad.
6. **No modificar autónomamente:** C8 nunca modifica contratos, permisos o políticas críticas sin aprobación humana.

## 8. Modelo de permisos, aprobaciones y gobernanza (C9)

### Matriz de permisos (resumida)

| Acción | Propietario | Coordinador | Agentes |
|---|---|---|---|
| Aprobar charter/alcance/fase | Sí | No | No |
| Crear o editar documentos | Sí | Sí | Sí (delegado) |
| Aprobar requisito | Sí | No | No |
| Aceptar decisión (ADR) | Sí | No | No |
| Implementar código | Sí | No (delega) | Sí (tarea autorizada) |
| Verificar/probar | Sí | No (delega) | Sí (tester/reviewer) |
| Escribir memoria | Sí | Sí (si autorizado) | No sin permiso |
| Cambiar agentes/skills/policies | Sí | No | No |
| Cambiar CI | Sí | No | No |
| Staging | Sí | Sí (con autorización) | No |
| Commit | Sí | Sí (con autorización) | No |
| Push / PR | Sí | Sí (con autorización) | No |
| Merge | Sí | No | No |
| Cerrar fase | Sí | Propone | No |

### Reglas de gobernanza

- Ningún agente aprueba su propio trabajo.
- Ninguna puerta manual se auto-aprueba.
- No se infiere autorización por silencio, urgencia o costumbre.
- Un `BLOCKED` siempre lleva causa y ruta de resolución.
- Un informe sin evidencia no puede declarar `PASS`.
- Una autorización de documentación no autoriza código, CI, commit ni publicación.
- El propietario conserva la aprobación final de cambios relevantes y publicación.

## 9. Estrategia de integración con OpenCode

### Integración inicial (P0)

AEO se integra con OpenCode como harness inicial mediante:

- **Agentes de OpenCode:** Analyst, Architect, Implementer, Tester, Reviewer, Security, Documentation, DevOps, Planner, Explorer, General, Visual.
- **Subagentes nativos:** Delegación con `agent`, `description`, `prompt`, `background` opcional.
- **Contexto mínimo:** Solo las claves que el subagente declara necesitar.
- **Tareas independientes:** Delegadas con `background: true` para concurrencia.
- **No polling:** Los resultados se entregan automáticamente; no se consulta estado activamente.

### Extensibilidad a otros harnesses

AEO define adaptadores gobernados para integrar otros harnesses (Claude Code, Codex, DeepSeek Harness, Pi, Hermes) sin modificar el núcleo:

- Cada adaptador implementa una interfaz común: recibir tarea, devolver resultado con evidencia.
- Los adaptadores se registran en `ADAPTERS/` (no creado en PRE-D0/D1; se crea cuando sea necesario).
- La selección de harness por tarea se basa en evidencia de calidad y confiabilidad, no en popularidad.

## 10. Decisiones arquitectónicas (ADR)

Las decisiones relevantes se registran como ADR en `DECISIONS/` con alternativas, criterios y consecuencias:

| ADR | Decisión | Estado | Rationale |
|---|---|---|---|
| ADR-1001 | Fundación documental, continuidad y Markdown-first | Accepted | Decisión fundacional de PRE-D0 |
| ADR-1002 | Arquitectura objetivo AEO: Engineering Control Plane | Proposed (D1) | Separación de capas, gobernanza humana, memoria subordinada |
| ADR-1003 | Modelo de memoria: versión en Git + memoria auxiliar subordinada | Proposed (D1) | Evitar dos fuentes de verdad, memoria como recuperación |
| ADR-1004 | Integración con OpenCode como harness inicial | Proposed (D1) | Reutilizar harness existente, adaptadores para otros |
| ADR-1005 | Estrategia de producto: construir verticalmente (P0 primero) | Proposed (D1) | Entregar valor temprano, evitar sobreingeniería |

## 11. Reglas de D1

1. Cada decisión relevante se registra como ADR con alternativas, criterios y consecuencias.
2. Toda afirmación sobre el sistema actual se apoya en evidencia de D0 (`AS_IS.md`, `GAPS.md`).
3. Se separan requisitos, restricciones, supuestos y riesgos.
4. No se implementa nada durante el diseño.
5. El propietario aprueba el diseño antes de cualquier implementación.
6. No se crean colecciones JSON salvo que un ADR futuro defina la promoción con auditoría de schemas.
7. Mientras no exista ese ADR, `se trace` no aplica a AEO y la trazabilidad es la matriz Markdown.

## 12. Criterios de salida de D1

- Arquitectura objetivo documentada y trazable a requisitos.
- Alternativas evaluadas con trade-offs.
- Riesgos y decisiones registrados.
- Plan de implementación propuesto, no ejecutado.
- Aprobación explícita del propietario para pasar a D2 o para diferir.

---

## Contratos operativos consolidados en Fase 0 (`ADR-1006`)

Complementando la arquitectura objetivo C1-C9 anterior, la Fase 0 (`AEO-EVD-0017`, `AEO-EVD-0018`) consolida los contratos base de ejecucion sobre los que operara AEO:
- Propagacion real de `outputs` y `memory:new:*` con `ReferenceDispatcher` y soporte de workspaces externos (`project_dir`).
- Bucle multigiro acotado en `AgentRunner`, sandbox atomico LF restringido a `project_dir` y unificacion de modelo (`sync_runner_llm_config`).
- Primitivas de workflow (`retry_policy`, `timeout_seconds`, `edges[].condition`, `_next_execution_id`, ondas paralelas) y defensa Tar Slip / contencion MCP / escaneo RCE de skills.
