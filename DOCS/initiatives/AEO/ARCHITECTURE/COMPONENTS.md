# COMPONENTS — Modelo lógico de componentes (D1)

| Campo | Valor |
|---|---|
| Estado | **DESIGN-ONLY** — propuesta de diseño, no implementada |
| Fase | D1 — diseno objetivo |
| Ultima actualizacion | 2026-12-10 |
| Clasificacion | DESIGN-ONLY |

## 1. Proposito

Definir los componentes logicos de AEO, sus responsabilidades, entradas y salidas, para cada una de las nueve capacidades (C1-C9) definidas en `ARCHITECTURE/TO_BE.md`. Este documento es el modelo logico; no implica implementacion.

## 2. Componente C1 — Comprension y discovery

| Componente | Responsabilidad | Entrada | Salida | Clasificacion |
|---|---|---|---|---|
| Intake de intencion | Comprender intencion y contexto del usuario | Mensaje del usuario | Intencion estructurada, contexto inicial | DESIGN-ONLY |
| Discovery e investigacion | Investigacion y analisis de viabilidad | Intencion, contexto | Hallazgos, opciones, viabilidad | DESIGN-ONLY |
| Analisis de requisitos | Requisitos funcionales y no funcionales | Hallazgos | Requisitos con criterios de aceptacion | DESIGN-ONLY |
| Analisis de supuestos y riesgos | Supuestos, restricciones, dependencias, riesgos | Requisitos | Registro de supuestos, restricciones, dependencias, riesgos | DESIGN-ONLY |
| Deteccion de informacion faltante | Identificar gaps de informacion | Requisitos, contexto | Lista de preguntas abiertas, informacion faltante | DESIGN-ONLY |

**Nota:** No se crea ningun agente, skill o comando nuevo para C1 en D1. Se reutilizan los comandos existentes de SYSTEM-ENGINEERING (`se init`, `se plan`, etc.) como adaptadores.

## 3. Componente C2 — Planificacion y descomposicion

| Componente | Responsabilidad | Entrada | Salida | Clasificacion |
|---|---|---|---|---|
| Clasificacion de complejidad y riesgo | Clasificar tarea por complejidad y riesgo | Requisitos | Nivel de complejidad, riesgo, ceremonia | DESIGN-ONLY |
| Descomposicion de tareas | Descomponer en tareas pequeñas y verificables | Requisitos, clasificacion | Arbol de tareas, dependencias | DESIGN-ONLY |
| Analisis de dependencias | Identificar dependencias, paralelismo, orden | Tareas | Grafo de dependencias, ruta critica | DESIGN-ONLY |
| Seleccion de workflow y ceremonia | Seleccionar nivel de ceremonia segun reglas | Complejidad, riesgo | Workflow, nivel de ceremonia | DESIGN-ONLY |
| Estimacion y control de alcance | Estimar esfuerzo, controlar alcance | Tareas, dependencias | Estimacion, alcance aprobado | DESIGN-ONLY |

**Nota:** Reutiliza `se plan`, `se gate` y comandos existentes como adaptadores.

## 4. Componente C3 — Seleccion y coordinacion de agentes

| Componente | Responsabilidad | Entrada | Salida | Clasificacion |
|---|---|---|---|---|
| Perfiles de capacidades | Catalogo de capacidades de agentes | Registros de agentes | Perfil de capacidades | DESIGN-ONLY |
| Compatibilidad tarea-agente | Emparejar tarea con agente adecuado | Tarea, perfiles | Agente(s) candidato(s) | DESIGN-ONLY |
| Calidad y confiabilidad | Evaluar calidad y confiabilidad por evidencia | Historial de ejecuciones | Puntuacion de calidad, confiabilidad | DESIGN-ONLY |
| Seleccion de modelos y proveedores | Elegir modelo/proveedor por tarea | Requisitos, restricciones | Modelo, proveedor, configuracion | DESIGN-ONLY |
| Delegacion con contexto minimo | Enviar contexto suficiente al agente | Tarea, contexto relevante | Paquete de delegacion | DESIGN-ONLY |
| Control de concurrencia | Gestionar ejecucion concurrente sin conflictos | Tareas concurrentes | Plan de ejecucion secuencializada/paralela | DESIGN-ONLY |
| Fallback y recuperacion | Manejar fallos de agente | Fallo detectado | Agente alternativo, reintento, escalacion | DESIGN-ONLY |

**Nota:** No se crean nuevos agentes en D1. Se reutilizan los agentes existentes de SYSTEM-ENGINEERING (Analyst, Architect, Implementer, Tester, Reviewer, etc.) como implementacion inicial de C3.

## 5. Componente C4 — Ejecucion y control

| Componente | Responsabilidad | Entrada | Salida | Clasificacion |
|---|---|---|---|---|
| Coordinacion del trabajo | Orquestar ejecucion delegada | Plan de ejecucion | Estados de tareas en tiempo real | DESIGN-ONLY |
| Seguimiento de estados y bloqueos | Monitorear progreso, detectar bloqueos | Ejecucion | Estados actualizados, bloqueos reportados | DESIGN-ONLY |
| Checkpoints y handoffs | Puntos de control y transferencia de trabajo | Transiciones de fase | Checkpoint registrado, handoff documentado | DESIGN-ONLY |
| Reintentos controlados | Reintentar operaciones fallidas | Fallo, politica de reintento | Resultado del reintento | DESIGN-ONLY |
| Deteccion de trabajo duplicado | Evitar duplicacion de esfuerzo | Tareas en curso | Alertas de duplicacion | DESIGN-ONLY |
| Control de presupuesto, tokens, tiempo | Monitorear consumo de recursos | Ejecucion | Metricas de consumo, alertas de presupuesto | DESIGN-ONLY |
| Integracion con harness existente | Conectar con OpenCode (harness inicial) | Tarea delegada | Resultado de ejecucion del harness | DESIGN-ONLY |

**Nota:** OpenCode es el harness inicial. Otros harnesses se integran mediante adaptadores gobernados.

## 6. Componente C5 — Verificacion y calidad

| Componente | Responsabilidad | Entrada | Salida | Clasificacion |
|---|---|---|---|---|
| Pruebas escalonadas | Ejecutar pruebas por nivel (afectadas -> integración -> suite) | Codigo, cambios | Resultados de pruebas | DESIGN-ONLY |
| Revision independiente | Revisar trabajo por agente distinto del ejecutor | Resultado de ejecucion | Informe de revision, aprobado/rechazado | DESIGN-ONLY |
| Seguridad y analisis de impacto | Evaluar riesgos de seguridad e impacto | Cambios, arquitectura | Informe de seguridad, mitigaciones | DESIGN-ONLY |
| Verificacion de criterios de aceptacion | Confirmar que se cumplen los criterios | Resultado, criterios | Verificado / No verificado | DESIGN-ONLY |
| Evidencias y recibos de ejecucion | Registrar prueba de ejecucion | Ejecucion | EVID-#### con evidencia | DESIGN-ONLY |
| Deteccion de resultados incompletos | Identificar resultados no reproducibles o incompletos | Resultado de ejecucion | Marcado BLOCKED o REPORTED | DESIGN-ONLY |

**Nota:** No se crean nuevas herramientas de pruebas en D1. Se reutilizan `TESTS/` y comandos existentes de SYSTEM-ENGINEERING.

## 7. Componente C6 — Memoria y contexto

| Componente | Responsabilidad | Entrada | Salida | Clasificacion |
|---|---|---|---|---|
| Memoria contextual de sesion | Checkpoints y recuperacion de contexto por sesion | Sesion, checkpoints | Contexto recuperable para reanudar | DESIGN-ONLY |
| Memoria canonica del proyecto | Registro versionado de decisiones, diseños, evidencias | Decisiones, diseños, evidencias | Archivo versionado en Git | DESIGN-ONLY |
| Experience Memory | Delegaciones, agentes, decisiones, resultados, errores, retrabajo | Ejecuciones, decisiones | Registro de experiencia para aprendizaje | DESIGN-ONLY |
| Recuperacion contextual minima | Buscar y retornar contexto relevante sin sobrecargar | Consulta, contexto actual | Contexto minimo suficiente | DESIGN-ONLY |
| Relevancia y actualizacion | Mantener memoria relevante y actualizada | Nuevas ejecuciones | Memoria actualizada, desfasada archivada | DESIGN-ONLY |
| Deduplicacion y retencion | Evitar duplicados, definir politica de retencion | Memoria existente | Memoria deduplicada, politica de retencion | DESIGN-ONLY |
| Trazabilidad de memoria | Vincular memoria a decisiones, tareas, evidencias | Memoria, registros | Enlaces trazables | DESIGN-ONLY |

**Nota:** Las tres capas viven en documentos versionados en Git (`SESSIONS/`, `DOCS/initiatives/AEO/`, `REGISTERS/`, `DECISIONS/`). La memoria auxiliar (`se memory`) es solo recuperacion, no fuente de verdad.

## 8. Componente C7 — Observabilidad y evaluacion

| Componente | Responsabilidad | Entrada | Salida | Clasificacion |
|---|---|---|---|---|
| Trazas de ejecucion | Registrar trazas de cada paso de ejecucion | Ejecucion de agentes | Traza estructurada | DESIGN-ONLY |
| Resultados por tarea y agente | Agregar resultados por tarea y agente | Ejecuciones | Tablero de resultados | DESIGN-ONLY |
| Calidad y confiabilidad | Medir calidad y confiabilidad de agentes | Resultados historicos | Puntuaciones de calidad, confiabilidad | DESIGN-ONLY |
| Retrabajo | Detectar y medir retrabajo | Ejecuciones repetidas | Metricas de retrabajo | DESIGN-ONLY |
| Latencia, tokens y costos | Medir consumo de recursos | Ejecucion | Metricas de latencia, tokens, costo | DESIGN-ONLY |
| Evaluacion de planes y delegaciones | Comparar plan vs. ejecucion real | Plan, resultados | Desviaciones, lecciones | DESIGN-ONLY |
| Comparacion antes/despues | Medir mejoras tras cambios | Metricas antes, metricas despues | Informe de mejora o degradacion | DESIGN-ONLY |

**Nota:** No se crean nuevas herramientas de observabilidad en D1. Se reutilizan registros existentes y comandos de SYSTEM-ENGINEERING.

## 9. Componente C8 — Aprendizaje adaptativo

| Componente | Responsabilidad | Entrada | Salida | Clasificacion |
|---|---|---|---|---|
| Deteccion de patrones | Identificar patrones recurrentes en ejecuciones | Historial de ejecuciones | Patrones detectados | DESIGN-ONLY |
| Propuesta de mejoras | Proponer cambios en prompts, skills, perfiles, políticas | Patrones, evaluaciones | Propuesta de cambio con rationale | DESIGN-ONLY |
| Evaluacion de candidatos | Evaluar candidatos antes de adoptarlos | Propuesta, criterios | Aceptado / Rechazado / Pendiente | DESIGN-ONLY |
| Historial y evidencia | Mantener historial de cambios adoptados | Cambios aceptados | Registro versionado de cambios | DESIGN-ONLY |
| Aprobacion y reversibilidad | Requerir aprobacion humana, permitir reversión | Cambio aprobado | Cambio aplicado o revertido | DESIGN-ONLY |
| Mentoria tecnica | Proveer explicaciones y trade-offs al propietario | Decisiones, arquitectura | Informe de mentoría, criterios de decision | DESIGN-ONLY |

**Nota:** C8 nunca modifica contratos, permisos o políticas críticas sin aprobacion humana.

## 10. Componente C9 — Gobernanza

| Componente | Responsabilidad | Entrada | Salida | Clasificacion |
|---|---|---|---|---|
| Permisos y límites | Definir qué puede hacer cada agente | Rol, tarea | Matriz de permisos | DESIGN-ONLY |
| Aprobaciones humanas | Gestionar solicitudes de aprobacion | Solicitud de aprobacion | Aprobado / Rechazado / Pendiente | DESIGN-ONLY |
| Separacion recomendacion-autorizacion | Evitar que un agente apruebe su propio trabajo | Recomendacion | Decision separada (humano) | DESIGN-ONLY |
| Proteccion de operaciones destructivas | Bloquear reset, clean, rebase, commits sin autorizacion | Intencion de operacion | Permitido / Bloqueado | DESIGN-ONLY |
| Control de Git, publicación y releases | Gestionar commits, push, PR, merge | Solicitud de publicacion | Autorizado / No autorizado | DESIGN-ONLY |
| Auditoria y trazabilidad de decisiones | Registrar quién, cuándo, qué, por qué | Decision tomada | Registro de decision con evidencia | DESIGN-ONLY |

**Nota:** El propietario conserva la aprobación final de cambios relevantes y publicación.
