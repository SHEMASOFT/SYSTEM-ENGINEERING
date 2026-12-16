# AEO — Evaluación de capacidades C1-C9 con evidencia observable

| Campo | Valor |
|---|---|
| Iniciativa | AEO — Adaptive Engineering Orchestrator |
| Documento | Evaluación de C1-C9: diseño frente a implementación |
| Fecha | 2026-12-12 |
| Evaluador | Subagente Architect (corrección D2) |
| Base observada | `HEAD publicado = a14300664821153504a4202dd3115f891cbbcb27` (PR #128, `AEO-EVD-0013`); `270a0f8` cierre técnico y `34a90b0` corrección; `6c9a87b06b7ef5e2123a9704f72fb7ba5dc98c4a` solo commit original D2 no autorizado; implementación `se audit ids` como DECLARED_SUPPORT con `AEO-EVD-0012` (Analyst), `AEO-EVD-0013` (publicación) y `AEO-SES-D2-0002` (Documentation), `TASK-0028` Completed; `CORRECTION_REVIEW=PASS`, `IMPLEMENTATION_REVIEW=PASS`, `FORMAL_CLOSURE=BLOCKED`; suite completa coordinador: 1834 tests, OK (skipped=2), 300.010 s; auditor 122 IDs / 118+4 / 0 sin definición (snapshot `34a90b0`) y 129 IDs vigentes 2026-12-13; doc_links 5/5; validate PASS 2.105 ms; `D2` no cerrada |
| Clasificación | Evaluación documental — no es implementación ni aprobación |
| Autorización | Crear solo este documento; sin commit, push, merge ni `se memory` |

## 1. Propósito y método

### 1.1 Pregunta

Determinar qué capacidades C1-C9 de AEO están realmente demostradas con evidencia observable, distinguiendo el diseño de la implementación. Un documento de diseño no acredita una capacidad: como máximo la clasifica como `DESIGN-ONLY` o, si un piloto ejerció una parte, como `PARTIAL`.

### 1.2 Evidencia aceptada

1. Estado Git y commits del worktree: `git log`, `git show --stat`, `git diff --name-status`.
2. Documentos canónicos en Git, citados con `archivo:línea`.
3. Ejecución de solo lectura del auditor `SCRIPTS/aeo_id_audit.py`, con código de salida y resumen JSON.
4. `AEO-EVD-0009` (`REGISTERS/EVIDENCE.md:33,340-378`): auditoría reproducible de IDs, `VERIFIED`, 0 sin definición. Alcance limitado a esa auditoría; no identifica subagentes, prompts ni revisor independiente.
5. `AEO-EVD-0010` (`REGISTERS/EVIDENCE.md:34,383-416`): delegación multiagente real y revisión independiente de la corrección D2-P0.1, `VERIFIED / BLOCKED`. Cita sessionIDs de subagentes reales y del revisor adversarial `ses_d979e8853ffeeIN3VFKW4eR2Gh`; primera revisión `PARTIAL` (H2-H8), segunda revisión `PARTIAL` solo N1-N4, revisión final `CORRECTION_REVIEW=PASS` tras resolverlos. La etiqueta `PARTIAL` del registro refleja el estado previo; la revisión local no falló.
6. `AEO-EVD-0012` (Analyst) y `AEO-SES-D2-0002` (Documentation): implementación funcional real del comando `se audit ids` (adaptador fino sobre el motor existente `SCRIPTS/aeo_id_audit.py`, sin reconstruirlo), registrada como DECLARED_SUPPORT en el CLI (no contrato gobernado), con `TASK-0028` Completed y 9 pruebas nuevas; 73 pruebas específicas PASS; suite completa 1834 OK (skipped=2), 300.010 s; `IMPLEMENTATION_REVIEW=PASS`. Commit de implementación pendiente; `commands.json`/`VERSION`/adaptadores intactos; futura promoción a una entrada en `COMMANDS/commands.json` (sin ID asignada) con ADR + `VERSION` no iniciada.
6. Afirmaciones de sesión o continuidad solo cuando están corroboradas por un artefacto. Las no corroboradas se tratan como `REPORTED`, según `REGISTERS/EVIDENCE.md:6,16`.

### 1.3 Evidencia no aceptada

1. Documentos `DESIGN-ONLY` como prueba de implementación (`ARCHITECTURE/TO_BE.md:9`, `ARCHITECTURE/SDD-P0.md:10`, `ARCHITECTURE/COMPONENTS.md:5`).
2. Etiquetas `VERIFIED` de una sesión sin artefacto reproducible que las respalde.
3. La afirmación de «280 IDs huérfanas»: el auditor reproducible encuentra 0 IDs sin definición (`REGISTERS/ID-AUDIT.md:34,37,66`). Refutada por `AEO-EVD-0009`.
4. La separación de roles simulada dentro de un mismo agente como revisión independiente del piloto ORIGINAL (`SESSIONS/AEO-SES-D2-0001.md:229-233`). Eso pertenece al piloto original; la corrección actual sí tuvo revisión independiente real, aunque con veredicto `PARTIAL`.
5. `AEO-EVD-0009` como prueba de revisión independiente: su detalle documenta la auditoría de IDs, no un informe de revisión. No usarla como prueba de revisión; para eso corresponde `AEO-EVD-0010`.
6. Que todos los agentes usaron Nemotron: el Tester inicial (`ses_d97b46469ffeJKswVHW3hgO4g6`) fue anterior a la directiva Nemotron; solo se afirma reanudación posterior con ese modelo (`REGISTERS/EVIDENCE.md:402-403`).

### 1.4 Procedimiento

1. Fijar la base observada: `HEAD = 34a90b0`, D1 `ef5f4ae`, y estado del worktree.
2. Leer la definición de C1-C9 en `ARCHITECTURE/TO_BE.md:44-134` y su modelo lógico en `ARCHITECTURE/COMPONENTS.md:14-129`.
3. Leer el alcance P0 en `ARCHITECTURE/SDD-P0.md:22-34` y los criterios `P0-1..P0-8` en `:99-108`.
4. Leer el piloto D2, su corrección y su continuidad; extraer cada afirmación y contrastarla con un artefacto.
5. Ejecutar el auditor en modo JSON y `--fail-on-unresolved`; registrar código de salida y conteos.
6. Clasificar cada C con un único estado de la lista permitida y anotar la evidencia que falta para `VERIFIED`.

### 1.5 Semántica de estados

| Estado | Significado en esta evaluación |
|---|---|
| `VERIFIED` | La capacidad se ejerció de extremo a extremo y existe evidencia reproducible, incluida verificación independiente cuando aplica. |
| `PARTIAL` | Algunos componentes se ejercieron o son observables, pero faltan artefactos, cobertura o verificación independiente; no se puede afirmar la capacidad completa. |
| `DESIGN-ONLY` | Solo existe diseño; no hay ejecución real de la capacidad en el alcance evaluado. |
| `NOT IMPLEMENTED` | No hay implementación ni evidencia de ejecución; en este caso, la capacidad está fuera del alcance de P0. |
| `BLOCKED` | No se puede verificar por un impedimento documentado: decisión pendiente del propietario, incumplimiento de autorización o contradicción no resuelta. |

### 1.6 Limitaciones de esta evaluación

- Es una revisión estática de documentos y del estado Git; no reejecuta el piloto.
- El worktree está en movimiento: la corrección D2 modifica sesiones, registros y estado mientras se redacta este informe. Los números de línea corresponden al estado observado el 2026-12-12.
- `AEO-EVD-0009` ya está registrada, pero su detalle cubre la auditoría de IDs; no acredita por sí sola la delegación ni la revisión independiente que la sesión le atribuye.
- El informe `REGISTERS/ID-AUDIT.md` es un snapshot generado por otro agente; sus cifras pueden variar al añadir documentos o IDs. La fuente reproducible es el comando, no una cifra congelada (`REGISTERS/EVIDENCE.md:375`).

## 2. Evaluación C1-C9

| Componente | Definición (TO_BE:línea) | Estado | Evidencia observable | Qué falta para VERIFIED |
|---|---|---|---|---|
| C1 — Comprensión y discovery | `ARCHITECTURE/TO_BE.md:44-51` | `PARTIAL` | `SESSIONS/AEO-SES-D2-0001.md:59-69` define objetivo, tarea, alcance, exclusiones y criterios; `:107-116` registra autorizaciones y límites. La corrección marca `P0.1-1` como `VERIFIED` y `P0.1-2` como `PARTIAL` (`:183-184`); `:139` deja la producción de «información faltante» como acción futura, sin salida. | Artefacto de intake con intención, contexto, alcance, exclusiones, supuestos, restricciones, riesgos, criterios y lista explícita de información faltante con impacto y responsable; evidencia de que los faltantes se resolvieron o escalaron. |
| C2 — Planificación y descomposición | `ARCHITECTURE/TO_BE.md:53-60` | `PARTIAL` | `SESSIONS/AEO-SES-D2-0001.md:185` marca `P0.1-3` como `PARTIAL` y afirma que no hay plan con dependencias registrado; las «B.1-B.5» no están respaldadas por el documento. `:69` aclara que `P0.1-*` es una lista local, no criterios del SDD; `:27` corrige la referencia falsa a `P0.1-1..P0.1-10`. | Plan versionado con IDs de tarea, dependencias, orden, criterios de aceptación, nivel de ceremonia y riesgo, y vínculo explícito a P0.1-3; mapeo verificable a `P0-1..P0-8` de `ARCHITECTURE/SDD-P0.md:99-108`. |
| C3 — Selección y coordinación de agentes | `ARCHITECTURE/TO_BE.md:62-71` | `PARTIAL` (solo corrección actual; el piloto original sigue `DESIGN-ONLY`) | `ARCHITECTURE/TO_BE.md:62-71` y `ARCHITECTURE/COMPONENTS.md:38-48` son diseño. Piloto original: un solo agente simuló roles, sin delegación (`SESSIONS/AEO-SES-D2-0001.md:229-233`). Corrección actual: selección y delegación real identificables, con `AEO-EVD-0010` (`REGISTERS/EVIDENCE.md:383-416`) y sessionIDs de subagentes (`ses_d97b46469ffeJKswVHW3hgO4g6` Tester, `ses_d97b464a6ffePynELHOo0yp2R7` Documentation, `ses_d97b464a5ffet8vRptAQGyxtdC` Planner, `ses_d97b464a2ffddVmnKqUNN0RJSz` Analyst, `ses_d97b46467ffekqiUH5rtJ3Lt6I` Architect, `ses_d97a1261dffejvNKZbPo1srtbD` Implementer). Evidencia funcional adicional: comando `se audit ids` implementado (`AEO-EVD-0012`, `AEO-SES-D2-0002`, `TASK-0028` Completed) como DECLARED_SUPPORT del CLI; suite 1834 OK (skipped=2), 300.010 s; `IMPLEMENTATION_REVIEW=PASS`. No es `VERIFIED`: falta recorrido completo aprobado y cierre de D2; la implementación del comando no reclasifica `P0.1-5/8/12`. | Recorrido completo aprobado, cierre formal de D2, informe final verificable y autorización del propietario para publicar. |
| C4 — Ejecución y control | `ARCHITECTURE/TO_BE.md:73-82` | `PARTIAL` | Piloto original: comandos de solo lectura ejecutados sin delegación real (`SESSIONS/AEO-SES-D2-0001.md:141-152`). Corrección actual: delegación real identificable con `AEO-EVD-0010` (`REGISTERS/EVIDENCE.md:383-416`) y sessionIDs de subagentes (`ses_d97b46469ffeJKswVHW3hgO4g6` Tester, `ses_d97b464a6ffePynELHOo0yp2R7` Documentation, `ses_d97b464a5ffet8vRptAQGyxtdC` Planner, `ses_d97b464a2ffddVmnKqUNN0RJSz` Analyst, `ses_d97b46467ffekqiUH5rtJ3Lt6I` Architect, `ses_d97a1261dffejvNKZbPo1srtbD` Implementer). Evidencia funcional adicional: `se audit ids` ejecutable con salida JSON/texto, códigos de salida 0/1/2, `--fail-on-unresolved`, `--report` y `--ref`/`--compare-ref` (AEO-EVD-0012, `REGISTERS/EVIDENCE.md:383-416`); no hay contradicción con `AEO-EVD-0010`: la delegación real existe, pero la capacidad completa no está verificada. Sigue `PARTIAL` por falta de traza completa por tarea, checkpoints, handoffs y cierre formal de D2. | Traza de ejecución delegada por tarea: estado, checkpoint, handoff, reintentos y consumo; cierre formal de D2; informe final verificable. |
| C5 — Verificación y calidad | `ARCHITECTURE/TO_BE.md:84-92` | `PARTIAL` | Piloto original: revisión del mismo ejecutor, no independiente, `P0.1-8` `INCUMPLIDO` (`SESSIONS/AEO-SES-D2-0001.md:156,163,175,190`). Corrección actual: revisión independiente real con `ses_d979e8853ffeeIN3VFKW4eR2Gh` (lente adversarial); primera revisión `PARTIAL` con hallazgos H2-H8, segunda revisión `PARTIAL` solo con N1-N4, revisión final `CORRECTION_REVIEW=PASS` tras resolverlos. Suite final: 1834 tests, OK (skipped=2), 300.010 s; auditor 122 IDs / 118+4 / 0 sin definición; doc_links 5/5; validate PASS 2.105 ms; `IMPLEMENTATION_REVIEW=PASS` (`REGISTERS/EVIDENCE.md:383-416,405`; `REGISTERS/RISKS.md:242`). Evidencia funcional adicional: `se audit ids` verificado con 73 pruebas específicas PASS y auditoría reproducible de IDs (`AEO-EVD-0012`, `REGISTERS/EVIDENCE.md:340-378`). `AEO-EVD-0009` no se usa como prueba de revisión: solo acredita auditoría de IDs; `AEO-EVD-0010` es la evidencia actual de delegación y revisión. C5 sigue `PARTIAL` como capacidad P0 porque falta recorrido completo aprobado y cierre de D2, no porque la revisión local haya fallado. | Recorrido completo aprobado, cierre formal de D2, informe de revisión independiente aprobado por revisor distinto del ejecutor, decisión del propietario sobre `6c9a87b` para elevar a `VERIFIED`. |
| C6 — Memoria y contexto | `ARCHITECTURE/TO_BE.md:94-103` | `PARTIAL` | Documentos canónicos versionados y paquete de continuidad existen. La continuidad reconoce el commit `6c9a87b` como existente y no autorizado (`SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:25,124,133`) y espera ese HEAD (`:166`). No se usó memoria auxiliar. Etiquetar `AEO-EVD-0009` como delegación/revisión excede su contenido (solo auditoría de IDs); para delegación/revisión corresponde `AEO-EVD-0010`. | Continuidad consistente con HEAD y commits reales, recuperación contextual evidenciada, política de memoria aplicada y etiquetas de evidencia ajustadas a su contenido real; sin contradicciones entre sesión, continuidad y `EVIDENCE.md`. |
| C7 — Observabilidad y evaluación | `ARCHITECTURE/TO_BE.md:105-114` | `PARTIAL` | `SESSIONS/AEO-SES-D2-0001.md:141-152` registra comandos y resultados, pero sin timestamps, códigos de salida por paso ni traza estructurada. `REGISTERS/EVIDENCE.md:350-366` añade comandos y duración de `se validate` (7.651 ms); `REGISTERS/ID-AUDIT.md:51-67` aporta conteos reproducibles (55 archivos, 116 IDs, 0 sin definición en el snapshot). Evidencia funcional adicional: `se audit ids` es comando observable con salida JSON (`se.report/1`) y texto, códigos de salida 0/1/2 (proyecto inexistente, referencia inválida, UNRESOLVED con/sin `--fail-on-unresolved`), métricas 122 IDs / 0 sin definición, doc_links 5/5, validate PASS (`REGISTERS/EVIDENCE.md:383-416`). Sigue `PARTIAL` por falta de traza estructurada por paso de ejecución delegada y comparación plan-ejecución completa. | Traza estructurada por paso (comando, código de salida, duración, artefacto, actor), métricas reproducibles y comparación plan-ejecución; `ID-AUDIT` registrado como evidencia con comando y código de salida. |
| C8 — Aprendizaje adaptativo | `ARCHITECTURE/TO_BE.md:116-124` | `NOT IMPLEMENTED` | `ARCHITECTURE/SDD-P0.md:33` excluye C8 de P0 y lo difiere a P1. `ARCHITECTURE/TO_BE.md:116-124` y `ARCHITECTURE/COMPONENTS.md:107-116` son diseño. No hay ejecución ni evidencia. | No aplica a P0. Para P1: alcance autorizado, ejecución y evidencia. Para esta evaluación permanece `NOT IMPLEMENTED`. |
| C9 — Gobernanza | `ARCHITECTURE/TO_BE.md:126-134` | `BLOCKED` | Matriz de permisos en diseño (`ARCHITECTURE/TO_BE.md:202-219`, `GOVERNANCE/APPROVALS.md:27-46`). Commit `6c9a87b` existe sin autorización retroactiva; fue incluido en la rama publicada y en el PR #128, sin merge; `P0.1-12` `INCUMPLIDO` (`SESSIONS/AEO-SES-D2-0001.md:52,194`; continuidad `:25,124,133`). Decisión del propietario pendiente; `D2` sin cierre formal. `AEO-EVD-0013` verifica la publicación del PR #128 (7 commits, CI 3/3 PASS, 0 reviews); la aprobación del propietario sobre `6c9a87b` y el merge siguen `BLOCKED`. Riesgo `AEO-RSK-D2-0001` (`REGISTERS/RISKS.md:38,248-258`), independiente de `AEO-RSK-0007` (Closed solo en alcance PRE-D0). | Decisión del propietario sobre el destino de `6c9a87b` (mantener, revertir o anotar) y el merge del PR #128, cierre formal de D2, evidencia de separación recomendación-autorización y de aplicación de permisos, y trazabilidad de la decisión. Sin eso no puede elevarse. |

**Lectura de la tabla:** `BLOCKED` en C9 no significa que la matriz no exista; significa que su verificación está impedida por la decisión pendiente y por el incumplimiento documentado. Ninguna fila alcanza `VERIFIED`. El piloto ORIGINAL mantiene C3 sin delegación real, C5 sin revisión independiente y `P0.1-5`/`P0.1-8`/`P0.1-12` como `INCUMPLIDO` (`SESSIONS/AEO-SES-D2-0001.md:229-233,156,163,175,190`); `AEO-EVD-0010` no los reclasifica ni aprueba el commit `6c9a87b` (`REGISTERS/EVIDENCE.md:411`). En la corrección actual, C3 pasa a `PARTIAL` porque hay selección y delegación real identificable con `AEO-EVD-0010` y sessionIDs de subagentes, pero sin recorrido completo aprobado ni cierre; C5 sigue `PARTIAL` como capacidad P0 porque falta recorrido completo aprobado y cierre de D2, no porque la revisión local haya fallado (la revisión final es `CORRECTION_REVIEW=PASS` tras resolver N1-N4). La implementación funcional `se audit ids` (AEO-EVD-0012, `TASK-0028` Completed, suite 1834 OK, `IMPLEMENTATION_REVIEW=PASS`) aporta evidencia observable en C3, C4, C5 y C7, pero no eleva ningún estado a `VERIFIED`: el recorrido P0 aprobado y el cierre formal de D2 siguen faltando, y `P0.1-5/8/12` permanecen `INCUMPLIDO`.

## 3. Resumen de conteos por estado

| Estado | Componentes | Total |
|---|---|---:|
| `VERIFIED` | — | 0 |
| `PARTIAL` | C1, C2, C3, C4, C5, C6, C7 | 7 |
| `DESIGN-ONLY` | — | 0 |
| `NOT IMPLEMENTED` | C8 | 1 |
| `BLOCKED` | C9 | 1 |
| **Total** | **C1-C9** | **9** |

D1 (`ef5f4ae`) produjo arquitectura, ADRs, SDD-P0, backlog y estrategia de pruebas; todo eso es diseño. El piloto D2 original (`6c9a87b`) fue documental, de un solo agente y con roles simulados; ejerció partes de C1, C2, C4, C6 y C7, pero sin los artefactos ni la independencia que exige `VERIFIED`. La corrección actual (2026-12-12) usa subagentes reales y revisión independiente adversarial (`AEO-EVD-0010`), lleva C3 a `PARTIAL` y mantiene C5 en `PARTIAL` porque falta recorrido P0 completo aprobado y cierre formal de D2, no por fallo de revisión local (la revisión final es `CORRECTION_REVIEW=PASS` tras resolver N1-N4). Implementación funcional real: `se audit ids` existe como DECLARED_SUPPORT (`AEO-EVD-0012` Analyst, `AEO-SES-D2-0002` Documentation, `TASK-0028` Completed, commit de implementación pendiente), 9 pruebas nuevas, 73 pruebas específicas PASS, suite completa 1834 OK (skipped=2), 300.010 s, `IMPLEMENTATION_REVIEW=PASS`; `commands.json`/`VERSION`/adaptadores intactos, futura promoción a una entrada en `COMMANDS/commands.json` (sin ID asignada) con ADR + `VERSION` no iniciada. C3 ya no es `DESIGN-ONLY` para el estado vigente de la corrección, pero no alcanza `VERIFIED` porque falta recorrido completo aprobado y cierre de D2. C8 está fuera de P0 (`NOT IMPLEMENTED`). C9 sigue `BLOCKED` por el commit no autorizado y la decisión del propietario pendiente.

## 4. Brechas y riesgos

| Brecha | Componentes afectados | Riesgo relacionado | Evidencia |
|---|---|---|---|
| Diseño presentado como capacidad | C1-C9 | `AEO-RSK-0006` | `ARCHITECTURE/TO_BE.md:9`; `ARCHITECTURE/SDD-P0.md:10`; `ARCHITECTURE/COMPONENTS.md:5`; `SESSIONS/AEO-SES-D2-0001.md:229-233` |
| Auto-revisión y separación simulada | C5, C9 | `AEO-RSK-0005`; `AEO-RSK-D1-0003` | `SESSIONS/AEO-SES-D2-0001.md:156,175,190`; `ARCHITECTURE/TO_BE.md:172`; `REGISTERS/RISKS.md:79-87,194-202` |
| Commit no autorizado e incumplimiento de P0.1-12 | C9 | `AEO-RSK-0006`; `AEO-RSK-D2-0001` | `SESSIONS/AEO-SES-D2-0001.md:52,194`; `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:25,124,133`; commit `6c9a87b` no autorizado retroactivamente; incluido en la rama publicada y en el PR #128, sin merge. `REGISTERS/RISKS.md:38,248-258` registra `AEO-RSK-D2-0001` (D2 sin cierre formal, decisión del propietario pendiente, `TASK-0025` bloqueada), independiente de `AEO-RSK-0007` (Closed solo en alcance PRE-D0). |
| `REPORTED` elevado a `VERIFIED` y afirmación de 280 huérfanas | C5, C7 | `AEO-RSK-0010` | `SESSIONS/AEO-SES-D2-0001.md:22,26,218`; `REGISTERS/ID-AUDIT.md:34,37,66`; `REGISTERS/EVIDENCE.md:366-368` |
| Evidencia con etiqueta más amplia que su contenido | C3, C5, C6, C9 | `AEO-RSK-0010` | `SESSIONS/AEO-SES-D2-0001.md:105,231` y `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:84` etiquetan `AEO-EVD-0009` como delegación/revisión, pero su detalle solo acredita auditoría de IDs (`REGISTERS/EVIDENCE.md:340-378`); `AEO-EVD-0010` (`REGISTERS/EVIDENCE.md:383-416`) cubre delegación y revisión real, con revisión final `CORRECTION_REVIEW=PASS` tras resolver N1-N4. La etiqueta `PARTIAL` del registro refleja el estado previo, no un fallo de la revisión local. |
| Plan afirmado sin artefacto y criterios no trazables | C2 | `AEO-RSK-0010` | `SESSIONS/AEO-SES-D2-0001.md:27,69,185`; `ARCHITECTURE/SDD-P0.md:99-108` |
| Métricas escasas y no reproducibles hasta el auditor actual | C7 | `AEO-RSK-0010` | `SESSIONS/AEO-SES-D2-0001.md:141-152`; `REGISTERS/ID-AUDIT.md:51-67` |

**Riesgos abiertos que esta evaluación no cierra:**

- `AEO-RSK-0005` — auto-aprobación accidental de estados (`REGISTERS/RISKS.md:25,79-87`). Se materializa en la auto-revisión del piloto y en la etiqueta `VERIFIED` de P0.1-12. La corrección D2 lo reconoce como materializado (`REGISTERS/RISKS.md:238`) y sigue `Open`.
- `AEO-RSK-0006` — scope creep o implementación no autorizada (`REGISTERS/RISKS.md:26,89-97`). Se materializa en el commit `6c9a87b` y en presentar diseño como capacidad. La corrección lo registra (`REGISTERS/RISKS.md:237`) y sigue `Open`.
- `AEO-RSK-0010` — confundir `REPORTED` con `VERIFIED` (`REGISTERS/RISKS.md:30,134-142`). Se materializa en la contradicción de las 280 huérfanas y en la etiqueta de `AEO-EVD-0009`. La corrección lo registra (`REGISTERS/RISKS.md:236`) y sigue `Open`.
- `AEO-RSK-D2-0001` — D2 sin cierre formal y commit `6c9a87b` pendiente de decisión (`REGISTERS/RISKS.md:38,248-258`). Independiente de `AEO-RSK-0007` (Closed solo en alcance PRE-D0; no se reabre). Sigue `Open`; `TASK-0025` bloqueada. La corrección no está cerrada (`FORMAL_CLOSURE=BLOCKED`).

## 5. Recomendación para D2-P0.2

Esta sección no autoriza implementación. Solo enumera la evidencia que faltaría para elevar cada capacidad a `VERIFIED` si el propietario autoriza D2-P0.2.

| Componente | Evidencia mínima para VERIFIED | Artefacto de verificación | Condición previa |
|---|---|---|---|
| C1 | Intake estructurado con información faltante explícita | Documento de intake con campos y lista de faltantes; decisión de resolver o escalar | Autorización de D2-P0.2 |
| C2 | Plan versionado con dependencias y criterios | Plan con IDs, dependencias, orden, ceremonia y criterios; vínculo a P0.1-3 y a `P0-1..P0-8` | Autorización de D2-P0.2 |
| C3 | Selección y delegación reales, con evidencia | Registro de agente seleccionado, paquete de delegación, prompt, resultado y concurrencia/fallback | Autorización de D2-P0.2 |
| C4 | Ejecución delegada con control | Traza por tarea con estados, checkpoints, handoffs y reintentos | Autorización de D2-P0.2 |
| C5 | Revisión independiente y auditoría reproducible | Informe de un revisor distinto del ejecutor, con criterios y veredictos; `AEO-EVD-0009` acotada a la auditoría o ampliada con el informe de revisión | Autorización de D2-P0.2 y registro de evidencia |
| C6 | Continuidad consistente y recuperación evidenciada | Paquete de continuidad contrastado con HEAD/commits; consulta de contexto registrada; política de memoria aplicada | Autorización de D2-P0.2 |
| C7 | Traza estructurada y métricas reproducibles | Registro por paso con comando, código de salida, duración y artefacto; comparación plan-ejecución | Autorización de D2-P0.2 |
| C8 | No aplica a P0 | Mantener `NOT IMPLEMENTED`; si se autoriza P1, definir alcance y evidencia | Autorización separada para P1 |
| C9 | Decisión del propietario y aplicación demostrada | Resolución sobre `6c9a87b`; evidencia de separación y de permisos aplicados; trazabilidad de la decisión | Decisión del propietario primero |

**Secuencia recomendada, sujeta a autorización:**

1. Que el propietario resuelva el estado de `6c9a87b` y del piloto P0.1 (autorizar, revertir o anotar). Sin esa decisión, C9 permanece `BLOCKED` y `AEO-RSK-D2-0001` sigue `Open`.
2. Ajustar `AEO-EVD-0009` para que su etiqueta no exceda su contenido: acotarla a la auditoría de IDs (ya es así en `REGISTERS/EVIDENCE.md:340-378`); no usarla como prueba de revisión.
3. Si se autoriza D2-P0.2, ejecutar el recorrido con subagentes reales y producir los artefactos por capacidad de la tabla anterior.
4. Someter el resultado a un revisor distinto del ejecutor y registrar la revisión como evidencia.
5. No declarar la corrección cerrada: `D2` no cerrada, `FORMAL_CLOSURE=BLOCKED`, `TASK-0025` bloqueada por decisión del propietario. Actualizar registros y estado solo con autorización expresa; no se propone implementar C8, cambiar código, agentes, skills, policies ni CI.

## 6. Referencias con archivo:línea

**Arquitectura y diseño**

- `ARCHITECTURE/TO_BE.md:9` — clasificación `DESIGN-ONLY`.
- `ARCHITECTURE/TO_BE.md:44-51` — C1.
- `ARCHITECTURE/TO_BE.md:53-60` — C2.
- `ARCHITECTURE/TO_BE.md:62-71` — C3.
- `ARCHITECTURE/TO_BE.md:73-82` — C4.
- `ARCHITECTURE/TO_BE.md:84-92` — C5.
- `ARCHITECTURE/TO_BE.md:94-103` — C6.
- `ARCHITECTURE/TO_BE.md:105-114` — C7.
- `ARCHITECTURE/TO_BE.md:116-124` — C8.
- `ARCHITECTURE/TO_BE.md:126-134` — C9.
- `ARCHITECTURE/TO_BE.md:172` — «Un agente no aprueba su propio trabajo».
- `ARCHITECTURE/TO_BE.md:202-219` — matriz de permisos.
- `ARCHITECTURE/SDD-P0.md:10` — clasificación `DESIGN-ONLY`.
- `ARCHITECTURE/SDD-P0.md:26-34` — alcance de C1-C9 en P0; C8 fuera de P0 en `:33`.
- `ARCHITECTURE/SDD-P0.md:99-108` — criterios `P0-1..P0-8`.
- `ARCHITECTURE/COMPONENTS.md:5` — estado `DESIGN-ONLY`.
- `ARCHITECTURE/COMPONENTS.md:14-129` — modelo lógico de C1-C9.
- `ARCHITECTURE/GOVERNANCE.md:14-47` — matriz y reglas de gobernanza.
- `GOVERNANCE/APPROVALS.md:27-46` — matriz de autorización; `:69-75` reglas duras.

**Sesiones**

- `SESSIONS/AEO-SES-D2-0001.md:11-12` — estado con correcciones y cierre formal no declarado.
- `SESSIONS/AEO-SES-D2-0001.md:20-27` — corrección de afirmaciones originales; `:22` 280 refutadas; `:26` P0.1-5/8/12 falsos.
- `SESSIONS/AEO-SES-D2-0001.md:29-46` — auditoría corregida y métricas.
- `SESSIONS/AEO-SES-D2-0001.md:50-55` — commit no autorizado, P0.1-12 incumplido y decisión pendiente.
- `SESSIONS/AEO-SES-D2-0001.md:59-69` — objetivo, tarea, alcance, exclusiones y criterios.
- `SESSIONS/AEO-SES-D2-0001.md:107-116` — autorizaciones y límites.
- `SESSIONS/AEO-SES-D2-0001.md:139` — información faltante como acción futura.
- `SESSIONS/AEO-SES-D2-0001.md:141-152` — ejecución corregida; `:152` 0 IDs sin definición.
- `SESSIONS/AEO-SES-D2-0001.md:154-165` — revisión original no independiente; `:163` P0.1-8 incumplido.
- `SESSIONS/AEO-SES-D2-0001.md:167-175` — hallazgos de proceso; `:173` commit no autorizado; `:175` auto-revisión.
- `SESSIONS/AEO-SES-D2-0001.md:183-194` — criterios corregidos; `:185` P0.1-3 `PARTIAL`; `:187` P0.1-5 `INCUMPLIDO`; `:190` P0.1-8 `INCUMPLIDO`; `:194` P0.1-12 `INCUMPLIDO`.
- `SESSIONS/AEO-SES-D2-0001.md:218` — 280 huérfanas `REFUTADO`.
- `SESSIONS/AEO-SES-D2-0001.md:229-233` — sin delegación ni revisión independiente en el original; corrección con subagentes.
- `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:25` — HEAD `6c9a87b` existe, no autorizado.
- `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:43` — `se validate` PASS histórico.
- `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:51,206` — decisión del propietario pendiente sobre el commit.
- `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:84` — referencia `AEO-EVD-0009`; `REGISTERS/EVIDENCE.md:383-416` (`AEO-EVD-0010`) cubre delegación multiagente y revisión con sessionIDs.
- `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:124,133` — commit ya creado y no autorizado.
- `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md:166` — HEAD esperado `6c9a87b` (referencia histórica en continuidad; base vigente `34a90b0`).

**Registros y evidencia**

- `REGISTERS/ID-AUDIT.md:11` — comando de generación del informe.
- `REGISTERS/ID-AUDIT.md:34,37` — 0 huérfanas reales; las 280 no son reproducibles.
- `REGISTERS/ID-AUDIT.md:51-67` — resumen baseline: 122 IDs únicas (118 definidas + 4 externas), 223 definiciones, 1188 referencias, 1411 ocurrencias, 518 pares, 462 pares de referencia, 0 sin definición y 0 ambiguas.
- `REGISTERS/EVIDENCE.md:6,14,16` — semántica `VERIFIED`/`REPORTED`/`BLOCKED` y prohibición de elevar sin reproducción.
- `REGISTERS/EVIDENCE.md:33,340-378` — `AEO-EVD-0009`; `:375` las métricas pueden variar. Limitada a auditoría de IDs.
- `REGISTERS/EVIDENCE.md:34,383-416` — `AEO-EVD-0010`: delegación multiagente y revisión independiente; sessionIDs de subagentes y del Reviewer `ses_d979e8853ffeeIN3VFKW4eR2Gh`; veredicto `PARTIAL` en el registro (estado previo); revisión final `CORRECTION_REVIEW=PASS` tras resolver N1-N4; pruebas 21/21 auditor y 5/5 `test_doc_links` (`:405`); aprobación del propietario sobre `6c9a87b` y publicación `BLOCKED` (`:407`).
- `REGISTERS/EVIDENCE.md:366-368` — la afirmación de 280 queda retractada.
- `REGISTERS/RISKS.md:25,79-87` — `AEO-RSK-0005`.
- `REGISTERS/RISKS.md:26,89-97` — `AEO-RSK-0006`.
- `REGISTERS/RISKS.md:30,134-142` — `AEO-RSK-0010`.
- `REGISTERS/RISKS.md:38,248-258` — `AEO-RSK-D2-0001`: D2 sin cierre formal y commit `6c9a87b` pendiente de decisión; independiente de `AEO-RSK-0007` (Closed solo en PRE-D0).
- `REGISTERS/RISKS.md:194-202` — `AEO-RSK-D1-0003`.
- `REGISTERS/RISKS.md:230-238` — materialización de riesgos durante D2.
- Suite final del coordinador (2026-12-12): 1834 tests, OK (skipped=2), 300.010 s; auditor 122 IDs / 118+4 / 0 sin definición; doc_links 5/5; validate PASS 2.105 ms; `CORRECTION_REVIEW=PASS`, `IMPLEMENTATION_REVIEW=PASS`, `FORMAL_CLOSURE=BLOCKED`, N1-N4 resueltos.

**Script**

- `SCRIPTS/aeo_id_audit.py:6-15` — contrato del auditor.
- `SCRIPTS/aeo_id_audit.py:66` — patrón de IDs.
- `SCRIPTS/aeo_id_audit.py:90-105` — tablas canónicas y de índice.
- `SCRIPTS/aeo_id_audit.py:916-934` — argumentos `--json`, `--report`, `--compare-ref`, `--fail-on-unresolved`.
- `SCRIPTS/aeo_id_audit.py:991` — salida 1 si hay IDs no resueltos con `--fail-on-unresolved`.

## 7. Comandos reproducibles

Ejecutados en `D:/servidor-ia/SYSTEM-ENGINEERING-worktrees/aeo-foundation`:

```powershell
git log --oneline -3
git show --stat --oneline 6c9a87b
git diff --name-status ef5f4ae 6c9a87b
git ls-tree -r --name-only ef5f4ae -- DOCS/initiatives/AEO
git status --porcelain=v1 -uall
```

Resultados observados:

- `git log --oneline -3`: `6c9a87b docs(aeo): close D2 pilot P0.1`, `ef5f4ae docs(aeo): close D1 target architecture design`, `be854d7 docs(aeo): close D0 as-is diagnostic`.
- `git show --stat --oneline 6c9a87b`: 3 archivos, 368 inserciones; añade `SESSIONS/AEO-SES-D2-0001.md` y `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md`, modifica `SESSIONS/INDEX.md`.
- `git diff --name-status ef5f4ae 6c9a87b`: dos altas `A` y una modificación `M`; ningún archivo de código.
- `git ls-tree -r --name-only ef5f4ae -- DOCS/initiatives/AEO`: único archivo no `.md` es `PROJECT.json`.
- `git status --porcelain=v1 -uall`: al observar, cambios de la corrección en curso en varios registros y sesiones, más `??` en `ARCHITECTURE/C1-C9-ASSESSMENT.md`, `REGISTERS/ID-AUDIT.md`, `SCRIPTS/aeo_id_audit.py` y `TESTS/test_aeo_id_audit.py`. Esos cambios no fueron producidos por este subagente, salvo este informe.

Auditoría de IDs (solo lectura, sin reescribir el informe):

```powershell
python -X utf8 SCRIPTS/aeo_id_audit.py --root DOCS/initiatives/AEO --fail-on-unresolved --json
```

Resultado observado: código de salida `0`; `unresolved_ids = 0`; `ambiguous_ids = 0`. Conteos de baseline: 122 IDs, 118 definidas + 4 externas, 223 definiciones, 1188 referencias, 1411 ocurrencias, 518 pares, 462 pares de referencia, 0 sin definición y 0 ambiguas. Los conteos intermedios (120/116) son historia de ejecución posterior y no se usan como vigentes; el invariante verificado es `0` IDs sin definición y `0` ambiguas.

Comando de generación declarado en el propio informe (`REGISTERS/ID-AUDIT.md:11`), no reejecutado aquí para no reescribir un documento existente:

```powershell
python -X utf8 SCRIPTS/aeo_id_audit.py --root DOCS/initiatives/AEO --report REGISTERS/ID-AUDIT.md --compare-ref ef5f4ae
```

## 8. Estado de la evidencia y limitaciones

- `AEO-EVD-0009` está registrada como `VERIFIED` en `REGISTERS/EVIDENCE.md:33,340-378`; acredita solo la auditoría reproducible de IDs (comandos, métricas, retractación de las 280 huérfanas). No acredita delegación ni revisión independiente. `AEO-EVD-0010` está registrada como `VERIFIED / BLOCKED` en `REGISTERS/EVIDENCE.md:34,383-416`; acredita delegación multiagente real y revisión independiente adversarial, con veredicto `PARTIAL` en el registro (estado previo); revisión final `CORRECTION_REVIEW=PASS` tras resolver N1-N4. `AEO-EVD-0012` (Analyst) y `AEO-SES-D2-0002` (Documentation) registran la implementación funcional real de `se audit ids` como DECLARED_SUPPORT del CLI, con `TASK-0028` Completed, 9 pruebas nuevas, 73 pruebas específicas PASS, suite 1834 OK y `IMPLEMENTATION_REVIEW=PASS`; commit de implementación pendiente.
- El informe `REGISTERS/ID-AUDIT.md` es un artefacto generado y no versionado al momento de esta evaluación; su comando de generación está en `REGISTERS/ID-AUDIT.md:11`. La codificación de los registros ya está corregida.
- Este documento es una evaluación estática. No reejecuta el piloto, no valida enlaces y no mide tiempos reales; solo contrasta afirmaciones con artefactos y con el auditor reproducible.
- Los números de línea pueden desplazarse si la corrección en curso sigue modificando sesiones, registros o estado. La evaluación refleja el estado observado el 2026-12-12.
- Implementación existente `se audit ids`: comando funcional real sobre el auditor de IDs existente (sin reconstruir su motor), registrado como DECLARED_SUPPORT (no contrato gobernado), `commands.json`/`VERSION`/adaptadores intactos, futura promoción a una entrada en `COMMANDS/commands.json` (sin ID asignada) con ADR + `VERSION` no iniciada. No cambia los estados C1-C9 ni cuenta como implementación de capacidad P0 completa; el cierre técnico local de la corrección no es cierre formal de D2.

**Conclusión operativa:** `CORRECTION_REVIEW=PASS`, `IMPLEMENTATION_REVIEW=PASS`, `FORMAL_CLOSURE=BLOCKED`; 0 capacidades `VERIFIED`; 7 `PARTIAL`; 0 `DESIGN-ONLY`; 1 `NOT IMPLEMENTED`; 1 `BLOCKED`. D1 es diseño; el piloto D2 original fue documental, de un solo agente y con roles simulados; la corrección actual (2026-12-12) está verificada localmente (suite final: 1834 tests OK, auditor 122 IDs / 0 sin definición, doc_links 5/5, validate PASS), pero ninguna capacidad C1-C9 alcanza `VERIFIED` porque faltan el recorrido P0 completo aprobado, el cierre formal de D2 y la decisión del propietario sobre `6c9a87b`. C3 y C5 siguen `PARTIAL` con evidencia real; C8 `NOT IMPLEMENTED`; C9 `BLOCKED` por el propietario. `P0.1-5/8/12` del piloto original permanecen `INCUMPLIDO`; `P0.1-7` permanece `PARTIAL`.
