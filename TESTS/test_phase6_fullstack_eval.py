"""End-to-end tests for Phase C (v0.16.0): Multi-Language CodeGraph, Full-Stack Packs, and Continuous Evaluation."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "SCRIPTS"
CONSOLE_DIR = ROOT / "SE-CONSOLE"
for p in (str(SCRIPTS_DIR), str(CONSOLE_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from se_core.codegraph import build_project_graph, query_impact
from se_core.evaluation import evaluate_project_runs, evaluate_runs
from se_core.specialty_packs import detect_project_specialties, get_specialty_slice


def _seed_fullstack_repo(root: Path) -> None:
    (root / "web" / "src").mkdir(parents=True)
    (root / "api").mkdir(parents=True)
    (root / "db" / "migrations").mkdir(parents=True)
    (root / ".github" / "workflows").mkdir(parents=True)
    (root / ".workflows" / "executions").mkdir(parents=True)

    # Frontend TypeScript
    (root / "web" / "package.json").write_text('{"name": "demo-web"}', encoding="utf-8")
    (root / "web" / "src" / "types.ts").write_text("export interface User { id: string; }\n", encoding="utf-8")
    (root / "web" / "src" / "App.tsx").write_text(
        "import { User } from './types';\nexport function App() { return null; }\n",
        encoding="utf-8",
    )

    # Backend Go + Python
    (root / "api" / "auth.py").write_text("def check_rbac():\n    return True\n", encoding="utf-8")
    (root / "api" / "server.go").write_text(
        'package api\nimport (\n  "fmt"\n)\ntype Server struct{}\nfunc Start() {}\n',
        encoding="utf-8",
    )

    # Database SQL with cross-file foreign key reference
    (root / "db" / "migrations" / "001_users.sql").write_text(
        "CREATE TABLE users (id INT PRIMARY KEY);\n",
        encoding="utf-8",
    )
    (root / "db" / "migrations" / "002_orders.sql").write_text(
        "CREATE TABLE orders (id INT PRIMARY KEY, user_id INT REFERENCES users(id));\n",
        encoding="utf-8",
    )

    # DevOps
    (root / "Dockerfile").write_text("FROM python:3.12-slim\n", encoding="utf-8")
    (root / ".github" / "workflows" / "ci.yml").write_text("name: CI\n", encoding="utf-8")

    # Execution telemetry records
    (root / ".workflows" / "executions" / "EX-1.json").write_text(
        json.dumps({
            "status": "COMPLETED",
            "agent": "shema-ai-implementer",
            "model_tier": "reasoning",
            "workflow_telemetry": {"retry_count": 0, "context_envelope": {"savings_pct": 62.5}},
        }),
        encoding="utf-8",
    )


class PhaseCFullStackEvalTests(unittest.TestCase):
    def test_multilanguage_codegraph_ts_go_sql_python(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _seed_fullstack_repo(root)
            graph = build_project_graph(root)
            langs = graph["stats"]["languages"]
            self.assertEqual(langs["typescript"], 2)
            self.assertEqual(langs["python"], 1)
            self.assertEqual(langs["go"], 1)
            self.assertEqual(langs["sql"], 2)

            # TS relative import edge: web.src.App -> web.src.types
            ts_impact = query_impact(graph, "web.src.types", depth=1)
            self.assertIn("web.src.App", ts_impact["dependents"])

            # SQL cross-file REFERENCES edge: 002_orders -> 001_users
            sql_impact = query_impact(graph, "db.migrations.001_users", depth=1)
            self.assertIn("db.migrations.002_orders", sql_impact["dependents"])

    def test_detect_fullstack_specialty_packs_and_budgeted_slice(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _seed_fullstack_repo(root)
            detected = detect_project_specialties(root)
            self.assertEqual(
                set(detected["detected_packs"]),
                {"frontend", "backend", "database", "devops", "appsec"},
            )
            sl = get_specialty_slice(["frontend", "database", "appsec"], max_chars=450)
            self.assertLessEqual(sl["chars"], 450)
            self.assertIn("[frontend]", sl["summary"])

    def test_continuous_evaluation_metrics_and_recommendations(self) -> None:
        runs = [
            {"status": "COMPLETED", "agent": "shema-ai-implementer", "model_tier": "reasoning", "workflow_telemetry": {"retry_count": 0, "context_envelope": {"savings_pct": 55.0}}},
            {"status": "COMPLETED", "agent": "shema-ai-implementer", "model_tier": "reasoning", "workflow_telemetry": {"retry_count": 0, "context_envelope": {"savings_pct": 50.0}}},
            {"status": "COMPLETED", "agent": "shema-ai-reviewer", "model_tier": "reasoning", "workflow_telemetry": {"retry_count": 0, "context_envelope": {"savings_pct": 45.0}}},
            {"status": "PAUSED", "har_id": "HAR-0001", "agent": "shema-ai-architect", "model_tier": "balanced", "workflow_telemetry": {"retry_count": 1, "context_envelope": {"savings_pct": 20.0}}},
            {"status": "FAILED", "har_id": "HAR-0002", "agent": "shema-ai-implementer", "model_tier": "balanced", "workflow_telemetry": {"retry_count": 2, "context_envelope": {"savings_pct": 25.0}}},
        ]
        ev = evaluate_runs(runs)
        self.assertEqual(ev["total_runs"], 5)
        self.assertEqual(ev["first_pass_success_rate"], 60.0)
        self.assertEqual(ev["har_escalation_rate"], 40.0)
        self.assertEqual(ev["retry_rate"], 40.0)
        rec_kinds = {r["kind"] for r in ev["recommendations"]}
        self.assertIn("SPEC_CLARITY", rec_kinds)
        self.assertIn("RELIABILITY", rec_kinds)
        self.assertIn("MODEL_TIER_DOWNGRADE", rec_kinds)
        for r in ev["recommendations"]:
            self.assertFalse(r["auto_applied"])

    def test_se_eval_cli_and_console_api_evaluation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _seed_fullstack_repo(root)
            proc = subprocess.run(
                [sys.executable, str(ROOT / "SCRIPTS" / "se.py"), "eval", "--project", str(root), "--specialties", "--json"],
                cwd=str(ROOT),
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            data = json.loads(proc.stdout)
            self.assertEqual(data["schema"], "se.evaluation/1")
            self.assertEqual(data["total_runs"], 1)
            self.assertEqual(data["avg_token_savings_pct"], 62.5)
            self.assertIn("database", data["specialties"]["detected_packs"])

        from console import api as console_api

        status, body = console_api.api_evaluation({"project": "DOCS/initiatives/AEO"})
        self.assertEqual(status, 200)
        self.assertEqual(body["schema"], "se.evaluation/1")
        self.assertIn("specialties", body)

        bad_status, _ = console_api.api_evaluation({"project": "../outside"})
        self.assertEqual(bad_status, 400)


if __name__ == "__main__":
    unittest.main()
