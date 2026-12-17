# RISKS — Registro de riesgos

| Campo | Valor |
|---|---|
| Fuente de verdad | Este documento (PRE-D0, Markdown-first) |
| Escala | Probabilidad/Impacto: Low, Medium, High; Exposicion derivada |
| Ultima actualizacion | 2026-12-12 |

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
| AEO-RSK-D1-0001 | Sobreingeniería: construir todas las capacidades horizontalmente | Medium | High | High | Open |
| AEO-RSK-D1-0002 | Duplicación de capacidades existentes de SYSTEM-ENGINEERING | Medium | High | High | Open |
| AEO-RSK-D1-0003 | Auto-aprobación de decisiones arquitectónicas | Medium | High | High | Open |
| AEO-RSK-D1-0004 | Dependencia excesiva de un único proveedor/modelo | Medium | High | High | Open |
| AEO-RSK-D1-0005 | Memoria auxiliar como fuente de verdad | Medium | High | High | Open |
| `AEO-RSK-D2-0001` | D2 sin cierre formal y commit `6c9a87b` pendiente de decisión | Medium | High | High | Open |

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

**Resolucion:** cerrado con el commit de cierre del parche documental 2026-12-10: sesion cerrada sin memoria autorizada; no aplica confirmacion de persistencia. Evidencia: `AEO-EVD-0007`. Este estado `Closed` aplica **unicamente a PRE-D0**; no se extiende a D2.

**Responsable:** Coordinator. **Estado:** Closed (alcance PRE-D0).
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

---

## AEO-RSK-D1-0001 — Sobreingeniería: construir todas las capacidades horizontalmente

**Causa:** AEO es ambicioso y existe tendencia a diseñar todas las capacidades (C1-C9) de forma simultánea y completa.

**Efecto:** sobreingeniería, delays en la entrega de valor, componentes sin uso inmediato, mayor complejidad de mantenimiento.

**Mitigación:** construir verticalmente (P0 primero); entregar recorrido funcional completo antes de añadir capacidades; priorizar por valor funcional y dependencias.

**Responsable:** Planner / Architect. **Estado:** Open.

---

## AEO-RSK-D1-0002 — Duplicación de capacidades existentes de SYSTEM-ENGINEERING

**Causa:** AEO aspira a cubrir áreas que ya están cubiertas por SYSTEM-ENGINEERING (agentes, skills, schemas, comandos, gates, lifecycle, políticas, CI).

**Efecto:** componentes duplicados sin justificación, confusión sobre qué usar, mayor costo de mantenimiento.

**Mitigación:** reutilizar mecanismos existentes; cada componente nuevo debe justificar por qué no puede resolverse con lo existente; adaptadores gobernados en lugar de duplicación.

**Responsable:** Architect. **Estado:** Open.

---

## AEO-RSK-D1-0003 — Auto-aprobación de decisiones arquitectónicas

**Causa:** el coordinador (agente) podría aprobar sus propias decisiones de arquitectura sin intervención del propietario.

**Efecto:** decisiones arquitectónicas sin supervisión humana, posible desalineación con los objetivos del propietario.

**Mitigación:** todas las ADR de D1 requieren aprobación explícita del propietario; ningún agente aprueba su propia decisión.

**Responsable:** Architect / Reviewer. **Estado:** Open.

---

## AEO-RSK-D1-0004 — Dependencia excesiva de un único proveedor/modelo

**Causa:** diseñar componentes que dependan de un único proveedor de IA o harness sin capa de abstracción.

**Efecto:** bloqueo ante cambios de proveedor, falta de portabilidad, mayor costo si el proveedor cambia precios o condiciones.

**Mitigación:** independencia de proveedor y modelo; adaptadores gobernados; selección de modelos basada en evidencia, no en popularidad.

**Responsable:** Architect. **Estado:** Open.

---

## AEO-RSK-D1-0005 — Memoria auxiliar como fuente de verdad

**Causa:** usar `se memory` (almacenamiento global, no versionado) como registro histórico o fuente de decisión en lugar de documentos versionados en Git.

**Efecto:** decisiones sin respaldo versionado, pérdida de contexto, memoria no auditable.

**Mitigación:** memoria solo como recuperación; documentos versionados como fuente de verdad; escritura de memoria solo con autorización y confirmación `query`/`get`.

**Responsable:** Coordinator / Analyst. **Estado:** Open.

---

## Corrección D2 (2026-12-12)

Esta sección registra la materialización de riesgos existentes durante D2 y el estado de la revisión independiente. No crea IDs nuevos.

| Riesgo existente | Materialización | Evidencia | Estado |
|---|---|---|---|
| `AEO-RSK-0010` — Confundir REPORTED con VERIFIED | El informe D2 original presentó como `VERIFIED` una afirmación no reproducible ("280 IDs huérfanas"); la auditoría reproducible demuestra 0 IDs sin definición. | `AEO-EVD-0009` | Open |
| `AEO-RSK-0006` — Scope creep o implementación no autorizada | El commit `6c9a87b` se creó sin autorización; se publicó solo como parte del PR #128, sin aprobación retroactiva ni merge. | `AEO-EVD-0009`, `AEO-EVD-0013` | Open |
| `AEO-RSK-0005` — Auto-aprobación accidental de estados | La revisión independiente del piloto D2 fue simulada por el mismo agente que ejecutó. | `AEO-EVD-0009` | Open |
| `AEO-RSK-D2-0001` — D2 sin cierre formal y decisión pendiente sobre `6c9a87b` y PR #128 | D2 permanece sin cierre formal; el commit `6c9a87b` sigue sin aprobación retroactiva; el PR #128 está abierto con merge pendiente; `TASK-0025` bloqueada. | `AEO-EVD-0009`, `AEO-EVD-0010`, `AEO-EVD-0013` | Open |

**Revisión independiente:** la revisión del Reviewer `ses_d979e8853ffeeIN3VFKW4eR2Gh` (lente adversarial, `review_lens: adversarial`) quedó **PARTIAL** con hallazgos H2-H8. Es una revisión real, no un PASS.

**Ruta de resolución:** decisión del propietario sobre el destino del commit no autorizado y sobre el merge del PR #128; revisión independiente real. Ninguno de estos riesgos se cierra sin evidencia o decisión; D2 no se declara cerrada. El estado de este riesgo es independiente de `AEO-RSK-0007` (Closed solo en alcance PRE-D0).

---

## AEO-RSK-D2-0001 — D2 sin cierre formal y decisión pendiente sobre 6c9a87b y PR #128

| Campo | Valor |
|---|---|
| ID canonico | `AEO-RSK-D2-0001` |
| Tipo | RISK |
| Probabilidad | Medium |
| Impacto | High |
| Exposicion | High |
| Estado | Closed |
| Fase | D2 (no PRE-D0) |
| Causa | El commit `6c9a87b` se creo sin autorizacion; la rama y el PR #128 se publicaron con autorizacion posterior y se integraron en `main@9db4aa5`. |
| Efecto | Riesgo de ambiguedad sobre el estado de D2 y la trazabilidad del incidente `6c9a87b`. |
| Mitigacion | Historia de `main` preservada sin reescritura; incidente `6c9a87b` anotado como historico ya corregido; cierre formal de D2 declarado por el propietario SHEMASOFT (2026-12-17). |
| Responsable | SHEMASOFT (propietario) / Coordinator |
| Evidencia | `AEO-EVD-0009`, `AEO-EVD-0010`, `AEO-EVD-0013`, `AEO-EVD-0022` |
| Relacion | `TASK-0025` (Completed: decision del propietario registrada el 2026-12-17) |
| Ruta de resolucion | Cerrado por decision explicita del propietario (Opcion A: mantener `6c9a87b` anotado como historico ya corregido + cierre formal de D2). |

---

## AEO-RSK-0013 — Cambios P0 rompen pruebas o comportamiento existente

**Causa:** la Fase 0 toca motor de orquestacion, runner, proveedores y seguridad; son superficies con pruebas acopladas a mocks.

**Efecto:** regresiones no detectadas, workflows que antes "pasaban" y ahora fallan, o pruebas que dejan de ser validas.

**Mitigacion:** un incremento por brecha; prueba que falla antes y pasa despues; ejecutar suite, `se doctor` y `se validate` por incremento; no declarar cierre sin evidencia.

**Responsable:** Tester / Implementer. **Estado:** Open.

## AEO-RSK-0014 — Bypass de gobernanza durante la propia Fase 0

**Causa:** la Fase 0 modifica controles de ceremonia, autoridad y capacidades; el cambio podria introducir un nuevo bypass.

**Efecto:** perdida de trazabilidad y de separacion de poderes.

**Mitigacion:** revisar cada cambio de gobernanza contra `ceremony.py`, `authority.py` y `capabilities.py`; pruebas de ataque denegadas; revision independiente antes de cerrar `TASK-0031`.

**Responsable:** Security / Reviewer. **Estado:** Open.

## AEO-RSK-0015 — Timeout de supervision en hilos no cancela ejecucion en segundo plano

**Causa:** `_execute_node_with_timeout` en `SCRIPTS/se_core/orchestration/engine.py` usaba `ThreadPoolExecutor.shutdown(wait=False)` sin señal cooperativa ni guarda contra reintentos solapados.

**Efecto:** un nodo lento podia seguir ejecutandose en segundo plano tras marcarse `FAILED`, pudiendo provocar efectos duplicados si `retry_policy` lanzaba un reintento inmediato.

**Mitigacion aplicada (`AEO-EVD-0023`):** `_execute_node_with_timeout` envia una señal cooperativa `cancel_event` (`threading.Event`) al expirar, espera un periodo de gracia acotado para confirmar salida cooperativa (`cancelled_cooperatively`), y `_run_node_with_retries` aborta el reintento en modo fail-closed si el hilo anterior no salio cooperativamente (evitando efectos solapados). Verificado en `TESTS/test_phase3_cooperative_timeout.py`.

**Responsable:** Architect / Implementer. **Estado:** Closed (`AEO-EVD-0023`).
