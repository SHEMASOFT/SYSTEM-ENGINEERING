# Adaptive Engineering Orchestrator (AEO)

Indice principal de la iniciativa. Este documento permite a un agente nuevo entender que es AEO, en que fase esta y como continuar el trabajo sin reconstruir la conversacion.

## Estado actual

| Campo | Valor |
|---|---|
| Iniciativa | AEO |
| Fase | D2 — Diagnóstico AS-IS / Implementación piloto P0.1, **In Progress** (D0 y D1 cerradas: `be854d7`, `ef5f4ae`) |
| Ciclo de vida SE | `DRAFT` |
| Propietario | SHEMASOFT |
| Documentacion canonica | `DOCS/initiatives/AEO/` |
| Material interno | `DOCS/internal/AEO/` (no creado; solo si hay necesidad concreta) |
| Validacion | MANAGED **PASS** — 2026-12-13 (`python -X utf8 SCRIPTS/se.py validate --project DOCS/initiatives/AEO`); valida manifiesto, schemas y colecciones JSON; **no** valida enlaces ni la semantica del contenido Markdown |
| Publicacion | PRE-D0: PR #127 merged (`b364929`); D2: PR #128 abierto (7 commits, CI 3/3 check-runs `success`, 0 reviews), sin merge; `6c9a87b` no autorizado retroactivamente (`AEO-EVD-0013`) |
| Ultima sesion | [`SESSIONS/AEO-SES-D2-0002.md`](SESSIONS/AEO-SES-D2-0002.md) — cierre técnico/documental local completado y publicado como PR #128; cierre formal pendiente |
| Proxima accion autorizada | Ninguna adicional: merge, release, despliegue y cierre formal requieren decisión del propietario |
| Implementacion | `se audit ids` local autorizada y entregada como `DECLARED_SUPPORT` (`AEO-EVD-0012`); no promovida a contrato gobernado |

## Que es AEO

AEO es una iniciativa para evolucionar SYSTEM-ENGINEERING hacia un coordinador experto de ingenieria de software: planificacion, orquestacion de agentes, requisitos, arquitectura, implementacion, pruebas, seguridad, documentacion, Git/CI, releases, observabilidad, memoria y mentoria tecnica.

PRE-D0 **no implementa** esas capacidades. Su unico objetivo es establecer el sistema de documentacion, memoria auxiliar, trazabilidad y continuidad que sostendra las fases siguientes.

## Que no es AEO en esta fase

- No es una implementacion del coordinador.
- No es el diagnostico AS-IS (eso es D0).
- No es el diseno TO-BE (eso es D1).
- No autoriza cambios en agentes, skills, policies, codigo, CI ni memorias reales.

## Mapa documental

| Documento | Responsabilidad |
|---|---|
| [`CHARTER.md`](CHARTER.md) | Vision, proposito, objetivos, alcance, principios y criterios de exito |
| [`STATUS.md`](STATUS.md) | Unica fuente de verdad del estado vigente |
| [`SCOPE.md`](SCOPE.md) | Limites de la iniciativa y condiciones para ampliarlos |
| [`ARCHITECTURE/README.md`](ARCHITECTURE/README.md) | Indice del diagnostico y diseno futuro |
| [`ARCHITECTURE/AS_IS.md`](ARCHITECTURE/AS_IS.md) | Situacion existente (no iniciado; D0 pendiente) |
| [`ARCHITECTURE/TO_BE.md`](ARCHITECTURE/TO_BE.md) | Arquitectura objetivo (no iniciado; D1 pendiente) |
| [`ARCHITECTURE/GAPS.md`](ARCHITECTURE/GAPS.md) | Brechas (no iniciado; insumos para D0) |
| [`ARCHITECTURE/ROADMAP.md`](ARCHITECTURE/ROADMAP.md) | Fases, puertas y criterios de avance |
| [`REGISTERS/REQUIREMENTS.md`](REGISTERS/REQUIREMENTS.md) | Registro maestro de requisitos |
| [`REGISTERS/TASKS.md`](REGISTERS/TASKS.md) | Trabajo planificado y ejecutado |
| [`REGISTERS/RISKS.md`](REGISTERS/RISKS.md) | Registro de riesgos |
| [`REGISTERS/EVIDENCE.md`](REGISTERS/EVIDENCE.md) | Indice y detalle de evidencias |
| [`REGISTERS/EXPERIMENTS.md`](REGISTERS/EXPERIMENTS.md) | Experimentos controlados |
| [`REGISTERS/TRACEABILITY.md`](REGISTERS/TRACEABILITY.md) | Matriz requisito → tarea → decision → evidencia |
| [`DECISIONS/README.md`](DECISIONS/README.md) | Indice de decisiones arquitectonicas |
| [`SESSIONS/INDEX.md`](SESSIONS/INDEX.md) | Indice cronologico de sesiones |
| [`SESSIONS/AEO-SES-0001-CONTINUITY.md`](SESSIONS/AEO-SES-0001-CONTINUITY.md) | Paquete de continuidad vigente de PRE-D0 |
| [`RESEARCH/INDEX.md`](RESEARCH/INDEX.md) | Indice de investigaciones |
| [`GOVERNANCE/WORKFLOW.md`](GOVERNANCE/WORKFLOW.md) | Estados, transiciones y reglas de actualizacion |
| [`GOVERNANCE/APPROVALS.md`](GOVERNANCE/APPROVALS.md) | Roles, autorizaciones y separacion de poderes |
| [`GOVERNANCE/MEMORY_PROTOCOL.md`](GOVERNANCE/MEMORY_PROTOCOL.md) | Uso de memoria y limitaciones conocidas |
| [`GOVERNANCE/VALIDATION.md`](GOVERNANCE/VALIDATION.md) | Validacion MANAGED, version maestra y evidencia |
| [`TEMPLATES/`](TEMPLATES/) | Plantillas reutilizables |

## Como iniciar una sesion

1. Leer este `README.md` y [`STATUS.md`](STATUS.md).
2. Leer la ultima sesion cerrada o preparada para revision en [`SESSIONS/INDEX.md`](SESSIONS/INDEX.md) y su paquete de continuidad.
3. Revisar tareas activas y bloqueadas en [`REGISTERS/TASKS.md`](REGISTERS/TASKS.md).
4. Revisar decisiones vigentes en [`DECISIONS/README.md`](DECISIONS/README.md).
5. Revisar riesgos y evidencias recientes.
6. Confirmar rama, `HEAD` y estado Git.
7. Definir objetivo, limites y autorizaciones de la sesion.
8. No cargar todo el historial: recuperar el minimo contexto suficiente y seguir referencias.

## Como cerrar una sesion

1. Registrar actividades, decisiones, tareas y evidencias.
2. Actualizar [`STATUS.md`](STATUS.md) y la matriz de trazabilidad.
3. Crear la sesion en `SESSIONS/` desde [`TEMPLATES/SESSION.md`](TEMPLATES/SESSION.md).
4. Generar el paquete de continuidad desde [`TEMPLATES/CONTINUITY_PACKAGE.md`](TEMPLATES/CONTINUITY_PACKAGE.md).
5. Ejecutar la validacion descrita en [`GOVERNANCE/VALIDATION.md`](GOVERNANCE/VALIDATION.md).
6. Revisar Git, diff y archivos nuevos.
7. Solo si se autoriza expresamente, escribir memoria auxiliar y confirmarla con `query`/`get`.
8. No declarar cierre sin evidencia ni confirmacion de persistencia cuando aplique.

## Recuperacion rapida

Orden minimo: `README.md` → `STATUS.md` → ultima sesion → tareas/decisiones/riesgos abiertos → evidencia reciente. La memoria auxiliar, cuando este autorizada, solo aporta resumenes y punteros; nunca sustituye estos documentos.

## Convenciones de documentacion

- **Rutas portables:** los documentos usan placeholders en lugar de rutas absolutas personales. `<repo-root>` es la raiz del repositorio canonico; `<worktree-root>` el worktree de trabajo; `<worktree-parent>` el directorio que contiene los worktrees; `<source-worktree>` el worktree de origen de una comprobacion. Se resuelven con `git rev-parse --show-toplevel` y con el historial Git; no alteran la reproducibilidad de las comprobaciones.
- **Frescura de la validacion:** `se validate` valida el manifiesto MANAGED, sus schemas y las colecciones JSON existentes. Un `PASS` no valida enlaces, IDs ni la semantica o el contenido de los registros Markdown; esas comprobaciones son manuales y se registran como evidencia.
- **`PROJECT.json.updated_at`:** representa la ultima modificacion del manifiesto, no la ultima modificacion global de toda la iniciativa. El estado vigente vive en `STATUS.md`.

## Reglas duras

- Git y la documentacion versionada son la fuente de verdad.
- La memoria es recuperacion, no fuente de verdad.
- Toda afirmacion importante se clasifica con **una sola** etiqueta: `VERIFIED`, `REPORTED`, `DESIGN-ONLY` o `BLOCKED`. Si una evidencia mezcla procedencias, se separan las afirmaciones.
- Ninguna decision o resultado importante vive solo en la conversacion.
- Ninguna transicion se aprueba a si misma.
- No se implementa nada sin autorizacion expresa.
- PRE-D0 no inicia D0.

## Deuda conocida

- `DOCS/README.md` afirma que el arbol publico solo contiene documentacion de referencia; AEO versionado bajo `DOCS/initiatives/` contradice esa frase. Correccion pendiente de autorizacion.
- El indice `DOCS/adr/README.md` no incluye `ADR-0033`.
- La auditoria de memoria tiene 17 hallazgos clasificados `REPORTED`; se revalidaran en D0.
- La validacion MANAGED exige que `master_system_version` coincida exactamente con `VERSION`; cada bump de version obliga a actualizar este proyecto.

## Decision fundacional

[`DECISIONS/ADR-1001-documentation-continuity-foundation.md`](DECISIONS/ADR-1001-documentation-continuity-foundation.md) registra la decision de ubicacion, el enfoque Markdown-first y los limites de PRE-D0.

## Estado tras integracion PR #128 + Fase 0 (PR #129)

- PR #128 (D0/D1/D2-P0.1 + `se audit ids`) integrado en `main@9db4aa5` (`AEO-TASK-0025` permanece `Blocked` respecto a `6c9a87b` y cierre formal de D2).
- **Fase 0 de estabilizacion P0** completada y verificada (`ADR-1006`, `AEO-TASK-0029`..`AEO-TASK-0031`, `AEO-EVD-0014`..`AEO-EVD-0018`). Paquete vigente: [`SESSIONS/AEO-SES-0002-CONTINUITY.md`](SESSIONS/AEO-SES-0002-CONTINUITY.md).
