# Versioning

The Master System follows semantic versioning. Current version: **0.17.0**
(see [`VERSION`](../../VERSION); status: FOUNDATION / DEVELOPMENT).

While the version is `0.x`:

- the API, schemas and models may change between minor versions;
- `schema_version` in artifacts guards data compatibility independently of the system
  version;
- breaking changes require an ADR and updated tests.

`master_system_version` is recorded in every project manifest so a project can state which
system version it conforms to. MASTER-003 introduced new required gate conditions and new
records (OBJECTIVE, ARTIFACT, ACCEPTANCE), so the version was bumped to `0.2.0` and the
managed pilot project was migrated (see the MASTER-003 validation record).

v1.0 is **not** claimed. Reaching v1.0 requires real-world validation of the system on
actual projects.

## Compatibility rules

- Adding an optional field or a new domain pack is a minor change.
- Adding a required field, changing an enum value, or changing a gate condition is a
  breaking change (major while `>=1.0`, minor while `0.x`).
- Schema changes must update `SCHEMAS/`, templates, tests and docs together.

## Release & documentation synchronization rule

Every version bump MUST be executed through `SCRIPTS/release_master.py --bump <patch|minor> --reason "..."` (never by hand-editing `VERSION` alone). The release tool enforces and automates synchronization across all active version surfaces:

1. **Canonical manifests & versions:** `VERSION`, `SYSTEM.json`, `MASTER SYSTEM/VERSION`, `MASTER SYSTEM/MANIFEST.json`, and `MASTER SYSTEM/CHANGELOG.md` (with structured `Added` / `Changed` / `Fixed` / `Security` sections reviewed before merge).
2. **Live documentation & UI badges:** `README.md` (header and body), `DOCS/reference/versioning.md`, `SCRIPTS/se_installer_web/static/index.html`, `DOCS/visualization/README.md`, `DOCS/visualization/index.html`, and `DOCS/visuals/hero/scene*.html`.
3. **Managed workspaces:** every `MANAGED` `PROJECT.json` under `PROJECTS/*` and `DOCS/initiatives/*` (`master_system_version`).
4. **Generated artifacts & provenance:** `.opencode/adapter-manifest.json` regeneration and `DOCS/coverage-baseline.json` + `DOCS/coverage-baseline.log.jsonl` rebase.
5. **Enforcement:** `python3 SCRIPTS/release_master.py --check --ci` runs in CI and fails (exit 1) on any drift across these active surfaces; historical records (ADRs, prior changelog entries, AEO historical session logs, and CI fixtures) are never rewritten.

## Project versioning

Managed projects carry their own semantic version in `PROJECT.json.version` (`X.Y.Z`),
independent of the Master System `VERSION` and `master_system_version`. The closed,
automated flow is `se close` (deterministic, idempotent, ASCII-safe `--json` envelope):

- `--bump patch|minor|major|none` selects the bump (default: `patch` when a supplied
  `TASK`/`RUN` actually changes, `none` on a no-op re-close); `--no-bump` remains an
  alias for `--bump none`;
- every bump appends a dated entry to the project `CHANGELOG.md` (Keep a Changelog
  1.1.0, sections `Added`/`Changed`/`Deprecated`/`Removed`/`Fixed`/`Security`;
  `--section` overrides the default derived from the bump kind);
- `se release --project ... --version <X.Y.Z>` remains the governed release record
  (`REL-*`, gate G7) and `se archive` bundles the manifest version;
- the CI adapter's `se_ci_changelog.py` step fails a pull request that changes
  `PROJECT.json.version` without the matching `CHANGELOG.md` entry.

See [`project-versioning.md`](project-versioning.md) for the bump policy, change
classification and evidence rules, and the `project-versioning` skill (`SK-0012`)
for the procedure.
