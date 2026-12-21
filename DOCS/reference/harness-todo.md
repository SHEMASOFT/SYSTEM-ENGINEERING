# Todo: compatibilidad de harnesses (runtimes)

Estado actual: los 7 harnesses están `IMPLEMENTED` en `DOCS/reference/adapters.md`.
Este to-do sirve para marcar, harness por harness, qué está verificado y qué falta.

## Harnesses soportados

| # | Harness | Comando | `INTEGRATIONS/<h>/README.md` | Fila en `adapters.md` | Pruebas en `TESTS/` | `se doctor` paridad | Global install |
|---|---------|---------|------------------------------|-----------------------|---------------------|---------------------|----------------|
| 1 | OpenCode | `se adapter opencode` | | | | | |
| 2 | Claude Code | `se adapter claude-code` | | | | | |
| 3 | Codex | `se adapter codex` | | | | | |
| 4 | DeepSeek | `se adapter deepseek` | | | | | |
| 5 | Pi | `se adapter pi` | | | | | |
| 6 | Hermes | `se adapter hermes` | | | | | |
| 7 | Antigravity | `se adapter antigravity` | | | | | |

## Items a verificar por harness

Marca cada casilla cuando confirmes:

1. `se adapter <harness>` corre sin errores y genera output.
2. `INTEGRATIONS/<harness>/README.md` existe, no vacío y con output/mapping/constraints.
3. `DOCS/reference/adapters.md` tiene la fila en la tabla de runtimes y en la tabla global.
4. `INTEGRATIONS/README.md` lista al harness en su tabla de adaptadores.
5. Existe al menos un test en `TESTS/` que cubre al harness.
6. `se doctor` reporta multi-runtime IR parity incluyendo ese target.
7. Si tiene directorio de usuario, su ruta global está documentada (`$VAR` o `~/...`).

## Notas

- `se adapter all` cubre: claude-code, codex, deepseek, pi. OpenCode, Hermes y Antigravity se corren explícitamente.
- `se adapter all --global` cubre los 7 targets a través de `global_adapters.SUPPORTED`.
- Cualquier harness nuevo debe pasar por `TESTS/test_adapter_docs_completeness.py` antes de considerarse completo.

## Mapeo Kanban → estados TASK → gates G0–G8

Este to-do de harnesses se ejecuta dentro del flujo de SE. Los estados de Kanban se corresponden con los estados de `TASK` y las puertas que los validan:

| Kanban | Estado TASK en SE | Puerta que lo valida | Qué sucede si falla |
|--------|-------------------|----------------------|---------------------|
| Backlog | `BACKLOG` / `DRAFT` | G0 — `init` / creación del proyecto | El proyecto no se puede inicializar |
| To Do | `TODO` | G1 — `explore` / descubrimiento | No hay reporte de descubrimiento válido |
| In Progress | `IN_PROGRESS` | G3 — `plan` → G4 — `implement` | No se puede avanzar sin plan aprobado |
| Review | `REVIEW` | G5 — `verify` → G6 — `review` | Se bloquea con ruta de resolución documentada |
| Done | `DONE` | G7 — `release` → G8 — `cerrar` | No se cierra sin evidencia de cierre persistida |

**Diferencia con Trello/Jira:** en un tablero visual arrastras la tarjeta a "Review" y ya está. En SE, `se transition` evalúa la puerta correspondiente y, si está `FAIL`, no deja avanzar. El movimiento solo ocurre con evidencia aprobada.

## Cómo usar

Marca con `[x]` cada ítem verificado. Cuando todos los harnesses tengan sus casillas, este to-do está completo.
