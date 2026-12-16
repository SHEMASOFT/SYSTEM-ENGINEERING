"""Phase 2 (Increment 2.3) tests: durable MANUAL gate pause with PAUSED(har_id) and resume."""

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
from se_core.orchestration.checkpoint import CheckpointManager
from se_core.orchestration.compiler import compile_project_plan
from se_core.orchestration.engine import OrchestrationEngine
from se_core.orchestration.schemas import load_execution_schema
from se_core.paths import load_json
from se_core.schemas import validate
from se_core.state import get_state_store


class DurableManualGateHarTests(unittest.TestCase):
    def test_manual_gate_pauses_with_har_and_resumes_without_rerunning_completed_nodes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = Path(td) / "PRJ-P2-HAR"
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

            wf, _ = compile_project_plan(
                project,
                save=True,
                pause_on_manual_gate=True,
                emit_artifacts=False,
                gate_map={"TASK-0002": "G5"},
            )

            executed_nodes: list[str] = []

            def fake_execute_node(node, proj_dir, ctx, workflow):
                executed_nodes.append(node["node_id"])
                return {
                    "status": "COMPLETED",
                    "outputs": {f"out_{node['node_id'].replace('-', '_')}": "ok"},
                }

            def fake_eval_gate(proj_dir, gate_id):
                if gate_id == "G5":
                    return {"status": "MANUAL", "detail": "Human release attestation required"}
                return {"status": "PASS", "detail": "ok"}

            engine = OrchestrationEngine(root=ROOT)
            with (
                patch.object(engine, "_execute_node", side_effect=fake_execute_node),
                patch("se_core.orchestration.engine.evaluate_gate", side_effect=fake_eval_gate),
            ):
                paused = engine.execute(
                    workflow_id=wf["workflow_id"],
                    project_id=project_id,
                    project_dir=project,
                )

            exec_schema = load_execution_schema()
            self.assertEqual(paused["status"], "PAUSED")
            self.assertEqual(validate(paused, exec_schema), [])
            self.assertEqual(paused["current_node"], "task-0002")
            self.assertEqual(executed_nodes, ["task-0001"])

            har_id = paused["context"]["har_id"]
            cp_id = paused["context"]["checkpoint_id"]
            self.assertTrue(har_id.startswith("HAR-"))
            self.assertTrue(cp_id.startswith("CP-"))

            # Verify durable checkpoint has PAUSED + har_id
            cp = CheckpointManager(project).load(cp_id)
            self.assertEqual(cp["status"], "PAUSED")
            self.assertEqual(cp["har_id"], har_id)
            self.assertEqual(cp["completed_nodes"], ["task-0001"])

            # Verify durable HAR exists in SQLiteStore with exact resume command
            with get_state_store(project) as store:
                har = store.load_har(har_id)
                self.assertIsNotNone(har)
                self.assertEqual(har["state"], "OPEN")
                self.assertIn(cp_id, har["resume"]["command"])
                self.assertIn(wf["workflow_id"], har["resume"]["command"])

            # Attempting to resume BEFORE HAR is answered must stay PAUSED (fail-closed)
            with (
                patch.object(engine, "_execute_node", side_effect=fake_execute_node),
                patch("se_core.orchestration.engine.evaluate_gate", side_effect=fake_eval_gate),
            ):
                still_paused = engine.execute(
                    workflow_id=wf["workflow_id"],
                    project_id=project_id,
                    resume_from_checkpoint=cp_id,
                    project_dir=project,
                )
            self.assertEqual(still_paused["status"], "PAUSED")
            self.assertEqual(executed_nodes, ["task-0001"])

            # Answer HAR and resume -> completes task-0002 without re-running task-0001
            with get_state_store(project) as store:
                store.update_har(har_id, {"state": "ANSWERED", "answer": {"approved": True}})

            with (
                patch.object(engine, "_execute_node", side_effect=fake_execute_node),
                patch("se_core.orchestration.engine.evaluate_gate", side_effect=fake_eval_gate),
            ):
                resumed = engine.execute(
                    workflow_id=wf["workflow_id"],
                    project_id=project_id,
                    resume_from_checkpoint=cp_id,
                    project_dir=project,
                )

            self.assertEqual(resumed["status"], "COMPLETED")
            self.assertEqual(validate(resumed, exec_schema), [])
            self.assertEqual(executed_nodes, ["task-0001", "task-0002"])
            self.assertIn(har_id, resumed["gate_results"]["G5"]["detail"])


if __name__ == "__main__":
    unittest.main()
