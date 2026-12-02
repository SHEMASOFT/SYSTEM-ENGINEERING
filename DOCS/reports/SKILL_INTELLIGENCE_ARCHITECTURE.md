# SKILL INTELLIGENCE — Arquitectura y análisis de brechas

| Campo | Valor |
|---|---|
| Documento | `DOCS/reports/SKILL_INTELLIGENCE_ARCHITECTURE.md` |
| Estado | **DISEÑO — no implementado** |
| Fecha | 2026-12-02 |
| Última revisión | 2026-12-02, tras el merge de T36 (`a59078f`) |
| Alcance | Descubrimiento, evaluación, recomendación y aprobación de skills |
| Autor | SHEMA-AI Coordinador (AG-0003) |
| Implementación | **Ninguna**. No se instalaron skills, plugins, dependencias ni se modificaron capabilities, permisos ni contratos. |

## 0. Regla de clasificación

Toda afirmación de este documento lleva una de estas etiquetas:

- **VERIFIED** — se leyó en el código o se comprobó ejecutando el sistema; la evidencia cita `ruta:línea` o la salida real de un comando.
- **REPORTED** — lo afirma el propio proyecto (documentación, comentario, contrato) pero no se verificó de forma independiente.
- **DESIGN-ONLY** — propuesta de este documento. No existe en el sistema.

Nada marcado DESIGN-ONLY puede leerse como capacidad disponible. Este informe **no declara implementada ninguna capacidad**.

---

## 1. Resumen ejecutivo

1. **Ya existe más de lo que parece, y está disperso.** Hay un catálogo (`CATALOG/skills.json`), un motor de descubrimiento (`SCRIPTS/se_core/skills/discovery.py`), un agregador de inteligencia (`SCRIPTS/se_core/intelligence/engine.py`), un validador e instalador con escaneo de seguridad (`SCRIPTS/se_core/mcp/skill_server.py`), un escáner de contenido sospechoso (`SCRIPTS/se_core/skills/security.py`) y un mecanismo real de autoridad humana (`SCRIPTS/se_core/authority.py`). **VERIFIED**
2. **Lo que falta no es un framework: son tres uniones.** (a) el descubrimiento no hablaba el idioma del capability registry —**cerrada en T36**—; (b) el catálogo no distingue tipos de componente ni guarda procedencia, licencia o evaluación; (c) no existe recomendación con explicación ni flujo de aprobación para componentes externos. **VERIFIED + DESIGN-ONLY**
3. **El riesgo principal no es instalar basura: es instalar instrucciones.** Una skill es texto que el modelo obedece. Es una superficie de *prompt injection* con cadena de suministro, no un simple documento. Hoy el escaneo detecta patrones de shell (`rm -rf`, `curl|bash`, `eval`), pero **no** detecta instrucciones hostiles en lenguaje natural. **VERIFIED (lo que no cubre) + DESIGN-ONLY (la mitigación)**
4. **La autoridad humana ya está resuelta y no hay que inventarla.** El token de operador de SE-CONSOLE, con comparación en tiempo constante, fallo cerrado y huella SHA-256 en auditoría, es exactamente el mecanismo que la Fase 5 necesita. Reutilizarlo evita un segundo modelo de permisos. **VERIFIED**
5. **Decisión recomendada:** extender `se intelligence` + `discovery` + `CATALOG`, con un almacén de candidatos en cuarentena separado del corpus canónico, y aprobación por token con registro append-only. **No** crear un servicio "Skill Intelligence" paralelo. **DESIGN-ONLY**

**Lo que este informe no decide:** si se implementa, cuándo, ni en qué orden exacto. Eso requiere autorización explícita del Owner (§12).

---

## 2. Fase 1 — Auditoría del sistema actual

### 2.1 Inventario de componentes

| Componente | Estado | Evidencia | Clasificación |
|---|---|---|---|
| Catálogo de skills | Implementado, esquema *de facto* | `CATALOG/skills.json` (8 entradas, `catalog_version: 1`, sin schema JSON) | VERIFIED |
| Motor de descubrimiento | Implementado, alcance limitado | `SCRIPTS/se_core/skills/discovery.py` | VERIFIED |
| Agregador de inteligencia | Implementado, solo lectura | `SCRIPTS/se_core/intelligence/engine.py` | VERIFIED |
| Tools MCP de catálogo | Implementado | `SCRIPTS/se_core/mcp/skill_server.py:537-886` | VERIFIED |
| Instalación de skill | Implementada, con `confirm` y staging atómico | `skill_server.py:709-886` | VERIFIED |
| Escaneo de seguridad de contenido | Implementado, basado en patrones | `SCRIPTS/se_core/skills/security.py:12-34` | VERIFIED |
| Autoridad de operador (MANUAL) | Implementada, fallo cerrado | `SCRIPTS/se_core/authority.py:1-129` | VERIFIED |
| Gates / atestación de transición | Implementados | `SCRIPTS/se_core/gates.py`, `commands.py:2331-2449` | VERIFIED |
| Capability registry + resolver | Implementados | `CORE/capabilities/capabilities.json`, `SCRIPTS/se_core/capabilities.py` | VERIFIED |
| Contratos de agente (permisos) | Implementados | `SCHEMAS/agent-contract.schema.json` | VERIFIED |
| Adaptador OpenCode | Implementado e idempotente | `SCRIPTS/se_core/opencode/generator.py:86-434` | VERIFIED |
| Memoria persistente | Implementada | `SCRIPTS/se_core/memory/engine.py`, `SCHEMAS/memory/record.schema.json` | VERIFIED |
| Descubrimiento externo (skills.sh, GitHub…) | **No existe** | `discovery.py` solo recorre `SKILLS/` y `PROJECTS/*/skills` | VERIFIED |
| Recomendación explicada | **No existe** | `intelligence/engine.py` emite `discovered_skills` sin beneficio/riesgo/alternativa | VERIFIED |
| Flujo de aprobación de skills | **No existe** | `skill_catalog_install` exige `confirm: true`, no autoridad | VERIFIED |
| Registro de evaluaciones y rechazos | **No existe** | Sin tipos de memoria ni ledger dedicado | VERIFIED |
| Corpus canónico (`CANONICAL_SKILLS`) | Implementado, control por lista explícita | `TESTS/test_skills.py:23-31`, `:56` | VERIFIED |

### 2.2 Coordinador y orquestador

- El coordinador (`AGENTS/shema-ai-coordinador/agent.json`, v1.5.0) tiene permisos `READ`, `ANALYZE`, `WRITE_DOCS`, `WRITE_MEMORY` y **no** tiene `IMPLEMENT` ni `DESTRUCTIVE`. **VERIFIED**
- Su contrato ya le ordena consultar memoria antes de delegar y persistir el cierre con `se memory add --type session`. **VERIFIED**
- El orquestador (`SCRIPTS/se_core/orchestration/engine.py`) persiste outputs por nodo con `memory:new:<topic>`, guarda `constraint` en gates bloqueados y fallos, y tiene `_auto_save_memory` de mejor esfuerzo. **VERIFIED**
- **Ninguno de los dos tiene hoy un punto de extensión para "necesito una capacidad que no tengo".** El orquestador ejecuta nodos de un workflow ya definido; no negocia capacidades. **VERIFIED**

### 2.3 Descubrimiento: lo que hace y lo que no

`SkillDiscovery.discover` exige un proyecto MANAGED bajo `PROJECTS/` y lanza `ValueError` si no lo encuentra (`discovery.py:82-91`). **VERIFIED**

Consecuencia directa: **el repositorio SYSTEM-ENGINEERING no puede analizarse a sí mismo** con este motor, igual que el auto-save del orquestador solo cubre proyectos MANAGED. **VERIFIED**

El emparejamiento de capacidades tiene un defecto estructural (`discovery.py:281-296`):

```python
if "capabilities" in metadata:
    skill_caps.update(metadata["capabilities"])
if "capabilities" in skill:
    skill_caps.update(skill.get("capabilities", []))
```

En `SKILL.json`, `capabilities` es un **objeto** (`{"required": [...], "optional": [...]}`) según `SCHEMAS/skill-contract.schema.json`. `set.update()` sobre un diccionario añade las **claves** (`"required"`, `"optional"`), no los IDs. Por tanto:

- la coincidencia por IDs canónicos **no ocurre**;
- el score real lo determina la heurística de palabras clave sobre `description` y `name` (`discovery.py:289-296`);
- el vocabulario de esa heurística (`verification`, `testing`, `deployment`, `audit`…) **no pertenece** al registry (`filesystem.read`, `structured.reasoning`, `documentation.lookup`…). **VERIFIED**

Hay dos vocabularios incompatibles conviviendo: uno libre, para descubrir; otro canónico, para validar (`se capabilities --check`). Ambos "pasan", por eso el defecto no se nota.

Otros defectos verificados en el mismo módulo:

- `request_id` se calcula dos veces (`discovery.py:126` y `133`); el primero se descarta. **VERIFIED**
- El filtrado y el recorte se ejecutan dos veces (`discovery.py:120-121` y `128-129`). **VERIFIED**
- `_generate_request_id` (`discovery.py:342`) es código muerto. **VERIFIED**
- `status` se fija siempre en `"available"` y `requires_approval` siempre en `True` (`discovery.py:318-319`): la política no se aplica de verdad. **VERIFIED**
- `author` se acepta y no se usa. **VERIFIED**

**Resolución (post-T36, 2026-12-02).** Esta subsección describe el estado *anterior* a T36.
El PR #121 (merge `a59078f`) alineó el emparejamiento con los IDs canónicos leídos de
`capabilities.required`/`optional` y de `metadata.capabilities`, dejó el fallback por palabra
clave solo para vocabulario libre y lo declara en `reason`, aplicó la política de verdad
(`requires_approval`, estado del catálogo dentro del enum del schema) y eliminó los defectos
internos (doble `request_id`, doble filtrado/recorte y código muerto). Añadió además en
`summary` la separación entre capabilities ya existentes, cubiertas por candidatas y no
cubiertas, junto con `no_skill_needed`. Los números de línea citados arriba corresponden al
momento de la auditoría, no al archivo actual. **VERIFIED**

### 2.4 Catálogo

Estructura actual de una entrada (primera entrada real del archivo): `id`, `name`, `purpose`, `category`, `source`, `source_url`, `maintainer`, `version`, `license`, `provenance`, `supported_runtimes`, `dependencies`, `permissions`, `risk_level`, `validation_status`, `installation_state`, `path`, `skill_md_path`, `skill_json_path`, `restrictions`, `skill_kind`. **VERIFIED**

Lo que **no** tiene el catálogo, frente a lo que la Fase 2 pide:

| Campo requerido por la Fase 2 | Estado |
|---|---|
| ID único | Sí (`SK-0001`…) |
| Nombre, descripción, categoría | Sí |
| Procedencia / repositorio original | Parcial (`provenance`, `source_url` existe pero es `null`) |
| Licencia | Sí (campo declarado) |
| Tecnologías compatibles | **No** |
| Agentes compatibles | **No** |
| Runtime compatible | Sí (`supported_runtimes`) |
| Casos de uso | **No** |
| Casos de **no** utilización | **No** (viven en `SKILL.md`, no en el catálogo) |
| Requisitos | **No** |
| Dependencias | Sí |
| Seguridad | Parcial (`risk_level`) |
| Mantenimiento | Parcial (`maintainer`), sin fecha ni estado |
| Reputación y adopción | **No** |
| Evidencias | **No** |
| Estado de evaluación | Parcial (`validation_status`, binario) |
| Estado de instalación | Sí (`installation_state`) |

Además: **el catálogo no distingue tipos de componente**. Todo lo que contiene es una skill. Un MCP está en `CORE/capabilities/capabilities.json`, un agente en `AGENTS/*/agent.json`, un comando en `COMMANDS/commands.json`, y no hay lugar donde se vean juntos con su estado de evaluación. **VERIFIED**

`_catalog_search` solo indexa `name`, `purpose`, `category` y `tags` (`skill_server.py:571-578`); no busca por capacidad, caso de uso ni tecnología. **VERIFIED**

### 2.5 Validación e instalación

`skill_catalog_validate` (`skill_server.py:597-635`) comprueba presencia de `SKILL.md` y `SKILL.json`, ejecuta el escaneo de seguridad y exige `id`, `name`, `purpose`, `category`, `version`. **VERIFIED**

`skill_catalog_install` (`skill_server.py:709-886`) es el activo más valioso y el más reutilizable. Ya hace, verificado línea por línea:

- exige `confirm: true` (`:712`);
- rechaza nombres fuera de `^[a-z][a-z0-9-]*$` (`:720`);
- rechaza symlinks y reparse points de Windows (`:691-707`, `:728`);
- exige que el origen esté dentro del repo **o** del staging `se-skill-sources` en el temp del sistema (`:740-745`);
- valida `SKILL.json` contra `skill-contract` (`:768-771`);
- escanea seguridad y rechaza riesgo `high` (`:778-781`);
- detecta colisión de `skill_id` y de `name` **antes** de tocar el filesystem (`:788-794`);
- activa con `os.rename` atómico (`:806-821`);
- hace rollback y limpieza si algo falla (`:866-886`);
- registra checksum SHA-256 del contenido (`:824`).

Lo que **no** hace: verificar autoridad humana (solo un booleano que el propio llamador escribe), verificar licencia, verificar procedencia real, ni distinguir "instalado" de "aprobado". **VERIFIED**

### 2.6 Agregador de inteligencia

`IntelligenceEngine.run` (`intelligence/engine.py:65-161`) ya integra, en modo **solo lectura**:

1. descubrimiento de skills;
2. contexto de memoria (reciente + relevancia por temas);
3. evaluación de todos los gates;
4. plan de orquestación en *dry-run*;
5. verificación agregada y `next_action`.

El resultado se valida contra `SCHEMAS/intelligence/result.schema.json`. **VERIFIED**

Esto significa que **la Fase 4 (recomendación) tiene un hogar natural**: ese motor ya es exactamente `PROJECT → CAPABILITIES → SKILLS → (falta) RECOMMENDATIONS`. Lo que le falta es la parte explicativa y la decisión de "no hacer nada".

### 2.7 Autoridad, permisos y aprobación humana

El mecanismo de aprobación humana **ya existe** y es sólido (`authority.py`):

- token de operador fuera del repositorio (`~/.config/se-console/token`), 0600, `secrets.token_urlsafe(32)` (`:33-70`);
- comparación en tiempo constante con `hmac.compare_digest` (`:92`);
- **fallo cerrado**: token ausente, vacío o ilegible ⇒ rechazo (`:88-96`);
- la auditoría guarda método, momento y huella truncada, nunca el valor (`:97-101`).

Y `cmd_transition` demuestra el patrón de uso correcto (`commands.py:2398-2419`): `--attest` sin token **no** es autoridad; el nombre en `--by` es solo metadato de auditoría; las condiciones MANUAL atestiguadas se capturan literalmente y se registran con revisión.

Los permisos de agente son un enum cerrado: `READ`, `ANALYZE`, `WRITE_DOCS`, `WRITE_MEMORY`, `IMPLEMENT`, `TEST`, `DEPLOY`, `DESTRUCTIVE` (`SCHEMAS/agent-contract.schema.json`). **No** existe un permiso tipo `APPROVE` o `INSTALL_SKILL`; la autoridad no es un permiso de agente, es posesión del token. **VERIFIED — y esto es un acierto que conviene preservar.**

### 2.8 Memoria

`MemoryEngine` soporta tipos cerrados: `decision`, `architecture`, `discovery`, `constraint`, `capability`, `verification`, `checkpoint`, `relationship`, `session`, `prompt` (`SCHEMAS/memory/record.schema.json`). El registro **no** admite propiedades adicionales en la raíz (`additionalProperties: false`), pero `metadata` es libre. **VERIFIED**

No hay un tipo `skill_evaluation` ni similar. **Añadirlo exigiría modificar un contrato existente**, lo que esta tarea prohíbe. La solución de diseño (§8) se pliega a los tipos existentes.

### 2.9 Adaptador y runtime

`se adapter opencode` copia cada `SKILL.md` de `SKILLS/*/` a `.opencode/skills/` y genera agentes y comandos; es idempotente y byte-idéntico entre pasadas (`generator.py:86-434`, verificado con dos ejecuciones consecutivas: 2 archivos, luego 0). **VERIFIED**

Consecuencia de diseño: **cualquier skill que se instale en `SKILLS/` se convierte automáticamente en instrucción activa del runtime en la siguiente regeneración.** No hay paso intermedio de revisión. Esto refuerza que la cuarentena debe estar **fuera** de `SKILLS/`. **VERIFIED (el hecho) / DESIGN-ONLY (la cuarentena)**

### 2.10 Corpus canónico: `CANONICAL_SKILLS`

El corpus activo no se descubre por convención de directorios solamente: está fijado por una lista explícita en `TESTS/test_skills.py:23-31`, con 8 nombres (`checkpoint-release`, `dbg-systematic`, `impl-tdd`, `rev-adversarial`, `session-closure`, `verification-review`, `visual-frontend-engineering`, `work-mode-selection`). **VERIFIED**

Controles que esa lista impone, verificados en el propio test:

- `TESTS/test_skills.py:56` exige que el conjunto de directorios presentes sea **exactamente** `CANONICAL_SKILLS`: ni uno más, ni uno menos;
- cada skill debe pasar `validate_skill` (`:57`), que comprueba frontmatter, nombre = carpeta y las 11 secciones obligatorias (`REQUIRED_SECTIONS`, verificado: 11);
- cada `SKILL.json` se valida contra `skill-contract`;
- `TESTS/test_opencode_adapter.py:79` fija el conteo en 8 skills generadas, `:97-106` exige que cada `SKILL.md` generado sea byte-idéntico al canónico, y `:121`/`:175`/`:202` fijan 62 artefactos.

Consecuencias para Skill Intelligence:

1. **Añadir una skill al catálogo no basta para que exista en el sistema.** Hay que tocar la lista, los conteos del adapter y el corpus, todo en el mismo cambio. Cualquier automatización de instalación que ignore esto romperá `se validate` y la suite. **VERIFIED (los controles) / DESIGN-ONLY (la consecuencia operativa)**
2. **La lista es hoy el control humano real de admisión.** Es un diff visible que un revisor debe aprobar. Eso es una fortaleza que conviene preservar, no un obstáculo que convenga automatizar. **DESIGN-ONLY**
3. **Un candidato externo no puede entrar por la puerta de atrás:** sin estar en `CANONICAL_SKILLS` y en `SKILLS/`, no llega al adapter. Refuerza §4.1 (cuarentena fuera del corpus). **VERIFIED (el mecanismo) / DESIGN-ONLY (la cuarentena)**

---

## 3. Brechas

Severidad: **Alta** = bloquea el objetivo; **Media** = limita la calidad; **Baja** = deuda.

| ID | Brecha | Evidencia | Severidad | Clasif. |
|---|---|---|---|---|
| G-01 | No existe descubrimiento externo; solo se ve lo ya instalado | `discovery.py:224-265` | Alta | VERIFIED |
| G-02 | El descubrimiento exige un proyecto MANAGED; el repo no se puede analizar | `discovery.py:82-91` | Alta | VERIFIED |
| G-03 | Dos vocabularios de capacidad incompatibles (keywords vs IDs canónicos) | **RESUELTA en T36** (PR #121, merge `a59078f`). Evidencia original: `discovery.py:284-296` vs `capabilities.json` | Alta → cerrada | VERIFIED |
| G-04 | El catálogo no distingue skill / workflow / agente / MCP / tool / plugin | `CATALOG/skills.json` | Alta | VERIFIED |
| G-05 | No hay casos de uso, de no-uso, requisitos, tecnologías ni agentes compatibles | modelo del catálogo | Media | VERIFIED |
| G-06 | No hay estado de evaluación granular ni registro de rechazos | idem | Media | VERIFIED |
| G-07 | No hay recomendación explicada (problema, beneficio, riesgo, alternativa) | `intelligence/engine.py:90-98` | Alta | VERIFIED |
| G-08 | No existe `NO_SKILL_NEEDED` ni criterio de "no conviene" | inexistente | Alta | VERIFIED |
| G-09 | La instalación verifica `confirm: true`, no autoridad humana | `skill_server.py:712` | Alta | VERIFIED |
| G-10 | No hay cuarentena: instalar en `SKILLS/` = activar en el runtime | `generator.py:86` + `skill_server.py:784` | Alta | VERIFIED |
| G-11 | El escaneo de seguridad no cubre instrucciones hostiles en lenguaje natural | `security.py:12-34` | Alta | VERIFIED |
| G-12 | El catálogo no registra checksum/licencia verificable de candidatos externos | `skill_server.py:824` (solo al instalar) | Media | VERIFIED |
| G-13 | `se skill` solo expone `discover`; no hay recommend/evaluate/approve | `se skill --help` | Media | VERIFIED |
| G-14 | Defectos internos de `discovery.py` (doble cálculo, código muerto, política no aplicada) | **RESUELTA en T36** (PR #121). Evidencia original: `discovery.py:126,133,318-319,342` | Baja → cerrada | VERIFIED |
| G-15 | No hay forma de evaluar "candidato externo" sin que exista ya un `SKILL.json` válido | `skill_server.py:756-771` | Media | VERIFIED |

---

## 4. Fase 2 — Diseño del catálogo

### 4.1 Principio: separar el catálogo del corpus

**DESIGN-ONLY.** Tres capas distintas, hoy inexistentes:

```
CATALOG/
  skills.json              # registro publicado: canónicos + instalados (existe hoy)
  candidates/              # NUEVO: candidatos en cuarentena, uno por archivo
    CAND-0001.json
  approvals.log.jsonl      # NUEVO: registro append-only de decisiones humanas
```

- `SKILLS/<name>/` sigue siendo el **corpus activo**: lo que el runtime carga.
- `CATALOG/candidates/` es **inerte**: nada lo lee el adaptador, nada lo ejecuta. Un candidato ahí no puede influir en una sesión.
- `approvals.log.jsonl` es la **prueba** de quién autorizó qué, cuándo y contra qué hash.

El aislamiento es la propiedad de seguridad central del diseño: **un candidato no puede "filtrarse" al runtime por existir en disco**, porque el adaptador solo mira `SKILLS/*/SKILL.md`.

### 4.2 Tipo de componente

**DESIGN-ONLY.** Campo obligatorio `component_type` con valores cerrados:

| Tipo | Qué es | Dónde vive hoy | ¿Lo carga el runtime? |
|---|---|---|---|
| `skill` | Instrucciones/procedimiento para el modelo | `SKILLS/<n>/` | Sí |
| `workflow` | DAG ejecutable por el orquestador | `PROJECTS/<p>/workflows/` | No |
| `agent` | Contrato de rol y permisos | `AGENTS/<r>/agent.json` | Sí |
| `mcp` | Servidor MCP que aporta providers | registro de capabilities | Indirecto |
| `tool` | Herramienta nativa del runtime | configuración del runtime | Indirecto |
| `plugin` | Extensión de código del runtime | configuración del runtime | Sí |

**Regla:** una skill **nunca** se registra como MCP, y un MCP **nunca** se registra como skill. Un MCP se describe, no se "instala como texto": su incorporación es configuración, no copia de archivos. Mezclarlos es el error que este informe pide evitar explícitamente.

Nota: `skill_kind` (`knowledge`/`behavioral`/`workflow`) **no** es `component_type`. `skill_kind` clasifica *cómo* trabaja una skill; `component_type` clasifica *qué clase de artefacto* es. Un `skill_kind: workflow` sigue siendo `component_type: skill`.

### 4.3 Modelo de datos propuesto (aditivo)

**DESIGN-ONLY.** Campos nuevos, todos opcionales salvo los marcados:

```
identity      id*, name*, component_type*, version*, description*
              category, skill_kind
provenance    source* (se-native | third-party | unknown),
              source_url, repository, commit, license*, license_spdx,
              maintainer, retrieved_at, checksum_sha256
compatibility agent_compatibilities[], technologies[], runtime_support[],
              required_capabilities[], optional_capabilities[]
behavior      use_cases[], when_not_to_use[], requirements[], dependencies[]
evaluation    evaluation_state*, evidence[], test_results[], reviews[],
              reputation {adoption_signal, source, measured_at}
security      risk_level*, findings[], scan_at, scan_version
lifecycle     installation_state*, approved_by, approved_at,
              installed_at, last_reviewed_at
```

`when_not_to_use` es un campo de primera clase, no un anexo: la Fase 2 lo pide y es lo que evita que un catálogo se convierta en una lista de deseos. Hoy esa información existe, pero solo dentro de `SKILL.md` (`## when_not_to_use`) y nadie la consulta desde el catálogo. **VERIFIED (existe en el corpus) / DESIGN-ONLY (que el catálogo la use)**

### 4.4 Estados de evaluación

**DESIGN-ONLY.** Reemplaza el binario `validation_status`:

```
PROPOSED → SCREENED → EVALUATED → RECOMMENDED → APPROVED → INSTALLED
                    ↘ REJECTED (con motivo y alcance)
                    ↘ BLOCKED  (fallo de seguridad o autoridad)
```

`REJECTED` **debe** llevar `rejection_scope`: `project` o `global`. Un rechazo por incompatibilidad con un proyecto concreto **no** es un rechazo global (§8).

### 4.5 Migración

**DESIGN-ONLY.** Aditiva y en dos pasos: primero poblar los campos nuevos de las 8 entradas existentes con valores reales; después hacer `component_type` obligatorio en el validador. Como `CATALOG/skills.json` no tiene schema JSON, esto no rompe contratos publicados, pero **sí** requiere ampliar `TESTS/test_skill_catalog.py` en el mismo cambio.

---

## 5. Fase 3 — Motor de descubrimiento

### 5.1 Pipeline propuesto

**DESIGN-ONLY.** Diez pasos, cada uno con salida y criterio de fallo:

```
1. Detectar necesidad        → ¿qué pide la tarea/proyecto?
2. Normalizar a capacidades  → IDs canónicos del registry, no adjetivos
3. Resolver capacidades      → capabilities.resolve_plan(project, agent, task)
4. Consultar catálogo interno→ búsqueda por capacidad, no solo por texto
5. Decidir si hace falta algo→ si el plan ya cubre REQUIRED: NO_SKILL_NEEDED
6. Buscar externamente       → solo si 5 dice que falta
7. Capturar procedencia      → repo, commit, licencia, checksum, fecha
8. Evaluar compatibilidad    → capacidades, runtime, tecnologías, agente
9. Duplicación y seguridad   → ¿ya lo tenemos? ¿qué patrones peligrosos?
10. Registrar como candidato → CATALOG/candidates/, estado PROPOSED
```

El orden importa: **el paso 5 va antes del 6**. Buscar fuera antes de saber si falta algo es cómo se acumulan dependencias innecesarias.

### 5.2 Detección de necesidad

**DESIGN-ONLY.** Tres señales, en orden de fiabilidad:

1. **Explícita:** el nodo de workflow o la tarea declara `capabilities.required` que no resuelven a `ALLOW`/`REQUIRED`.
2. **Estructural:** el proyecto declara un dominio (`DOMAINS/<d>/domain.json`) cuyas `gate_additions` no tienen condición evaluable hoy.
3. **Heurística:** texto de la tarea. **Nunca** es suficiente por sí sola para proponer una instalación; solo para sugerir una búsqueda interna.

### 5.3 Fuentes externas

**DESIGN-ONLY.** Fuentes nombradas en el encargo: skills.sh, GitHub, Anthropic Skills, Vercel Agent Skills, Superpowers, Matt Pocock Skills, y repositorios especializados.

Reglas que el diseño impone a toda fuente:

- **Ninguna fuente se ejecuta.** Se lee texto y metadatos; no se corre un instalador ajeno.
- **Toda fuente es un adaptador** con: URL canónica, método de obtención, campos que aporta y limitaciones declaradas.
- **Sin red en tests.** Cada adaptador se prueba contra fixtures versionados. Un adaptador que necesita red para pasar la suite está mal diseñado.
- **La procedencia se captura, no se infiere:** repositorio, commit exacto, licencia declarada y checksum del contenido obtenido.
- **Popularidad ≠ calidad.** Las estrellas, descargas o menciones entran como `reputation.adoption_signal` con su fuente y fecha, y **nunca** suman al *score* de aptitud. Son dos ejes separados y se muestran separados.

### 5.4 Cuarentena

**DESIGN-ONLY.** Un candidato entra en `CATALOG/candidates/CAND-XXXX.json`. **No** tiene `SKILL.md` activo. Para pasar a evaluación necesita un `SKILL.json` válido contra `skill-contract` y contenido escaneado.

Esto resuelve G-10 y G-15 a la vez: se puede evaluar un candidato antes de que exista un paquete instalable, y **nada** de lo evaluado llega al runtime sin aprobación.

---

## 6. Fase 4 — Motor de recomendación

### 6.1 La cadena

**DESIGN-ONLY.**

```
PROJECT → TASK → REQUIRED CAPABILITIES → AVAILABLE SKILLS → RECOMMENDATIONS
```

Cada eslabón ya tiene representación en el sistema, salvo el último:

| Eslabón | Representación existente | Clasif. |
|---|---|---|
| PROJECT | `PROJECT.json` + `profiles` | VERIFIED |
| TASK | `SCHEMAS/task/task.schema.json` | VERIFIED |
| CAPABILITIES | registry + `resolve_plan` con estados `ALLOW/DENY/OPTIONAL/REQUIRED` | VERIFIED |
| SKILLS | `SKILL.json` + catálogo | VERIFIED |
| RECOMMENDATIONS | **no existe** | — |

### 6.2 Contrato de una recomendación

**DESIGN-ONLY.** Toda recomendación debe responder, o no es una recomendación:

```
problem_solved      qué problema concreto resuelve
relevance           por qué aplica a ESTE proyecto/tarea (capacidades que cubre)
expected_benefit    qué mejora medible o verificable se espera
requirements        capacidades, runtime, permisos, dependencias
risks               seguridad, mantenimiento, licencia, complejidad añadida
alternatives[]      otra skill, hacerlo con lo existente, o no hacer nada
why_not             argumento explícito en contra (obligatorio, no opcional)
evidence[]          qué respalda la recomendación y con qué clasificación
decision            RECOMMEND | CONSIDER | NO_SKILL_NEEDED
```

`why_not` es obligatorio incluso cuando la recomendación es positiva. Una recomendación sin contraargumento es publicidad.

### 6.3 `NO_SKILL_NEEDED`

**DESIGN-ONLY.** Debe emitirse cuando:

1. todas las capacidades requeridas ya resuelven `ALLOW` o `REQUIRED` para el agente y la tarea;
2. la mejor candidata cubre menos capacidades que las que ya están disponibles;
3. la candidata exige permisos (`WRITE_DOCS`, `IMPLEMENT`, `DESTRUCTIVE`) que el rol no tiene;
4. el coste de incorporación (nueva dependencia, nuevo runtime, mantenimiento) supera el beneficio declarado;
5. la única evidencia disponible es popularidad.

`NO_SKILL_NEEDED` no es un fallo del motor: es un resultado con el mismo rango que los demás y debe poder registrarse en memoria como decisión.

### 6.4 Scoring

**DESIGN-ONLY.** Separar tres puntuaciones que no deben mezclarse:

- **aptitud** (0–1): capacidades cubiertas ÷ capacidades requeridas;
- **confianza** (0–1): calidad de la evidencia (verificada en el repo > reportada por terceros > inferida);
- **coste** (cualitativo): dependencias, permisos, mantenimiento, superficie de ataque.

Se presentan por separado y **no se colapsan en un número único**. Un índice compuesto invita a ordenar por él y a ignorar que una skill con aptitud 1.0 y `DESTRUCTIVE` no es la mejor opción.

---

## 7. Fase 5 — Aprobación del Owner

### 7.1 Principio

**DESIGN-ONLY.** El coordinador **investiga, evalúa y propone** de forma autónoma. **No** instala, adapta ni modifica sin autorización explícita. Nunca hay instalación automática, ni siquiera de una skill "obviamente buena".

### 7.2 Máquina de estados

**DESIGN-ONLY.**

```
CANDIDATE ──evaluate──> EVALUATED ──recommend──> RECOMMENDED
                                                   │
                                    ┌──────────────┴──────────────┐
                                    │  (sin token: rechazo)       │
                            ┌───────▼────────┐          ┌─────────▼──────┐
                            │ PENDING_OWNER  │          │  NOT_INSTALLED │
                            └───────┬────────┘          └────────────────┘
                                    │ token + confirm
                            ┌───────▼────────┐
                            │    APPROVED    │──install──> INSTALLED
                            └───────┬────────┘
                                    │
                            (cualquier punto) ──> REJECTED {scope, reason}
```

### 7.3 Qué se muestra antes de pedir aprobación

**DESIGN-ONLY.** Obligatorio, sin excepción:

1. nombre y descripción;
2. origen: repositorio, commit, autor, licencia;
3. beneficio esperado y **riesgos**, incluidos los de seguridad;
4. **si se instala algo existente o se crea algo propio** — son operaciones distintas y el Owner debe saber cuál autoriza;
5. archivos y contratos afectados (rutas exactas, por ejemplo `SKILLS/<n>/`, `CATALOG/skills.json`, `.opencode/skills/`);
6. cambios que se regenerarán (adaptador) y su efecto;
7. la decisión concreta: `APPROVE`, `REJECT` o `DEFER`.

### 7.4 Autoridad

**DESIGN-ONLY.** Se reutiliza `SCRIPTS/se_core/authority.py` sin cambios:

- el token se presenta por `--console-token`, `SE_CONSOLE_TOKEN` o `--console-token-file` (`authority.py:104-129`);
- se verifica en tiempo constante y **falla cerrado** (`:78-101`);
- en el registro queda método, momento y huella truncada; el valor nunca.

`confirm: true` deja de ser suficiente por sí solo: pasa a ser la **segunda** condición. La primera es la autoridad.

**Motivo:** hoy `skill_catalog_install` acepta `confirm: true` de cualquier llamador, incluido un agente. Eso no es una aprobación del Owner; es una confirmación de intención del propio ejecutor. **VERIFIED**

### 7.5 Registro

**DESIGN-ONLY.** `CATALOG/approvals.log.jsonl`, una línea por decisión, append-only:

```json
{"at":"<iso>","action":"approve|reject|defer","component_type":"skill",
 "name":"<n>","candidate_id":"CAND-0001","from_state":"PENDING_OWNER",
 "to_state":"APPROVED","actor":"<owner>","method":"flag|env|file",
 "token_fingerprint":"<12 hex>","reason":"<texto>","content_sha256":"<hash>",
 "affected_paths":["SKILLS/<n>/","CATALOG/skills.json"]}
```

Una aprobación ligada a un `content_sha256` concreto **no** autoriza un contenido distinto: si el hash cambia, la aprobación no aplica y hay que volver a pedirla. Esto evita el "aprobar una vez, instalar otra cosa".

---

## 8. Fase 6 — Memoria y aprendizaje

### 8.1 Restricción que condiciona el diseño

Los tipos de memoria son un enum cerrado (`SCHEMAS/memory/record.schema.json`) y esta tarea prohíbe modificar contratos. **VERIFIED**

Por tanto: **no** se crea un tipo `skill_evaluation`. Se usan los tipos existentes con `topic_key` estables. Ventaja adicional: `se memory search` y `intelligence.memory_context` ya funcionan sobre ellos sin cambios.

### 8.2 Mapeo propuesto

**DESIGN-ONLY.**

| Qué registrar | Tipo | `topic_key` | Scope |
|---|---|---|---|
| Skill evaluada | `capability` | `skill-eval-<name>` | `global` |
| Recomendación emitida | `decision` | `skill-rec-<project>-<task>` | `project` |
| Skill instalada | `capability` | `skill-installed-<name>` | `global` |
| Skill rechazada (proyecto) | `decision` | `skill-reject-<name>-<project>` | `project` |
| Skill rechazada (global) | `decision` | `skill-reject-<name>` | `global` |
| Resultado de uso | `verification` | `skill-outcome-<name>-<project>` | `project` |
| Compatibilidad demostrada | `verification` | `skill-compat-<name>-<project>` | `project` |
| Problema encontrado | `constraint` | `skill-issue-<name>` | `global` |

Campos dentro de `content`: `title`, `summary`, `evidence[]` con clasificación `VERIFIED/REPORTED/DESIGN-ONLY`, `decision`, `scope_reason`.

**Resultado de uso ≠ compatibilidad demostrada.** El primero responde "¿sirvió?" (beneficio, fricción, si se volvería a usar). La segunda responde "¿funcionó aquí, con evidencia?": runtime y versión, agente, capacidades requeridas que resolvieron, comando o flujo ejecutado y su salida. La compatibilidad demostrada **exige** al menos una evidencia `VERIFIED`; una afirmación del proveedor ("compatible con OpenCode") se registra como `REPORTED` y no habilita por sí sola una recomendación de instalación. Ambas son `scope: project`: que una skill sea compatible en un proyecto no prueba que lo sea en otro con otro runtime o permisos.

### 8.3 La regla que evita el error más caro

**DESIGN-ONLY.** Un rechazo **nunca** se generaliza por defecto:

- rechazo por incompatibilidad con un proyecto ⇒ `scope: project`, `topic_key` incluye el proyecto;
- rechazo por inseguridad, licencia incompatible o mantenimiento abandonado ⇒ `scope: global`, y **ese sí** impide recomendarla en cualquier proyecto;
- preferencia personal del Owner ("no me gusta este estilo") ⇒ se registra como preferencia, **no** como evaluación técnica, y no bloquea la recomendación: la marca.

Tres cosas distintas, tres registros distintos. Mezclarlas convierte el aprendizaje en prejuicio.

### 8.4 Confirmación

Aplicando `session-closure` (SK-0008), el cierre de una evaluación **no** se declara sin confirmar la persistencia con `se memory query`/`se memory search`. Si falla el almacenamiento, el resultado es `BLOCKED`, no "hecho".

Recordatorio verificado en T35: `se memory get` exige `--project`; sin él responde `not found` incluso para registros del store global.

---

## 9. Fase 7 — Arquitectura y entregables

### 9.1 Diagrama

**DESIGN-ONLY.**

```
                         ┌──────────────────────────────┐
                         │  Coordinador (AG-0003)       │
                         │  analiza · propone · cierra  │
                         └──────────────┬───────────────┘
                                        │ (nunca instala)
                         ┌──────────────▼───────────────┐
                         │  se intelligence (existente) │
                         │  + recommendations (nuevo)   │
                         └───┬───────┬──────────┬───────┘
                             │       │          │
             ┌───────────────▼─┐ ┌───▼──────┐ ┌─▼────────────────┐
             │ discovery       │ │ memory   │ │ gates/verify     │
             │ (extender)      │ │(existente)│ │ (existente)      │
             └───┬─────────────┘ └──────────┘ └──────────────────┘
                 │
     ┌───────────▼────────────┐        ┌───────────────────────────┐
     │ capability registry    │        │ fuentes externas          │
     │ (autoridad del vocab.) │        │ adaptadores · solo lectura │
     └────────────────────────┘        └─────────────┬─────────────┘
                                                     │ propone
                        ┌────────────────────────────▼──────────────┐
                        │ CATALOG/candidates/  (CUARENTENA, inerte)  │
                        └────────────────────────────┬──────────────┘
                                                     │ evaluate
                        ┌────────────────────────────▼──────────────┐
                        │ OWNER: token + decisión explícita          │
                        │ authority.py (existente)                   │
                        └────────────────────────────┬──────────────┘
                                                     │ APPROVED
                        ┌────────────────────────────▼──────────────┐
                        │ skill_catalog_install (existente)          │
                        │ staging atómico + escaneo + checksum       │
                        └────────────────────────────┬──────────────┘
                                                     │
                        ┌────────────────────────────▼──────────────┐
                        │ SKILLS/<n>/  →  adapter  →  runtime        │
                        └───────────────────────────────────────────┘
```

### 9.2 Componentes y responsabilidades

**DESIGN-ONLY.**

| Componente | Responsabilidad | Reutiliza | Nuevo |
|---|---|---|---|
| `capabilities.resolve_plan` | Único dueño del vocabulario de capacidades | ✅ | — |
| `skills/discovery.py` | Emparejar capacidades con candidatas | ✅ (corregido) | matching por IDs |
| `intelligence/engine.py` | Agregar y recomendar con explicación | ✅ | `recommendations` |
| `mcp/skill_server.py` | Validar, instalar, enable/disable | ✅ | autoridad en install |
| `skills/security.py` | Escaneo de contenido | ✅ | reglas de instrucción |
| `authority.py` | Autoridad humana | ✅ tal cual | — |
| `memory/engine.py` | Persistir evaluaciones y decisiones | ✅ tal cual | convención de claves |
| `opencode/generator.py` | Materializar en el runtime | ✅ tal cual | — |
| `CATALOG/candidates/` | Cuarentena | — | ✅ |
| `CATALOG/approvals.log.jsonl` | Prueba de autorización | — | ✅ |
| Adaptadores de fuente | Leer catálogos externos | — | ✅ |

**Reutilización frente a nuevo:** 7 de 10 piezas ya existen. Las tres nuevas son **datos y adaptadores de lectura**, no un motor. Ese es el argumento contra un framework paralelo.

### 9.3 Contratos JSON propuestos

**DESIGN-ONLY. Nada de esto está creado; crearlos requeriría autorización.**

| Contrato | Propósito | Reutiliza |
|---|---|---|
| `SCHEMAS/skill-candidate/candidate.schema.json` | Candidato en cuarentena | — |
| `SCHEMAS/skill-candidate/evaluation.schema.json` | Evaluación con evidencias | — |
| `SCHEMAS/skill-candidate/recommendation.schema.json` | Recomendación explicada | bases de `skill-discovery/result` |
| `SCHEMAS/skill-candidate/approval.schema.json` | Entrada del ledger | patrón de `transition.attestation` |
| `CATALOG/skills.schema.json` | Esquema del catálogo | — |

Los tres primeros **extienden** `SCHEMAS/skill-discovery/{result,match}.schema.json`, que ya existen y ya modelan `skill_id`, `match_score`, `matched_capabilities`, `reason`, `source`, `status`, `requires_approval`. No se duplican: se amplían.

### 9.4 Flujos

**DESIGN-ONLY.**

**Descubrimiento y evaluación**
```
tarea → capacidades requeridas → resolve_plan → ¿faltan?
  no → NO_SKILL_NEEDED → memoria(decision)
  sí → candidatas internas → candidatas externas → candidato(PROPOSED)
     → compatibilidad + duplicación + seguridad → EVALUATED
```

**Recomendación**
```
EVALUATED → scoring (aptitud | confianza | coste) → explicación completa
  → RECOMMENDED | CONSIDER | NO_SKILL_NEEDED → memoria(decision)
```

**Aprobación**
```
RECOMMENDED → mostrar ficha completa → Owner decide
  sin token    → REJECTED (nunca se aplica)
  con token+confirm → APPROVED → install → INSTALLED → adapter → memoria(capability)
  reject/defer → REJECTED/DEFERRED {scope, reason} → memoria(decision)
```

### 9.5 Integración con coordinador y orquestador

**DESIGN-ONLY.**

- **Coordinador:** nueva responsabilidad — "ante una capacidad faltante, consultar `se intelligence --recommend` antes de improvisar; proponer, nunca instalar". No requiere permisos nuevos: `READ` + `ANALYZE` + `WRITE_MEMORY` bastan para proponer y registrar. Instalar sigue siendo del Owner o de un agente con `IMPLEMENT` **y** token.
- **Orquestador:** los nodos de workflow pueden declarar `capabilities.required`; si un nodo no puede ejecutarse por capacidad faltante, el motor ya sabe registrar `constraint` y bloquear. Se añade la recomendación como **salida del bloqueo**, no como ejecución automática.
- **Nodos nuevos:** ninguno obligatorio. Un nodo opcional `skill_recommend` que produzca la ficha y se detenga a esperar aprobación es suficiente.

### 9.6 Modelo de seguridad

**DESIGN-ONLY.** Amenazas y controles:

| Amenaza | Control propuesto | Estado del control |
|---|---|---|
| **Prompt injection** en `SKILL.md` (instrucciones hostiles en prosa) | Revisión humana obligatoria + reglas heurísticas + diff visible antes de aprobar | **No existe** (mayor riesgo del diseño) |
| Comandos destructivos en la skill | Patrones actuales (`security.py`) | Existe |
| Symlink / reparse point | Rechazo explícito | Existe |
| Path traversal / origen fuera de staging | Rechazo explícito | Existe |
| Instalación no autorizada | Token de operador + `confirm` + hash ligado | Parcial (falta token) |
| Sustitución tras aprobación | `content_sha256` en la aprobación | No existe |
| Licencia incompatible | Campo `license_spdx` + lista permitida | No existe |
| Candidato contaminando el runtime | Cuarentena fuera de `SKILLS/` | No existe |
| Dependencia externa no revisada | `dependencies[]` visible en la ficha | Parcial (campo existe, no se usa) |

**Conclusión honesta:** el diseño **no** resuelve por completo el riesgo de instrucciones hostiles. Ninguna heurística sustituye a que un humano lea lo que va a instalar. El control real es que el humano *tenga que* leerlo, y que el sistema le muestre el diff y el origen.

### 9.7 Plan incremental

**DESIGN-ONLY. Cada fase es un PR independiente y reversible. Ninguna se autoriza por este documento.**

| Fase | Contenido | Depende de | Riesgo |
|---|---|---|---|
| **T36** ✅ **CERRADA** | Alinear `discovery.py` con IDs canónicos; corregir G-03 y G-14; tests | Mergeada en `a59078f` (PR #121, 2026-12-02) | Cerrada |
| **T37** | Catálogo v2 aditivo + `component_type` + `when_not_to_use` + test de catálogo | T36 | Bajo |
| **T38** | `recommendations` en `IntelligenceEngine` + `NO_SKILL_NEEDED` + `se skill recommend` | T37 | Medio |
| **T39** | Cuarentena `CATALOG/candidates/` + evaluador (`evaluate`) | T37 | Medio |
| **T40** | Aprobación con token + `approvals.log.jsonl` + autoridad en `skill_catalog_install` | T39 | **Alto** (toca instalación) |
| **T41** | Adaptadores de fuente externa (fixtures, sin red en tests) | T39 | Medio |
| **T42** | Memoria: familias `skill-*` + hook de cierre | T38, T40 | Bajo |

Orden deliberado: **la aprobación (T40) va después de la cuarentena (T39)**, porque aprobar algo que aún no está aislado no protege de nada.

---

## 10. Riesgos

**DESIGN-ONLY salvo donde se indica.**

| ID | Riesgo | Prob. | Impacto | Mitigación |
|---|---|---|---|---|
| R-01 | Revisión humana superficial de una skill maliciosa | Media | Alto | Diff + origen + hash + ficha obligatoria; no automatizar la lectura |
| R-02 | El catálogo diverge del corpus real | Alta | Medio | Validación en `se validate`/`doctor` comparando catálogo ↔ `SKILLS/` |
| R-03 | Se construye un framework paralelo | Media | Alto | Reutilizar las 7 piezas existentes; nuevas = datos y adaptadores |
| R-04 | La aprobación se vuelve un sello automático | Media | Alto | Token + hash ligado; sin `--attest` equivalente no hay avance |
| R-05 | Rechazos que se generalizan y bloquean skills útiles | Media | Medio | `rejection_scope` obligatorio (§8.3) |
| R-06 | Coste de mantenimiento de los adaptadores de fuente | Alta | Medio | Pocos adaptadores, contrato común, fixtures, fallo aislado |
| R-07 | Cambios de schema rompen tests o adaptador | Media | Medio | Aditivo primero, obligatorio después; tests en el mismo PR |
| R-08 | El descubrimiento propone ruido en cada ejecución | Media | Bajo | Umbral mínimo de aptitud y `NO_SKILL_NEEDED` por defecto |

---

## 11. Alternativas consideradas

**DESIGN-ONLY.**

| Opción | Ventajas | Desventajas | Veredicto |
|---|---|---|---|
| **A. Extender `intelligence` + `discovery` + catálogo** | Reutiliza 7 piezas, un solo CLI, gobernanza existente | Toca código central (`intelligence`, `skill_server`) | **Recomendada** |
| B. Servicio "Skill Intelligence" separado | Aislamiento, libertad de diseño | Duplica descubrimiento, catálogo y memoria; segundo modelo de permisos | Rechazada |
| C. Herramienta externa + importación manual | Cero código | Sin gobernanza, sin auditoría, sin memoria; traslada el problema al humano | Rechazada |
| D. Solo documentar y no implementar | Coste cero | Las brechas G-01/G-07/G-09 siguen abiertas | Válida si el Owner decide no invertir |

La opción D es legítima: este informe ya permite decidir con información. No todo hallazgo obliga a construir.

---

## 12. Decisiones pendientes del Owner

**Ninguna de estas decisiones está tomada por el coordinador.**

1. ~~¿Se autoriza implementar T36?~~ **Decidida:** T36 se autorizó, se implementó y se mergeó (PR #121, `a59078f`). La decisión vigente es si se publica este informe y si se autoriza T37.
2. ¿El catálogo admite `component_type` como campo obligatorio, o se queda opcional por compatibilidad?
3. ¿La aprobación se limita a componentes **externos**, o también a skills propias nuevas?
4. ¿Los adaptadores de fuente externa entran en el alcance, o el descubrimiento se limita al catálogo interno en la primera etapa?
5. ¿`NO_SKILL_NEEDED` se registra siempre en memoria, o solo cuando el Owner lo consulta?
6. ¿Quién puede aprobar: solo el Owner, o cualquier portador del token de operador?
7. ¿Se acepta el riesgo residual de R-01 (revisión humana superficial), dado que ninguna mitigación automática lo elimina?

---

## 13. Criterio de éxito

Este documento cumple su objetivo si permite al Owner decidir **si**, **qué** y **en qué orden** incorporar Skill Intelligence, sabiendo:

- qué ya existe (7 de 10 piezas) y no hace falta reconstruir;
- qué falta exactamente (G-01…G-15) con evidencia en `ruta:línea`;
- qué riesgo es irreducible y quién lo asume (R-01);
- qué decisiones no puede tomar el sistema por él.

**No** declara implementada ninguna capacidad. **No** instaló nada. **No** modificó capabilities, permisos, contratos, plugins ni dependencias.

---

## 14. Vigencia de este documento y lección de T36

### 14.1 La revisión humana de T36 demostró la tesis de este informe

T36 no quedó correcto a la primera. La revisión detectó que `no_skill_needed` se calculaba
solo con las capabilities canónicas e ignoraba `free_form_requested`: con una canónica ya
disponible **más** un término de vocabulario libre cubierto por una candidata, el resultado
declaraba que no hacía falta ninguna skill y marcaba la candidata como meramente
complementaria. Se corrigió en el commit `be0a383` exigiendo también
`not free_form_requested`, con tres tests nuevos que fijan el caso mixto y el control.

Esto es exactamente R-01 y §9.6: ningún chequeo automático sustituye a una revisión que
busca el caso que el implementador no probó. La evidencia es del propio proyecto, no de un
ejemplo hipotético. **VERIFIED**

### 14.2 Regla de vigencia

Al cierre de **cada** fase del plan §9.7, este informe se revisa en el mismo PR o se registra
la revisión como deuda pendiente mediante `session-closure`. La revisión cubre: brechas que
dejaron de estar abiertas, estados del plan, decisiones ya tomadas y afirmaciones que el
código actual contradice.

Un informe de arquitectura que no se revisa se convierte en documentación falsa con buena
presentación. La fecha de `Última revisión` de la cabecera es la prueba de que esta regla se
aplicó; su ausencia de actualización es una señal de deuda, no un detalle cosmético.

## Anexo A — Verificación realizada

Comandos ejecutados para sostener los hallazgos (todos de solo lectura):

```text
se skill --help                       → solo {discover}
se orchestrate --help                 → create|execute|checkpoint|list
se capabilities --check               → PASS (registry, skills, agents)
se doctor                             → PASS=21 WARN=0 FAIL=0
se adapter opencode (2 veces)         → 8 skills; 2 archivos, luego 0 (idempotente)
```

Verificación posterior, tras el merge de T36 (PR #121, `a59078f`):

```text
unittest TESTS.test_skill_discovery -v   : 14 tests OK (11 iniciales + 3 del caso mixto)
unittest discover -s TESTS               : 1561 tests OK
pytest (installer/console/web)           : 308 passed, 5 skipped
se validate                              : PASS
se doctor                                : PASS=21 WARN=0 FAIL=0
se capabilities --check                  : PASS
CI en main tras el merge                 : windows-latest, ubuntu-latest y bootstrap smoke success
```

Lecturas de código citadas: `skills/discovery.py`, `intelligence/engine.py`,
`mcp/skill_server.py`, `skills/security.py`, `authority.py`, `gates.py`,
`commands.py` (`cmd_transition`, cobertura), `capabilities.py`, `opencode/generator.py`,
`SCHEMAS/{skill-contract,agent-contract,memory/record,skill-discovery/*}.json`,
`CORE/capabilities/capabilities.json`, `CATALOG/skills.json`.

## Anexo B — Índice de clasificación

- **VERIFIED:** §2 completa, §3 completa, §9.1 (piezas), §9.2 (columna "reutiliza").
- **REPORTED:** el contrato de `skill_kind` como clasificación de comportamiento (§4.2), las `gate_additions` por dominio (§5.2).
- **DESIGN-ONLY:** §4.1–4.5, §5 completa, §6 completa, §7 completa, §8.2–8.3, §9 (salvo lo citado), §10, §11, §12.
