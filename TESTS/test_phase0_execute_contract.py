"""P0-05 regressions: execute/intent/plan/CON-05/observe coherence."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import support  # noqa: E402

from se_core.schemas import validate  # noqa: E402


def _load(out):
    return json.loads(out)


class ExecuteContractTests(unittest.TestCase):
    def _project(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        return support.make_full_project(Path(tmp.name) / "p")

    def _write_task(self, project, task):
        support.write_json(project / "tasks" / f"{task['id']}.json", task)

    def test_execute_actual_results_validate_against_schema(self):
        project = self._project()
        path = project / "tasks" / "TASK-0001.json"
        task = json.loads(path.read_text(encoding="utf-8"))
        task["status"] = "READY"
        support.write_json(path, task)

        code, out = support.run_cli(
            "execute", "--project", str(project), "--task", "TASK-0001", "--json"
        )
        self.assertEqual(code, 0, out)
        data = _load(out)
        errors = validate(data, support.schemas()["execute"])
        self.assertEqual(errors, [], errors)
        result = data["results"][0]
        self.assertIsInstance(result["evidence"], dict)
        self.assertIsInstance(result["artifact"], dict)
        self.assertIsInstance(result["receipt"], dict)

    def test_execute_chain_refreshes_task_state_between_nodes(self):
        project = self._project()
        # TASK-0001 is DONE already; make a fresh chain TASK-0002 -> TASK-0003.
        first = support.task(
            id="TASK-0002",
            status="READY",
            dependencies=[],
            related_requirements=["REQ-0001"],
            metadata={"action": {"kind": "write_file", "path": "a.txt", "content": "a"}},
        )
        second = support.task(
            id="TASK-0003",
            status="READY",
            dependencies=["TASK-0002"],
            related_requirements=["REQ-0001"],
            metadata={"action": {"kind": "write_file", "path": "b.txt", "content": "b"}},
        )
        self._write_task(project, first)
        self._write_task(project, second)

        code, out = support.run_cli("execute", "--project", str(project), "--json")
        self.assertEqual(code, 0, out)
        data = _load(out)
        self.assertEqual(data["status"], "PASS")
        by_id = {r["task_id"]: r for r in data["results"]}
        self.assertTrue(by_id["TASK-0002"]["success"])
        self.assertTrue(by_id["TASK-0003"]["success"])
        self.assertEqual(
            json.loads((project / "tasks" / "TASK-0003.json").read_text(encoding="utf-8"))["status"],
            "DONE",
        )

    def test_dry_run_does_not_block_dependents_on_disk(self):
        project = self._project()
        first = support.task(
            id="TASK-0002",
            status="READY",
            dependencies=[],
            related_requirements=["REQ-0001"],
        )
        second = support.task(
            id="TASK-0003",
            status="READY",
            dependencies=["TASK-0002"],
            related_requirements=["REQ-0001"],
        )
        self._write_task(project, first)
        self._write_task(project, second)

        code, out = support.run_cli(
            "execute", "--project", str(project), "--dry-run", "--json"
        )
        self.assertEqual(code, 0, out)
        on_disk = json.loads(
            (project / "tasks" / "TASK-0003.json").read_text(encoding="utf-8")
        )
        self.assertEqual(on_disk["status"], "READY")

    def test_execute_refuses_cancelled_and_blocked_tasks(self):
        project = self._project()
        cancelled = support.task(
            id="TASK-0002",
            status="CANCELLED",
            related_requirements=["REQ-0001"],
        )
        blocked = support.task(
            id="TASK-0003",
            status="BLOCKED",
            related_requirements=["REQ-0001"],
            blocked_reason="waiting",
            resolution_path="resolve",
        )
        self._write_task(project, cancelled)
        self._write_task(project, blocked)

        code, out = support.run_cli(
            "execute", "--project", str(project), "--task", "TASK-0002", "--json"
        )
        self.assertEqual(code, 1, out)
        data = _load(out)
        self.assertEqual(data["status"], "FAIL")
        self.assertTrue(data["results"][0]["skipped"])
        self.assertFalse(data["results"][0]["success"])

        code, out = support.run_cli(
            "execute", "--project", str(project), "--task", "TASK-0003", "--json"
        )
        self.assertEqual(code, 1, out)
        self.assertEqual(_load(out)["results"][0]["status"], "SKIPPED (BLOCKED)")

    def test_plan_create_tasks_scaffolds_implement_action(self):
        project = support.make_project(Path(self._tempdir()) / "p")
        support.write_json(
            project / "requirements" / "REQ-0001.json",
            support.requirement(status="APPROVED"),
        )
        code, out = support.run_cli(
            "plan", "--project", str(project), "--create-tasks"
        )
        self.assertEqual(code, 0, out)
        task_path = project / "tasks" / "TASK-0001.json"
        task = json.loads(task_path.read_text(encoding="utf-8"))
        self.assertIn("IMPLEMENT", task["authorized_actions"])
        self.assertEqual(validate(task, support.schemas()["task"]), [])

    def test_observe_tolerates_empty_related_lists(self):
        project = self._project()
        support.write_json(
            project / "evidence" / "EVD-0099.json",
            support.evidence(
                id="EVD-0099",
                type="log",
                related_tasks=[],
                metadata={"execution": True},
            ),
        )
        support.write_json(
            project / "artifacts" / "ART-0099.json",
            support.artifact(artifact_id="ART-0099", produced_by=[]),
        )
        code, out = support.run_cli(
            "observe", "--project", str(project), "--json"
        )
        self.assertEqual(code, 0, out)
        data = _load(out)
        self.assertEqual(data["status"], "PASS")

    def test_consistency_con05_passes_after_real_execution(self):
        project = self._project()
        path = project / "tasks" / "TASK-0001.json"
        task = json.loads(path.read_text(encoding="utf-8"))
        task["status"] = "READY"
        # Add a receipt-producing run for TASK-0001, then verify CON-05 maps
        # receipts by task_id and accepts the real DONE receipt status.
        support.write_json(path, task)
        code, out = support.run_cli(
            "execute", "--project", str(project), "--task", "TASK-0001", "--json"
        )
        self.assertEqual(code, 0, out)

        code, out = support.run_cli(
            "health", "--project", str(project), "--scope", "consistency", "--json"
        )
        data = _load(out)
        findings = (
            data.get("findings")
            or data.get("details", {}).get("consistency", {}).get("findings", [])
        )
        con05 = [
            f for f in findings
            if f.get("id") == "CON-05" or f.get("control") == "CON-05"
        ]
        self.assertTrue(con05, data)
        self.assertTrue(
            all(f.get("status") == "PASS" for f in con05),
            [f for f in con05 if f.get("status") != "PASS"],
        )

    def _tempdir(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        return tmp.name


if __name__ == "__main__":
    unittest.main()
