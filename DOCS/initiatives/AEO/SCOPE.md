# Scope — Adaptive Engineering Orchestrator (AEO)

| Campo | Valor |
|---|---|
| Iniciativa | AEO |
| Fase | PRE-D0 |
| Estado | Borrador vigente para PRE-D0; ampliaciones requieren aprobacion del propietario |

## 1. Proposito del documento

Delimitar que incluye AEO, que excluye y bajo que condiciones puede ampliarse el alcance. Este documento no reemplaza al `CHARTER.md`: lo operacionaliza.

## 2. Incluido en AEO (visión de largo plazo)

- Coordinacion adaptativa de ingenieria de software.
- Discovery, requisitos, planificacion y arquitectura.
- Orquestacion de agentes especializados.
- Memoria contextual, de ingenieria y de experiencia.
- Evaluacion, aprendizaje operacional y mentoria tecnica.
- Trazabilidad, evidencia y gobernanza humana.
- Integracion con harnesses y proveedores mediante adaptadores gobernados.

## 3. Incluido en PRE-D0

- Sistema documental versionado en `DOCS/initiatives/AEO/`.
- Identidad tecnica MANAGED (`PROJECT.json`).
- Registros maestros en Markdown: requisitos, tareas, riesgos, evidencias, experimentos y trazabilidad.
- Decisiones arquitectonicas en Markdown (`DECISIONS/`).
- Indice y registro de sesiones, investigaciones y continuidad.
- Gobernanza: workflow, aprobaciones, protocolo de memoria y validacion.
- Plantillas reutilizables.
- Evidencia de la validacion MANAGED y del estado Git.
- Registro versionado de la auditoria de memoria recibida (clasificada `REPORTED`).

## 4. Excluido de PRE-D0

- Implementacion del coordinador o de cualquier capacidad futura.
- Diagnostico AS-IS (D0) y diseno TO-BE (D1).
- Cambios en codigo, agentes, skills, policies, prompts o CI.
- Escritura o migracion de memorias reales.
- Instalacion de dependencias, servicios o bases de datos.
- Cambios en P3.1.
- Modificacion de `DOCS/README.md` u otra documentacion ajena a AEO.
- Creacion de `DOCS/internal/AEO/` sin necesidad concreta.
- Commits, push, PR, merge o publicacion.

## 5. Limites

- La documentacion es Markdown-first; solo `PROJECT.json` es JSON en esta fase.
- Los IDs canonicos (`REQ-####`, `TASK-####`, `EVD-####`, `ADR-####`) son etiquetas documentales; no hay registros JSON de coleccion en PRE-D0.
- `se validate` valida el manifiesto y las colecciones JSON existentes; no valida enlaces Markdown ni la consistencia semantica de los registros documentales.
- La memoria auxiliar no es fuente de verdad y no se escribe en PRE-D0.

## 6. Condiciones para ampliar el alcance

Toda ampliacion requiere:

1. Propuesta escrita con objetivo, justificacion, impacto y riesgos.
2. Decision registrada en `DECISIONS/` (ADR) con alternativas y consecuencias.
3. Aprobacion explicita del propietario.
4. Actualizacion de `SCOPE.md`, `STATUS.md` y `ROADMAP.md`.
5. Evidencia de la autorizacion.
6. Si afecta contratos de SYSTEM-ENGINEERING, ADR en `DOCS/adr/` con `project_id: PRJ-SYSTEM-ENGINEERING`.

## 7. No objetivos

- Convertir AEO en un framework paralelo a SYSTEM-ENGINEERING.
- Duplicar schemas, gates o registro de memoria existentes.
- Sustituir la revision humana por aprobacion automatica.
- Introducir implementacion implicita durante la documentacion.
