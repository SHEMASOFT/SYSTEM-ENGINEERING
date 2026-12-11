# ADR-1002 — Arquitectura objetivo AEO: Engineering Control Plane

| Campo | Valor |
|---|---|
| ID | ADR-1002 |
| Título | Arquitectura objetivo AEO: Engineering Control Plane |
| Estado | Proposed (D1) |
| Fecha | 2026-12-10 |
| Autor | SHEMA-AI Coordinador (rol Architect delegado) |
| Clasificacion | DESIGN-ONLY |

## 1. Contexto

AEO está en PRE-D0 cerrada y D0 completado (diagnóstico AS-IS). El sistema actual (SYSTEM-ENGINEERING) tiene agentes, skills, schemas, gates, policies, comandos y memoria, pero no tiene un coordinador adaptativo que orqueste el ciclo de vida completo del desarrollo de software.

D1 debe definir la arquitectura objetivo de AEO como coordinador experto (Engineering Control Plane) sin duplicar capacidades existentes de SYSTEM-ENGINEERING.

## 2. Decisión

Adoptar una arquitectura de **Engineering Control Plane** con nueve capacidades (C1-C9):

- C1: Comprensión y discovery
- C2: Planificación y descomposición
- C3: Selección y coordinación de agentes
- C4: Ejecución y control
- C5: Verificación y calidad
- C6: Memoria y contexto
- C7: Observabilidad y evaluación
- C8: Aprendizaje adaptativo
- C9: Gobernanza

## 3. Alternativas consideradas

| Alternativa | Ventajas | Desventajas | Decisión |
|---|---|---|---|
| A: Framework monolítico nuevo | Control total, diseño limpio | Alto costo, duplicación de SYSTEM-ENGINEERING, riesgo de sobreingeniería | Rechazada |
| B: Capa delgada sobre SYSTEM-ENGINEERING | Reutiliza existentes, bajo costo, rápido de entregar | Limitado por capacidades existentes | Aceptada (base de D1) |
| C: Solo adaptadores a agentes externos | Máxima flexibilidad, sin código propio | Dependencia externa, menor control | Rechazada para D1, posible en D2+ |

## 4. Consecuencias

### Positivas
- Reutilización de agentes, skills, schemas, comandos, gates y políticas existentes de SYSTEM-ENGINEERING.
- Costo de implementación reducido (no construir desde cero).
- Integración natural con el ecosistema existente.

### Negativas
- Limitado por las capacidades existentes de SYSTEM-ENGINEERING.
- Puede requerir adaptadores para funcionalidades que SYSTEM-ENGINEERING no provee.
- Riesgo de acoplamiento con el harness inicial (OpenCode).

### Mitigaciones
- Adaptadores gobernados para otros harnesses (no modificar núcleo).
- Cada componente nuevo justifica por qué no puede reutilizar lo existente.
- Interfaces estables entre capas para permitir reemplazo futuro.

## 5. Reglas de D1 aplicables

1. Cada decisión relevante se registra como ADR con alternativas, criterios y consecuencias.
2. Toda afirmación sobre el sistema actual se apoya en evidencia de D0 (`AS_IS.md`, `GAPS.md`).
3. Se separan requisitos, restricciones, supuestos y riesgos.
4. No se implementa nada durante el diseño.
5. El propietario aprueba el diseño antes de cualquier implementación.

## 6. Relación con otros ADR

- ADR-1001: Fundación documental (Markdown-first, continuidad) — aceptada, sigue vigente.
- ADR-1003: Modelo de memoria (subordinada, no fuente de verdad) — propuesta, depende de ADR-1002.
- ADR-1004: Integración con OpenCode como harness inicial — propuesta, depende de ADR-1002.
- ADR-1005: Estrategia de producto: construir verticalmente (P0 primero) — propuesta, depende de ADR-1002.
