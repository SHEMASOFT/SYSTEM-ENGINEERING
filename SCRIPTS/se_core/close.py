"""Deterministic, idempotent task/session closure (``se.close/1``).

One call updates the completion surfaces a SE task leaves behind, without
re-reading the repository into a model context:

* **versioning** - bump the project manifest ``version`` (SemVer 2.0.0) with an
  explicit ``patch|minor|major`` choice (default: patch only when a TASK/RUN
  actually changes; a no-op re-close does not bump again) and append the release
  entry to the project ``CHANGELOG.md`` (Keep a Changelog 1.1.0). Never the
  Master System ``VERSION``, which stays under ``release_master.py`` governance;
* **flows** - close a ``RUN`` and/or mark a ``TASK`` ``DONE`` when ids are given
  (lifecycle transitions and workflow advancement stay explicit: ``se transition``
  / ``se orchestrate``, never bypassed here);
* **docs** - run the read-only ``se.reconcile/1`` drift audit so the closure
  reports documentation honesty instead of assuming it;
* **memories** - persist one compact ``session`` memory (topic-keyed so a re-close
  of the same task revises instead of duplicating) and confirm it is queryable.

Every mutation is a deterministic JSON/Markdown write validated against its
schema. The model's only job is to supply the short payload and fire the
command; the heavy lifting (counts, hashes, drift) is computed by code, which is
what keeps closure cheap in tokens.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .artifacts import ID_FIELD, collection
from .paths import (
    load_json,
    now_utc,
    today_utc,
    write_json_atomic,
    write_text_atomic,
)
from .reconcile import reconcile_project
from .schemas import load_schemas, validate

SCHEMA = "se.close/1"
CHANGELOG_NAME = "CHANGELOG.md"

_RUN_STATES = ("COMPLETED", "FAILED", "BLOCKED", "CANCELLED")
_BUMP_KINDS = ("none", "patch", "minor", "major")
_SEMVER_RE = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")
_SECTION_CHOICES = ("Added", "Changed", "Deprecated", "Removed", "Fixed", "Security")
_DEFAULT_SECTIONS = {"patch": "Fixed", "minor": "Added", "major": "Changed"}
_CHANGELOG_HEADER = (
    "# Changelog\n\n"
    "All notable changes to this project will be documented in this file.\n\n"
    "The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),\n"
    "and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).\n\n"
    "## [Unreleased]\n"
)

_VERSION_HEADING_RE = re.compile(r"(?m)^## \[(?P<version>\d+\.\d+\.\d+)\][^\n]*$")
_UNRELEASED_HEADING_RE = re.compile(r"(?mi)^## \[Unreleased\][^\n]*$")
_ANY_RELEASE_HEADING_RE = re.compile(r"(?m)^## \[")
_SECTION_HEADING_RE = re.compile(r"(?m)^### ")


def bump_semver(version: str, kind: str = "patch") -> str:
    """Return ``version`` bumped by ``kind`` (``patch``, ``minor`` or ``major``)."""
    match = _SEMVER_RE.match(str(version or "").strip())
    if not match:
        raise ValueError(f"cannot bump non-semver version: {version!r}")
    if kind not in ("patch", "minor", "major"):
        raise ValueError(f"unknown bump kind: {kind!r}")
    major, minor, patch = (int(part) for part in match.groups())
    if kind == "patch":
        patch += 1
    elif kind == "minor":
        minor += 1
        patch = 0
    else:
        major += 1
        minor = 0
        patch = 0
    return f"{major}.{minor}.{patch}"


def bump_patch(version: str) -> str:
    """Backwards-compatible helper: patch bump (``0.1.0`` -> ``0.1.1``)."""
    return bump_semver(version, "patch")


def _canonical_section(section: Optional[str], bump_kind: str) -> str:
    if section is None:
        return _DEFAULT_SECTIONS.get(bump_kind, "Changed")
    wanted = str(section).strip().lower()
    for candidate in _SECTION_CHOICES:
        if candidate.lower() == wanted:
            return candidate
    raise ValueError(
        f"invalid changelog section {section!r} (expected {'|'.join(_SECTION_CHOICES)})"
    )


def _changelog_entry(summary: Optional[str], task: Optional[str], run: Optional[str]) -> str:
    text = " ".join(str(summary or "").split())
    refs = [ref for ref in (task, run) if ref]
    if not text:
        text = "Closed " + ", ".join(refs) if refs else "Session closure"
    elif refs and not any(ref in text for ref in refs):
        text = f"{text} ({', '.join(refs)})"
    return text


def _render_changelog(
    existing: Optional[str], version: str, date: str, section: str, entry: str
) -> Tuple[str, bool, bool]:
    """Return ``(text, created, changed)`` for a Keep a Changelog document."""
    bullet = f"- {entry}"
    if existing is None or not existing.strip():
        block = f"## [{version}] - {date}\n\n### {section}\n\n{bullet}\n"
        return _CHANGELOG_HEADER + "\n" + block, True, True

    text = existing.replace("\r\n", "\n").replace("\r", "\n")
    if not text.endswith("\n"):
        text += "\n"

    # Re-closing the same version is idempotent: never duplicate the entry.
    version_match = None
    for match in _VERSION_HEADING_RE.finditer(text):
        if match.group("version") == version:
            version_match = match
            break
    if version_match is not None:
        start = version_match.end()
        next_match = _ANY_RELEASE_HEADING_RE.search(text, start)
        end = next_match.start() if next_match else len(text)
        block = text[start:end]
        if bullet in block:
            return text, False, False
        section_re = re.compile(rf"(?m)^### {re.escape(section)}[^\n]*$")
        sec_match = section_re.search(block)
        if sec_match is not None:
            sec_start = sec_match.end()
            next_sec = _SECTION_HEADING_RE.search(block, sec_start)
            sec_end = next_sec.start() if next_sec else len(block)
            body = block[sec_start:sec_end].rstrip("\n")
            if body:
                new_block = (
                    block[:sec_start]
                    + body
                    + "\n"
                    + bullet
                    + "\n"
                    + block[sec_end:]
                )
            else:
                new_block = (
                    block[:sec_start] + "\n\n" + bullet + "\n" + block[sec_end:]
                )
        else:
            new_block = block.rstrip("\n") + f"\n\n### {section}\n\n{bullet}\n"
            if next_match is not None:
                new_block += "\n"
        return text[:start] + new_block + text[end:], False, True

    # New version: insert after Unreleased (or before the newest release heading).
    block = f"## [{version}] - {date}\n\n### {section}\n\n{bullet}\n\n"
    unreleased = _UNRELEASED_HEADING_RE.search(text)
    if unreleased is not None:
        next_heading = _ANY_RELEASE_HEADING_RE.search(text, unreleased.end())
        insert_at = next_heading.start() if next_heading is not None else len(text)
    else:
        first_heading = _ANY_RELEASE_HEADING_RE.search(text)
        insert_at = first_heading.start() if first_heading is not None else len(text)

    before = text[:insert_at]
    after = text[insert_at:]
    if before and not before.endswith("\n\n"):
        before = before.rstrip("\n") + "\n\n"
    if after and not after.startswith("## ["):
        after = "\n" + after.lstrip("\n")
    return before + block + after, False, True


def update_changelog(
    project_dir,
    version: str,
    *,
    section: str,
    entry: str,
    date: Optional[str] = None,
    dry_run: bool = False,
) -> Dict[str, Any]:
    """Insert ``version`` into the project ``CHANGELOG.md`` (Keep a Changelog)."""
    path = Path(project_dir) / CHANGELOG_NAME
    existing = path.read_text(encoding="utf-8") if path.is_file() else None
    new_text, created, changed = _render_changelog(
        existing, version, date or today_utc(), section, entry
    )
    written = False
    if changed and not dry_run:
        write_text_atomic(path, new_text)
        written = True
    return {
        "path": CHANGELOG_NAME,
        "created": created,
        "changed": changed,
        "written": written,
        "section": section,
        "version": version,
    }


def _record_id(kind: str, data: Dict[str, Any]) -> Optional[str]:
    return data.get(ID_FIELD[kind])


def _find(items, kind: str, wanted: str):
    for path, data in items:
        if _record_id(kind, data) == wanted:
            return path, data
    return None


def close_project(
    project_dir,
    *,
    engine,
    project_id: Optional[str] = None,
    task: Optional[str] = None,
    run: Optional[str] = None,
    state: str = "COMPLETED",
    summary: Optional[str] = None,
    next_step: Optional[str] = None,
    pending: Optional[List[str]] = None,
    bump: Optional[str] = None,
    bump_version: bool = True,
    section: Optional[str] = None,
    by: str = "agent",
    tags: Optional[List[str]] = None,
    dry_run: bool = False,
    idempotency_key: Optional[str] = None,
) -> Dict[str, Any]:
    """Close a task/session deterministically and return a ``se.close/1`` envelope.

    ``bump`` selects the project SemVer bump (``none|patch|minor|major``). When it
    is omitted, the default is ``patch`` only if a supplied TASK/RUN actually
    changes state (or for an ad-hoc session closure with no flows); re-closing an
    already closed flow is a no-op for versioning.

    Raises :class:`FileNotFoundError` when the project manifest is missing and
    :class:`ValueError` for invalid inputs (bad version, unknown RUN state, bad
    bump/section). Soft problems (a missing TASK/RUN id, an invalid record, an
    unconfirmed memory) are collected in ``errors`` and flip ``status`` to
    ``FAIL`` instead of raising; validation errors never mutate the project.
    """
    project_dir = Path(project_dir)
    manifest_path = project_dir / "PROJECT.json"
    if not manifest_path.is_file():
        raise FileNotFoundError(f"PROJECT.json not found in {project_dir}")
    if state not in _RUN_STATES:
        raise ValueError(f"invalid RUN state '{state}' (expected {'|'.join(_RUN_STATES)})")

    if bump is not None:
        requested_bump = str(bump).strip().lower()
        if requested_bump not in _BUMP_KINDS:
            raise ValueError(
                f"invalid bump kind '{bump}' (expected {'|'.join(_BUMP_KINDS)})"
            )
    elif not bump_version:
        requested_bump = "none"
    else:
        requested_bump = None  # auto: patch only when a flow changes (or ad-hoc)

    if section is not None:
        section = _canonical_section(section, requested_bump or "patch")

    schemas = load_schemas()
    manifest = load_json(manifest_path)
    project_id = project_id or manifest.get("project_id") or project_dir.name
    errors: List[str] = []
    actions: List[Dict[str, str]] = []
    manifest_valid = True

    # --- validate flows before writing anything (no partial closure on typos) ---
    task_target = None
    if task:
        items, _ = collection(project_dir, "task")
        target = _find(items, "task", task)
        if target is None:
            errors.append(f"task {task} not found")
        else:
            path, data = target
            if data.get("status") == "DONE":
                task_target = {"path": path, "changed": False, "data": data}
            else:
                updated = dict(data)
                updated["status"] = "DONE"
                updated["updated_at"] = now_utc()
                problems = validate(updated, schemas.get("task"))
                if problems:
                    errors.append(f"task {task} invalid after DONE: " + "; ".join(problems))
                else:
                    task_target = {"path": path, "changed": True, "data": updated}

    run_target = None
    if run:
        items, _ = collection(project_dir, "run")
        target = _find(items, "run", run)
        if target is None:
            errors.append(f"run {run} not found")
        else:
            path, data = target
            updated = dict(data)
            updated["state"] = state
            updated["updated_at"] = now_utc()
            if summary:
                recovery = dict(updated.get("recovery") or {})
                recovery["notes"] = summary
                updated["recovery"] = recovery
            changed = data.get("state") != state or (
                bool(summary) and (data.get("recovery") or {}).get("notes") != summary
            )
            if not changed:
                run_target = {"path": path, "changed": False, "data": data}
            else:
                problems = validate(updated, schemas.get("run"))
                if problems:
                    errors.append(f"run {run} invalid after {state}: " + "; ".join(problems))
                else:
                    run_target = {"path": path, "changed": True, "data": updated}

    flow_requested = bool(task or run)
    flow_changed = bool(
        (task_target and task_target["changed"]) or (run_target and run_target["changed"])
    )
    if requested_bump is None:
        bump_kind = "patch" if (not flow_requested or flow_changed) else "none"
        bump_reason = (
            "flow change"
            if flow_requested and flow_changed
            else ("adhoc closure" if not flow_requested else "no flow change")
        )
    else:
        bump_kind = requested_bump
        bump_reason = "explicit"

    # --- validate the version bump before mutating anything ---
    version_info: Dict[str, Any] = {
        "before": manifest.get("version"),
        "after": None,
        "bumped": False,
        "kind": bump_kind,
        "reason": bump_reason,
    }
    manifest_candidate = None
    if bump_kind != "none":
        try:
            after = bump_semver(manifest.get("version"), bump_kind)
        except ValueError as exc:
            errors.append(str(exc))
            after = None
        if after is not None:
            candidate = dict(manifest)
            candidate["version"] = after
            candidate["updated_at"] = now_utc()
            problems = validate(candidate, schemas.get("project"))
            if problems:
                manifest_valid = False
                errors.append("project manifest invalid after bump: " + "; ".join(problems))
            else:
                version_info.update({"after": after, "bumped": True})
                manifest_candidate = candidate

    topic_key = f"session-close:{project_id}:{task or run or 'adhoc'}"
    memory_info: Dict[str, Any] = {
        "memory_id": None,
        "status": None,
        "confirmed": False,
        "topic_key": topic_key,
    }
    changelog_info: Dict[str, Any] = {
        "path": CHANGELOG_NAME,
        "created": False,
        "changed": False,
        "written": False,
        "section": None,
        "version": None,
    }

    if errors:
        reconcile = reconcile_project(project_dir)
        return {
            "schema": SCHEMA,
            "project_id": project_id,
            "status": "FAIL",
            "dry_run": dry_run,
            "version": version_info,
            "changelog": changelog_info,
            "flows": {"task": None, "run": None},
            "documentation": {
                "reconcile": {
                    "status": reconcile.get("status"),
                    "summary": reconcile.get("summary"),
                },
                "manifest_valid": manifest_valid,
            },
            "memory": memory_info,
            "actions": actions,
            "errors": errors,
        }

    # --- writes (or plan, on dry-run) ---
    if version_info["bumped"]:
        if not dry_run and manifest_candidate is not None:
            write_json_atomic(manifest_path, manifest_candidate)
            manifest = manifest_candidate
        actions.append(
            {
                "action": "version.bump",
                "value": f"{version_info['before']} -> {version_info['after']} ({bump_kind})",
            }
        )

    task_info = None
    if task_target is not None:
        task_info = {"id": task, "status": "DONE", "written": False}
        if task_target["changed"]:
            if not dry_run:
                write_json_atomic(task_target["path"], task_target["data"])
                task_info["written"] = True
            actions.append({"action": "task.close", "value": task})

    run_info = None
    if run_target is not None:
        run_info = {"id": run, "state": state, "written": False}
        if run_target["changed"]:
            if not dry_run:
                write_json_atomic(run_target["path"], run_target["data"])
                run_info["written"] = True
            actions.append({"action": "run.close", "value": f"{run} -> {state}"})

    if version_info["bumped"]:
        section_name = _canonical_section(section, bump_kind)
        entry = _changelog_entry(summary, task, run)
        changelog_info = update_changelog(
            project_dir,
            version_info["after"],
            section=section_name,
            entry=entry,
            dry_run=dry_run,
        )
        if changelog_info["changed"]:
            actions.append(
                {
                    "action": "changelog.update",
                    "value": f"{CHANGELOG_NAME} ({section_name})",
                }
            )

    # --- docs: read-only drift audit (reports honesty, never assumes it) ---
    reconcile = reconcile_project(project_dir)

    # --- memories: one compact, topic-keyed session record + confirmation ---
    content = {
        "summary": summary or f"Closed {project_id}" + (f" ({task})" if task else ""),
        "closed": {
            "task": task,
            "run": run,
            "version": (
                {
                    "before": version_info["before"],
                    "after": version_info["after"],
                    "kind": version_info["kind"],
                }
                if version_info["bumped"]
                else None
            ),
            "changelog": changelog_info["path"] if version_info["bumped"] else None,
        },
        "verification": {
            "reconcile": reconcile.get("status"),
            "manifest_valid": manifest_valid,
        },
        "pending": pending or [],
        "next": next_step,
    }
    if dry_run:
        actions.append({"action": "memory.persist", "value": "(dry-run)"})
    else:
        try:
            resolved = project_dir.resolve()
            result = engine.add(
                project_id=project_id,
                type="session",
                content=content,
                author=by or "agent",
                scope="project",
                tags=tags,
                source="cli",
                topic_key=topic_key,
                project_dir=resolved,
                idempotency_key=idempotency_key,
            )
            memory_info.update(
                {"memory_id": result.get("memory_id"), "status": result.get("status")}
            )
            query = engine.query(
                project_id=project_id,
                types=["session"],
                project_dir=resolved,
                limit=50,
            )
            found = {m.get("memory_id") for m in query.get("memories", [])}
            memory_info["confirmed"] = memory_info["memory_id"] in found
            if not memory_info["confirmed"]:
                errors.append("closure memory not confirmed by query")
            actions.append({"action": "memory.persist", "value": str(memory_info["memory_id"])})
        except Exception as exc:  # noqa: BLE001 - surfaced, never silent
            errors.append(f"memory persist failed: {exc}")

    status = "PASS" if not errors else "FAIL"
    return {
        "schema": SCHEMA,
        "project_id": project_id,
        "status": status,
        "dry_run": dry_run,
        "version": version_info,
        "changelog": changelog_info,
        "flows": {"task": task_info, "run": run_info},
        "documentation": {
            "reconcile": {"status": reconcile.get("status"), "summary": reconcile.get("summary")},
            "manifest_valid": manifest_valid,
        },
        "memory": memory_info,
        "actions": actions,
        "errors": errors,
    }
