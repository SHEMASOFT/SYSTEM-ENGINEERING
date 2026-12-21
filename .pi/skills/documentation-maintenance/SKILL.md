---
name: documentation-maintenance
description: Verificar mantenimiento documental D1/D3/D4/D7 en el diff de un PR — conteos y hechos, enlaces relativos, ejemplos ejecutables y preservación de documentación histórica — con evidencia archivo:línea y comandos reales. Usar al revisar documentación viva sin editarla, confirmar cambios ni publicar resultados.
metadata:
  system: system-engineering
  schema_version: "1"
  adapter: opencode
  checkpoint: CP-036
---

# documentation-maintenance

## purpose

Detectar y proponer correcciones de documentación mediante comprobaciones
reproducibles de conteos/hechos (D1), enlaces relativos (D3), ejemplos ejecutables
(D4) y vigencia histórica (D7), sin convertir diferencias intencionales en errores.

## when_to_use

- Al revisar los documentos afectados por el diff de un PR.
- Cuando README, arquitectura o guías declaran conteos, hechos o comandos.
- Cuando conviene distinguir documentación viva de ADRs, checkpoints e historiales.

## when_not_to_use

- Para editar documentación, corregir ejemplos o aplicar las propuestas.
- Para crear motores de mantenimiento o gestionar versiones.
- Para modificar código de producción, contratos, registry o adapters.
- Para auditar todo el repositorio sin relación con el diff autorizado.

## inputs

- Diff del PR y alcance de documentos vivos afectados.
- README, documento de arquitectura y referencias estrictamente necesarias.
- Salida real del adapter y ayuda/contrato de los comandos citados.
- ADRs, log de decisiones, roadmap, checkpoints e informes históricos pertinentes.

## preconditions

- El diff y los archivos necesarios son legibles; no se amplía el corpus por hábito.
- El runtime y los comandos comprobados existen en la revisión inspeccionada.
- Toda afirmación puede citar `archivo:línea` y, cuando aplique, el comando ejecutado.
- Los documentos históricos se identifican antes de comparar valores vigentes.

## procedure

1. **DELIMITAR**: partir del diff del PR; inspeccionar solo archivos afectados y
   referencias necesarias para resolverlos. No leer indiscriminadamente el repo.
2. **D1 — CONTEOS Y HECHOS**: obtener los conteos reales del runtime afectado,
   por ejemplo con `se adapter opencode --dry-run`, y contrastar agentes, comandos
   y skills con README y la arquitectura/documentos vivos tocados. Registrar cada
   diferencia con `archivo:línea`, valor documentado, valor obtenido y comando.
3. **D3 — ENLACES RELATIVOS**: comprobar que los enlaces Markdown relativos de los
   documentos tocados resuelven a un archivo o directorio existente, citando
   `archivo:línea -> destino`. Ignorar bloques de código, URLs externas y anchors;
   no hay red ni validación de anchors. La guardia permanente es
   `TESTS/test_doc_links.py`: ejecutarla y reportar su salida; no corregir enlaces,
   proponer el cambio.
4. **D4 — EJEMPLOS EJECUTABLES**: extraer los comandos y opciones documentados en
   el alcance; contrastarlos con `se --help`, la ayuda específica —por ejemplo
   `se adapter opencode --help`— o `COMMANDS/commands.json`. Citar la evidencia;
   no inventar comandos ni corregir automáticamente los ejemplos: proponer el cambio.
5. **D7 — VIGENTE E HISTÓRICA**: identificar ADRs, log de decisiones y filas
   cerradas del roadmap, checkpoints e informes de auditoría/sonda. Preservarlos,
   no reescribirlos y no reportar como error una diferencia histórica intencional.
6. **CLASIFICAR**: usar **VERIFIED** para comprobaciones ejecutadas con salida;
   **REPORTED** para afirmaciones de una fuente no verificadas independientemente;
   **INFERRED** para deducciones explícitas basadas en evidencia, no para hechos
   comprobados. Si falta evidencia, dejar el punto pendiente en vez de adivinar.
7. **INFORMAR**: emitir un DOCS_REPORT conciso con archivos revisados,
   verificaciones, resultados clasificados, hallazgos y deuda documental pendiente.
   Cada hallazgo incluye evidencia y una propuesta; la skill no la aplica.
8. **INTEGRAR**: derivar la deuda pendiente a `session-closure` con `topic_key`
   `docs-debt-<area>`, sin persistirla desde esta skill. Para `DOCS/reference`,
   registrar la cobertura LF y la necesidad posterior de `se coverage rebase`,
   sin ejecutarlo ni duplicar su guía.

Referencia operativa opcional: `DOCS/reference/repo-maintenance.md`, solo si está disponible en la rama.

## evidence

Salida literal de los comandos ejecutados y citas `archivo:línea` de los valores o
ejemplos contrastados. Un hallazgo sin evidencia queda pendiente; REPORTED e
INFERRED nunca se presentan como VERIFIED.

## validation

- D1 reproduce los conteos desde el adapter y los compara con los documentos vivos.
- D3 demuestra que cada enlace relativo resuelve o reporta `archivo:línea -> destino`.
- D4 demuestra que cada comando/opción citado existe o reporta la discrepancia.
- D7 deja los históricos fuera de los hallazgos de deriva vigente y sin cambios.
- El informe distingue resultados, propuestas y deuda; no afirma ediciones inexistentes.

## failure_modes

- Escanear todo el repositorio sin relación con el diff.
- Inventar comandos, opciones, conteos, salidas o evidencia.
- Corregir automáticamente un ejemplo en vez de informar y proponer.
- Marcar como deriva un valor histórico intencional o reescribir su registro.
- Declarar VERIFIED una afirmación solo REPORTED o INFERRED.

## outputs

- **DOCS_REPORT**: archivos revisados; verificaciones ejecutadas; resultados
  VERIFIED/REPORTED/INFERRED; hallazgos con `archivo:línea` + comando; deuda
  documental pendiente y propuestas no aplicadas.
- Derivación de deuda para `session-closure` cuando exista, sin publicarla aquí.

## restrictions

- INFORMA Y PROPONE: no edita, no confirma, no publica, no commitea ni mergea.
- No modifica código, contratos, registry, adapter ni documentación histórica.
- No crea motores nuevos ni gestión de versiones; D3 usa la guardia existente
  `TESTS/test_doc_links.py`, no un verificador propio.
- No inventa evidencia ni ejecuta `se coverage rebase` desde esta skill.
