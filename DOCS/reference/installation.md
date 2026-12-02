# Installation — SYSTEM ENGINEERING

SYSTEM ENGINEERING (SE) is **portable and self-contained**. It does not require
`repo externo`, a specific runtime, a specific harness, or a specific model. This guide
describes how to obtain SE on a clean machine and get it running, and how to add
optional capabilities.

The reference implementation is a Python CLI: `python3 SCRIPTS/se.py <command>`.
On Windows the interpreter is `python`, so throughout this guide read `python3` as
`python` and use backslash paths (`python SCRIPTS\se.py <command>`).

Resumen en español para una máquina limpia:
[`instalacion-equipos-nuevos.es.md`](instalacion-equipos-nuevos.es.md).

---

## 1. Runtime base

| Dependency | Required | Purpose |
|---|---|---|
| `python3` 3.10+ | **yes** | Runs the reference CLI (`SCRIPTS/se.py`) and the SE Python MCP servers |
| `node` | **yes for MCP** | Runs the portable Python MCP launcher |
| `npx` | **yes for MCP** | Runs the package-based MCP servers (`context7`, `filesystem`) |
| `jsonschema` | **yes** | Schema validation; `se doctor` reports FAIL without it |
| `PyYAML` | optional | Skill frontmatter parsing (falls back to a line parser if absent) |
| `requests` | optional | `local` LLM provider (Ollama / vLLM / OpenAI-compatible) |
| `openai`, `anthropic` | optional | `openai` / `anthropic` LLM providers |

The Windows one-command bootstrap installs Python 3.12 when no 3.10+ interpreter
is found: it tries winget, Chocolatey and Scoop, then the official signed
python.org installer for the current user (no administrator required).
`--dry-run` never installs prerequisites. On Linux/macOS install `python3` (and
`python3-venv` on Debian/Ubuntu) first: `install.sh` checks them and exits with
instructions, it does not install them.

`se install --bootstrap` and `se setup` run `se_installer` **inside the
interpreter that launched `se.py`**. On a clean machine, either use the wrappers
(`bootstrap.ps1` / `install.sh`, which create `SE-INSTALLER/.venv`) or run
`pip install -e SE-INSTALLER` first; otherwise you get `No module named
se_installer`. Neither command installs Python, authenticates a provider or
starts the console.

Validate the runtime at any time:

```bash
python3 SCRIPTS/se.py doctor
```

---

## 2. Obtain SE

```bash
git clone https://github.com/SHEMASOFT/SYSTEM-ENGINEERING.git SYSTEM-ENGINEERING
cd SYSTEM-ENGINEERING
```

`PROJECTS/` is intentionally excluded from version control: each project keeps its
own history (often its own repository). The clone carries the **system**, not the
projects. The vendored **SE-CONSOLE** web console is included at `SE-CONSOLE/`.

---

## 3. Bootstrap

There are two paths, depending on how much you want installed.

**Minimal (no installer).** Bootstrap is composed from the validated commands:

```bash
python3 SCRIPTS/se.py doctor      # structure, contracts, dependencies, git
```

**Unified installer (recommended).** The `se-installer` package installs SE Core +
Console + the selected MCP servers + runtime adapters in one step, into an isolated
virtual environment. The one-command entry points create that venv, forward every
argument to the CLI, and after a successful `install` also register the SE MCP
servers in `opencode.jsonc`:

```bash
# Windows (PowerShell)
powershell -ExecutionPolicy Bypass -File SE-INSTALLER\bootstrap.ps1 install --recommended
# Linux / macOS
bash SE-INSTALLER/install.sh install --recommended
```

Add `--dry-run` to plan without installing. The interactive selector is launched
with `tui` (Windows `bootstrap.ps1 tui`; Linux/macOS `install.sh tui`). The
wrappers register the MCPs that have a template after a successful install; pass
`--skip-mcp-registration` **to the wrapper** to opt out (the direct
`se-installer install` CLI does not accept that flag). From an already-cloned
checkout you can also chain it through the CLI with `se install --bootstrap`
(see §7).

The Windows bootstrap installs Node/OpenCode through a package manager when they
are missing and refreshes the process `PATH` before running `se install`. If no
winget/Chocolatey/Scoop is available, Node falls back to the official LTS ZIP from
nodejs.org (SHA256 verified, installed under `%LOCALAPPDATA%\Programs\node`) and
OpenCode to its standalone binary. If a tool was installed but is still not found,
open a new terminal and rerun. `se install` registers only servers whose dependencies
are present (`node` + `npx` for `context7`/`filesystem`; `node` + Python for the SE
servers); a skipped server is reported, not marked installed.

> **Where to put a virtualenv.** The one-command entry points keep their venv at
> `SE-INSTALLER/.venv`, which `se doctor` audits cleanly. If you create your own venv,
> keep it **outside** the repository or name it `.venv` at the repository root. Any
> other venv directory *inside* the repo is an unregistered root directory, and one
> whose name is not `.venv` also trips the `secrets` scan (the bundled
> `certifi/cacert.pem`), so `se doctor` reports `FAIL`.

---

## 4. Validate

```bash
python3 SCRIPTS/se.py doctor      # canonical health checks
python3 SCRIPTS/se.py validate    # schemas, agents, domains
```

Both must pass before working with projects.

---

## 5. Adapt agents to a runtime

SE generates the agent layer from its own contracts:

```bash
python3 SCRIPTS/se.py adapter opencode
```

This deploys `agents/`, `commands/`, `skills/` and `mcp/` under `.opencode/`
(generated from `AGENTS/`, `COMMANDS/`, `SKILLS/` and `TEMPLATES/mcp/`), following
OpenCode V2's discovery paths. The output is **generated only** — never edit
`.opencode/` by hand; regenerate instead.

- `shema-ai-coordinador` is generated as the **primary** agent, so it appears in the
  runtime's agent selector; the other 11 roles are generated as **subagents** the
  primary agent can launch. This keeps sessions token-efficient: each subagent runs in
  its own fresh context and only its result returns to the parent.
- Commands render into `.opencode/commands/*.md`; skills render into `.opencode/skills/`.

To start new sessions as the orchestrator, add
`"default_agent": "shema-ai-coordinador"` to `opencode.jsonc`.

> Six adapters ship today: `opencode`, `claude-code`, `codex`, `deepseek`, `pi` and
> `hermes`. `se adapter all` generates claude-code + codex + deepseek + pi at one
> output root; Hermes is excluded because it would overwrite the shared
> `AGENTS.md`/`settings.json`, so run `se adapter hermes` explicitly. Runtime-specific
> behavior belongs in `INTEGRATIONS/`, never in `CORE/` or `SCHEMAS/`.

To make the coordinator available in **every** project, install the layer at user
level instead of into one repository:

```bash
python3 SCRIPTS/se.py adapter opencode --global      # ~/.config/opencode
python3 SCRIPTS/se.py adapter claude-code --global   # ~/.claude
python3 SCRIPTS/se.py adapter deepseek --global      # ~/.dsh (presets via profile patch)
python3 SCRIPTS/se.py adapter codex --global         # ~/.codex (AGENTS.md + agents/)
python3 SCRIPTS/se.py adapter pi --global            # ~/.pi/agent (AGENTS.md + skills/)
python3 SCRIPTS/se.py adapter hermes --global        # ~/.hermes (skills only)
```

Add `--dry-run` to inspect the plan. The per-harness matrix (what is copied and
what is deliberately left out) lives in
[`adapters.md`](adapters.md), section "Global (user-level) install". Existing
instruction files are preserved: SE adds or replaces only its marked block.

### Cloning to another path

The adapter layer is **path-independent**: the generated agents, skills and
instruction blocks contain no absolute path of the clone, so you can delete the
old clone (or a worktree) without breaking it. From the new clone run
`se adapter all --global`; it overwrites the generated files and replaces only
the SE block, never duplicating it. If two clones with different versions
install globally, the last one wins, because there is a single user-level copy.

MCP registration is different: `se install --global` writes **absolute paths of
the clone** into the user config. After moving the clone, re-run
`se install --global` from the new location to update those commands. If the
old clone was deleted first, its entries point to a missing path and its
`.se/lifecycle-state.json` is gone, so `se uninstall` can no longer clean them
up; re-installing from the new clone reuses the same server names, or edit
those entries by hand.

---

## 6. Configure models per agent

Each agent declares its model in its contract, `AGENTS/<name>/agent.json`:

```json
"llm_config": {
  "provider": "openai | anthropic | local | dummy",
  "model": "<model-id>",
  "temperature": 0.3,
  "max_tokens": 4096,
  "provider_options": { "api_key_env": "OPENAI_API_KEY" }
}
```

Providers available: `openai`, `anthropic`, `openrouter`, `ollama`, `local`
(Ollama / vLLM / OpenAI-compatible), `dummy` (no key, deterministic — for tests).
API keys are read from environment variables named in
`provider_options.api_key_env`.

`se adapter opencode` renders `model: <provider>/<model>` (and `temperature`, when
declared) into `.opencode/agents/<role>.md`; `se adapter codex` writes the model to
`.codex/agents/<role>.toml`. If `model` already contains a `/`, it is used verbatim;
otherwise the `provider` is prepended. The aliases `free` → `openrouter` and
`local` → `ollama` are provided for convenience. For another provider, use its
OpenCode provider ID.

> Overrides can also be set without editing contracts:
> `python3 SCRIPTS/se.py shema-ai model --list`, `--set <AGENT> <provider/model>`
> or `--global-model <provider/model>`. Re-run the adapter afterwards to render
> the change into the runtime files.

### OpenCode provider auth

SE generates the agent files but does not store provider credentials. Authenticate
the runtime once before starting a session:

```bash
opencode auth login
opencode auth list      # verify the configured provider
```

Without a provider, OpenCode starts but agent model calls fail. Environment
variables named by the agent contract (for example `OPENAI_API_KEY`) are the
alternative to the interactive login.

---

## 7. Register MCPs with `se install` (optional)

MCP integrations are **optional**; none is required by SE. `se install` takes you from a
cloned checkout to a runtime-configured OpenCode environment: it detects the OS and
preflights the external tools. A plain `se install` does **not** install third-party
tools; it warns and skips their servers. `--bootstrap` runs the unified installer first,
which can install Node/OpenCode via its installer components, then continues with
registration.
It writes the servers declared in `TEMPLATES/mcp/*.json.tmpl` straight into the runtime
config (surgical, portable edits — the `opencode` CLI is not needed for registration),
and reports what was registered, skipped or still missing.

Before registration, every selected `npx` server is started and asked for an MCP
`initialize` response. This catches a broken Node install, a bad shim or a package that
cannot start; a server that does not answer is reported and **skipped** instead of being
written into the config. A timeout is retried up to 3 times with 0.25 s and 0.5 s backoff;
deterministic failures are not retried and `tras N intentos` is printed only after the
retries are exhausted. The check may download the package into the `npx` cache on first
use. Pass `--no-verify-servers` to skip the handshake (for example, offline).

For a full bootstrap — SE Core + Console + MCPs + runtimes installed, then the MCP servers
registered — pass `--bootstrap`: it runs the unified installer (`se-installer`) first and
then continues with the registration below. The one-command entry points are
[`SE-INSTALLER/bootstrap.ps1`](../../SE-INSTALLER/bootstrap.ps1) (Windows) and
[`SE-INSTALLER/install.sh`](../../SE-INSTALLER/install.sh) (Linux/macOS), which create an
isolated venv, install `se-installer` into it, and forward the arguments to the CLI.
After a successful `install` they also run this registration automatically. The
TUI does the same for the selected MCPs. Custom `-c/--components` selections on
`install`, runtimes without `opencode`, and `--skip-mcp-registration` skip it.
`se install --bootstrap --json` returns the bootstrap summary only and **skips MCP
registration**; omit `--json` when you want registration in the same command.

### Una sola ruta, tres entradas

Hay una sola implementación del bootstrap: `se_installer.orchestrator`. Las tres
primeras filas son entradas de bootstrap; la cuarta es la misma implementación
detrás de otra interfaz. No son instaladores distintos:

| Entrada | Cuándo usarla | Qué hace |
|---|---|---|
| `SE-INSTALLER/bootstrap.ps1 install --recommended` | Windows, clon limpio | Crea el venv, corre `se-installer` y registra los MCP con `se install` |
| `SE-INSTALLER/install.sh install --recommended` | macOS/Linux, clon limpio | Igual que la anterior |
| `python3 SCRIPTS/se.py install --bootstrap` | Ya estás en el CLI de SE | Corre `se-installer` y continúa con el registro |
| `SE-INSTALLER/install-web.ps1` | Prefieres una interfaz en el navegador | Levanta el mismo orquestador; cambia la UI, no el instalador |

Regla práctica: desde cero usa el script de tu sistema; `--bootstrap` es el atajo
cuando ya estás dentro del CLI; la interfaz web solo cambia cómo se eligen los
componentes. `--runtimes`, `--all` y `--include-gated` pertenecen al CLI de
`se-installer` (o al script que lo reenvía); en la web se seleccionan en pantalla.

The reproducible clean-Windows check (Windows Sandbox or disposable VM) is documented in
[clean-machine-smoke.md](clean-machine-smoke.md).

```bash
python3 SCRIPTS/se.py install --dry-run     # plan only: writes nothing
python3 SCRIPTS/se.py install               # register every server in the project config
python3 SCRIPTS/se.py install --bootstrap   # run se-installer, then register
```

| MCP | What it is for | Third party |
|---|---|---|
| `context7` | Up-to-date library documentation | yes |
| `filesystem` | Read/write files under a root (MCP reference server) | yes |
| `skill-server` | SE's own stdio skill server (SDD/ODD/RDD + skill catalog tools) | SE-owned |
| `memory-server` | SE's shared memory engine over MCP | SE-owned |

### skill_catalog_install

`skill_catalog_install` installs a skill from a controlled local source into `SKILLS/` and registers it in `CATALOG/skills.json`.

- Arguments: `name` (skill name), `source_path` (local source directory), `confirm` (must be `true`).
- Allowed roots for `source_path`: the repo root or `<tmp>/se-skill-sources`. Traversal, symlinks and Windows reparse points are rejected.
- Validations: skill name (`^[a-z][a-z0-9-]*$`), `SKILL.json` contract, name match between the requested name and the SKILL.json name, and the static security scan (high risk blocks).
- Collision checks (skill_id/name) run before any filesystem change.
- Activation is atomic (`os.rename` from a staging dir under `SKILLS/`); rollback removes only what this install created (target dir and catalog entry, gated by the `activated` flag).

Known limitations: no catalog lock for concurrent installs; no dependency resolution; no update mechanism; only `SKILL.md` and `SKILL.json` are copied; Windows reparse-point detection may not be exhaustive.

### Flags

| Flag | Effect |
|---|---|
| `--project <dir>` | Target project directory (default: current directory) |
| `--global` | Register into the user config instead of the project config; implies omitting `filesystem` (see below) |
| `--all` | Register every server (default; mutually exclusive with `--with`) |
| `--with a,b,c` | Register only the listed servers |
| `--no-register` | Preflight and plan only; perform no registration |
| `--no-verify-servers` | Skip the MCP `initialize` handshake before registering (offline/faster; a broken server may be written) |
| `--generate-adapter` | Also generate the OpenCode adapter for the target project |
| `--env-target {auto,windows,wsl,linux,macos}` | Runtime environment to target when resolving paths (default: `auto`; `wsl` translates Windows paths to `/mnt/<drive>`) |
| `--bootstrap` | Run the unified `se-installer` (SE Core + Console + MCPs + runtimes, and runtime configs) first, then register |
| `--bootstrap-components a,b` | Installer component ids for `--bootstrap` (default: recommended) |
| `--bootstrap-runtimes a,b` | Runtimes `--bootstrap` should configure (default: `opencode`) |
| `--dry-run` | Plan only; write nothing |
| `--json` | Emit a machine-readable `se.report/1` envelope |

Examples:

```bash
python3 SCRIPTS/se.py install --with context7,filesystem      # only these two
python3 SCRIPTS/se.py install --global                       # user config, not the project
python3 SCRIPTS/se.py install --no-register --project PROJECTS/MyApp
python3 SCRIPTS/se.py install --generate-adapter --project PROJECTS/MyApp
```

`filesystem` is a per-project server: its root is the `--project` directory (or
the current directory). A user-level entry would pin every project to the
directory where `install` happened and become stale if the clone moves or is
deleted, so `--global` omits it from the implicit selection and reports it as
`Omitted in --global: filesystem`. Request it explicitly with
`--with filesystem` when a single global root is really what you want; an
explicit selection is always honored. Project-scoped installs are unchanged.

A server whose external binary is missing (for example `context7` before its CLI is
available) is **skipped** with per-OS install guidance; a server that fails the
`initialize` handshake is also skipped with the probe output. A plain `se install` never
installs third-party tools itself (the handshake only lets `npx` fetch its own package into
its cache); `--bootstrap` delegates that work to the installer. The SE Python servers are launched through
`SCRIPTS/se_core/mcp/launch.mjs`, a portable Node launcher that resolves `python3` or
`python` at startup; `SE_PYTHON` can pin a specific interpreter. `se install` only
registers a server when its dependencies are present and, unless disabled, its runtime
probe passes.

### Configuration shape (OpenCode V2)

Registered servers land under `mcp.servers.<name>` in `opencode.json(c)`. A local server is:

```json
{
  "mcp": {
    "servers": {
      "filesystem": {
        "type": "local",
        "command": ["npx", "-y", "@modelcontextprotocol/server-filesystem",
                    "/path/to/project"],
        "disabled": false
      }
    }
  }
}
```

Server names live under `mcp.servers` (never directly under `mcp`); there is no `enabled`
field — a server is active unless `disabled` is `true`. Environment values support
`{env:NAME}` substitution, which is how `se install` passes secrets such as
`CONTEXT7_API_KEY` without embedding them literally.

**Portability rule.** Configuration committed to a repository is host-independent:
relative paths (`"."`, `SCRIPTS/...`) and `{env:NAME}` references, never absolute host
paths. Host-specific resolution (absolute paths, interpreter names, credentials) belongs
to the machine, not the repo; it lives in the runtime's global configuration or in
environment variables. The Python MCP entries therefore invoke the Node launcher instead
of naming a host-specific Python interpreter, so the tracked config keeps working on
Windows, WSL and Linux alike. `se doctor`'s self-containment check fails any absolute host path
that reaches an operational surface (`opencode.jsonc`, `SCRIPTS/`, `CORE/`, ...).

### Lifecycle

`se install` is the first step of a single lifecycle that also includes
`se sync`, `se update` and `se uninstall`. They share one ownership record at
`<target>/.se/lifecycle-state.json` and the same safety rules (plan-first,
byte-preserving edits, backups, rollback, foreign entries never touched). The full
reference is [`lifecycle.md`](lifecycle.md).

```bash
python3 SCRIPTS/se.py sync --dry-run                 # reconcile declared vs registered vs actual
python3 SCRIPTS/se.py update --dry-run               # apply declared changes (with rollback) — plan only
python3 SCRIPTS/se.py uninstall                      # plan: remove only SE-owned servers (mutates nothing)
python3 SCRIPTS/se.py uninstall --apply              # perform the removal, reversibly
```

`se uninstall` is a **simulation by default**; only `--apply` performs, and even then
it removes only the servers SE recorded in the lifecycle state, backing the config up
and moving each removed server into an audit trail.

---

## SE-CONSOLE (web console — ships with SE)

A **local-first, read-only web console** over SYSTEM-ENGINEERING. It answers what SE is,
what state it's in, what it's made of, what its projects are, and what needs attention.

### Run it

```bash
cd SE-CONSOLE
python scripts/dev_console.py start   # -> http://127.0.0.1:8777, in the background
python scripts/dev_console.py status
python scripts/dev_console.py stop    # clean shutdown
```

`python -m console.server` runs the same console directly, in the foreground, with no
idle timeout and no helper. The bind itself is the single-console guard: a second
instance on the same port is refused with an actionable message and exit code 2.
Use `--port 8778` (or `SE_CONSOLE_PORT`) to run another one deliberately.

- **Requirements:** Python + `jsonschema` (already used by `se doctor`); no Node, no build step
- **Read-only by design:** writes answered 405; no DB, no cache, no manifest of its own
- **Epistemic labels:** every value tagged `OBSERVED` (verbatim from `se`), `DERIVED` (computed), or `UNKNOWN` (never defaulted to green)
- **Env overrides:** `SE_ROOT` (defaults to repo root when vendored), `SE_CONSOLE_PORT` (default 8777), `SE_CONSOLE_IDLE_TIMEOUT` (launcher's idle-timeout default)
- **Docs:** `SE-CONSOLE/docs/README.md` · this guide

### Lifecycle with SE

The console ships inside the SYSTEM-ENGINEERING repository at `SE-CONSOLE/`. After cloning,
it's ready to run. No separate install step. `se doctor` and `se validate` cover its
dependencies (Python + `jsonschema`).

The helper is a local convenience for the operator, not a service: no Docker, no systemd,
no NSSM, no boot entry, and it writes only under `SE-CONSOLE/.runtime/` (gitignored).

`start` and `restart` arm an **idle timeout** of 15 minutes (`--idle-timeout SECONDS`;
`0` disables it). Once a client has connected, the console stops itself after that long
with nothing asking it for anything, so closing the browser is by itself enough to bring
it down. `status` reports `idle_timeout=15 min`, `off`, or `unknown` (a console not started
by the helper). The timer stays disarmed until the first client connects, so a console
nobody opens never stops on its own.

Installing SE with `se-installer install --shortcuts` (or the checkbox in
`se-installer tui`) creates **one** desktop shortcut that starts the console. No Stop
shortcut is created: the console stops itself (DESIGN-5C D3). The repository's
`SE-CONSOLE/scripts/` does include `Stop SE Console.cmd`/`.command` for manual use.

---

## 9. Instalador Web Interactivo (nuevo)

Una **interfaz visual completa** para instalar, desinstalar y gestionar componentes SE desde el navegador.

### Arranque rápido

```bash
# Opción 1: Script unificado (recomendado - detecta puerto libre, abre navegador)
# Windows (PowerShell): parámetros con guion simple (-Dev, -Port, -NoBrowser)
.\SE-INSTALLER\install-web.ps1 -Dev
# Linux / macOS
bash SE-INSTALLER/install-web.sh

# Opción 2: Comando directo (requiere el paquete web, no el CLI se-installer)
pip install -e SCRIPTS/se_installer_web
se-installer-web --port 8765 --reload

# Opción 3: Directo con uvicorn (sin instalar paquete)
python -m uvicorn se_installer_web.main:app --host 127.0.0.1 --port 8765 --reload
```

El script detecta un puerto libre en el rango 8765–8784 y abre el navegador
automáticamente; el puerto queda libre cuando termina el proceso (Ctrl+C). La
sonda hace `bind` en el host pedido y, si pierde la carrera, el backend reintenta
en el siguiente puerto (`--port 0` para auto). La interfaz web **no** aprovisiona
Python, crea venv ni registra MCPs: para eso usa `bootstrap.ps1`/`install.sh` o
`se install --bootstrap`. En Debian/Ubuntu con PEP 668, instala el paquete web en un venv.

### Abre en tu navegador

**http://127.0.0.1:8765** (o el puerto que se asigne)

### Pestañas disponibles

| Pestaña | Funcionalidad |
|---|---|
| **📦 Instalar** | Lista de 13 componentes con checkboxes. Selección de runtimes (OpenCode, Codex, Claude Code). Opciones: Dry-run, Force reinstall, Skip verification, Crear acceso directo. Botón "Instalar Seleccionados" con barra de progreso. |
| **🗑️ Desinstalar** | Limpieza completa de artefactos SE en OpenCode. Checkboxes: `--all` (todo SE), `--include-untracked-se-mcps` (se-memory-server, se-skill-server), `--remove-opencode-dir` (capa generada), `--purge-adapter`, `--keep-opencode-jsonc`, `--force`, `--apply`. Botones "Ver Plan (Dry-Run)" y "Aplicar Desinstalación". |
| **⚙️ Adaptador** | Generar/eliminar adaptador OpenCode (`.opencode/` con agentes, comandos, skills). |
| **📋 Log** | Streaming en tiempo real vía WebSocket. Muestra progreso de instalación/desinstalación, errores, completado. |

### API REST (para integraciones)

| Endpoint | Descripción |
|---|---|
| `GET /api/components` | Lista componentes con estado |
| `GET /api/status` | Resumen de instalación |
| `POST /api/install` | Iniciar instalación (async + WebSocket progress) |
| `POST /api/uninstall` | Desinstalar (stream output) |
| `POST /api/adapter/generate` | Generar adaptador OpenCode |
| `POST /api/adapter/remove` | Eliminar `.opencode/` |
| `WS /ws` | WebSocket para logs en tiempo real |

### Comandos CLI equivalentes

```bash
# Instalar componentes seleccionados
se-installer-web --port 8765
# En la UI: selecciona componentes → clic "Instalar Seleccionados"

# Desinstalar todo (dry-run): marca las opciones en la pestaña Desinstalar
se-installer-web --port 8765
# Equivalente por CLI:
python SCRIPTS/se.py uninstall --all --dry-run

# Desinstalar todo (aplicar): botón "Aplicar Desinstalación" en la UI
# Equivalente por CLI:
python SCRIPTS/se.py uninstall --all --apply

# Generar adaptador
se-installer-web --port 8765
# En la UI: pestaña Adaptador → "Generar Adaptador"
```

### Requisitos

- Python 3.10+
- `pip install -e SCRIPTS/se_installer_web` (instala el comando `se-installer-web`;
  `pip install -e SE-INSTALLER` instala `se-installer`, no el backend web)
- O ejecuta directo: `python -m uvicorn se_installer_web.main:app --host 127.0.0.1 --port 8765 --reload`
- `se-installer-web` solo acepta `--host`, `--port` y `--reload`; `--dev`, `--all` y
  `--apply` se ignoran. Las opciones de desinstalación se eligen en la UI.

### Desarrollo

```bash
# Con auto-reload
se-installer-web --port 8765 --reload
# O
python -m uvicorn se_installer_web.main:app --reload
```

El frontend está en `SCRIPTS/se_installer_web/static/index.html` (vanilla JS/HTML/CSS, sin build step).

### Memory (built-in)

SE's persistent memory is **internal**: no third-party tool and no MCP server is
required. Storage is JSON under `<root>/.se/memory/` with a derived, rebuildable
SQLite/FTS5 index (`se memory index --rebuild`), and semantic search is an optional
reranker over those results (`se memory index --embeddings <vec>` or
`SE_MEMORY_EMBEDDINGS`) that never touches the network.

```bash
python3 SCRIPTS/se.py memory add --type decision --title "..." --body "..."
python3 SCRIPTS/se.py memory search "topic keywords"
python3 SCRIPTS/se.py intelligence --memory "topic"   # read-only context injection
```

The variables to set for the registered servers (`SE_ROOT`, `SE_PROJECT_ROOT`,
`CONTEXT7_API_KEY`, ...) are listed under **Environment variables**
below; `se install` prints the same list in its summary.

> **Recommended wording for users:** *"For additional capabilities you may install these
> third-party MCPs. None is a dependency of SE."*

---

## 8. Optional: CodeGraph

CodeGraph is an **optional accelerator**, not a dependency.

```bash
gentle-ai codegraph init --cwd <project-root>      # or: codegraph init <project-root>
```

Notes:
- On WSL with a project on a Windows drive, CodeGraph uses `.codegraph-wsl/` by
  design; the canon tolerates it (`doctor` ignores it, `.gitignore` excludes it).
- SE works with or without an index.

---

## 9. Quickstart

```bash
# create a managed project
python3 SCRIPTS/se.py init --dir PROJECTS/MyApp --name "MyApp" --owner "me" --domains software

# aggregate status
python3 SCRIPTS/se.py status --project PROJECTS/MyApp

# discover skills that match the project's capabilities
python3 SCRIPTS/se.py skill discover --project PROJECTS/MyApp --capability verification

# read-only integration: discovery + memory + orchestration plan + gates
python3 SCRIPTS/se.py intelligence --project PROJECTS/MyApp
```

---

## Environment variables

| Variable | Purpose |
|---|---|
| `SE_ROOT` | Canon repository root (referenced by generated MCP configs) |
| `SE_PROJECT_ROOT` | Project root being adapted (referenced by generated MCP configs) |
| `CONTEXT7_API_KEY`, ... | Optional third-party MCP settings (API keys) |

---

## Updating

Two layers can drift from the current SE version, and they are updated separately.

The **managed project's SE layer** (adapter, `AGENTS.md`, version floor) is
reconciled with:

```bash
python3 SCRIPTS/se.py init PROJECTS/MyApp    # reconciles version + regenerates the adapter
```

The **runtime MCP registrations** are reconciled with the declared templates by the
lifecycle commands:

```bash
python3 SCRIPTS/se.py sync --project PROJECTS/MyApp --dry-run   # report missing / drifted servers
python3 SCRIPTS/se.py update --project PROJECTS/MyApp           # apply declared changes, with rollback
```

`se sync` registers missing servers and re-registers SE-owned drift while never
touching foreign entries; `se update` diffs the declared templates against the
registered state and applies changes, restoring a backup and reporting BLOCKED if
anything fails. See [`lifecycle.md`](lifecycle.md) for the full reference.

---

## Adopting an existing / independent project

A directory that already contains its own artifacts (`.opencode`, `AGENTS.md`,
`opencode.json`, SDD) and has no `PROJECT.json` is classified **EXTERNAL/INDEPENDENT**.
`se init` **refuses** it by design; bring it under the SE lifecycle with `se adopt`
instead:

```bash
python3 SCRIPTS/se.py adopt PROJECTS/LegacyApp --owner "me" \
  --scale large --risk high --criticality high
```

Adoption is **additive**: it writes `PROJECT.json` (recording `metadata.adoption` and a
`profiles.work` starting at `brownfield`) plus the empty workspace directories, and
leaves every file the project already had byte-for-byte untouched. Installing a runtime
adapter stays a separate, explicit step (`se adapter ...`). Use `--dry-run` to plan
without writing.

---

## What SE does NOT require

- `gentle-ai`
- a specific runtime, harness, adapter, model, or provider
- a specific machine or filesystem layout
