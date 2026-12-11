# ROADMAP — Fases y puertas

| Campo | Valor |
|---|---|
| Iniciativa | AEO |
| Fase actual | D1 — diseno objetivo y diseno de implementacion |
| Estado | In Progress |
| Ultima actualizacion | 2026-12-10 |

## 1. Principios

- Cada fase tiene objetivo, entregables, criterios de salida y autorizacion.
- Ninguna fase comienza automaticamente al cerrar la anterior.
- Las puertas G0-G8 de SYSTEM-ENGINEERING se aplican cuando corresponda.
- AEO anade puertas propias cuando el riesgo o el contrato lo exijan.

## 2. Fases

| Fase | Objetivo | Estado | Entrada | Salida | Autorizacion requerida |
|---|---|---|---|---|---|
| PRE-D0 | Documentacion, memoria, trazabilidad y continuidad | **Listo para revision** | Diseno aprobado y Puerta B | Estructura validada + revision del propietario | Aprobacion de PRE-D0 |
| D0 | Diagnostico AS-IS real | Cerrado | PRE-D0 aprobado; G0 | `AS_IS.md` y `GAPS.md` verificados | Autorizacion expresa para D0 |
| D1 | Diseno TO-BE | In Progress | D0 aprobado; G1 | Arquitectura, alternativas, ADRs y plan | Aprobacion de diseno |
| D2 | Implementacion (si se autoriza) | No iniciado | G2 + G3 | Implementacion verificable | Autorizacion de implementacion |
| D3 | Verificacion | No iniciado | G4 | Evidencia de verificacion | Autorizacion de verificacion |
| D4 | Aceptacion | No iniciado | G5 | Aceptacion formal | Aceptacion del propietario |
| D5 | Release / operacion | No iniciado | G6 + G7 | Release y operacion | Autorizacion de release |

## 3. Puertas SE aplicables

| Puerta | Transicion | Estado AEO |
|---|---|---|
| G0 | DRAFT → DISCOVERY | Pendiente; requiere aprobacion de PRE-D0 |
| G1 | DISCOVERY → PLANNING | No iniciado |
| G2 | Requisitos aprobados | No iniciado |
| G3 | Plan aprobado | No iniciado |
| G4 | Implementacion completada | No iniciado |
| G5 | Verificacion completada | No iniciado |
| G6 | Aceptacion | No iniciado |
| G7 | Release autorizado | No iniciado |
| G8 | Operacion | No iniciado |

## 4. Estado de PRE-D0

Cumplido:

- Worktree y rama creados desde la base aprobada.
- `PROJECT.json` MANAGED creado.
- Estructura documental y plantillas creadas.
- ADR-1001 registrado.
- Sesion inicial preparada.
- Validacion MANAGED ejecutada (ver `STATUS.md` y `AEO-EVD-0002`).

Pendiente:

- Revision del propietario.
- Aprobacion formal de PRE-D0.
- Autorizacion separada para iniciar D0.

## 5. Regla de salida

**No iniciar D0 al cerrar PRE-D0.** D0 requiere aprobacion formal y autorizacion expresa.
