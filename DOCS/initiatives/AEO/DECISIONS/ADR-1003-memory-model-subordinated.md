# ADR-1003 — Modelo de memoria: subordinada, no fuente de verdad

| Campo | Valor |
|---|---|
| ID | ADR-1003 |
| Título | Modelo de memoria: subordinada, no fuente de verdad |
| Estado | Proposed (D1) |
| Fecha | 2026-12-10 |
| Autor | SHEMA-AI Coordinador (rol Architect delegado) |
| Clasificacion | DESIGN-ONLY |

## 1. Contexto

D0 identificó 17 hallazgos de memoria (`AEO-EVD-0004`, REPORTED) sobre limitaciones de `se memory`: no versionada, `--scope` no enruta, `--supersedes` no crea relaciones, `--related` no es bidireccional, `gc` puede borrar físicamente, MCP no resuelve ruta AEO, comandos pueden inicializar store global en lectura, etc.

AEO necesita un modelo de memoria que evite estos problemas y mantenga la trazabilidad en documentos versionados.

## 2. Decisión

Adoptar un modelo de **memoria subordinada** con tres capas:

1. **Memoria contextual de sesión** (`SESSIONS/`): checkpoints y recuperación de contexto, versionada en Git.
2. **Memoria canónica del proyecto** (`DOCS/initiatives/AEO/`): decisiones, diseños, evidencias, versionada en Git.
3. **Experience Memory** (`REGISTERS/`, `SESSIONS/`, `DECISIONS/`): delegaciones, resultados, errores, retrabajo, versionada en Git.

La memoria auxiliar (`se memory`, store global `PRJ-GLOBAL`) es solo para recuperación rápida, nunca fuente de verdad. No se escriben memorias sin autorización y confirmación con `query`/`get`. No se usan `--scope`, `--supersedes`, `--related` ni `gc` sin autorización.

## 3. Alternativas consideradas

| Alternativa | Ventajas | Desventajas | Decisión |
|---|---|---|---|
| A: Memoria auxiliar como fuente de verdad | Rápida, flexible | No versionada, no auditable, riesgos conocidos (17 hallazgos) | Rechazada |
| B: Memoria solo en documentos versionados | Auditable, trazable, versión en Git | Más lenta para consultas rápidas | Aceptada (base de D1) |
| C: Memoria híbrida (documentos + auxiliar con reglas estrictas) | Equilibrio entre velocidad y trazabilidad | Complejidad adicional, riesgo de uso indebido | Rechazada para D1, posible en D2+ |

## 4. Consecuencias

### Positivas
- Toda la memoria es versionada en Git y auditable.
- No hay almacenes paralelos no versionados.
- Trazabilidad completa: cada entrada de memoria vincula a decisión, tarea o evidencia.
- Evita los 17 hallazgos conocidos de memoria auxiliar.

### Negativas
- Recuperación más lenta que memoria auxiliar en memoria RAM.
- No se pueden usar `--scope`, `--supersedes`, `--related` ni `gc` sin autorización.
- Requiere disciplina para escribir en documentos en lugar de comandos de memoria rápida.

## 5. Reglas de D1 aplicables

- `REQ-0004`: Memoria auxiliar subordinada, nunca fuente de verdad.
- `MEMORY_PROTOCOL.md`: reglas de uso de memoria (no `--scope`, `--supersedes`, `--related`, `gc`; escritura solo con autorización y confirmación).
- `AEO-RSK-0002`: Memoria no versionada y limitada — mitigada por usar documentos versionados.
- `AEO-RSK-D1-0005`: Memoria auxiliar como fuente de verdad — mitigada por este ADR.

## 6. Relación con otros ADR

- ADR-1001: Fundación documental (Markdown-first) — aceptada, ADR-1003 es coherente.
- ADR-1002: Arquitectura objetivo (Engineering Control Plane) — C6 (Memoria y contexto) implementa este ADR.
- ADR-1004: Integración con OpenCode — no afecta al modelo de memoria.
