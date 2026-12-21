# GitHub Actions reference adapter

The product repository can adopt the governance workflow in two ways:

1. **Reusable workflow (minimal caller):** copy `se-governance-caller.yml` to
   `.github/workflows/se-governance.yml` in the product repository and replace
   `<SE-RELEASE-TAG>` with the SE release tag that ships the guard and matches
   `PROJECT.json.master_system_version`. GitHub calls
   `SHEMASOFT/SYSTEM-ENGINEERING/.github/workflows/se-governance.yml@<tag>`.
2. **Standalone copy:** copy `se-governance.yml` (this directory) to
   `.github/workflows/se-governance.yml` in the product repository. Use this
   mode when the SE repository is private or the product needs a local copy of
   the steps.

Both modes run the same neutral scripts under `../scripts/`; SE decides and the
provider enforces.

## Setup steps (managed project)

1. Ensure the product repository has `PROJECT.json` at the root (or at
   `project_path`) and `master_system_version` pins an SE release tag that
   includes `INTEGRATIONS/ci/scripts/se_ci_changelog.py`.
2. Copy the workflow:
   - reusable mode: copy `se-governance-caller.yml` to
     `.github/workflows/se-governance.yml` and replace `<SE-RELEASE-TAG>` with
     that SE release tag;
   - standalone mode: copy `se-governance.yml` (this directory) to
     `.github/workflows/se-governance.yml`.
3. Commit and open a pull request. Confirm the `se-governance` check runs and
   passes. On a version bump, use `se close --bump ... --summary ...` (or add the
   matching `CHANGELOG.md` entry) so the guard passes.
4. Protect the target branch and mark the `se-governance` check as required
   (see [Required-check setup](#required-check-setup-github)).
5. Optional: require CODEOWNERS review for `PROJECT.json`, `CHANGELOG.md`,
   `sdds/`, `rdds/`, `evidence/` and `.github/workflows/se-governance.yml`.

## Preconditions

1. The product repository contains `PROJECT.json` at its root (or a documented
   subdirectory; change `SE_PROJECT_PATH` in the workflow `env` block or pass
   `project_path` to the reusable workflow).
2. `PROJECT.json.master_system_version` pins an SE release that exists as a tag
   (`vX.Y.Z` or `X.Y.Z`) in `SHEMASOFT/SYSTEM-ENGINEERING` (or the repository
   you configure). **The pinned release must include the version/CHANGELOG
   guard** (`INTEGRATIONS/ci/scripts/se_ci_changelog.py`); an older release
   makes the guard step fail operationally (`3`) instead of silently skipping.
3. The product branch is protected and the `se-governance` check is required.
   **Without that, a red run does not block a merge.**

## Configuration

Edit the workflow `env` block or pass the `workflow_dispatch` inputs (standalone
mode), or the `with:` inputs of the caller job (reusable mode):

| Variable / input | Default | Meaning |
|---|---|---|
| `SE_REPOSITORY` / `se_repository` | `SHEMASOFT/SYSTEM-ENGINEERING` | SE repository (`owner/name`) |
| `SE_REF` / `se_ref` | empty | Release tag; empty resolves it from `PROJECT.json` and the remote tags |
| `SE_PROJECT_PATH` / `project_path` | `.` | Path to the project inside the product checkout |
| `SE_BASE_REF` / `base_ref` | PR base commit, else `origin/<default branch>` | Git ref the version/CHANGELOG guard compares against |

`SE_REF` must identify the release tag, not a branch. The version step enforces
this with `--expected-ref` and `--require-exact-tag`.

### Private SE repository

The workflow uses `permissions: contents: read` and no secrets by default. A
cross-repository checkout of a **private** SE repository needs a read-only
token because `GITHUB_TOKEN` is scoped to the product repository:

1. Create a fine-grained token or deploy key with read access to SE.
2. Store it as `SE_REPOSITORY_TOKEN` in the product repository.
3. Standalone mode: uncomment `token: ${{ secrets.SE_REPOSITORY_TOKEN }}` in the
   `Checkout pinned SE engine` step. Reusable mode: uncomment the `secrets:`
   mapping in the caller (or use `secrets: inherit`).
4. Pass `se_ref` explicitly (workflow dispatch) or set `SE_REF` in the workflow
   `env` block. The pre-checkout resolver runs before the engine checkout, so
   it cannot use that token to authenticate `git ls-remote`; the authoritative
   `se_ci_version.py` step still verifies the tag, the engine version and the
   checked-out commit.

Fork pull requests do not receive secrets; run governance only for trusted
branches if the engine is private.

## What the workflow runs

| Step | Script | Blocks? |
|---|---|---|
| Resolve SE release ref | inline provider glue (`git ls-remote`) | yes, if no tag resolves |
| Verify SE release pin | `se_ci_version.py` | yes (`3`) |
| Validate project contracts | `se_ci_validate.py` | yes (`1`/`3`) |
| Version vs CHANGELOG guard | `se_ci_changelog.py` | yes (`1`/`3`) |
| Evaluate declared gates | `se_ci_gate.py` | yes (`1`/`3`/`4`) |
| SE doctor | `se_ci_doctor.py` | no (information only; `3` if it cannot run) |
| Governance summary | `se_ci_report.py` | publishes and returns the aggregate code |

The summary step passes `--expect version,validate,changelog,gate,doctor` so the
guard is part of the aggregate verdict. The default `--expect` of
`se_ci_report.py` remains `version,validate,gate,doctor` for backward
compatibility with older copied workflows.

## Version vs CHANGELOG guard

The guard compares the checked-out working tree with the base commit (the PR
base, or the default branch on manual runs):

- **version changed** (`PROJECT.json.version` differs from the base): the new
  version must increase, and `CHANGELOG.md` must have exactly one
  `## [<new version>]` heading with at least one bullet. `se close --bump ...`
  writes both in one deterministic call.
- **version unchanged**: any release heading newly added to `CHANGELOG.md` must
  match `PROJECT.json.version`; adding an `Unreleased` bullet is fine.
- **project introduced in the diff** (no `PROJECT.json` at the base commit): the
  guard does not apply.

The guard reads the base commit with `git`, so the product checkout uses
`fetch-depth: 0` in both templates. It never mutates the project and never
decides the bump kind. From an SE checkout you can run it locally against the
product before pushing:

```bash
python <se-checkout>/INTEGRATIONS/ci/scripts/se_ci_changelog.py \
  --project <product-checkout> --base origin/main --json
```

The inline resolver is provider glue: it only discovers the tag. The
authoritative check is `se_ci_version.py`, which re-verifies the tag, the
engine `VERSION` and the checked-out commit, and fails closed.

The summary step runs with `if: always()` and reads the step reports written to
`$RUNNER_TEMP/se-ci`. Missing reports become `OPERATIONAL_ERROR`, so a crashed
step cannot produce a green summary.

## Required-check setup (GitHub)

1. Settings -> Branches -> branch protection rule for `main`.
2. Require status checks to pass before merging.
3. Select the `se-governance` check published by the workflow. In reusable mode
   GitHub shows the called job under the caller job name; confirm the exact
   check name in the Actions run before requiring it.
4. Optionally require CODEOWNERS review for `PROJECT.json`, `CHANGELOG.md`,
   `sdds/`, `rdds/`, `evidence/` and `.github/workflows/se-governance.yml`.

SE cannot configure this for you. It is GitHub's enforcement plane.

## Limits

- The template targets `ubuntu-latest`. The scripts themselves are tested on
  Linux and Windows.
- No GitLab, CodeBuild or CodePipeline template is included yet; the neutral
  scripts are the reusable contract for those adapters.
- A tag proves publication, not cryptographic provenance.
- `OPERATING -> ARCHIVED` has no gate, so that transition fails operationally
  instead of passing unverified.
