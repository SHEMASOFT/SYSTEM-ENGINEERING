# MEMORY_PROTOCOL — Uso de memoria auxiliar

| Campo | Valor |
|---|---|
| Alcance | AEO |
| Principio | La memoria es recuperacion, no fuente de verdad |
| Estado en PRE-D0 | Sin escrituras autorizadas |
| Ultima actualizacion | 2026-12-10 |

## 1. Principio

La documentacion versionada conserva el detalle y el historial. La memoria persistente solo almacena resumenes compactos y punteros para recuperacion rapida. Nunca sustituye un documento versionado.

## 2. Limitaciones conocidas (REPORTED; revalidar en D0)

1. `--scope` no enruta ni filtra stores; se guarda e indexa como dato.
2. `--supersedes` en `memory add` se acepta pero no crea la relacion.
3. `--related` en `memory add` no crea una relacion bidireccional validada.
4. `update`, `link`, `supersede` y `gc` no emiten eventos propios en el ledger actual.
5. `gc` puede borrar fisicamente; no es una operacion aprobada para AEO.
6. El MCP de memoria no resuelve correctamente la ruta de AEO bajo `DOCS/initiatives/`.
7. Los comandos de memoria pueden inicializar el store global y escribir manifiestos aunque la operacion sea de lectura.
8. `memory get` requiere `--project` para resolver el registro.
9. Los tags pueden actualizarse durante operaciones por `topic_key`.
10. La validacion MANAGED exige metadatos y version maestra coherentes.
11. `query.schema.json` tiene posibles diferencias de cobertura.
12. `result.schema.json` tiene posibles diferencias respecto al engine.
13. Los builders de auditoria pueden carecer de integracion.
14. `memory_search`/`memory_save` de MCP tienen limitaciones de parametros.
15. Conflictos de `memory add` pueden producir errores en salida humana.
16. Un test de lock podria referirse a una ruta antigua.
17. `ttl_days` no esta completamente expuesto o actualizado en CLI/engine.

Estas limitaciones se conservan como `REPORTED` hasta su revalidacion en D0 (`AEO-EVD-0004`, `AEO-TASK-0007`).

## 3. Reglas obligatorias

- Usar CLI, no MCP, mientras exista la limitacion de ruta.
- Especificar siempre `--project DOCS/initiatives/AEO`.
- No usar `--scope`.
- No usar `--supersedes` en `memory add`.
- No usar `--related` en `memory add`; usar `se memory link` despues de crear.
- No ejecutar `gc`.
- Pasar tags explicitos en cada operacion que pueda actualizar un registro.
- Confirmar persistencia con `query` y `get`, siempre con `--project`.
- No asumir que una lectura carece de efectos secundarios.
- Usar `topic_key` para upsert de registros estables, no para sustituir el historial de sesiones.

## 4. Convencion de `topic_key`

| Uso | Clave |
|---|---|
| Sesion | `aeo-session-AEO-SES-0001` (unica por sesion) |
| Estado vigente | `aeo-current-status` (resumen actualizable) |
| Decision | `aeo-decision-ADR-1001` |
| Riesgo | `aeo-risk-AEO-RSK-0001` |
| Investigacion | `aeo-research-AEO-RES-0001` |
| Checkpoint | `aeo-checkpoint-PRE-D0` |

No usar una sola clave para todas las sesiones. El estado vigente no es historial.

## 5. Primera escritura (cuando se autorice)

Antes del primer comando:

1. Comprobar existencia y ubicacion del store global.
2. Registrar su estado y archivos existentes.
3. Identificar el directorio exacto de memoria de AEO.
4. Confirmar que la resolucion del proyecto no afecta stores ajenos.
5. Comprobar que archivos se crearan o actualizaran.
6. Determinar si quedan excluidos del versionado.

Si el efecto lateral no esta claro, no ejecutar. No modificar memorias ajenas.

## 6. Confirmacion

Una operacion no se considera persistida solo por `exit 0`. Confirmar con:

- `query` filtrado por proyecto y tipo.
- `get` del ID concreto con `--project`.
- Comprobacion de contenido, estado y `topic_key`.
- Verificacion de que no se creo o altero otro store.

Si falla o no se puede confirmar, clasificar como `BLOCKED` y no declarar cierre. Los documentos versionados permanecen intactos.

## 7. Que guardar y que no

**Guardar:** resumen de decision con puntero al ADR; resumen de arquitectura con puntero; hallazgo de investigacion con puntero; resultado de verificacion con ID de evidencia; checkpoint; cierre de sesion; restriccion; capacidad; prompt reutilizable.

**No guardar:** documentos completos, secretos, logs crudos, pruebas no ejecutadas, propuestas presentadas como implementacion, duplicados.

## 8. Estado en PRE-D0

No se han ejecutado comandos `se memory` ni escrituras. La sesion inicial queda preparada para revision; no se declara cierre formal porque no se autorizo memoria ni se confirmo persistencia.
