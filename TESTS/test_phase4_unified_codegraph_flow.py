"""End-to-end tests for Unified Python CodeGraph integrated across the full SE flow."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "SCRIPTS"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from se_core.codegraph import build_engineering_graph
from se_core.orchestration.compiler import compile_plan_to_workflow
from se_core.orchestration.coordination import build_targeted_verification_plan
from se_core.skill_mcp_router import route_skills_and_mcps


def _seed_sample_project(root: Path) -> None:
    app = root / "app"
    tests = root / "tests"
    tasks = root / "tasks"
    app.mkdir()
    tests.mkdir()
    tasks.mkdir()

    (app / "__init__.py").write_text("", encoding="utf-8")
    (app / "auth.py").write_text("def verify_token(t):\n    return bool(t)\n", encoding="utf-8")
    (app / "security_guard.py").write_text("import app.auth\ndef enforce(t):\n    return app.auth.verify_token(t)\n", encoding="utf-8")
    (app / "billing.py").write_text("def charge(n):\n    return n\n", encoding="utf-8")
    (tests / "test_security.py").write_text("import app.security_guard\n", encoding="utf-8")
    (tasks / "TASK-0001.json").write_text(
        json.dumps({
            "id": "TASK-0001",
            "title": "Harden app/auth.py token validation",
            "status": "READY",
        }),
        encoding="utf-8",
    )


class UnifiedCodeGraphFlowTests(unittest.TestCase):
    def test_unified_engineering_graph_links_governance_and_code(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _seed_sample_project(root)
            eg = build_engineering_graph(root)
            self.assertEqual(eg["schema"], "se.engineering-graph/1")
            self.assertEqual(eg["stats"]["governance_nodes"], 1)
            self.assertGreaterEqual(eg["stats"]["governance_code_links"], 1)
            linked = {(e["source"], e["target"]) for e in eg["governance_edges"]}
            self.assertIn(("TASK-0001", "app.auth"), linked)
            self.assertIn("app.billing", eg["untraced_modules"])

    def test_compiler_serializes_coupled_modules_and_keeps_independent_parallel(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _seed_sample_project(root)
            plan = {
                "contract": "se.plan/1",
                "project_id": "PRJ-GRAPH",
                "objective": "Parallel wave safety test",
                "dependencies": {"acyclic": True, "edges": []},
                "steps": [
                    {"order": 1, "task_id": "TASK-0001", "title": "Edit auth", "type": "implementation", "target_files": ["app/auth.py"]},
                    {"order": 2, "task_id": "TASK-0002", "title": "Edit security guard", "type": "implementation", "target_files": ["app/security_guard.py"]},
                    {"order": 3, "task_id": "TASK-0003", "title": "Edit billing", "type": "implementation", "target_files": ["app/billing.py"]},
                ],
            }
            wf = compile_plan_to_workflow(plan, code_root=root)
            conflict_edges = wf["metadata"]["codegraph_conflict_edges"]
            self.assertEqual(len(conflict_edges), 1)
            self.assertEqual(conflict_edges[0]["from"], "task-0001")
            self.assertEqual(conflict_edges[0]["to"], "task-0002")
            waves = wf["metadata"]["waves"]
            # Wave 0 can run task-0001 and independent task-0003 in parallel; task-0002 moves to Wave 1
            self.assertEqual(len(waves), 2)
            self.assertIn("task-0001", waves[0])
            self.assertIn("task-0003", waves[0])
            self.assertEqual(waves[1], ["task-0002"])

    def test_targeted_verification_plan_discovers_impacted_tests(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _seed_sample_project(root)
            vplan = build_targeted_verification_plan(root, ["app/auth.py"])
            self.assertIn("app.security_guard", vplan["impacted_dependents"])
            self.assertIn("tests/test_security.py", vplan["impacted_tests"])

    def test_skill_router_expands_changed_files_via_codegraph(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _seed_sample_project(root)
            skills_override = [
                {
                    "name": "sec-audit",
                    "description": "Security audit skill",
                    "triggers": {"file_globs": ["*security_guard*"]},
                    "requires_write": False,
                    "body": "Run security checklist",
                }
            ]
            res = route_skills_and_mcps(
                ROOT,
                {"node_id": "N1", "agent": "shema-ai-implementer", "action": "edit"},
                changed_files=["app/auth.py"],
                skills_override=skills_override,
                project_dir=root,
            )
            self.assertIn("app/security_guard.py", res["codegraph_expanded_files"])
            self.assertEqual([s["name"] for s in res["activated_skills"]], ["sec-audit"])

    def test_se_graph_cli_json_and_unified(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _seed_sample_project(root)
            proc = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "SCRIPTS" / "se.py"),
                    "graph",
                    "--project",
                    str(root),
                    "--impact",
                    "app.auth",
                    "--tests",
                    "--unified",
                    "--json",
                ],
                cwd=str(ROOT),
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["schema"], "se.engineering-graph/1")
            self.assertIn("app.security_guard", payload["impact"]["dependents"])
            self.assertIn("tests/test_security.py", payload["impacted_tests"])


if __name__ == "__main__":
    unittest.main()
