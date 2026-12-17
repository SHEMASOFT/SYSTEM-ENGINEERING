"""v0.14.0 (Increment 4.2) tests: budgeted Auto-Recall, selective Auto-Capture, and Git promotion."""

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
from se_core.orchestration.memory_hooks import (
    auto_capture_node_memory,
    auto_recall_for_node,
)
from se_core.paths import load_json


class AutoMemoryBudgetTests(unittest.TestCase):
    def test_auto_recall_enforces_top_k_token_budget_and_flags_promotion_candidates(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = Path(td) / "PRJ-MEM-04"
            support.make_project(project)
            project_id = load_json(project / "PROJECT.json")["project_id"]
            engine = MemoryEngine(root=ROOT)

            # Seed 12 verbose active memories
            for idx in range(12):
                engine.add(
                    project_id=project_id,
                    type="constraint" if idx == 0 else "discovery",
                    content={"summary": f"Auth rule #{idx}: " + ("detail " * 80)},
                    author="test",
                    scope="project",
                    tags=["auth", f"tag-{idx}"],
                    topic_key=f"topic:{idx}",
                    metadata={"citations": 3 if idx == 0 else 0},
                    project_dir=project,
                )

            node = {
                "node_id": "task-0001",
                "agent": "shema-ai-implementer",
                "action": "execute:TASK-0001",
                "inputs": {"title": "Update auth validation"},
            }
            recalled, metrics = auto_recall_for_node(
                engine, project_id, project, node, top_k=5, max_tokens=300
            )

            self.assertGreaterEqual(len(recalled), 1)
            self.assertLessEqual(len(recalled), 5)
            self.assertLessEqual(metrics["recalled_tokens"], 300)
            self.assertGreater(metrics["savings_pct"], 70.0)
            self.assertEqual(len(metrics["promotion_candidates"]), 1)

    def test_auto_capture_selectively_persists_failures_and_decisions_only(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = Path(td) / "PRJ-MEM-CAP"
            support.make_project(project)
            project_id = load_json(project / "PROJECT.json")["project_id"]
            engine = MemoryEngine(root=ROOT)

            node = {"node_id": "task-0001", "agent": "shema-ai-implementer"}

            # Low-value noise output is NOT captured
            ignored = auto_capture_node_memory(
                engine, project_id, project, "WF-0001", node,
                {"status": "COMPLETED", "outputs": {"raw_stdout": "ok"}},
            )
            self.assertIsNone(ignored)

            # Failure IS captured as constraint with deterministic topic_key and TTL
            captured_fail = auto_capture_node_memory(
                engine, project_id, project, "WF-0001", node,
                {"status": "FAILED", "error": "timeout on db pool"},
            )
            self.assertIsNotNone(captured_fail)
            self.assertEqual(captured_fail["type"], "constraint")
            self.assertEqual(captured_fail["topic_key"], "failure:WF-0001:task-0001")
            self.assertTrue(captured_fail.get("review_after"))


if __name__ == "__main__":
    unittest.main()
