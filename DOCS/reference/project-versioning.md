# Project Versioning

Managed projects carry their own semantic version in `PROJECT.json.version`
(`^\d+\.\d+\.\d+$`), separate from the Master System `VERSION` and
`master_system_version`. The Master System version is governed by
`SCRIPTS/release_master.py` and [`versioning-strategy.md`](versioning-strategy.md);
this document covers the version of each governed project.

## Scheme

- **SemVer 2.0.0** (`MAJOR.MINOR.PATCH`) is the only accepted scheme. The project
  schema pins `version` to `X.Y.Z`; CalVer, pre-release suffixes or build metadata
  would need an ADR and a schema change, not an ad-hoc edit.
- New projects start at `0.1.0` (`se init <project>`).
- `PROJECT.json.master_system_version` is a separate compatibility floor and is
  never bumped by project closures.
- While a project is `0.x`, an incompatible change may be released as a `minor`
  bump (SemVer 2.0.0); declaring `1.0.0` is an explicit decision recorded in the
  closure summary.

## Choosing the bump

| Change | Bump | Default CHANGELOG section |
|--------|------|---------------------------|
| Backward-compatible bug fix | `patch` | `Fixed` |
| Backward-compatible new capability | `minor` | `Added` |
| Breaking change (`>= 1.0.0`) or explicit `1.0.0` | `major` | `Changed` |
| Security fix | `patch` (or the matching size) | `Security` |
| Docs/chore with no behavior change | `none` | — |

`--section` overrides the default section (`added`, `changed`, `deprecated`,
`removed`, `fixed`, `security`). When in doubt, prefer `patch` and record the
reason in `--summary`; never inflate the version.

## Closed loop: `se close`

`se close` is the deterministic support command that closes the cycle in one
idempotent call:

```bash
python SCRIPTS/se.py close --project PROJECTS/<project> \
  --task TASK-0001 --bump minor --summary "Add export endpoint." \
  --next "Write acceptance evidence." --by agent:opencode --json
```

What it does:

1. bumps `PROJECT.json.version` with the selected kind (default: `patch` when a
   supplied `TASK`/`RUN` actually changes, `none` on a no-op re-close);
2. creates or updates `CHANGELOG.md` in the project root (Keep a Changelog 1.1.0
   header, `## [Unreleased]`, dated `## [X.Y.Z] - YYYY-MM-DD`, newest first) and
   is idempotent for an entry that already exists;
3. marks the `TASK` `DONE` and/or closes the `RUN` (`--state
   COMPLETED|FAILED|BLOCKED|CANCELLED`) when ids are supplied;
4. runs the read-only `se reconcile` drift audit and reports it in the envelope;
5. persists one topic-keyed `session` memory and confirms it is queryable.

Validation errors (missing TASK/RUN, invalid state, non-SemVer version) fail
before writing anything; `--dry-run` plans the same result without mutating the
project; `--json` emits an ASCII-safe `se.close/1` envelope. It never touches the
Master System `VERSION`, never bypasses gates and never advances lifecycle or
workflow state beyond the explicit `TASK`/`RUN` closure.

## CI guard: version vs CHANGELOG

`INTEGRATIONS/ci/scripts/se_ci_changelog.py` (adapter step `changelog`) guards
the pair on every pull request:

- compares `PROJECT.json.version` between `--base` and the working tree;
- if the version changed, requires it to increase and requires `CHANGELOG.md` to
  have one `## [<new version>]` entry with at least one change bullet;
- if the version did not change, rejects newly added release headings whose
  version is not the manifest version (`## [Unreleased]` is allowed);
- skips a project introduced in the diff (absent at `--base`).

It exits `1` on mismatch, `3` when it cannot check (git, base ref, manifest) and
`0` on PASS, using the `se-ci.report/1` envelope. It never decides the bump kind
or mutates the project. The reference workflow
(`INTEGRATIONS/ci/workflows/se-governance.yml`, reusable
`.github/workflows/se-governance.yml`) runs it after `se validate` and includes
it in the aggregate verdict with
`--expect version,validate,changelog,gate,doctor`. Setup steps:
[`INTEGRATIONS/ci/workflows/README.md`](../../INTEGRATIONS/ci/workflows/README.md).

## Releases, tags and archives

- `se release --project <dir> --version <X.Y.Z> --scope "..." --approve --by <actor>`
  creates the governed `REL-*` release record (gate G7). Use the project version
  that `se close` produced; do not invent a different one.
- `se archive` names bundles `<project_id>-<version>-<date>.tar.gz` from the
  manifest version.
- Git tags (`vX.Y.Z`) are created only by the project's authorized release
  process after the governed release; `se close` never tags or pushes.
- `se status` and `se archive` read the manifest version; `se validate --project`
  rejects a malformed version.

## Evidence

- `se.close/1` envelope: `version.before/after/kind`, `changelog`, `flows`,
  `documentation.reconcile`, `memory.confirmed`, `errors`.
- `PROJECT.json` and `CHANGELOG.md` diffs, plus `se validate --project` and
  `se reconcile --project` output.
- Procedure: the `project-versioning` skill (`SK-0012`,
  [`SKILLS/project-versioning/SKILL.md`](../../SKILLS/project-versioning/SKILL.md)).
