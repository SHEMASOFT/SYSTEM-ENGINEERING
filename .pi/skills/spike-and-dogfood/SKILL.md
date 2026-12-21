---
name: spike-and-dogfood
description: Protocolo estándar para ejecutar spikes técnicos autónomos y dogfooding en proyectos gobernados por SYSTEM-ENGINEERING: rama aislada feat/spike-*, tareas TASK-* y workflow WF-*, validación con se plan/se orchestrate --dry-run, implementación mínima verificable con pruebas unitarias e integración, degradación limpia BLOCKED_BY_* cuando falta Docker o hardware físico, evidencia EVD/ART/MEM y reporte final en docs/ sin push ni merge no autorizados.
metadata:
  system: system-engineering
  schema_version: "1"
  adapter: opencode
---

# spike-and-dogfood

## purpose

Estandarizar la ejecución de spikes técnicos y dogfooding autónomo con
trazabilidad completa: aislamiento en rama propia, hipótesis verificable,
evidencia real y reporte de handoff para el Owner.

## when_to_use

- Se debe validar una hipótesis técnica riesgosa o desconocida (rendimiento,
  aislamiento, integración, stack) antes de comprometer implementación completa.
- Se ejecuta dogfooding de SYSTEM-ENGINEERING sobre un proyecto gestionado real.
- Hace falta una PoC mínima con pruebas y evidencia reproducible.

## when_not_to_use

- La tarea ya está aprobada y especificada para implementación completa: usar `implementer`/`planner`.
- Es una decisión de arquitectura pendiente de aprobación: usar `architecture-decision-gate`.
- Es diagnóstico de un fallo existente: usar `dbg-systematic`.

## inputs

- Hipótesis o pregunta técnica a responder y criterio de éxito/fallo.
- Proyecto gestionado (`PROJECT.json`, tareas, workflow) y perfil de riesgo.
- Restricciones del Owner (ramas permitidas, puertos, servicios, push/merge).
- Disponibilidad real del entorno (Docker, hardware físico, red) declarada sin suposiciones.

## preconditions

- Rama de trabajo aislada `feat/spike-*` creada desde la base autorizada; nunca `main`.
- Prohibido modificar el repositorio padre `SYSTEM-ENGINEERING` cuando el spike vive en un proyecto hijo.
- `TASK-*` y workflow `WF-*` declarados con alcance y criterio de aceptación.
- Autorización explícita para cualquier `push`, `merge` o apertura de PR.

## procedure

1. **Aislamiento**
   - Crear/confirmar rama `feat/spike-*` (por ejemplo `feat/spike-backend-adr0006`) y
     verificar `git status`; no tocar `main` ni el repo padre.
   - Registrar límites de alcance y entorno (puertos, contenedores existentes, hardware).
2. **Gobernanza de tareas y workflow**
   - Crear/actualizar `TASK-*` y workflow `WF-*` con `se orchestrate create` y
     `se plan --project PROJECTS/<proyecto> --json`; validar el plan con
     `se orchestrate --dry-run` antes de ejecutar.
   - Reclamar/liberar leases con `se collab claim` / `se collab release` cuando aplique.
3. **Implementación mínima verificable**
   - Construir solo el corte mínimo que responda la hipótesis, con pruebas unitarias
     y de integración reales.
   - Si falta Docker, hardware físico u otro recurso, degradar limpiamente con
     `BLOCKED_BY_*` documentado y evidencia; nunca simular PASS ni sustituir la
     integración real por mocks presentados como tal.
   - Usar puertos alternos y proyectos Compose aislados si el entorno ya tiene servicios;
     no alterar contenedores existentes.
4. **Verificación y evidencia**
   - Ejecutar `se graph --unified`, `se eval --specialties`, `se reconcile` y
     `se validate --project PROJECTS/<proyecto> --json`.
   - Registrar `EVD-*` (con resultado real y comando), `ART-*` y memoria de cierre
     `MEM-*` (`se memory add --type session` + confirmación con `se memory query`).
5. **Reporte y cierre**
   - Escribir el reporte final en `docs/` con alcance, cambios, comandos, resultados,
     riesgos, pendientes y estado Git.
   - Commit limpio en la rama `feat/spike-*`; no hacer `push` ni `merge` sin autorización.

## evidence

- Salidas completas de build, tests unitarios/integración, `se graph`, `se eval`,
  `se reconcile`, `se validate` y estado Git (`HEAD`, rama, árbol limpio).
- `EVD-*`, `ART-*`, `MEM-*` persistidos y verificables, más el reporte en `docs/`.

## validation

- PASS solo si la hipótesis queda respondida con evidencia reproducible, las pruebas
  pasan, la trazabilidad (`TASK`/`EVD`/`ART`/`MEM`) está persistida y la rama quedó
  limpia sin tocar `main` ni el repo padre.
- Si falta un recurso externo, el resultado es `BLOCKED` con `BLOCKED_BY_*` explícito,
  no PASS ni FAIL inventado.

## failure_modes

- Trabajar sobre `main` o modificar el repositorio padre.
- Reportar PASS con pruebas omitidas, simuladas o no ejecutadas.
- Ocultar falta de Docker/hardware en vez de declarar `BLOCKED_BY_*`.
- Dejar evidencia o memoria sin persistir y confirmar.
- Hacer `push`, `merge` o PR sin autorización explícita.

## outputs

- Código y pruebas del spike en rama `feat/spike-*`.
- `EVD-*`, `ART-*`, `MEM-*` verificables y reporte final en `docs/`.
- Resumen de handoff: qué se completó, qué falta verificar y siguiente paso exacto.

## restrictions

- NO trabajar sobre `main` ni modificar el repositorio padre `SYSTEM-ENGINEERING` durante el spike.
- NO hacer `push`, `merge` ni PR sin autorización explícita.
- NO inventar resultados ni presentar mocks como integración real.
- NO dejar servicios/contenedores existentes alterados ni secretos en archivos versionados.
