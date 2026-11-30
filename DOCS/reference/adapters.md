# Runtime adapters

SE keeps runtime specifics out of `CORE/` and `SCHEMAS/`. An adapter renders the
canonical contracts — `AGENTS/*/agent.json`, `COMMANDS/commands.json`,
`SKILLS/*/SKILL.md` and `TEMPLATES/mcp/*` — into the files a runtime discovers.
Generation is deterministic (fixed order, LF, no timestamps), idempotent, and
never edits the canonical sources. MCP entries are rendered **portable**: no
absolute host paths.

| Runtime | Command | Output | Status |
|---|---|---|---|
| **OpenCode** | `se adapter opencode` | `.opencode/agents/`, `commands/`, `skills/`, `mcp/`, `AGENTS.md`, `adapter-manifest.json` | IMPLEMENTED (audited by `se doctor`) |
| **Claude Code** | `se adapter claude-code` | `.claude/agents/`, `.claude/commands/`, `.claude/skills/`, `.mcp.json`, `CLAUDE.md` | IMPLEMENTED |
| **Codex** | `se adapter codex` | `.codex/config.toml`, `.codex/agents/<role>.toml`, `.codex/prompts/`, `AGENTS.md` | IMPLEMENTED (config is a fragment: see below) |
| **DeepSeek Harness** | `se adapter deepseek` | `AGENTS.local.md`, `.dsh/se.patch.yml`, `.dsh/skills/<id>/SKILL.md` | IMPLEMENTED (patch overlay: see below) |
| **Pi** | `se adapter pi` | `settings.json`, `.pi/mcp.json`, `.pi/skills/<id>/SKILL.md` | IMPLEMENTED (roles come from `AGENTS.md`) |
| **Hermes** | `se adapter hermes` | `settings.json`, `AGENTS.md`, `.hermes/mcp.json`, `.hermes/skills/<id>/SKILL.md` | IMPLEMENTED |
| all | `se adapter all` | claude-code + codex + deepseek + pi at one output root | IMPLEMENTED (Hermes is not included; run `se adapter hermes` explicitly) |

`--dry-run` applies to every adapter. `--output <dir>` defaults to the repository
root for all of them **except OpenCode**, which defaults to `<repo>/.opencode`.
`se adapter all` writes the shared `AGENTS.md` (from Codex) and `settings.json`
(from Pi); Hermes is excluded precisely because it would overwrite both.

## Global (user-level) install — T32

`se adapter <harness> --global` makes the coordinator and its layer available in
every project. The same generators run in a staging directory and only the files
the harness actually discovers at user level are copied, so no project config
ends up in your home directory. `--global` and `--output` are mutually
exclusive; `--dry-run` shows the plan without writing.

| Harness | Destination | Copied | Not copied |
|---|---|---|---|
| OpenCode | `$XDG_CONFIG_HOME/opencode` or `~/.config/opencode` | `agents/`, `commands/`, `skills/`, `AGENTS.md` | `opencode.jsonc` |
| Claude Code | `~/` (files land under `~/.claude/`) | `.claude/agents`, `.claude/commands`, `.claude/skills`, `CLAUDE.md` → `~/.claude/CLAUDE.md` | `.mcp.json` (project-scoped) |
| DeepSeek Harness | `$DSH_HOME` or `~/.dsh` | `skills/`, `AGENTS.md`, `se.patch.yml` | project `AGENTS.local.md` name |

DeepSeek Harness does not scan an agent or preset directory: its presets are
Cordis patch entries. The global install therefore merges the generated
`se.patch.yml` into the managed block of every existing
`$DSH_HOME/profiles/<profile>/cordis.patch.yml`, which makes the SE roles
(including `shema-ai-coordinador`) available in the Desktop profile after a
restart. The block is marker-delimited and re-running is idempotent. A profile
whose patch is not a YAML list is left untouched; apply `~/.dsh/se.patch.yml`
manually with `dsh --patch` in that case.

`se adapter all --global` covers the three harnesses above and reports codex, pi
and hermes as **skipped**: their user-level agent discovery is not documented,
so they are refused instead of guessed. Use `se adapter <harness> --output <dir>`
for those. User-level MCP registration is a separate step: `se install --global`.

## Mapping

| Canonical | OpenCode | Claude Code | Codex |
|---|---|---|---|
| agent (`AGENTS/*/agent.json`) | `.opencode/agents/<role>.md` (`mode`) | `.claude/agents/<role>.md` (`name`, `description`) | `[agents.<role>]` + `.codex/agents/<role>.toml` (`developer_instructions`) |
| command (`COMMANDS/commands.json`) | `.opencode/commands/<name>.md` | `.claude/commands/<name>.md` | `.codex/prompts/<name>.md` |
| skill (`SKILLS/*/SKILL.md`) | `.opencode/skills/<id>/SKILL.md` | `.claude/skills/<id>/SKILL.md` (byte-identical) | — |
| MCP (`TEMPLATES/mcp/*`) | `opencode.jsonc` → `mcp.servers` | `.mcp.json` → `mcpServers` | `[mcp_servers.<id>]` in `.codex/config.toml` |
| instructions | `AGENTS.md` | `CLAUDE.md` | `AGENTS.md` |

DeepSeek Harness:

| Canonical | DeepSeek Harness |
|---|---|
| agent | one `@deepseek-ai/dsh-agent-preset` row in `.dsh/se.patch.yml`; the role contract is the preset's `persona` prefix |
| command | listed in `AGENTS.local.md`; invoked through the `se` CLI |
| skill | `.dsh/skills/<id>/SKILL.md` (frontmatter first, provenance after it) |
| MCP | listed in `AGENTS.local.md`; mounted by hand on the profile's `mcp-manager` row (`config.servers`) |
| instructions | `AGENTS.local.md` |

Pi and Hermes render settings plus an MCP file and the skill surface; neither
writes per-role agent files. Pi reads roles from `AGENTS.md` (generated by the
Codex adapter), Hermes reads them from its own `AGENTS.md`.

Runtime differences that the adapter must respect:

- **Claude Code** registers MCP servers in `.mcp.json` with `command`/`args`/`env`
  and expands `${VAR}` in the file; agents and commands are Markdown with YAML
  frontmatter.
- **Codex** reads configuration from `~/.codex/config.toml`, so the generated
  `.codex/config.toml` is a **fragment** to merge (or pass with `--config`); agent
  roles are declared under `[agents.<role>]` and point at a per-role TOML with
  `developer_instructions`. Codex has no skill loader, so skills are not adapted.
- **DeepSeek Harness** reads agent presets only from Cordis patch lists, never
  from a scanned directory. The adapter therefore emits a **patch overlay**
  applied with `dsh --patch .dsh/se.patch.yml`. A preset replaces the complete
  child plugin list, so the generated presets carry the persona, the project
  instructions and the skill surface; tool rows belong to the deployment. DSH
  0.2.2-rc.3 has no per-preset model field: the adapter records each role's model
  and writes a deployment default only when every role resolves to the same
  `provider/model`.

## Selection

Per project, not per repository: generate the runtime your environment uses.
`se adapter all` is for a polyglot checkout where more than one runtime reads the
same project. Regenerate after any contract change; the outputs are generated
artifacts, never edited by hand.

## See also

- `INTEGRATIONS/opencode/README.md`, `INTEGRATIONS/claude-code/README.md`,
  `INTEGRATIONS/codex/README.md`, `INTEGRATIONS/deepseek/README.md`,
  `INTEGRATIONS/pi/README.md`, `INTEGRATIONS/hermes/README.md` — per-runtime notes.
- `INTEGRATIONS/ci/README.md` — a different plane: a CI adapter that runs SE
  governance (pinned release, `se validate`, declared gates) inside any provider.
  SE decides; the provider enforces.
- `DOCS/reference/deepseek-harness-install.es.md` — guía paso a paso en español.
- `DOCS/reference/work-modes.md` — when to run which mode.
