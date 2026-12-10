# VALIDATION — Validacion MANAGED y evidencia

| Campo | Valor |
|---|---|
| Proyecto | `PRJ-AEO` |
| Ubicacion | `DOCS/initiatives/AEO/` |
| Comando obligatorio | `python SCRIPTS/se.py validate --project DOCS/initiatives/AEO` |
| Ultima actualizacion | 2026-12-10 |

## 1. Por que validacion explicita

AEO vive bajo `DOCS/initiatives/`, fuera de `PROJECTS/`. Los comandos globales (`doctor`, busquedas cross-project, `gc`) no lo escanean. La validacion debe ejecutarse explicitamente.

## 2. Que valida

- `PROJECT.json` contra `SCHEMAS/project/project.schema.json`.
- `master_system_version` contra `VERSION` (igualdad exacta).
- `discovery.json` si existe (no existe en PRE-D0).
- Colecciones JSON existentes (`objectives/`, `requirements/`, `tasks/`, `artifacts/`, `evidence/`, `acceptances/`, `decisions/`, `releases/`, `sdds/`, `odds/`, `rdds/`, `runs/`). En PRE-D0 no hay ninguna.
- Policies de capacidad y ceremonia (`CORE/policies/ceremony.json`); sin `profiles.work` no hay exigencias SDD/RDD.
- Comprobaciones globales de schemas, agentes y dominios del repositorio.

## 3. Que no valida

- Enlaces relativos Markdown.
- Consistencia semantica de los registros Markdown.
- Que los IDs Markdown existan o no colisionen.
- Que `DOCS/README.md` enlace AEO.
- Trazabilidad `se trace` (no hay JSON de coleccion).

Esas comprobaciones son manuales y se registran como evidencia.

**Frescura:** que la validacion MANAGED registrada sea exitosa no significa que valide la semantica ni el contenido de los documentos Markdown. Un `PASS` no es una validacion integral de todos los bytes del arbol documental; solo cubre el manifiesto, los schemas y las colecciones JSON existentes.

## 4. Floor de version

`master_system_version` debe ser exactamente `VERSION` (`0.12.0` al crear AEO). Cada bump de version del Master System obliga a actualizar `PROJECT.json` o la validacion falla con `VERSION OUT OF DATE`.

Checklist de release:

1. Leer `VERSION`.
2. Actualizar `master_system_version` de AEO si cambio.
3. Ejecutar `se validate --project DOCS/initiatives/AEO`.
4. Registrar evidencia.

## 5. Efectos secundarios

- `se validate` es de solo lectura sobre AEO, pero ejecuta comprobaciones globales.
- Los comandos `se memory` pueden crear `MEMORY/` y manifiestos; no se ejecutan en PRE-D0.
- Tras validar, revisar `git status` para detectar archivos inesperados.
- Si aparece un archivo fuera de alcance, detenerse y reportarlo.

## 6. Registro de evidencia

Cada validacion debe registrar:

- Comando exacto.
- Fecha y entorno.
- Commit o base.
- Duracion.
- Resultado y salida.
- Archivos creados o modificados.
- Limitaciones.

Se registra en `REGISTERS/EVIDENCE.md` (`AEO-EVD-0002`) y se referencia desde `STATUS.md`. La re-ejecucion sobre el estado corregido se registra en `AEO-EVD-0006`.

## 7. Revision manual de enlaces

1. Extraer enlaces relativos de los documentos de AEO.
2. Verificar que cada destino existe.
3. Verificar que los IDs citados existen en los registros.
4. Registrar el resultado como evidencia.
5. No declarar PASS si hay enlaces rotos.

## 8. Criterios de aceptacion de PRE-D0

- `PROJECT.json` valida.
- `se validate` pasa.
- Documentos esenciales presentes.
- Plantillas utilizables.
- IDs sin colision.
- Fuentes de verdad definidas.
- Relaciones navegables.
- Procedimiento de apertura/cierre suficiente.
- Protocolo de memoria refleja limitaciones.
- Evidencias clasificadas.
- Sin implementacion no verificada.
- Sin cambios en datos o worktrees ajenos.
- El propietario puede revisar todo antes de publicar.

## 9. CI (propuesta, no autorizada)

Se propone un job futuro que ejecute `python SCRIPTS/se.py validate --project DOCS/initiatives/AEO` cuando un PR modifique `DOCS/initiatives/AEO/**`. No se modifica CI en PRE-D0.

## 10. Convencion de rutas portables

Los documentos de AEO no registran rutas absolutas personales. Se usan placeholders:

| Placeholder | Significado | Como se resuelve |
|---|---|---|
| `<repo-root>` | Raiz del repositorio canonico | `git rev-parse --show-toplevel` en un checkout del repo |
| `<worktree-root>` | Worktree de trabajo de AEO | `git rev-parse --show-toplevel` dentro del worktree |
| `<worktree-parent>` | Directorio que contiene los worktrees | Directorio padre de `<worktree-root>` |
| `<source-worktree>` | Worktree de origen de una comprobacion | Se identifica por rama y commit en el historial Git |

Los SHA y las referencias Git reales se conservan sin alteracion.

## 11. Semantica de `PROJECT.json.updated_at`

`PROJECT.json.updated_at` representa la **ultima modificacion del manifiesto**, no la ultima modificacion global de toda la iniciativa. Cambios en documentos Markdown no obligan a actualizarlo si el contenido del manifiesto no cambia; el estado vigente de la iniciativa vive en `STATUS.md`.
