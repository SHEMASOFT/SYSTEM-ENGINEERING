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

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from TESTS import support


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

    def test_graph_impact_resolves_ts_file_paths_posix_and_windows(self):
        from se_core.codegraph import build_project_graph, find_impacted_tests, query_impact

        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            src = proj / "apps" / "api" / "src"
            src.mkdir(parents=True)
            (src / "db.ts").write_text("export function connect() { return 1; }\n", encoding="utf-8")
            (src / "service.ts").write_text(
                "import { connect } from './db';\nexport function run() { return connect(); }\n",
                encoding="utf-8",
            )
            (src / "service.spec.ts").write_text(
                "import { run } from './service';\nexport const ok = run();\n",
                encoding="utf-8",
            )

            graph = build_project_graph(proj)
            for target in ("apps/api/src/db.ts", "apps\\api\\src\\db.ts", "apps.api.src.db"):
                imp = query_impact(graph, target, depth=2)
                self.assertEqual(imp["target"], "apps.api.src.db")
                self.assertIn("apps.api.src.service", imp["dependents"])
                tests = find_impacted_tests(graph, [target], depth=3)
                self.assertIn("apps/api/src/service.spec.ts", tests)

    def test_graph_unified_json_is_ascii_safe_for_cp1252(self):
        with tempfile.TemporaryDirectory() as tmp:
            proj = support.make_full_project(Path(tmp) / "p")
            task_path = proj / "tasks" / "TASK-0001.json"
            task = json.loads(task_path.read_text(encoding="utf-8"))
            task["title"] = "Auditoría inmutable — validación → producción ✓"
            support.write_json(task_path, task)

            proc = subprocess.run(
                [sys.executable, str(ROOT / "SCRIPTS" / "se.py"), "graph", "--project", str(proj), "--unified", "--json"],
                cwd=str(ROOT),
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            # Must encode cleanly on Windows cp1252 consoles without PYTHONIOENCODING=utf-8
            proc.stdout.encode("cp1252")
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["schema"], "se.engineering-graph/1")

    def test_plan_json_excludes_resolved_unknowns_from_discovery_and_adr(self):
        with tempfile.TemporaryDirectory() as tmp:
            proj = support.make_full_project(Path(tmp) / "p")
            disc_path = proj / "discovery.json"
            disc = json.loads(disc_path.read_text(encoding="utf-8"))
            disc["unknowns"] = [
                {"id": "UNK-0001", "question": "Objective?", "impact": "high"},
                {"id": "UNK-0003", "question": "Tech stack?", "impact": "high"},
                {"id": "UNK-0004", "question": "Budget?", "impact": "high"},
            ]
            disc["metadata"] = {
                "refresh": {
                    "unknowns_resolution": {
                        "UNK-0001": "RESOLVED - OBJ-0001",
                        "UNK-0004": "OPEN - pending owner",
                    }
                }
            }
            support.write_json(disc_path, disc)

            dec_dir = proj / "decisions"
            dec_dir.mkdir(exist_ok=True)
            support.write_json(
                dec_dir / "ADR-0006.json",
                {
                    "schema_version": "1",
                    "decision_id": "ADR-0006",
                    "project_id": "PRJ-TEST",
                    "category": "architecture",
                    "date": "2026-12-19",
                    "context": "Tech eval",
                    "problem": "Pick stack",
                    "options_considered": [{"option": "NestJS + PG"}],
                    "decision": "NestJS + PG",
                    "reason": "Best fit",
                    "consequences": "Closes UNK-0003",
                    "affected_components": ["discovery.json"],
                    "status": "ACCEPTED",
                    "author": "owner",
                    "created_at": "2026-12-19T00:00:00Z",
                    "updated_at": "2026-12-19T00:00:00Z",
                    "metadata": {"closes_unknown": "UNK-0003"},
                },
            )

            proc = subprocess.run(
                [sys.executable, str(ROOT / "SCRIPTS" / "se.py"), "plan", "--project", str(proj), "--json"],
                cwd=str(ROOT),
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)
            env = json.loads(proc.stdout)
            self.assertEqual([u["id"] for u in env["uncertainties"]], ["UNK-0004"])

    def test_observe_counts_non_execution_and_execution_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            proj = support.make_full_project(Path(tmp) / "p")
            code, out = support.run_cli("observe", "--project", str(proj))
            self.assertEqual(code, 0, out)
            self.assertIn("EVIDENCE:    2", out)

            code_j, out_j = support.run_cli("observe", "--project", str(proj), "--json")
            self.assertEqual(code_j, 0, out_j)
            data = json.loads(out_j)
            self.assertEqual(len(data["evidence"]), 2)
            self.assertIn("EVD-0001", {e["id"] for e in data["evidence"]})


if __name__ == "__main__":
    unittest.main()
