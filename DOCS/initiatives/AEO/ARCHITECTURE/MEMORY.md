# MEMORY — Modelo de contexto y memoria (D1)

| Campo | Valor |
|---|---|
| Estado | **DESIGN-ONLY** — propuesta de diseño, no implementada |
| Fase | D1 — diseno objetivo |
| Ultima actualizacion | 2026-12-11 |
| Clasificacion | DESIGN-ONLY |

## 1. Proposito

Definir el modelo de memoria de AEO con tres capas claramente separadas: memoria contextual de sesión, memoria canónica del proyecto y Experience Memory. Establecer reglas de recuperación, deduplicación, retención y trazabilidad.

## 2. Capas de memoria

| Capa | Propósito | Almacenamiento | Persistencia | Escritura autorizada |
|---|---|---|---|---|
| Memoria contextual de sesión | Checkpoints y recuperación de contexto por sesión | `SESSIONS/`, checkpoints | Versionado en Git | No (documento versionado) |
| Memoria canónica del proyecto | Decisiones, diseños, evidencias del proyecto | `DOCS/initiatives/AEO/` | Versionado en Git | No (documento versionado) |
| Experience Memory | Delegaciones, agentes, decisiones, resultados, errores, retrabajo | `REGISTERS/`, `SESSIONS/`, `DECISIONS/` | Versionado en Git | No (documento versionado) |
| Memoria auxiliar (`se memory`) | Recuperación rápida, punteros | Store global `PRJ-GLOBAL` | No versionado | Sí (solo con autorización y confirmación) |

## 3. Reglas de memoria

### R-1: Memoria subordinada

La memoria persistente solo puede usarse como recuperación y referencia; nunca como fuente de verdad ni archivo histórico (`REQ-0004`, `MEMORY_PROTOCOL.md`).

### R-2: No escritura sin autorización

No se escriben memorias sin autorización y confirmación con `query`/`get` (`MEMORY_PROTOCOL.md` regla 46).

### R-3: No flags prohibidos

No se usan `--scope`, `--supersedes`, `--related` ni `gc` sin autorización (`MEMORY_PROTOCOL.md` reglas 40-43).

### R-4: Sin almacenes paralelos

No se crean almacenes de memoria paralelos sin necesidad demostrada. `MEMORY/`, `PROJECTS/*` y `.se/` están gitignored y no son fuente de verdad.

### R-5: Deduplicación y retención

Se evitan duplicados en la Experience Memory y se define una política de retención para no crecer indefinidamente.

### R-6: Trazabilidad

Cada entrada de memoria vincula a la decisión, tarea o evidencia que la originó, permitiendo trazabilidad completa.

## 4. Flujo de recuperación contextual

```
[Consulta de contexto] --> [Buscar en sesión actual] --> [Buscar en memoria canónica] --> [Buscar en Experience Memory] --> [Retornar contexto mínimo suficiente]
```

La recuperación busca primero en la sesión actual, luego en la memoria canónica del proyecto, y finalmente en Experience Memory, retornando solo el contexto mínimo suficiente para reducir tokens.

## 5. Relación con registros existentes

| Registro | Contenido | Rol en memoria |
|---|---|---|
| `SESSIONS/` | Sesiones, paquetes de continuidad | Memoria contextual de sesión |
| `DOCS/initiatives/AEO/` | Documentos de arquitectura, decisiones, requisitos | Memoria canónica del proyecto |
| `REGISTERS/` | Requisitos, tareas, riesgos, evidencias, trazabilidad | Experience Memory (parte) |
| `DECISIONS/` | ADRs, decisiones arquitectónicas | Experience Memory (parte) |
| `MEMORY/` (gitignored) | Memoria auxiliar `se memory` | Solo recuperación, no fuente de verdad |

## 6. Limitaciones conocidas

- La memoria auxiliar (`se memory`) no es versionada y tiene limitaciones conocidas (17 hallazgos de `AEO-EVD-0004`; `AEO-EVD-0008` registra una escritura no autorizada durante PRE-D0).
- El MCP de memoria no resuelve correctamente la ruta de proyecto AEO bajo `DOCS/initiatives/`; es una manifestación de `AEO-RSK-0002` (memoria no versionada y limitada).
- Los comandos de memoria pueden inicializar el store global aunque la operación sea de lectura; también es una manifestación de `AEO-RSK-0002`.
