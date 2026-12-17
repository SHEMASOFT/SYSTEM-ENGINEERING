"""Advanced subagent coordination: workspace isolation, verifier loop, and model routing (v0.14.0 / Increment 4.4)."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence


DEFAULT_ROUTING_POLICY: Dict[str, str] = {
    "shema-ai-architect": "reasoning",
    "shema-ai-security": "reasoning",
    "shema-ai-reviewer": "reasoning",
    "shema-ai-implementer": "balanced",
    "shema-ai-qa": "balanced",
    "shema-ai-devops": "balanced",
    "shema-ai-docs": "fast",
    "shema-ai-research": "fast",
}

_TIER_COST_WEIGHT = {
    "fast": 0.25,
    "balanced": 0.6,
    "reasoning": 1.0,
}


def route_model_tier(
    node: Dict[str, Any],
    *,
    policy: Optional[Dict[str, str]] = None,
    risk: str = "medium",
    is_critique_retry: bool = False,
) -> Dict[str, Any]:
    """Select declarative model tier (``fast`` / ``balanced`` / ``reasoning``) for a node."""
    table = dict(DEFAULT_ROUTING_POLICY)
    if policy:
        table.update(policy)

    agent = str(node.get("agent") or "").strip().lower()
    tier = table.get(agent, "balanced")
    if is_critique_retry or str(risk).lower() in {"high", "critical"}:
        tier = "reasoning"

    return {
        "node_id": node.get("node_id"),
        "agent": agent,
        "tier": tier,
        "cost_weight": _TIER_COST_WEIGHT.get(tier, 0.6),
    }


def run_verifier_loop(
    execute_fn: Callable[[Optional[Dict[str, Any]], int], Dict[str, Any]],
    verify_fn: Callable[[Dict[str, Any]], Dict[str, Any]],
    *,
    max_iterations: int = 2,
) -> Dict[str, Any]:
    """Run bounded ``implement -> verify -> critique -> fix`` loop.

    Escalates with ``needs_har=True`` when verification still fails after
    ``max_iterations`` attempts.
    """
    critique: Optional[Dict[str, Any]] = None
    history: List[Dict[str, Any]] = []
    limit = max(1, int(max_iterations))

    for iteration in range(1, limit + 1):
        exec_res = execute_fn(critique, iteration)
        ver_res = verify_fn(exec_res)
        history.append({
            "iteration": iteration,
            "exec_status": exec_res.get("status"),
            "verify_verdict": ver_res.get("verdict"),
        })
        if str(ver_res.get("verdict", "")).upper() == "PASS":
            return {
                "status": "COMPLETED",
                "iterations": iteration,
                "needs_har": False,
                "result": exec_res,
                "verification": ver_res,
                "history": history,
            }
        critique = {
            "iteration": iteration,
            "verdict": ver_res.get("verdict", "FAIL"),
            "issues": ver_res.get("issues") or [ver_res.get("detail") or "verification failed"],
        }

    return {
        "status": "FAILED",
        "iterations": limit,
        "needs_har": True,
        "critique": critique,
        "history": history,
    }


def build_targeted_verification_plan(
    project_dir: Path | str,
    changed_files: Sequence[str],
    *,
    depth: int = 2,
) -> Dict[str, Any]:
    """Use native CodeGraph to compute impacted modules, tests, and review risk tier."""
    from ..codegraph import (
        build_project_graph,
        find_impacted_tests,
        path_to_module_id,
        query_impact,
    )

    graph = build_project_graph(project_dir)
    changed_mods = [path_to_module_id(f) for f in changed_files if str(f).strip()]
    dependents: set[str] = set()
    dependencies: set[str] = set()
    for mod in changed_mods:
        imp = query_impact(graph, mod, depth=depth)
        dependents.update(imp.get("dependents", []))
        dependencies.update(imp.get("dependencies", []))

    impacted_tests = find_impacted_tests(graph, changed_mods, depth=max(depth, 3))
    risk = "high" if len(dependents) >= 3 else "medium"
    return {
        "backend": graph["backend"],
        "changed_modules": changed_mods,
        "impacted_dependents": sorted(dependents),
        "impacted_dependencies": sorted(dependencies),
        "impacted_tests": impacted_tests,
        "recommended_risk": risk,
        "recommended_tier": "reasoning" if risk == "high" else "balanced",
    }


class WaveWorkspaceIsolator:
    """Isolates parallel write-capable nodes in a wave and detects file conflicts on merge."""

    def __init__(self, project_dir: Path):
        self.project_dir = Path(project_dir).resolve()
        self._staging_root = Path(tempfile.mkdtemp(prefix="se-wave-iso-"))
        self._node_dirs: Dict[str, Path] = {}
        self._git_worktrees: List[Path] = []

    def _is_git_repo(self) -> bool:
        try:
            proc = subprocess.run(
                ["git", "rev-parse", "--is-inside-work-tree"],
                cwd=str(self.project_dir),
                capture_output=True,
                text=True,
                timeout=5,
            )
            return proc.returncode == 0 and proc.stdout.strip() == "true"
        except Exception:
            return False

    def prepare_node_workspace(self, node_id: str) -> Path:
        """Allocate an isolated workspace for ``node_id`` (git worktree when possible, else copy)."""
        target = self._staging_root / node_id
        if self._is_git_repo():
            proc = subprocess.run(
                ["git", "worktree", "add", "--detach", str(target), "HEAD"],
                cwd=str(self.project_dir),
                capture_output=True,
                text=True,
                timeout=15,
            )
            if proc.returncode == 0:
                self._git_worktrees.append(target)
                self._node_dirs[node_id] = target
                return target

        shutil.copytree(
            self.project_dir,
            target,
            ignore=shutil.ignore_patterns(".git", "__pycache__", ".workflows"),
        )
        self._node_dirs[node_id] = target
        return target

    def merge_changes(self, changed_files_by_node: Dict[str, Sequence[str]]) -> Dict[str, Any]:
        """Merge non-overlapping relative file edits back into ``project_dir`` fail-closed."""
        seen_owners: Dict[str, str] = {}
        conflicts: List[Dict[str, str]] = []
        for node_id, rel_paths in sorted(changed_files_by_node.items()):
            for rel in rel_paths:
                norm = Path(rel).as_posix().lstrip("/")
                if norm in seen_owners and seen_owners[norm] != node_id:
                    conflicts.append({
                        "file": norm,
                        "node_a": seen_owners[norm],
                        "node_b": node_id,
                    })
                else:
                    seen_owners[norm] = node_id

        if conflicts:
            return {"status": "CONFLICT", "conflicts": conflicts, "merged_files": []}

        merged: List[str] = []
        for node_id, rel_paths in sorted(changed_files_by_node.items()):
            node_dir = self._node_dirs.get(node_id)
            if not node_dir:
                continue
            for rel in rel_paths:
                src = (node_dir / rel).resolve()
                dst = (self.project_dir / rel).resolve()
                src.relative_to(node_dir.resolve())
                dst.relative_to(self.project_dir)
                if src.is_file():
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(src, dst)
                    merged.append(Path(rel).as_posix())

        return {"status": "MERGED", "conflicts": [], "merged_files": sorted(set(merged))}

    def cleanup(self) -> None:
        for wt in self._git_worktrees:
            try:
                subprocess.run(
                    ["git", "worktree", "remove", "--force", str(wt)],
                    cwd=str(self.project_dir),
                    capture_output=True,
                    timeout=10,
                )
            except Exception:
                pass
        shutil.rmtree(self._staging_root, ignore_errors=True)
