"""Phase 2 (Increment 2.1) tests: Plan -> Workflow DAG compiler."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "SCRIPTS"))

from se_core.orchestration.compiler import (
    compile_plan_to_workflow,
    compile_project_plan,
    save_compiled_workflow,
)
from se_core.paths import write_json_atomic
from se_core.schemas import load_schemas, validate


def _sample_plan(acyclic: bool = True) -> dict:
    return {
        "contract": "se.plan/1",
        "operation": "plan",
        "status": "PASS",
        "objective": "Deliver feature X",
        "project_id": "PRJ-DEMO-01",
        "steps": [
            {
                "order": 1,
                "task_id": "TASK-0001",
                "title": "Design schema",
                "type": "architecture",
                "status": "READY",
                "dependencies": [],
                "related_requirements": ["REQ-0001"],
            },
            {
                "order": 2,
                "task_id": "TASK-0002",
                "title": "Implement backend",
                "type": "implementation",
                "status": "READY",
                "dependencies": ["TASK-0001"],
                "related_requirements": ["REQ-0001"],
            },
            {
                "order": 3,
                "task_id": "TASK-0003",
                "title": "Security review",
                "type": "security",
                "status": "READY",
                "dependencies": ["TASK-0001"],
                "related_requirements": ["REQ-0001"],
            },
            {
                "order": 4,
                "task_id": "TASK-0004",
                "title": "QA integration suite",
                "type": "qa",
                "status": "READY",
                "dependencies": ["TASK-0002", "TASK-0003"],
                "related_requirements": ["REQ-0001"],
            },
        ],
        "dependencies": {
            "acyclic": acyclic,
            "edges": [
                ["TASK-0001", "TASK-0002"],
                ["TASK-0001", "TASK-0003"],
                ["TASK-0002", "TASK-0004"],
                ["TASK-0003", "TASK-0004"],
            ],
        },
    }


class PlanToWorkflowCompilerTests(unittest.TestCase):
    def test_compile_plan_generates_valid_dag_with_waves_and_roles(self) -> None:
        wf = compile_plan_to_workflow(
            _sample_plan(),
            workflow_id="WF-0007",
            gate_map={"TASK-0004": "G4"},
        )
        schemas = load_schemas(ROOT)
        self.assertEqual(validate(wf, schemas["workflow"]), [])

        # Waves: [task-0001] -> [task-0002, task-0003] -> [task-0004]
        self.assertEqual(
            wf["metadata"]["waves"],
            [["task-0001"], ["task-0002", "task-0003"], ["task-0004"]],
        )
        by_id = {n["node_id"]: n for n in wf["nodes"]}
        self.assertEqual(by_id["task-0001"]["agent"], "shema-ai-architect")
        self.assertEqual(by_id["task-0002"]["agent"], "shema-ai-implementer")
        self.assertEqual(by_id["task-0003"]["agent"], "shema-ai-security")
        self.assertEqual(by_id["task-0004"]["agent"], "shema-ai-qa")
        self.assertEqual(by_id["task-0004"]["gate"], "G4")
        self.assertEqual(by_id["task-0004"]["depends_on"], ["task-0002", "task-0003"])
        self.assertEqual(len(wf["edges"]), 4)

    def test_compile_plan_rejects_cyclic_plan(self) -> None:
        with self.assertRaises(ValueError):
            compile_plan_to_workflow(_sample_plan(acyclic=False))

    def test_compile_project_plan_persists_workflow_file(self) -> None:
        sys.path.insert(0, str(ROOT / "TESTS"))
        import support

        with tempfile.TemporaryDirectory() as td:
            project = Path(td) / "PRJ-COMP-01"
            support.make_project(project)
            support.write_json(
                project / "tasks" / "TASK-0001.json",
                support.task(id="TASK-0001", status="READY", dependencies=[]),
            )
            support.write_json(
                project / "tasks" / "TASK-0002.json",
                support.task(id="TASK-0002", status="READY", dependencies=["TASK-0001"]),
            )

            wf, path = compile_project_plan(project, save=True)
            self.assertIsNotNone(path)
            self.assertTrue(path.exists())
            self.assertEqual(wf["workflow_id"], "WF-0001")
            self.assertEqual(wf["metadata"]["waves"], [["task-0001"], ["task-0002"]])

            # Saving a second workflow assigns WF-0002
            wf2, path2 = compile_project_plan(project, save=True)
            self.assertEqual(wf2["workflow_id"], "WF-0002")
            self.assertTrue(path2.exists())


if __name__ == "__main__":
    unittest.main()
