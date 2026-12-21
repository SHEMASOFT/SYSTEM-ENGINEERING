# Antigravity Adapter

Implemented as the 7th official runtime target (`se adapter antigravity`).
Renders the canonical contracts into the workspace customization layout
Antigravity discovers. Antigravity is the Google-side runtime target; its
user-level configuration lives under `~/.gemini/config` (there is no separate
Gemini CLI adapter).

## Output

```
.agents/rules/<agent>.md              # agent rules (trigger: model_decision)
.agents/skills/se-<command>/SKILL.md  # per-command wrappers
.agents/skills/<id>/SKILL.md          # canonical SE skill surface (byte-identical)
mcp_config.json                       # mcpServers: command/args/env, portable
```

## Mapping

| Master System | Antigravity |
|---------------|-------------|
| agents (`AGENTS/*/agent.json`) | `.agents/rules/<agent>.md` (YAML frontmatter: `name`, `role`, `trigger: model_decision`, `description`, `permissions`) |
| commands (`COMMANDS/commands.json`) | `.agents/skills/se-<command>/SKILL.md` |
| skills (`SKILLS/*/SKILL.md`) | `.agents/skills/<id>/SKILL.md` (copied verbatim) |
| MCP (`TEMPLATES/mcp/*`) | `mcp_config.json` → `mcpServers` (portable: relative args, `${VAR}` placeholders) |

## Global install

`se adapter antigravity --global` copies the generated `rules/` and `skills/`
into `$ANTIGRAVITY_CONFIG_HOME` (default `~/.gemini/config`). `mcp_config.json`
is not copied: it stays project-scoped. `se adapter all --global` covers this
target too (it iterates `global_adapters.SUPPORTED`). `se setup` detects an
Antigravity workspace by its `.agents/` directory.

## Constraints

- No absolute host paths: MCP entries are project-relative and secrets stay as
  `${VAR}` placeholders; no OpenCode `{env:...}` leaks.
- Generated output only; regenerate with `se adapter antigravity` after any
  contract change.
- No Antigravity specific concept enters `CORE/` or `SCHEMAS/`.

## Status

IMPLEMENTED - see `DOCS/reference/adapters.md`. Multi-runtime IR parity is
audited by `se doctor` (7 targets); tests live in
`TESTS/test_phase4_antigravity_adapter.py`.
