"""Orchestration Engine for SYSTEM-ENGINEERING.

Deterministic workflow execution engine with:
- DAG-based topological execution
- Gate evaluation integration
- Context passing between nodes
- Agent assignment and execution via AgentRunner
- Retry policies and error handling
"""

from __future__ import annotations

import inspect
import json
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as FuturesTimeoutError
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple
from dataclasses import dataclass, asdict
from collections import deque, defaultdict

from ..paths import repo_root, now_utc, load_json
from ..schemas import load_schemas, validate
from ..gates import evaluate_gate, load_gate_model
from ..artifacts import read_manifest, resolve_project_dir
from ..memory.engine import MemoryEngine
from ..agents.runner import AgentRunner
from ..ceremony import check_project_ceremony
from .schemas import load_workflow_schema, load_execution_schema
from .checkpoint import CheckpointManager
from .context_envelope import aggregate_envelope_metrics, build_context_envelope
from .artifacts_emitter import emit_node_execution_records


@dataclass
class NodeState:
    """Runtime state of a workflow node."""
    node_id: str
    status: str  # PENDING, RUNNING, COMPLETED, FAILED, SKIPPED
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    outputs: Dict[str, Any] = None
    error: Optional[str] = None
    retry_count: int = 0
    gate_results: Dict[str, Any] = None

    def __post_init__(self):
        if self.outputs is None:
            self.outputs = {}
        if self.gate_results is None:
            self.gate_results = {}


def _checkpoint_node_snapshot(node_states: Dict[str, Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """Return only the nodes that actually ran (COMPLETED/FAILED/SIMULATED).

    PENDING and RUNNING nodes are intentionally excluded: a checkpoint records
    work that provably finished, so a resume never re-does or skips a node whose
    outcome is unknown.
    """
    return {
        node_id: dict(state)
        for node_id, state in node_states.items()
        if state.get("status") in ("COMPLETED", "FAILED", "SIMULATED")
    }


class OrchestrationEngine:
    """Deterministic workflow orchestration engine."""

    def __init__(self, root: Optional[Path] = None):
        self.root = Path(root) if root else repo_root()
        self._schemas = None
        self._memory_engine = None
        self._gate_model = None

    @property
    def schemas(self) -> Dict[str, Any]:
        if self._schemas is None:
            self._schemas = load_schemas(repo_root())
        return self._schemas

    @property
    def memory_engine(self) -> "MemoryEngine":
        if self._memory_engine is None:
            self._memory_engine = MemoryEngine(root=self.root)
        return self._memory_engine

    @property
    def gate_model(self) -> Dict[str, Any]:
        if self._gate_model is None:
            self._gate_model = load_gate_model()
        return self._gate_model

    def _find_project_dir(
        self, project_id: str, project_dir: Optional[Path] = None
    ) -> Optional[Path]:
        """Resolve the directory of a project.

        An explicit ``project_dir`` wins: the caller already resolved it (the
        CLI accepts any managed workspace, including one outside
        ``PROJECTS/``), so the sweep of ``PROJECTS/`` is only the fallback for
        callers that know nothing but the project id.
        """
        if project_dir is not None:
            return resolve_project_dir(project_dir, project_id)
        for p in (repo_root() / "PROJECTS").glob("*"):
            if (p / "PROJECT.json").exists():
                manifest = read_manifest(p)
                if manifest.get("project_id") == project_id:
                    return p
        return None

    def load_workflow(
        self, workflow_id: str, project_id: str, project_dir: Optional[Path] = None
    ) -> Dict[str, Any]:
        """Load workflow definition from project."""
        project_dir = self._find_project_dir(project_id, project_dir)
        if not project_dir:
            raise ValueError(f"Project {project_id} not found")

        workflow_dir = project_dir / "workflows"
        workflow_path = workflow_dir / f"{workflow_id}.json"
        if not workflow_path.exists():
            raise ValueError(f"Workflow {workflow_id} not found in project {project_id}")

        workflow = load_json(workflow_path)
        
        # Validate against schema
        schemas = load_schemas(repo_root())
        errors = validate(workflow, self._get_schema("workflow"))
        if errors:
            raise ValueError(f"Workflow validation failed: {errors}")

        return workflow

    @staticmethod
    def _create_manual_gate_har(
        project_dir: Path,
        project_id: str,
        workflow_id: str,
        execution_id: str,
        node_id: str,
        gate_id: str,
        completed_nodes: List[str],
    ) -> str:
        """Create a durable OPEN HAR record for a MANUAL gate pause."""
        from ..state import get_state_store
        from ..commands import _har_next_id

        manifest = read_manifest(project_dir)
        now = now_utc()
        with get_state_store(project_dir) as store:
            har_id = _har_next_id(store, project_id)
            har = {
                "schema_version": "1",
                "har_id": har_id,
                "project_id": project_id,
                "state": "OPEN",
                "created_at": now,
                "updated_at": now,
                "expires_at": None,
                "answered_at": None,
                "answered_by": None,
                "owner": manifest.get("owner", "") or "owner",
                "requested_action": f"Approve MANUAL gate {gate_id} for workflow {workflow_id} node {node_id}",
                "conditions": [f"{gate_id}.1"],
                "context_frozen": {
                    "workflow_id": workflow_id,
                    "execution_id": execution_id,
                    "node_id": node_id,
                    "gate_id": gate_id,
                    "completed_nodes": list(completed_nodes),
                },
                "resume": {
                    "cwd": str(project_dir.resolve()),
                    "command": "",
                    "workflow_id": workflow_id,
                    "checkpoint_id": "",
                    "adapter": "opencode",
                    "model": "",
                    "env": {},
                },
                "recovery": {"handoff": "", "notes": f"Paused at {gate_id} before node {node_id}"},
                "answer": None,
                "metadata": {"workflow_id": workflow_id, "execution_id": execution_id, "gate_id": gate_id},
            }
            store.save_har(har)
        return har_id

    @staticmethod
    def _attach_checkpoint_to_har(
        project_dir: Path,
        har_id: str,
        workflow_id: str,
        checkpoint_id: str,
    ) -> None:
        """Record checkpoint_id and exact resume command on the paused HAR."""
        from ..state import get_state_store

        with get_state_store(project_dir) as store:
            har = store.load_har(har_id)
            if not har:
                return
            resume = dict(har.get("resume") or {})
            resume["cwd"] = str(project_dir.resolve())
            resume["workflow_id"] = workflow_id
            resume["checkpoint_id"] = checkpoint_id
            resume["command"] = (
                f"se orchestrate execute --project {project_dir.resolve()} "
                f"--workflow {workflow_id} --resume-from {checkpoint_id}"
            )
            store.update_har(har_id, {"resume": resume})

    @staticmethod
    def _load_har_state(project_dir: Path, har_id: str) -> Optional[Dict[str, Any]]:
        from ..state import get_state_store

        with get_state_store(project_dir) as store:
            return store.load_har(har_id)

    def _run_node_with_retries(
        self,
        node: Dict[str, Any],
        project_dir: Path,
        node_context: Dict[str, Any],
        workflow: Dict[str, Any],
    ) -> Tuple[Dict[str, Any], int]:
        """Execute a single node with its configured timeout and retry policy."""
        retry_policy = node.get("retry_policy") or {}
        try:
            max_retries = int(retry_policy.get("max_retries", 0) or 0)
        except (TypeError, ValueError):
            max_retries = 0
        try:
            backoff_seconds = float(retry_policy.get("backoff_seconds", 0) or 0)
        except (TypeError, ValueError):
            backoff_seconds = 0.0

        retries_used = 0
        allow_overlap = bool(retry_policy.get("allow_overlap_on_timeout", False))
        result: Dict[str, Any] = {"status": "FAILED", "error": "no execution attempted"}
        for attempt in range(max_retries + 1):
            result = self._execute_node_with_timeout(
                node, project_dir, node_context, workflow
            )
            if result.get("status") != "FAILED":
                break
            # AEO-RSK-0015: do not spawn an overlapping retry if the previous
            # timed-out worker thread is still running in the background.
            if (
                result.get("timed_out")
                and not result.get("cancelled_cooperatively")
                and not allow_overlap
            ):
                result = {
                    **result,
                    "error": (
                        f"{result.get('error', 'Node timed out')}; "
                        "aborting retry to prevent overlapping side effects"
                    ),
                }
                break
            if attempt < max_retries:
                retries_used += 1
                if backoff_seconds > 0:
                    time.sleep(backoff_seconds)
        return result, retries_used

    def execute(
        self,
        workflow_id: str,
        project_id: str,
        execution_id: Optional[str] = None,
        dry_run: bool = False,
        start_node: Optional[str] = None,
        resume_from_checkpoint: Optional[str] = None,
        project_dir: Optional[Path] = None,
        parallel: Optional[bool] = None,
        max_workers: int = 4,
        pause_on_manual_gate: Optional[bool] = None,
        emit_artifacts: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """Execute a workflow deterministically (with optional parallel DAG waves).

        Args:
            workflow_id: Workflow to execute
            project_id: Target project
            execution_id: Optional execution ID (auto-generated if not provided)
            dry_run: If True, only validate and plan, don't execute
            start_node: Optional node to start from (for resume)
            resume_from_checkpoint: Optional checkpoint ID to resume from
            project_dir: Optional explicit project directory (a managed
                workspace outside ``PROJECTS/``)
            parallel: When True (or enabled in ``workflow.metadata.parallel``),
                independent nodes within each topological wave run concurrently
            max_workers: Maximum worker threads per parallel wave
            pause_on_manual_gate: When True (or enabled in
                ``workflow.metadata.pause_on_manual_gate``), a MANUAL gate pauses
                execution with a durable HAR and ``PAUSED(har_id)`` checkpoint
            emit_artifacts: When True (or enabled in
                ``workflow.metadata.emit_artifacts``), each completed/failed node
                updates its TASK and emits EVD/ART/EXR records

        Returns:
            Execution result with status and node states
        """
        # Load workflow
        workflow = self.load_workflow(workflow_id, project_id, project_dir=project_dir)

        # Resolve the project up front (needed for durable execution ids and
        # for native mode's prompt generation).
        project_dir = self._find_project_dir(project_id, project_dir)
        if not project_dir:
            raise ValueError(f"Project {project_id} not found")
        declared = workflow.get("project_id")
        if declared and declared != project_id:
            raise ValueError(
                f"project_id mismatch: workflow says {declared}, expected {project_id}"
            )

        # Generate a monotonic execution ID (never a random collision).
        if not execution_id:
            execution_id = self._next_execution_id(project_dir)

        # Ceremony check: fail-closed before any execution (dry-run and native included)
        # A project with a declared work profile must have its ceremony floor met.
        ceremony_result = check_project_ceremony(project_dir)
        if ceremony_result["failures"]:
            return {
                "status": "FAILED",
                "execution_id": execution_id,
                "workflow_id": workflow_id,
                "project_id": project_id,
                "error": "ceremony not satisfied: " + "; ".join(ceremony_result["failures"]),
                "ceremony": ceremony_result,
                "execution_order": [],
            }

        project_data = read_manifest(project_dir)

        # Check for native execution mode (P3-C)
        if workflow.get("execution_mode") == "native":
            return {
                "status": "NATIVE",
                "execution_id": execution_id,
                "workflow_id": workflow_id,
                "project_id": project_id,
                "message": "Workflow configured for native execution. Use --native flag or run via OpenCode coordinator.",
                "native_prompt": self.generate_native_execution_prompt(
                    workflow_id=workflow_id,
                    project_id=project_id,
                    execution_id=execution_id,
                    start_node=start_node,
                    project_dir=project_dir,
                ),
            }

        wf_meta = workflow.get("metadata") or {}
        effective_parallel = (
            bool(wf_meta.get("parallel", False)) if parallel is None else bool(parallel)
        )
        effective_pause_on_manual = (
            bool(wf_meta.get("pause_on_manual_gate", False))
            if pause_on_manual_gate is None
            else bool(pause_on_manual_gate)
        )
        effective_emit_artifacts = (
            bool(wf_meta.get("emit_artifacts", False))
            if emit_artifacts is None
            else bool(emit_artifacts)
        )
        effective_workers = max(1, int(max_workers or 1))

        # Initialize checkpoint manager (persistence lives next to the project)
        checkpoint_manager = CheckpointManager(project_dir)

        # Working state: `context` accumulates node outputs, `completed_nodes` is the
        # resume cursor and `resumed_node_results` restores the audit trail on resume.
        context: Dict[str, Any] = {}
        completed_nodes: List[str] = []
        resumed_node_results: Dict[str, Any] = {}
        attested_manual_gates: Set[str] = set()
        resumed_har_id: Optional[str] = None
        paused_checkpoint_gate_results: Dict[str, Any] = {}

        # Handle resume from checkpoint
        if resume_from_checkpoint:
            checkpoint = checkpoint_manager.load(resume_from_checkpoint)
            if checkpoint is None:
                raise ValueError(f"Checkpoint {resume_from_checkpoint} not found")
            if checkpoint["workflow_id"] != workflow_id:
                raise ValueError(
                    f"Checkpoint {resume_from_checkpoint} belongs to workflow "
                    f"{checkpoint['workflow_id']}, not {workflow_id}"
                )
            # Restore state so execution continues where it stopped
            execution_id = checkpoint.get("execution_id") or execution_id
            completed_nodes = list(checkpoint.get("completed_nodes", []))
            context = dict(checkpoint.get("context", {}))
            resumed_node_results = dict(checkpoint.get("node_results", {}))
            paused_checkpoint_gate_results = dict(checkpoint.get("gate_results", {}))
            resumed_har_id = checkpoint.get("har_id")

        # Build execution state
        execution_id_final = execution_id
        from ..paths import now_utc
        now = now_utc()
        started_at = now

        # Initialize node states (restoring the audit trail for resumed nodes)
        node_states = {}
        for node in workflow["nodes"]:
            node_id = node["node_id"]
            state = {
                "status": "PENDING",
                "started_at": None,
                "completed_at": None,
                "outputs": {},
                "error": None,
                "retry_count": 0,
                "gate_results": {},
            }
            saved = resumed_node_results.get(node_id)
            if isinstance(saved, dict):
                state.update(saved)
            node_states[node_id] = state

        # Build adjacency for topological sort (explicit edges + depends_on)
        adj = defaultdict(list)
        in_degree = defaultdict(int)
        node_map = {n["node_id"]: n for n in workflow["nodes"]}
        effective_edges = self._effective_edges(workflow, node_map)
        incoming_edges: Dict[str, List[Tuple[str, Optional[str]]]] = defaultdict(list)

        for src, dst, condition in effective_edges:
            adj[src].append(dst)
            in_degree[dst] += 1
            incoming_edges[dst].append((src, condition))

        # Add nodes with no edges
        for node in workflow["nodes"]:
            if node["node_id"] not in in_degree:
                in_degree[node["node_id"]] = 0

        # Topological sort with gate integration
        execution_order = self._topological_sort_with_gates(
            workflow, node_map, adj, in_degree, start_node
        )
        waves = self._compute_waves(execution_order, adj)

        # Verify HAR state when resuming from a PAUSED(har_id) checkpoint
        if resume_from_checkpoint and resumed_har_id:
            har_record = self._load_har_state(project_dir, resumed_har_id)
            har_state = (har_record or {}).get("state")
            if har_state not in {"ANSWERED", "RESUMED"}:
                next_node = next((n for n in execution_order if n not in completed_nodes), None)
                return self._validate_execution_result({
                    "schema_version": "1",
                    "execution_id": execution_id_final,
                    "workflow_id": workflow["workflow_id"],
                    "project_id": workflow["project_id"],
                    "status": "PAUSED",
                    "started_at": started_at,
                    "completed_at": None,
                    "current_node": next_node,
                    "node_states": node_states,
                    "gate_results": paused_checkpoint_gate_results,
                    "context": {
                        **context,
                        "har_id": resumed_har_id,
                        "checkpoint_id": resume_from_checkpoint,
                    },
                    "error": f"HAR {resumed_har_id} is not answered (state: {har_state or 'MISSING'})",
                })
            for gid, gres in paused_checkpoint_gate_results.items():
                if isinstance(gres, dict) and gres.get("status") == "MANUAL":
                    attested_manual_gates.add(gid)

        # Prune restored context on resume: keep only keys needed by remaining nodes
        if resume_from_checkpoint:
            remaining_nodes = [n for n in execution_order if n not in completed_nodes]
            if remaining_nodes:
                live_keys = self._compute_live_context_keys(
                    execution_order, completed_nodes, node_map, workflow
                )
                context = self._prune_context(context, live_keys)

        if dry_run:
            return {
                "execution_id": execution_id_final,
                "workflow_id": workflow["workflow_id"],
                "status": "DRY_RUN",
                "execution_order": execution_order,
                "waves": waves,
                "nodes": list(node_map.keys()),
                "gates": workflow.get("gates", []),
            }

        # Execute nodes in topological waves
        gate_results: Dict[str, Any] = {}
        # Unified node -> gate map (top-level array + per-node field, no duplication).
        node_gates = self._resolve_node_gates(workflow)
        envelope_metrics_by_node: Dict[str, Dict[str, Any]] = {}

        # Workflow-level telemetry aggregation (P1/P2 token economy)
        workflow_telemetry: Dict[str, Any] = {
            "workflow_total_tokens": 0,
            "workflow_estimated_tokens": 0,
            "by_node": {},
            "cached_tokens": 0,
            "delegation_count": len([n for n in workflow["nodes"] if n.get("agent")]),
            "retry_count": 0,
            "completed_nodes": 0,
            "failed_nodes": 0,
            "waves": waves,
            "parallel_waves_executed": 0,
        }

        # Multi-user collaboration guard: record portable actor identity and
        # fail-closed if another actor holds an active lease on this workflow/task.
        from ..collaboration import check_lease_conflict, resolve_actor_identity

        actor_identity = resolve_actor_identity()
        workflow_telemetry["actor_identity"] = actor_identity
        if not dry_run:
            lease_targets: List[str] = [workflow_id]
            for n in workflow["nodes"]:
                tid = (n.get("inputs") or {}).get("task_id") or n.get("task_id")
                if isinstance(tid, str) and tid.strip():
                    lease_targets.append(tid.strip())
            for res_id in lease_targets:
                conflict = check_lease_conflict(project_dir, res_id, actor_identity["actor_id"])
                if conflict is not None:
                    return {
                        "workflow_id": workflow_id,
                        "execution_id": execution_id_final,
                        "status": "FAILED",
                        "error": f"LEASE_CONFLICT: resource {res_id} is currently leased by {conflict.get('actor_id')} until {conflict.get('expires_at')}",
                        "lease_conflict": conflict,
                        "actor_identity": actor_identity,
                        "workflow_telemetry": workflow_telemetry,
                    }

        for wave in waves:
            runnable_nodes: List[str] = []

            for node_id in wave:
                # Resumed runs skip nodes already completed in the checkpoint
                if node_id in completed_nodes:
                    if node_states[node_id]["status"] == "PENDING":
                        node_states[node_id]["status"] = "COMPLETED"
                    continue

                node = node_map[node_id]

                # Edge conditions: a node is skipped only when every incoming
                # edge is conditional and none of them evaluates true.
                incoming = incoming_edges.get(node_id, [])
                if incoming and all(cond is not None for _, cond in incoming):
                    if not any(
                        self._evaluate_condition(cond, context)
                        for _, cond in incoming
                    ):
                        node_states[node_id]["status"] = "SKIPPED"
                        node_states[node_id]["completed_at"] = now_utc()
                        completed_nodes.append(node_id)
                        checkpoint_manager.save(
                            workflow_id=workflow_id,
                            execution_id=execution_id_final,
                            completed_nodes=completed_nodes,
                            node_results=_checkpoint_node_snapshot(node_states),
                            gate_results=gate_results,
                            context=context,
                            status="IN_PROGRESS",
                        )
                        continue

                # Check the node's gate (from the unified map, no duplication).
                gate_id = node_gates.get(node_id)
                if gate_id:
                    if gate_id not in gate_results:
                        # evaluate_gate(project_dir, gate_id) — project first.
                        raw_gate = evaluate_gate(project_dir, gate_id)
                        gate_results[gate_id] = {
                            "status": raw_gate.get("status"),
                            "evaluated_at": now_utc(),
                            "detail": raw_gate.get("detail", ""),
                            "details": raw_gate,
                        }

                    gate_status = gate_results[gate_id].get("status")
                    if gate_status in ("FAIL", "WARN"):
                        checkpoint_manager.save(
                            workflow_id=workflow_id,
                            execution_id=execution_id_final,
                            completed_nodes=completed_nodes,
                            node_results=_checkpoint_node_snapshot(node_states),
                            gate_results=gate_results,
                            context=context,
                            status="FAILED",
                        )
                        self._auto_save_memory(
                            project_id=workflow["project_id"],
                            memory_type="constraint",
                            content={
                                "summary": f"Gate {gate_id} blocked node {node_id}",
                                "gate_id": gate_id,
                                "node_id": node_id,
                                "status": gate_status,
                                "detail": gate_results[gate_id].get("detail", "unknown"),
                            },
                            tags=["gate", "blocked", gate_id],
                            topic_key=f"gate:{workflow_id}:{node_id}:{gate_id}",
                            project_dir=project_dir,
                        )
                        workflow_telemetry["context_envelope"] = aggregate_envelope_metrics(
                            envelope_metrics_by_node
                        )
                        return self._fail_execution(
                            execution_id_final, workflow, node_states,
                            f"Gate {gate_id} failed: {gate_results[gate_id].get('detail', 'unknown')}",
                            workflow_telemetry=workflow_telemetry,
                            started_at=started_at,
                        )

                    if gate_status == "MANUAL":
                        if gate_id in attested_manual_gates:
                            gate_results[gate_id]["detail"] = (
                                f"Attested via HAR {resumed_har_id}"
                            )
                        elif effective_pause_on_manual:
                            har_id = self._create_manual_gate_har(
                                project_dir=project_dir,
                                project_id=workflow["project_id"],
                                workflow_id=workflow_id,
                                execution_id=execution_id_final,
                                node_id=node_id,
                                gate_id=gate_id,
                                completed_nodes=completed_nodes,
                            )
                            checkpoint_id = checkpoint_manager.save(
                                workflow_id=workflow_id,
                                execution_id=execution_id_final,
                                completed_nodes=completed_nodes,
                                node_results=_checkpoint_node_snapshot(node_states),
                                gate_results=gate_results,
                                context=context,
                                status="PAUSED",
                                har_id=har_id,
                            )
                            self._attach_checkpoint_to_har(
                                project_dir=project_dir,
                                har_id=har_id,
                                workflow_id=workflow_id,
                                checkpoint_id=checkpoint_id,
                            )
                            workflow_telemetry["context_envelope"] = aggregate_envelope_metrics(
                                envelope_metrics_by_node
                            )
                            return self._validate_execution_result({
                                "schema_version": "1",
                                "execution_id": execution_id_final,
                                "workflow_id": workflow["workflow_id"],
                                "project_id": workflow["project_id"],
                                "status": "PAUSED",
                                "started_at": started_at,
                                "completed_at": None,
                                "current_node": node_id,
                                "node_states": node_states,
                                "gate_results": gate_results,
                                "context": {
                                    **context,
                                    "har_id": har_id,
                                    "checkpoint_id": checkpoint_id,
                                },
                                "workflow_telemetry": workflow_telemetry,
                            })

                runnable_nodes.append(node_id)

            if not runnable_nodes:
                continue

            # Build per-node Context Envelope snapshots before wave execution
            node_contexts: Dict[str, Dict[str, Any]] = {}
            for node_id in runnable_nodes:
                node = node_map[node_id]
                node_states[node_id]["status"] = "RUNNING"
                node_states[node_id]["started_at"] = now_utc()
                env_ctx, env_metrics = build_context_envelope(
                    node,
                    context,
                    project_id=workflow["project_id"],
                    workflow_id=workflow_id,
                    execution_id=execution_id_final,
                    project_dir=project_dir,
                    include_codegraph=bool(wf_meta.get("include_codegraph")),
                )
                envelope_metrics_by_node[node_id] = env_metrics
                has_context_refs = any(
                    isinstance(v, str) and v.startswith("context:")
                    for v in (node.get("inputs") or {}).values()
                )
                use_env = (
                    has_context_refs
                    or bool(wf_meta.get("compiled_from_plan"))
                    or bool(wf_meta.get("use_context_envelope"))
                )
                node_contexts[node_id] = env_ctx if use_env else dict(context)

            # Execute runnable nodes in this wave (concurrently when enabled)
            wave_results: Dict[str, Tuple[Dict[str, Any], int]] = {}
            if effective_parallel and len(runnable_nodes) > 1 and effective_workers > 1:
                workflow_telemetry["parallel_waves_executed"] += 1
                with ThreadPoolExecutor(
                    max_workers=min(effective_workers, len(runnable_nodes))
                ) as pool:
                    futures = {
                        node_id: pool.submit(
                            self._run_node_with_retries,
                            node_map[node_id],
                            project_dir,
                            node_contexts[node_id],
                            workflow,
                        )
                        for node_id in runnable_nodes
                    }
                    for node_id in runnable_nodes:
                        wave_results[node_id] = futures[node_id].result()
            else:
                for node_id in runnable_nodes:
                    wave_results[node_id] = self._run_node_with_retries(
                        node_map[node_id],
                        project_dir,
                        node_contexts[node_id],
                        workflow,
                    )

            # Merge wave results in deterministic topological order
            for node_id in runnable_nodes:
                node = node_map[node_id]
                result, retries_used = wave_results[node_id]
                node_states[node_id]["retry_count"] += retries_used
                workflow_telemetry["retry_count"] += retries_used

                # Handle SIMULATED status: propagate without completing workflow
                if result["status"] == "SIMULATED":
                    node_states[node_id]["status"] = "SIMULATED"
                    node_states[node_id]["completed_at"] = now_utc()
                    node_states[node_id]["agent_result"] = result

                    checkpoint_manager.save(
                        workflow_id=workflow_id,
                        execution_id=execution_id_final,
                        completed_nodes=completed_nodes,
                        node_results=_checkpoint_node_snapshot(node_states),
                        gate_results=gate_results,
                        context=context,
                        status="SIMULATED",
                    )
                    workflow_telemetry["context_envelope"] = aggregate_envelope_metrics(
                        envelope_metrics_by_node
                    )
                    return self._validate_execution_result({
                        "schema_version": "1",
                        "execution_id": execution_id_final,
                        "workflow_id": workflow["workflow_id"],
                        "project_id": workflow["project_id"],
                        "status": "SIMULATED",
                        "started_at": started_at,
                        "completed_at": now_utc(),
                        "node_states": node_states,
                        "gate_results": gate_results,
                        "context": context,
                        "workflow_telemetry": workflow_telemetry,
                    })

                if result["status"] == "FAILED":
                    node_states[node_id]["status"] = "FAILED"
                    node_states[node_id]["completed_at"] = now_utc()
                    node_states[node_id]["error"] = result.get("error", "unknown error")
                    node_states[node_id]["agent_result"] = result

                    if effective_emit_artifacts:
                        emitted = emit_node_execution_records(
                            project_dir,
                            workflow_id=workflow_id,
                            execution_id=execution_id_final,
                            node=node,
                            node_result=result,
                        )
                        node_states[node_id]["agent_result"] = {
                            **result,
                            "emitted_records": emitted,
                        }

                    tel = result.get("telemetry", {})
                    prov = tel.get("provider_usage", {})
                    ctx_proc = tel.get("context_processing", {})
                    workflow_telemetry["workflow_total_tokens"] += prov.get("total_tokens", 0)
                    workflow_telemetry["workflow_estimated_tokens"] += ctx_proc.get("estimated_prompt_tokens", 0)
                    workflow_telemetry["by_node"][node_id] = {
                        "prompt_tokens": prov.get("prompt_tokens", 0),
                        "completion_tokens": prov.get("completion_tokens", 0),
                        "total_tokens": prov.get("total_tokens", 0),
                        "cached_tokens": prov.get("cached_tokens", 0),
                        "estimated_prompt_tokens": ctx_proc.get("estimated_prompt_tokens", 0),
                        "system_prompt_tokens": ctx_proc.get("system_prompt_tokens", 0),
                        "static_suffix_tokens": ctx_proc.get("static_suffix_tokens", 0),
                        "action_tokens": ctx_proc.get("action_tokens", 0),
                        "inputs_tokens": ctx_proc.get("inputs_tokens", 0),
                        "context_tokens": ctx_proc.get("context_tokens", 0),
                        "keys_summarized": len(ctx_proc.get("keys_summarized", [])),
                        "keys_truncated": len(ctx_proc.get("keys_truncated", [])),
                        "keys_dropped": len(ctx_proc.get("keys_dropped", [])),
                    }
                    workflow_telemetry["failed_nodes"] += 1
                    workflow_telemetry["context_envelope"] = aggregate_envelope_metrics(
                        envelope_metrics_by_node
                    )

                    checkpoint_manager.save(
                        workflow_id=workflow_id,
                        execution_id=execution_id_final,
                        completed_nodes=completed_nodes,
                        node_results=_checkpoint_node_snapshot(node_states),
                        gate_results=gate_results,
                        context=context,
                        status="FAILED",
                    )
                    self._auto_save_memory(
                        project_id=workflow["project_id"],
                        memory_type="constraint",
                        content={
                            "summary": f"Node {node_id} failed",
                            "node_id": node_id,
                            "agent": node.get("agent"),
                            "action": node.get("action"),
                            "error": result.get("error", "unknown error"),
                        },
                        tags=["failure", "node", node_id],
                        topic_key=f"failure:{workflow_id}:{node_id}",
                        project_dir=project_dir,
                    )
                    return self._fail_execution(
                        execution_id_final, workflow, node_states,
                        f"Node {node_id} failed: {result.get('error', 'unknown error')}",
                        workflow_telemetry=workflow_telemetry,
                        started_at=started_at,
                    )

                # Update context with node outputs
                node_outputs = result.get("outputs", {})
                context.update(node_outputs)
                completed_nodes.append(node_id)
                node_states[node_id]["status"] = "COMPLETED"
                node_states[node_id]["completed_at"] = now_utc()
                node_states[node_id]["outputs"] = node_outputs
                node_states[node_id]["agent_result"] = result

                emitted_records = None
                if effective_emit_artifacts:
                    emitted_records = emit_node_execution_records(
                        project_dir,
                        workflow_id=workflow_id,
                        execution_id=execution_id_final,
                        node=node,
                        node_result=result,
                    )
                    node_states[node_id]["agent_result"] = {
                        **result,
                        "emitted_records": emitted_records,
                    }

                # Prune context to only keys needed by remaining nodes
                remaining_nodes = [n for n in execution_order if n not in completed_nodes]
                if remaining_nodes:
                    live_keys = self._compute_live_context_keys(
                        execution_order, completed_nodes, node_map, workflow
                    )
                    context = self._prune_context(context, live_keys)

                # Aggregate workflow telemetry (P1/P2 token economy)
                tel = result.get("telemetry", {})
                prov = tel.get("provider_usage", {})
                ctx_proc = tel.get("context_processing", {})
                workflow_telemetry["workflow_total_tokens"] += prov.get("total_tokens", 0)
                workflow_telemetry["workflow_estimated_tokens"] += ctx_proc.get("estimated_prompt_tokens", 0)
                workflow_telemetry["cached_tokens"] += prov.get("cached_tokens", 0)
                node_tel: Dict[str, Any] = {
                    "prompt_tokens": prov.get("prompt_tokens", 0),
                    "completion_tokens": prov.get("completion_tokens", 0),
                    "total_tokens": prov.get("total_tokens", 0),
                    "cached_tokens": prov.get("cached_tokens", 0),
                    "estimated_prompt_tokens": ctx_proc.get("estimated_prompt_tokens", 0),
                    "system_prompt_tokens": ctx_proc.get("system_prompt_tokens", 0),
                    "static_suffix_tokens": ctx_proc.get("static_suffix_tokens", 0),
                    "action_tokens": ctx_proc.get("action_tokens", 0),
                    "inputs_tokens": ctx_proc.get("inputs_tokens", 0),
                    "context_tokens": ctx_proc.get("context_tokens", 0),
                    "keys_summarized": len(ctx_proc.get("keys_summarized", [])),
                    "keys_truncated": len(ctx_proc.get("keys_truncated", [])),
                    "keys_dropped": len(ctx_proc.get("keys_dropped", [])),
                }
                if emitted_records is not None:
                    node_tel["emitted_records"] = emitted_records
                workflow_telemetry["by_node"][node_id] = node_tel
                workflow_telemetry["completed_nodes"] += 1

                # Save memory for reusable node results (only if outputs exist)
                if node_outputs:
                    self._auto_save_memory(
                        project_id=workflow["project_id"],
                        memory_type="decision",
                        content={
                            "summary": f"Node {node_id} completed",
                            "node_id": node_id,
                            "agent": node.get("agent"),
                            "action": node.get("action"),
                            "outputs": node_outputs,
                        },
                        tags=["node", "completed", node_id, node.get("agent", "")],
                        topic_key=f"node:{workflow_id}:{node_id}",
                        project_dir=project_dir,
                    )

                # Save checkpoint after each node
                checkpoint_manager.save(
                    workflow_id=workflow_id,
                    execution_id=execution_id_final,
                    completed_nodes=completed_nodes,
                    node_results=_checkpoint_node_snapshot(node_states),
                    gate_results=gate_results,
                    context=context,
                    status="IN_PROGRESS",
                )

        # Final checkpoint with COMPLETED status
        workflow_telemetry["context_envelope"] = aggregate_envelope_metrics(
            envelope_metrics_by_node
        )
        checkpoint_manager.save(
            workflow_id=workflow_id,
            execution_id=execution_id_final,
            completed_nodes=completed_nodes,
            node_results=_checkpoint_node_snapshot(node_states),
            gate_results=gate_results,
            context=context,
            status="COMPLETED",
        )
        self._auto_save_memory(
            project_id=workflow["project_id"],
            memory_type="checkpoint",
            content={
                "summary": f"Workflow {workflow_id} completed",
                "workflow_id": workflow_id,
                "execution_id": execution_id_final,
                "completed_nodes": list(completed_nodes),
                "node_count": len(completed_nodes),
            },
            tags=["workflow", "completed", workflow_id],
            topic_key=f"workflow:{workflow_id}",
            project_dir=project_dir,
        )

        return self._validate_execution_result({
            "schema_version": "1",
            "execution_id": execution_id_final,
            "workflow_id": workflow["workflow_id"],
            "project_id": workflow["project_id"],
            "status": "COMPLETED",
            "started_at": started_at,
            "completed_at": now_utc(),
            "node_states": node_states,
            "gate_results": gate_results,
            "context": context,
            "workflow_telemetry": workflow_telemetry,
        })

    @staticmethod
    def _effective_edges(
        workflow: Dict[str, Any],
        node_map: Dict[str, Dict[str, Any]],
        strict: bool = True,
    ) -> List[Tuple[str, str, Optional[str]]]:
        """Explicit edges plus `depends_on` dependencies as unconditional edges.

        With ``strict=False`` edges whose endpoints are outside ``node_map``
        are ignored (used after filtering to a start-node subgraph).
        """
        edges: List[Tuple[str, str, Optional[str]]] = []
        seen: Set[Tuple[str, str]] = set()
        for edge in workflow.get("edges", []) or []:
            src, dst = edge.get("from"), edge.get("to")
            if src not in node_map or dst not in node_map:
                if strict:
                    raise ValueError(
                        f"Edge references unknown node: {src!r} -> {dst!r}"
                    )
                continue
            edges.append((src, dst, edge.get("condition")))
            seen.add((src, dst))
        for node in workflow.get("nodes", []) or []:
            dst = node.get("node_id")
            if dst not in node_map:
                continue
            for dep in node.get("depends_on", []) or []:
                if dep not in node_map:
                    if strict:
                        raise ValueError(
                            f"Node {dst!r} depends_on unknown node {dep!r}"
                        )
                    continue
                if (dep, dst) not in seen:
                    edges.append((dep, dst, None))
                    seen.add((dep, dst))
        return edges

    @staticmethod
    def _next_execution_id(project_dir: Path) -> str:
        """Next monotonic WEX id for this project (no random collisions)."""
        highest = 0
        cp_dir = Path(project_dir) / ".workflows" / "checkpoints"
        if cp_dir.is_dir():
            for path in cp_dir.glob("CP-*.json"):
                try:
                    data = load_json(path)
                except Exception:
                    continue
                match = re.match(r"^WEX-(\d+)$", str(data.get("execution_id", "")))
                if match:
                    highest = max(highest, int(match.group(1)))
        return f"WEX-{highest + 1:04d}"

    @staticmethod
    def _resolve_condition_value(context: Dict[str, Any], key: str) -> Any:
        if key in context:
            return context[key]
        current: Any = context
        for part in key.split("."):
            if isinstance(current, dict) and part in current:
                current = current[part]
            else:
                return None
        return current

    @classmethod
    def _evaluate_condition(cls, condition: str, context: Dict[str, Any]) -> bool:
        """Evaluate a small, safe edge-condition grammar.

        Supported forms: ``true``/``always``, ``false``/``never`` and
        ``[context.]<key> ==|!= <literal>`` where literal is a JSON value or a
        bare string. Anything else is rejected explicitly (fail-closed).
        """
        text = (condition or "").strip()
        if not text:
            return True
        lowered = text.lower()
        if lowered in ("true", "always"):
            return True
        if lowered in ("false", "never"):
            return False
        match = re.match(
            r"^(?:(?:context|outputs?)\.)?([A-Za-z_][\w.-]*)\s*(==|!=)\s*(.+)$",
            text,
        )
        if not match:
            raise ValueError(f"Unsupported edge condition: {condition!r}")
        key, operator, raw = match.groups()
        try:
            literal = json.loads(raw)
        except json.JSONDecodeError:
            literal = raw.strip()
            if len(literal) >= 2 and literal[0] == literal[-1] and literal[0] in ("'", '"'):
                literal = literal[1:-1]
        actual = cls._resolve_condition_value(context, key)
        return (actual == literal) if operator == "==" else (actual != literal)

    def _execute_node_with_timeout(
        self,
        node: Dict[str, Any],
        project_dir: Path,
        context: Dict[str, Any],
        workflow: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Execute a node with supervision timeout and cooperative cancellation.

        Signals a ``threading.Event`` on timeout when ``_execute_node`` accepts
        ``cancel_event``. If the worker exits cooperatively within a brief grace
        period, ``cancelled_cooperatively`` is True and retries are safe;
        otherwise ``cancelled_cooperatively`` is False so the retry loop can
        fail closed without overlapping side effects (AEO-RSK-0015).
        """
        timeout_seconds = node.get("timeout_seconds")
        if not timeout_seconds:
            return self._execute_node(node, project_dir, context, workflow)

        cancel_event = threading.Event()
        target_fn = self._execute_node
        side_effect = getattr(target_fn, "side_effect", None)
        if callable(side_effect):
            target_fn = side_effect
        accepts_cancel = False
        try:
            sig = inspect.signature(target_fn)
            accepts_cancel = "cancel_event" in sig.parameters
        except (TypeError, ValueError):
            accepts_cancel = False

        def _invoke():
            if accepts_cancel:
                return self._execute_node(
                    node, project_dir, context, workflow, cancel_event=cancel_event
                )
            return self._execute_node(node, project_dir, context, workflow)

        executor = ThreadPoolExecutor(max_workers=1)
        future = executor.submit(_invoke)
        try:
            return future.result(timeout=float(timeout_seconds))
        except FuturesTimeoutError:
            cancel_event.set()
            future.cancel()
            cancelled_cooperatively = False
            if accepts_cancel:
                try:
                    future.result(timeout=0.05)
                    cancelled_cooperatively = True
                except Exception:
                    cancelled_cooperatively = future.done()
            return {
                "status": "FAILED",
                "error": (
                    f"Node {node['node_id']} timed out after "
                    f"{timeout_seconds}s"
                ),
                "timed_out": True,
                "cancelled_cooperatively": cancelled_cooperatively,
                "output": {},
                "outputs": {},
            }
        finally:
            executor.shutdown(wait=False)

    def _validate_execution_result(self, result: Dict[str, Any]) -> Dict[str, Any]:
        schema = self._get_schema("workflow_execution")
        errors = validate(result, schema) if schema else []
        if errors:
            raise ValueError(
                "Workflow execution result failed schema validation: "
                + "; ".join(errors)
            )
        return result

    def _compute_live_context_keys(
        self,
        execution_order: List[str],
        completed_nodes: List[str],
        node_map: Dict[str, Dict],
        workflow: Optional[Dict[str, Any]] = None,
    ) -> Set[str]:
        """Compute context keys that remaining (not yet completed) nodes need.

        Keys declared in `node.inputs` with a `context:` prefix are kept, and so
        are keys referenced by edge conditions of still-pending nodes (otherwise
        pruning would erase the value the condition must evaluate).
        """
        live_keys: Set[str] = set()
        completed_set = set(completed_nodes)
        remaining = set(execution_order) - completed_set
        for node_id in execution_order:
            if node_id in completed_set:
                continue
            node = node_map[node_id]
            for source in node.get("inputs", {}).values():
                if isinstance(source, str) and source.startswith("context:"):
                    live_keys.add(source[8:])  # Remove "context:" prefix

        if workflow:
            for edge in workflow.get("edges", []) or []:
                if edge.get("to") not in remaining:
                    continue
                condition = edge.get("condition")
                if not condition:
                    continue
                match = re.match(
                    r"^(?:(?:context|outputs?)\.)?([A-Za-z_][\w.-]*)\s*(?:==|!=)",
                    condition.strip(),
                )
                if match:
                    live_keys.add(match.group(1).split(".")[0])
        return live_keys

    def _prune_context(
        self,
        context: Dict[str, Any],
        live_keys: Set[str],
    ) -> Dict[str, Any]:
        """Return a new context dict containing only keys in live_keys."""
        if not live_keys:
            return {}
        return {k: v for k, v in context.items() if k in live_keys}

    def _topological_sort_with_gates(
        self,
        workflow: Dict,
        node_map: Dict[str, Dict],
        adj: Dict[str, List[str]],
        in_degree: Dict[str, int],
        start_node: Optional[str],
    ) -> List[str]:
        """Topological sort respecting gates and start node."""
        # Filter nodes if start_node specified
        if start_node:
            if start_node not in node_map:
                raise ValueError(
                    f"start_node {start_node!r} not found in workflow"
                )
            # Find all nodes reachable from start_node
            reachable = set()
            queue = deque([start_node])
            while queue:
                node = queue.popleft()
                if node in reachable:
                    continue
                reachable.add(node)
                for neighbor in adj.get(node, []):
                    if neighbor in node_map:
                        queue.append(neighbor)
            # Filter the node map without mutating the workflow definition
            node_map = {
                nid: n for nid, n in node_map.items() if nid in reachable
            }
            # Recompute in-degrees within the subgraph: edges coming from
            # excluded upstream nodes must not block the new roots.
            in_degree = defaultdict(int)
            for nid in node_map:
                in_degree[nid] = 0
            for src, dst, _condition in self._effective_edges(
                workflow, node_map, strict=False
            ):
                in_degree[dst] += 1

        # Kahn's algorithm
        queue = deque([n for n in node_map if in_degree.get(n, 0) == 0])
        result = []

        while queue:
            # Deterministic: sort queue
            queue = deque(sorted(queue))
            node = queue.popleft()
            result.append(node)

            for neighbor in adj.get(node, []):
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)

        if len(result) != len(node_map):
            raise ValueError("Workflow has cycles")

        return result

    @staticmethod
    def _resolve_node_gates(workflow: Dict[str, Any]) -> Dict[str, str]:
        """Map each node_id to the single gate that must clear before it runs.

        Two declaration styles are supported and are deliberately NOT
        duplicated:

        - Top-level ``gates`` array (``[{"gate_id": "G1", "nodes": [...]}]``)
          applies a gate to every node it lists (lower precedence).
        - A per-node ``gate`` field overrides the array for that node (higher
          precedence, being the more local/specific declaration).

        Each node therefore resolves to exactly one gate, and each distinct
        gate id is evaluated at most once per run (the caller caches results
        keyed by gate_id), so no gate is applied twice to the same node.

        Raises:
            ValueError: if the top-level array lists one node under two
                different gates (a definition error surfaced instead of
                silently picking one).
        """
        node_gates: Dict[str, str] = {}

        # 1) Top-level array first (lower precedence).
        for entry in workflow.get("gates", []) or []:
            gate_id = entry.get("gate_id")
            if not gate_id:
                continue
            for node_id in entry.get("nodes", []) or []:
                existing = node_gates.get(node_id)
                if existing and existing != gate_id:
                    raise ValueError(
                        f"Node {node_id!r} is listed under both gate "
                        f"{existing!r} and {gate_id!r}; declare a single gate per node."
                    )
                node_gates[node_id] = gate_id

        # 2) Per-node ``gate`` field overrides (higher precedence).
        for node in workflow.get("nodes", []) or []:
            explicit = node.get("gate")
            if explicit:
                node_gates[node["node_id"]] = explicit

        return node_gates

    def _execute_node(
        self,
        node: Dict[str, Any],
        project_dir: Path,
        context: Dict[str, Any],
        workflow: Dict,
    ) -> Dict[str, Any]:
        """Execute a single workflow node using AgentRunner."""
        node_id = node["node_id"]
        agent = node["agent"]
        action = node["action"]
        from .dispatcher import create_dispatcher, call_with_project_dir

        inputs = node.get("inputs", {}) or {}
        outputs = node.get("outputs", {}) or {}
        project_id = workflow.get("project_id")

        if project_dir is None:
            project_dir = self._find_project_dir(project_id)

        # Resolve inputs from context (explicit context:/memory:/literal: prefixes)
        resolved_inputs = {}
        for param, source in inputs.items():
            if not isinstance(source, str):
                resolved_inputs[param] = source
            elif source.startswith("memory:"):
                mem = call_with_project_dir(
                    self.memory_engine.get, source[7:], project_id, project_dir=project_dir
                )
                if mem:
                    resolved_inputs[param] = mem.get("content", {})
                else:
                    return {"status": "FAILED", "error": f"Memory {source} not found"}
            elif source.startswith("context:"):
                key = source[8:]
                resolved_inputs[param] = context.get(key)
            elif source.startswith("literal:"):
                resolved_inputs[param] = source[8:]
            else:
                resolved_inputs[param] = source

        # Filter context to only keys referenced by node inputs (context: prefix).
        # This avoids sending the entire accumulated context to every LLM call.
        context_keys = set()
        for source in inputs.values():
            if isinstance(source, str) and source.startswith("context:"):
                context_keys.add(source[8:])  # Remove "context:" prefix

        filtered_context = {k: v for k, v in context.items() if k in context_keys} if context_keys else {}

        # P3-A: Auto-resolve memory references in inputs/context via Dispatcher
        dispatcher = create_dispatcher(
            self.memory_engine, project_id, node, project_dir=project_dir
        )
        resolved_inputs = dispatcher.resolve_inputs(resolved_inputs)
        filtered_context = dispatcher.resolve_context(filtered_context)

        # Resolve max_tokens for this node: node.max_context_tokens > agent default > global default
        max_tokens = node.get("max_context_tokens")

        # Create AgentRunner for the assigned agent
        try:
            runner = AgentRunner(
                agent_name=agent,
                project_dir=project_dir,
                memory_engine=self.memory_engine,  # Pass memory engine for reference resolution (P3-B.1)
            )
        except Exception as e:
            return {"status": "FAILED", "error": f"Failed to create agent runner for {agent}: {e}"}

        # Execute agent action with filtered context and optional max_tokens override
        result = runner.run(
            action=action,
            inputs=resolved_inputs,
            context=filtered_context,
            max_tokens=max_tokens,
        )

        # Resolve node outputs: declared destinations map the produced values
        # into the execution context (inline or as memory references).
        if result.get("status") == "COMPLETED":
            declared_outputs = node.get("outputs") or {}
            produced = result.get("outputs")
            if not isinstance(produced, dict):
                produced = {}
            if not produced:
                # Tolerate runners/stubs that only populate `output`.
                raw = result.get("output")
                if isinstance(raw, dict):
                    inner = raw.get("output")
                    if isinstance(inner, dict):
                        produced = inner
                    else:
                        produced = {
                            k: v
                            for k, v in raw.items()
                            if k not in ("status", "error", "evidence", "artifacts")
                        }
            if declared_outputs:
                resolved_outputs = self._resolve_node_outputs(
                    node_id, declared_outputs, produced, workflow, project_dir=project_dir
                )
            else:
                resolved_outputs = dict(produced)
            result["outputs"] = resolved_outputs
            # Store the mapping from param -> memory reference for downstream resolution
            result["output_refs"] = self._extract_output_refs(declared_outputs)

        return result

    def _resolve_node_outputs(
        self,
        node_id: str,
        declared_outputs: Dict[str, Any],
        produced_outputs: Dict[str, Any],
        workflow: Dict,
        project_dir: Optional[Path] = None,
    ) -> Dict[str, Any]:
        """Resolve declared node outputs into context values.

        `declared_outputs` is the node's `outputs` mapping (param ->
        destination); `produced_outputs` holds the values the agent produced.
        Supported destination formats:
        - `memory:new:topic_key` — create/update memory with topic_key (upsert)
        - `memory:mem_id` — reference existing memory by ID
        - `literal:value` — inline literal value
        - `context:key` (or any other destination) — inline produced value

        Returns dict of param -> resolved value (for context).
        For memory references, returns a reference dict {"memory_id": "...", "topic_key": "..."}.
        """
        from .dispatcher import call_with_project_dir

        project_id = workflow.get("project_id")
        resolved = {}

        for param, dest in (declared_outputs or {}).items():
            value = produced_outputs.get(param) if isinstance(produced_outputs, dict) else None
            if isinstance(dest, str) and dest.startswith("memory:new:"):
                # Create new memory with topic_key for upsert
                topic_key = dest[11:]  # Remove "memory:new:"
                mem_result = call_with_project_dir(
                    self.memory_engine.add,
                    project_id=project_id,
                    type="decision",
                    content={param: value},
                    author="se-engine",
                    scope="project",
                    tags=["node_output", node_id, param],
                    topic_key=topic_key,
                    source="engine.execute",
                    state="active",
                    project_dir=project_dir,
                )
                # Store reference in context instead of full content
                resolved[param] = {
                    "memory_id": mem_result["memory_id"],
                    "topic_key": topic_key,
                    "param": param,
                }
            elif isinstance(dest, str) and dest.startswith("memory:"):
                # Reference existing memory by ID
                mem_id = dest[7:]  # Remove "memory:"
                resolved[param] = {
                    "memory_id": mem_id,
                    "param": param,
                }
            elif isinstance(dest, str) and dest.startswith("literal:"):
                # Inline literal value
                resolved[param] = dest[8:]
            else:
                # `context:<key>` and fallback: inline produced value
                resolved[param] = value

        return resolved

    def _extract_output_refs(self, node_outputs: Dict[str, Any]) -> Dict[str, str]:
        """Extract memory references from outputs mapping for downstream resolution.

        Returns mapping of param -> memory_id or topic_key for context: resolution.
        """
        refs = {}
        for param, dest in node_outputs.items():
            if isinstance(dest, str):
                if dest.startswith("memory:new:"):
                    topic_key = dest[11:]
                    refs[param] = f"memory:new:{topic_key}"
                elif dest.startswith("memory:"):
                    mem_id = dest[7:]
                    refs[param] = f"memory:{mem_id}"
        return refs

    def build_native_subagent_input(
        self,
        node: Dict[str, Any],
        context: Dict[str, Any],
        resolved_inputs: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Build filtered input payload for the native OpenCode `subagent` tool.

        This ensures the subagent receives only the context keys it declares
        in its node inputs (context: prefix), consistent with the internal
        AgentRunner path token economy (FASE 1).

        Args:
            node: Workflow node definition
            context: Accumulated execution context
            resolved_inputs: Already-resolved input values

        Returns:
            Dict with action, inputs, and filtered context for `subagent` tool
        """
        # Filter context to only keys referenced by node inputs (context: prefix)
        context_keys = set()
        for source in node.get("inputs", {}).values():
            if isinstance(source, str) and source.startswith("context:"):
                context_keys.add(source[8:])  # Remove "context:" prefix
        
        filtered_context = {k: v for k, v in context.items() if k in context_keys} if context_keys else {}
        
        return {
            "action": node["action"],
            "inputs": resolved_inputs,
            "context": filtered_context,
        }

    def _auto_save_memory(
        self,
        project_id: str,
        memory_type: str,
        content: Dict[str, Any],
        tags: List[str],
        topic_key: str,
        project_dir: Optional[Path] = None,
    ) -> None:
        """Best-effort memory save. Never fails the workflow."""
        try:
            # Skip if the project is not a managed project (e.g. in tests).
            if self.memory_engine._find_project_dir(project_id, project_dir) is None:
                return
            self.memory_engine.add(
                project_id=project_id,
                type=memory_type,
                content=content,
                author="se-engine",
                scope="project",
                tags=tags,
                topic_key=topic_key,
                source="engine.execute",
                state="active",
                project_dir=project_dir,
            )
        except Exception as exc:
            import sys as _sys
            print(f"WARN: auto-memory save failed ({topic_key}): {exc}", file=_sys.stderr)

    def _fail_execution(
        self,
        execution_id: str,
        workflow: Dict,
        node_states: Dict,
        error: str,
        workflow_telemetry: Optional[Dict] = None,
        started_at: Optional[str] = None,
    ) -> Dict[str, Any]:
        from ..paths import now_utc
        result = {
            "schema_version": "1",
            "execution_id": execution_id,
            "workflow_id": workflow["workflow_id"],
            "project_id": workflow["project_id"],
            "status": "FAILED",
            "started_at": started_at or now_utc(),
            "completed_at": now_utc(),
            "node_states": node_states,
            "error": error,
        }
        if workflow_telemetry is not None:
            result["workflow_telemetry"] = workflow_telemetry
        return self._validate_execution_result(result)

    def _get_schema(self, name: str) -> Dict[str, Any]:
        schemas = load_schemas(repo_root())
        return schemas.get(name, {})

    @staticmethod
    def _compute_waves(execution_order: List[str], adj: Dict[str, List[str]]) -> List[List[str]]:
        """Group an execution order into topological dependency waves."""
        in_order = set(execution_order)
        level: Dict[str, int] = {n: 0 for n in execution_order}
        for node in execution_order:
            for neighbor in adj.get(node, []):
                if neighbor in in_order:
                    level[neighbor] = max(level[neighbor], level[node] + 1)
        waves: List[List[str]] = []
        for node in execution_order:
            idx = level[node]
            while len(waves) <= idx:
                waves.append([])
            waves[idx].append(node)
        return waves

    def generate_native_execution_prompt(
        self,
        workflow_id: str,
        project_id: str,
        execution_id: Optional[str] = None,
        start_node: Optional[str] = None,
        project_dir: Optional[Path] = None,
    ) -> str:
        """Generate a prompt for the coordinator to execute workflow natively via OpenCode.

        This prompt is designed to be used when the coordinator runs as an OpenCode primary agent
        and uses the native `subagent` tool to launch one subagent per workflow node.

        Returns:
            Prompt string for the coordinator agent.
        """
        # Load workflow
        workflow = self.load_workflow(workflow_id, project_id, project_dir=project_dir)

        # Load project (needed for the monotonic execution ID)
        project_dir = self._find_project_dir(project_id, project_dir)
        if not project_dir:
            raise ValueError(f"Project {project_id} not found")

        # Ceremony floor applies to the native route too (fail-closed).
        ceremony_result = check_project_ceremony(project_dir)
        if ceremony_result["failures"]:
            raise ValueError(
                "ceremony not satisfied: " + "; ".join(ceremony_result["failures"])
            )

        # Generate execution ID
        if not execution_id:
            execution_id = self._next_execution_id(project_dir)

        project_data = read_manifest(project_dir)

        # Build execution state
        execution_id_final = execution_id
        from ..paths import now_utc
        now = now_utc()

        # Build adjacency (edges + depends_on, deduplicated) for topological sort
        adj = defaultdict(list)
        in_degree = defaultdict(int)
        node_map = {n["node_id"]: n for n in workflow["nodes"]}
        seen_edges: Set[Tuple[str, str]] = set()

        for edge in workflow.get("edges", []) or []:
            pair = (edge["from"], edge["to"])
            if pair not in seen_edges:
                seen_edges.add(pair)
                adj[pair[0]].append(pair[1])
                in_degree[pair[1]] += 1

        for node in workflow["nodes"]:
            for dep in node.get("depends_on", []) or []:
                pair = (dep, node["node_id"])
                if pair not in seen_edges:
                    seen_edges.add(pair)
                    adj[pair[0]].append(pair[1])
                    in_degree[pair[1]] += 1

        for node in workflow["nodes"]:
            if node["node_id"] not in in_degree:
                in_degree[node["node_id"]] = 0

        # Topological sort with gate integration
        execution_order = self._topological_sort_with_gates(
            workflow, node_map, adj, in_degree, start_node
        )
        waves = self._compute_waves(execution_order, adj)

        # Build the native execution prompt
        # Use minimal context - workflow already listed in "Nodes to Execute" above
        # Unified node -> gate map so top-level `gates` array is surfaced too.
        node_gates = self._resolve_node_gates(workflow)
        minimal_context = {
            "workflow_id": workflow["workflow_id"],
            "project_id": workflow["project_id"],
            "project_name": workflow.get("name", ""),
            # project_data intentionally omitted - workflow fully listed above
        }
        project_ref = str(project_dir)

        # Build the native execution prompt
        prompt_parts = [
            f"# Native Workflow Execution: {workflow_id}",
            f"",
            f"**Execution ID**: {execution_id_final}",
            f"**Workflow**: {workflow['workflow_id']} ({workflow.get('name', '')})",
            f"**Project**: {project_id}",
            f"**Started**: {now}",
            f"",
            f"## Execution Order",
            f"",
            f"{' -> '.join(execution_order)}",
            f"",
            f"## Dependency Waves",
            f"",
        ]
        for idx, wave in enumerate(waves, 1):
            prompt_parts.append(f"- Wave {idx}: {', '.join(wave)}")
        prompt_parts.extend([
            f"",
            f"Nodes of the same wave are independent of each other.",
            f"",
            f"## Nodes to Execute",
            f"",
        ])

        for node_id in execution_order:
            node = node_map[node_id]
            prompt_parts.append(f"### Node: {node_id}")
            prompt_parts.append(f"- **Agent**: {node['agent']}")
            prompt_parts.append(f"- **Action**: {node['action']}")
            prompt_parts.append(f"- **Inputs**: {json.dumps(node.get('inputs', {}), indent=2)}")
            prompt_parts.append(f"- **Outputs**: {json.dumps(node.get('outputs', {}), indent=2)}")
            if node_gates.get(node_id):
                prompt_parts.append(f"- **Gate**: {node_gates[node_id]}")
            if node.get('max_context_tokens'):
                prompt_parts.append(f"- **Max Context Tokens**: {node['max_context_tokens']}")
            prompt_parts.append(f"- **Delegation**:")
            prompt_parts.append(f"  ```json")
            prompt_parts.append(f"  {{")
            prompt_parts.append(f"    \"agent\": \"{node['agent']}\",")
            prompt_parts.append(f"    \"description\": \"{node_id}: {node['action']}\",")
            prompt_parts.append(f"    \"prompt\": \"<action + resolved values + filtered context for {node_id}>\",")
            prompt_parts.append(f"    \"background\": <true only if every dependency of {node_id} already delivered>")
            prompt_parts.append(f"  }}")
            prompt_parts.append(f"  ```")
            prompt_parts.append(f"")

        prompt_parts.extend([
            f"## Instructions for Native Execution",
            f"",
            f"You are the SHEMA-AI Coordinador. Execute this workflow by delegating each node to the native `subagent` tool.",
            f"",
            f"### For each node in execution order:",
            f"",
            f"1. **Check gate** (if specified):",
            f"   - If node has a `gate`, call `se gate --gate <GATE_ID> --project {project_ref}`",
            f"   - If gate status is FAIL or WARN -> report BLOCKED, stop execution",
            f"   - MANUAL gates are attested at the lifecycle boundary, not blocked here",
            f"",
            f"2. **Resolve inputs** (use the same logic as internal AgentRunner):",
            f"   - `context:key` -> from accumulated context below",
            f"   - `memory:id` -> call `se memory get --memory-id <id> --project {project_ref}`",
            f"   - `literal:value` -> use as-is",
            f"",
            f"3. **Build filtered subagent input** (use engine helper):",
            f"   ```python",
            f"   # Available in OrchestrationEngine:",
            f"   # subagent_input = engine.build_native_subagent_input(",
            f"   #     node=node,",
            f"   #     context=context,",
            f"   #     resolved_inputs=resolved_inputs",
            f"   # )",
            f"   ```",
            f"   This returns `{{\"action\", \"inputs\", \"context\"}}` with context",
            f"   filtered to ONLY keys declared in node.inputs with `context:` prefix.",
            f"   (Consistent with internal AgentRunner token economy - FASE 1)",
            f"",
            f"4. **Delegate the node** with the native `subagent` tool (use the node's own",
            f"   **Delegation** snippet above; general shape):",
            f"   ```json",
            f"   {{",
            f"     \"agent\": \"<agent-from-node-above>\",",
            f"     \"description\": \"<short 3-5 word label>\",",
            f"     \"prompt\": \"<action + inputs + filtered context, serialized from the helper result>\",",
            f"     \"background\": <true|false>",
            f"   }}",
            f"   ```",
            f"   - Required parameters: `agent`, `description`, `prompt`. Optional: `background` (default false).",
            f"   - The tool takes no structured input: serialize the helper result into `prompt` as text.",
            f"   - `background: false` runs the subagent to completion and returns its response.",
            f"   - `background: true` returns immediately with a `sessionID` and the result is delivered",
            f"     automatically when the subagent finishes. Never poll, sleep or ask it for status.",
            f"",
            f"5. **Capture outputs**:",
            f"   - Subagent returns `outputs` dict -> merge into context",
            f"   - Update node status in your tracking",
            f"",
            f"6. **Continue to next node**",
            f"",
            f"### Background delegation for independent nodes",
            f"",
            f"- A node is independent when every node it depends on has already delivered its outputs.",
            f"- Independent nodes (same **Dependency Wave**) can be delegated with `background: true`",
            f"  so they run concurrently.",
            f"- Collect their automatic completion notifications before starting any node that",
            f"  consumes their outputs.",
            f"- Never background a node whose inputs are still being produced by a running node.",
            f"- The internal SE routes (`se orchestrate execute`, `se subagent`) stay synchronous and",
            f"  blocking; background applies only to this native `subagent` delegation.",
            f"",
            f"### Context Management",
            f"",
            f"- Start with initial context: `{json.dumps(minimal_context, indent=2)}`",
            f"- After each node, update context with node outputs",
            f"- Filter context for each subagent: only keys referenced in `inputs` with `context:` prefix",
            f"",
            f"### Gate Commands",
            f"",
            f"```bash",
            f"se gate --gate G1 --project {project_ref}",
            f"se gate --gate G2 --project {project_ref}",
            f"# etc.",
            f"```",
            f"",
            f"### Final Output",
            f"",
            f"When workflow completes (or fails), return a structured summary:",
            f"```json",
            f"{{",
            f"  \"status\": \"COMPLETED|FAILED\",",
            f"  \"execution_id\": \"{execution_id_final}\",",
            f"  \"workflow_id\": \"{workflow_id}\",",
            f"  \"node_results\": {{",
            f"    \"node_id\": {{ \"status\": \"...\", \"outputs\": {{...}}, \"error\": \"...\" }}",
            f"  }},",
            f"  \"gate_results\": {{ \"G1\": \"PASS\", ... }},",
            f"  \"final_context\": {{...}},",
            f"  \"completed_at\": \"<ISO timestamp>\",",
            f"  \"error\": \"<error message if FAILED>\"",
            f"}}",
            f"```",
            f"",
        ])

        return "\n".join(prompt_parts)


def create_workflow(
    project_id: str,
    name: str,
    description: str,
    nodes: List[Dict],
    edges: List[Dict],
    gates: Optional[List[Dict]] = None,
    root: Optional[Path] = None,
    project_dir: Optional[Path] = None,
) -> Path:
    """Create a new workflow definition.

    ``project_dir`` is the explicit project directory when the caller already
    resolved one (a managed workspace outside ``PROJECTS/``). Without it the
    project is looked up by id under ``PROJECTS/``.

    The project is resolved and checked *before* any directory is created, so
    a failed lookup never leaves a half-created workspace behind.
    """
    from ..paths import repo_root, now_utc
    root = Path(root) if root else repo_root()

    if project_dir is not None:
        project_dir = resolve_project_dir(project_dir, project_id)
    else:
        project_dir = None
        for p in (repo_root() / "PROJECTS").glob("*"):
            if (p / "PROJECT.json").exists():
                manifest = read_manifest(p)
                if manifest.get("project_id") == project_id:
                    project_dir = p
                    break

    if not project_dir:
        raise ValueError(f"Project {project_id} not found")

    # Generate workflow ID
    workflows_dir = project_dir / "workflows"
    workflows_dir.mkdir(parents=True, exist_ok=True)
    
    existing = list(workflows_dir.glob("WF-*.json"))
    highest = 0
    for f in existing:
        try:
            num = int(f.stem.split("-")[1])
            highest = max(highest, num)
        except (IndexError, ValueError):
            pass
    workflow_id = f"WF-{highest + 1:04d}"

    # Build workflow definition
    workflow = {
        "schema_version": "1",
        "workflow_id": f"WF-{highest + 1:04d}",
        "project_id": project_id,
        "name": name,
        "version": "0.1.0",
        "status": "DRAFT",
        "description": description,
        "nodes": nodes,
        "edges": edges,
        "gates": gates or [],
        "created_at": now_utc(),
        "updated_at": now_utc(),
        "author": "cli",
        "metadata": {},
    }

    # Validate against schema
    from ..schemas import load_schemas, validate
    schemas = load_schemas(repo_root())
    errors = validate(workflow, schemas.get("workflow", {}))
    if errors:
        raise ValueError(f"Workflow validation failed: {errors}")

    # Write workflow file
    workflow_path = workflows_dir / f"{workflow_id}.json"
    workflow_path.write_text(json.dumps(workflow, indent=2, ensure_ascii=False), encoding="utf-8")

    return workflow_path
