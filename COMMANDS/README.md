# COMMANDS

The conceptual command interface. Machine-readable source: [`commands.json`](commands.json).

| Command | Gate | Primary agent | Purpose |
|---------|------|---------------|---------|
| `init` | G0 | coordinator | Create/repair a workspace; seeds `.gitignore` + `discovery.json` without overwriting |
| `explore` | G1 | explorer | Produce a discovery report |
| `new` | — | coordinator | Create a record from its template |
| `update` | — | coordinator | Controlled mutation of an existing record |
| `transition` | varies | coordinator | Advance the lifecycle through gates |
| `plan` | G3 | planner | Check coverage / scaffold tasks |
| `implement` | G4 | implementer | Report actionable tasks |
| `verify` | G5 | tester | Report verification readiness |
| `review` | G6 | reviewer | Static review + coverage (link mismatches are informational) |
| `release` | G7 | devops | Create/approve a release |
| `doctor` | — | coordinator | Validate the Master System |
| `validate` | — | coordinator | Validate schemas/agents/domains/project |
| `gate` | — | coordinator | Evaluate a single gate |
| `capabilities` | — | coordinator | Inspect the capability registry; validate declared policies and resolve a capability plan |
| `context` | — | coordinator | Reconstruct the minimum relevant context (AUTO-02, read-only, on demand) |
| `health` | — | coordinator | Aggregate read-only checks into one deterministic health envelope |
| `auto` | — | coordinator | Decide the next AUTO pipeline step from health (read-only, auditable) |
| `intent` | — | coordinator | Validate and normalize a structured intent into a `se.intent/1` envelope |
| `handoff` | — | coordinator | Create or load a handoff artifact (state, context snapshot, blockers, next actions) |
| `archive` | — | coordinator | Create a tamper-evident `.tar.gz` with SHA-256 hashes and an embedded manifest |
| `restore` | — | coordinator | Restore a project from a verified archive and re-validate it |
| `shema-ai` | — | coordinator | SHEMA-AI Unified Interface: Model config, Install, Sync, Uninstall, Doctor |
| `execute` | G3 | implementer | Execute actionable tasks, fail-closed, with receipts and evidence |
| `observe` | — | implementer | Read-only view of execution progress, evidence, artifacts and receipts |
| `orchestrate` | varies | coordinator | Create/execute/list workflows with topological order and gate enforcement |
| `upgrade` | — | devops | Upgrade the installed system to a published tag (ff-only, snapshot, migrations, rollback, recover) |
| `trace` | — | coordinator | Trace the dependency graph of a record, forward or reverse (read-only) |

Conventions:

- `--project <dir>` targets a managed project workspace.
- Exit codes: `0` success, `1` validation/gate failure, `2` usage error.
- Commands never bypass gates; manual conditions are reported, never auto-passed.
- Read-only inspection commands (`doctor`, `validate`, `review`, `gate`, `capabilities`,
  `context`) accept `--json` to emit a stable, machine-readable `se.report/1` envelope
  (ADR-0022). The default human-readable output is unchanged; JSON is emitted only when
  explicitly requested. `context` reconstructs minimum context (`--scope
  identity|work|authority|trace|deep`, optional `--focus <ID>`); the B1 commands remain a
  serialization surface and perform no reconstruction.
- Outside the contract, the CLI also exposes support subcommands: `install`, `sync`,
  `uninstall` and `adapter` manage the tool itself and its generated artifacts, while
  `adopt`, `affected`, `audit`, `ceremony`, `close`, `collab`, `coverage`, `eval`, `graph`, `har`, `intelligence`, `memory`, `reconcile`, `repo`, `resume`, `run`, `setup`,
  `skill`, `subagent` and `status` are documented support. `TESTS/test_cli_contract_boundary.py` pins that
  boundary: adding a subcommand means choosing between the contract (a governed change:
  ADR + `VERSION` bump, per ADR-0020) and this support list.
- `audit ids` is read-only support for reproducible AEO identifier audits: it scans a Markdown root (`--project`), optionally against a git ref (`--ref`/`--compare-ref`), and can emit a Markdown report (`--report`) or a `se.report/1` envelope (`--json`). It never mutates existing project artifacts: without `--report` it writes nothing, and `--report` only writes to the explicit path you pass. It is not a governed contract command.
- `reconcile` is read-only support: it deterministically audits five documental/governance drift classes (`R1`..`R5`) without mutating files, emits a `se.reconcile/1` envelope with `--json` (ASCII-safe), and exits `0` on PASS (`WARN` only with `--strict` exits `1`) or `1` on FAIL.
- `repo` is read-only support for the pre-task check: it refreshes remote refs (`git fetch --prune`, skip with `--no-fetch`), reports the current branch, working tree, ahead/behind, local branches (merged/gone), remote branches not merged into `origin/main`, and open GitHub pull requests with their URLs (skip with `--no-github`; token via `git credential fill`, never printed). It flags the PR that belongs to the current branch and guides whether to add commits to the current branch instead of opening another PR. It emits `se.repo/1` with `--json` (ASCII-safe) and exits `0` on success or `3` when git/repository state cannot be read; it never creates branches, pushes or opens PRs.
- `affected` is read-only support for the inner development loop: it maps the changed files (committed since `--base`, default `origin/main` then `main` then `HEAD`, plus staged, unstaged and untracked files) to the tests that reference them, using explicit rules (changed test file, integration suite, shared test helper, core CLI/contract plumbing) and text references (module tokens, file paths/names, directory tokens). It emits `se.affected/1` with `--json` (ASCII-safe), prints the exact `unittest` command(s) for the selected tests, recommends the full suite (`python TESTS/run_tests.py`) when the change touches shared helpers or core plumbing, and exits `0` on success or `3` when git/repository state cannot be read. Selection is conservative but partial by design: run the full suite before opening or updating a pull request.
- `close` is deterministic closure support: in one idempotent call it bumps the project manifest `version` (`--bump patch|minor|major|none`, default `patch` when a supplied `TASK`/`RUN` changes and `none` on a no-op re-close; `--no-bump` is an alias for `--bump none`), appends the release entry to the project `CHANGELOG.md` (Keep a Changelog, `--section added|changed|deprecated|removed|fixed|security`), optionally closes a `RUN` (`--run --state`) and/or marks a `TASK` `DONE` (`--task`), runs the read-only `se.reconcile/1` drift audit, and persists one topic-keyed `session` memory confirmed by query. It never bumps the Master System `VERSION`. It emits a `se.close/1` envelope with `--json` (ASCII-safe), supports `--dry-run` (writes nothing), and exits `0` on PASS or `1` on FAIL. It never bypasses gates; lifecycle transitions and workflow advancement stay explicit (`se transition`, `se orchestrate`).

### Support command exit codes: `se subagent`

`subagent` is a documented support command, not a contract command, so its exit codes are
command-specific and do not extend the global conventions above:

| Exit code | Meaning |
|-----------|---------|
| 0 | `COMPLETED`: a real provider execution completed. |
| 1 | Failure, refusal, or execution error. |
| 2 | `argparse` usage error. |
| 3 | `SIMULATED`: `--simulate` ran the deterministic `DummyProvider`; no model was called. |

Code `3` is not a global exit code: other commands may use `3` for an operational error. Do
not infer this mapping for any command other than `se subagent`.

## Lifecycle control

`transition` is a **gate controller**, not a state setter. It only accepts a target state
that has a declared transition from the current state, evaluates the transition's gates, and
refuses to advance on `FAIL`/`WARN`. `MANUAL` conditions require an explicit human
`--attest "<reason>"`, which is recorded in `metadata.transitions`. There is no flag to skip
gates.

## Record creation

`new <record>` generates the next ID, applies the template, sets `project_id`, validates the
result against the schema, and refuses to overwrite an existing file. Artifacts require
`--produced-by`; acceptances require `--scope`, `--decided-by` and `--evidence`; a
`REQUIREMENT` requires `--acceptance-criteria`.

## Record mutation

`update <record> <record-id> --project <dir> [--set FIELD=VALUE]... [--add FIELD=VALUE]...
[--remove FIELD=VALUE]... [--by <human>]` applies a controlled mutation:

- identity fields (`id`/`*_id`, `project_id`, `schema_version`, `created_at`/`collected_at`)
  are **immutable**;
- unknown fields are rejected;
- controlled fields (requirement `status`/`type`, objective `status`/`epistemic_status`,
  acceptance `result`/`decided_by`/`authority`, release `status`/`approval`) require `--by`;
- the complete resulting record is validated against its schema and its references must
  resolve before writing;
- writes are atomic and the original is preserved on any failure;
- each success appends an entry to `<project>/mutation-log.jsonl`.

`metadata` and arrays of objects (e.g. `options_considered`) cannot be edited via the CLI;
edit the file and run `validate`.

The reference implementation is `SCRIPTS/se.py`. The command model is intentionally
tool-independent: the same commands can later be exposed through a CLI, OpenCode, other
agents or automation via `INTEGRATIONS/`.
