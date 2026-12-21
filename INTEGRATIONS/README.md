# INTEGRATIONS

Tool adapters live here. CORE and SCHEMAS must remain free of tool-specific concepts
(ADR-0004).

An adapter translates between a tool and the tool-independent contracts:

- **commands** (`COMMANDS/commands.json`) — expose or invoke `init`, `explore`, `plan`,
  `implement`, `verify`, `review`, `release`, `doctor`;
- **artifacts** (`SCHEMAS/`) — read/write artifacts using the schemas;
- **gates** (`CORE/gates/gates.json`) — evaluate gate conditions.

Available adapters:

| Adapter | Status |
|---------|--------|
| [opencode](opencode/README.md) | Implemented (`se adapter opencode` + `se init <project>`, docs: `DOCS/reference/opencode-adapter.md`, `DOCS/reference/project-bootstrap.md`) |
| [claude-code](claude-code/README.md) | Implemented (`se adapter claude-code`) |
| [codex](codex/README.md) | Implemented (`se adapter codex`) |
| [deepseek](deepseek/README.md) | Implemented (`se adapter deepseek`) |
| [pi](pi/README.md) | Implemented (`se adapter pi`) |
| [hermes](hermes/README.md) | Implemented (`se adapter hermes`) |
| [antigravity](antigravity/README.md) | Implemented (`se adapter antigravity`, 7th runtime target; global install under `$ANTIGRAVITY_CONFIG_HOME` or `~/.gemini/config`) |
| [ci](ci/README.md) | Implemented (neutral scripts + GitHub Actions reference workflow and reusable workflow; `se validate`/`se gate` adapted, version/CHANGELOG guard, manual conditions reported, never attested) |
| reference CLI (`SCRIPTS/se.py`) | Implemented |

Adding an adapter must not require changes to CORE or SCHEMAS. If it does, that is a design
smell and should be recorded as an ADR.

## Adding a runtime adapter

A runtime target is only complete when every surface that enumerates it is
updated in the same PR:

1. Implement `se adapter <name>` and, when the runtime has a user-level
   directory, add it to `global_adapters.SUPPORTED` (`se adapter all --global`
   covers that tuple).
2. Create `INTEGRATIONS/<name>/README.md` (output, mapping, constraints, status).
3. Add the row to `DOCS/reference/adapters.md` (runtime table, global table,
   mapping/runtime notes, See also) and the row in the table above.
4. Update the runtime count in `README.md` and any document that states it;
   rebase `DOCS/reference` coverage if a reference doc changed.
5. Run `TESTS/test_adapter_docs_completeness.py`: it reads
   `global_adapters.SUPPORTED` and fails when a supported target is missing its
   README, its row in `DOCS/reference/adapters.md` or its link in this file.

This guard exists because Antigravity shipped as the 7th runtime target in code
and tests without its `INTEGRATIONS/antigravity/README.md` or its rows in the
reference docs. The same rule applies to every new enumerated item (CI step,
command, skill): register it in every surface and add a completeness test that
reads the source of truth instead of relying on review.
