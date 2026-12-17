"""Per-node TASK/EVD/ART/EXR emission for orchestrated workflows (AEO Phase 2 / REQ-0017).

Bridges ``OrchestrationEngine`` node completion with the canonical project
record layer (``tasks/``, ``evidence/``, ``artifacts/``, ``execution_receipts/``),
validating every emitted record against its JSON Schema.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Dict, Optional

from ..artifacts import read_manifest
from ..paths import load_json, now_utc


_TASK_ID_RE = re.compile(r"^TASK-\d{4}$")


def _resolve_task_id(node: Dict[str, Any]) -> Optional[str]:
    inputs = node.get("inputs") or {}
    candidate = inputs.get("task_id")
    if isinstance(candidate, str) and _TASK_ID_RE.match(candidate.strip().upper()):
        return candidate.strip().upper()
    node_id = str(node.get("node_id") or "").strip().upper()
    if _TASK_ID_RE.match(node_id):
        return node_id
    return None


def _next_receipt_id(project_dir: Path) -> str:
    receipts_dir = project_dir / "execution_receipts"
    highest = 0
    if receipts_dir.exists():
        for path in receipts_dir.glob("EXR-*.json"):
            try:
                num = int(path.stem.split("-")[1])
            except (IndexError, ValueError):
                continue
            if num > highest:
                highest = num
    return f"EXR-{highest + 1:04d}"


def emit_node_execution_records(
    project_dir: Path,
    *,
    workflow_id: str,
    execution_id: str,
    node: Dict[str, Any],
    node_result: Dict[str, Any],
) -> Dict[str, Any]:
    """Update the node's TASK (if present) and emit EVD, ART, and EXR records.

    Returns a summary dict with emitted record IDs and task status.
    """
    from ..commands import (
        _create_deliverable_artifact,
        _create_execution_evidence,
        _update_task_status,
        _write_execution_receipt,
    )

    project_path = Path(project_dir)
    manifest = read_manifest(project_path)
    task_id = _resolve_task_id(node)
    status = str(node_result.get("status", "COMPLETED")).upper()
    passed = status == "COMPLETED"

    task_path = (project_path / "tasks" / f"{task_id}.json") if task_id else None
    if task_path and task_path.exists():
        task_record = load_json(task_path)
    else:
        task_record = {
            "id": task_id or "TASK-0000",
            "title": str((node.get("inputs") or {}).get("title") or node.get("node_id") or "node"),
            "related_requirements": [],
            "authorized_actions": [],
        }

    evd_result = "PASS" if passed else "FAIL"
    detail = (
        f"Workflow {workflow_id} ({execution_id}) node {node.get('node_id')} "
        f"executed by {node.get('agent')} with status {status}"
    )

    evidence = _create_execution_evidence(project_path, task_record, evd_result, detail=detail)
    evidence_id = evidence.get("id") if isinstance(evidence, dict) and "id" in evidence else None

    artifact_id = None
    if passed:
        artifact = _create_deliverable_artifact(project_path, task_record)
        if isinstance(artifact, dict) and "artifact_id" in artifact:
            artifact_id = artifact["artifact_id"]

    receipt_id = _next_receipt_id(project_path)
    receipt = {
        "schema_version": "1",
        "receipt_id": receipt_id,
        "task_id": task_record["id"],
        "project_id": manifest.get("project_id", ""),
        "workflow_id": workflow_id,
        "execution_id": execution_id,
        "node_id": node.get("node_id"),
        "executed_at": now_utc(),
        "executed_by": node.get("agent") or manifest.get("owner") or "system",
        "evidence_ids": [evidence_id] if evidence_id else [],
        "artifact_ids": [artifact_id] if artifact_id else [],
        "authorized_actions": task_record.get("authorized_actions") or [],
        "result": evd_result,
        "effect": None,
    }
    _write_execution_receipt(project_path, receipt)

    updated_task_status = None
    if task_path and task_path.exists():
        new_status = "DONE" if passed else "BLOCKED"
        upd = _update_task_status(
            project_path,
            task_record,
            new_status,
            evidence_ids=[evidence_id] if evidence_id else None,
            artifact_ids=[artifact_id] if artifact_id else None,
            reason=node_result.get("error") if not passed else None,
        )
        if isinstance(upd, dict) and "task" in upd:
            updated_task_status = upd["task"].get("status")

    return {
        "task_id": task_id,
        "task_status": updated_task_status,
        "evidence_id": evidence_id,
        "artifact_id": artifact_id,
        "receipt_id": receipt_id,
    }


def _resolve_candidate_hash(project_dir: Path, seed: str) -> str:
    """Return current git HEAD hash if inside a git repo, else a deterministic SHA-256."""
    import hashlib
    import subprocess

    try:
        proc = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=str(project_dir),
            capture_output=True,
            text=True,
            timeout=5,
        )
        candidate = (proc.stdout or "").strip().lower()
        if proc.returncode == 0 and re.fullmatch(r"[0-9a-f]{7,64}", candidate):
            return candidate
    except Exception:
        pass
    return hashlib.sha256(seed.encode("utf-8")).hexdigest()[:40]


def emit_workflow_rdd(
    project_dir: Path,
    *,
    workflow_id: str,
    execution_id: str,
    evidence_ids: list[str],
    reviewer: str = "shema-ai-qa",
    candidate_ref: Optional[str] = None,
    candidate_hash: Optional[str] = None,
) -> Dict[str, Any]:
    """Synthesize a schema-valid ``RDD-NNNN.json`` review receipt from emitted EVDs.

    Status is always ``REVIEW`` (never self-approved) and ``verdict`` is derived
    strictly from the underlying EVD files (matching ``ceremony.py`` fail-closed
    rules: ``PASS`` requires every referenced EVD to have ``result == "PASS"``).
    """
    from ..artifacts import collection, next_id, write_artifact
    from ..paths import repo_root
    from ..schemas import load_schemas, validate

    project_path = Path(project_dir)
    manifest = read_manifest(project_path)
    project_id = manifest.get("project_id", "")

    evd_entries = []
    results_seen = set()
    for evd_id in evidence_ids:
        evd_path = project_path / "evidence" / f"{evd_id}.json"
        if not evd_path.exists():
            continue
        evd_data = load_json(evd_path)
        evd_result = str(evd_data.get("result", "INFO")).upper()
        if evd_result not in {"PASS", "PARTIAL", "BLOCKED", "FAIL", "INFO"}:
            evd_result = "INFO"
        results_seen.add(evd_result)
        evd_entries.append({
            "id": evd_id,
            "claim": str(evd_data.get("title") or f"Evidence {evd_id}"),
            "result": evd_result,
            "path": f"evidence/{evd_id}.json",
        })

    if not evd_entries:
        raise ValueError("Cannot emit RDD without at least one persisted EVD record")

    if "FAIL" in results_seen:
        verdict = "FAIL"
    elif "BLOCKED" in results_seen:
        verdict = "BLOCKED"
    elif results_seen == {"PASS"}:
        verdict = "PASS"
    else:
        verdict = "PARTIAL"

    existing_rdds, _ = collection(project_path, "rdd")
    rdd_id = next_id("rdd", existing_rdds)
    now = now_utc()
    ref = candidate_ref or f"{workflow_id}/{execution_id}"
    resolved_hash = candidate_hash or _resolve_candidate_hash(
        project_path, f"{project_id}:{workflow_id}:{execution_id}"
    )

    rdd: Dict[str, Any] = {
        "schema_version": "1",
        "rdd_id": rdd_id,
        "project_id": project_id,
        "title": f"Workflow {workflow_id} ({execution_id}) review receipt",
        "version": "1.0.0",
        "status": "REVIEW",
        "candidate": {
            "kind": "worktree",
            "ref": ref,
            "hash": resolved_hash,
            "captured_at": now,
        },
        "verdict": verdict,
        "evidence": evd_entries,
        "reviewer": reviewer,
        "reviewed_at": now,
        "created_at": now,
        "updated_at": now,
    }

    schemas = load_schemas(repo_root())
    errors = validate(rdd, schemas["rdd"])
    if errors:
        raise ValueError(f"RDD validation failed: {'; '.join(errors)}")

    write_artifact(project_path, "rdd", rdd)
    return rdd
