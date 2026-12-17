"""Deterministic Plan -> Workflow DAG compiler (AEO Phase 2 / REQ-0017).

Compiles an ``se.plan/1`` envelope (or a project's canonical TASK set) into a
schema-valid ``workflow.schema.json`` DAG with explicit dependency edges,
topological execution waves, retry/timeout policies, and agent role bindings.
"""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from ..artifacts import collection, read_manifest
from ..paths import now_utc, repo_root, write_json_atomic
from ..schemas import load_schemas, validate
from .engine import OrchestrationEngine


DEFAULT_AGENT_BY_TASK_TYPE: Dict[str, str] = {
    "architecture": "shema-ai-architect",
    "design": "shema-ai-architect",
    "security": "shema-ai-security",
    "audit": "shema-ai-security",
    "qa": "shema-ai-qa",
    "test": "shema-ai-qa",
    "testing": "shema-ai-qa",
    "verification": "shema-ai-qa",
    "devops": "shema-ai-devops",
    "ops": "shema-ai-devops",
    "release": "shema-ai-devops",
    "infra": "shema-ai-devops",
    "docs": "shema-ai-docs",
    "documentation": "shema-ai-docs",
    "research": "shema-ai-research",
    "implementation": "shema-ai-implementer",
    "feature": "shema-ai-implementer",
    "bugfix": "shema-ai-implementer",
    "chore": "shema-ai-implementer",
}


def _task_id_to_node_id(task_id: str) -> str:
    return str(task_id).strip().lower()


def _next_workflow_id(project_dir: Path) -> str:
    wf_dir = project_dir / "workflows"
    highest = 0
    if wf_dir.exists():
        for path in wf_dir.glob("WF-*.json"):
            try:
                num = int(path.stem.split("-")[1])
            except (IndexError, ValueError):
                continue
            if num > highest:
                highest = num
    return f"WF-{highest + 1:04d}"


def _resolve_agent_for_step(
    step: Dict[str, Any],
    agent_map: Optional[Dict[str, str]] = None,
) -> str:
    task_id = str(step.get("task_id", ""))
    task_type = str(step.get("type", "")).strip().lower()
    if agent_map:
        if task_id in agent_map:
            return agent_map[task_id]
        if task_type in agent_map:
            return agent_map[task_type]
    return DEFAULT_AGENT_BY_TASK_TYPE.get(task_type, "shema-ai-implementer")


def compile_plan_to_workflow(
    plan: Dict[str, Any],
    *,
    workflow_id: str = "WF-0001",
    name: Optional[str] = None,
    version: str = "1.0.0",
    execution_mode: str = "internal",
    parallel: bool = True,
    pause_on_manual_gate: bool = True,
    emit_artifacts: bool = True,
    default_timeout_seconds: int = 300,
    default_retry_policy: Optional[Dict[str, int]] = None,
    agent_map: Optional[Dict[str, str]] = None,
    gate_map: Optional[Dict[str, str]] = None,
    author: str = "se-compiler",
    code_root: Optional[Path] = None,
) -> Dict[str, Any]:
    """Compile a ``se.plan/1`` dict into a validated ``workflow.schema.json`` DAG.

    Raises ``ValueError`` if the plan is cyclic, has no steps, or fails schema
    validation.
    """
    if not isinstance(plan, dict):
        raise ValueError("plan must be a dict")

    deps_block = plan.get("dependencies") or {}
    if deps_block.get("acyclic") is False:
        raise ValueError("Cannot compile cyclic plan into workflow DAG")

    steps = plan.get("steps") or []
    if not steps:
        raise ValueError("Cannot compile plan with zero steps")

    project_id = str(plan.get("project_id") or "").strip()
    if not project_id:
        raise ValueError("plan is missing project_id")

    retry_policy = dict(default_retry_policy or {"max_retries": 1, "backoff_seconds": 1})
    sorted_steps = sorted(steps, key=lambda s: (int(s.get("order", 0)), str(s.get("task_id", ""))))
    known_task_ids = {str(s["task_id"]) for s in sorted_steps if s.get("task_id")}

    nodes: List[Dict[str, Any]] = []
    edges_set: set[Tuple[str, str]] = set()
    adj: Dict[str, List[str]] = defaultdict(list)

    for step in sorted_steps:
        task_id = str(step["task_id"])
        node_id = _task_id_to_node_id(task_id)
        raw_deps = [str(d) for d in (step.get("dependencies") or []) if str(d) in known_task_ids]
        dep_node_ids = sorted({_task_id_to_node_id(d) for d in raw_deps if d != task_id})

        inputs: Dict[str, str] = {
            "task_id": task_id,
            "title": str(step.get("title", task_id)),
        }
        for dep_nid in dep_node_ids:
            inputs[f"dep_{dep_nid.replace('-', '_')}"] = f"context:out_{dep_nid.replace('-', '_')}"
            edges_set.add((dep_nid, node_id))

        outputs: Dict[str, str] = {
            "result": f"context:out_{node_id.replace('-', '_')}",
        }

        node: Dict[str, Any] = {
            "node_id": node_id,
            "agent": _resolve_agent_for_step(step, agent_map),
            "action": f"execute:{task_id}",
            "inputs": inputs,
            "outputs": outputs,
            "timeout_seconds": int(default_timeout_seconds),
            "retry_policy": dict(retry_policy),
            "auto_resolve_refs": True,
        }
        if dep_node_ids:
            node["depends_on"] = dep_node_ids
        if gate_map:
            gate = gate_map.get(task_id) or gate_map.get(node_id)
            if gate:
                node["gate"] = gate

        nodes.append(node)

    # Include any explicit edges declared in plan["dependencies"]["edges"]
    for edge in deps_block.get("edges") or []:
        if isinstance(edge, (list, tuple)) and len(edge) == 2:
            src_tid, dst_tid = str(edge[0]), str(edge[1])
            if src_tid in known_task_ids and dst_tid in known_task_ids and src_tid != dst_tid:
                edges_set.add((_task_id_to_node_id(src_tid), _task_id_to_node_id(dst_tid)))

    # Optional CodeGraph conflict-avoidance edges for parallel wave safety
    codegraph_conflict_edges: List[Dict[str, Any]] = []
    if code_root is not None:
        from ..codegraph import build_project_graph, detect_module_conflicts

        task_modules: Dict[str, List[str]] = {}
        order_index = {n["node_id"]: idx for idx, n in enumerate(nodes)}
        for step in sorted_steps:
            nid = _task_id_to_node_id(str(step["task_id"]))
            mods = list(step.get("target_files") or []) + list(step.get("focus_modules") or [])
            if mods:
                task_modules[nid] = [str(m) for m in mods]
        if len(task_modules) > 1:
            cg = build_project_graph(code_root)
            for conflict in detect_module_conflicts(cg, task_modules):
                a, b = conflict["node_a"], conflict["node_b"]
                src, dst = (a, b) if order_index.get(a, 0) < order_index.get(b, 0) else (b, a)
                if (dst, src) not in edges_set and (src, dst) not in edges_set:
                    edges_set.add((src, dst))
                    codegraph_conflict_edges.append({
                        "from": src,
                        "to": dst,
                        "shared_modules": conflict["shared_modules"],
                    })

    edges = [{"from": src, "to": dst} for src, dst in sorted(edges_set)]
    for edge in edges:
        adj[edge["from"]].append(edge["to"])

    execution_order = [n["node_id"] for n in nodes]
    waves = OrchestrationEngine._compute_waves(execution_order, adj)

    now = now_utc()
    workflow_name = name or str(plan.get("objective") or f"Compiled Plan {workflow_id}")
    workflow: Dict[str, Any] = {
        "schema_version": "1",
        "workflow_id": workflow_id,
        "project_id": project_id,
        "name": workflow_name,
        "version": version,
        "status": "READY",
        "description": f"Compiled deterministically from plan ({len(nodes)} nodes, {len(waves)} waves).",
        "nodes": nodes,
        "edges": edges,
        "created_at": now,
        "updated_at": now,
        "author": author,
        "execution_mode": execution_mode,
        "metadata": {
            "compiled_from_plan": True,
            "plan_contract": plan.get("contract", "se.plan/1"),
            "plan_status": plan.get("status", "PASS"),
            "waves": waves,
            "wave_count": len(waves),
            "parallel": bool(parallel),
            "pause_on_manual_gate": bool(pause_on_manual_gate),
            "emit_artifacts": bool(emit_artifacts),
            "codegraph_conflict_edges": codegraph_conflict_edges,
        },
    }

    schemas = load_schemas(repo_root())
    errors = validate(workflow, schemas.get("workflow", {}))
    if errors:
        raise ValueError(f"Compiled workflow failed schema validation: {errors}")

    return workflow


def save_compiled_workflow(workflow: Dict[str, Any], project_dir: Path) -> Path:
    """Persist a compiled workflow under ``<project_dir>/workflows/<WF-NNNN>.json``."""
    project_path = Path(project_dir)
    wf_dir = project_path / "workflows"
    wf_dir.mkdir(parents=True, exist_ok=True)

    wf = dict(workflow)
    if not wf.get("workflow_id"):
        wf["workflow_id"] = _next_workflow_id(project_path)

    schemas = load_schemas(repo_root())
    errors = validate(wf, schemas.get("workflow", {}))
    if errors:
        raise ValueError(f"Workflow validation failed: {errors}")

    target = wf_dir / f"{wf['workflow_id']}.json"
    write_json_atomic(target, wf)
    return target


def compile_project_plan(
    project_dir: Path,
    *,
    workflow_id: Optional[str] = None,
    save: bool = True,
    **kwargs: Any,
) -> Tuple[Dict[str, Any], Optional[Path]]:
    """Build a deterministic topological plan from ``<project_dir>/tasks`` and compile it."""
    from ..commands import _plan_topological

    project_path = Path(project_dir)
    manifest = read_manifest(project_path)
    project_id = manifest.get("project_id")
    if not project_id:
        raise ValueError(f"No project_id found in {project_path}/PROJECT.json")

    tasks_raw, _ = collection(project_path, "task")
    task_data = [d for _, d in tasks_raw]
    if not task_data:
        raise ValueError(f"No tasks found in {project_path}/tasks")

    ordered_ids, acyclic, edges = _plan_topological(task_data)
    if not acyclic:
        raise ValueError("Task dependency graph contains cycles")

    by_id = {d["id"]: d for d in task_data if isinstance(d, dict) and d.get("id")}
    steps = []
    for idx, tid in enumerate(ordered_ids, start=1):
        task = by_id[tid]
        steps.append({
            "order": idx,
            "task_id": tid,
            "title": task.get("title", tid),
            "type": task.get("type", "implementation"),
            "status": task.get("status", "READY"),
            "dependencies": list(task.get("dependencies") or []),
            "related_requirements": list(task.get("related_requirements") or []),
        })

    plan = {
        "contract": "se.plan/1",
        "operation": "plan",
        "status": "PASS",
        "objective": manifest.get("name") or f"Execute {project_id}",
        "project_id": project_id,
        "steps": steps,
        "dependencies": {
            "acyclic": acyclic,
            "edges": [list(e) for e in edges],
        },
    }

    wf_id = workflow_id or _next_workflow_id(project_path)
    workflow = compile_plan_to_workflow(plan, workflow_id=wf_id, **kwargs)
    saved_path = save_compiled_workflow(workflow, project_path) if save else None
    return workflow, saved_path
