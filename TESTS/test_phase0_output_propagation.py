"""P0-01 / P0-04 regressions exercised through the real ``AgentRunner.run``.

Unlike the older orchestration tests, these tests never mock
``AgentRunner.run``. The runner is instantiated for real by
``OrchestrationEngine._execute_node``; only the LLM provider is stubbed so the
test stays hermetic. This is what exposes the ``output``/``outputs`` mismatch
that mocks were hiding.
"""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import support  # noqa: E402

from se_core.llm.providers import LLMResponse  # noqa: E402

PROJECT_ID = "PRJ-TEST-001"


class StubProvider:
    """Deterministic provider: picks a JSON payload by the requested action."""

    def __init__(self, responses):
        self.responses = responses
        self.calls = []

    def chat(self, messages, tools=None, temperature=None, max_tokens=None):
        text = "\n".join(getattr(m, "content", "") for m in messages)
        self.calls.append({"text": text, "tools": tools})
        for action, payload in self.responses.items():
            if f"Action: {action}" in text:
                return LLMResponse(
                    content=json.dumps(payload),
                    finish_reason="stop",
                )
        return LLMResponse(
            content=json.dumps({"status": "FAILED", "error": "no stub payload"}),
            finish_reason="stop",
        )


class Phase0OutputPropagationTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.project = support.make_project(self.root / "proj")

    def tearDown(self):
        self._tmp.cleanup()

    def _engine(self):
        from se_core.orchestration.engine import OrchestrationEngine

        engine = OrchestrationEngine(root=self.root)
        engine._find_project_dir = mock.MagicMock(return_value=self.project)
        engine.memory_engine._find_project_dir = mock.MagicMock(
            return_value=self.project
        )
        return engine

    def _write_workflow(self, workflow_id, nodes, edges):
        data = {
            "schema_version": "1",
            "workflow_id": workflow_id,
            "project_id": PROJECT_ID,
            "name": "Phase0 propagation",
            "version": "1.0.0",
            "status": "DRAFT",
            "nodes": nodes,
            "edges": edges,
            "gates": [],
        }
        support.write_json(
            self.project / "workflows" / f"{workflow_id}.json", data
        )

    def _node(self, node_id, action, inputs=None, outputs=None):
        return {
            "node_id": node_id,
            "agent": "analyst",
            "action": action,
            "inputs": inputs or {},
            "outputs": outputs or {},
        }

    def test_three_node_workflow_propagates_outputs_and_memory_new(self):
        from se_core.agents.runner import AgentRunner

        self._write_workflow(
            "WF-0001",
            [
                self._node(
                    "n1",
                    "produce",
                    outputs={"step1_out": "context:step1_out"},
                ),
                self._node(
                    "n2",
                    "transform",
                    inputs={"prev": "context:step1_out"},
                    outputs={"step2_out": "memory:new:shared"},
                ),
                self._node(
                    "n3",
                    "consume",
                    inputs={"prev2": "context:step2_out"},
                    outputs={},
                ),
            ],
            edges=[
                {"from": "n1", "to": "n2"},
                {"from": "n2", "to": "n3"},
            ],
        )

        provider = StubProvider(
            {
                "produce": {"status": "COMPLETED", "output": {"step1_out": "alpha"}},
                "transform": {
                    "status": "COMPLETED",
                    "output": {"step2_out": "beta"},
                },
                "consume": {"status": "COMPLETED", "output": {"done": True}},
            }
        )
        engine = self._engine()

        with mock.patch.object(
            AgentRunner, "_create_llm_provider", lambda runner_self: provider
        ):
            result = engine.execute("WF-0001", PROJECT_ID)

        self.assertEqual(result["status"], "COMPLETED", result)

        # n2 received n1's produced value through context:.
        transform_prompt = [
            c["text"] for c in provider.calls if "Action: transform" in c["text"]
        ]
        self.assertEqual(len(transform_prompt), 1)
        self.assertIn("alpha", transform_prompt[0])

        # n2's memory:new: declared output created a real memory and passed a
        # reference downstream; the dispatcher resolved it for n3's input.
        n2_outputs = result["node_states"]["n2"]["outputs"]
        self.assertIn("memory_id", n2_outputs["step2_out"])
        memory_id = n2_outputs["step2_out"]["memory_id"]
        stored = engine.memory_engine.get(memory_id, PROJECT_ID)
        self.assertIsNotNone(stored)
        self.assertEqual(stored["content"], {"step2_out": "beta"})

        consume_prompt = [
            c["text"] for c in provider.calls if "Action: consume" in c["text"]
        ]
        self.assertEqual(len(consume_prompt), 1)
        self.assertIn("beta", consume_prompt[0])

    def test_start_node_recomputes_in_degree_for_subgraph(self):
        from se_core.agents.runner import AgentRunner

        self._write_workflow(
            "WF-0002",
            [
                self._node("a", "action_a"),
                self._node("b", "action_b"),
                self._node("c", "action_c"),
            ],
            edges=[
                {"from": "a", "to": "b"},
                {"from": "b", "to": "c"},
            ],
        )

        provider = StubProvider(
            {
                "action_a": {"status": "COMPLETED", "output": {"a": 1}},
                "action_b": {"status": "COMPLETED", "output": {"b": 2}},
                "action_c": {"status": "COMPLETED", "output": {"c": 3}},
            }
        )
        engine = self._engine()

        with mock.patch.object(
            AgentRunner, "_create_llm_provider", lambda runner_self: provider
        ):
            result = engine.execute("WF-0002", PROJECT_ID, start_node="b")

        self.assertEqual(result["status"], "COMPLETED", result)
        prompts = "\n".join(c["text"] for c in provider.calls)
        self.assertNotIn("Action: action_a", prompts)
        self.assertIn("Action: action_b", prompts)
        self.assertIn("Action: action_c", prompts)


if __name__ == "__main__":
    unittest.main()
