"""P0-04 regressions: retry, timeout, edge conditions, depends_on, execution schema."""

from __future__ import annotations

import time
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import support  # noqa: E402


class EngineSemanticsTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.project = support.make_project(self.root / "proj")
        self.project_id = "PRJ-TEST-001"

    def tearDown(self):
        self._tmp.cleanup()

    def _engine(self):
        from se_core.orchestration.engine import OrchestrationEngine

        engine = OrchestrationEngine(root=self.root)
        engine._find_project_dir = mock.MagicMock(return_value=self.project)
        return engine

    def _write_workflow(self, workflow_id, nodes, edges=None):
        data = {
            "schema_version": "1",
            "workflow_id": workflow_id,
            "project_id": self.project_id,
            "name": "Semantics",
            "version": "1.0.0",
            "status": "READY",
            "nodes": nodes,
            "edges": edges or [],
            "gates": [],
        }
        support.write_json(self.project / "workflows" / f"{workflow_id}.json", data)

    @staticmethod
    def _node(node_id, action="run", **extra):
        node = {
            "node_id": node_id,
            "agent": "analyst",
            "action": action,
            "inputs": {},
            "outputs": {},
        }
        node.update(extra)
        return node

    def _run_with_results(self, workflow_id, nodes, results, edges=None):
        self._write_workflow(workflow_id, nodes, edges=edges)
        calls = []

        def fake_run(self_runner, action, inputs, context, max_tokens=None, **kwargs):
            calls.append(action)
            if callable(results):
                return results(action, len(calls))
            return results.pop(0)

        with mock.patch("se_core.agents.runner.AgentRunner.run", new=fake_run):
            result = self._engine().execute(workflow_id, self.project_id)
        return result, calls

    def test_retry_policy_retries_transient_failures(self):
        responses = [
            {"status": "FAILED", "error": "transient"},
            {"status": "COMPLETED", "output": {}, "outputs": {"ok": True}},
        ]
        node = self._node(
            "n1", retry_policy={"max_retries": 2, "backoff_seconds": 1}
        )
        with mock.patch("se_core.orchestration.engine.time.sleep") as sleep:
            result, calls = self._run_with_results("WF-0100", [node], responses)

        self.assertEqual(result["status"], "COMPLETED", result)
        self.assertEqual(len(calls), 2)
        self.assertEqual(result["node_states"]["n1"]["retry_count"], 1)
        sleep.assert_called()

    def test_retry_policy_exhaustion_fails(self):
        responses = [
            {"status": "FAILED", "error": "boom-1"},
            {"status": "FAILED", "error": "boom-2"},
        ]
        node = self._node(
            "n1", retry_policy={"max_retries": 1, "backoff_seconds": 1}
        )
        with mock.patch("se_core.orchestration.engine.time.sleep"):
            result, calls = self._run_with_results("WF-0101", [node], responses)

        self.assertEqual(result["status"], "FAILED", result)
        self.assertEqual(len(calls), 2)
        self.assertIn("n1", result.get("node_states", {}))

    def test_timeout_fails_node(self):
        node = self._node("n1", timeout_seconds=1)

        def slow(action, count):
            time.sleep(1.5)
            return {"status": "COMPLETED", "output": {}, "outputs": {}}

        start = time.monotonic()
        result, _ = self._run_with_results("WF-0102", [node], slow)
        elapsed = time.monotonic() - start

        self.assertEqual(result["status"], "FAILED", result)
        self.assertIn("timed out", result["error"].lower())
        self.assertLess(elapsed, 1.3)

    def test_depends_on_orders_nodes_without_edges(self):
        nodes = [
            self._node("consumer", action="consume", depends_on=["producer"]),
            self._node("producer", action="produce"),
        ]
        responses = [
            {"status": "COMPLETED", "output": {}, "outputs": {}},
            {"status": "COMPLETED", "output": {}, "outputs": {}},
        ]
        result, calls = self._run_with_results("WF-0103", nodes, responses)

        self.assertEqual(result["status"], "COMPLETED", result)
        self.assertEqual(calls, ["produce", "consume"])

    def test_edge_condition_true_executes_target(self):
        nodes = [self._node("n1"), self._node("n2")]
        edges = [{"from": "n1", "to": "n2", "condition": 'context.flag == "yes"'}]
        responses = [
            {"status": "COMPLETED", "output": {}, "outputs": {"flag": "yes"}},
            {"status": "COMPLETED", "output": {}, "outputs": {"done": True}},
        ]
        result, calls = self._run_with_results(
            "WF-0104", nodes, responses, edges=edges
        )

        self.assertEqual(result["status"], "COMPLETED", result)
        self.assertEqual(calls, ["run", "run"])
        self.assertEqual(result["node_states"]["n2"]["status"], "COMPLETED")

    def test_edge_condition_false_skips_target(self):
        nodes = [self._node("n1"), self._node("n2")]
        edges = [{"from": "n1", "to": "n2", "condition": 'context.flag == "yes"'}]
        responses = [
            {"status": "COMPLETED", "output": {}, "outputs": {"flag": "no"}},
        ]
        result, calls = self._run_with_results(
            "WF-0105", nodes, responses, edges=edges
        )

        self.assertEqual(result["status"], "COMPLETED", result)
        self.assertEqual(len(calls), 1)
        self.assertEqual(result["node_states"]["n2"]["status"], "SKIPPED")

    def test_execution_ids_are_monotonic_not_random(self):
        responses = [
            {"status": "COMPLETED", "output": {}, "outputs": {}},
            {"status": "COMPLETED", "output": {}, "outputs": {}},
        ]
        self._write_workflow("WF-0106", [self._node("n1")])
        with mock.patch("se_core.agents.runner.AgentRunner.run", side_effect=responses):
            engine = self._engine()
            first = engine.execute("WF-0106", self.project_id)
            second = engine.execute("WF-0106", self.project_id)

        self.assertRegex(first["execution_id"], r"^WEX-\d{4}$")
        self.assertRegex(second["execution_id"], r"^WEX-\d{4}$")
        self.assertNotEqual(first["execution_id"], second["execution_id"])
        self.assertEqual(
            int(second["execution_id"].split("-")[1]),
            int(first["execution_id"].split("-")[1]) + 1,
        )

    def test_execution_result_matches_schema(self):
        from se_core.schemas import load_schemas, validate

        responses = [{"status": "COMPLETED", "output": {}, "outputs": {"x": 1}}]
        result, _ = self._run_with_results("WF-0107", [self._node("n1")], responses)

        schemas = load_schemas(support.REPO_ROOT)
        errors = validate(result, schemas["workflow_execution"])
        self.assertEqual(errors, [], result)

    def test_failed_execution_result_matches_schema(self):
        from se_core.schemas import load_schemas, validate

        responses = [{"status": "FAILED", "error": "nope"}]
        result, _ = self._run_with_results("WF-0108", [self._node("n1")], responses)

        schemas = load_schemas(support.REPO_ROOT)
        errors = validate(result, schemas["workflow_execution"])
        self.assertEqual(errors, [], result)

    def test_evaluate_gate_reports_detail(self):
        from se_core.gates import evaluate_gate

        report = evaluate_gate(self.project, "G0")
        self.assertIn("detail", report)


if __name__ == "__main__":
    unittest.main()
