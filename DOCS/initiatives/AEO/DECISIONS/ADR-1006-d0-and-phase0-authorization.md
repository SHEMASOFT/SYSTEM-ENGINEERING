# ADR-1006 — Autorizacion de D0 y estabilizacion Fase 0

| Campo | Valor |
|---|---|
| ID canonico | `ADR-1006` |
| Alias AEO | Ninguno (canonico `ADR-1006`) |
| Fecha | 2026-12-14 |
| Estado | **Accepted** |
| Categoria | process / governance |
| Proyecto | `PRJ-AEO` |
| Decisor | SHEMASOFT (propietario) |
| Aprobacion | Instruccion del propietario, 2026-12-14 |
| Supersede | Ninguna |
| Superseded por | Ninguna |

## 1. Contexto

PRE-D0 fue integrado en `main` mediante el PR #127 (`b364929`). Sin embargo, los documentos de estado seguian afirmando que no habia commit ni merge, y `AS_IS.md`/`GAPS.md` seguian marcados como "No iniciado".

Una auditoria de solo lectura en profundidad sobre `main@b364929` (`VERSION 0.12.0`) identifico brechas P0 en el motor de orquestacion, el ejecutor de agentes, la capa LLM, la cadena `intent -> plan -> execute`, la seguridad de sandbox/MCP y los bypasses de gobernanza. El propietario solicito:

1. Registrar la auditoria en AEO para conservar contexto entre sesiones y harnesses.
2. Avanzar en el orden propuesto: primero contexto documental, luego Fase 0 (estabilizacion P0), con vision de proceso full-stack y seguridad.

## 2. Problema

Sin una decision explicita, el trabajo de Fase 0 seria una ampliacion de alcance no autorizada segun `SCOPE.md` y `CHARTER.md`, que excluyen D0 e implementacion. Ademas, el estado documental desactualizado impide que otro agente retome el trabajo con contexto correcto.

## 3. Alternativas consideradas

| Alternativa | Pros | Contras |
|---|---|---|
| Mantener PRE-D0 cerrado y solo documentar | Cero riesgo de codigo | No resuelve los P0; el sistema sigue fallando en orquestacion real |
| Implementar Fase 0 sin registrar decision | Avance rapido | Viola `SCOPE.md`, `APPROVALS.md` y la trazabilidad |
| Registrar D0/Fase 0 en ADR y ejecutar por incrementos verificables | Governanza y avance | Requiere disciplina de evidencia y pruebas |
| Reescribir AEO completo antes de tocar codigo | Documentacion perfecta | Retrasa la estabilizacion y no reduce el riesgo real |

## 4. Decision

Se adopta:

1. **D0 iniciado:** la auditoria de solo lectura sobre `main@b364929` se registra como diagnostico AS-IS en `ARCHITECTURE/AS_IS.md`, con hallazgos clasificados.
2. **Fase 0 autorizada:** estabilizacion P0 del motor, runner, proveedores LLM, cadena `execute` y seguridad, en incrementos verificables.
3. **D1 parcial:** `ARCHITECTURE/TO_BE.md` se usa como diseno de trabajo `DESIGN-ONLY`; no se declara aprobado hasta revision separada.
4. **Contexto persistido:** se crean `AEO-SES-0002` y su paquete de continuidad para que cualquier harness retome el trabajo.
5. **Alcance de Fase 0:** solo correcciones P0 y pruebas; no se implementan capacidades nuevas de AEO ni se reabre P3.1.
6. **Regla de contrato:** todo cambio que altere un contrato de SYSTEM-ENGINEERING exige ADR en `DOCS/adr/` con `project_id: PRJ-SYSTEM-ENGINEERING`.
7. **Regla de evidencia:** cada correccion P0 se acompana de prueba que falla antes y pasa despues; sin prueba no se declara cerrada.

## 5. Razon

Es la unica alternativa que combina:

- Autorizacion explicita y trazable.
- Avance real sobre los fallos que bloquean la orquestacion.
- Seguridad y gobernanza antes de ampliar capacidades.
- Continuidad para agentes y harnesses.
- Reversibilidad por incrementos y evidencia.

## 6. Consecuencias

**Positivas:**

- El estado real queda registrado y deja de contradecir Git.
- Fase 0 puede ejecutarse sin ambiguedad de alcance.
- Los hallazgos P0 se convierten en brechas trazables.
- Cualquier harness puede retomar desde `STATUS.md` y el paquete de continuidad.

**Negativas / costos:**

- Aumenta el trabajo de verificacion y evidencia.
- Fase 0 toca codigo sensible (motor, runner, proveedores, seguridad).
- D1 sigue siendo borrador; no se puede declarar arquitectura aprobada.
- El ciclo de vida del proyecto permanece `DRAFT` hasta que se evalue G0 formalmente.

## 7. Trade-offs

Se prioriza **estabilizar lo existente y cerrar seguridad** sobre **anadir capacidades nuevas**. La orquestacion full-stack (Fase 2) y AEO adaptativo (Fase 3) quedan detras de la coherencia de contratos y memoria (Fase 1).

## 8. Riesgos

| Riesgo | Mitigacion |
|---|---|
| Cambios P0 rompen pruebas existentes | Ejecutar suite por incremento; prueba de regresion por fallo |
| Bypass de gobernanza durante la propia Fase 0 | Aplicar `ceremony`/`authority`/`capabilities` antes del dispatch; revisar cada cambio |
| Deriva entre `AS_IS` y codigo | Actualizar `AS_IS`/`GAPS` al cerrar cada brecha |
| Scope creep hacia Fase 2/3 | `ROADMAP.md` y autorizacion separada por fase |
| Perdida de contexto | `AEO-SES-0002-CONTINUITY.md` como fuente de reanudacion |

## 9. Evidencia

- `AEO-EVD-0014`: auditoria AS-IS de solo lectura y muestreo independiente.
- `AEO-EVD-0015`: estado Git (`main@b364929`, PR #127) y autorizacion del propietario.
- `se doctor` PASS=21 WARN=0 FAIL=0.

## 10. Aprobacion

| Campo | Valor |
|---|---|
| Aprobador | SHEMASOFT |
| Fecha | 2026-12-14 |
| Mecanismo | Instruccion expresa: registrar auditoria y continuar en el orden acordado |
| Alcance | D0, Fase 0 y documentacion de contexto; no autoriza Fase 1/2/3 sin decision separada |
| No aprueba | Cierre de fases, release, commit/push/PR/merge sin autorizacion separada |

## 11. Relaciones

- Requisitos: `AEO-REQ-0014`, `AEO-REQ-0015`, `AEO-REQ-0019`.
- Tareas: `AEO-TASK-0005`, `AEO-TASK-0006`, `AEO-TASK-0029`, `AEO-TASK-0030`, `AEO-TASK-0031`.
- Evidencias: `AEO-EVD-0014`, `AEO-EVD-0015`.
- Riesgos: `AEO-RSK-0005`, `AEO-RSK-0006`.
- Brechas: `GAP-0022`..`GAP-0029`.

## 12. Que cambiaria esta decision

- Que el propietario revoque la autorizacion de Fase 0.
- Que una revision independiente demuestre que un hallazgo P0 es falso positivo.
- Que un cambio de contrato requiera un ADR de mayor alcance.
- Que se decida priorizar seguridad/gobernanza antes que motor/runner.
