---
name: architecture-decision-gate
description: Flujo formal para evaluar decisiones técnicas o arquitectónicas (UNK-* -> ADR-NNNN) con investigación 100% read-only y etiquetas epistémicas obligatorias (VERIFIED, REPORTED, DESIGN-ONLY, UNKNOWN), síntesis comparativa de evaluaciones independientes sin forzar consenso, gate explícito de autorización del Owner y reconciliación posterior con se reconcile y se validate. Usar cuando haya que decidir un stack, herramienta o arquitectura, o cerrar un UNK.
metadata:
  system: system-engineering
  schema_version: "1"
  adapter: opencode
---

# architecture-decision-gate

## purpose

Convertir una incertidumbre técnica (`UNK-*`) en una decisión arquitectónica
explícita (`ADR-NNNN`) sin inventar hechos, sin saltar la autoridad del Owner y
sin dejar documentación contradicha.

## when_to_use

- Un `UNK-*` de arquitectura, stack, herramienta o infraestructura bloquea el plan.
- Se requiere comparar alternativas técnicas con evaluación independiente.
- Hay que cerrar un `UNK-*` o registrar un `ADR-NNNN` tras aprobación del Owner.

## when_not_to_use

- La decisión ya está aprobada y solo falta implementarla: usar `planner`/`implementer`.
- Es un bug o incidente reproducible: usar `dbg-systematic`.
- Es una revisión de código o de entrega: usar `verification-review` o `rev-adversarial`.

## inputs

- `UNK-*` de `discovery.json` y su estado declarado en `PROJECT.json`.
- ADRs previos en `decisions/ADR-*.json` y restricciones vigentes.
- Evaluaciones técnicas independientes existentes (si las hay) y documentación viva.
- Perfil del proyecto (`profiles.work`, criticidad) y alcance autorizado por el Owner.

## preconditions

- Proyecto gestionado con `PROJECT.json` y `discovery.json` legibles.
- Autorización explícita para investigar (lectura); cualquier escritura espera al gate del Owner.
- Acceso al repositorio del proyecto en una rama de trabajo, nunca en `main`.

## procedure

1. **Investigación read-only y etiquetado epistémico obligatorio**
   - Inspeccionar código, contratos, ADRs y documentación sin modificar archivos.
   - Cada afirmación técnica se etiqueta como `VERIFIED` (comprobado en esta sesión),
     `REPORTED` (fuente citada, no verificada aquí), `DESIGN-ONLY` (propuesta de diseño)
     o `UNKNOWN` (sin evidencia).
   - Prohibido inventar benchmarks, precios, licencias o resultados; prohibido asumir
     documentación histórica como aprobada. Si falta evidencia, queda `UNKNOWN`.
   - Ejecutar `se reconcile --project PROJECTS/<proyecto> --json` y
     `se graph --unified --project PROJECTS/<proyecto>` para detectar contradicciones
     y dependencias existentes antes de proponer.
2. **Síntesis comparativa (si hay evaluaciones independientes)**
   - Contrastar opciones por criterios explícitos (riesgo, costo operativo, portabilidad,
     complejidad, ruta evolutiva) con evidencia citada por evaluación.
   - No forzar consenso: exponer convergencias y divergencias con su etiqueta epistémica.
   - Si solo hay una evaluación, declararlo y no simular independencia.
3. **Gate explícito de autorización del Owner**
   - Presentar opciones, trade-offs, evidencia y recomendación al Owner.
   - Nunca cerrar `UNK-*`, escribir `ADR-NNNN.json` ni actualizar `discovery.json` o
     `PROJECT.json` sin aprobación explícita registrable (fecha, decider y alcance).
   - Si el Owner no aprueba, devolver `BLOCKED` con la pregunta concreta pendiente.
4. **Cierre autorizado y reconciliación**
   - Con la aprobación, crear `decisions/ADR-NNNN.json` con `status: "ACCEPTED"`,
     contexto, problema, opciones, decisión, razón, consecuencias y `metadata.closes_unknown`.
   - Cerrar el `UNK-*` en `discovery.json` (`metadata.refresh.unknowns_resolution`) y en
     la descripción de `PROJECT.json`, preservando el histórico sin borrarlo.
   - Correr `se reconcile --project PROJECTS/<proyecto> --strict` y
     `se validate --project PROJECTS/<proyecto> --json`; corregir hallazgos reales antes
     de reportar PASS.

## evidence

- Salidas de `se reconcile`, `se validate` y `se graph` con etiquetas
  `VERIFIED`/`REPORTED`/`DESIGN-ONLY`/`UNKNOWN`.
- `ADR-NNNN.json` aprobado, diff de `discovery.json`/`PROJECT.json` y constancia de
  aprobación del Owner.

## validation

- PASS solo si: investigación read-only verificada, etiquetas aplicadas a cada claim,
  autorización del Owner registrada, ADR y UNK consistentes, y `se reconcile` sin
  hallazgos abiertos del cambio y `se validate` PASS.
- Si falta autorización o evidencia, el resultado es `BLOCKED` o `PARTIAL`, nunca PASS.

## failure_modes

- Cerrar un `UNK-*` por inferencia del agente sin aprobación del Owner.
- Inventar benchmarks, precios o compatibilidades no verificadas.
- Presentar `DESIGN-ONLY` o `REPORTED` como `VERIFIED`.
- Forzar un consenso falso entre evaluaciones que divergen.
- Dejar `discovery.json`/`PROJECT.json` contradiciendo el ADR aprobado.

## outputs

- Evaluación comparativa etiquetada y recomendación.
- `decisions/ADR-NNNN.json` aprobado (solo tras gate del Owner).
- `UNK-*` reconciliado en `discovery.json`/`PROJECT.json` y evidencia de `se reconcile` y `se validate`.

## restrictions

- NO cerrar `UNK-*` ni escribir `ADR-NNNN.json` sin aprobación explícita del Owner.
- NO inventar benchmarks, precios, licencias ni resultados.
- NO asumir documentación histórica como aprobada ni convertir `DESIGN-ONLY`/`REPORTED` en `VERIFIED`.
- NO editar documentación histórica preservada; reconciliar solo lo que el ADR aprobado contradiga.
- NO hacer `push` ni `merge` a `main` sin autorización explícita.
