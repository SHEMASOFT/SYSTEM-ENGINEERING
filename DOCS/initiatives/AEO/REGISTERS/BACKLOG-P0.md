# BACKLOG-P0 — Backlog de implementación, primera entrega (D1)

| Campo | Valor |
|---|---|
| ID | BACKLOG-P0 |
| Título | Backlog de implementación para P0 (recorrido de extremo a extremo) |
| Estado | Design-Only (D1) / corrección D2 |
| Fecha | 2026-12-10 (D1); corrección 2026-12-12 |
| Autor | SHEMA-AI Coordinador (rol Planner delegado) |
| Clasificacion | DESIGN-ONLY |
| Depende de | `ARCHITECTURE/SDD-P0.md`, `ARCHITECTURE/TO_BE.md` |
| Requisitos | `REQ-0011`, `REQ-0012` |

## 1. Proposito

Definir el backlog de implementación para la primera entrega funcional (P0) de AEO, con tareas, dependencias, prioridades y criterios de aceptación. El backlog sigue la estrategia de construir verticalmente (P0 primero): entregar un recorrido completo de extremo a extremo antes de añadir capacidades avanzadas.

## 2. Tareas del backlog P0

| ID | Tarea | Descripción | Dependencias | Prioridad | Criterios de aceptación | Estado |
|---|---|---|---|---|---|---|
| P0-T1 | Validar arquitectura TO_BE con propietario | Revisar y aprobar `ARCHITECTURE/TO_BE.md` | — | High | Propietario aprueba TO_BE | Proposed |
| P0-T2 | Validar componentes C1-C9 con propietario | Revisar y aprobar `ARCHITECTURE/COMPONENTS.md` | P0-T1 | High | Propietario aprueba componentes | Proposed |
| P0-T3 | Validar flujos de ejecución P0 | Revisar y aprobar `ARCHITECTURE/FLOWS.md` | P0-T1 | High | Propietario aprueba flujos | Proposed |
| P0-T4 | Validar modelo de memoria C6 | Revisar y aprobar `ARCHITECTURE/MEMORY.md` | P0-T1 | Medium | Propietario aprueba modelo de memoria | Proposed |
| P0-T5 | Validar orquestación C3 y ejecución C4 | Revisar y aprobar `ARCHITECTURE/ORCHESTRATION.md` | P0-T2 | Medium | Propietario aprueba orquestación | Proposed |
| P0-T6 | Validar observabilidad C7 | Revisar y aprobar `ARCHITECTURE/OBSERVABILITY.md` | P0-T2 | Medium | Propietario aprueba observabilidad | Proposed |
| P0-T7 | Validar gobernanza C9 | Revisar y aprobar `ARCHITECTURE/GOVERNANCE.md` | P0-T2 | Medium | Propietario aprueba gobernanza | Proposed |
| P0-T8 | Validar integración OpenCode | Revisar y aprobar `ARCHITECTURE/INTEGRATION.md` | P0-T2 | Medium | Propietario aprueba integración | Proposed |
| P0-T9 | Ejecutar recorrido P0 de prueba (tarea simple) | Ejecutar P0 con tarea de baja complejidad | P0-T1 a P0-T8 | High | Recorrido completo ejecuta sin errores | Partial |
| P0-T10 | Verificar resultados con pruebas y revisión | Ejecutar C5 sobre resultado de P0-T9 | P0-T9 | High | Pruebas y revisión pasan | Partial |
| P0-T11 | Producir informe final verificable | Documentar resultado en `SESSIONS/` o `REGISTERS/EVIDENCE.md` | P0-T10 | High | Informe verificable existe | Partial |
| P0-T12 | Cerrar sesión P0 y conservar continuidad | Generar paquete de continuidad | P0-T11 | High | Sesión cerrada, paquete de continuidad existe | Partial |
| P0-T13 | Revisión de propietario de P0 | Propietario revisa todo el recorrido P0 | P0-T12 | High | Propietario aprueba P0 | Proposed |
| P0-T14 | Decisión sobre iniciar D2 | Propietario decide si iniciar implementación D2 | P0-T13 | High | Decisión documentada | Proposed |

El piloto D2 ejecutó un recorrido documental parcial: no completó el recorrido P0 real ni la revisión independiente. Las tareas `P0-T9` a `P0-T12` quedan `Partial`; `P0-T13` y `P0-T14` siguen `Proposed` a la espera de la decisión del propietario. Ver sección 8.

## 3. Dependencias entre tareas

```
P0-T1 --> P0-T2 --> P0-T3
            |         |
            v         v
          P0-T4   P0-T5
            |         |
            v         v
          P0-T6   P0-T7
            |         |
            v         v
          P0-T8
            |
            v
          P0-T9 --> P0-T10 --> P0-T11 --> P0-T12 --> P0-T13 --> P0-T14
```

## 4. Priorización

| Prioridad | Criterio | Tareas |
|---|---|---|
| High | Crítico para el recorrido P0 de extremo a extremo | P0-T1, P0-T2, P0-T3, P0-T9, P0-T10, P0-T11, P0-T12, P0-T13 |
| Medium | Importante pero no bloquea el recorrido mínimo | P0-T4, P0-T5, P0-T6, P0-T7, P0-T8, P0-T14 |

## 5. Estimación de esfuerzo (relativa)

| Tarea | Esfuerzo estimado | Unidades |
|---|---|---|
| P0-T1 | 1 | día |
| P0-T2 | 0.5 | día |
| P0-T3 | 0.5 | día |
| P0-T4 | 0.5 | día |
| P0-T5 | 0.5 | día |
| P0-T6 | 0.5 | día |
| P0-T7 | 0.5 | día |
| P0-T8 | 0.5 | día |
| P0-T9 | 2 | días |
| P0-T10 | 1 | día |
| P0-T11 | 0.5 | día |
| P0-T12 | 0.5 | día |
| P0-T13 | 1 | día |
| P0-T14 | 0.5 | día |

**Total estimado:** ~9 días de trabajo efectivo (distribuidos en varias sesiones).

## 6. Reglas de ejecución del backlog

| Regla | Descripción |
|---|---|
| B-1: Solo tareas autorizadas | Ninguna tarea de P0 se ejecuta sin autorización del propietario. |
| B-2: No implementar código de sistema | P0 no modifica código, agentes, skills, policies, prompts o CI de SYSTEM-ENGINEERING. |
| B-3: No escribir memoria auxiliar | P0 no usa `se memory` para escribir; usa documentos versionados en Git. |
| B-4: No commit sin autorización | Ningún commit se crea sin autorización explícita del propietario. |
| B-5: Prioridad por valor | Las tareas de mayor prioridad (High) se ejecutan antes que las de menor prioridad (Medium). |

## 7. Relación con otros documentos

| Documento | Relación |
|---|---|
| `ARCHITECTURE/SDD-P0.md` | Especificación de diseño de P0 (este backlog implementa el SDD) |
| `ARCHITECTURE/TO_BE.md` | Arquitectura objetivo (P0 es subconjunto) |
| `ARCHITECTURE/COMPONENTS.md` | Modelo lógico de componentes (P0 implementa subconjunto) |
| `ARCHITECTURE/FLOWS.md` | Flujos de ejecución (P0 sigue el flujo principal) |
| `REGISTERS/TEST-STRATEGY.md` | Estrategia de pruebas (P0-T9 a P0-T11 usan esta estrategia) |
| `REGISTERS/TASKS.md` | Registra TASK-0020 (SDD-P0) y TASK-0021 (backlog P0) como tareas de D1 |

## 8. Corrección D2 (2026-12-12)

| ID | Estado | Evidencia | Lectura |
|---|---|---|---|
| P0-T9 | Partial | `AEO-EVD-0009` | El piloto documental no completo el recorrido P0 real; no hubo delegacion real ni revision independiente. |
| P0-T10 | Partial | `AEO-EVD-0009` | La verificacion se limito a una auditoria de solo lectura; no se ejecuto C5 sobre un resultado P0 completo. |
| P0-T11 | Partial | `AEO-EVD-0009` | El informe del piloto existe, pero su afirmacion de IDs huerfanas fue desmentida y no fue aprobado. |
| P0-T12 | Partial | `AEO-EVD-0009` | El paquete de continuidad existe; la sesion D2 no se reconoce cerrada formalmente. |
| P0-T13 | Proposed | — | Revision del propietario pendiente. |
| P0-T14 | Proposed | — | Decision sobre iniciar D2 pendiente. |

No existe una tarea de corregir IDs huérfanas: la auditoría reproducible demuestra 0 IDs sin definición. La deuda real es formalizar el auditor, corregir métricas/estados y decidir sobre `6c9a87b`.

Evidencia de la corrección: `AEO-EVD-0009` cubre solo la auditoría de IDs (0 sin definición); `AEO-EVD-0010` cubre la coordinación y la revisión independiente multiagente de la corrección D2-P0.1 (CORRECTION_REVIEW=PASS; no aprueba el piloto ni el commit `6c9a87b`). Revisión final: H2-H8 resueltos; N1-N4 resueltas; la revisión PARTIAL previa queda como antecedente superado. Suite final: 1825 tests, `OK (skipped=2)`, 251.789 s, wrapper 253.394 ms, exit 0. No se declara P0 completo ni D2 cerrada; `P0.1-5`, `P0.1-8` y `P0.1-12` del informe original quedan INCUMPLIDO.

El estado del backlog se mantiene **Design-Only (D1) / corrección D2**. La implementación local de `se audit ids` se entregó como `DECLARED_SUPPORT` y se publicó en el PR #128; merge, release y despliegue no están autorizados, y `P0-T13`/`P0-T14` no se inician sin decisión del propietario. No se añaden IDs nuevos al backlog.

## 9. Propuesta D2-P0.2 - entrega funcional local completada y publicada como PR #128

**Estado:** entregada localmente (`DECLARED_SUPPORT`) y publicada como PR #128. La implementación NO se promueve a comando oficial hasta autorización del propietario.

### 9.1 Comando entregado: `se audit ids --project <ruta>`

Uso: `python SCRIPTS/se.py audit ids --project DOCS/initiatives/AEO [--json] [--report PATH] [--ref REF] [--compare-ref REF] [--fail-on-unresolved]`.

Se entrega como adaptador fino sobre el auditor existente `SCRIPTS/aeo_id_audit.py` (no se reconstruye el motor). Devuelve JSON/resumen legible, soporta `--fail-on-unresolved`, `--ref REF`, `--compare-ref REF` y `--report PATH`.

**Soporte declarado (`DECLARED_SUPPORT`)**, no registrado en `commands.json` ni en adaptadores. La alternativa standalone (`SCRIPTS/se_audit_ids.py`) no se utiliza.

### 9.2 Archivos entregados

- `SCRIPTS/se_core/cli.py` — registro del comando `audit ids`.
- `SCRIPTS/se_core/commands.py` — implementación del adaptador fino sobre `SCRIPTS/aeo_id_audit.py`.
- `TESTS/test_aeo_id_audit_cli.py` — pruebas CLI nuevas.
- `TESTS/test_cli_contract_boundary.py` — pruebas de contrato.
- `COMMANDS/README.md` — documentación del comando.

El motor de auditoría, las 22 pruebas existentes de `TESTS/test_aeo_id_audit.py`, `commands.json`, `VERSION` y los adaptadores **no se reconstruyen ni se modifican**.

### 9.3 Impacto de contrato

La vía `DECLARED_SUPPORT` no exige ADR ni VERSION para esta entrega. La futura promoción a una entrada en `COMMANDS/commands.json` (sin ID asignada) requeriría contrato gobernado con ADR + VERSION y no se inicia.

### 9.4 Roles, dependencias y evidencias

| Rol | Participación |
|---|---|
| Analyst | Registra `AEO-EVD-0012`; valida coincidencia herramienta–informe. |
| Planner | Planifica tareas, dependencias y criterios de aceptación. |
| Architect | Evalúa que C1-C9 no se elevan por esta entrega. |
| Implementer | Implementa `se audit ids` y nuevas pruebas CLI. |
| Tester | Ejecuta 73 pruebas específicas (9 nuevas + 5 frontera + 37 commands + 22 motor), suite completa 1834 tests OK, `se validate`. |
| Reviewer | `IMPLEMENTATION_REVIEW=PASS`. |
| Documentation | Documenta el comando en `COMMANDS/README.md` y actualiza registros. |

Dependencias: `TASK-0025` (decisión del propietario sobre merge del PR #128 y destino de `6c9a87b`, sigue `Blocked`), `TASK-0027` (profiles.work y ceremonia, sigue `Proposed`). Evidencia: `AEO-EVD-0009` (auditoría de IDs), `AEO-EVD-0010` (revisión independiente), `AEO-EVD-0012` (implementación local, registrada por Analyst), `AEO-EVD-0013` (publicación del PR #128).

### 9.5 Pruebas

- 9 pruebas nuevas de CLI (`TESTS/test_aeo_id_audit_cli.py`).
- 5 pruebas de frontera.
- 37 pruebas de commands.
- 22 pruebas de motor existentes (`TESTS/test_aeo_id_audit.py`) sin modificar.
- Total específicas: 73 pruebas PASS.
- `test_doc_links`, `se validate`, suite completa 1834 tests `OK (skipped=2)`, 300.010 s, exit 0.

### 9.6 Rollback local y prohibiciones

Rollback local disponible (revertir cambios en los cuatro archivos del trabajo y en `SCRIPTS/se_core` si se tocan). Prohibidos merge, release y despliegue sin autorización del propietario. El commit local de implementación `a143006` fue publicado en el PR #128; el commit de cierre documental es `ea8acd4`.

### 9.7 Publicación del PR #128 (2026-12-13)

Se realizó push autorizado de la rama `feat/adaptive-engineering-orchestrator-foundation` y se abrió el PR #128 en `SHEMASOFT/SYSTEM-ENGINEERING`:

- **PR:** #128, `open`, base `main`, head `feat/adaptive-engineering-orchestrator-foundation`, `mergeable=true`, creado 2026-12-13T00:22:48Z
- **Commits:** 7 (`c2c78b2` PRE-D0, `be854d7` D0, `ef5f4ae` D1, `6c9a87b` D2 original no autorizado, `34a90b0` corrección, `270a0f8` cierre técnico, `a143006` implementación `se audit ids`)
- **CI:** 3/3 check-runs `success` (`ubuntu-latest`, `windows-latest`, `Windows bootstrap smoke (dry-run)`); el estado combinado legacy figura `pending`
- **Reviews:** 0 registradas
- **Advertencia:** Node.js 20 declarado, ejecutado con Node.js 24 (REPORTED, no bloqueante)
- **Merge:** pendiente de decisión del propietario
- **Evidencia:** `AEO-EVD-0013`
