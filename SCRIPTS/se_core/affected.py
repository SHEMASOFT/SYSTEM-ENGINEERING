"""Targeted test selection from changed files (``se.affected/1``).

Read-only helper for the inner development loop: maps the changed files
(committed since a base ref, staged, unstaged and untracked) to the tests that
reference them, so the full suite only runs before opening or updating a pull
request or when the change touches broad core plumbing.

Selection is intentionally conservative (explicit rules + text references) and
partial by design: it is a navigation aid, not a replacement for the full suite.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

SCHEMA = "se.affected/1"

# Core CLI/plumbing: a change here can reach almost any test, so the only
# honest plan is the full suite.
BROAD_FILES = frozenset(
    {
        "SCRIPTS/se.py",
        "SCRIPTS/se_core/cli.py",
        "SCRIPTS/se_core/commands.py",
        "SCRIPTS/se_core/paths.py",
        "SCRIPTS/se_core/reporting.py",
        "SCRIPTS/se_core/schemas.py",
        "SCRIPTS/se_core/artifacts.py",
        "SCRIPTS/se_core/doctor.py",
        "SCRIPTS/se_core/gates.py",
        "SCRIPTS/se_core/lifecycle_state.py",
        "SCRIPTS/se_core/projects.py",
        "SCRIPTS/se_core/authority.py",
    }
)

# Generic basenames that would over-match if used as bare tokens.
GENERIC_NAMES = frozenset(
    {"README.md", "SKILL.md", "agent.json", "__init__.py", "index.md"}
)

# Tests that scan Markdown links or documentation rules: any .md change can
# reach them.
DOC_TESTS = ("TESTS/test_doc_links.py", "TESTS/test_documentation_maintenance.py")

# Top-level trees whose tests enumerate the directory generically.
TREE_TOKENS = ("AGENTS", "SKILLS", "COMMANDS", "SCHEMAS", "TEMPLATES")

FULL_SUITE_COMMAND = "python TESTS/run_tests.py"


class AffectedError(RuntimeError):
    """Operational failure: git missing, not a repository, invalid base ref."""


def _git(root: Path, *args: str, timeout: int = 60) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(
            ["git", *args],
            cwd=str(root),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            shell=False,
        )
    except FileNotFoundError as exc:
        raise AffectedError(f"git is not available: {exc}") from exc
    except subprocess.TimeoutExpired as exc:
        raise AffectedError(f"git {' '.join(args)} timed out after {timeout}s") from exc


def _git_lines(root: Path, *args: str) -> list[str]:
    completed = _git(root, *args)
    if completed.returncode != 0:
        return []
    return [
        line.strip().replace("\\", "/")
        for line in (completed.stdout or "").splitlines()
        if line.strip()
    ]


def resolve_base(root: Path, base: str | None) -> str:
    """Return the ref to diff against: explicit, else origin/main, main, HEAD."""
    if base:
        verify = _git(root, "rev-parse", "--verify", "--quiet", f"{base}^{{commit}}")
        if verify.returncode != 0:
            raise AffectedError(f"base ref not found: {base}")
        return base
    for candidate in ("origin/main", "main", "HEAD"):
        if _git(root, "rev-parse", "--verify", "--quiet", f"{candidate}^{{commit}}").returncode == 0:
            return candidate
    raise AffectedError("no base ref available (expected origin/main, main or HEAD)")


def changed_files(root: Path, base: str | None = None) -> tuple[str, list[str]]:
    """Return ``(base, changed_paths)`` for the checkout at ``root``."""
    root = Path(root).resolve()
    top = _git(root, "rev-parse", "--show-toplevel")
    if top.returncode != 0:
        detail = (top.stderr or top.stdout or "").strip()[-300:]
        raise AffectedError(f"{root} is not a git repository: {detail}")
    resolved = resolve_base(root, base)
    paths = set(_git_lines(root, "diff", "--name-only", resolved))
    paths.update(_git_lines(root, "ls-files", "--others", "--exclude-standard"))
    return resolved, sorted(paths)


def discover_tests(root: Path) -> list[dict]:
    """Inventory core tests and integration test suites."""
    root = Path(root)
    tests: list[dict] = []
    tests_dir = root / "TESTS"
    if tests_dir.is_dir():
        for path in sorted(tests_dir.glob("test_*.py")):
            tests.append(
                {
                    "id": f"TESTS.{path.stem}",
                    "path": f"TESTS/{path.name}",
                    "suite": "core",
                    "file": path.name,
                }
            )
    integrations = root / "INTEGRATIONS"
    if integrations.is_dir():
        for path in sorted(integrations.glob("*/tests/test_*.py")):
            suite = path.parent.parent.name
            tests.append(
                {
                    "id": path.relative_to(root).as_posix(),
                    "path": path.relative_to(root).as_posix(),
                    "suite": suite,
                    "file": path.name,
                }
            )
    return tests


def _tokens_for(path: str) -> list[str]:
    tokens: list[str] = [path]
    name = path.rsplit("/", 1)[-1]
    if name not in GENERIC_NAMES:
        tokens.append(name)
    if path.startswith("SCRIPTS/se_core/") and name.endswith(".py"):
        module = path[len("SCRIPTS/") : -3].replace("/", ".")
        tokens.append(module)
        parts = module.split(".")
        if len(parts) > 2:
            tokens.append(".".join(parts[:2]))
    if path.startswith("AGENTS/") and name == "agent.json":
        parts = path.split("/")
        if len(parts) >= 3:
            tokens.append(f"AGENTS/{parts[1]}")
            tokens.append(parts[1])
    if name == "SKILL.md":
        tokens.append(path.rsplit("/", 1)[0])
    first = path.split("/", 1)[0]
    if first in TREE_TOKENS or first in (".opencode", ".pi", ".github"):
        tokens.append(first)
    seen: list[str] = []
    for token in tokens:
        if token and token not in seen:
            seen.append(token)
    return seen


def _integration_suite_for(path: str) -> str | None:
    match = re.match(r"^INTEGRATIONS/([^/]+)/", path)
    return match.group(1) if match else None


def select_affected(
    root: Path,
    *,
    base: str | None = None,
    tests: list[dict] | None = None,
) -> dict:
    """Build the ``se.affected/1`` plan for the checkout at ``root``."""
    root = Path(root).resolve()
    resolved, changed = changed_files(root, base)
    inventory = tests if tests is not None else discover_tests(root)
    by_path = {item["path"]: item for item in inventory}
    integration_files: dict[str, list[str]] = {}
    for item in inventory:
        if item["suite"] != "core":
            integration_files.setdefault(item["suite"], []).append(item["file"])

    full_reasons: list[str] = []
    notes: list[str] = []
    reasons: dict[str, list[str]] = {}

    def add(test_id: str, reason: str) -> None:
        reasons.setdefault(test_id, [])
        if reason not in reasons[test_id]:
            reasons[test_id].append(reason)

    def add_integration(suite: str, reason: str) -> None:
        for name in integration_files.get(suite, []):
            add(f"INTEGRATIONS/{suite}/tests/{name}", reason)

    texts: dict[str, str] = {}
    for item in inventory:
        try:
            texts[item["id"]] = (root / item["path"]).read_text(
                encoding="utf-8", errors="replace"
            )
        except OSError:
            texts[item["id"]] = ""

    for path in changed:
        if path in by_path:
            add(by_path[path]["id"], "changed test file")
            continue
        if path.startswith("TESTS/"):
            full_reasons.append(f"{path} is a shared test helper")
            continue
        if path in BROAD_FILES or path.startswith("SCHEMAS/") or path == "COMMANDS/commands.json":
            full_reasons.append(f"{path} is core CLI/contract plumbing")
            continue

        suite = _integration_suite_for(path)
        if suite:
            add_integration(suite, f"integration {suite} changed")
        if path.startswith(".github/"):
            add_integration("ci", "CI workflow changed")

        if path.endswith(".md"):
            for doc_test in DOC_TESTS:
                if doc_test in by_path:
                    add(by_path[doc_test]["id"], "documentation change")
        if path.startswith("DOCS/reference/") or path.startswith("DOCS/coverage-baseline"):
            note = (
                "DOCS/reference changed: rebase coverage "
                "(`python SCRIPTS/se.py coverage rebase --reason ...`) and run "
                "`python SCRIPTS/se.py validate`"
            )
            if note not in notes:
                notes.append(note)

        tokens = _tokens_for(path)
        if path.endswith(".py") and path.startswith("SCRIPTS/se_core/"):
            stem = path.rsplit("/", 1)[-1][:-3]
            named = f"TESTS/test_{stem}.py"
            if named in by_path:
                add(by_path[named]["id"], f"test named after {path}")
        for item in inventory:
            text = texts.get(item["id"], "")
            for token in tokens:
                if token in text:
                    add(item["id"], f"{path} ({token})")
                    break

    full_suite = bool(full_reasons)
    selected = []
    commands: list[str] = []
    if full_suite:
        commands = [FULL_SUITE_COMMAND]
        selected = []
    else:
        core_modules = sorted(
            item["id"] for item in inventory
            if item["suite"] == "core" and item["id"] in reasons
        )
        if core_modules:
            commands.append("python -m unittest " + " ".join(core_modules))
        integration_selected: dict[str, list[str]] = {}
        for item in inventory:
            if item["suite"] != "core" and item["id"] in reasons:
                integration_selected.setdefault(item["suite"], []).append(item["file"])
        for suite in sorted(integration_selected):
            files = integration_selected[suite]
            all_files = integration_files.get(suite, [])
            pattern = files[0] if len(files) == 1 and len(all_files) > 1 else "test_*.py"
            commands.append(
                f'python -m unittest discover -s INTEGRATIONS/{suite}/tests -p "{pattern}"'
            )
        for item in sorted(inventory, key=lambda entry: entry["path"]):
            if item["id"] in reasons:
                selected.append(
                    {
                        "id": item["id"],
                        "path": item["path"],
                        "suite": item["suite"],
                        "reasons": reasons[item["id"]],
                    }
                )
        if not selected and not full_suite:
            notes.append(
                "no test references found for the changed files; review the change "
                "manually or run the full suite"
            )

    notes.append(
        "targeted selection is conservative but partial: run `python TESTS/run_tests.py` "
        "before opening or updating a pull request"
    )

    return {
        "schema": SCHEMA,
        "root": str(root),
        "base": resolved,
        "changed": changed,
        "selected": selected,
        "commands": commands,
        "full_suite_recommended": full_suite,
        "full_suite_reasons": full_reasons,
        "notes": notes,
    }


def render_text(plan: dict) -> str:
    """Render the ``se.affected/1`` plan as a short human-readable report."""
    lines = [
        f"{plan['schema']} | base={plan['base']} | changed={len(plan['changed'])} | "
        f"selected={len(plan['selected'])} | full_suite={plan['full_suite_recommended']}"
    ]
    if plan["full_suite_reasons"]:
        lines.append("Full suite reasons:")
        lines.extend(f"  - {item}" for item in plan["full_suite_reasons"])
    elif plan["selected"]:
        lines.append("Selected tests:")
        for item in plan["selected"]:
            lines.append(f"  {item['id']}  <- {'; '.join(item['reasons'])}")
    if plan["commands"]:
        lines.append("Commands:")
        lines.extend(f"  {command}" for command in plan["commands"])
    if plan["notes"]:
        lines.append("Notes:")
        lines.extend(f"  - {item}" for item in plan["notes"])
    return "\n".join(lines)
