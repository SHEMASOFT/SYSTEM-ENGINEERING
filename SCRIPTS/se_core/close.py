"""Deterministic, idempotent task/session closure (``se.close/1``).

One call updates the four completion surfaces a SE task leaves behind, without
re-reading the repository into a model context:

* **versioning** - bump the project manifest ``version`` patch (cheap, one JSON
  field; never the Master System ``VERSION``, which stays under
  ``release_master.py`` governance);
* **flows** - close a ``RUN`` and/or mark a ``TASK`` ``DONE`` when ids are given
  (lifecycle transitions and workflow advancement stay explicit: ``se transition``
  / ``se orchestrate``, never bypassed here);
* **docs** - run the read-only ``se.reconcile/1`` drift audit so the closure
  reports documentation honesty instead of assuming it;
* **memories** - persist one compact ``session`` memory (topic-keyed so a re-close
  of the same task revises instead of duplicating) and confirm it is queryable.

Every mutation is a deterministic JSON write validated against its schema. The
model's only job is to supply the short payload and fire the command; the heavy
lifting (counts, hashes, drift) is computed by code, which is what keeps closure
cheap in tokens.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Dict, List, Optional

from .artifacts import ID_FIELD, collection
from .paths import load_json, now_utc, write_json_atomic
from .reconcile import reconcile_project
from .schemas import load_schemas, validate

SCHEMA = "se.close/1"

_RUN_STATES = ("COMPLETED", "FAILED", "BLOCKED", "CANCELLED")
_SEMVER_RE = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")


def bump_patch(version: str) -> str:
    """Return ``version`` with the patch component incremented (``0.1.0`` -> ``0.1.1``)."""
    match = _SEMVER_RE.match(str(version or "").strip())
    if not match:
        raise ValueError(f"cannot bump non-semver version: {version!r}")
    major, minor, patch = (int(part) for part in match.groups())
    return f"{major}.{minor}.{patch + 1}"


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
    bump_version: bool = True,
    by: str = "agent",
    tags: Optional[List[str]] = None,
    dry_run: bool = False,
    idempotency_key: Optional[str] = None,
) -> Dict[str, Any]:
    """Close a task/session deterministically and return a ``se.close/1`` envelope.

    Raises :class:`FileNotFoundError` when the project manifest is missing and
    :class:`ValueError` for invalid inputs (bad version, unknown RUN state).
    Soft problems (a missing TASK/RUN id, a memory that cannot be confirmed) are
    collected in ``errors`` and flip ``status`` to ``FAIL`` instead of raising.
    """
    project_dir = Path(project_dir)
    manifest_path = project_dir / "PROJECT.json"
    if not manifest_path.is_file():
        raise FileNotFoundError(f"PROJECT.json not found in {project_dir}")
    if state not in _RUN_STATES:
        raise ValueError(f"invalid RUN state '{state}' (expected {'|'.join(_RUN_STATES)})")

    schemas = load_schemas()
    manifest = load_json(manifest_path)
    project_id = project_id or manifest.get("project_id") or project_dir.name
    errors: List[str] = []
    actions: List[Dict[str, str]] = []

    # --- versioning: project manifest patch bump (never the Master System VERSION) ---
    version_info: Dict[str, Any] = {
        "before": manifest.get("version"),
        "after": None,
        "bumped": False,
    }
    if bump_version:
        try:
            after = bump_patch(manifest.get("version"))
        except ValueError as exc:
            errors.append(str(exc))
            after = None
        if after is not None:
            version_info.update({"after": after, "bumped": True})
            candidate = dict(manifest)
            candidate["version"] = after
            candidate["updated_at"] = now_utc()
            problems = validate(candidate, schemas.get("project"))
            if problems:
                errors.append("project manifest invalid after bump: " + "; ".join(problems))
            elif dry_run:
                actions.append({"action": "version.bump", "value": f"{version_info['before']} -> {after}"})
            else:
                write_json_atomic(manifest_path, candidate)
                manifest = candidate
                actions.append({"action": "version.bump", "value": f"{version_info['before']} -> {after}"})

    # --- flows: TASK -> DONE and/or RUN -> final state ---
    task_info = None
    if task:
        items, _ = collection(project_dir, "task")
        target = _find(items, "task", task)
        if target is None:
            errors.append(f"task {task} not found")
        else:
            path, data = target
            updated = dict(data)
            updated["status"] = "DONE"
            updated["updated_at"] = now_utc()
            problems = validate(updated, schemas.get("task"))
            if problems:
                errors.append(f"task {task} invalid after DONE: " + "; ".join(problems))
            elif dry_run:
                task_info = {"id": task, "status": "DONE", "written": False}
                actions.append({"action": "task.close", "value": task})
            else:
                write_json_atomic(path, updated)
                task_info = {"id": task, "status": "DONE", "written": True}
                actions.append({"action": "task.close", "value": task})

    run_info = None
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
            problems = validate(updated, schemas.get("run"))
            if problems:
                errors.append(f"run {run} invalid after {state}: " + "; ".join(problems))
            elif dry_run:
                run_info = {"id": run, "state": state, "written": False}
                actions.append({"action": "run.close", "value": f"{run} -> {state}"})
            else:
                write_json_atomic(path, updated)
                run_info = {"id": run, "state": state, "written": True}
                actions.append({"action": "run.close", "value": f"{run} -> {state}"})

    # --- docs: read-only drift audit (reports honesty, never assumes it) ---
    reconcile = reconcile_project(project_dir)

    # --- memories: one compact, topic-keyed session record + confirmation ---
    topic_key = f"session-close:{project_id}:{task or run or 'adhoc'}"
    content = {
        "summary": summary or f"Closed {project_id}" + (f" ({task})" if task else ""),
        "closed": {
            "task": task,
            "run": run,
            "version": (
                {"before": version_info["before"], "after": version_info["after"]}
                if version_info["bumped"]
                else None
            ),
        },
        "verification": {
            "reconcile": reconcile.get("status"),
            "manifest_valid": not errors,
        },
        "pending": pending or [],
        "next": next_step,
    }
    memory_info: Dict[str, Any] = {"memory_id": None, "status": None, "confirmed": False, "topic_key": topic_key}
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
        "flows": {"task": task_info, "run": run_info},
        "documentation": {
            "reconcile": {"status": reconcile.get("status"), "summary": reconcile.get("summary")},
            "manifest_valid": not errors,
        },
        "memory": memory_info,
        "actions": actions,
        "errors": errors,
    }