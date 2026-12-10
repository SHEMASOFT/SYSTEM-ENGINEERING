# Charter — Adaptive Engineering Orchestrator (AEO)

| Campo | Valor |
|---|---|
| Iniciativa | AEO |
| Propietario | SHEMASOFT |
| Fase | PRE-D0 |
| Estado | Vigente para PRE-D0; revision final del propietario pendiente |
| Decision fundacional | `DECISIONS/ADR-1001-documentation-continuity-foundation.md` |

## 1. Vision

SYSTEM-ENGINEERING debe evolucionar desde un marco de ingenieria gobernado hacia un coordinador adaptativo capaz de planificar, orquestar agentes especializados, evaluar resultados, conservar aprendizaje y mentorear tecnicamente al propietario, sin perder trazabilidad ni control humano.

## 2. Proposito

Establecer una base sostenible para desarrollar AEO durante meses, multiples fases, conversaciones, agentes, modelos y harnesses, de modo que el contexto, las decisiones, los resultados y las evidencias sobrevivan a cualquier cambio de coordinador, proveedor o entorno.

## 3. Objetivos

1. Saber que se esta construyendo y por que.
2. Identificar el estado exacto de la iniciativa en cualquier momento.
3. Recuperar rapidamente el contexto relevante.
4. Consultar decisiones, alternativas y consecuencias anteriores.
5. Seguir requisitos, tareas, riesgos y dependencias.
6. Conservar evidencia de lo que realmente se ejecuto.
7. Distinguir funcionalidad real de propuesta o diseno.
8. Retomar cualquier actividad tras una interrupcion.
9. Transferir trabajo a otro agente sin reconstruir la conversacion.
10. Mantener un historial auditable mediante Git.
11. Evitar investigaciones y trabajos repetidos.
12. Aprender de resultados y errores.

## 4. Alcance futuro

AEO aspira a cubrir, en fases posteriores y con autorizacion separada:

- Product discovery y analisis de oportunidades.
- Requisitos y planificacion.
- UX/UI y diseno visual.
- Arquitectura y decisiones tecnicas.
- Implementacion y revision de codigo.
- Pruebas, calidad y seguridad.
- Documentacion.
- Git, PR, CI y revision de cambios.
- Releases y despliegues.
- Observabilidad e incidentes.
- Mantenimiento, evolucion y retiro de software.
- Orquestacion de agentes especializados.
- Seleccion de modelos y herramientas.
- Memoria contextual, de ingenieria y de experiencia.
- Evaluacion y aprendizaje operacional.
- Mentoria tecnica para el propietario.

## 5. Exclusiones de PRE-D0

PRE-D0 no implementa ninguna capacidad del alcance futuro. Quedan fuera de esta fase:

- Diagnostico AS-IS (D0).
- Diseno TO-BE (D1).
- Codigo, agentes, skills, policies, prompts o CI.
- Migracion o escritura de memorias reales.
- Instalacion de dependencias o servicios.
- Cambios en P3.1 o en otros worktrees.
- Commits, push, PR o merge sin autorizacion especifica.

## 6. Principios

1. Git y la documentacion versionada son la fuente de verdad.
2. La memoria es recuperacion; nunca sustituye el registro versionado.
3. Una sola fuente de verdad por categoria; los indices son vistas derivadas.
4. Toda afirmacion importante declara su clasificacion epistemica.
5. Ceremonia proporcional al tipo, escala, riesgo y criticidad del trabajo.
6. Separacion estricta entre investigacion, diseno, implementacion autorizada, verificacion, revision y publicacion.
7. Ningun agente aprueba su propio trabajo ni infiere autorizacion.
8. Historicos inmutables; documentos vivos actualizados.
9. Fail-closed: sin evidencia no hay PASS; si la persistencia falla, se reporta `BLOCKED`.
10. Nada de implementacion implicita.

## 7. Beneficios esperados

- Continuidad a traves de sesiones y agentes.
- Menos retrabajo y menos decisiones repetidas.
- Auditoria clara de que se hizo, cuando, con que evidencia y bajo que autorizacion.
- Onboarding rapido de un agente nuevo.
- Base para memoria contextual, de ingenieria y de experiencia en fases posteriores.
- Mejor criterio tecnico del propietario mediante explicaciones y trade-offs registrados.

## 8. Criterios de exito de PRE-D0

- `PROJECT.json` valida contra el schema y las convenciones MANAGED.
- `se validate --project DOCS/initiatives/AEO` pasa.
- Existen los documentos esenciales y cada uno tiene responsabilidad clara.
- Los IDs no colisionan y las relaciones son navegables.
- El procedimiento de apertura y cierre permite transferir trabajo.
- El protocolo de memoria refleja las limitaciones reales.
- Las evidencias estan clasificadas correctamente.
- No se alteraron datos, worktrees ni stores ajenos.
- El propietario puede revisar todos los cambios antes de publicarlos.

## 9. Restricciones

- No se modifica codigo de SYSTEM-ENGINEERING.
- No se modifican agentes, skills, policies ni prompts existentes.
- No se modifica CI.
- No se migran memorias.
- No se ejecuta `gc`.
- No se tocan otros worktrees ni ramas.
- No se ejecutan `reset`, `clean`, `rebase`, commits, push, PR ni merge sin autorizacion.
- Cualquier ampliacion de alcance se detiene y se solicita.

## 10. Gobernanza

| Rol | Responsabilidad |
|---|---|
| Propietario (`SHEMASOFT`) | Aprueba charter, alcance, fases, implementacion, publicacion y cierre |
| Coordinador (`SHEMA-AI`) | Orquesta, mantiene estado y trazabilidad, aplica puertas, no auto-aprueba |
| Agentes especializados | Ejecutan trabajo autorizado y producen evidencia |
| Memoria auxiliar | Recuperacion; no autoridad |

Las reglas detalladas estan en `GOVERNANCE/APPROVALS.md` y `GOVERNANCE/WORKFLOW.md`.

**Alcance de `ADR-1001`:** la decision fundacional esta `Accepted` como decision de ubicacion, continuidad y enfoque Markdown-first. Eso no equivale a aprobar el paquete PRE-D0: la revision final del propietario (`TASK-0005`) es una puerta independiente y puede aprobar, corregir o rechazar el paquete.
