"""Regression tests for the 3 dogfooding bugs found against PROJECTS/SHEMASEG."""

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

from se_core.codegraph import build_project_graph
from se_core.specialty_packs import detect_project_specialties


class DogfoodRegressionTests(unittest.TestCase):
    def test_specialty_packs_and_codegraph_ignore_harness_dirs_and_markdown_docs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".opencode" / "agent").mkdir(parents=True)
            (root / ".opencode" / "package.json").write_text('{"name": "opencode"}', encoding="utf-8")
            (root / ".opencode" / "agent" / "security.md").write_text("# security", encoding="utf-8")
            (root / ".agents" / "skills").mkdir(parents=True)
            (root / ".agents" / "skills" / "helper.py").write_text("def x(): pass\n", encoding="utf-8")
            (root / "docs").mkdir()
            (root / "docs" / "migration-master-003.md").write_text("# migration note", encoding="utf-8")
            (root / "docs" / "security-overview.md").write_text("# security overview", encoding="utf-8")

            packs = detect_project_specialties(root)
            self.assertEqual(packs["detected_packs"], [])

            graph = build_project_graph(root)
            self.assertEqual(graph["stats"]["nodes"], 0)

    def test_se_gate_all_json_evaluates_all_gates(self) -> None:
        proc = subprocess.run(
            [
                sys.executable,
                str(ROOT / "SCRIPTS" / "se.py"),
                "gate",
                "--project",
                str(ROOT / "DOCS" / "initiatives" / "AEO"),
                "--all",
                "--json",
            ],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            check=False,
        )
        data = json.loads(proc.stdout)
        self.assertIn("gates", data.get("details") or {})
        gate_ids = [g["id"] for g in data["details"]["gates"]]
        self.assertIn("G0", gate_ids)
        self.assertIn("G8", gate_ids)

    def test_se_plan_json_serializes_edges_as_arrays_without_schema_fail(self) -> None:
        sys.path.insert(0, str(ROOT / "TESTS"))
        import support  # noqa: E402

        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            master_ver = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
            (proj / "PROJECT.json").write_text(
                json.dumps({
                    "schema_version": "1",
                    "project_id": "PRJ-EDGE",
                    "name": "Edge Test",
                    "owner": "team",
                    "domains": ["software"],
                    "criticality": "low",
                    "lifecycle_state": "PLANNING",
                    "blocked": False,
                    "version": "0.1.0",
                    "master_system_version": master_ver,
                    "created_at": "2026-12-18T00:00:00Z",
                    "updated_at": "2026-12-18T00:00:00Z",
                }),
                encoding="utf-8",
            )
            tasks_dir = proj / "tasks"
            tasks_dir.mkdir()
            t1 = support.task(id="TASK-0001", project_id="PRJ-EDGE", status="READY")
            t1["dependencies"] = []
            t2 = support.task(id="TASK-0002", project_id="PRJ-EDGE", status="READY")
            t2["dependencies"] = ["TASK-0001"]
            (tasks_dir / "TASK-0001.json").write_text(json.dumps(t1), encoding="utf-8")
            (tasks_dir / "TASK-0002.json").write_text(json.dumps(t2), encoding="utf-8")

            proc = subprocess.run(
                [sys.executable, str(ROOT / "SCRIPTS" / "se.py"), "plan", "--project", str(proj), "--json"],
                cwd=str(ROOT),
                capture_output=True,
                text=True,
                check=False,
            )
            env = json.loads(proc.stdout)
            self.assertNotIn("schema_issues", env.get("source", {}))
            self.assertEqual(env["dependencies"]["edges"], [["TASK-0001", "TASK-0002"]])


if __name__ == "__main__":
    unittest.main()
