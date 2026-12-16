"""Orchestration service facade for CLI, MCP, and SE-CONSOLE (AEO Phase 3 / REQ-0018)."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from ..artifacts import read_manifest
from ..orchestration.checkpoint import CheckpointManager
from ..orchestration.compiler import compile_project_plan
from ..orchestration.engine import OrchestrationEngine
from ..paths import load_json, repo_root
from ..state import get_state_store


def plan_and_compile(
    project_dir: Path,
    *,
    workflow_id: Optional[str] = None,
    save: bool = True,
    **kwargs: Any,
) -> Tuple[Dict[str, Any], Optional[Path]]:
    """Compile a project's canonical tasks into a validated workflow DAG."""
    return compile_project_plan(Path(project_dir), workflow_id=workflow_id, save=save, **kwargs)


def execute_workflow(
    project_dir: Path,
    workflow_id: str,
    *,
    dry_run: bool = False,
    resume_from_checkpoint: Optional[str] = None,
    parallel: Optional[bool] = None,
    pause_on_manual_gate: Optional[bool] = None,
    emit_artifacts: Optional[bool] = None,
) -> Dict[str, Any]:
    """Execute a workflow on a managed or external project workspace."""
    proj = Path(project_dir).resolve()
    manifest = read_manifest(proj)
    project_id = manifest.get("project_id")
    if not project_id:
        raise ValueError(f"No project_id found in {proj}/PROJECT.json")

    engine = OrchestrationEngine(root=repo_root())
    return engine.execute(
        workflow_id=workflow_id,
        project_id=project_id,
        dry_run=dry_run,
        resume_from_checkpoint=resume_from_checkpoint,
        project_dir=proj,
        parallel=parallel,
        pause_on_manual_gate=pause_on_manual_gate,
        emit_artifacts=emit_artifacts,
    )


def inspect_project_orchestration(project_dir: Path) -> Dict[str, Any]:
    """Read-only orchestration snapshot (workflows, waves, checkpoints, HARs, telemetry).

    Works identically for managed projects under ``PROJECTS/`` and external
    workspaces (e.g. ``DOCS/initiatives/AEO``).
    """
    proj = Path(project_dir).resolve()
    manifest = read_manifest(proj) if (proj / "PROJECT.json").exists() else {}
    project_id = manifest.get("project_id") or proj.name

    # 1. Workflows + compiled waves
    workflows: List[Dict[str, Any]] = []
    wf_dir = proj / "workflows"
    if wf_dir.exists():
        for wf_file in sorted(wf_dir.glob("WF-*.json")):
            try:
                wf = load_json(wf_file)
            except Exception:
                continue
            meta = wf.get("metadata") or {}
            workflows.append({
                "workflow_id": wf.get("workflow_id", wf_file.stem),
                "name": wf.get("name", ""),
                "status": wf.get("status", "UNKNOWN"),
                "node_count": len(wf.get("nodes") or []),
                "edge_count": len(wf.get("edges") or []),
                "waves": meta.get("waves") or [],
                "parallel": bool(meta.get("parallel", False)),
                "pause_on_manual_gate": bool(meta.get("pause_on_manual_gate", False)),
                "compiled_from_plan": bool(meta.get("compiled_from_plan", False)),
                "updated_at": wf.get("updated_at"),
            })

    # 2. Checkpoints (read-only; do not create directories if absent)
    checkpoints: List[Dict[str, Any]] = []
    cp_dir = proj / ".workflows" / "checkpoints"
    if cp_dir.exists():
        cm = CheckpointManager(proj)
        for summary in cm.list_checkpoints():
            full = cm.load(summary["checkpoint_id"]) or {}
            checkpoints.append({
                **summary,
                "har_id": full.get("har_id"),
                "gate_results": full.get("gate_results") or {},
            })

    # 3. HARs from SQLiteStore (only if state DB exists)
    hars: List[Dict[str, Any]] = []
    db_candidates = [proj / ".se" / "state.db", proj / "state.db"]
    if any(p.exists() for p in db_candidates):
        try:
            with get_state_store(proj) as store:
                for har in store.list_hars(project_id):
                    hars.append({
                        "har_id": har.get("har_id"),
                        "state": har.get("state"),
                        "requested_action": har.get("requested_action"),
                        "conditions": har.get("conditions") or [],
                        "created_at": har.get("created_at"),
                        "answered_at": har.get("answered_at"),
                        "resume": har.get("resume") or {},
                    })
        except Exception:
            pass

    # 4. Execution receipts summary
    receipts_count = 0
    exr_dir = proj / "execution_receipts"
    if exr_dir.exists():
        receipts_count = len(list(exr_dir.glob("EXR-*.json")))

    return {
        "project_id": project_id,
        "project_dir": str(proj),
        "workflows": workflows,
        "checkpoints": checkpoints,
        "hars": hars,
        "summary": {
            "workflow_count": len(workflows),
            "checkpoint_count": len(checkpoints),
            "paused_checkpoints": sum(1 for c in checkpoints if c.get("status") == "PAUSED"),
            "open_hars": sum(1 for h in hars if h.get("state") == "OPEN"),
            "total_hars": len(hars),
            "execution_receipts": receipts_count,
        },
    }
