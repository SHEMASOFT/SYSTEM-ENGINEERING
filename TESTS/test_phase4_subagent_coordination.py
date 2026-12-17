"""v0.14.0 (Increment 4.4 & 4.5) tests: workspace isolation, verifier loop, model routing & token benchmark."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "SCRIPTS"))
sys.path.insert(0, str(ROOT / "TESTS"))

import support
from se_core.memory.engine import MemoryEngine
from se_core.orchestration.context_envelope import build_context_envelope
from se_core.orchestration.coordination import (
    WaveWorkspaceIsolator,
    route_model_tier,
    run_verifier_loop,
)
from se_core.orchestration.design_context import build_sdd_odd_slice
from se_core.orchestration.memory_hooks import auto_recall_for_node
from se_core.paths import load_json
from se_core.skill_mcp_router import route_skills_and_mcps


class SubagentCoordinationAndTokenBenchmarkTests(unittest.TestCase):
    def test_wave_workspace_isolator_merges_disjoint_edits_and_blocks_conflicts(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = Path(td) / "PRJ-ISO-01"
            project.mkdir()
            (project / "a.txt").write_text("orig-a\n", encoding="utf-8")
            (project / "b.txt").write_text("orig-b\n", encoding="utf-8")

            iso = WaveWorkspaceIsolator(project)
            try:
                ws1 = iso.prepare_node_workspace("task-0001")
                ws2 = iso.prepare_node_workspace("task-0002")
                (ws1 / "a.txt").write_text("updated-a\n", encoding="utf-8")
                (ws2 / "b.txt").write_text("updated-b\n", encoding="utf-8")

                # Conflict detection when two nodes touch the same file
                conflict = iso.merge_changes({"task-0001": ["a.txt"], "task-0002": ["a.txt"]})
                self.assertEqual(conflict["status"], "CONFLICT")
                self.assertEqual(conflict["conflicts"][0]["file"], "a.txt")

                # Clean merge when edits are disjoint
                merged = iso.merge_changes({"task-0001": ["a.txt"], "task-0002": ["b.txt"]})
                self.assertEqual(merged["status"], "MERGED")
                self.assertEqual((project / "a.txt").read_text(encoding="utf-8"), "updated-a\n")
                self.assertEqual((project / "b.txt").read_text(encoding="utf-8"), "updated-b\n")
            finally:
                iso.cleanup()

    def test_verifier_loop_recovers_on_critique_and_escalates_to_har_when_exhausted(self) -> None:
        seen_critiques = []

        def exec_recover(critique, iteration):
            seen_critiques.append(critique)
            return {"status": "COMPLETED", "fixed": critique is not None}

        def verify_recover(res):
            return {"verdict": "PASS"} if res.get("fixed") else {"verdict": "FAIL", "issues": ["missing test"]}

        ok = run_verifier_loop(exec_recover, verify_recover, max_iterations=2)
        self.assertEqual(ok["status"], "COMPLETED")
        self.assertEqual(ok["iterations"], 2)
        self.assertFalse(ok["needs_har"])
        self.assertEqual(seen_critiques[1]["issues"], ["missing test"])

        # Persistent failure escalates to HAR
        fail = run_verifier_loop(
            lambda c, i: {"status": "COMPLETED"},
            lambda r: {"verdict": "FAIL", "issues": ["security violation"]},
            max_iterations=2,
        )
        self.assertEqual(fail["status"], "FAILED")
        self.assertTrue(fail["needs_har"])

    def test_model_routing_assigns_tiers_by_role_and_escalates_on_high_risk(self) -> None:
        fast = route_model_tier({"node_id": "n1", "agent": "shema-ai-docs"})
        deep = route_model_tier({"node_id": "n2", "agent": "shema-ai-security"})
        escalated = route_model_tier({"node_id": "n3", "agent": "shema-ai-docs"}, risk="high")
        self.assertEqual(fast["tier"], "fast")
        self.assertEqual(deep["tier"], "reasoning")
        self.assertEqual(escalated["tier"], "reasoning")

    def test_end_to_end_token_economy_benchmark_exceeds_45_percent_savings(self) -> None:
        """Benchmark combining SDD slice + Auto-Recall + JIT Skills + Context Envelope (>= 45% savings)."""
        with tempfile.TemporaryDirectory() as td:
            project = Path(td) / "PRJ-BENCH-01"
            support.make_project(project)
            project_id = load_json(project / "PROJECT.json")["project_id"]

            # 1. Large APPROVED SDD
            support.write_json(
                project / "sdds" / "SDD-0001.json",
                support.sdd(
                    project_id=project_id,
                    status="APPROVED",
                    summary="Architecture " + ("spec " * 250),
                    context="Context " + ("notes " * 250),
                    requirements_coverage=[],
                ),
            )
            # 2. 10 active memories
            mem = MemoryEngine(root=ROOT)
            for idx in range(10):
                mem.add(
                    project_id=project_id,
                    type="decision" if idx < 2 else "discovery",
                    content={"summary": f"Project convention {idx}: " + ("text " * 80)},
                    author="bench",
                    scope="project",
                    tags=["api"],
                    topic_key=f"bench:{idx}",
                    project_dir=project,
                )

            node = {
                "node_id": "task-0002",
                "agent": "shema-ai-implementer",
                "action": "execute:TASK-0002",
                "inputs": {"title": "Implement api schema", "dep_task_0001": "context:out_task_0001"},
            }
            full_context = {
                "out_task_0001": "A" * 3000,
                "noise_1": "B" * 3000,
                "noise_2": "C" * 3000,
            }
            skills = [
                {"name": f"skill-{i}", "description": f"Skill {i}", "triggers": {"keywords": ["api"] if i == 0 else ["unrelated"]}, "body": "Doc " * 200}
                for i in range(6)
            ]

            _, sdd_m = build_sdd_odd_slice(project, node, max_tokens=250)
            _, mem_m = auto_recall_for_node(mem, project_id, project, node, top_k=4, max_tokens=250)
            skill_res = route_skills_and_mcps(ROOT, node, agent_permissions=["READ_FILES"], skills_override=skills)
            _, env_m = build_context_envelope(
                node, full_context, project_id=project_id, workflow_id="WF-0001", execution_id="WEX-0001"
            )

            total_raw = (
                sdd_m["raw_tokens"]
                + mem_m["raw_tokens"]
                + skill_res["metrics"]["raw_tokens"]
                + env_m["raw_tokens"]
            )
            total_opt = (
                sdd_m["slice_tokens"]
                + mem_m["recalled_tokens"]
                + skill_res["metrics"]["routed_tokens"]
                + env_m["envelope_tokens"]
            )
            overall_savings_pct = ((total_raw - total_opt) / total_raw) * 100.0
            self.assertGreaterEqual(overall_savings_pct, 45.0, f"savings={overall_savings_pct:.1f}%")


if __name__ == "__main__":
    unittest.main()
