/* SE-CONSOLE :: frontend (vanilla, no build step)
 *
 * Acciones: action surface enabled (delegates to se). Rendering contract: a value is never shown without its provenance. Every
 * fact carries an epistemic tag (OBSERVED / DERIVED / UNKNOWN) and, when it is
 * OBSERVED, the `se` command or canonical file it came from. Absence renders
 * as UNKNOWN with a reason, never as 0, "" or a green tick.
 */
(function () {
  "use strict";

  // ---------------------------------------------------------------- state
  var state = { view: "overview", project: null, system: null, projects: null, attention: null, memory: null };
  var root = document.getElementById("view-root");

  // ------------------------------------------------------------- ui / i18n
  // Spanish-first copy: every user-facing string rendered below lives here so
  // wording changes never require hunting through render code. Technical
  // identifiers, gate ids and se status values shown as data (OBSERVED,
  // DERIVED, UNKNOWN, PASS, WARN, FAIL, UNMANAGED) stay verbatim on purpose.
  var UI = {
    outage: {
      tag: "MOTOR CAÍDO",
      title: "El motor del sistema no puede ejecutarse: ",
      unknownReason: "motivo desconocido",
      sub: "Todos los veredictos de gobierno se muestran como UNKNOWN. No se calcula ni se infiere nada: la consola no sustituye al motor."
    },
    identity: {
      title: "Identidad del sistema",
      sub: "Qué es SYSTEM-ENGINEERING",
      name: "nombre",
      version: "versión",
      status: "estado",
      description: "descripción",
      schemaVersion: "schema_version",
      models: "modelos canónicos",
      sourceNote: "Fuente canónica: SYSTEM.json, VERSION, MASTER SYSTEM/MANIFEST.json"
    },
    health: {
      title: "Estado general del sistema",
      sub: "Comprobaciones automáticas de SYSTEM-ENGINEERING",
      checkNote: "cada verificación se muestra sin agrupar",
      explain: "Resumen rápido: cuántas comprobaciones están bien (PASS), avisan (WARN) o fallan (FAIL).",
      evidenceNote: "Cada dato conserva su origen real (activa «Vista avanzada» para ver etiquetas técnicas).",
      focusTitle: "Elementos que requieren revisión",
      fix: "Ver cómo arreglar",
      fixIntro: "La consola no ejecuta arreglos por su cuenta. Copia estos comandos en una terminal y vuelve a verificar.",
      fixCheck: "Diagnosticar de nuevo",
      fixApply: "Reinstalar y regenerar adapters",
      fixDocs: "Si el fallo es de documentación, rebase el baseline de coverage"
    },
    healthCmd: {
      title: "Salud del motor (CMD-0016)",
      sub: "se health · envelope del motor",
      declared: "declarado",
      implemented: "implementado",
      invocable: "invocable ahora",
      mutates: "escribe canónico",
      note: "nota",
      helper: "`declarado` viene de COMMANDS/commands.json; `invocable ahora` incluye un sondeo real del motor. Se muestran por separado a propósito."
    },
    capabilities: {
      title: "Herramientas y capacidades",
      sub: "Qué servicios están listos para ayudarte",
      state: "estado",
      available: "disponibles",
      providers: "proveedores",
      explain: "Herramientas conectadas al sistema para validar, analizar y automatizar el trabajo de tus proyectos.",
      callout: "Las capacidades pertenecen al entorno, no a un proyecto individual."
    },
    inventory: {
      title: "Inventario de contratos",
      sub: "declarado por se vs observado por la consola",
      item: "elemento",
      declared: "se declara",
      observed: "consola observa",
      state: "estado"
    },
    lifecycle: {
      title: "Cómo avanza un proyecto",
      sub: "Las 9 fases y puertas de control (G0–G8)",
      statesLabel: "Fases: ",
      explain: "Todo proyecto sigue estas fases en orden. Cada puerta (G0–G8) es un control de calidad antes de pasar a la siguiente; haz clic en cualquiera para ver qué exige."
    },
    components: {
      agentsTitle: "Agentes registrados",
      agentsCount: "agentes",
      skillsCount: "skills",
      id: "id",
      role: "rol / descripción",
      source: "fuente",
      skillsTitle: "Skills",
      policiesTitle: "Skills, políticas, dominios y comandos",
      policiesCount: "políticas",
      domainsCount: "dominios",
      policiesHeading: "Políticas",
      domainsHeading: "Dominios",
      commandsHeading: "Comandos se"
    },
    projects: {
      title: "Proyectos",
      explain: "Tus proyectos registrados, en qué fase se encuentran y qué paso sigue para cada uno.",
      flowTitle: "Recorrido del proyecto",
      flowHelp: "El punto marcado muestra tu fase actual; las anteriores ya están completadas.",
      managedCount: "gestionado(s)",
      unmanagedCount: "no gestionado(s)",
      location: "en PROJECTS/",
      honesty: "Un proyecto sin PROJECT.json aparece como UNMANAGED (no se inventa su estado).",
      lifecycle: "Fase: ",
      unmanagedExplain: "Este directorio no tiene archivo PROJECT.json, así que no se vigila por fases.",
      changeLogo: "Cambiar logo del proyecto",
      // Friendly one-line summaries (T3). They only re-word what the engine
      // returned; the contract verdict (PASS/WARN/FAIL/UNKNOWN/MANUAL and the
      // gate/state ids) is shown verbatim on purpose.
      gateOk: "El control {gate} está aprobado (PASS): el proyecto puede avanzar.",
      gateOkTo: "El control {gate} está aprobado (PASS): el proyecto puede avanzar hacia {to}.",
      gateWarn: "El control {gate} está en {status}: requiere revisión antes de avanzar.",
      gateWarnTo: "El control {gate} está en {status}: requiere revisión antes de avanzar hacia {to}.",
      gateFail: "El control {gate} está en {status}: hay pendientes por resolver antes de avanzar.",
      gateFailTo: "El control {gate} está en {status}: resuelve los pendientes antes de avanzar hacia {to}.",
      gateUnknown: "No se pudo determinar el estado del proyecto (UNKNOWN).",
      countsPass: "Los {pass} controles evaluados pasan (PASS): no hay bloqueos conocidos.",
      countsWarn: "Ningún control falla, pero {warn} esperan confirmación humana (MANUAL).",
      countsFail: "Hay {fail} controles que no pasan (FAIL) y {warn} con pendientes (MANUAL).",
      countsUnknown: "No se pudo evaluar {unknown} controles (UNKNOWN).",
      memoryTitle: "¿Dónde estás y qué sigue?",
      memorySub: "Resumen automático generado desde el estado actual del proyecto.",
      currentFocusLabel: "Estado actual:",
      currentFocusPlaceholder: "Ej. Arreglando la UI del login y conectando el instalador...",
      nextStepsLabel: "Próximos pasos (en orden):",
      addNextStep: "Añadir paso",
      newStepPlaceholder: "Ej. Conectar API de autenticación con el backend",
      notesLabel: "Notas:",
      addNote: "Añadir nota",
      newNotePlaceholder: "Ej. El endpoint de login está en /api/auth/login",
      doneStep: "Hecho",
      pendingStep: "Pendiente",
      deleteStep: "Borrar paso",
      deleteNote: "Borrar nota",
      updateNote: "Guardar nota",
      contextLabel: "Contexto general:",
      contextPlaceholder: "Ej. Estoy trabajando en la UI y el instalador...",
      noNextSteps: "Sin pasos siguientes definidos",
      noNotes: "Sin notas",
      noContext: "Sin contexto adicional",
    },
    detail: {
      unmanagedStrong: "Este directorio no es un proyecto gestionado por SYSTEM-ENGINEERING",
      unmanagedExplain: "No se vigila ni avanza por fases porque no tiene PROJECT.json.",
      unmanagedConflicts: "Conflictos reportados por el motor",
      unmanagedReadonly: "La consola no crea PROJECT.json ni inventa el estado de este directorio.",
      owner: "responsable: ",
      gateMatrixTitle: "Puertas de control (G0–G8)",
      gateMatrixSub: "Haz clic en cualquier puerta para ver sus requisitos o atestar tu aprobación",
      gateManualNote: "MANUAL significa que espera tu confirmación humana antes de avanzar.",
      lifecycleTitle: "Fase y siguiente paso",
      lifecycleSub: "Hacia dónde va el proyecto",
      lcState: "fase actual",
      lcNext: "siguiente fase",
      lcDeclared: "transiciones registradas",
      lcMigrations: "migraciones",
      nextExplain: "Qué puerta debes completar para avanzar a la siguiente fase.",
      nextFail: "Para avanzar a {to}, primero resuelve: {conds}.",
      nextManual: "Para avanzar a {to}, falta tu confirmación humana en: {conds}.",
      nextClearOne: "La puerta {gates} está aprobada (PASS): ya puedes avanzar a {to}.",
      nextClearMany: "Las puertas {gates} están aprobadas (PASS): ya puedes avanzar a {to}.",
      nextUnknown: "Para avanzar a {to} se requiere aprobar {gates} (detalle UNKNOWN).",
      nextNone: "No hay una transición declarada desde la fase actual.",
      healthTitle: "Salud del motor (CMD-0016)",
      healthSub: "se health · envelope del motor",
      healthState: "estado",
      healthPresent: "salud (presentación)",
      healthAvailable: "disponible",
      healthReason: "motivo",
      healthHelper: "El motor es la autoridad; la consola no re-ordena ni re-puntúa este envelope.",
      healthRawLabel: "ver envelope se.health verbatim",
      healthNoEnvelope: "Envelope no disponible (UNKNOWN). No se sintetiza uno.",
      manifestTitle: "Manifiesto PROJECT.json",
      manifestSub: "Archivo de identidad del proyecto",
      manifestSchema: "schema válido",
      discoveryTitle: "Descubrimiento (Discovery)",
      discoverySub: "Hallazgos, incógnitas y riesgos iniciales",
      discoveryNoSummary: "sin resumen registrado",
      discoveryFindings: "hallazgos",
      discoveryUnknowns: "incógnitas",
      discoveryAssumptions: "suposiciones",
      discoveryConstraints: "restricciones",
      discoveryRisks: "riesgos",
      discoveryReviewed: "revisado por",
      discoveryHelper: "El registro Discovery resume qué se sabe y qué falta por confirmar al inicio del proyecto."
    },
    records: {
      title: "Piezas de trabajo (Registros)",
      sub: "Haz clic en cualquier fila para inspeccionar sus elementos",
      colType: "tipo",
      colDisk: "en disco",
      colReview: "en revisión",
      colInvalid: "con error",
      explain: "Objetivos, requisitos, tareas, evidencias y decisiones guardadas en este proyecto.",
      helper: "'en disco' cuenta archivos; 'en revisión' usa el conteo de se review (puede variar si hay registros de tipo especial).",
      itemSuffix: " elemento(s)",
      linksTitle: "Enlaces entrantes",
      linksNone: "Sin enlaces entrantes registrados.",
      explorerTitle: "Explorar registros (JSON + traza AUTO-02)",
      explorerSub: "Inspección técnica en solo lectura",
      traceLabel: "ver traza AUTO-02 (se context --scope trace --focus)",
      cardSub: "registro canónico + traza AUTO-02",
      explorerHelper: "Muestra el contenido JSON exacto y la traza técnica AUTO-02 reconstruida por el motor."
    },
    trace: {
      title: "Trazabilidad e integridad",
      sub: "Cómo se conectan tus objetivos, tareas y evidencias",
      gaps: "Pendientes de enlace",
      links: "Notas de conexión"
    },
    context: {
      title: "Contexto AUTO-02 (se context)",
      sub: "reconstrucción de contexto",
      deepTitle: "scope deep (sin foco)",
      deepHelper: "AUTO-02 es focus-driven: sin --focus, scope>=work devuelve un conjunto de trabajo vacío de forma legítima.",
      deepNote: "Esto es comportamiento de SE, no una laguna de datos."
    },
    audit: {
      title: "Historial de cambios (mutation log)",
      entries: "entradas (solo lectura)",
      colSeq: "#",
      colRecord: "registro",
      colField: "campo",
      colValue: "valor",
      empty: "sin registros de cambios",
      helper: "Normalización: los ids separados por coma se interpretan como lista; el valor crudo se conserva para auditoría."
    },
    attention: {
      title: "Qué requiere tu atención",
      projectTitle: "Qué requiere tu atención en este proyecto",
      intro: "Lista priorizada de lo que bloquea el avance (BLOCKED) y lo que conviene revisar pronto (WARNING). Haz clic en cualquier fila para ver los pasos recomendados.",
      orderNote: "el orden indica prioridad de atención",
      groupNote: "Agrupado por proyecto: empieza de arriba abajo, resolviendo primero lo bloqueado.",
      groupByLabel: "Agrupar por",
      cause: "causa común",
      projectGroup: "proyecto",
      muteTitle: "Ocultar avisos repetidos (solo en este navegador)",
      mutedNote: "causa(s) oculta(s)",
      unmuteAll: "Mostrar todas",
      openProject: "Abrir proyecto",
      projectColumn: "proyecto",
      resolveFirst: "Orden para resolver",
      severity: "prioridad",
      area: "área",
      detail: "detalle",
      evidence: "origen",
      actions: "Acciones",
      empty: "Todo al día: no hay elementos que requieran atención.",
      total: "total",
      what_happens: "Qué pasa",
      what_to_do: "Qué hacer",
      view_details: "Ver detalles",
      steps_to_follow: "Pasos a seguir",
      blocked_explain: "Este elemento bloquea el avance. Hay que resolverlo para continuar.",
      warning_explain: "Advertencia para revisar pronto; no detiene el proyecto por sí sola.",
      info_explain: "Información para revisar.",
      no_steps: "No hay pasos específicos definidos todavía.",
      where_it_belongs: "A qué pertenece",
      actions_available: "Acciones disponibles",
      step_receipt: "Registre la evidencia de ejecución (receipt) de la tarea.",
      step_artifact: "Revise y corrija el archivo del artefacto indicado.",
      step_gate: "Revise las condiciones del gate y resuelva las que fallen.",
      step_evidence: "Aporte la evidencia faltante para el registro indicado.",
      step_acceptance: "Complete la evidencia de aceptación de usuario (UAT).",
      step_release: "Publique el release y vincúlelo a la evidencia.",
      step_operations: "Cree el documento de operaciones (docs/operations.md).",
      step_generic: "Revise el detalle del elemento y resuelva lo que corresponda."
    },
    reports: {
      title: "Informes rápidos",
      intro: "Elige un proyecto y genera un informe en solo lectura. No modifica archivos ni cambia el estado del proyecto.",
      project: "Proyecto",
      gate: "Puerta (Gate)",
      scope: "Alcance (solo para Salud)",
      run: "Generar",
      hint: "Selecciona un proyecto arriba y haz clic en cualquiera de los 4 informes para ver el resultado.",
      error: "No se pudo generar el informe"
    },
    search: {
      title: "Buscar en todos los proyectos",
      intro: "Encuentra al instante cualquier proyecto, requisito (REQ-), tarea (TASK-), decisión (ADR-), evidencia (EVD-) o nota guardada.",
      placeholder: "Escribe al menos 2 letras o un ID (ej. REQ-, TASK-, SHEMASEG)...",
      button: "Buscar",
      empty: "No se encontraron coincidencias para esta búsqueda.",
      error: "La búsqueda falló"
    },
    action: {
      checkpoint: "Registrar avance",
      close: "Cerrar ejecución",
      attest: "Aprobar transición"
    },
    drawer: {
      close: "Cerrar detalle",
      gateTitle: "Detalle del gate",
      recordTitle: "Detalle del registro",
      openGate: "Ver detalle del gate",
      openRecord: "Ver detalle del registro",
      gateId: "gate",
      gateName: "nombre",
      gateFlow: "transición",
      gateVerdict: "Veredicto",
      gateStatus: "estado",
      gateHealth: "salud",
      gateConditions: "Condiciones",
      gateConflicts: "Conflictos del motor",
      noConditions: "El motor no reporta condiciones para este gate.",
      gateHelper: "Cada condición proviene de se gate; la consola no la recalcula ni la promedia.",
      gateNotEvaluated: "Este es el gate tal como lo define el framework. Su veredicto (condiciones y conflictos) es por proyecto: se consulta desde un proyecto gestionado.",
      recordHelper: "Mismo registro canónico y traza AUTO-02 que la vista del proyecto; lectura GET-only.",
      blocked_hint: "Bloqueado",
      blocked_hint_detail: "El proyecto no puede avanzar hacia {to} hasta resolver el gate {gates}. Vea Atención para ver los pasos a seguir.",
      warning_hint: "Revisar antes de avanzar",
      warning_hint_detail: "El gate {gates} tiene condiciones pendientes. Revíalas en Atención antes de avanzar hacia {to}.",
      ready_hint: "Listo para avanzar",
      ready_hint_detail: "El gate {gates} ya pasa. El proyecto puede avanzar hacia {to}.",
      what_happens: "Qué pasa",
      what_to_do: "Qué hacer",
      view_details: "Ver detalles",
      steps_to_follow: "Pasos a seguir",
      blocked_explain: "Este elemento está bloqueado. No se puede avanzar hasta resolverlo.",
      warning_explain: "Este elemento tiene una advertencia. Revíselo pronto; no detiene el proyecto por sí solo.",
      info_explain: "Información para revisar.",
      no_steps: "No hay pasos específicos definidos todavía.",
      where_it_belongs: "A qué pertenece",
      actions_available: "Acciones disponibles",
      step_receipt: "Registre la evidencia de ejecución (receipt) de la tarea.",
      step_artifact: "Revise y corrija el archivo del artefacto indicado.",
      step_gate: "Revise las condiciones del gate y resuelva las que fallen.",
      step_evidence: "Aporte la evidencia faltante para el registro indicado.",
      step_acceptance: "Complete la evidencia de aceptación de usuario (UAT).",
      step_release: "Publique el release y vincúlelo a la evidencia.",
      step_operations: "Cree el documento de operaciones (docs/operations.md).",
      step_generic: "Revise el detalle del elemento y resuelva lo que corresponda."
    }
  };

  // ------------------------------------------------------------- i18n
  // Every user-facing string lives here, keyed by language. UI.es is populated
  // by copying UI (above); UI.en carries the English wording. Change language
  // with the header selector; the choice persists in localStorage.
  var LANG_ES = JSON.parse(JSON.stringify(UI));
  var LANG_EN = {
    outage: {
      tag: "ENGINE DOWN",
      title: "The system engine cannot run: ",
      unknownReason: "reason unknown",
      sub: "All governance verdicts show UNKNOWN. Nothing is calculated or inferred: the console does not replace the engine."
    },
    identity: {
      title: "System identity",
      sub: "What SYSTEM-ENGINEERING is",
      name: "name",
      version: "version",
      status: "status",
      description: "description",
      schemaVersion: "schema_version",
      models: "canonical models",
      sourceNote: "Canonical source: SYSTEM.json, VERSION, MASTER SYSTEM/MANIFEST.json"
    },
    health: {
      title: "System overview & health",
      sub: "Automatic checks for SYSTEM-ENGINEERING",
      checkNote: "each check is listed individually",
      explain: "Quick summary: how many checks pass (PASS), warn (WARN), or fail (FAIL).",
      evidenceNote: "Every value keeps its real source (turn on “Advanced view” to inspect technical tags).",
      focusTitle: "Items needing review",
      fix: "How to fix",
      fixIntro: "The console never runs fixes automatically. Copy these commands into a terminal and re-check.",
      fixCheck: "Re-run diagnostics",
      fixApply: "Reinstall and regenerate adapters",
      fixDocs: "If the failure is documentation, rebase the coverage baseline"
    },
    healthCmd: {
      title: "Engine health (CMD-0016)",
      sub: "se health · engine envelope",
      declared: "declared",
      implemented: "implemented",
      invocable: "invokable now",
      mutates: "writes canonical",
      note: "note",
      helper: "`declared` comes from COMMANDS/commands.json; `invokable now` includes a real engine probe. They are shown separately on purpose."
    },
    capabilities: {
      title: "Tools & capabilities",
      sub: "Services ready to assist your projects",
      state: "state",
      available: "available",
      providers: "providers",
      explain: "Tools connected to validate, analyze, and automate project workflows.",
      callout: "Capabilities belong to the environment, not to an individual project."
    },
    inventory: {
      title: "Contract inventory",
      sub: "declared by se vs observed by the console",
      item: "item",
      declared: "se declares",
      observed: "console observes",
      state: "state"
    },
    lifecycle: {
      title: "How a project progresses",
      sub: "The 9 phases and quality gates (G0–G8)",
      statesLabel: "Phases: ",
      explain: "Every project moves through these phases in order. Each gate (G0–G8) is a checkpoint before moving forward; click any gate to see its requirements."
    },
    components: {
      agentsTitle: "Registered agents",
      agentsCount: "agents",
      skillsCount: "skills",
      id: "id",
      role: "role / description",
      source: "source",
      skillsTitle: "Skills",
      policiesTitle: "Skills, policies, domains & commands",
      policiesCount: "policies",
      domainsCount: "domains",
      policiesHeading: "Policies",
      domainsHeading: "Domains",
      commandsHeading: "se commands"
    },
    projects: {
      title: "Projects",
      explain: "Your registered projects, which phase they are in, and what comes next.",
      flowTitle: "Project path",
      flowHelp: "The highlighted dot shows the current phase; previous ones are completed.",
      managedCount: "managed",
      unmanagedCount: "unmanaged",
      location: "in PROJECTS/",
      honesty: "A project without PROJECT.json appears as UNMANAGED (its state is never invented).",
      lifecycle: "Phase: ",
      unmanagedExplain: "This folder has no PROJECT.json, so it is not tracked through phases.",
      changeLogo: "Change project logo",
      gateOk: "Gate {gate} is approved (PASS): the project can advance.",
      gateOkTo: "Gate {gate} is approved (PASS): the project can advance to {to}.",
      gateWarn: "Gate {gate} is {status}: needs review before advancing.",
      gateWarnTo: "Gate {gate} is {status}: needs review before advancing to {to}.",
      gateFail: "Gate {gate} is {status}: resolve pending items before advancing.",
      gateFailTo: "Gate {gate} is {status}: resolve pending items before advancing to {to}.",
      gateUnknown: "Could not determine project state (UNKNOWN).",
      countsPass: "All {pass} evaluated gates pass (PASS): no known blockers.",
      countsWarn: "No gate fails, but {warn} await human confirmation (MANUAL).",
      countsFail: "There are {fail} failing gates (FAIL) and {warn} pending (MANUAL).",
      countsUnknown: "Could not evaluate {unknown} gates (UNKNOWN).",
      memoryTitle: "Where are you & what’s next?",
      memorySub: "Automatic summary generated from the current project state.",
      currentFocusLabel: "Current state:",
      currentFocusPlaceholder: "E.g. Fixing the login UI and connecting the installer...",
      nextStepsLabel: "Next steps (in order):",
      addNextStep: "Add step",
      newStepPlaceholder: "E.g. Connect authentication API to backend",
      notesLabel: "Notes:",
      addNote: "Add note",
      newNotePlaceholder: "E.g. The login endpoint is at /api/auth/login",
      doneStep: "Done",
      pendingStep: "Pending",
      deleteStep: "Delete step",
      deleteNote: "Delete note",
      updateNote: "Save note",
      contextLabel: "General context:",
      contextPlaceholder: "E.g. Working on the UI and the installer...",
      noNextSteps: "No next steps defined",
      noNotes: "No notes",
      noContext: "No additional context"
    },
    detail: {
      unmanagedStrong: "This directory is not a SYSTEM-ENGINEERING managed project",
      unmanagedExplain: "Not tracked through phases because it has no PROJECT.json.",
      unmanagedConflicts: "Conflicts reported by the engine",
      unmanagedReadonly: "The console does not create PROJECT.json or invent state for this directory.",
      owner: "owner: ",
      gateMatrixTitle: "Quality gates (G0–G8)",
      gateMatrixSub: "Click any gate to inspect requirements or attest approval",
      gateManualNote: "MANUAL means it is waiting for your human confirmation before advancing.",
      lifecycleTitle: "Phase & next step",
      lifecycleSub: "Where this project is heading",
      lcState: "current phase",
      lcNext: "next phase",
      lcDeclared: "recorded transitions",
      lcMigrations: "migrations",
      nextExplain: "Which gate must be completed to move to the next phase.",
      nextFail: "To advance to {to}, first resolve: {conds}.",
      nextManual: "To advance to {to}, human confirmation is needed on: {conds}.",
      nextClearOne: "Gate {gates} is approved (PASS): ready to advance to {to}.",
      nextClearMany: "Gates {gates} are approved (PASS): ready to advance to {to}.",
      nextUnknown: "Advancing to {to} requires clearing {gates} (detail UNKNOWN).",
      nextNone: "No transition is declared from the current phase.",
      healthTitle: "Engine health (CMD-0016)",
      healthSub: "se health · engine envelope",
      healthState: "state",
      healthPresent: "health (presentation)",
      healthAvailable: "available",
      healthReason: "reason",
      healthHelper: "The engine is the authority; the console does not re-order or re-score this envelope.",
      healthRawLabel: "view raw se.health envelope",
      healthNoEnvelope: "Envelope unavailable (UNKNOWN). No synthetic one is produced.",
      manifestTitle: "PROJECT.json manifest",
      manifestSub: "Project identity file",
      manifestSchema: "schema valid",
      discoveryTitle: "Discovery",
      discoverySub: "Initial findings, unknowns, and risks",
      discoveryNoSummary: "no summary recorded",
      discoveryFindings: "findings",
      discoveryUnknowns: "unknowns",
      discoveryAssumptions: "assumptions",
      discoveryConstraints: "constraints",
      discoveryRisks: "risks",
      discoveryReviewed: "reviewed by",
      discoveryHelper: "Discovery summarizes what is known and what still needs confirmation at the start."
    },
    records: {
      title: "Work items (Records)",
      sub: "Click any row to inspect its items",
      colType: "type",
      colDisk: "on disk",
      colReview: "in review",
      colInvalid: "invalid",
      explain: "Objectives, requirements, tasks, evidence, and decisions stored in this project.",
      helper: "'on disk' counts files; 'in review' uses se review counts (may differ for special record types).",
      itemSuffix: " item(s)",
      linksTitle: "Incoming links",
      linksNone: "No incoming links recorded.",
      explorerTitle: "Explore records (JSON + AUTO-02 trace)",
      explorerSub: "Read-only technical inspection",
      traceLabel: "view AUTO-02 trace (se context --scope trace --focus)",
      cardSub: "canonical record + AUTO-02 trace",
      explorerHelper: "Shows exact canonical JSON and the AUTO-02 technical trace reconstructed by the engine."
    },
    trace: {
      title: "Traceability & integrity",
      sub: "How objectives, tasks, and evidence connect",
      gaps: "Pending links",
      links: "Link notes"
    },
    context: {
      title: "AUTO-02 context (se context)",
      sub: "context reconstruction",
      deepTitle: "scope deep (no focus)",
      deepHelper: "AUTO-02 is focus-driven: without --focus, scope>=work legitimately returns an empty work set.",
      deepNote: "This is SE behavior, not a data gap."
    },
    audit: {
      title: "Change history (mutation log)",
      entries: "entries (read-only)",
      colSeq: "#",
      colRecord: "record",
      colField: "field",
      colValue: "value",
      empty: "no change records",
      helper: "Normalization: comma-separated ids are interpreted as a list; the raw value is preserved for audit."
    },
    attention: {
      title: "Needs your attention",
      projectTitle: "Needs your attention in this project",
      intro: "Prioritized list of blockers (BLOCKED) and warnings (WARNING). Click any row to see recommended steps.",
      orderNote: "order indicates attention priority",
      groupNote: "Grouped by project: start from the top, resolving blockers first.",
      groupByLabel: "Group by",
      cause: "common cause",
      projectGroup: "project",
      muteTitle: "Hide repeated notices (this browser only)",
      mutedNote: "hidden cause(s)",
      unmuteAll: "Show all",
      openProject: "Open project",
      projectColumn: "project",
      resolveFirst: "Resolution order",
      severity: "priority",
      area: "area",
      detail: "detail",
      evidence: "source",
      actions: "Actions",
      empty: "All clear: nothing needs attention right now.",
      total: "total"
    },
    reports: {
      title: "Quick reports",
      intro: "Pick a project and run a read-only report. It never modifies files or changes project state.",
      project: "Project",
      gate: "Gate",
      scope: "Scope (Health only)",
      run: "Run",
      hint: "Select a project above and click any of the 4 reports to view the result.",
      error: "Could not run the report"
    },
    search: {
      title: "Search across all projects",
      intro: "Quickly find any project, requirement (REQ-), task (TASK-), decision (ADR-), evidence (EVD-), or saved note.",
      placeholder: "Type at least 2 letters or an ID (e.g. REQ-, TASK-, SHEMASEG)...",
      button: "Search",
      empty: "No matches found for this query.",
      error: "Search failed"
    },
    action: {
      checkpoint: "Register progress",
      close: "Close execution",
      attest: "Approve transition"
    },
    drawer: {
      close: "Close detail",
      gateTitle: "Gate detail",
      recordTitle: "Record detail",
      openGate: "View gate detail",
      openRecord: "View record detail",
      gateId: "gate",
      gateName: "name",
      gateFlow: "transition",
      gateVerdict: "Verdict",
      gateStatus: "state",
      gateHealth: "health",
      gateConditions: "Conditions",
      gateConflicts: "Engine conflicts",
      noConditions: "The engine reports no conditions for this gate.",
      gateHelper: "Each condition comes from se gate; the console does not recalculate or average it.",
      gateNotEvaluated: "This is the gate as defined by the framework. Its verdict (conditions and conflicts) is per-project: it is queried from a managed project.",
      recordHelper: "Same canonical record and AUTO-02 trace as the project view; GET-only reading.",
      blocked_hint: "Blocked",
      blocked_hint_detail: "The project cannot advance to {to} until gate {gates} is resolved. See Attention for the steps to follow.",
      warning_hint: "Review before advancing",
      warning_hint_detail: "Gate {gates} has pending conditions. Review them in Attention before advancing to {to}.",
      ready_hint: "Ready to advance",
      ready_hint_detail: "Gate {gates} already passes. The project can advance to {to}.",
      what_happens: "What happens",
      what_to_do: "What to do",
      view_details: "View details",
      steps_to_follow: "Steps to follow",
      blocked_explain: "This item is blocked. It cannot be advanced until resolved.",
      warning_explain: "This item has a warning. Review it soon; it does not block the project by itself.",
      info_explain: "Information to review.",
      no_steps: "No specific steps defined yet.",
      where_it_belongs: "Where it belongs",
      actions_available: "Actions available",
      step_receipt: "Register the execution evidence (receipt) for the task.",
      step_artifact: "Review and fix the indicated artifact file.",
      step_gate: "Review the gate conditions and resolve the failing ones.",
      step_evidence: "Provide the missing evidence for the indicated record.",
      step_acceptance: "Complete the user acceptance evidence (UAT).",
      step_release: "Publish the release and link it to the evidence.",
      step_operations: "Create the operations document (docs/operations.md).",
      step_generic: "Review the item detail and resolve what applies."
    }
  };

  var currentLang = "es";
  function __t(path) {
    var langObj = currentLang === "en" ? LANG_EN : LANG_ES;
    var parts = path.split(".");
    var cur = langObj;
    for (var i = 0; i < parts.length; i++) {
      if (!cur || typeof cur !== "object") return path;
      cur = cur[parts[i]];
    }
    return cur === undefined ? path : cur;
  }
  var HEADER_LABELS = {
    es: {
      overview: "Resumen",
      projects: "Proyectos",
      attention: "Atención",
      graph: "Grafo & Orquestación",
      reports: "Informes",
      search: "Buscar",
      refresh: "Actualizar",
      advanced: "Vista avanzada",
      token: "🔑 Token",
      save: "Guardar"
    },
    en: {
      overview: "Overview",
      projects: "Projects",
      attention: "Attention",
      graph: "Graph & Orchestration",
      reports: "Reports",
      search: "Search",
      refresh: "Refresh",
      advanced: "Advanced view",
      token: "🔑 Token",
      save: "Save"
    }
  };
  function syncHeaderLabels() {
    var L = HEADER_LABELS[currentLang === "en" ? "en" : "es"];
    Array.prototype.forEach.call(document.querySelectorAll(".tab[data-view]"), function (t) {
      var k = t.getAttribute("data-view");
      if (L[k]) t.textContent = L[k];
    });
    var lr = document.getElementById("lbl-refresh"); if (lr) lr.textContent = L.refresh;
    var la = document.getElementById("lbl-advanced"); if (la) la.textContent = L.advanced;
    var ts = document.getElementById("token-summary"); if (ts) ts.textContent = L.token;
    var sb = document.getElementById("btn-save-token"); if (sb) sb.textContent = L.save;
  }
  function setLang(code) {
    currentLang = code === "en" ? "en" : "es";
    document.documentElement.setAttribute("lang", currentLang);
    try { localStorage.setItem("se-console-lang", currentLang); } catch (e) {}
    syncHeaderLabels();
    if (state.view === "project" && state.project) openProject(state.project);
    else go(state.view);
  }

  function initLang() {
    var saved = null;
    try { saved = localStorage.getItem("se-console-lang"); } catch (e) {}
    if (saved === "en") {
      currentLang = "en";
      document.documentElement.setAttribute("lang", "en");
    }
    syncHeaderLabels();
    var sel = document.getElementById("sel-lang");
    if (sel) sel.value = currentLang;
  }

  // ------------------------------------------------------- advanced mode
  var ADV_KEY = "se-console-advanced";
  function isAdvancedMode() {
    return document.body.classList.contains("mode-advanced");
  }
  function setAdvancedMode(on) {
    var active = !!on;
    document.body.classList.toggle("mode-advanced", active);
    var chk = document.getElementById("chk-advanced");
    if (chk) chk.checked = active;
    Array.prototype.forEach.call(document.querySelectorAll("details.adv-section"), function (d) {
      d.open = active;
    });
    try { localStorage.setItem(ADV_KEY, active ? "1" : "0"); } catch (e) {}
  }
  function initAdvancedMode() {
    var saved = false;
    try { saved = localStorage.getItem(ADV_KEY) === "1"; } catch (e) {}
    setAdvancedMode(saved);
    var chk = document.getElementById("chk-advanced");
    if (chk) {
      chk.addEventListener("change", function () {
        setAdvancedMode(!!chk.checked);
      });
    }
  }
  function advSection(title, kids) {
    var d = el("details", { class: "adv-section" }, [
      el("summary", { text: title }),
      el("div", { class: "adv-section-body" }, kids)
    ]);
    if (isAdvancedMode()) d.open = true;
    return d;
  }

  // ---------------------------------------------------------------- utils
  function el(tag, attrs, kids) {
    var n = document.createElement(tag);
    if (attrs) {
      Object.keys(attrs).forEach(function (k) {
        if (k === "class") n.className = attrs[k];
        else if (k === "text") n.textContent = attrs[k];
        else if (k === "html") n.innerHTML = attrs[k];
        else if (k.slice(0, 2) === "on") n.addEventListener(k.slice(2), attrs[k]);
        else if (attrs[k] !== null && attrs[k] !== undefined && attrs[k] !== false) n.setAttribute(k, attrs[k]);
      });
    }
    // Accept a node, an array of nodes, a string, or nothing. Normalising here
    // keeps call sites free of wrapper arrays and removes a whole error class.
    var list = kids === undefined || kids === null ? [] :
      (Array.isArray(kids) ? kids : [kids]);
    list.forEach(function (c) {
      if (c === null || c === undefined || c === false) return;
      n.appendChild(typeof c === "string" || typeof c === "number"
        ? document.createTextNode(String(c)) : c);
    });
    return n;
  }

  function get(path, obj) {
    var parts = path.split("."), cur = obj;
    for (var i = 0; i < parts.length; i++) {
      if (cur === null || cur === undefined) return undefined;
      cur = cur[parts[i]];
    }
    return cur;
  }

  /* A "fact" from the API is {value, epistemic, source, note}. */
  function fact(path, obj, fallback) {
    var f = get(path, obj);
    if (f === undefined || f === null) return { value: undefined, epistemic: "UNKNOWN", source: "—", note: null };
    if (f && typeof f === "object" && "epistemic" in f) return f;
    return { value: f, epistemic: "OBSERVED", source: "—", note: null };
  }

  function isEmpty(v) {
    return v === undefined || v === null || v === "" ||
      (Array.isArray(v) && v.length === 0);
  }

  /** Render a value with its provenance. Empty -> explicit UNKNOWN + reason. */
  function val(path, obj, opts) {
    opts = opts || {};
    var f = fact(path, obj);
    var span = el("span", { class: opts.cls || "" });
    if (isEmpty(f.value) && f.value !== 0) {
      // The UNKNOWN chip *is* the epistemic statement here. Appending a second
      // OBSERVED/DERIVED tag would read as a contradiction.
      span.appendChild(el("span", {
        class: "tag tag-UNKNOWN",
        title: "fuente declarada: " + (f.source || "—") + (f.note ? " · " + f.note : "")
      }, "UNKNOWN"));
      if (opts.reason !== false) {
        span.appendChild(el("span", { class: "muted", text: " " + (f.note || "no observado") }));
      }
      return span;
    }
    span.appendChild(document.createTextNode(opts.fmt ? opts.fmt(f.value) : String(f.value)));
    if (opts.tags !== false) {
      span.appendChild(document.createTextNode(" "));
      span.appendChild(epTag(f.epistemic, f.source));
    }
    return span;
  }

  function epTag(epistemic, source) {
    var ep = epistemic || "UNKNOWN";
    var cls = "tag tag-" + ep + (ep !== "UNKNOWN" ? " ep-adv" : "");
    var tg = el("span", {
      class: cls,
      text: ep,
      title: source ? "fuente: " + source : "sin fuente declarada"
    });
    return tg;
  }

  function healthChip(health, label) {
    return el("span", { class: "health-chip health-" + (health || "UNKNOWN") }, [
      el("span", { class: "chip-dot" }),
      el("span", { class: "chip-label", text: label || health || "UNKNOWN" })
    ]);
  }

  function statusChip(status) {
    var s = status || "UNKNOWN";
    return el("span", { class: "status-chip status-" + s, text: s });
  }

  // ---------------------------------------------------------------- token
  function getToken() {
    try { return sessionStorage.getItem("se-console-token") || ""; } catch (e) { return ""; }
  }
  function setToken(v) {
    try { sessionStorage.setItem("se-console-token", v || ""); } catch (e) {}
  }

  function labelForAction(id) {
    if (id === "run.checkpoint") return __t("action.checkpoint");
    if (id === "run.close") return __t("action.close");
    if (id === "transition.attest") return __t("action.attest");
    return id;
  }

  var MANUAL_GATE_GUIDE = {
    "G1.5": {
      es: "Confirmas que revisaste el descubrimiento (discovery.json, objetivo, alcance e incógnitas) y autorizas pasar a PLANIFICACIÓN.",
      en: "You confirm you reviewed discovery (discovery.json, objective, scope and unknowns) and authorize moving to PLANNING."
    },
    "G3.5": {
      es: "Confirmas que revisaste los requisitos y el plan de tareas y autorizas pasar a IMPLEMENTACIÓN (ACTIVE).",
      en: "You confirm you reviewed requirements and task plan and authorize moving to implementation (ACTIVE)."
    },
    "G5.3": {
      es: "Confirmas que revisaste las pruebas, evidencias (EVD) y resultados de verificación y apruebas pasar a ACEPTACIÓN.",
      en: "You confirm you reviewed tests, evidence (EVD) and verification results and approve moving to ACCEPTANCE."
    },
    "G6.3": {
      es: "Confirmas la aceptación final del dueño (UAT) y autorizas la liberación del producto (RELEASED).",
      en: "You confirm owner acceptance (UAT) and authorize releasing the product (RELEASED)."
    },
    "G8.3": {
      es: "Confirmas que el monitoreo y las alertas operativas están definidos para pasar a OPERACIÓN (OPERATING).",
      en: "You confirm monitoring and alerting are defined before moving to OPERATING."
    }
  };

  function manualConditionGuide(cid) {
    var entry = MANUAL_GATE_GUIDE[cid];
    if (!entry) return "";
    return currentLang === "en" ? entry.en : entry.es;
  }

  function gatePhaseLabel(phase, attestedRecord) {
    if (phase === "COMPLETED") {
      if (attestedRecord && attestedRecord.at) {
        return currentLang === "en" ? "Attested" : "Atestado";
      }
      return currentLang === "en" ? "Completed" : "Completado";
    }
    if (phase === "CURRENT") {
      return currentLang === "en" ? "Current step" : "Paso actual";
    }
    if (phase === "FUTURE") {
      return currentLang === "en" ? "Future stage" : "Etapa futura";
    }
    return "";
  }

  function executeAction(actionId, item, projectRel) {
    var token = getToken();
    if (!token) {
      alert("Falta el token. Pegalo una vez en la cabecera (guardado en sessionStorage). Ruta: ~/.config/se-console/token");
      return;
    }

    var params = {};
    if (actionId === "run.checkpoint") {
      var nextStep = prompt("next_step (opcional):", item.detail || "");
      if (nextStep === null) return;
      if (nextStep) params.next_step = nextStep;
      var completed = prompt("completed (opcional, separado por comas):", "");
      if (completed === null) return;
      if (completed.trim()) params.completed = completed.trim();
      var pending = prompt("pending (opcional, separado por comas):", "");
      if (pending === null) return;
      if (pending.trim()) params.pending = pending.trim();
      var blocked = prompt("blocked (opcional, separado por comas):", "");
      if (blocked === null) return;
      if (blocked.trim()) params.blocked = blocked.trim();
    } else if (actionId === "run.close") {
      var state = prompt("state (COMPLETED|FAILED|BLOCKED|CANCELLED):", "");
      if (state === null) return;
      params.state = state.trim();
      var summary = prompt("summary (opcional):", "");
      if (summary === null) return;
      if (summary.trim()) params.summary = summary.trim();
      var by = prompt("by (opcional):", "");
      if (by === null) return;
      if (by.trim()) params.by = by.trim();
    } else if (actionId === "transition.attest") {
      // action_params comes from read_model.build_attention: { from, to, gate_id, gate_name, conditions[], context[] }
      var ap = item && item.action_params;
      if (!ap || !ap.to || !ap.conditions || !ap.conditions.length) {
        alert("Faltan parámetros de transición: to y conditions son obligatorios.");
        return;
      }
      params.to = ap.to;
      params.conditions = ap.conditions;

      // Show clear transition + plain-language meaning of each manual condition
      var ctx = ap.context || [];
      var detailLines = ctx.map(function (c) {
        var guide = manualConditionGuide(c.id);
        var line = "- " + (c.id || "?") + ": " + (c.description || c.detail || "sin descripción");
        if (guide) line += "\n  → " + guide;
        return line;
      }).join("\n");

      var flowLabel = (ap.from ? (ap.from + " → ") : "") + ap.to;
      var gateHeader = ap.gate_id ? (" (" + ap.gate_id + (ap.gate_name ? " · " + ap.gate_name : "") + ")") : "";
      var defaultReason = (currentLang === "en"
        ? "Owner attestation for " + flowLabel + " (" + ap.conditions.join(", ") + "): reviewed and approved."
        : "Atestación humana " + ap.conditions.join(", ") + " (" + flowLabel + "): revisado y aprobado.");

      var reasonPrompt = (currentLang === "en"
        ? "Attestation reason for " + projectRel + "\nTransition: " + flowLabel + gateHeader + "\n\nConditions:\n" + detailLines + "\n\nWrite the attestation reason to record in PROJECT.json:"
        : "Motivo de atestación para " + projectRel + "\nTransición: " + flowLabel + gateHeader + "\n\nQué estás certificando:\n" + detailLines + "\n\nEscribe el motivo que quedará registrado en PROJECT.json:");
      var reason = prompt(reasonPrompt, defaultReason);
      if (reason === null) return;
      if (!reason.trim()) {
        alert(currentLang === "en" ? "Attestation cancelled: a reason is required." : "Attest cancelado: se requiere un motivo.");
        return;
      }
      params.attest = reason.trim();

      var confirmMsg = (currentLang === "en"
        ? "Confirm human attestation for " + flowLabel + gateHeader + ".\nConditions: " + ap.conditions.join(", ") + "\n\nType 'ATTEST' to confirm (uppercase required):"
        : "Confirmar firma humana para " + flowLabel + gateHeader + ".\nCondiciones: " + ap.conditions.join(", ") + "\n\nEscribe 'ATTEST' para confirmar (mayúsculas requeridas):");
      var attest = prompt(confirmMsg, "");
      if (attest === null) return;
      if (attest !== "ATTEST") {
        alert("Attest cancelado: se esperaba 'ATTEST' exacto.");
        return;
      }

      var by = prompt(currentLang === "en" ? "Signed by (optional, human identifier):" : "Firmado por (opcional, ej. tu usuario Owner):", ap.owner || "");
      if (by === null) return;
      if (by.trim()) params.by = by.trim();
    }

    var payload = {
      action: actionId,
      project: projectRel,
      // The attention title reads "RUN RUN-0001 blocked": a pattern like
      // /RUN ([^-\s]+)/ matches the word "RUN" and drops the id. Prefer the
      // evidence path ("runs/RUN-0001.json") and match the id shape directly.
      run: ((item.evidence || "").match(/RUN-\d+/) || (item.title || "").match(/RUN-\d+/) || [""])[0],
      params: params,
      idempotency_key: (typeof crypto !== "undefined" && crypto.randomUUID) ? crypto.randomUUID() : ("k-" + Date.now())
    };
    if (item.expected_revision) payload.expected_revision = item.expected_revision;

    fetch("/api/action", {
      method: "POST",
      headers: {
        "Accept": "application/json",
        "Content-Type": "application/json",
        "X-SE-Console-Token": token
      },
      body: JSON.stringify(payload)
    }).then(function(r) {
      return r.json().then(function(j){ return {status:r.status, body:j}; });
    }).then(function(res){
      var out = JSON.stringify(res.body, null, 2);
      alert("HTTP " + res.status + "\n" + out);
      if (res.status >= 200 && res.status < 300) {
        go(state.view || "project", state.project || projectRel);
      }
    }).catch(function(e){
      alert("Error: " + e.message);
    });
  }



  function panel(title, sub, bodyKids, bodyClass) {
    return el("section", { class: "panel" }, [
      el("div", { class: "panel-head" }, [
        el("div", {}, [
          el("h2", { class: "panel-title", text: title }),
          sub ? el("p", { class: "panel-sub", text: sub }) : null
        ])
      ]),
      el("div", { class: "panel-body " + (bodyClass || "") }, bodyKids)
    ]);
  }

  function kv(pairs) {
    var dl = el("dl", { class: "kv" });
    pairs.forEach(function (p) {
      if (!p) return;
      dl.appendChild(el("dt", { text: p[0] }));
      var dd = el("dd");
      var v = p[1];
      if (typeof v === "string" || typeof v === "number") dd.textContent = String(v);
      else if (v) dd.appendChild(v);
      dl.appendChild(dd);
    });
    return dl;
  }

  function list(items, render) {
    if (!items || !items.length) return el("p", { class: "empty", text: "sin elementos" });
    var ul = el("ul", { class: "list" });
    items.forEach(function (i) { ul.appendChild(render(i)); });
    return ul;
  }

  function bullets(items) {
    if (!items || !items.length) return el("p", { class: "empty", text: "—" });
    var d = el("div", { class: "bullets" });
    items.forEach(function (t) { d.appendChild(el("div", { class: "bullet", text: t })); });
    return d;
  }

  function raw(obj, label) {
    return el("details", { class: "raw" }, [
      el("summary", { text: label || "ver JSON observado" }),
      el("pre", { text: JSON.stringify(obj, null, 2) })
    ]);
  }

  // ---------------------------------------------------------------- fetch
  function api(path) {
    return fetch(path, { headers: { "Accept": "application/json" } }).then(function (r) {
      if (!r.ok) throw new Error(path + " -> HTTP " + r.status);
      return r.json();
    });
  }

  // ------------------------------------------------------------ lifecycle
  // DESIGN-5C option A. The console stops itself once nobody has asked it for
  // anything for a while, so the operator needs no "stop" button: closing this
  // page is enough. This ping is the cheap GET /api/heartbeat -- no SE read, no
  // subprocess -- and it is what tells the server a client is still here.
  //
  // Deliberate caveat (declared in DESIGN-5C 5/A, not hidden here): browsers
  // throttle timers in background tabs, so the ping can slow down while the tab
  // stays open. That is why the timeout the launcher uses is minutes, not
  // seconds.
  var HEARTBEAT_MS = 30000;
  function startHeartbeat() {
    function ping() {
      // The server may be stopping right now; a failed ping is not an error.
      fetch("/api/heartbeat", { headers: { "Accept": "application/json" } })
        .catch(function () {});
    }
    ping();
    setInterval(ping, HEARTBEAT_MS);
  }

  // ------------------------------------------------------- record explorer
  // Read-only disclosure over GET /api/record. It displays canonical bytes and
  // the engine's own AUTO-02 focus trace. There is deliberately no affordance
  // to create, edit or transition anything: the endpoint is GET-only and the
  // console is a viewer, not an editor.
  function recordExplorer(relPath, recs, focusType) {
    var host = el("div", { class: "recx" });
    var listBox = el("div", { class: "recx-ids" });   // siblings: persistent
    var out = el("div", { class: "recx-out" });        // detail: replaced

    function showRecord(type, id) {
      Array.prototype.forEach.call(listBox.querySelectorAll("[data-rec-id]"), function (b) {
        b.setAttribute("aria-pressed", b.getAttribute("data-rec-id") === id ? "true" : "false");
      });
      out.textContent = "cargando " + type + " " + id + "…";
      api("/api/record?rel_path=" + encodeURIComponent(relPath) +
          "&type=" + encodeURIComponent(type) + "&id=" + encodeURIComponent(id))
        .then(function (d) { out.textContent = ""; out.appendChild(recordCard(d, type, id)); })
        .catch(function (e) {
          out.textContent = "";
          out.appendChild(el("p", { class: "muted", text: "no se pudo leer el registro: " + e.message }));
        });
    }

    // The sibling list must survive a record selection, otherwise picking one
    // record destroys the only way to pick another.
    function idList(type) {
      var row = (recs || {})[type] || {};
      var ids = row.ids || [];
      listBox.textContent = "";
      if (row.absent) {
        listBox.appendChild(el("p", { class: "muted", text: type + ": el motor no declara este tipo — UNKNOWN, no 0." }));
        return;
      }
      if (!ids.length) {
        listBox.appendChild(el("p", { class: "muted", text: type + ": sin registros." }));
        return;
      }
      ids.forEach(function (id) {
        listBox.appendChild(el("button", {
          class: "chip chip-btn", type: "button", "data-rec-id": id,
          "aria-pressed": "false", text: id,
          onclick: function () { showRecord(type, id); }
        }));
      });
    }

    // Every declared record type is offered, including empty ones. Hiding a
    // type with zero records would be a silent absence; showing "sin registros"
    // states the fact. A type the engine does not declare at all is shown as
    // "—" (UNKNOWN), which is a different claim from zero.
    var types = Object.keys(recs || {});
    var first = (focusType && recs && recs[focusType]) ? focusType
      : types.filter(function (t) { return (recs[t].ids || []).length; })[0];

    host.appendChild(el("div", { class: "recx-types" }, types.map(function (t) {
      var n = ((recs[t] || {}).ids || []).length;
      return el("button", {
        class: "chip chip-btn", type: "button", text: t + " (" + (recs[t].absent ? "—" : n) + ")",
        "aria-pressed": t === first ? "true" : "false",
        onclick: function () {
          Array.prototype.forEach.call(host.querySelectorAll(".recx-types .chip"), function (b) {
            b.setAttribute("aria-pressed", "false");
          });
          this.setAttribute("aria-pressed", "true");
          out.textContent = "";
          idList(t);
          var ids = (recs[t].ids || []);
          if (ids.length) showRecord(t, ids[0]); else out.appendChild(el("p", { class: "muted", text: "sin registro que mostrar." }));
        }
      });
    })));
    host.appendChild(listBox);

    var firstIds = first ? ((recs[first] || {}).ids || []) : [];
    if (first && firstIds.length) { idList(first); showRecord(first, firstIds[0]); }
    else if (first) { idList(first); out.appendChild(el("p", { class: "muted", text: "sin registro que mostrar." })); }
    else { out.appendChild(el("p", { class: "muted", text: "sin registros." })); }

    return el("div", {}, [host, out]);
  }

  function recordCard(d, type, id) {
    var facts = d.record || {};
    var val = facts.value;
    var rows = [];
    Object.keys(val || {}).forEach(function (k) {
      var v = val[k];
      var shown = (v && typeof v === "object")
        ? (Array.isArray(v) ? (v.length ? v.length + __t("records.itemSuffix") : "[]") : JSON.stringify(v))
        : String(v);
      if (shown === "" || shown === "undefined" || shown === "null") shown = "UNKNOWN";
      rows.push([k, shown]);
    });
    var kids = [kv(rows)];

    var links = (d.inbound_links || {}).value;
    if (Array.isArray(links) && links.length) {
      kids.push(el("h3", { class: "panel-title", style: "font-size:13px;margin:14px 0 8px",
        text: __t("records.linksTitle") + " (" + links.length + ")" }));
      kids.push(bullets(links));
    } else {
      kids.push(el("p", { class: "muted", style: "font-size:12px",
        text: __t("records.linksNone") }));
    }

    var trace = (d.trace || d.context || {}).value;
    kids.push(el("div", { class: "tag-row", style: "margin-top:12px" }, [
      epTag(facts.epistemic || "UNKNOWN", facts.source || "unknown"),
      epTag("OBSERVED", "GET /api/record")
    ]));
    if (trace) kids.push(raw(trace, __t("records.traceLabel")));

    return panel(type + " · " + id, __t("records.cardSub"), kids, "tight");
  }

  // ---------------------------------------------------------------- drawer
  // Click-to-detail side drawer. It is a viewer only: every panel it renders
  // reuses data the page already fetched (the gates matrix, the framework gate
  // list) or the existing GET /api/record fetch-on-click. No new endpoint and
  // no new API shape are introduced.
  var _drawer = null;
  var drawerOpen = false;
  var drawerTrigger = null;
  var drawerKeyHandler = null;

  function drawerEls() {
    if (_drawer) return _drawer;
    var title = el("h2", { class: "drawer-title", id: "drawer-title" });
    var closeBtn = el("button", {
      type: "button", class: "btn btn-icon drawer-close",
      "aria-label": __t("drawer.close"), title: __t("drawer.close"),
      onclick: function () { closeDrawer(); }
    }, el("span", { "aria-hidden": "true", text: "✕" }));
    var body = el("div", { class: "drawer-body", id: "drawer-body" });
    var overlay = el("div", {
      class: "drawer-overlay", hidden: "hidden",
      onclick: function () { closeDrawer(); }
    });
    var panelEl = el("aside", {
      class: "drawer", id: "drawer", role: "dialog", "aria-modal": "true",
      "aria-labelledby": "drawer-title", tabindex: "-1", hidden: "hidden"
    }, [
      el("div", { class: "drawer-head" }, [title, closeBtn]),
      body
    ]);
    document.body.appendChild(overlay);
    document.body.appendChild(panelEl);
    _drawer = { overlay: overlay, panel: panelEl, title: title, body: body, closeBtn: closeBtn };
    return _drawer;
  }

  function openDrawer(title, node, trigger) {
    var d = drawerEls();
    d.title.textContent = title;
    d.body.textContent = "";
    if (node) d.body.appendChild(node);
    drawerTrigger = trigger || document.activeElement || null;
    d.overlay.hidden = false;
    d.panel.hidden = false;
    // Restart the slide-in from the off-screen state.
    d.panel.classList.remove("is-open");
    void d.panel.offsetWidth;
    d.panel.classList.add("is-open");
    d.overlay.classList.add("is-open");
    drawerOpen = true;
    document.body.classList.add("drawer-open");
    d.panel.focus();
    if (!drawerKeyHandler) {
      drawerKeyHandler = function (e) {
        if (e.key === "Escape" || e.key === "Esc") closeDrawer();
      };
      document.addEventListener("keydown", drawerKeyHandler);
    }
  }

  function closeDrawer() {
    if (!drawerOpen) return;
    var d = drawerEls();
    drawerOpen = false;
    d.panel.classList.remove("is-open");
    d.overlay.classList.remove("is-open");
    d.panel.hidden = true;
    d.overlay.hidden = true;
    document.body.classList.remove("drawer-open");
    if (drawerKeyHandler) {
      document.removeEventListener("keydown", drawerKeyHandler);
      drawerKeyHandler = null;
    }
    var tt = drawerTrigger;
    drawerTrigger = null;
    if (tt && tt.focus && document.contains(tt)) {
      try { tt.focus(); } catch (e) {}
    }
  }

  // Make an existing node activate on click and on Enter/Space, without
  // changing its tag or its CSS class (tests select `.gate` and `.proj-card`).
  function clickable(node, onActivate, label) {
    node.classList.add("is-clickable");
    node.setAttribute("role", "button");
    node.setAttribute("tabindex", "0");
    if (label) node.setAttribute("aria-label", label);
    node.addEventListener("click", function (e) { onActivate(e, node); });
    node.addEventListener("keydown", function (e) {
      if (e.key === "Enter" || e.key === " " || e.key === "Spacebar") {
        e.preventDefault();
        onActivate(e, node);
      }
    });
    return node;
  }

  function conditionNode(c) {
    var desc = c && (c.description || c.detail);
    return el("li", { class: "list-item" }, [
      el("div", { class: "li-main" }, [
        el("div", { class: "li-title mono", text: (c && c.id) || "—" }),
        desc ? el("div", { class: "li-sub", text: desc }) : null
      ]),
      statusChip((c && c.status) || "UNKNOWN")
    ]);
  }

  /* Gate detail. `evaluated` distinguishes a per-project verdict (full matrix
     entry: status, conditions, conflicts) from the framework definition shown
     on the overview, which carries no per-project verdict. */
  function gateDetailNode(gt, evaluated, projectCtx) {
    var phase = gt.lifecycle_phase || "";
    var attRec = gt.attested_record || null;
    var rows = [
      [__t("drawer.gateId"), el("span", { class: "mono", text: gt.id || "—" })],
      [__t("drawer.gateName"), gt.name || "—"],
      [__t("drawer.gateFlow"), el("span", { class: "mono",
        text: (gt.from_state || "?") + " → " + (gt.to_state || "?") })]
    ];
    if (evaluated && phase && phase !== "UNKNOWN") {
      rows.push([
        currentLang === "en" ? "Lifecycle phase" : "Fase en ciclo de vida",
        el("span", { class: "gate-phase-badge gate-phase-badge-" + phase, text: gatePhaseLabel(phase, attRec) })
      ]);
    }
    var kids = [kv(rows)];

    if (!evaluated) {
      kids.push(el("p", { class: "muted", style: "font-size:12px;margin-top:10px",
        text: __t("drawer.gateNotEvaluated") }));
      return el("div", {}, kids);
    }

    if (phase === "COMPLETED" && attRec) {
      kids.push(el("h3", { class: "drawer-sub", text: currentLang === "en" ? "Recorded attestation" : "Atestación registrada" }));
      kids.push(kv([
        [currentLang === "en" ? "Signed by" : "Firmado por", attRec.by || "—"],
        [currentLang === "en" ? "Date (UTC)" : "Fecha (UTC)", attRec.at ? String(attRec.at).slice(0, 19).replace("T", " ") : "—"],
        [currentLang === "en" ? "Reason" : "Motivo", attRec.attestation || "—"]
      ]));
    } else if (phase === "FUTURE") {
      kids.push(el("p", { class: "muted", style: "font-size:12px;margin-top:10px",
        text: currentLang === "en"
          ? "This gate applies once the project reaches " + (gt.from_state || "?") + ". No action is required yet."
          : "Esta puerta aplica al llegar al estado " + (gt.from_state || "?") + ". Todavía no requiere acción ni atestación." }));
    }

    var gstatus = get("status.value", gt);
    var eStatus = get("envelope_status.value", gt);
    kids.push(el("h3", { class: "drawer-sub", text: __t("drawer.gateVerdict") }));
    kids.push(kv([
      [__t("drawer.gateStatus"), gstatus ? statusChip(gstatus)
        : (eStatus ? el("span", { class: "status-chip status-UNKNOWN", text: eStatus + " · no evaluable" })
                   : statusChip("UNKNOWN"))],
      [__t("drawer.gateHealth"), healthChip(gt.health || "UNKNOWN")]
    ]));

    var conds = (gt.conditions && gt.conditions.value) || [];
    kids.push(el("h3", { class: "drawer-sub", text: __t("drawer.gateConditions") + " (" + conds.length + ")" }));
    kids.push(conds.length ? el("ul", { class: "list" }, conds.map(conditionNode))
                           : el("p", { class: "muted", text: __t("drawer.noConditions") }));

    var manualConds = gt.manual || [];
    var failingConds = gt.failing || [];
    if (phase === "CURRENT" && manualConds.length) {
      var guides = manualConds.map(function (c) {
        var gText = manualConditionGuide(c.id);
        return gText ? (c.id + ": " + gText) : "";
      }).filter(Boolean);
      if (guides.length) {
        kids.push(el("h3", { class: "drawer-sub", text: currentLang === "en" ? "What this attestation certifies" : "Qué certifica esta atestación" }));
        kids.push(bullets(guides));
      }
      if (!failingConds.length && projectCtx && projectCtx.projectRel) {
        kids.push(el("div", { style: "margin-top:12px" }, [
          el("button", {
            type: "button",
            class: "btn btn-small",
            text: (currentLang === "en" ? "Attest transition " : "Atestar transición ") + (gt.from_state || "?") + " → " + (gt.to_state || "?"),
            onclick: function () {
              closeDrawer();
              executeAction("transition.attest", {
                title: (gt.id || "") + " " + (gt.name || ""),
                evidence: "se gate --gate " + (gt.id || ""),
                expected_revision: projectCtx.manifestSha || null,
                action_params: {
                  from: gt.from_state,
                  to: gt.to_state,
                  gate_id: gt.id,
                  gate_name: gt.name,
                  owner: projectCtx.owner || "",
                  conditions: manualConds.map(function (c) { return c.id; }).filter(Boolean),
                  context: manualConds
                }
              }, projectCtx.projectRel);
            }
          })
        ]));
      } else if (failingConds.length) {
        kids.push(el("p", { class: "muted", style: "font-size:12px;margin-top:8px",
          text: currentLang === "en"
            ? "Resolve the FAIL conditions above before attesting this transition."
            : "Resuelve primero las condiciones en FAIL antes de firmar esta atestación." }));
      }
    }

    var conflicts = (gt.envelope_conflicts && gt.envelope_conflicts.value) || [];
    if (conflicts.length) {
      kids.push(el("h3", { class: "drawer-sub", text: __t("drawer.gateConflicts") }));
      kids.push(bullets(conflicts));
    }
    kids.push(el("p", { class: "muted", style: "font-size:12px;margin-top:10px",
      text: __t("drawer.gateHelper") }));
    return el("div", {}, kids);
  }

  function openGateDrawer(gt, evaluated, trigger, projectCtx) {
    openDrawer(__t("drawer.gateTitle") + " · " + (gt.id || ""), gateDetailNode(gt, evaluated, projectCtx), trigger);
  }

  function openRecordDrawer(type, relPath, recs, trigger) {
    openDrawer(__t("drawer.recordTitle") + " · " + type, el("div", { class: "drawer-explorer" }, [
      recordExplorer(relPath, recs, type),
      el("p", { class: "muted", style: "font-size:12px;margin-top:10px", text: __t("drawer.recordHelper") })
    ]), trigger);
  }

  // ---------------------------------------------------------------- header
  function renderHeader(sys) {
    var id = (sys && sys.identity) || {};
    document.getElementById("hdr-system").textContent = (id.name && id.name.value) || "SYSTEM-ENGINEERING";
    document.getElementById("hdr-version").textContent = "v" + ((id.version && id.version.value) || "—");
    var h = (sys && sys.health) || {};
    var chip = document.getElementById("hdr-health");
    chip.className = "health-chip health-" + (h.state || "UNKNOWN");
    chip.querySelector(".chip-label").textContent = h.state || "UNKNOWN";
    chip.setAttribute("title", "se doctor: " + ((h.se_status && h.se_status.value) || "UNKNOWN"));

    document.getElementById("ft-root").textContent = (sys && sys.se_root) || "—";
    var ts = (sys && sys.generated_at) || "";
    document.getElementById("ft-time").textContent = ts.replace("T", " ").replace("Z", " UTC");
  }

  function renderFooterMeta() {
    api("/api/provenance").then(function (p) {
      var f = document.getElementById("ft-fp");
      f.textContent = (p.fingerprint || "—").slice(0, 16);
      f.setAttribute("title", p.fingerprint || "");
    }).catch(function () {
      document.getElementById("ft-fp").textContent = "UNKNOWN";
    });
  }

  // ------------------------------------------------------- screen: overview
  // T18: "Arreglar" never executes anything. The console stays read-only: it
  // hands the operator the exact `se` commands for that doctor check, ordered
  // diagnosis first, and lets them copy each one to a real terminal.
  var FIX_COMMANDS = {
    adapter: "se adapter all --dry-run",
    baseline_ledger: 'se coverage rebase --reason "<motivo>" --by <actor>',
    runtime: "se setup --check",
    structure: "se setup --dry-run",
    required_files: "se setup --dry-run"
  };
  var FIX_NOTE = {
    adapter: "fixApply",
    baseline_ledger: "fixDocs"
  };

  function fixCommands(check) {
    var id = String((check && check.id) || "");
    var cmds = [
      { label: __t("health.fixCheck"), cmd: "se doctor" },
      { label: __t("health.fixCheck"), cmd: "se validate" }
    ];
    if (FIX_COMMANDS[id]) {
      cmds.push({ label: __t("health." + (FIX_NOTE[id] || "fixApply")), cmd: FIX_COMMANDS[id] });
    }
    return cmds;
  }

  function fixDrawer(check) {
    var body = el("div");
    body.appendChild(el("p", { class: "muted", text: __t("health.fixIntro") }));
    body.appendChild(el("div", { class: "callout", text: check.detail || check.description || check.id || "" }));
    fixCommands(check).forEach(function (entry) {
      var pre = el("pre", { class: "mono", style: "white-space:pre-wrap;margin:6px 0", text: entry.cmd });
      body.appendChild(el("div", { class: "tag-row", style: "margin-top:10px" }, [
        el("span", { class: "muted", text: entry.label + ": " }),
        pre,
        el("button", { type: "button", class: "btn btn-small", text: "copiar", onclick: function () {
          try {
            if (navigator.clipboard && navigator.clipboard.writeText) {
              navigator.clipboard.writeText(entry.cmd);
            } else {
              var ta = document.createElement("textarea");
              ta.value = entry.cmd;
              document.body.appendChild(ta);
              ta.select();
              document.execCommand("copy");
              document.body.removeChild(ta);
            }
          } catch (e) { /* clipboard can be blocked; the text stays selectable */ }
        } })
      ]));
    });
    openDrawer(__t("health.fix") + " · " + (check.id || ""), body);
  }

  function viewOverview() {
    // The overview renders only /api/system. It does not show an attention
    // table, so it does not fetch one: no unused requests, no dead route.
    return api("/api/system").then(function (sys) {
      state.system = sys;
      renderHeader(sys);
      var g = el("div", { class: "grid" });

      // --- engine outage banner ---------------------------------------
      var eng = (sys.health && sys.health.engine && sys.health.engine.value) || null;
      if (eng && eng.operational === false) {
        g.appendChild(el("div", { class: "col-12" }, [
          el("div", { class: "banner banner-BLOCKED", role: "status" }, [
            el("span", { class: "banner-tag", text: __t("outage.tag") }),
            el("div", {}, [
              el("div", { class: "banner-title", text: __t("outage.title") + (eng.reason || __t("outage.unknownReason")) }),
              el("div", { class: "banner-sub", text: __t("outage.sub") })
            ])
          ])
        ]));
      }

      // --- Row 1 (col-12): Welcome + System Health ---------------------
      var h = sys.health || {};
      var by = (h.by_status && h.by_status.value) || {};
      var failing = (h.failing_checks && h.failing_checks.value) || [];
      var warning = (h.warning_checks && h.warning_checks.value) || [];
      var issues = warning.concat(failing);

      var welcomeBar = el("div", { class: "welcome-bar" }, [
        el("div", { class: "welcome-copy" }, [
          el("h2", { text: currentLang === "en" ? "Your project control center" : "Tu centro de control de proyectos" }),
          el("p", { text: currentLang === "en"
            ? "Check if the system is healthy, see which phase each project is in, and spot what needs your attention."
            : "Aquí ves si el sistema está sano, en qué fase se encuentra cada proyecto y qué necesita tu atención." })
        ]),
        el("div", { class: "welcome-actions" }, [
          el("button", { type: "button", class: "btn btn-primary", text: currentLang === "en" ? "View projects" : "Ver proyectos", onclick: function () { go("projects"); } }),
          el("button", { type: "button", class: "btn", text: currentLang === "en" ? "Needs attention" : "Ir a Atención", onclick: function () { go("attention"); } }),
          el("button", { type: "button", class: "btn", text: currentLang === "en" ? "Search records" : "Buscar registros", onclick: function () { go("search"); } })
        ])
      ]);

      var hero = el("div", { class: "hero" }, [
        el("div", { class: "hero-state hero-" + (h.state || "UNKNOWN").toLowerCase(), text: h.state || "UNKNOWN" }),
        el("div", { class: "hero-meta" }, [
          el("p", { class: "mono", text: (h.summary && h.summary.value) || "—" }),
          el("div", { class: "tag-row", style: "margin-top:6px" }, [
            epTag("OBSERVED", "se doctor"),
            el("span", { class: "muted", style: "font-size:12px", text: __t("health.explain") })
          ])
        ])
      ]);
      var stats = el("div", { class: "stat-row", style: "margin-top:14px" }, [
        el("div", { class: "stat stat-pass" }, [el("div", { class: "stat-n", text: by.PASS || 0 }), el("div", { class: "stat-k", text: "PASS" })]),
        el("div", { class: "stat stat-warn" }, [el("div", { class: "stat-n", text: (by.WARN || 0) + (by.WARNING || 0) }), el("div", { class: "stat-k", text: "WARN" })]),
        el("div", { class: "stat stat-fail" }, [el("div", { class: "stat-n", text: by.FAIL || 0 }), el("div", { class: "stat-k", text: "FAIL" })])
      ]);
      var healthKids = [welcomeBar, hero, stats];
      if (issues.length) {
        healthKids.push(el("h3", { class: "panel-title", style: "margin:18px 0 8px;font-size:13px", text: __t("health.focusTitle") }));
        healthKids.push(list(issues, function (c) {
          return el("li", { class: "list-item" }, [
            el("div", { class: "li-main" }, [
              el("div", { class: "li-title", text: c.description || c.id }),
              el("div", { class: "li-sub", text: c.detail || "" })
            ]),
            el("div", { class: "tag-row" }, [
              statusChip(c.status),
              el("button", { type: "button", class: "btn btn-small", text: __t("health.fix"),
                            onclick: function () { fixDrawer(c); } })
            ])
          ]);
        }));
      } else {
        healthKids.push(el("p", { class: "muted", style: "margin-top:12px;font-size:12px", text: currentLang === "en" ? "All system checks are passing." : "Todas las comprobaciones del sistema están en orden." }));
      }
      g.appendChild(el("div", { class: "col-12" }, [
        panel(__t("health.title"), __t("health.sub"), healthKids)
      ]));

      // --- Row 2 Left (col-6): Lifecycle & 9 gates --------------------
      var states = (sys.lifecycle_framework && sys.lifecycle_framework.states && sys.lifecycle_framework.states.value) || [];
      var gates = (sys.lifecycle_framework && sys.lifecycle_framework.gates && sys.lifecycle_framework.gates.value) || [];
      var stageStrip = el("div", { class: "stage-strip", role: "list" });
      if (Array.isArray(states) && states.length) {
        states.forEach(function (s, idx) {
          var sid = (s && typeof s === "object") ? (s.id || "?") : String(s);
          var desc = (s && typeof s === "object" && s.description) ? s.description : phaseHint(sid);
          if (idx > 0) stageStrip.appendChild(el("span", { class: "stage-arrow", "aria-hidden": "true", text: "→" }));
          stageStrip.appendChild(el("span", { class: "stage-pill", role: "listitem", title: desc || sid, text: sid }));
        });
      }
      g.appendChild(el("div", { class: "col-6" }, [
        panel(__t("lifecycle.title"), __t("lifecycle.sub"), [
          stageStrip,
          el("div", { class: "gate-grid" },
            gates.map(function (gt) {
              var card = el("div", { class: "gate gate-UNKNOWN" }, [
                el("div", { class: "gate-head" }, [el("span", { class: "gate-id", text: gt.id })]),
                el("div", { class: "gate-name", text: gt.name || "" }),
                el("div", { class: "gate-flow", text: (gt.from_state || "?") + " → " + (gt.to_state || "?") })
              ]);
              return clickable(card, function () {
                openGateDrawer(gt, false, card);
              }, __t("drawer.openGate") + " " + gt.id);
            })),
          el("p", { class: "muted", style: "margin-top:12px;font-size:12px",
                    text: __t("lifecycle.explain") })
        ])
      ]));

      // --- Row 2 Right (col-6): Tools & Capabilities ------------------
      var caps = sys.capabilities || {};
      var byAvail = (caps.by_availability && caps.by_availability.value) || {};
      var prov = (caps.providers && caps.providers.value) || [];
      g.appendChild(el("div", { class: "col-6" }, [
        panel(__t("capabilities.title"), __t("capabilities.sub"), [
          kv([
            [__t("capabilities.state"), val("health", caps)],
            [__t("capabilities.available"), val("available_count", caps)],
            [__t("capabilities.providers"), el("span", { class: "count-pill", text: String(prov.length) })]
          ]),
          el("div", { class: "tag-row", style: "margin-top:12px" },
            Object.keys(byAvail).map(function (k) {
              return el("span", {
                class: "status-chip status-" + (k === "available" ? "PASS" : k === "unknown" ? "UNKNOWN" : k === "degraded" ? "WARN" : "FAIL"),
                text: k + ": " + byAvail[k]
              });
            })),
          el("p", { class: "muted", style: "margin-top:10px;font-size:12px", text: __t("capabilities.explain") }),
          prov.length ? el("div", { class: "cap-grid" }, prov.map(function (p) {
            return el("div", { class: "cap-card" }, [
              el("div", { class: "cap-card-head" }, [
                el("span", { class: "cap-card-name", text: p.provider }),
                statusChip(p.availability)
              ]),
              el("div", { class: "cap-card-list", text: (p.capabilities || []).join(", ") })
            ]);
          })) : el("p", { class: "empty", text: currentLang === "en" ? "No providers detected." : "Sin proveedores detectados." }),
          el("div", { class: "callout adv-only", style: "margin-top:12px" },
            __t("capabilities.callout"))
        ])
      ]));

      // --- Row 3 (col-12): Collapsible Advanced System Details --------
      var advGrid = el("div", { class: "grid" });

      // Identity
      var idRows = [
        [__t("identity.name"), val("identity.name", sys)],
        [__t("identity.version"), val("identity.version", sys)],
        [__t("identity.status"), val("identity.status", sys)],
        [__t("identity.description"), el("p", { class: "prose", text: (fact("identity.description", sys).value) || "" })],
        [__t("identity.schemaVersion"), val("identity.schema_version", sys)]
      ];
      var models = (fact("identity.models", sys).value) || {};
      if (Object.keys(models).length) {
        idRows.push([__t("identity.models"), el("div", { class: "tag-row" },
          Object.keys(models).map(function (k) {
            return el("span", { class: "count-pill", title: k, text: models[k] });
          }))]);
      }
      advGrid.appendChild(el("div", { class: "col-6" }, [
        panel(__t("identity.title"), __t("identity.sub"), [
          kv(idRows),
          el("p", { class: "muted", style: "margin-top:12px;font-size:12px" },
            __t("identity.sourceNote"))
        ], "tight")
      ]));

      // Inventory + CMD-0016 combined cleanly in col-6
      var inv = sys.inventory || {};
      var rows = (inv.alignment && inv.alignment.value) || [];
      var hc = sys.health_command || {};
      var invKids = [
        el("div", { class: "table-wrap" }, [
          el("table", { class: "table" }, [
            el("thead", {}, [el("tr", {}, [
              el("th", { text: __t("inventory.item") }), el("th", { text: __t("inventory.declared") }),
              el("th", { text: __t("inventory.observed") }), el("th", { text: __t("inventory.state") })
            ])]),
            el("tbody", {}, rows.map(function (r) {
              return el("tr", {}, [
                el("td", { text: r.item }),
                el("td", { class: "mono", text: r.declared === null ? "UNKNOWN" : r.declared }),
                el("td", { class: "mono", text: r.observed }),
                el("td", {}, [healthChip(r.state)])
              ]);
            }))
          ])
        ]),
        el("p", { class: "muted", style: "margin-top:10px;font-size:12px",
                  text: (inv.declared_statement && inv.declared_statement.value) || "" })
      ];
      if (hc.command_id) {
        invKids.push(el("hr", { class: "hr" }));
        invKids.push(el("h3", { class: "panel-title", style: "font-size:13px;margin-bottom:8px", text: __t("healthCmd.title") }));
        invKids.push(kv([
          [__t("healthCmd.declared"), (hc.declared || {}).value === true
            ? el("span", { class: "tag tag-OBSERVED", text: "si" })
            : el("span", { class: "tag tag-UNKNOWN", text: "no" })],
          [__t("healthCmd.implemented"), (hc.implemented || {}).value === true
            ? el("span", { class: "tag tag-OBSERVED", text: "si" })
            : el("span", { class: "tag tag-UNKNOWN", text: "no" })],
          [__t("healthCmd.invocable"), (hc.invocable || {}).value === true
            ? el("span", { class: "tag tag-OBSERVED", text: "si" })
            : el("span", { class: "tag tag-UNKNOWN", text: "no" })],
          [__t("healthCmd.mutates"), hc.mutates && hc.mutates.value === false
            ? el("span", { class: "tag tag-OBSERVED", text: "no (mutates=false)" })
            : el("span", { class: "tag tag-UNKNOWN", text: "UNKNOWN" })],
          [__t("healthCmd.note"), (hc.note || {}).value || "—"]
        ]));
      }
      advGrid.appendChild(el("div", { class: "col-6" }, [
        panel(__t("inventory.title"), __t("inventory.sub"), invKids, "tight")
      ]));

      // Agents (col-6)
      var agents = (sys.agents && sys.agents.value) || [];
      var skills = (sys.skills && sys.skills.value) || [];
      var policies = (sys.policies && sys.policies.value) || [];
      var domains = (sys.domains && sys.domains.value) || [];
      advGrid.appendChild(el("div", { class: "col-6" }, [
        panel(__t("components.agentsTitle"),
          agents.length + " " + __t("components.agentsCount"), [
          el("div", { class: "table-wrap" }, [
            el("table", { class: "table" }, [
              el("thead", {}, [el("tr", {}, [
                el("th", { text: __t("components.id") }), el("th", { text: __t("components.role") }), el("th", { text: __t("components.source") })
              ])]),
              el("tbody", {}, agents.map(function (a) {
                return el("tr", {}, [
                  el("td", { class: "mono", text: a.id }),
                  el("td", { text: a.role || a.description || "—" }),
                  el("td", { class: "mono", text: a.source || "" })
                ]);
              }))
            ])
          ])
        ], "tight")
      ]));

      // Skills (compact accordion) + Policies + Domains + Commands (col-6)
      advGrid.appendChild(el("div", { class: "col-6" }, [
        panel(__t("components.policiesTitle"),
          skills.length + " " + __t("components.skillsCount") + " · " + policies.length + " " + __t("components.policiesCount") + " · " + domains.length + " " + __t("components.domainsCount"), [
          el("h3", { class: "panel-title", style: "margin-bottom:6px;font-size:13px", text: __t("components.skillsTitle") }),
          el("div", {}, skills.map(function (s) {
            return el("details", { class: "skill-item" }, [
              el("summary", { text: s.id }),
              el("p", { text: s.description || "—" })
            ]);
          })),
          el("h3", { class: "panel-title", style: "margin:16px 0 8px;font-size:13px", text: __t("components.policiesHeading") }),
          el("div", { class: "tag-row" }, policies.map(function (p) {
            return el("span", { class: "count-pill", title: p.source, text: p.id });
          })),
          el("h3", { class: "panel-title", style: "margin:16px 0 8px;font-size:13px", text: __t("components.domainsHeading") }),
          el("div", { class: "tag-row" }, domains.map(function (d) {
            return el("span", { class: "count-pill", title: d.source, text: d.id });
          })),
          el("h3", { class: "panel-title", style: "margin:16px 0 8px;font-size:13px", text: __t("components.commandsHeading") }),
          el("div", { class: "tag-row" }, ((sys.command_surface && sys.command_surface.available.value) || [])
            .map(function (c) { return el("span", { class: "count-pill", text: c }); }))
        ], "tight")
      ]));

      g.appendChild(el("div", { class: "col-12" }, [
        advSection(
          currentLang === "en"
            ? "Technical system details (for advanced users)"
            : "Detalles técnicos del sistema (para conocedores)",
          [advGrid]
        )
      ]));

      return g;
    });
  }

  // ---------------------------------- friendly project summaries (T3)
  // Plain-language rollups for readers without a development background. They
  // never re-evaluate a gate or invent a verdict: they re-word the statuses and
  // counts the engine already returned, keeping contract literals verbatim.
  function fmt(tpl, vars) {
    return String(tpl).replace(/\{(\w+)\}/g, function (_m, k) {
      var v = vars ? vars[k] : undefined;
      return v === undefined || v === null || v === "" ? "—" : String(v);
    });
  }

  // One coloured chip per gate outcome. `status` drives the colour only; the
  // label carries the meaning in text.
  function outcomeChip(status, label) {
    return el("span", {
      class: "status-chip status-" + (status || "UNKNOWN"),
      text: label
    });
  }

  // Roll the already-fetched gate matrix into outcome counts (pass/warn/fail/
  // unknown) plus lifecycle phase counts (completed/currentFail/currentWarn/future).
  function gateOutcomeCounts(d) {
    var matrix = (d.gates && d.gates.matrix && d.gates.matrix.value) || [];
    var passing = (d.gates && d.gates.passing) || [];
    var manual = (d.gates && d.gates.manual) || [];
    var failing = (d.gates && d.gates.failing) || [];
    var pass = passing.length, warn = manual.length, fail = failing.length;
    var hasPhases = matrix.some(function (g) {
      return g && g.lifecycle_phase && g.lifecycle_phase !== "UNKNOWN";
    });
    var completed = 0, currentPass = 0, currentWarn = 0, currentFail = 0, future = 0;
    var currentIds = [];
    if (hasPhases) {
      matrix.forEach(function (g) {
        var ph = g.lifecycle_phase;
        if (ph === "COMPLETED") {
          completed += 1;
        } else if (ph === "CURRENT") {
          if (g.id) currentIds.push(g.id);
          if (g.health === "BLOCKED") currentFail += 1;
          else if (g.health === "WARNING") currentWarn += 1;
          else if (g.health === "HEALTHY") currentPass += 1;
        } else if (ph === "FUTURE") {
          future += 1;
        }
      });
    }
    return {
      total: matrix.length, pass: pass, warn: warn, fail: fail,
      unknown: Math.max(0, matrix.length - pass - warn - fail),
      hasPhases: hasPhases,
      completed: completed,
      currentPass: currentPass,
      currentWarn: currentWarn,
      currentFail: currentFail,
      future: future,
      currentIds: currentIds
    };
  }

  // One-line summary from a single evaluated gate (project list card).
  function gateSentence(gate, to) {
    var st = (gate && gate.status) || "UNKNOWN";
    var id = (gate && gate.id) || "";
    var g = String(st).toUpperCase();
    var tpl;
    if (g === "PASS" || g === "OK") tpl = to ? __t("projects.gateOkTo") : __t("projects.gateOk");
    else if (g === "FAIL" || g === "BLOCKED" || g === "ERROR" || g === "CRITICAL") {
      tpl = to ? __t("projects.gateFailTo") : __t("projects.gateFail");
    } else if (g === "WARN" || g === "WARNING" || g === "MANUAL" || g === "SKIP") {
      tpl = to ? __t("projects.gateWarnTo") : __t("projects.gateWarn");
    } else return __t("projects.gateUnknown");
    if (!id) return __t("projects.gateUnknown");
    return fmt(tpl, { gate: id, status: st, to: to });
  }

  // One-line summary from the whole-matrix outcome counts (detail hero).
  function countsSentence(counts) {
    if (!counts.total) return __t("projects.gateUnknown");
    if (counts.hasPhases) {
      var curLabel = counts.currentIds.length ? (" (" + counts.currentIds.join(", ") + ")") : "";
      if (counts.currentFail > 0) {
        return currentLang === "en"
          ? counts.completed + "/" + counts.total + " gates completed. Current step" + curLabel + " has " + counts.currentFail + " failing gate(s) to resolve before advancing."
          : counts.completed + "/" + counts.total + " gates completados. El paso actual" + curLabel + " tiene " + counts.currentFail + " gate(s) por completar antes de avanzar.";
      }
      if (counts.currentWarn > 0) {
        return currentLang === "en"
          ? counts.completed + "/" + counts.total + " gates completed. Current step" + curLabel + " is ready for human attestation."
          : counts.completed + "/" + counts.total + " gates completados. El paso actual" + curLabel + " está listo para tu atestación humana.";
      }
      if (counts.currentPass > 0) {
        return currentLang === "en"
          ? counts.completed + "/" + counts.total + " gates completed. Current step" + curLabel + " passes and can advance."
          : counts.completed + "/" + counts.total + " gates completados. El paso actual" + curLabel + " está en PASS y listo para avanzar.";
      }
      return currentLang === "en"
        ? counts.completed + "/" + counts.total + " gates completed."
        : counts.completed + "/" + counts.total + " gates completados.";
    }
    if (counts.fail > 0) return fmt(__t("projects.countsFail"), counts);
    if (counts.warn > 0) return fmt(__t("projects.countsWarn"), counts);
    if (counts.unknown > 0) return fmt(__t("projects.countsUnknown"), counts);
    return fmt(__t("projects.countsPass"), counts);
  }

  // Chips row + one plain sentence, shared by the list card and the hero.
  function projectSummaryLine(chips, sentence) {
    return el("div", { class: "proj-summary" }, [
      chips,
      el("p", { class: "proj-summary-line", text: sentence })
    ]);
  }

  function gateSummaryChips(counts) {
    var chips = el("div", { class: "tag-row" });
    if (counts.hasPhases) {
      var doneLabel = currentLang === "en" ? " completed" : " completados";
      var failLabel = currentLang === "en" ? " current FAIL" : " paso actual FAIL";
      var warnLabel = currentLang === "en" ? " awaiting attest" : " por atestar";
      var futureLabel = currentLang === "en" ? " future" : " etapa futura";
      chips.appendChild(outcomeChip("PASS", counts.completed + doneLabel));
      if (counts.currentFail > 0) chips.appendChild(outcomeChip("FAIL", counts.currentFail + failLabel));
      if (counts.currentWarn > 0) chips.appendChild(outcomeChip("WARN", counts.currentWarn + warnLabel));
      if (counts.currentPass > 0) chips.appendChild(outcomeChip("PASS", counts.currentPass + (currentLang === "en" ? " current PASS" : " paso actual PASS")));
      if (counts.future > 0) chips.appendChild(outcomeChip("UNKNOWN", counts.future + futureLabel));
      return chips;
    }
    chips.appendChild(outcomeChip("PASS", counts.pass + " PASS"));
    chips.appendChild(outcomeChip("WARN", counts.warn + " WARN"));
    chips.appendChild(outcomeChip("FAIL", counts.fail + " FAIL"));
    if (counts.unknown > 0) chips.appendChild(outcomeChip("UNKNOWN", counts.unknown + " UNKNOWN"));
    return chips;
  }

  // What unblocks the next transition, in plain Spanish (detail lifecycle
  // panel). Reuses the already-fetched gate matrix: only conditions the engine
  // itself marked FAIL or MANUAL on the transition's own gates are named.
  function nextTransitionSentence(nt, gates) {
    if (!nt || !nt.to) return __t("detail.nextNone");
    var ids = nt.gates || [];
    var byId = {};
    (gates || []).forEach(function (g) { if (g && g.id) byId[g.id] = g; });
    var fails = [], manuals = [], seen = 0;
    ids.forEach(function (gid) {
      var g = byId[gid];
      if (!g) return;
      seen += 1;
      var conds = (g.conditions && g.conditions.value) || [];
      conds.forEach(function (c) {
        if (c.status === "FAIL") fails.push(c.id || gid);
        else if (c.status === "MANUAL") manuals.push(c.id || gid);
      });
    });
    var to = nt.to;
    if (fails.length) return fmt(__t("detail.nextFail"), { to: to, conds: fails.join(", ") });
    if (manuals.length) return fmt(__t("detail.nextManual"), { to: to, conds: manuals.join(", ") });
    if (seen === ids.length && ids.length) {
      return ids.length === 1
        ? fmt(__t("detail.nextClearOne"), { gates: ids[0], to: to })
        : fmt(__t("detail.nextClearMany"), { gates: ids.join(", "), to: to });
    }
    return fmt(__t("detail.nextUnknown"), { gates: ids.join(", "), to: to });
  }

  // ------------------------------------------------------- screen: projects
  // Plain-language gloss for the framework's nine phases, so a reader without a
  // development background understands what the phase means. The framework
  // (se) stays the source of the phase ids and their order; these notes only
  // re-word what a phase is about and never add or remove one.
  var PHASE_HINT = {
    DRAFT: { es: "el proyecto quedó anotado, todavía no se empieza a trabajar", en: "the project has been noted down; work has not started yet" },
    DISCOVERY: { es: "se está identificando qué se necesita, qué se sabe y qué no", en: "identifying what is needed, what is known and what is not" },
    PLANNING: { es: "se definen los requisitos y el plan de trabajo", en: "requirements and the work plan are being defined" },
    ACTIVE: { es: "se está construyendo lo planificado", en: "the planned work is being built" },
    VERIFICATION: { es: "se comprueba que lo construido cumple lo pedido", en: "checking that what was built meets what was asked" },
    ACCEPTANCE: { es: "el responsable revisa y acepta el resultado", en: "the owner reviews and formally accepts the result" },
    RELEASED: { es: "ya existe una versión publicada", en: "a published version exists" },
    OPERATING: { es: "el sistema publicado está en uso", en: "the released system is in operation" },
    ARCHIVED: { es: "el proyecto quedó cerrado y guardado", en: "the project is closed and preserved" }
  };
  function phaseHint(id) {
    var h = PHASE_HINT[id] || {};
    return currentLang === "en" ? (h.en || "") : (h.es || "");
  }

  // ------------------------------------------------------- lifecycle flow
  function lifecycleStates() {
    var lf = state.system && state.system.lifecycle_framework;
    var st = lf && lf.states && lf.states.value;
    return Array.isArray(st) ? st.slice().sort(function (a, b) { return (a.order || 0) - (b.order || 0); }) : [];
  }
  function phaseIndex(stateId) {
    var states = lifecycleStates();
    for (var i = 0; i < states.length; i++) if (states[i].id === stateId) return i;
    return -1;
  }
  function lifecycleStepper(currentState) {
    var states = lifecycleStates();
    var idx = phaseIndex(currentState);
    if (!states.length || idx < 0) return null;
    var flow = el("div", { class: "flow", role: "list" }, states.map(function (s, i) {
      var cls = i < idx ? "is-done" : i === idx ? "is-current" : "is-todo";
      var step = el("div", { class: "flow-step " + cls, role: "listitem", title: s.description || "" }, [
        el("span", { class: "flow-dot", "aria-hidden": "true" }),
        el("span", { class: "flow-label", text: s.id })
      ]);
      step.setAttribute("aria-label", s.id + " · fase " + (i + 1) + " de " + states.length + (s.description ? " · " + s.description : ""));
      if (i === idx) step.setAttribute("aria-current", "step");
      return step;
    }));
    var cur = flow.querySelector(".is-current");
    if (cur) {
      requestAnimationFrame(function () {
        try { var left = cur.offsetLeft - (flow.clientWidth - cur.offsetWidth) / 2; flow.scrollLeft = left; } catch (e) {}
      });
    }
    return flow;
  }
  function lifecycleSentence(currentState) {
    var states = lifecycleStates();
    var idx = phaseIndex(currentState);
    if (idx < 0) return "";
    var i = idx + 1, n = states.length;
    var hint = phaseHint(states[idx].id) || states[idx].description || "";
    var es = "Est\u00e1s en la fase " + i + " de " + n + ": <strong>" + states[idx].id + "</strong> <span class=\"dim\">" + hint + "</span>";
    var en = "You are in phase " + i + " of " + n + ": <strong>" + states[idx].id + "</strong> <span class=\"dim\">" + hint + "</span>";
    return currentLang === "en" ? en : es;
  }

  // Map project dir_name to logo image files for visual identification on cards.
  var PROJECT_LOGOS = {
    "MiApp": "/assets/images/miapp.svg?v=1",
    "SHEMA": "/assets/images/shema.svg?v=1",
    "SHEMASEG": "/assets/images/shemaseg.svg?v=1",
    "workflow-demo": "/assets/images/workflow-demo.svg?v=1",
    "_template": "/assets/images/_template.svg?v=1"
  };

  function viewProjects() {
    return Promise.all([api("/api/system"), api("/api/projects")]).then(function (res) {
      state.system = res[0];
      var pj = res[1];
      state.projects = pj;
      var wrap = el("div");
      wrap.appendChild(el("h2", { class: "section-title", text: __t("projects.title") }));
      wrap.appendChild(el("p", { class: "muted", style: "font-size:13px;margin-bottom:4px",
        text: __t("projects.explain") }));
      wrap.appendChild(el("p", { class: "muted", style: "font-size:12px;margin-bottom:16px",
        text: pj.managed + " " + __t("projects.managedCount") + " · " + pj.unmanaged + " " +
              __t("projects.unmanagedCount") + " " + __t("projects.location") + " " + __t("projects.honesty") }));

      var logoInput = el("input", {
        type: "file", id: "se-console-logo-inp", accept: "image/*", style: "display:none",
        onchange: function (e) {
          var file = e.target.files && e.target.files[0];
          var targetRel = e.target.dataset.target || "";
          if (!file || !targetRel) return;
          var reader = new FileReader();
          reader.onload = function (ev) {
            try { localStorage.setItem("se-console-logo-" + targetRel, ev.target.result); } catch (err) {}
            go("projects");
          };
          reader.readAsDataURL(file);
        }
      });
      wrap.appendChild(logoInput);

      var grid = el("div", { class: "proj-grid" });
      (pj.projects || []).forEach(function (p) {
        var logoSrc = "";
        try { logoSrc = localStorage.getItem("se-console-logo-" + p.rel_path) || ""; } catch (e) {}
        var displayName = p.name || p.dir_name;
        var card = el("div", {
          class: "proj-card",
          role: "button",
          tabindex: "0",
          "data-rel": p.rel_path,
          "aria-label": (currentLang === "en" ? "Open project " : "Abrir proyecto ") + displayName,
          onclick: function () { openProject(p.rel_path); },
          onkeydown: function (e) {
            if (e.key === "Enter" || e.key === " " || e.key === "Spacebar") {
              e.preventDefault();
              openProject(p.rel_path);
            }
          }
        }, [
          el("button", {
            type: "button",
            class: "proj-logo-btn",
            title: __t("projects.changeLogo"),
            "aria-label": __t("projects.changeLogo") + " " + displayName,
            onclick: function (e) {
              e.stopPropagation();
              logoInput.dataset.target = p.rel_path;
              logoInput.value = "";
              logoInput.click();
            },
            onkeydown: function (e) { e.stopPropagation(); }
          }, "…"),
          el("div", { class: "proj-head" }, [
            el("div", { class: "proj-head-top" }, [
              el("img", { class: "proj-logo", src: logoSrc || PROJECT_LOGOS[p.dir_name] || "", alt: displayName }),
              el("div", { style: "min-width:0" }, [
                el("div", { class: "proj-name", text: displayName }),
                el("div", { class: "proj-id", text: p.project_id || p.rel_path })
              ])
            ]),
            p.management === "MANAGED" ? healthChip(p.health) : el("span", { class: "tag tag-UNKNOWN", text: "UNKNOWN" })
          ]),
          p.reason ? el("p", { class: "muted", style: "font-size:12px", text: p.reason }) : null,
          el("div", { class: "proj-summary" }, projectCardBody(p))
        ]);
        grid.appendChild(card);
      });
      var projects = pj.projects || [];
      if (!projects.length) {
        wrap.appendChild(el("div", { class: "callout" },
          currentLang === "en"
            ? "No projects registered in PROJECTS/ yet. Initialize or link a project with se init to see it here."
            : "No hay proyectos registrados todavía en PROJECTS/. Inicializa o enlaza un proyecto con se init para verlo aquí."));
      } else {
        wrap.appendChild(grid);
      }
      return wrap;
    });

    // Build the body of a project card: chips + plain-language summary + next step hint.
    function projectCardBody(p) {
      var chips = el("div", { class: "counts" });
      var lines = [];
      if (p.management === "MANAGED") {
        chips.appendChild(el("span", { class: "count-pill", text: __t("projects.lifecycle") + (((p.lifecycle || {}).value) || "UNKNOWN") }));
        var gate = ((p.gate || {}).value) || {};
        var gst = gate.status || "UNKNOWN";
        chips.appendChild(outcomeChip(gst, gate.id ? gate.id + " " + gst : gst));
        var nt = ((p.next_transition || {}).value);
        lines.push(el("p", { class: "proj-summary-line",
          text: gateSentence(gate, nt && nt.to) }));
        var cur = p.lifecycle_state || ((p.lifecycle || {}).value);
        var flow = lifecycleStepper(cur);
        if (flow) {
          lines.push(el("div", { class: "proj-flow" }, [
            el("h4", { class: "proj-flow-title", text: __t("projects.flowTitle") }),
            flow,
            el("p", { class: "proj-flow-progress", html: lifecycleSentence(cur) }),
            el("p", { class: "proj-flow-help", text: __t("projects.flowHelp") })
          ]));
        }
        var nextHtml = nextStepHint(nt, gate);
        if (nextHtml) lines.push(el("p", { class: "proj-next-step", style: "font-size:12px;color:var(--muted);margin-top:6px", html: nextHtml }));
      } else {
        chips.appendChild(el("span", { class: "tag tag-UNKNOWN", text: "UNMANAGED" }));
        lines.push(el("p", { class: "proj-summary-line", text: __t("projects.unmanagedExplain") }));
      }
      return el("div", {}, [chips].concat(lines));
    }

    function nextStepHint(nt, gate) {
      if (!nt || !nt.to) return null;
      var gst = (gate && gate.status) || "UNKNOWN";
      var to = nt.to;
      var gates = (nt.gates || []).join(", ");
      var es = {
        blocked: "<strong>Bloqueado:</strong> el proyecto no puede avanzar hacia <strong>" + to + "</strong> hasta resolver <strong>" + gates + "</strong>. Revisa la pestaña Atención.",
        warning: "<strong>Pendiente de revisión:</strong> <strong>" + gates + "</strong> espera confirmación antes de avanzar hacia <strong>" + to + "</strong>.",
        ready: "<strong>Listo para avanzar:</strong> <strong>" + gates + "</strong> está aprobado. Puedes avanzar hacia <strong>" + to + "</strong>."
      };
      var en = {
        blocked: "<strong>Blocked:</strong> cannot advance to <strong>" + to + "</strong> until <strong>" + gates + "</strong> is resolved. Check Attention.",
        warning: "<strong>Pending review:</strong> <strong>" + gates + "</strong> awaits confirmation before advancing to <strong>" + to + "</strong>.",
        ready: "<strong>Ready to advance:</strong> <strong>" + gates + "</strong> passes. Ready to move to <strong>" + to + "</strong>."
      };
      var dict = currentLang === "en" ? en : es;
      if (gst === "FAIL" || gst === "BLOCKED") return dict.blocked;
      if (gst === "WARN" || gst === "WARNING" || gst === "MANUAL") return dict.warning;
      if (gst === "PASS") return dict.ready;
      return null;
    }
  }

  function openProject(rel) {
    state.view = "project";
    state.project = rel;
    Array.prototype.forEach.call(document.querySelectorAll(".tab"), function (t) {
      var on = t.getAttribute("data-view") === "projects";
      t.classList.toggle("is-active", on);
      if (on) t.setAttribute("aria-current", "page"); else t.removeAttribute("aria-current");
    });
    root.innerHTML = "";
    root.appendChild(el("p", { class: "loading", text: currentLang === "en" ? "Loading project status…" : "Cargando estado del proyecto…" }));
    Promise.all([
      api("/api/project?rel_path=" + encodeURIComponent(rel)),
      api("/api/memory/project/auto?rel_path=" + encodeURIComponent(rel))
    ]).then(function (res) {
      state.projectData = res[0];
      state.memory = res[1];
      root.innerHTML = "";
      root.appendChild(renderProjectDetail(res[0]));
    }).catch(function (e) {
      root.innerHTML = "";
      root.appendChild(el("p", { class: "notice notice-error", text: "No se pudo cargar " + rel + ": " + e.message }));
    });
  }

  function renderProjectDetail(d) {
    var wrap = el("div");
    wrap.appendChild(el("div", { class: "breadcrumb" }, [
      el("button", { type: "button", class: "crumb-btn", text: __t("projects.title"), onclick: function () { go("projects"); } }),
      el("span", { class: "muted", text: "/" }),
      el("span", { class: "mono", text: d.rel_path })
    ]));

    var mgmt = (d.management || {}).value;
    if (mgmt && mgmt !== "MANAGED") {
      var conflicts = ((d.engine_conflicts || {}).value) || [];
      wrap.appendChild(el("div", { class: "panel", style: "margin-bottom:20px;border-color:var(--H-BLOCKED)" }, [
        el("div", { class: "panel-head", style: "background:var(--H-BLOCKED-bg)" }, [
          el("div", { style: "display:flex;gap:8px;align-items:center;flex-wrap:wrap" }, [
            el("span", { class: "status-chip status-FAIL", text: mgmt }),
            el("strong", { text: __t("detail.unmanagedStrong") })
          ])
        ]),
        el("div", { class: "panel-body" }, [
          el("p", { class: "prose", text: (d.management_reason || {}).value || "" }),
          el("p", { class: "muted", style: "margin-top:8px;font-size:12px", text: __t("detail.unmanagedExplain") }),
          conflicts.length ? el("div", { style: "margin-top:12px" }, [
            el("h3", { class: "panel-title", style: "font-size:13px;margin-bottom:6px", text: __t("detail.unmanagedConflicts") }),
            bullets(conflicts)
          ]) : null,
          el("p", { class: "muted", style: "margin-top:12px;font-size:12px",
            text: __t("detail.unmanagedReadonly") })
        ])
      ]));
    }

    var ident = d.identity || {};
    var lc = d.lifecycle || {};
    var gcounts = gateOutcomeCounts(d);
    var curState = (lc.state && lc.state.value) || "UNKNOWN";
    wrap.appendChild(el("div", { class: "hero", style: "margin-bottom:18px" }, [
      el("div", { class: "hero-state hero-" + String(lc.health || "UNKNOWN").toLowerCase(),
                  text: curState }),
      el("div", { class: "hero-meta" }, [
        el("h2", { style: "font-size:20px", text: (ident.value && ident.value.name) || d.rel_path }),
        el("p", { class: "muted", style: "font-size:12px",
                  text: (ident.value && ident.value.project_id ? ident.value.project_id + " · " : "") +
                        __t("detail.owner") + ((ident.value && ident.value.owner) || "UNKNOWN") +
                        (phaseHint(curState) ? " · " + phaseHint(curState) : "") }),
        el("div", { class: "tag-row", style: "margin-top:6px" }, [epTag("OBSERVED", "se context")]),
        projectSummaryLine(gateSummaryChips(gcounts), countsSentence(gcounts))
      ])
    ]));

    // --- Top Priority: MEMORIA AUTOMÁTICA (¿Dónde estás y qué sigue?) ---
    var mem = state.memory || {};
    wrap.appendChild(el("div", { class: "panel", style: "margin-bottom:18px;border-color:var(--accent)" }, [
      el("div", { class: "panel-head", style: "background:var(--accent-bg)" }, [
        el("div", { style: "display:flex;align-items:center;gap:var(--sp-2);flex-wrap:wrap" }, [
          el("strong", { text: __t("projects.memoryTitle") }),
          el("span", { class: "tag tag-DERIVED ep-adv", text: "MEMORIA AUTOMÁTICA" }),
          el("span", { class: "muted", style: "font-size:12px", text: __t("projects.memorySub") })
        ])
      ]),
      el("div", { class: "panel-body tight" }, [
        el("div", { style: "margin-bottom:10px" }, [
          el("div", { class: "mem-label", style: "font-size:var(--fs-12);font-weight:600;color:var(--ink-3)", text: __t("projects.currentFocusLabel") }),
          el("p", { class: "prose", style: "font-size:var(--fs-13);margin:2px 0 0", text: mem.current_focus || __t("projects.memoryNoFocus") })
        ]),
        el("div", { style: "margin-bottom:10px" }, [
          el("div", { class: "mem-label", style: "font-size:var(--fs-12);font-weight:600;color:var(--ink-3)", text: __t("projects.nextStepsLabel") }),
          (mem.next_steps || []).length ? el("ol", { style: "margin:4px 0 0;padding-left:20px" },
            (mem.next_steps || []).map(function (s) {
              var badgeClass = s.done ? "tag tag-DERIVED" : (s.type === "BLOCKED" ? "status-chip status-FAIL" : (s.type === "WARNING" ? "status-chip status-WARN" : "tag tag-UNKNOWN"));
              var badgeText = s.done ? __t("projects.doneStep") : (s.type === "BLOCKED" ? "BLOCKED" : (s.type === "WARNING" ? "MANUAL" : __t("projects.pendingStep")));
              return el("li", { style: "margin-bottom:6px;overflow-wrap:anywhere;font-size:var(--fs-13)" }, [
                el("span", { class: badgeClass, text: badgeText }),
                el("span", { style: "margin-left:6px", text: s.text || "" })
              ]);
            }))
          : el("p", { class: "muted", style: "font-size:var(--fs-13);font-style:italic", text: __t("projects.noNextSteps") })
        ]),
        ((mem.notes || []).length || mem.context) ? el("div", { style: "display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px;border-top:1px solid var(--line-2);padding-top:10px" }, [
          el("div", {}, [
            el("div", { class: "mem-label", style: "font-size:var(--fs-12);font-weight:600;color:var(--ink-3)", text: __t("projects.notesLabel") }),
            (mem.notes || []).length ? el("div", {},
              (mem.notes || []).map(function (n) {
                return el("p", { style: "font-size:var(--fs-12);margin-top:4px;overflow-wrap:anywhere;color:var(--ink-2)", text: n.text });
              })
            ) : el("p", { class: "muted", style: "font-size:var(--fs-12);font-style:italic", text: __t("projects.noNotes") })
          ]),
          el("div", {}, [
            el("div", { class: "mem-label", style: "font-size:var(--fs-12);font-weight:600;color:var(--ink-3)", text: __t("projects.contextLabel") }),
            el("p", { class: "prose", style: "font-size:var(--fs-12);margin-top:4px", text: mem.context || __t("projects.noContext") })
          ])
        ]) : null
      ])
    ]));

    var g = el("div", { class: "grid" });

    // --- Row 1 (col-12): gate matrix ---------------------------------
    var gates = (d.gates && d.gates.matrix && d.gates.matrix.value) || [];
    var projCtxForGates = {
      projectRel: d.rel_path || state.project,
      manifestSha: get("manifest.sha256.value", d) || null,
      owner: get("manifest.data.value.owner", d) || get("identity.value.owner", d) || ""
    };
    g.appendChild(el("div", { class: "col-12" }, [
      panel(__t("detail.gateMatrixTitle"), __t("detail.gateMatrixSub"), [
        el("div", { class: "gate-grid" }, gates.map(function (gt) {
          var gstatus = (gt.status || {}).value;
          var eStatus = (gt.envelope_status || {}).value;
          var conflicts = (gt.envelope_conflicts || {}).value || [];
          var phase = gt.lifecycle_phase || "";
          var attRec = gt.attested_record || null;
          var phaseClass = (phase && phase !== "UNKNOWN") ? (" gate-phase-" + phase) : "";
          var phaseRow = (phase && phase !== "UNKNOWN")
            ? el("div", { class: "gate-phase-row" }, [
                el("span", { class: "gate-phase-badge gate-phase-badge-" + phase, text: gatePhaseLabel(phase, attRec) }),
                (phase === "COMPLETED" && attRec && attRec.by)
                  ? el("span", { class: "muted", text: attRec.by + (attRec.at ? " · " + String(attRec.at).slice(0, 10) : "") })
                  : null
              ])
            : null;
          var card = el("div", { class: "gate gate-" + gt.health + phaseClass }, [
            el("div", { class: "gate-head" }, [
              el("span", { class: "gate-id", text: gt.id }),
              gstatus ? statusChip(gstatus)
                      : (eStatus ? el("span", {
                          class: "status-chip status-" + (eStatus === "FAIL" ? "FAIL" : "UNKNOWN"),
                          text: eStatus + " · no evaluable"
                        }) : statusChip("UNKNOWN"))
            ]),
            el("div", { class: "gate-name", text: gt.name || "" }),
            el("div", { class: "gate-flow", text: (gt.from_state || "?") + " → " + (gt.to_state || "?") }),
            phaseRow,
            conflicts.length
              ? el("div", { class: "li-sub", style: "margin-top:6px;color:var(--H-BLOCKED)",
                            text: conflicts.join("; ") })
              : null,
            el("div", { class: "conds" }, (gt.conditions && gt.conditions.value || []).map(function (c) {
              return el("span", { class: "cond cond-" + c.status, text: c.id + " " + c.status });
            }))
          ]);
          return clickable(card, function () {
            openGateDrawer(gt, true, card, projCtxForGates);
          }, __t("drawer.openGate") + " " + gt.id);
        })),
        el("p", { class: "muted", style: "margin-top:12px;font-size:12px",
                  text: __t("detail.gateManualNote") })
      ])
    ]));

    // --- Row 2 (col-12): attention for this project ------------------
    var att = d.attention || {};
    var attCounts = att.counts || {};
    g.appendChild(el("div", { class: "col-12" }, [
      el("h2", { class: "section-title", style: "margin-top:8px", text: __t("attention.projectTitle") }),
      el("p", { class: "muted", style: "margin-bottom:10px;font-size:12px",
        text: (attCounts.BLOCKED || 0) + " BLOCKED · " + (attCounts.WARNING || 0) + " WARNING · " +
              __t("attention.orderNote") + "." }),
      renderAttentionTable(att)
    ]));

    // --- Row 3 (col-6 + col-6): lifecycle + discovery ----------------
    var nt = (lc.next_transition || {}).value;
    g.appendChild(el("div", { class: "col-6" }, [
      panel(__t("detail.lifecycleTitle"), __t("detail.lifecycleSub"), [
        kv([
          [__t("detail.lcState"), val("lifecycle.state", d)],
          [__t("detail.lcNext"), nt && nt.to
            ? el("span", {}, [document.createTextNode(nt.to + " vía " + (nt.gates || []).join(", ")), document.createTextNode(" "), epTag("OBSERVED", "se context")])
            : val("lifecycle.next_transition", d)],
          [__t("detail.lcDeclared"), (lc.declared_transitions.value || []).length],
          [__t("detail.lcMigrations"), (lc.migrations.value || []).length]
        ]),
        el("p", { class: "prose", style: "margin-top:8px;font-size:13px",
                  text: nextTransitionSentence(nt, gates) }),
        el("p", { class: "muted", style: "margin-top:6px;font-size:12px", text: __t("detail.nextExplain") })
      ], "tight")
    ]));

    var disc = d.discovery || {};
    var dcounts = (disc.counts || {}).value || {};
    g.appendChild(el("div", { class: "col-6" }, [
      panel(__t("detail.discoveryTitle"), __t("detail.discoverySub"), [
        el("p", { class: "prose", style: "font-size:13px;margin-bottom:10px",
                  text: (disc.summary || {}).value || __t("detail.discoveryNoSummary") }),
        kv([
          [__t("detail.discoveryFindings"), dcounts.findings], [__t("detail.discoveryUnknowns"), dcounts.unknowns],
          [__t("detail.discoveryAssumptions"), dcounts.assumptions], [__t("detail.discoveryConstraints"), dcounts.constraints],
          [__t("detail.discoveryRisks"), dcounts.risks],
          [__t("detail.discoveryReviewed"), val("discovery.reviewed_by", d)]
        ]),
        el("p", { class: "muted", style: "margin-top:10px;font-size:12px",
                  text: __t("detail.discoveryHelper") })
      ], "tight")
    ]));

    // --- Row 4 (col-6 + col-6): records + traceability ---------------
    var recs = (d.records || {}).value || {};
    g.appendChild(el("div", { class: "col-6" }, [
      panel(__t("records.title"), __t("records.sub"), [
        el("div", { class: "table-wrap" }, [
          el("table", { class: "table rec-table" }, [
            el("thead", {}, [el("tr", {}, [
              el("th", { text: __t("records.colType") }), el("th", { text: __t("records.colDisk") }),
              el("th", { text: __t("records.colReview") }), el("th", { text: __t("records.colInvalid") })
            ])]),
            el("tbody", {}, Object.keys(recs).map(function (t) {
              var row = recs[t];
              var rc = (d.traceability.review_counts.value || {})[t];
              var tr = el("tr", {}, [
                el("td", { class: "mono", text: t }),
                el("td", { class: "mono", text: row.absent ? "UNKNOWN" : row.count }),
                el("td", { class: "mono", text: rc === undefined ? "UNKNOWN" : rc }),
                el("td", {}, [row.invalid_count
                  ? el("span", { class: "tag tag-UNKNOWN", text: String(row.invalid_count) })
                  : el("span", { class: "tag tag-DERIVED", text: "0" })])
              ]);
              tr.addEventListener("click", function () {
                openRecordDrawer(t, d.rel_path, recs, tr);
              });
              tr.setAttribute("aria-label", __t("drawer.openRecord") + " " + t);
              tr.setAttribute("tabindex", "0");
              tr.classList.add("is-clickable");
              tr.addEventListener("keydown", function (e) {
                if (e.key === "Enter" || e.key === " " || e.key === "Spacebar") {
                  e.preventDefault();
                  openRecordDrawer(t, d.rel_path, recs, tr);
                }
              });
              return tr;
            }))
          ])
        ]),
        el("p", { class: "muted", style: "margin-top:10px;font-size:12px", text: __t("records.explain") }),
        el("p", { class: "muted adv-only", style: "margin-top:6px;font-size:12px", text: __t("records.helper") })
      ], "tight")
    ]));

    var chain = (d.traceability.chain || {}).value || [];
    var integ = d.integrity || {};
    g.appendChild(el("div", { class: "col-6" }, [
      panel(__t("trace.title"), __t("trace.sub"), [
        el("div", { class: "chain", style: "margin-bottom:14px" }, chain.map(function (c) {
          var n = (c.count || {}).value || 0;
          return el("div", { class: "chain-node" + (n === 0 ? " is-zero" : "") }, [
            el("div", { class: "chain-n", text: n }),
            el("div", { class: "chain-k", text: c.type })
          ]);
        })),
        el("h3", { class: "panel-title", style: "font-size:13px;margin-bottom:8px", text: __t("trace.gaps") }),
        bullets((integ.gaps || {}).value || []),
        el("h3", { class: "panel-title", style: "font-size:13px;margin:12px 0 8px", text: __t("trace.links") }),
        bullets((integ.link_notes || {}).value || []),
        el("div", { class: "tag-row", style: "margin-top:12px" }, [
          statusChip((integ.review_status || {}).value),
          epTag("OBSERVED", "se review")
        ])
      ], "tight")
    ]));

    // --- Row 5 (col-12): Collapsible Advanced Technical Details ------
    var advGrid = el("div", { class: "grid" });

    var sh = d.se_health || {};
    var shStatus = (sh.status || {}).value;
    advGrid.appendChild(el("div", { class: "col-6" }, [
      panel(__t("detail.healthTitle"), __t("detail.healthSub"), [
        kv([
          [__t("detail.healthState"), statusChip(shStatus || "UNKNOWN")],
          [__t("detail.healthPresent"), (sh.health || {}).value
            ? healthChip((sh.health || {}).value, (sh.health || {}).value)
            : el("span", { class: "tag tag-UNKNOWN", text: "UNKNOWN" })],
          [__t("detail.healthAvailable"), (sh.available || {}).value === true
            ? el("span", { class: "tag tag-OBSERVED", text: "si" })
            : el("span", { class: "tag tag-UNKNOWN", text: "no" })],
          [__t("detail.healthReason"), (sh.reason || {}).value || "—"]
        ]),
        el("div", { class: "tag-row", style: "margin-top:10px" }, [
          epTag("OBSERVED", "se health"),
          el("span", { class: "muted", style: "font-size:12px", text: __t("detail.healthHelper") })
        ]),
        (sh.envelope || {}).value
          ? raw(sh.envelope.value, __t("detail.healthRawLabel"))
          : el("p", { class: "muted", style: "font-size:12px", text: __t("detail.healthNoEnvelope") })
      ], "tight")
    ]));

    var mf = d.manifest || {};
    advGrid.appendChild(el("div", { class: "col-6" }, [
      panel(__t("detail.manifestTitle"), __t("detail.manifestSub"), [
        kv([
          [__t("detail.manifestSchema"), mf.schema_valid ? (mf.schema_valid.value ? el("span", { class: "tag tag-DERIVED", text: "VALID" }) : el("span", { class: "tag tag-UNKNOWN", text: "INVALID" })) : val("manifest.schema_valid", d)],
          ["sha256", el("span", { class: "mono", text: ((mf.sha256 || {}).value || "—").slice(0, 24) })],
          ["project_id", ((mf.data || {}).value || {}).project_id || "—"],
          ["version", ((mf.data || {}).value || {}).version || "—"]
        ]),
        ((mf.schema_errors || {}).value || []).length
          ? el("div", { class: "callout", style: "margin-top:10px" },
              "Errores de schema: " + mf.schema_errors.value.join("; "))
          : null
      ], "tight")
    ]));

    var cx = d.context || {};
    var idc = (cx.identity_scope || {}).value || {};
    var dpc = (cx.deep_scope || {}).value || {};
    advGrid.appendChild(el("div", { class: "col-6" }, [
      panel(__t("context.title"), __t("context.sub"), [
        kv([
          ["scope identity", statusChip(idc.status)],
          ["epistemic", (idc.epistemic || {}).state || "UNKNOWN"],
          ["next_action", idc.next_action && idc.next_action.kind
            ? idc.next_action.kind + (idc.next_action.target ? " -> " + idc.next_action.target : "")
            : "UNKNOWN"]
        ]),
        el("h3", { class: "panel-title", style: "font-size:13px;margin:14px 0 8px", text: __t("context.deepTitle") }),
        el("p", { class: "muted", style: "font-size:12px;margin-bottom:8px", text: __t("context.deepHelper") }),
        kv([["estado", statusChip(dpc.status)]].concat(
          Object.keys(dpc.counts || {}).map(function (k) { return [k, dpc.counts[k]]; }))),
        el("p", { class: "muted", style: "margin-top:10px;font-size:12px", text: __t("context.deepNote") })
      ], "tight")
    ]));

    var ml = d.mutation_log || {};
    var entries = (ml.entries || {}).value || [];
    advGrid.appendChild(el("div", { class: "col-6" }, [
      panel(__t("audit.title"), (entries.length || 0) + " " + __t("audit.entries"), [
        entries.length ? el("div", { class: "table-wrap", style: "max-height:280px;overflow-y:auto" }, [
          el("table", { class: "table" }, [
            el("thead", {}, [el("tr", {}, [
              el("th", { text: __t("audit.colSeq") }), el("th", { text: __t("audit.colRecord") }),
              el("th", { text: __t("audit.colField") }), el("th", { text: __t("audit.colValue") })
            ])]),
            el("tbody", {}, entries.slice(-40).map(function (e) {
              return el("tr", {}, [
                el("td", { class: "mono", text: e.seq }),
                el("td", { class: "mono", text: (e.record_type || "") + " " + (e.record_id || "") }),
                el("td", { class: "mono", text: (e.changes[0] || {}).field || "" }),
                el("td", { class: "mono", text: String((e.changes[0] || {}).value_raw || "") })
              ]);
            }))
          ])
        ]) : el("p", { class: "empty", text: __t("audit.empty") }),
        el("p", { class: "muted", style: "margin-top:10px;font-size:12px", text: __t("audit.helper") })
      ], "tight")
    ]));

    advGrid.appendChild(el("div", { class: "col-12" }, [
      panel(__t("records.explorerTitle"), __t("records.explorerSub"), [
        recordExplorer(d.rel_path, recs),
        el("p", { class: "muted", style: "margin-top:10px;font-size:12px", text: __t("records.explorerHelper") })
      ], "tight")
    ]));

    g.appendChild(el("div", { class: "col-12" }, [
      advSection(
        currentLang === "en"
          ? "Technical details & audit trail (advanced)"
          : "Detalles técnicos y auditoría (avanzado)",
        [advGrid]
      )
    ]));

    wrap.appendChild(g);
    return wrap;
  }

  // ------------------------------------------------------ memory panel rendering
  function renderMemory(mem) {
    // Re-render just the memory section of the project detail view.
    // We rebuild the whole memory block because it contains interactive
    // inputs whose state must be preserved exactly as stored.
    var wrap = document.getElementById("view-root");
    if (!wrap) return;
    // Find and replace the memory panel (col-6 with memory content)
    // Simplest robust approach: re-render the whole project detail.
    // The caller (openProject) will re-fetch data from the server anyway.
    // For inline edits we just update local state and re-render this panel.
    var memPanel = document.querySelector(".mem-focus, .mem-nextsteps, .mem-notes");
    if (!memPanel) return;
    // Re-render by calling openProject again which re-fetches from server
    if (state.project) {
      openProject(state.project);
    }
  }

  // ------------------------------------------------------ screen: attention
  function renderAttentionTable(att) {
    var items = (att && att.items) || [];
    if (!items.length) return el("p", { class: "empty", text: __t("attention.empty") });
    var tbl = el("table", { class: "table attn-table" }, [
      el("thead", {}, [el("tr", {}, [
        el("th", { text: __t("attention.severity") }), el("th", { text: __t("attention.area") }),
        el("th", { text: __t("attention.what_happens") }), el("th", { text: __t("attention.what_to_do") }),
        el("th", { text: __t("attention.evidence") }), el("th", { text: __t("attention.actions") })
      ])]),
      el("tbody", {}, items.map(function (i) {
        var actionsTd = el("td");
        if (i.actions && i.actions.length) {
          i.actions.forEach(function (aid) {
            actionsTd.appendChild(el("button", {
              type: "button", class: "btn btn-small", text: labelForAction(aid),
              onclick: function (e) {
                e.stopPropagation();
                var projRel = state.project || i._project;
                executeAction(aid, i, projRel);
              }
            }));
            actionsTd.appendChild(document.createTextNode(" "));
          });
        } else {
          actionsTd.appendChild(el("span", { class: "muted", text: "—" }));
        }
        // Plain-language explanation of what this item means
        var explain = attentionExplain(i);
        // Clickable row: opens a drawer with steps to follow
        var row = el("tr", { class: "attn-row", "data-severity": i.severity }, [
          el("td", {}, [el("span", { class: "status-chip status-" + (i.severity === "BLOCKED" ? "FAIL" : "WARN"), text: i.severity })]),
          el("td", { class: "mono", text: i.area }),
          el("td", {}, [
            el("div", { class: "attn-title", text: i.title }),
            el("div", { class: "attn-detail", text: i.detail })
          ]),
          el("td", {}, [el("div", { class: "attn-explain", text: explain })]),
          el("td", { class: "mono", text: i.evidence }),
          actionsTd
        ]);
        // Clickable row: opens a drawer with steps to follow
        row.addEventListener("click", function () { openAttentionDrawer(i); });
        row.setAttribute("aria-label", __t("attention.view_details"));
        row.setAttribute("tabindex", "0");
        row.classList.add("is-clickable");
        row.addEventListener("keydown", function (e) {
          if (e.key === "Enter" || e.key === " " || e.key === "Spacebar") {
            e.preventDefault();
            openAttentionDrawer(i);
          }
        });
        return row;
      }))
    ]);
    return el("div", { class: "panel" }, [el("div", { class: "panel-body tight" }, [
      el("div", { class: "table-wrap" }, [tbl])
    ])]);
  }

  // Plain-language explanation of what an attention item means and what to do.
  function attentionExplain(i) {
    if (i && i.area === "gate" && i.action_params && i.action_params.conditions && i.action_params.conditions.length) {
      var guide = manualConditionGuide(i.action_params.conditions[0]);
      if (guide) return guide;
    }
    var sev = i.severity;
    var es = {
      BLOCKED: "Este elemento está bloqueado. No se puede avanzar hasta resolverlo.",
      WARNING: "Este elemento tiene una advertencia. Revíselo pronto; no detiene el proyecto por sí solo.",
      INFO: "Información para revisar."
    };
    var en = {
      BLOCKED: "This item is blocked. It cannot be advanced until resolved.",
      WARNING: "This item has a warning. Review it soon; it does not block the project by itself.",
      INFO: "Information to review."
    };
    var dict = currentLang === "en" ? en : es;
    return dict[sev] || dict.INFO;
  }

  // Drawer with steps to follow for an attention item.
  function openAttentionDrawer(item) {
    var kids = [];
    kids.push(el("h3", { class: "drawer-sub", text: item.title }));
    kids.push(el("p", { class: "prose", text: item.detail || "" }));
    kids.push(el("h3", { class: "drawer-sub", text: currentLang === "en" ? "Steps to follow" : "Pasos a seguir" }));
    var steps = attentionSteps(item);
    if (steps.length) {
      kids.push(el("ol", { class: "list" }, steps.map(function (s) {
        return el("li", { class: "list-item" }, [el("div", { class: "li-main", text: s })]);
      })));
    } else {
      kids.push(el("p", { class: "muted", text: currentLang === "en" ? "No specific steps defined yet." : "No hay pasos específicos definidos todavía." }));
    }
    kids.push(el("h3", { class: "drawer-sub", text: currentLang === "en" ? "Where it belongs" : "A qué pertenece" }));
    kids.push(el("p", { class: "prose", text: (item.area || "—") + " · " + (item.evidence || "sin evidencia") }));
    if (item.actions && item.actions.length) {
      kids.push(el("h3", { class: "drawer-sub", text: currentLang === "en" ? "Actions available" : "Acciones disponibles" }));
      item.actions.forEach(function (aid) {
        kids.push(el("button", {
          type: "button", class: "btn btn-small", text: labelForAction(aid),
          onclick: function () {
            closeDrawer();
            var projRel = state.project || item._project;
            executeAction(aid, item, projRel);
          }
        }));
        kids.push(document.createTextNode(" "));
      });
    }
    openDrawer(currentLang === "en" ? "View details" : "Ver detalles", el("div", {}, kids), null);
  }

  // Suggested steps for an attention item, based on its content.
  function attentionSteps(item) {
    var steps = [];
    var detail = (item.detail || "").toLowerCase();
    var title = (item.title || "").toLowerCase();
    var area = (item.area || "").toLowerCase();
    var es = {
      receipt: "Registre la evidencia de ejecución (receipt) de la tarea.",
      artifact: "Revise y corrija el archivo del artefacto indicado.",
      gate: "Revise las condiciones del gate y resuelva las que fallen.",
      evidence: "Aporte la evidencia faltante para el registro indicado.",
      acceptance: "Complete la evidencia de aceptación de usuario (UAT).",
      release: "Publique el release y vincúlelo a la evidencia.",
      operations: "Cree el documento de operaciones (docs/operations.md).",
      generic: "Revise el detalle del elemento y resuelva lo que corresponda."
    };
    var en = {
      receipt: "Register the execution evidence (receipt) for the task.",
      artifact: "Review and fix the indicated artifact file.",
      gate: "Review the gate conditions and resolve the failing ones.",
      evidence: "Provide the missing evidence for the indicated record.",
      acceptance: "Complete the user acceptance evidence (UAT).",
      release: "Publish the release and link it to the evidence.",
      operations: "Create the operations document (docs/operations.md).",
      generic: "Review the item detail and resolve what applies."
    };
    var dict = currentLang === "en" ? en : es;
    if (detail.includes("receipt") || title.includes("receipt")) steps.push(dict.receipt);
    if (detail.includes("artifact") || title.includes("artifact")) steps.push(dict.artifact);
    if (detail.includes("gate") || area.includes("gate")) steps.push(dict.gate);
    if (detail.includes("evidence") || title.includes("evidence")) steps.push(dict.evidence);
    if (detail.includes("acceptance") || title.includes("acceptance")) steps.push(dict.acceptance);
    if (detail.includes("release") || title.includes("release")) steps.push(dict.release);
    if (detail.includes("operations") || detail.includes("operations.md")) steps.push(dict.operations);
    if (steps.length === 0) steps.push(dict.generic);
    return steps;
  }

  // Attention grouped by project: every item must say where it belongs before
  // a non-technical reader can act on it. Groups are ordered by their worst
  // severity, so the project that needs attention first is read first.
  function severityRank(s) {
    var o = { BLOCKED: 0, WARNING: 1, UNKNOWN: 2, INFO: 3 };
    return o[String(s || "").toUpperCase()] === undefined ? 9 : o[String(s || "").toUpperCase()];
  }

  function groupByProject(items) {
    var by = {};
    var order = [];
    (items || []).forEach(function (i) {
      var k = i._project || i.project || "(sin proyecto)";
      if (!by[k]) { by[k] = []; order.push(k); }
      by[k].push(i);
    });
    return order.map(function (k) {
      var its = by[k].slice().sort(function (a, b) { return severityRank(a.severity) - severityRank(b.severity); });
      return {
        key: k,
        name: (its[0] && (its[0]._project_name || its[0]._project)) || k,
        items: its
      };
    }).sort(function (a, b) {
      return severityRank(a.items[0] && a.items[0].severity) - severityRank(b.items[0] && b.items[0].severity);
    });
  }

  // T19: root-cause buckets are a UI grouping hint from /api/attention. They
  // never alter a severity or an engine verdict. Mutes live in localStorage so
  // the console keeps writing no SE state and no extra auth surface is needed.
  var MUTE_KEY = "se-console.muted-causes";
  function mutedCauses() {
    try {
      var raw = window.localStorage.getItem(MUTE_KEY);
      var parsed = raw ? JSON.parse(raw) : [];
      return Array.isArray(parsed) ? parsed : [];
    } catch (e) { return []; }
  }
  function saveMutedCauses(list) {
    try { window.localStorage.setItem(MUTE_KEY, JSON.stringify(list)); } catch (e) {}
  }

  function groupByCause(items) {
    var by = {};
    var order = [];
    (items || []).forEach(function (i) {
      var k = i._cause || "other:none";
      if (!by[k]) { by[k] = []; order.push(k); }
      by[k].push(i);
    });
    return order.map(function (k) {
      var its = by[k].slice().sort(function (a, b) { return severityRank(a.severity) - severityRank(b.severity); });
      return { key: k, name: k, items: its };
    }).sort(function (a, b) {
      return severityRank(a.items[0] && a.items[0].severity) - severityRank(b.items[0] && b.items[0].severity);
    });
  }

  function renderCauseGroup(g) {
    var blocked = g.items.filter(function (i) { return i.severity === "BLOCKED"; }).length;
    var warning = g.items.filter(function (i) { return i.severity === "WARNING"; }).length;
    var projects = [];
    g.items.forEach(function (i) {
      var p = i._project || i.project;
      if (p && projects.indexOf(p) === -1) projects.push(p);
    });
    return el("section", { class: "attn-group" }, [
      el("div", { class: "attn-group-head" }, [
        el("h3", { class: "attn-group-title", text: g.name }),
        el("div", { class: "tag-row" }, [
          blocked ? el("span", { class: "stat-chip stat-chip-fail", text: blocked + " BLOCKED" }) : null,
          warning ? el("span", { class: "stat-chip stat-chip-warn", text: warning + " WARNING" }) : null,
          el("span", { class: "stat-chip", text: g.items.length + " " + __t("attention.total") }),
          el("span", { class: "muted", style: "font-size:12px", text: projects.join(", ") })
        ])
      ]),
      renderAttentionTable({ items: g.items })
    ]);
  }

  function renderProjectGroup(g) {
    var blocked = g.items.filter(function (i) { return i.severity === "BLOCKED"; }).length;
    var warning = g.items.filter(function (i) { return i.severity === "WARNING"; }).length;
    return el("section", { class: "attn-group" }, [
      el("div", { class: "attn-group-head" }, [
        el("h3", { class: "attn-group-title", text: g.name }),
        el("div", { class: "tag-row" }, [
          blocked ? el("span", { class: "stat-chip stat-chip-fail", text: blocked + " BLOCKED" }) : null,
          warning ? el("span", { class: "stat-chip stat-chip-warn", text: warning + " WARNING" }) : null,
          el("span", { class: "stat-chip", text: g.items.length + " " + __t("attention.total") }),
          el("span", { class: "muted", style: "font-size:12px", text: g.key })
        ]),
        el("a", {
          class: "crumb-btn", href: "#project",
          text: __t("attention.openProject"),
          onclick: function (e) { e.preventDefault(); openProject(g.key); }
        })
      ]),
      renderAttentionTable({ items: g.items })
    ]);
  }

  function viewAttention() {
    return api("/api/attention").then(function (att) {
      renderHeader(state.system || (att.system || {}));
      var wrap = el("div");
      wrap.appendChild(el("h2", { class: "section-title", text: __t("attention.title") }));
      wrap.appendChild(el("p", { class: "muted", style: "margin-bottom:14px;font-size:13px",
        text: __t("attention.intro") }));
      var muted = mutedCauses();
      var all = (att.items || []).filter(function (i) { return muted.indexOf(i._cause) === -1; });
      wrap.appendChild(el("div", { class: "stat-row", style: "margin-bottom:14px" }, [
        el("div", { class: "stat stat-fail" }, [el("div", { class: "stat-n", text: all.filter(function (i) { return i.severity === "BLOCKED"; }).length }), el("div", { class: "stat-k", text: "BLOCKED" })]),
        el("div", { class: "stat stat-warn" }, [el("div", { class: "stat-n", text: all.filter(function (i) { return i.severity === "WARNING"; }).length }), el("div", { class: "stat-k", text: "WARNING" })]),
        el("div", { class: "stat" }, [el("div", { class: "stat-n", text: all.length }), el("div", { class: "stat-k", text: __t("attention.total") })])
      ]));
      wrap.appendChild(el("div", { class: "callout", style: "margin-bottom:14px" }, __t("attention.groupNote")));

      var groupBy = state.attnGroupBy === "cause" ? "cause" : "project";
      var selector = el("select", { id: "attn-group-by", class: "sel-theme", "aria-label": __t("attention.groupByLabel"), onchange: function (e) {
        state.attnGroupBy = e.target.value; go("attention");
      } }, [
        el("option", { value: "project", text: __t("attention.projectGroup") }),
        el("option", { value: "cause", text: __t("attention.cause") })
      ]);
      selector.value = groupBy;

      var muteBox = el("details", { class: "mute-details" }, [
        el("summary", { text: __t("attention.muteTitle") + (muted.length ? " (" + muted.length + ")" : "") })
      ]);
      (att.causes || []).forEach(function (c) {
        muteBox.appendChild(el("label", { style: "display:block;margin-top:6px;cursor:pointer" }, [
          el("input", { type: "checkbox", checked: muted.indexOf(c.cause) !== -1, onchange: function (e) {
            var next = mutedCauses().filter(function (k) { return k !== c.cause; });
            if (e.target.checked) next.push(c.cause);
            saveMutedCauses(next); go("attention");
          } }),
          " " + c.cause + " (" + c.total + ")"
        ]));
      });
      if (muted.length) {
        muteBox.appendChild(el("button", { type: "button", class: "btn btn-small", style: "margin-top:8px", text: __t("attention.unmuteAll"), onclick: function () {
          saveMutedCauses([]); go("attention");
        } }));
      }
      wrap.appendChild(el("div", { class: "toolbar-row" }, [
        el("span", { class: "field-label", text: __t("attention.groupByLabel") + ":" }),
        selector,
        muteBox
      ]));
      if (muted.length) {
        wrap.appendChild(el("p", { class: "muted", style: "margin-bottom:10px;font-size:12px", text: muted.length + " " + __t("attention.mutedNote") }));
      }
      var groups = groupBy === "cause" ? groupByCause(all) : groupByProject(all);
      wrap.appendChild(all.length
        ? el("div", { class: "attn-groups" }, groups.map(groupBy === "cause" ? renderCauseGroup : renderProjectGroup))
        : el("p", { class: "empty", text: __t("attention.empty") }));
      return wrap;
    });
  }

  // ------------------------------------------------------- screen: reports
  async function viewReports() {
    var wrap = el("div");
    wrap.appendChild(el("h2", { class: "section-title", text: __t("reports.title") }));
    wrap.appendChild(el("p", { class: "muted", style: "margin-bottom:16px;font-size:13px", text: __t("reports.intro") }));

    var projList = [];
    try {
      var pj = await api("/api/projects");
      projList = (pj.projects || []).filter(function (p) { return p.management === "MANAGED"; });
      if (!projList.length) projList = pj.projects || [];
    } catch (e) {}

    var project = el("select", { class: "sel-theme", id: "rpt-project", "aria-label": __t("reports.project") });
    if (projList.length) {
      projList.forEach(function (p) {
        var opt = el("option", { value: p.rel_path, text: (p.name || p.dir_name) + " (" + p.rel_path + ")" });
        project.appendChild(opt);
      });
      if (state.project && projList.some(function (p) { return p.rel_path === state.project; })) {
        project.value = state.project;
      }
    } else {
      project.appendChild(el("option", { value: state.project || "", text: state.project || (currentLang === "en" ? "No projects in PROJECTS/" : "Sin proyectos en PROJECTS/") }));
    }

    var gate = el("select", { class: "sel-theme", id: "rpt-gate", "aria-label": __t("reports.gate") },
      ["G0", "G1", "G2", "G3", "G4", "G5", "G6", "G7", "G8"].map(function (gid) {
        return el("option", { value: gid, text: gid });
      }));
    var scope = el("select", { class: "sel-theme", id: "rpt-scope", "aria-label": __t("reports.scope") }, [
      el("option", { value: "", text: "identity" }),
      el("option", { value: "work", text: "work" }),
      el("option", { value: "authority", text: "authority" }),
      el("option", { value: "trace", text: "trace" }),
      el("option", { value: "deep", text: "deep" })
    ]);

    var out = el("div", { class: "callout", text: __t("reports.hint") });

    function reportSummary(d, reportId) {
      var st = d.status || (d.data && d.data.status) || "UNKNOWN";
      var head = el("div", { class: "tag-row", style: "margin-bottom:10px" }, [
        statusChip(st),
        el("strong", { text: reportId.toUpperCase() }),
        el("span", { class: "muted mono", style: "font-size:12px", text: project.value }),
        el("span", { class: "tag tag-OBSERVED ep-adv", text: d.contract || "se.report/1" })
      ]);
      var info = el("div", { style: "display:flex;flex-direction:column;gap:8px" }, [head]);
      var summaryText = d.summary || (d.data && d.data.summary);
      if (summaryText && typeof summaryText === "string") {
        info.appendChild(el("p", { class: "prose", style: "font-size:13px", text: summaryText }));
      }
      var dataObj = d.data || d;
      if (dataObj && typeof dataObj === "object") {
        var metaPairs = [];
        if (dataObj.lifecycle_state) metaPairs.push([currentLang === "en" ? "Phase" : "Fase", dataObj.lifecycle_state]);
        if (dataObj.health) metaPairs.push([currentLang === "en" ? "Health" : "Salud", dataObj.health]);
        if (dataObj.gate) metaPairs.push(["Gate", dataObj.gate]);
        if (dataObj.next_action && typeof dataObj.next_action === "object" && dataObj.next_action.kind) {
          metaPairs.push([currentLang === "en" ? "Next action" : "Siguiente paso", dataObj.next_action.kind + (dataObj.next_action.target ? " → " + dataObj.next_action.target : "")]);
        }
        if (metaPairs.length) info.appendChild(kv(metaPairs));
      }
      var rawBox = raw(d, currentLang === "en" ? "View raw JSON report (se.report/1)" : "Ver informe JSON completo (se.report/1)");
      if (isAdvancedMode()) rawBox.open = true;
      info.appendChild(rawBox);
      return info;
    }

    function run(report) {
      if (!project.value.trim()) {
        out.className = "notice notice-error";
        out.textContent = currentLang === "en" ? "Please select a project first." : "Selecciona un proyecto primero.";
        return;
      }
      var params = ["report=" + encodeURIComponent(report),
                    "project=" + encodeURIComponent(project.value.trim())];
      if (report === "gate") params.push("gate=" + encodeURIComponent(gate.value));
      if (report === "health" && scope.value) params.push("scope=" + encodeURIComponent(scope.value));
      out.className = "callout";
      out.textContent = (currentLang === "en" ? "Running " : "Generando informe ") + report + "…";
      api("/api/report?" + params.join("&")).then(function (d) {
        out.className = "panel";
        out.innerHTML = "";
        out.appendChild(el("div", { class: "panel-body tight" }, [reportSummary(d, report)]));
      }).catch(function (e) {
        out.className = "notice notice-error";
        out.textContent = __t("reports.error") + ": " + e.message;
      });
    }

    var cardsMeta = currentLang === "en" ? [
      { id: "health", title: "Project health", desc: "Quick summary of warnings, status, and overall project health." },
      { id: "verify", title: "Full verification", desc: "Checks schemas, traceability, and consistency of all records." },
      { id: "gate", title: "Evaluate gate", desc: "Shows which conditions pass, fail, or await approval on the selected gate." },
      { id: "plan", title: "Work plan", desc: "Derives next recommended steps from current state (read-only, never creates tasks)." }
    ] : [
      { id: "health", title: "Salud del proyecto", desc: "Resumen general de estado, advertencias y salud del proyecto." },
      { id: "verify", title: "Verificación completa", desc: "Revisa esquemas, trazabilidad y consistencia de todos los registros." },
      { id: "gate", title: "Evaluar puerta (Gate)", desc: "Comprueba qué condiciones pasan, fallan o esperan aprobación en el gate elegido." },
      { id: "plan", title: "Plan de trabajo", desc: "Deriva qué tareas y pasos siguen según el estado actual (solo lectura, nunca modifica archivos)." }
    ];

    wrap.appendChild(el("div", { class: "toolbar-row" }, [
      el("span", { class: "field-label", text: __t("reports.project") + ":" }), project,
      el("span", { class: "field-label", text: __t("reports.gate") + ":" }), gate,
      el("span", { class: "field-label", text: __t("reports.scope") + ":" }), scope
    ]));
    wrap.appendChild(el("div", { class: "report-grid" }, cardsMeta.map(function (c) {
      return el("button", {
        type: "button",
        class: "report-card",
        onclick: function () { run(c.id); }
      }, [
        el("span", { class: "report-card-id", text: c.id }),
        el("span", { class: "report-card-title", text: c.title }),
        el("span", { class: "report-card-desc", text: c.desc })
      ]);
    })));
    wrap.appendChild(out);
    return wrap;
  }

  // -------------------------------------------------------- screen: search
  function viewSearch() {
    var wrap = el("div");
    wrap.appendChild(el("h2", { class: "section-title", text: __t("search.title") }));
    wrap.appendChild(el("p", { class: "muted", style: "margin-bottom:14px;font-size:13px", text: __t("search.intro") }));
    var input = el("input", {
      type: "search", class: "token-inp",
      placeholder: __t("search.placeholder"),
      "aria-label": __t("search.title")
    });
    var out = el("div", { class: "callout", text: currentLang === "en"
      ? "Type a keyword or click one of the quick examples above to search."
      : "Escribe una palabra o pulsa uno de los ejemplos rápidos de arriba para buscar." });

    var kindLabel = function (k) {
      if (currentLang === "en") {
        if (k === "project") return "Project";
        if (k === "record") return "Record";
        if (k === "memory") return "Memory";
        return k;
      }
      if (k === "project") return "Proyecto";
      if (k === "record") return "Registro";
      if (k === "memory") return "Memoria";
      return k;
    };

    function submit() {
      var q = input.value.trim();
      if (q.length < 2) {
        out.className = "callout";
        out.textContent = __t("search.placeholder");
        return;
      }
      out.className = "callout";
      out.textContent = currentLang === "en" ? "Searching…" : "Buscando…";
      api("/api/search?q=" + encodeURIComponent(q)).then(function (d) {
        out.className = "";
        out.innerHTML = "";
        if (!d.results || !d.results.length) {
          out.className = "callout";
          out.textContent = __t("search.empty");
          return;
        }
        out.appendChild(el("p", { class: "muted", style: "margin-bottom:8px;font-size:12px",
          text: d.count + (d.truncated ? "+" : "") + (currentLang === "en" ? " result(s) · click any result to open its project" : " resultado(s) · haz clic en cualquiera para abrir su proyecto") }));
        d.results.forEach(function (r) {
          var card = el("div", {
            class: "search-hit",
            role: "button",
            tabindex: "0",
            "aria-label": (currentLang === "en" ? "Open " : "Abrir ") + r.project + " · " + r.title,
            onclick: function () { if (r.project) openProject(r.project); },
            onkeydown: function (e) {
              if (e.key === "Enter" || e.key === " " || e.key === "Spacebar") {
                e.preventDefault();
                if (r.project) openProject(r.project);
              }
            }
          }, [
            el("div", { class: "search-hit-head" }, [
              el("div", { class: "tag-row" }, [
                el("span", { class: "tag tag-DERIVED", text: kindLabel(r.kind) }),
                el("span", { class: "mono", style: "font-weight:600", text: r.title }),
                el("span", { class: "muted", style: "font-size:12px", text: r.project })
              ]),
              el("span", { class: "search-hit-cta", text: currentLang === "en" ? "Open project →" : "Abrir proyecto →" })
            ]),
            el("div", { class: "muted", style: "font-size:12px", text: r.snippet })
          ]);
          out.appendChild(card);
        });
      }).catch(function (e) {
        out.className = "notice notice-error";
        out.textContent = __t("search.error") + ": " + e.message;
      });
    }
    input.addEventListener("keydown", function (e) { if (e.key === "Enter") submit(); });

    wrap.appendChild(el("div", { class: "toolbar-row" }, [
      input,
      el("button", { type: "button", class: "btn btn-primary btn-small", text: __t("search.button"), onclick: submit })
    ]));
    var examples = ["REQ-", "TASK-", "ADR-", "EVD-", "SHEMASEG"];
    wrap.appendChild(el("div", { class: "quick-bar" }, [
      el("span", { class: "muted", style: "font-size:12px", text: currentLang === "en" ? "Quick examples:" : "Ejemplos rápidos:" })
    ].concat(examples.map(function (ex) {
      return el("button", {
        type: "button", class: "quick-chip", text: ex,
        onclick: function () { input.value = ex; submit(); }
      });
    }))));
    wrap.appendChild(out);
    return Promise.resolve(wrap);
  }

  // --------------------------------------------------- screen: graph & orchestration
  async function viewGraph() {
    var wrap = el("div");
    wrap.appendChild(el("h2", { class: "section-title", text: currentLang === "en" ? "Code map & orchestration" : "Grafo de código & Orquestación" }));
    wrap.appendChild(el("p", { class: "muted", style: "margin-bottom:16px;font-size:13px", text: currentLang === "en"
      ? "Two read-only tools: CodeGraph maps how source files depend on each other; Orchestration shows workflows, checkpoints, and human approvals recorded by a project."
      : "Dos vistas de solo lectura: el Mapa de código muestra qué archivos dependen de cuáles; Orquestación muestra flujos, checkpoints y aprobaciones humanas (HAR) de un proyecto." }));

    var managedRels = [];
    try {
      var pj = await api("/api/projects");
      managedRels = (pj.projects || []).map(function (p) { return p.rel_path; });
    } catch (e) {}

    var codeOptions = ["SCRIPTS/se_core", "SE-CONSOLE/console"];
    managedRels.forEach(function (r) { if (codeOptions.indexOf(r) === -1) codeOptions.push(r); });

    var pathSelect = el("select", { class: "sel-theme", id: "graph-path-sel", "aria-label": currentLang === "en" ? "Code folder" : "Carpeta de código" },
      codeOptions.map(function (p) { return el("option", { value: p, text: p }); }));
    var customPath = el("input", {
      type: "text",
      class: "token-inp mono",
      value: "",
      placeholder: currentLang === "en" ? "Or custom path (optional)" : "O ruta personalizada (opcional)",
      "aria-label": currentLang === "en" ? "Custom code path" : "Ruta de código personalizada"
    });
    var impactInput = el("input", {
      type: "text",
      class: "token-inp mono",
      value: "",
      placeholder: currentLang === "en" ? "Module impact (e.g. codegraph)" : "Impacto de módulo (ej. codegraph)",
      "aria-label": currentLang === "en" ? "Module impact filter" : "Módulo de impacto"
    });

    var orchOptions = ["DOCS/initiatives/AEO"];
    managedRels.forEach(function (r) { if (orchOptions.indexOf(r) === -1) orchOptions.push(r); });
    var orchSelect = el("select", { class: "sel-theme", id: "orch-proj-sel", "aria-label": currentLang === "en" ? "Orchestration project" : "Proyecto de orquestación" },
      orchOptions.map(function (p) { return el("option", { value: p, text: p }); }));

    var graphOut = el("div");
    var orchOut = el("div");

    async function loadGraph() {
      graphOut.innerHTML = "";
      graphOut.appendChild(el("p", { class: "loading", text: currentLang === "en" ? "Analyzing code dependencies…" : "Analizando dependencias del código…" }));
      var targetPath = customPath.value.trim() || pathSelect.value || "SCRIPTS/se_core";
      var q = "/api/graph?project=" + encodeURIComponent(targetPath);
      if (impactInput.value.trim()) q += "&impact=" + encodeURIComponent(impactInput.value.trim());
      try {
        var data = await api(q);
        graphOut.innerHTML = "";
        var st = data.stats || {};
        graphOut.appendChild(el("div", { class: "stat-row", style: "margin-bottom:12px" }, [
          el("div", { class: "stat" }, [el("div", { class: "stat-n", text: st.files_scanned || 0 }), el("div", { class: "stat-k", text: currentLang === "en" ? "files" : "archivos" })]),
          el("div", { class: "stat" }, [el("div", { class: "stat-n", text: st.nodes || 0 }), el("div", { class: "stat-k", text: currentLang === "en" ? "modules" : "módulos" })]),
          el("div", { class: "stat" }, [el("div", { class: "stat-n", text: st.edges || 0 }), el("div", { class: "stat-k", text: currentLang === "en" ? "links" : "dependencias" })])
        ]));
        if (data.impact) {
          var imp = data.impact;
          graphOut.appendChild(el("div", { class: "callout", style: "margin-bottom:12px" }, [
            el("strong", { class: "mono", text: (currentLang === "en" ? "Impact: " : "Impacto: ") + (imp.target || targetPath) }),
            el("div", { class: "mono", style: "margin-top:4px", text: (currentLang === "en" ? "Depends on: " : "Depende de: ") + ((imp.dependencies || []).join(", ") || (currentLang === "en" ? "none" : "ninguna")) }),
            el("div", { class: "mono", style: "margin-top:2px", text: (currentLang === "en" ? "Affects: " : "Afecta a: ") + ((imp.dependents || []).join(", ") || (currentLang === "en" ? "none" : "ninguno")) })
          ]));
        }
        var nodes = data.nodes || [];
        if (!nodes.length) {
          graphOut.appendChild(el("p", { class: "empty", text: currentLang === "en" ? "No analyzable source modules found in this directory." : "No se encontraron módulos analizables en esta carpeta." }));
          return;
        }
        var tbl = el("table", { class: "table" });
        tbl.appendChild(el("thead", {}, [el("tr", {}, [
          el("th", { text: currentLang === "en" ? "Module" : "Módulo" }),
          el("th", { text: currentLang === "en" ? "File" : "Archivo" }),
          el("th", { text: currentLang === "en" ? "Classes / Functions" : "Clases / Funciones" }),
          el("th", { text: "Imports" })
        ])]));
        var tb = el("tbody");
        nodes.slice(0, 40).forEach(function (n) {
          tb.appendChild(el("tr", {}, [
            el("td", { class: "mono", text: n.id }),
            el("td", { class: "mono", text: n.path }),
            el("td", { text: String((n.classes || []).length) + " / " + String((n.functions || []).length) }),
            el("td", { text: String((n.imports || []).length) })
          ]));
        });
        tbl.appendChild(tb);
        graphOut.appendChild(el("div", { class: "table-wrap" }, [tbl]));
      } catch (e) {
        graphOut.innerHTML = "";
        graphOut.appendChild(el("p", { class: "notice notice-error", text: (currentLang === "en" ? "Could not analyze code graph: " : "No se pudo analizar el grafo: ") + e.message }));
      }
    }

    async function loadOrch() {
      orchOut.innerHTML = "";
      orchOut.appendChild(el("p", { class: "loading", text: currentLang === "en" ? "Loading orchestration state…" : "Cargando estado de orquestación…" }));
      var rel = orchSelect.value || "DOCS/initiatives/AEO";
      try {
        var od = await api("/api/orchestration?rel_path=" + encodeURIComponent(rel));
        orchOut.innerHTML = "";
        var wfs = od.workflows || [];
        var hars = od.hars || [];
        var cps = od.checkpoints || [];
        orchOut.appendChild(el("div", { class: "stat-row", style: "margin-bottom:10px" }, [
          el("div", { class: "stat" }, [el("div", { class: "stat-n", text: wfs.length }), el("div", { class: "stat-k", text: "workflows" })]),
          el("div", { class: "stat" }, [el("div", { class: "stat-n", text: cps.length }), el("div", { class: "stat-k", text: "checkpoints" })]),
          el("div", { class: "stat" }, [el("div", { class: "stat-n", text: hars.length }), el("div", { class: "stat-k", text: "HARs" })])
        ]));
        if (!wfs.length && !cps.length && !hars.length) {
          orchOut.appendChild(el("p", { class: "empty", text: currentLang === "en"
            ? "This project has no recorded orchestration workflows, checkpoints, or HARs yet."
            : "Este proyecto todavía no tiene flujos de orquestación, checkpoints ni aprobaciones HAR registradas." }));
        } else {
          orchOut.appendChild(raw(od, currentLang === "en" ? "View orchestration details (JSON)" : "Ver detalles de orquestación (JSON)"));
        }
      } catch (e) {
        orchOut.innerHTML = "";
        orchOut.appendChild(el("p", { class: "empty", text: currentLang === "en"
          ? "No orchestration data available for this selection."
          : "Sin datos de orquestación disponibles para esta selección." }));
      }
    }

    var grid = el("div", { class: "grid" }, [
      el("div", { class: "col-12" }, [
        panel(
          currentLang === "en" ? "Code map (CodeGraph)" : "Mapa de código (CodeGraph)",
          currentLang === "en" ? "Inspect module dependencies and change impact" : "Explora dependencias entre archivos e impacto de cambios",
          [
            el("div", { class: "toolbar-row" }, [
              pathSelect,
              customPath,
              impactInput,
              el("button", { type: "button", class: "btn btn-primary btn-small", text: currentLang === "en" ? "Analyze" : "Analizar", onclick: loadGraph })
            ]),
            graphOut
          ]
        )
      ]),
      el("div", { class: "col-12" }, [
        panel(
          currentLang === "en" ? "Orchestration flows" : "Orquestación de flujos",
          currentLang === "en" ? "Workflows, checkpoints, and human approval requests (HAR)" : "Flujos ejecutados, puntos de control (checkpoints) y aprobaciones humanas (HAR)",
          [
            el("div", { class: "toolbar-row" }, [
              el("span", { class: "field-label", text: (currentLang === "en" ? "Project:" : "Proyecto:") }),
              orchSelect,
              el("button", { type: "button", class: "btn btn-small", text: currentLang === "en" ? "Load" : "Consultar", onclick: loadOrch })
            ]),
            orchOut
          ]
        )
      ])
    ]);
    wrap.appendChild(grid);
    await Promise.all([loadGraph(), loadOrch()]);
    return wrap;
  }

  // ---------------------------------------------------------------- router
  function go(view) {
    if (view === "project" && state.project) {
      openProject(state.project);
      return;
    }
    state.view = view;
    Array.prototype.forEach.call(document.querySelectorAll(".tab"), function (t) {
      var on = t.getAttribute("data-view") === view;
      t.classList.toggle("is-active", on);
      if (on) t.setAttribute("aria-current", "page"); else t.removeAttribute("aria-current");
    });
    root.innerHTML = "";
    root.appendChild(el("p", { class: "loading", text: currentLang === "en" ? "Loading…" : "Cargando…" }));
    var p;
    if (view === "projects") p = viewProjects();
    else if (view === "attention") p = viewAttention();
    else if (view === "graph") p = viewGraph();
    else if (view === "reports") p = viewReports();
    else if (view === "search") p = viewSearch();
    else p = viewOverview();
    Promise.resolve(p).then(function (node) {
      root.innerHTML = "";
      root.appendChild(node);
    }).catch(function (e) {
      if (window.console && console.error) console.error("se-console render failed:", e);
      root.innerHTML = "";
      root.appendChild(el("p", { class: "notice notice-error" }, [
        el("strong", { text: "Error de consola: " }),
        el("span", { class: "mono", text: e && e.message ? e.message : String(e) }),
        el("br"),
        el("span", { text: "El backend puede no estar disponible. Detalle en la consola del navegador." })
      ]));
    });
  }

  // ---------------------------------------------------------------- theme
  var THEMES = ["magenta", "azul", "claro"];
  var THEME_ALIASES = { dark: "magenta", light: "claro" };   // legacy saved values
  function normalizeTheme(saved) {
    if (saved && THEME_ALIASES[saved]) saved = THEME_ALIASES[saved];
    return (saved && THEMES.indexOf(saved) !== -1) ? saved : "magenta";
  }
  function initTheme() {
    var saved = null;
    try { saved = localStorage.getItem("se-console-theme"); } catch (e) {}
    var theme = normalizeTheme(saved);
    document.documentElement.setAttribute("data-theme", theme);
    var sel = document.getElementById("sel-theme");
    if (sel) sel.value = theme;
  }
  function setTheme(next) {
    if (THEMES.indexOf(next) === -1) return;
    document.documentElement.setAttribute("data-theme", next);
    try { localStorage.setItem("se-console-theme", next); } catch (e) {}
  }

  // ---------------------------------------------------------------- init token ui
  function initTokenUI() {
    var inp = document.getElementById("inp-token");
    var btn = document.getElementById("btn-save-token");
    if (inp) {
      try { inp.value = sessionStorage.getItem("se-console-token") || ""; } catch (e) {}
    }
    if (btn) {
      btn.addEventListener("click", function () {
        setToken((document.getElementById("inp-token") && document.getElementById("inp-token").value) || "");
        var pop = document.getElementById("token-pop");
        if (pop) pop.open = false;
        alert(currentLang === "en" ? "Token saved in sessionStorage" : "Token guardado en sessionStorage");
      });
    }
  }


  // ---------------------------------------------------------------- boot
  document.addEventListener("DOMContentLoaded", function () {
    initTheme();
    initAdvancedMode();
    Array.prototype.forEach.call(document.querySelectorAll(".tab"), function (t) {
      t.addEventListener("click", function () { go(t.getAttribute("data-view")); });
    });
    document.getElementById("sel-theme").addEventListener("change", function () {
      setTheme(this.value);
    });
    document.getElementById("sel-lang").addEventListener("change", function () {
      setLang(this.value);
    });
    initLang();
    var btn = document.getElementById("btn-refresh");
    btn.addEventListener("click", function () {
      btn.classList.add("is-busy");
      if (state.view === "project" && state.project) openProject(state.project);
      else go(state.view);
      setTimeout(function () { btn.classList.remove("is-busy"); }, 400);
    });
    go("overview");
    initTokenUI();
    renderFooterMeta();
    startHeartbeat();
  });
})();
