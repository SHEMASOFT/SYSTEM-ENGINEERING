"""Orchestration module for SYSTEM-ENGINEERING."""

from .engine import OrchestrationEngine
from .schemas import load_workflow_schema, load_execution_schema
from .compiler import (
    compile_plan_to_workflow,
    compile_project_plan,
    save_compiled_workflow,
)
from .context_envelope import (
    aggregate_envelope_metrics,
    build_context_envelope,
    estimate_tokens,
)
from .artifacts_emitter import emit_node_execution_records, emit_workflow_rdd
from .design_context import build_sdd_odd_slice
from .memory_hooks import auto_capture_node_memory, auto_recall_for_node
from .coordination import WaveWorkspaceIsolator, route_model_tier, run_verifier_loop

__all__ = [
    "OrchestrationEngine",
    "load_workflow_schema",
    "load_execution_schema",
    "compile_plan_to_workflow",
    "compile_project_plan",
    "save_compiled_workflow",
    "build_context_envelope",
    "aggregate_envelope_metrics",
    "estimate_tokens",
    "emit_node_execution_records",
    "emit_workflow_rdd",
    "build_sdd_odd_slice",
    "auto_recall_for_node",
    "auto_capture_node_memory",
    "WaveWorkspaceIsolator",
    "route_model_tier",
    "run_verifier_loop",
]
