# INTEGRATION — Integración con OpenCode y otros harnesses (D1)

| Campo | Valor |
|---|---|
| Estado | **DESIGN-ONLY** — propuesta de diseño, no implementada |
| Fase | D1 — diseno objetivo |
| Ultima actualizacion | 2026-12-10 |
| Clasificacion | DESIGN-ONLY |

## 1. Proposito

Definir cómo AEO se integra con OpenCode como harness inicial y cómo se extiende a otros harnesses (Claude Code, Codex, DeepSeek Harness, Pi, Hermes) mediante adaptadores gobernados, sin modificar el núcleo de AEO.

## 2. Integración inicial con OpenCode

AEO se integra con OpenCode como harness inicial mediante los siguientes mecanismos nativos:

| Mecanismo | Descripción | Uso en AEO |
|---|---|---|
| `subagent` | Spawnea agente especializado con `agent`, `description`, `prompt` | Delegar tareas a Analyst, Architect, Implementer, Tester, etc. |
| `background` | Ejecuta subagente en segundo plano | Tareas independientes sin dependencias |
| `context` (filtrado) | Pasa solo las claves que el subagente declara necesitar | Contexto mínimo para reducir tokens |
| Resultados automáticos | Los resultados se entregan al finalizar; no hay polling | No se consulta estado activamente |

### Reglas de integración con OpenCode

| Regla | Descripción |
|---|---|
| I-1: Contexto mínimo | Cada subagente recibe solo las claves que declara necesitar (`context:` prefix). |
| I-2: Tareas independientes en paralelo | Solo se ejecuta en paralelo para tareas independientes sin dependencias pendientes. |
| I-3: No polling | No se duerme, no se hace polling ni se pregunta estado a subagentes en ejecución. |
| I-4: Un agente no aprueba su propio trabajo | La revisión es realizada por un agente distinto (C5). |
| I-5: Resultados automáticos | Los resultados de subagentes se entregan al finalizar; no se solicita estado intermedio. |

## 3. Adaptadores gobernados para otros harnesses

AEO define una interfaz común para integrar otros harnesses sin modificar el núcleo:

| Componente | Descripción | Estado |
|---|---|---|
| Interfaz común de adaptador | Recibir tarea, devolver resultado con evidencia | DESIGN-ONLY (no creado en D1) |
| Adaptador OpenCode | Implementa interfaz usando `subagent` nativo | EXISTENTE (mecanismo nativo de OpenCode) |
| Adaptador Claude Code | Pendiente de creación | No creado (requiere ADR específico) |
| Adaptador Codex | Pendiente de creación | No creado (requiere ADR específico) |
| Adaptador DeepSeek Harness | Pendiente de creación | No creado (requiere ADR específico) |
| Adaptador Pi | Pendiente de creación | No creado (requiere ADR específico) |
| Adaptador Hermes | Pendiente de creación | No creado (requiere ADR específico) |

### Reglas de adaptadores

| Regla | Descripción |
|---|---|
| IA-1: No crear adaptadores sin justificación | Cada adaptador nuevo debe justificar qué problema resuelve y por qué OpenCode no es suficiente. |
| IA-2: Interfaz común | Todo adaptador implementa la misma interfaz: recibir tarea, devolver resultado con evidencia. |
| IA-3: Selección basada en evidencia | La selección de harness por tarea se basa en calidad y confiabilidad demostradas, no en popularidad. |
| IA-4: No duplicar ejecución | No se crean mecanismos de ejecución duplicados; un adaptador por harness. |

## 4. Selección de harness por tarea

| Tipo de tarea | Harness recomendado | Rationale |
|---|---|---|
| Análisis de requisitos | OpenCode (Analyst) | Contexto de documento, acceso a registros Markdown |
| Diseño de arquitectura | OpenCode (Architect) | Acceso a `ARCHITECTURE/`, `DECISIONS/` |
| Implementación de código | OpenCode (Implementer) | Acceso a repositorio, herramientas de desarrollo |
| Pruebas y verificación | OpenCode (Tester, Reviewer) | Acceso a `TESTS/`, comandos de validación |
| Revisión de seguridad | OpenCode (Security) | Acceso a código, políticas, registros |
| Documentación | OpenCode (Documentation) | Acceso a `DOCS/`, plantillas |
| Despliegue y operaciones | OpenCode (DevOps) | Acceso a CI, scripts de despliegue |

## 5. Relación con otros componentes

| Componente | Relación con integración |
|---|---|
| C4 (Ejecución) | Usa adaptadores para ejecutar tareas en el harness seleccionado |
| C3 (Selección) | Selecciona harness basado en evidencia de calidad y confiabilidad |
| C7 (Observabilidad) | Registra trazas de ejecución por harness |
| C9 (Gobernanza) | Controla qué harness se puede usar para qué tarea |
