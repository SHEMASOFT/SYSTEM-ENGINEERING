"""Phase 3 (Increment 3.2) tests: modular services facade & command catalog audit."""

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
from se_core.services import (
    audit_command_catalog,
    execute_workflow,
    inspect_project_orchestration,
    plan_and_compile,
)


class ModularServicesTests(unittest.TestCase):
    def test_orchestration_service_compile_pause_and_inspect(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = Path(td) / "PRJ-SVC-01"
            support.make_project(project)
            support.write_json(
                project / "tasks" / "TASK-0001.json",
                support.task(id="TASK-0001", status="READY", dependencies=[]),
            )
            support.write_json(
                project / "tasks" / "TASK-0002.json",
                support.task(id="TASK-0002", status="READY", dependencies=["TASK-0001"]),
            )

            wf, wf_path = plan_and_compile(
                project,
                save=True,
                pause_on_manual_gate=True,
                emit_artifacts=False,
                gate_map={"TASK-0002": "G5"},
            )
            self.assertTrue(wf_path.exists())

            def fake_node(node, proj_dir, ctx, workflow):
                return {"status": "COMPLETED", "outputs": {f"out_{node['node_id'].replace('-', '_')}": "ok"}}

            def fake_gate(proj_dir, gate_id):
                return {"status": "MANUAL", "detail": "Human signoff required"}

            with (
                patch("se_core.orchestration.engine.OrchestrationEngine._execute_node", side_effect=fake_node),
                patch("se_core.orchestration.engine.evaluate_gate", side_effect=fake_gate),
            ):
                res = execute_workflow(project, wf["workflow_id"])

            self.assertEqual(res["status"], "PAUSED")

            snapshot = inspect_project_orchestration(project)
            self.assertEqual(snapshot["summary"]["workflow_count"], 1)
            self.assertEqual(snapshot["summary"]["paused_checkpoints"], 1)
            self.assertEqual(snapshot["summary"]["open_hars"], 1)
            self.assertEqual(snapshot["workflows"][0]["waves"], [["task-0001"], ["task-0002"]])

    def test_command_catalog_audit_reports_structured_parity(self) -> None:
        report = audit_command_catalog(ROOT)
        self.assertIn(report["status"], {"PASS", "FAIL"})
        self.assertGreaterEqual(report["declared_count"], 27)
        self.assertGreaterEqual(report["cli_count"], 27)
        self.assertIsInstance(report["missing_in_cli"], list)
        self.assertIsInstance(report["undocumented_in_catalog"], list)


if __name__ == "__main__":
    unittest.main()
