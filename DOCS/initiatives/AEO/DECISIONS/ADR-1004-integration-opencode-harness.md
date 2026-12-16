# ADR-1004 — Integración con OpenCode como harness inicial

| Campo | Valor |
|---|---|
| ID | ADR-1004 |
| Título | Integración con OpenCode como harness inicial |
| Estado | Proposed (D1) |
| Fecha | 2026-12-10 |
| Autor | SHEMA-AI Coordinador (rol Architect delegado) |
| Clasificacion | DESIGN-ONLY |

## 1. Contexto

AEO necesita un mecanismo para delegar tareas a agentes especializados. OpenCode provee `subagent` nativo con `agent`, `description`, `prompt`, `background` opcional, y contexto filtrado (`context:` prefix). SYSTEM-ENGINEERING ya tiene agentes definidos (Analyst, Architect, Implementer, Tester, Reviewer, Security, Documentation, DevOps, Planner, Explorer, General, Visual).

## 2. Decisión

Adoptar OpenCode como harness inicial de AEO, usando `subagent` nativo para delegar tareas a agentes especializados, con las siguientes reglas:

- **Contexto mínimo:** Cada subagente recibe solo las claves que declara necesitar (`context:` prefix).
- **Tareas independientes en paralelo:** Solo se ejecuta en paralelo para tareas independientes sin dependencias pendientes (`background: true`).
- **No polling:** Los resultados se entregan automáticamente; no se consulta estado activamente.
- **Un agente no aprueba su propio trabajo:** La revisión es realizada por un agente distinto (C5).

## 3. Alternativas consideradas

| Alternativa | Ventajas | Desventajas | Decisión |
|---|---|---|---|
| A: OpenCode nativo (`subagent`) | Ya disponible, integrado con OpenCode, contexto filtrado, background opcional | Limitado a OpenCode como harness | Aceptada (D1) |
| B: Adaptador a Claude Code | Acceso a Claude Code como agente | Requiere crear adaptador, nueva dependencia | Rechazada (D1), posible en D2+ |
| C: Adaptador a Codex | Acceso a Codex como agente | Requiere crear adaptador, nueva dependencia | Rechazada (D1), posible en D2+ |

## 4. Consecuencias

### Positivas
- No hay costo de integración (OpenCode ya es el entorno).
- `subagent` nativo provee contexto filtrado y background opcional.
- Agentes de SYSTEM-ENGINEERING ya están definidos y disponibles.

### Negativas
- Dependencia de OpenCode como harness inicial.
- Otros harnesses requieren adaptadores gobernados (ADR-1004 define la interfaz común, no los adaptadores individuales).

## 5. Reglas de D1 aplicables

- `ARCHITECTURE/INTEGRATION.md`: reglas I-1 a I-5 (contexto mínimo, tareas independientes en paralelo, no polling, un agente no aprueba su propio trabajo, resultados automáticos).
- `ARCHITECTURE/ORCHESTRATION.md`: reglas O-1 a O-6 (no auto-aprobación, selección por evidencia, contexto mínimo, concurrencia controlada, fallback, no auto-evaluación).
- `ARCHITECTURE/GOVERNANCE.md`: reglas G-1 a G-8 (ningún agente aprueba su propio trabajo, operaciones destructivas protegidas, etc.).

## 6. Relación con otros ADR

- ADR-1002: Arquitectura objetivo (Engineering Control Plane) — C3 (Selección y coordinación) e C4 (Ejecución y control) implementan este ADR.
- ADR-1003: Modelo de memoria — no afectado por la elección de harness.
- ADR-1005: Estrategia de producto P0 — usa OpenCode como harness para el recorrido P0.
