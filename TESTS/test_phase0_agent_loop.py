"""P0-02 regressions: AgentRunner multi-turn tool loop and JSON fences."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import support  # noqa: E402

from se_core.agents.runner import AgentRunner  # noqa: E402
from se_core.llm.providers import LLMResponse  # noqa: E402


class ScriptedProvider:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def chat(self, messages, tools=None, temperature=None, max_tokens=None):
        self.calls.append(
            {
                "messages": list(messages),
                "roles": [getattr(m, "role", None) for m in messages],
                "tools": tools,
            }
        )
        if not self.responses:
            raise AssertionError("provider called more times than scripted")
        return self.responses.pop(0)


class AgentToolLoopTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.project = support.make_project(self.root / "proj")

    def tearDown(self):
        self._tmp.cleanup()

    def _runner(self, provider):
        runner = AgentRunner(
            agent_name="analyst",
            project_dir=self.project,
            root=support.REPO_ROOT,
        )
        runner.llm_provider = provider
        return runner

    def test_tool_result_is_fed_back_and_fenced_json_completes(self):
        (self.project / "notes.txt").write_text("hello tool\n", encoding="utf-8")
        tool_call = {
            "id": "call_1",
            "type": "function",
            "function": {"name": "read", "arguments": json.dumps({"path": "notes.txt"})},
        }
        provider = ScriptedProvider(
            [
                LLMResponse(
                    content="",
                    tool_calls=[tool_call],
                    finish_reason="tool_calls",
                ),
                LLMResponse(
                    content=(
                        "```json\n"
                        '{"status": "COMPLETED", "output": {"answer": "hello tool"}}'
                        "\n```"
                    ),
                    finish_reason="stop",
                ),
            ]
        )
        runner = self._runner(provider)

        result = runner.run(action="analyze", inputs={}, context={})

        self.assertEqual(result["status"], "COMPLETED", result)
        self.assertEqual(result["outputs"], {"answer": "hello tool"})
        self.assertEqual(len(provider.calls), 2)
        # Second call must include the assistant tool request and a tool
        # message carrying the tool output.
        second = provider.calls[1]
        self.assertIn("assistant", second["roles"])
        self.assertIn("tool", second["roles"])
        tool_messages = [
            m for m in second["messages"] if getattr(m, "role", None) == "tool"
        ]
        self.assertTrue(tool_messages)
        self.assertEqual(tool_messages[0].tool_call_id, "call_1")
        self.assertIn("hello tool", tool_messages[0].content)

    def test_max_tool_turns_exhaustion_fails_explicitly(self):
        tool_call = {
            "id": "call_1",
            "type": "function",
            "function": {"name": "list", "arguments": json.dumps({"path": "."})},
        }
        provider = ScriptedProvider(
            [
                LLMResponse(content="", tool_calls=[tool_call], finish_reason="tool_calls"),
                LLMResponse(content="", tool_calls=[tool_call], finish_reason="tool_calls"),
            ]
        )
        runner = self._runner(provider)

        result = runner.run(
            action="analyze", inputs={}, context={}, max_tool_turns=2
        )

        self.assertEqual(result["status"], "FAILED")
        self.assertIn("max_tool_turns", result["error"])
        self.assertEqual(len(provider.calls), 2)

    def test_memory_tool_is_available_in_default_tools(self):
        provider = ScriptedProvider(
            [LLMResponse(content='{"status": "COMPLETED", "output": {}}', finish_reason="stop")]
        )
        runner = self._runner(provider)
        runner.llm_provider = provider
        # Rebuild tools with the real (unpatched) agent config loaded earlier.
        runner.tools = runner._load_tools()
        names = {
            t.get("function", {}).get("name")
            for t in runner.tools
        }
        self.assertIn("memory", names)

    def test_agent_contract_schema_accepts_runtime_agent_fields(self):
        from se_core.schemas import load_schemas, validate

        schemas = load_schemas(support.REPO_ROOT)
        sample = {
            "schema_version": "1",
            "name": "analyst",
            "purpose": "Analyze.",
            "responsibilities": ["Analyze."],
            "inputs": [],
            "outputs": [],
            "permissions": ["READ"],
            "restrictions": ["No writes."],
            "activation_conditions": ["Always."],
            "verification_requirements": ["Evidence."],
            "tools": ["read", "memory"],
            "context_max_inline": 1500,
            "system_prompt": "You are an analyst.",
            "max_tool_turns": 6,
        }
        errors = validate(sample, schemas["agent_contract"])
        self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main()
