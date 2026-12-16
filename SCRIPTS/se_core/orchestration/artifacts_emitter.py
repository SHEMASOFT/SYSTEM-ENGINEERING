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
