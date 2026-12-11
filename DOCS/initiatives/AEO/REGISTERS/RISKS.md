# RISKS — Registro de riesgos

| Campo | Valor |
|---|---|
| Fuente de verdad | Este documento (PRE-D0, Markdown-first) |
| Escala | Probabilidad/Impacto: Low, Medium, High; Exposicion derivada |
| Ultima actualizacion | 2026-12-10 |

## Reglas

- Cada riesgo tiene ID canonico (`AEO-RSK-####`), probabilidad, impacto, exposicion, estado, causa, efecto, mitigacion y responsable.
- En este registro compacto, probabilidad, impacto y exposicion se declaran en el resumen; causa, efecto, mitigacion y responsable en la ficha del riesgo.
- Un riesgo no se cierra sin evidencia o decision.
- Los riesgos aceptados se documentan; no se ocultan.
- Los registros de este documento son compactos; los campos ampliados (plan de contingencia, criterio de cierre, historial) se describen en `../TEMPLATES/README.md`.

## Resumen

| ID | Riesgo | Prob. | Impacto | Exposicion | Estado |
|---|---|---|---|---|---|
| `AEO-RSK-0001` | Deriva entre registros Markdown y futuros JSON | Medium | High | High | Open |
| `AEO-RSK-0002` | Memoria no versionada con limitaciones conocidas | High | High | High | Open |
| `AEO-RSK-0003` | Inconsistencia de `DOCS/README.md` | High | Low | Medium | Open |
| `AEO-RSK-0004` | Floor de version desactualizado al subir `VERSION` | Medium | Medium | Medium | Open |
| `AEO-RSK-0005` | Auto-aprobacion accidental de estados | Medium | High | High | Open |
| `AEO-RSK-0006` | Scope creep o implementacion no autorizada | Medium | High | High | Open |
| `AEO-RSK-0007` | Sesion no cerrada formalmente por falta de memoria | Medium | Medium | Medium | Closed |

## AEO-RSK-0001 — Deriva Markdown vs JSON

**Causa:** PRE-D0 usa Markdown; fases futuras pueden introducir registros JSON sin una regla de promocion.

**Efecto:** dos fuentes de verdad, contradicciones y trazabilidad falsa.

**Mitigacion:** `GOVERNANCE/WORKFLOW.md` define la via de promocion; si se introducen JSON, el Markdown se deriva o se declara obsoleto mediante ADR. No se duplican registros.

**Responsable:** Architect / Documentation. **Estado:** Open.

## AEO-RSK-0002 — Memoria no versionada y limitada

**Causa:** `MEMORY/`, `PROJECTS/*` y `.se/` estan gitignored; la auditoria reporta 17 limitaciones.

**Efecto:** perdida de contexto si se usa la memoria como archivo; decisiones sin respaldo versionado.

**Mitigacion:** memoria solo como recuperacion; documentos versionados como fuente de verdad; revalidacion en D0; no escribir memoria en PRE-D0.

**Responsable:** Coordinator / Analyst. **Estado:** Open. **Evidencia:** `AEO-EVD-0004`.

## AEO-RSK-0003 — Inconsistencia de `DOCS/README.md`

**Causa:** el indice afirma que el arbol publico solo contiene referencia; AEO se versiona bajo `DOCS/initiatives/`.

**Efecto:** confusion de descubribilidad y documentacion desactualizada.

**Mitigacion:** deuda registrada; cambio minimo solo con autorizacion; no modificar en Puerta B.

**Responsable:** Documentation. **Estado:** Open.

## AEO-RSK-0004 — Floor de version desactualizado

**Causa:** `se validate` exige que `master_system_version` coincida exactamente con `VERSION`.

**Efecto:** AEO falla validacion tras cada bump de version si no se actualiza.

**Mitigacion:** incluir AEO en el checklist de release; verificar `VERSION` antes de crear/actualizar el manifiesto; registrar evidencia.

**Responsable:** Coordinator / DevOps. **Estado:** Open.

## AEO-RSK-0005 — Auto-aprobacion accidental de estados

**Causa:** `se new` no bloquea todos los estados decisionales; `se update` exige `--by` solo para campos controlados.

**Efecto:** un requisito o decision puede nacer como aprobado sin intervencion humana.

**Mitigacion:** crear siempre en `Proposed`; aprobar con `se update ... --by <humano>`; revision del propietario; no usar `se new` para estados aprobados.

**Responsable:** Coordinator. **Estado:** Open.

## AEO-RSK-0006 — Scope creep o implementacion no autorizada

**Causa:** AEO es ambicioso y la documentacion puede deslizarse a diseno o implementacion.

**Efecto:** se adelanta D0/D1, se modifica codigo o se alteran contratos sin autorizacion.

**Mitigacion:** `SCOPE.md` y `GOVERNANCE/APPROVALS.md`; puertas; ADR-1001; revision del propietario; parada ante ampliacion.

**Responsable:** Owner / Coordinator. **Estado:** Open.

## AEO-RSK-0007 — Sesion no cerrada formalmente

**Causa:** no se autorizo escritura de memoria en PRE-D0; el cierre formal exige confirmacion de persistencia cuando se use memoria.

**Efecto:** la sesion inicial queda "preparada para revision" en lugar de cerrada; posible ambiguedad de continuidad.

**Mitigacion:** el paquete de continuidad y `STATUS.md` son la fuente de verdad; la memoria se escribira solo con autorizacion y confirmacion; no declarar cierre sin evidencia.

**Resolucion:** cerrado con el commit de cierre del parche documental 2026-12-10: sesion cerrada sin memoria autorizada; no aplica confirmacion de persistencia. Evidencia: `AEO-EVD-0007`.

**Responsable:** Coordinator. **Estado:** Closed.
