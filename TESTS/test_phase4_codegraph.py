"""Unit tests for native Python CodeGraph engine and SE-CONSOLE /api/graph."""

from __future__ import annotations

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

from se_core.codegraph import build_project_graph, graph_summary_for_context, query_impact


class NativeCodeGraphTests(unittest.TestCase):
    def test_build_graph_and_impact_radius(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pkg = root / "app"
            pkg.mkdir()
            (pkg / "__init__.py").write_text("", encoding="utf-8")
            (pkg / "core.py").write_text("class Engine:\n    pass\n", encoding="utf-8")
            (pkg / "service.py").write_text("import app.core\ndef run():\n    return 1\n", encoding="utf-8")
            (pkg / "api.py").write_text("from app import service\ndef handle():\n    return service.run()\n", encoding="utf-8")

            graph = build_project_graph(root)
            self.assertEqual(graph["schema"], "se.codegraph/1")
            self.assertEqual(graph["stats"]["nodes"], 4)
            self.assertGreaterEqual(graph["stats"]["edges"], 2)

            impact = query_impact(graph, "app.core", depth=2)
            self.assertIn("app.service", impact["dependents"])
            self.assertIn("app.api", impact["dependents"])

            summary = graph_summary_for_context(root, focus_modules=["app.core"], max_chars=400)
            self.assertLessEqual(len(summary["summary"]), 400)
            self.assertIn("app.core", summary["summary"])

    def test_console_api_graph_and_path_containment(self) -> None:
        from console import api as console_api

        status, body = console_api.api_graph({"project": "SCRIPTS/se_core/orchestration"})
        self.assertEqual(status, 200)
        self.assertEqual(body["schema"], "se.codegraph/1")
        self.assertGreater(body["stats"]["nodes"], 0)

        bad_status, _ = console_api.api_graph({"project": "../etc"})
        self.assertEqual(bad_status, 400)

    def test_context_envelope_injects_budgeted_codegraph_slice(self) -> None:
        from se_core.orchestration.context_envelope import build_context_envelope

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pkg = root / "app"
            pkg.mkdir()
            (pkg / "__init__.py").write_text("", encoding="utf-8")
            (pkg / "core.py").write_text("class Engine:\n    pass\n", encoding="utf-8")
            (pkg / "service.py").write_text("import app.core\n", encoding="utf-8")

            node = {"node_id": "N1", "target_files": ["app/core.py"], "inputs": {"a": "context:goal"}}
            env_ctx, metrics = build_context_envelope(
                node,
                {"goal": "refactor engine", "unused_blob": "x" * 2000},
                project_id="PRJ-1",
                workflow_id="WF-0001",
                execution_id="EX-1",
                project_dir=root,
            )
            self.assertTrue(metrics["codegraph_included"])
            self.assertGreater(metrics["codegraph_tokens"], 0)
            self.assertEqual(metrics["codegraph_focus"], ["app.core"])
            self.assertIn("_codegraph", env_ctx)
            self.assertIn("app.service", env_ctx["_codegraph"])

            # Default without focus/flag keeps codegraph off
            _, off_metrics = build_context_envelope(
                {"node_id": "N2", "inputs": {}},
                {"goal": "noop"},
                project_id="PRJ-1",
                workflow_id="WF-0001",
                execution_id="EX-1",
                project_dir=root,
            )
            self.assertFalse(off_metrics["codegraph_included"])


if __name__ == "__main__":
    unittest.main()
