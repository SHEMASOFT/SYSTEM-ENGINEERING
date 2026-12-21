# Repository and documentation maintenance

Conventions and checklists for keeping documentation coherent with the code and for
knowing, with evidence, what is merged, released and diverging. This page **uses**
existing mechanisms; it does not replace them and adds no scripts or engines.

Status: living document. Update it when the commands or the release flow change.

## 1. Documentation conventions

- **Verify numbers against the code.** Any count the system can compute (agents,
  commands, skills, artifacts) must be checked against real adapter output before a PR
  is merged. A number that cannot be recomputed is a liability.
- **Examples must be executable.** Commands and flags quoted in documentation must
  exist in the CLI and in `COMMANDS/commands.json`. An example that cannot be run is a
  defect, not an illustration.
- **Language.** Keep the language of the file: `*.es.md` in Spanish, reference guides in
  English. Do not mix languages within one document without a reason. Commands, flags
  and identifiers are never translated.
- **Scope the review to the diff.** Read the files the PR touches and the references
  needed to check them, not the whole repository.
- **Visual resources.** Update them only when the model they represent changes
  (counts, components, flows). `.mmd` is the source; `.svg`/`.html` are derived. Never
  redraw for aesthetics. `DOCS/visualization/README.md` already documents the snapshot
  policy: evidence line numbers belong to the audited snapshot, while the contract
  numbers in the header are the current ones.
- **Reports classify their claims.** Use `VERIFIED` (executed, reproducible output),
  `REPORTED` (stated by someone else) and `INFERRED`/`DESIGN-ONLY` (reasoned or
  proposed). Never present a proposal as completed work.
- **Register enumerated items completely.** When a change adds a first-class item
  that code enumerates (runtime target, CI adapter step, command, skill, integration),
  update every surface that lists it in the same PR: its per-item README, the
  reference table, the index and a completeness test that reads the source of truth
  (`global_adapters.SUPPORTED`, `se_ci_report.py` defaults, ...) and fails when a
  surface misses the item. Do not rely on review to catch an omission: Antigravity
  shipped as the 7th runtime target without `INTEGRATIONS/antigravity/README.md` or
  its rows in `DOCS/reference/adapters.md`; `TESTS/test_adapter_docs_completeness.py`
  now guards that surface. New enumerated items must ship with an equivalent guard.

## 2. Living vs historical documents

| Kind | Examples | Rule |
|---|---|---|
| **Living** | `README.md`, guides under `DOCS/reference/`, `DOCS/visualization/` contract numbers, this page | Update them when the code changes |
| **Historical** | `DOCS/adr/`, the decision log and closed task rows of `DOCS/reference/roadmap-mejoras.es.md`, checkpoints, audit and probe reports | **Do not rewrite them.** They record what was true then |

A count that looks outdated in a historical record is not a defect. Correcting it
falsifies the record. When a living document quotes a historical snapshot, update the
current contract numbers and leave the snapshot evidence untouched.

## 3. Repository state checklist

Run what applies and cite the output. Without network access, mark the GitHub items as
**NOT VERIFIED** instead of inferring them.

### 3.0 Quick preflight (before starting any task)

```powershell
python SCRIPTS/se.py repo
```

Read-only report (`se.repo/1` with `--json`) that refreshes remote refs with
`git fetch --prune`, compares local branches with `origin/main` and GitHub, lists
open PRs with their URLs, flags the PR that belongs to the current branch and
prints guidance: if the current branch already has an open PR, add commits to that
branch instead of opening another PR; check other open PRs for overlap before
creating a new branch or PR. `--no-fetch` works offline, `--no-github` limits the
report to local state and `--root <checkout>` inspects another repository. The
REST snippet in 3.2 remains for details `se repo` does not expose (reviews,
checks).

### 3.1 Branches, merged and unmerged

```powershell
git fetch origin
git branch -r --merged origin/main       # remote branches fully merged
git branch -r --no-merged origin/main    # remote branches with unmerged work
git branch --list                        # local branches
```

"Merged" is only claimed from `--merged origin/main`, never from a branch name.
Deleting any branch requires explicit owner authorization and a one-by-one review.

### 3.2 Pull requests and reviews

`gh` is not installed in this environment; use the REST API with the git credential
helper, and never print the token:

```powershell
$cred = "protocol=https`nhost=github.com`n`n" | git credential fill
$token = ($cred | Select-String '^password=').ToString().Substring(9)
$h = @{ Authorization = "Bearer $token"; Accept = "application/vnd.github+json"; "User-Agent" = "se-agent" }
Invoke-RestMethod -Uri "https://api.github.com/repos/SHEMASOFT/SYSTEM-ENGINEERING/pulls?state=open" -Headers $h |
  Select-Object number, title, mergeable_state
```

For one PR, `/pulls/<n>` reports `state`, `merged`, `merge_commit_sha`,
`mergeable_state`; `/pulls/<n>/reviews` reports approvals, and
`/commits/<sha>/check-runs` reports CI. Branch protection on `main` requires **1
approving review** plus `ubuntu-latest` and `windows-latest` with `strict=true`.

### 3.3 Version coherence

```powershell
python SCRIPTS/release_master.py --check
```

Expected output today: `Release check: PASS (VERSION 0.12.0)`. This verifies `VERSION`
against the active references. `--bump` is the release path and is **never** run as part
of a maintenance check.

### 3.4 Unreleased delta

```powershell
git tag --list                                        # latest tag, e.g. v0.12.0
git log --oneline v0.12.0..origin/main                # merged but unreleased commits
Get-Content "MASTER SYSTEM/CHANGELOG.md" | Select-Object -First 15
```

`[Unreleased]` is written **at release time** by `release_master --bump`, not by hand
and not per PR. The correct output of this check is a list of changes prepared for the
next release, not an edited changelog.

## 4. Existing mechanisms this page relies on

| Mechanism | What it already does | Use it for |
|---|---|---|
| `se adapter <runtime>` | Generates agents, commands and skills deterministically | The real counts behind any documented number |
| `se repo` | Read-only local vs GitHub state: branch, open PRs, unmerged branches, guidance | Pre-task check before creating a branch or PR |
| `se affected` | Read-only targeted test selection from changed files (`se.affected/1`) | Inner loop: run only the impacted tests; full suite before a PR |
| `se validate` | Schemas, agents, domains and documentation coverage | Post-edit validation |
| `se doctor` | 21 checks, including host-path provenance | Repository health |
| `release_master.py --check` | Version reference consistency | Version coherence |
| `DOCS/coverage-baseline.json` | Document identity by hash for `DOCS/reference` | Detecting replaced documents |
| `checkpoint-release` skill | Checkpoint/release checklist with evidence and GIT STATE | Release readiness |
| `session-closure` skill | Persists decisions, verifications and pending debt | Recording maintenance debt |

## 5. Coverage and line endings for `DOCS/reference`

Every change under `DOCS/reference/` must be rebased through the governed path in the
same PR. The baseline is never edited by hand.

```powershell
# Normalize line endings first on Windows (hashing is CRLF-insensitive since T34,
# but the stored bytes should still be LF)
python -c "from pathlib import Path; p = Path('DOCS/reference/repo-maintenance.md'); p.write_bytes(p.read_bytes().replace(b'\r\n', b'\n'))"

python SCRIPTS/se.py coverage rebase --reason "<why these documents changed>" --by "<actor>"
python SCRIPTS/se.py validate
python SCRIPTS/se.py doctor
git diff --check
```

Coverage categories cover `DOCS/reference` only, so drift in `README.md` or in the
visualization pages is **not** caught by the baseline: that is what section 1 and the
`documentation-maintenance` proposal are for.

## 6. Recording maintenance debt

Unresolved documentation debt is recorded with `session-closure` as `pending`, with
evidence. For follow-up across sessions use `topic_key` `docs-debt-<area>` or
`release-debt`, scope `global`, and confirm persistence with `se memory query` before
declaring the closure. `se memory get` requires `--project`; without it, confirm with
`query`/`search`.

## 7. Targeted tests during work

Do not run the full suite on every iteration. `se affected` maps the changed files
(committed since `--base`, default `origin/main`, plus staged, unstaged and untracked)
to the tests that reference them and prints the exact `unittest` command(s):

```powershell
python SCRIPTS/se.py affected            # report + commands
python SCRIPTS/se.py affected --json     # se.affected/1
```

Rules:

- During the inner loop, run the selected tests, plus `se validate` and `se doctor`
  when contracts, adapters or `DOCS/reference` change.
- When the change touches shared test helpers (`TESTS/support.py`, `TESTS/run_tests.py`)
  or core CLI/contract plumbing (`SCRIPTS/se.py`, `cli.py`, `commands.py`, `schemas.py`,
  `paths.py`, `SCHEMAS/`, `COMMANDS/commands.json`), `se affected` recommends the full
  suite instead of a partial selection.
- Before opening or updating a pull request, always run the full suite:
  `python TESTS/run_tests.py`. On multi-core machines add `--jobs N` (for example
  `--jobs 4`) to shard test modules across parallel subprocesses; the default is
  sequential (`--jobs 1`), which is what CI runs.
- The selection is conservative (explicit rules + text references) but partial by
  design: it is a navigation aid, never a substitute for the pre-PR full run.
