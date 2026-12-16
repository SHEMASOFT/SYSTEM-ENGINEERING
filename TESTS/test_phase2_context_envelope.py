"""Phase 2 (Increment 2.4) tests: unified Context Envelope & token economy benchmark."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "SCRIPTS"))
sys.path.insert(0, str(ROOT / "TESTS"))

import support
from se_core.orchestration.compiler import compile_project_plan
from se_core.orchestration.context_envelope import (
    aggregate_envelope_metrics,
    build_context_envelope,
)
from se_core.orchestration.engine import OrchestrationEngine
from se_core.paths import load_json


class ContextEnvelopeTokenEconomyTests(unittest.TestCase):
    def test_context_envelope_drops_unrelated_keys_compacts_large_values_and_measures_savings(self) -> None:
        node = {
            "node_id": "task-0002",
            "inputs": {
                "dep_task_0001": "context:out_task_0001",
            },
        }
        full_context = {
            "out_task_0001": "A" * 4000,  # oversized referenced value -> compacted
            "unrelated_log_1": "B" * 3000,  # unreferenced -> dropped
            "unrelated_log_2": "C" * 3000,  # unreferenced -> dropped
            "har_id": "HAR-0001",  # continuity key -> preserved
        }

        envelope, metrics = build_context_envelope(
            node,
            full_context,
            project_id="PRJ-DEMO-01",
            workflow_id="WF-0001",
            execution_id="WEX-0001",
            max_value_chars=400,
        )

        self.assertIn("out_task_0001", envelope)
        self.assertIn("har_id", envelope)
        self.assertNotIn("unrelated_log_1", envelope)
        self.assertNotIn("unrelated_log_2", envelope)
        self.assertTrue(envelope["out_task_0001"]["_compacted"])
        self.assertGreater(metrics["tokens_saved"], 0)
        self.assertGreater(metrics["savings_pct"], 80.0)
        self.assertEqual(metrics["keys_compacted"], ["out_task_0001"])
        self.assertEqual(metrics["keys_dropped"], ["unrelated_log_1", "unrelated_log_2"])

        agg = aggregate_envelope_metrics({"task-0002": metrics})
        self.assertEqual(agg["total_tokens_saved"], metrics["tokens_saved"])
        self.assertGreater(agg["savings_pct"], 80.0)

    def test_workflow_execution_records_context_envelope_savings_in_telemetry(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = Path(td) / "PRJ-P2-ENV"
            support.make_project(project)
            project_id = load_json(project / "PROJECT.json")["project_id"]

            support.write_json(
                project / "tasks" / "TASK-0001.json",
                support.task(id="TASK-0001", status="READY", dependencies=[]),
            )
            support.write_json(
                project / "tasks" / "TASK-0002.json",
                support.task(id="TASK-0002", status="READY", dependencies=["TASK-0001"]),
            )

            wf, _ = compile_project_plan(project, save=True, emit_artifacts=False)

            seen_contexts: dict[str, dict] = {}

            def fake_execute_node(node, proj_dir, ctx, workflow):
                nid = node["node_id"]
                seen_contexts[nid] = dict(ctx)
                if nid == "task-0001":
                    return {
                        "status": "COMPLETED",
                        "outputs": {
                            "out_task_0001": "X" * 3200,
                            "extra_noise": "Y" * 3200,
                        },
                    }
                return {"status": "COMPLETED", "outputs": {"out_task_0002": "done"}}

            engine = OrchestrationEngine(root=ROOT)
            with patch.object(engine, "_execute_node", side_effect=fake_execute_node):
                result = engine.execute(
                    workflow_id=wf["workflow_id"],
                    project_id=project_id,
                    project_dir=project,
                )

            self.assertEqual(result["status"], "COMPLETED")
            env_tel = result["workflow_telemetry"]["context_envelope"]
            self.assertGreater(env_tel["total_tokens_saved"], 0)
            self.assertGreater(env_tel["savings_pct"], 50.0)
            self.assertTrue(seen_contexts["task-0002"]["out_task_0001"]["_compacted"])
            self.assertNotIn("extra_noise", seen_contexts["task-0002"])


if __name__ == "__main__":
    unittest.main()
