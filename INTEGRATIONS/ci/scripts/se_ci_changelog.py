#!/usr/bin/env python3
"""Guard the project version against its CHANGELOG.md in pull requests.

Contract verified here (and only this):

1. ``PROJECT.json.version`` is SemVer (``X.Y.Z``).
2. When the version changes relative to ``--base``, it must increase.
3. When the version changes, ``CHANGELOG.md`` at the project root contains a
   unique ``## [<new version>]`` entry with at least one change bullet.
4. When the version does not change, any release heading newly added to
   ``CHANGELOG.md`` must match the manifest version (no orphan entries).
5. A project introduced in the diff (absent at ``--base``) is not guarded.

The base commit is read through git; the head project is read from the working
tree (the CI checkout). The guard never mutates project state and never decides
the bump kind: ``se close`` writes the pair, this adapter verifies they agree.

Exit codes follow the adapter contract (``se_ci_common``):
    0 PASS          version and changelog agree (or no version change)
    1 FAIL          the version/changelog pair is inconsistent
    2 usage error   invalid arguments (argparse)
    3 OPERATIONAL   verification was impossible (git, base ref, project, manifest)
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

from se_ci_common import (
    STATUS_FAIL,
    STATUS_PASS,
    OperationalError,
    check_python_version,
    emit,
    finding,
    make_report,
    operational_report,
    read_project,
    resolve_project,
)

STEP = "changelog"
CHANGELOG_NAME = "CHANGELOG.md"
SEMVER = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")
VERSION_HEADING = re.compile(r"(?m)^##[ \t]+\[(?:v)?(\d+\.\d+\.\d+)\](?:[ \t].*)?$")
ANY_H2 = re.compile(r"(?m)^##[ \t]+")
BULLET = re.compile(r"(?m)^[ \t]*[-*+][ \t]+\S")


def _semver(value):
    match = SEMVER.match(str(value or "").strip())
    if not match:
        return None
    return tuple(int(part) for part in match.groups())


def _bump_label(base, head) -> str:
    if head == base:
        return "none"
    if head < base:
        return "downgrade"
    if head[0] > base[0]:
        return "major"
    if head[1] > base[1]:
        return "minor"
    return "patch"


def release_entries(text):
    """Return ``{version, heading, body}`` for each ``## [X.Y.Z]`` heading."""
    if not text:
        return []
    entries = []
    for match in VERSION_HEADING.finditer(text):
        start = match.end()
        next_h2 = ANY_H2.search(text, start)
        end = next_h2.start() if next_h2 else len(text)
        entries.append(
            {
                "version": match.group(1),
                "heading": match.group(0).strip(),
                "body": text[start:end],
            }
        )
    return entries


def has_entry_content(body: str) -> bool:
    return bool(BULLET.search(body or ""))


def _version_counts(entries) -> dict:
    counts = {}
    for entry in entries:
        counts[entry["version"]] = counts.get(entry["version"], 0) + 1
    return counts


def _git(cwd: Path, *arguments: str, timeout: int = 30) -> subprocess.CompletedProcess:
    argv = ["git", *arguments]
    try:
        return subprocess.run(
            argv,
            cwd=str(cwd),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            shell=False,
        )
    except FileNotFoundError as exc:
        raise OperationalError(
            f"cannot check the changelog guard: git is not available ({exc})",
            code="GIT_MISSING",
        ) from exc
    except subprocess.TimeoutExpired as exc:
        raise OperationalError(
            f"git {' '.join(arguments)} timed out after {timeout}s", code="GIT_TIMEOUT"
        ) from exc


def _repo_root(project: Path) -> Path:
    completed = _git(project, "rev-parse", "--show-toplevel")
    if completed.returncode != 0:
        detail = (completed.stderr or completed.stdout or "").strip()[-400:]
        raise OperationalError(
            f"project {project} is not inside a git repository: {detail}",
            code="GIT_REPOSITORY",
        )
    root = (completed.stdout or "").strip()
    if not root:
        raise OperationalError(
            f"git rev-parse --show-toplevel returned no path for {project}",
            code="GIT_REPOSITORY",
        )
    return Path(root).resolve()


def _resolve_base(root: Path, base: str) -> str:
    ref = str(base or "").strip()
    if not ref:
        raise OperationalError("--base is required (a git ref or commit)", code="BASE_REF")
    if ref.startswith("-"):
        raise OperationalError(f"invalid --base ref: {base!r}", code="BASE_REF")
    completed = _git(root, "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}")
    if completed.returncode != 0 or not (completed.stdout or "").strip():
        raise OperationalError(
            f"cannot resolve --base {base!r} to a git commit in {root}",
            code="BASE_REF",
        )
    return completed.stdout.strip()


def _relative_project(root: Path, project: Path) -> str:
    try:
        rel = project.relative_to(root)
        return "" if rel == Path(".") else rel.as_posix()
    except ValueError:
        relative = os.path.relpath(str(project), str(root))
        if relative == os.curdir:
            return ""
        if relative == os.pardir or relative.startswith(os.pardir + os.sep):
            raise OperationalError(
                f"project {project} is outside git repository {root}",
                code="GIT_REPOSITORY",
            )
        return Path(relative).as_posix()


def _repo_path(relative_dir: str, name: str) -> str:
    return name if not relative_dir else f"{relative_dir}/{name}"


def read_git_file(root: Path, commit: str, repo_path: str):
    """Return file text at ``commit`` or ``None`` when it is absent there."""
    spec = f"{commit}:{repo_path}"
    probe = _git(root, "cat-file", "-e", spec)
    if probe.returncode == 0:
        shown = _git(root, "show", spec)
        if shown.returncode != 0:
            detail = (shown.stderr or shown.stdout or "").strip()[-400:]
            raise OperationalError(
                f"cannot read {repo_path} at {commit}: {detail}", code="GIT_READ"
            )
        return shown.stdout
    detail = (probe.stderr or probe.stdout or "").strip()
    if probe.returncode == 1 or "does not exist" in detail or "exists on disk, but not in" in detail:
        return None
    raise OperationalError(
        f"cannot inspect {repo_path} at {commit}: {detail[-400:]}", code="GIT_READ"
    )


def _fail(project, message: str, code: str, details: dict, findings=None) -> dict:
    items = list(findings or [])
    if not any(item.get("code") == code for item in items):
        items.insert(0, finding("FAIL", code, message))
    return make_report(
        STEP,
        STATUS_FAIL,
        project=project,
        summary=message,
        findings=items,
        details=details,
    )


def run(args) -> dict:
    project = None
    details = {}
    try:
        check_python_version()
        project = resolve_project(args.project)
        manifest = read_project(project)
        head_raw = manifest.get("version")
        head_version = _semver(head_raw)
        if head_version is None:
            return _fail(
                project,
                f"PROJECT.json version is missing or not X.Y.Z (got {head_raw!r})",
                "VERSION_INVALID",
                {"head_version": head_raw},
            )
        head_text = str(head_raw).strip()

        root = _repo_root(project)
        commit = _resolve_base(root, args.base)
        relative_dir = _relative_project(root, project)
        details = {
            "base_ref": args.base,
            "base_commit": commit,
            "head_version": head_text,
            "changelog": CHANGELOG_NAME,
        }

        base_manifest_text = read_git_file(
            root, commit, _repo_path(relative_dir, "PROJECT.json")
        )
        if base_manifest_text is None:
            details.update({"applicable": False, "reason": "PROJECT_NOT_IN_BASE"})
            return make_report(
                STEP,
                STATUS_PASS,
                project=project,
                summary="project is not present at --base; version/changelog guard not applicable",
                details=details,
            )
        try:
            base_manifest = json.loads(base_manifest_text)
        except json.JSONDecodeError as exc:
            raise OperationalError(
                f"cannot parse PROJECT.json at {args.base}: {exc}", code="BASE_MANIFEST"
            ) from exc
        if not isinstance(base_manifest, dict):
            raise OperationalError(
                f"PROJECT.json at {args.base} is not a JSON object", code="BASE_MANIFEST"
            )
        base_raw = base_manifest.get("version")
        base_version = _semver(base_raw)
        if base_version is None:
            raise OperationalError(
                f"PROJECT.json version at {args.base} is missing or not X.Y.Z "
                f"(got {base_raw!r}); cannot compare",
                code="BASE_VERSION",
            )
        base_text = str(base_raw).strip()

        changelog_path = project / CHANGELOG_NAME
        try:
            head_changelog = (
                changelog_path.read_text(encoding="utf-8")
                if changelog_path.is_file()
                else None
            )
        except OSError as exc:
            raise OperationalError(
                f"cannot read {changelog_path}: {exc}", code="CHANGELOG_READ"
            ) from exc
        base_changelog = read_git_file(
            root, commit, _repo_path(relative_dir, CHANGELOG_NAME)
        )

        head_entries = release_entries(head_changelog)
        base_entries = release_entries(base_changelog)
        head_counts = _version_counts(head_entries)
        base_counts = _version_counts(base_entries)
        added_versions = sorted(
            version
            for version, count in head_counts.items()
            if count > base_counts.get(version, 0)
        )
        version_changed = head_version != base_version
        details.update(
            {
                "applicable": True,
                "base_version": base_text,
                "version_changed": version_changed,
                "bump": _bump_label(base_version, head_version),
                "added_headings": added_versions,
            }
        )

        issues = []
        if version_changed:
            if head_version < base_version:
                issues.append(
                    finding(
                        "FAIL",
                        "VERSION_NOT_INCREASED",
                        f"PROJECT.json version went from {base_text} to {head_text}; "
                        "the version must increase",
                    )
                )
            if head_changelog is None:
                issues.append(
                    finding(
                        "FAIL",
                        "CHANGELOG_MISSING",
                        f"PROJECT.json version changed from {base_text} to {head_text} "
                        f"but {CHANGELOG_NAME} does not exist; add "
                        f"'## [{head_text}] - YYYY-MM-DD' (or close with `se close --bump ...`)",
                    )
                )
            else:
                matching = [e for e in head_entries if e["version"] == head_text]
                if not matching:
                    issues.append(
                        finding(
                            "FAIL",
                            "CHANGELOG_ENTRY_MISSING",
                            f"PROJECT.json version changed from {base_text} to {head_text} "
                            f"but {CHANGELOG_NAME} has no '## [{head_text}]' entry",
                        )
                    )
                elif len(matching) > 1:
                    issues.append(
                        finding(
                            "FAIL",
                            "CHANGELOG_DUPLICATE",
                            f"{CHANGELOG_NAME} has {len(matching)} entries for "
                            f"[{head_text}]; keep exactly one",
                        )
                    )
                elif not has_entry_content(matching[0]["body"]):
                    issues.append(
                        finding(
                            "FAIL",
                            "CHANGELOG_ENTRY_EMPTY",
                            f"{CHANGELOG_NAME} entry for [{head_text}] has no change "
                            "bullet; document what changed",
                        )
                    )

        for version in added_versions:
            if version != head_text:
                issues.append(
                    finding(
                        "FAIL",
                        "CHANGELOG_VERSION_MISMATCH",
                        f"{CHANGELOG_NAME} adds release heading [{version}] but "
                        f"PROJECT.json.version is {head_text}; bump the manifest or "
                        "fix the changelog entry",
                    )
                )
            if head_counts.get(version, 0) > 1:
                issues.append(
                    finding(
                        "FAIL",
                        "CHANGELOG_DUPLICATE",
                        f"{CHANGELOG_NAME} has {head_counts[version]} entries for "
                        f"[{version}]; keep exactly one",
                    )
                )
            if version == head_text:
                entries_for_version = [
                    e for e in head_entries if e["version"] == version
                ]
                if entries_for_version and not any(
                    has_entry_content(e["body"]) for e in entries_for_version
                ):
                    issues.append(
                        finding(
                            "FAIL",
                            "CHANGELOG_ENTRY_EMPTY",
                            f"{CHANGELOG_NAME} entry for [{version}] has no change "
                            "bullet; document what changed",
                        )
                    )

        # Keep one finding per (code, message) while preserving order.
        unique = []
        seen = set()
        for item in issues:
            key = (item.get("code"), item.get("message"))
            if key not in seen:
                seen.add(key)
                unique.append(item)
        issues = unique

        if issues:
            summary = (
                f"version/changelog mismatch: {issues[0]['message']}"
                if len(issues) == 1
                else f"version/changelog guard found {len(issues)} problem(s)"
            )
            return make_report(
                STEP,
                STATUS_FAIL,
                project=project,
                summary=summary,
                findings=issues,
                details=details,
            )

        if version_changed:
            summary = (
                f"project version {base_text} -> {head_text} documented in "
                f"{CHANGELOG_NAME}"
            )
        elif added_versions:
            summary = (
                f"no project version change ({head_text}); {CHANGELOG_NAME} entry "
                f"matches the manifest"
            )
        else:
            summary = f"no project version change ({head_text}); changelog guard satisfied"
        return make_report(
            STEP,
            STATUS_PASS,
            project=project,
            summary=summary,
            details=details,
        )
    except OperationalError as exc:
        return operational_report(STEP, exc, project=project, details=details)
    except Exception as exc:  # noqa: BLE001 - never let an adapter bug look like a PASS
        return operational_report(
            STEP,
            OperationalError(f"unexpected adapter error: {exc}", code="ADAPTER_ERROR"),
            project=project,
            details=details,
        )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Guard PROJECT.json.version against CHANGELOG.md between a base commit "
            "and the current working tree."
        )
    )
    parser.add_argument(
        "--project",
        default=None,
        help="Product checkout containing PROJECT.json (default: current directory).",
    )
    parser.add_argument(
        "--base",
        required=True,
        help="Git ref or commit the current working tree is compared against.",
    )
    parser.add_argument("--json", action="store_true", help="Emit se-ci.report/1 JSON.")
    parser.add_argument("--output", default=None, help="Write the JSON report to this path.")
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    return emit(run(args), as_json=args.json, output=args.output)


if __name__ == "__main__":
    sys.exit(main())
