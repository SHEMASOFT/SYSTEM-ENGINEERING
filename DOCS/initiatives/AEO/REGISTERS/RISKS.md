# RISKS â€” Registro de riesgos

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
| AEO-RSK-0008 | Hallazgos de memoria no reproducibles | Medium | High | High | Open |
| AEO-RSK-0009 | Efectos secundarios no intencionados al ejecutar pruebas | Low | Medium | Medium | Open |
| AEO-RSK-0010 | Confundir REPORTED con VERIFIED | Medium | High | High | Open |
| AEO-RSK-0011 | Ampliación de alcance implícita durante el diagnóstico | Medium | High | High | Open |
| AEO-RSK-0012 | D0 se prolonga sin criterio de salida claro | Medium | Medium | Medium | Open |

## AEO-RSK-0001 â€” Deriva Markdown vs JSON

**Causa:** PRE-D0 usa Markdown; fases futuras pueden introducir registros JSON sin una regla de promocion.

**Efecto:** dos fuentes de verdad, contradicciones y trazabilidad falsa.

**Mitigacion:** `GOVERNANCE/WORKFLOW.md` define la via de promocion; si se introducen JSON, el Markdown se deriva o se declara obsoleto mediante ADR. No se duplican registros.

**Responsable:** Architect / Documentation. **Estado:** Open.

## AEO-RSK-0002 â€” Memoria no versionada y limitada

**Causa:** `MEMORY/`, `PROJECTS/*` y `.se/` estan gitignored; la auditoria reporta 17 limitaciones.

**Efecto:** perdida de contexto si se usa la memoria como archivo; decisiones sin respaldo versionado.

**Mitigacion:** memoria solo como recuperacion; documentos versionados como fuente de verdad; revalidacion en D0; no escribir memoria en PRE-D0.

**Responsable:** Coordinator / Analyst. **Estado:** Open. **Evidencia:** `AEO-EVD-0004`.

## AEO-RSK-0003 â€” Inconsistencia de `DOCS/README.md`

**Causa:** el indice afirma que el arbol publico solo contiene referencia; AEO se versiona bajo `DOCS/initiatives/`.

**Efecto:** confusion de descubribilidad y documentacion desactualizada.

**Mitigacion:** deuda registrada; cambio minimo solo con autorizacion; no modificar en Puerta B.

**Responsable:** Documentation. **Estado:** Open.

## AEO-RSK-0004 â€” Floor de version desactualizado

**Causa:** `se validate` exige que `master_system_version` coincida exactamente con `VERSION`.

**Efecto:** AEO falla validacion tras cada bump de version si no se actualiza.

**Mitigacion:** incluir AEO en el checklist de release; verificar `VERSION` antes de crear/actualizar el manifiesto; registrar evidencia.

**Responsable:** Coordinator / DevOps. **Estado:** Open.

## AEO-RSK-0005 â€” Auto-aprobacion accidental de estados

**Causa:** `se new` no bloquea todos los estados decisionales; `se update` exige `--by` solo para campos controlados.

**Efecto:** un requisito o decision puede nacer como aprobado sin intervencion humana.

**Mitigacion:** crear siempre en `Proposed`; aprobar con `se update ... --by <humano>`; revision del propietario; no usar `se new` para estados aprobados.

**Responsable:** Coordinator. **Estado:** Open.

## AEO-RSK-0006 â€” Scope creep o implementacion no autorizada

**Causa:** AEO es ambicioso y la documentacion puede deslizarse a diseno o implementacion.

**Efecto:** se adelanta D0/D1, se modifica codigo o se alteran contratos sin autorizacion.

**Mitigacion:** `SCOPE.md` y `GOVERNANCE/APPROVALS.md`; puertas; ADR-1001; revision del propietario; parada ante ampliacion.

**Responsable:** Owner / Coordinator. **Estado:** Open.

## AEO-RSK-0007 â€” Sesion no cerrada formalmente

**Causa:** no se autorizo escritura de memoria en PRE-D0; el cierre formal exige confirmacion de persistencia cuando se use memoria.

**Efecto:** la sesion inicial queda "preparada para revision" en lugar de cerrada; posible ambiguedad de continuidad.

**Mitigacion:** el paquete de continuidad y `STATUS.md` son la fuente de verdad; la memoria se escribira solo con autorizacion y confirmacion; no declarar cierre sin evidencia.

**Resolucion:** cerrado con el commit de cierre del parche documental 2026-12-10: sesion cerrada sin memoria autorizada; no aplica confirmacion de persistencia. Evidencia: `AEO-EVD-0007`.

**Responsable:** Coordinator. **Estado:** Closed.
## AEO-RSK-0008 — Hallazgos de memoria no reproducibles

**Causa:** Algunos de los 17 hallazgos de la auditoría de memoria no pueden reproducirse contra código y pruebas disponibles.

**Efecto:** Los hallazgos permanecen como REPORTED y no pueden usarse como base de cambios definitivos.

**Mitigación:** Clasificar como REPORTED o BLOCKED; revalidar si aparecen nuevos datos.

**Responsable:** Tester / Analyst. **Estado:** Open. **Evidencia:** ARCHITECTURE/AS_IS.md sección 7.

---

## AEO-RSK-0009 — Efectos secundarios no intencionados al ejecutar pruebas

**Causa:** La ejecución de pruebas durante D0 podría tener efectos secundarios en el entorno.

**Efecto:** Modificaciones no intencionadas al repositorio o al entorno de prueba.

**Mitigación:** Ejecutar solo lecturas y pruebas de solo lectura; revisar git status después de cada comando.

**Responsable:** Coordinador. **Estado:** Open.

---

## AEO-RSK-0010 — Confundir REPORTED con VERIFIED

**Causa:** Un hallazgo REPORTED podría elevarse erróneamente a VERIFIED sin reproducción independiente.

**Efecto:** Decisiones basadas en evidencia insuficiente.

**Mitigación:** Exigir reproducción independiente antes de elevar; registrar limitación.

**Responsable:** Reviewer. **Estado:** Open.

---

## AEO-RSK-0011 — Ampliación de alcance implícita durante el diagnóstico

**Causa:** D0 es diagnóstico AS-IS; existe riesgo de deslizarse a diseño o implementación.

**Efecto:** Se adelanta D1/D2, se modifica código o se alteran contratos sin autorización.

**Mitigación:** Detenerse ante cualquier sugerencia de implementación; solicitar autorización separada.

**Responsable:** Coordinador. **Estado:** Open.

---

## AEO-RSK-0012 — D0 se prolonga sin criterio de salida claro

**Causa:** Falta de criterios de salida definidos puede hacer que D0 se prolongue indefinidamente.

**Efecto:** Retraso en la transición a D1 y en la entrega de valor.

**Mitigación:** Criterios de aceptación definidos de antemano; revisión de propietario en hitos intermedios.

**Responsable:** Planner. **Estado:** Open.

