# AS_IS — Situacion existente

| Campo | Valor |
|---|---|
| Estado | **No iniciado** |
| Fase responsable | D0 — diagnostico AS-IS |
| Autorizacion | No existe autorizacion para iniciar D0 |
| Ultima actualizacion | 2026-12-10 |

## 1. Proposito

Documentar que existe realmente en SYSTEM-ENGINEERING antes de proponer cambios: codigo, agentes, skills, schemas, gates, memoria, CI, comandos y limitaciones comprobadas.

## 2. Estado del diagnostico

El diagnostico **no ha comenzado**. Este documento no contiene conclusiones AS-IS. Cualquier afirmacion de arquitectura actual en otros documentos debe tratarse como `REPORTED` hasta que D0 la verifique contra el repositorio.

## 3. Baseline verificado en PRE-D0 (contexto, no diagnostico)

| Dato | Valor | Clasificacion |
|---|---|---|
| Repositorio canonico | `<repo-root>` | VERIFIED |
| Base de la rama AEO | `2a2cb3b8c8d94cd7c6f79ac84067a3f044c64328` | VERIFIED |
| `VERSION` | `0.12.0` | VERIFIED |
| Worktrees existentes | 9 al momento del preflight | VERIFIED |
| Proyecto AEO | `DOCS/initiatives/AEO/`, `PRJ-AEO`, `DRAFT` | VERIFIED |

Este baseline sirve para reproducir el entorno; no sustituye el diagnostico. Cada afirmacion lleva una sola etiqueta epistemica; las rutas usan los placeholders descritos en `../README.md`.

## 4. Metodo previsto para D0

1. Inventariar estructura real del repositorio y puntos de entrada.
2. Verificar comandos, schemas, gates, lifecycle y policies contra codigo y pruebas.
3. Revalidar los 17 hallazgos de la auditoria de memoria (ver `../REGISTERS/EVIDENCE.md`, `AEO-EVD-0004`).
4. Revisar agentes, skills, workflows, adapters y CI.
5. Identificar capacidades reales, limitaciones, deuda y riesgos.
6. Clasificar cada hallazgo como `VERIFIED`, `REPORTED`, `DESIGN-ONLY` o `BLOCKED`.
7. Producir `GAPS.md` y alimentar `TO_BE.md`.

## 5. Fuera de alcance

- Proponer arquitectura objetivo (D1).
- Implementar cambios.
- Corregir deuda detectada.
- Reabrir P3.1.
