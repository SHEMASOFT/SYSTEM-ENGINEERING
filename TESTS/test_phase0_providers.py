"""P0-03 regressions: provider tool payloads, Anthropic tool results, params."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import support  # noqa: E402,F401

from se_core.agents.runner import AgentRunner  # noqa: E402
from se_core.llm import providers  # noqa: E402
from se_core.llm.providers import (  # noqa: E402
    AnthropicProvider,
    LLMMessage,
    LocalProvider,
    UniversalProvider,
)
from se_core.model_tui.config import (  # noqa: E402
    AgentModelOverride,
    save_model_config,
)

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "read",
            "description": "Read a file",
            "parameters": {"type": "object", "properties": {"path": {"type": "string"}}},
        },
    }
]


class FakeResponse:
    def __init__(self, status_code=200, data=None):
        self.status_code = status_code
        self._data = data or {}

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"HTTP {self.status_code}")

    def json(self):
        return self._data


class FakeSession:
    def __init__(self, responses):
        self.responses = list(responses)
        self.payloads = []
        self.headers = {}

    def post(self, url, json=None, **kwargs):
        self.payloads.append((url, json))
        return self.responses.pop(0)


class ProviderPayloadTests(unittest.TestCase):
    def test_universal_provider_does_not_double_wrap_tools(self):
        provider = UniversalProvider(
            model="deepseek-chat",
            api_key="test",
            base_url="http://localhost:9999/v1",
        )
        session = FakeSession(
            [
                FakeResponse(
                    200,
                    {
                        "choices": [
                            {
                                "message": {
                                    "content": '{"status": "COMPLETED", "output": {}}'
                                },
                                "finish_reason": "stop",
                            }
                        ]
                    },
                )
            ]
        )
        provider.session = session

        provider.chat([LLMMessage(role="user", content="hi")], tools=TOOLS)

        payload = session.payloads[0][1]
        tool = payload["tools"][0]
        self.assertEqual(tool["type"], "function")
        self.assertEqual(tool["function"]["name"], "read")
        self.assertNotIn("function", tool["function"])

    def test_local_provider_sends_openai_style_tool_wrappers(self):
        provider = LocalProvider(model="llama3", base_url="http://localhost:11434")
        session = FakeSession([FakeResponse(200, {"message": {"content": "ok"}})])
        provider.session = session

        provider.chat([LLMMessage(role="user", content="hi")], tools=TOOLS)

        payload = session.payloads[0][1]
        tool = payload["tools"][0]
        self.assertEqual(tool["type"], "function")
        self.assertEqual(tool["function"]["name"], "read")

    def test_local_provider_openai_fallback_does_not_double_wrap(self):
        provider = LocalProvider(model="llama3", base_url="http://localhost:11434")
        session = FakeSession(
            [
                FakeResponse(404, {}),
                FakeResponse(
                    200,
                    {
                        "choices": [
                            {
                                "message": {"content": "ok"},
                                "finish_reason": "stop",
                            }
                        ]
                    },
                ),
            ]
        )
        provider.session = session

        result = provider.chat([LLMMessage(role="user", content="hi")], tools=TOOLS)

        self.assertEqual(result.content, "ok")
        payload = session.payloads[1][1]
        tool = payload["tools"][0]
        self.assertEqual(tool["function"]["name"], "read")
        self.assertNotIn("function", tool["function"])

    def test_anthropic_converts_tool_results_and_assistant_tool_use(self):
        messages = [
            LLMMessage(role="system", content="sys"),
            LLMMessage(role="user", content="read it"),
            LLMMessage(
                role="assistant",
                content="",
                tool_calls=[
                    {
                        "id": "call_1",
                        "type": "function",
                        "function": {"name": "read", "arguments": '{"path": "a.txt"}'},
                    }
                ],
            ),
            LLMMessage(
                role="tool",
                content='{"status": "COMPLETED"}',
                tool_call_id="call_1",
                name="read",
            ),
        ]

        system, out = AnthropicProvider._split_system(messages)

        self.assertEqual(system, "sys")
        assistant = out[1]
        self.assertEqual(assistant["role"], "assistant")
        self.assertEqual(assistant["content"][0]["type"], "tool_use")
        self.assertEqual(assistant["content"][0]["input"], {"path": "a.txt"})
        tool_msg = out[2]
        self.assertEqual(tool_msg["role"], "user")
        self.assertEqual(tool_msg["content"][0]["type"], "tool_result")
        self.assertEqual(tool_msg["content"][0]["tool_use_id"], "call_1")

    def test_anthropic_handles_none_cache_token_fields(self):
        class Usage:
            input_tokens = 10
            output_tokens = 4
            cache_creation_input_tokens = None
            cache_read_input_tokens = None

        class Block:
            type = "text"
            text = '{"status": "COMPLETED", "output": {}}'

        class Resp:
            content = [Block()]
            usage = Usage()
            stop_reason = "end_turn"

        class Messages:
            def create(self, **kwargs):
                return Resp()

        class Client:
            messages = Messages()

        provider = AnthropicProvider.__new__(AnthropicProvider)
        provider.model = "claude-test"
        provider.config = {}
        provider.client = Client()

        result = provider.chat([LLMMessage(role="user", content="hi")])

        self.assertEqual(result.finish_reason, "end_turn")
        self.assertEqual(result.usage["cached_tokens"], 0)

    def test_provider_keeps_configured_temperature_and_max_tokens(self):
        if not providers.HAS_REQUESTS:
            self.skipTest("requests not installed")
        provider = LocalProvider(
            model="llama3",
            base_url="http://localhost:11434",
            temperature=0.7,
            max_tokens=123,
        )
        self.assertEqual(provider.config.get("temperature"), 0.7)
        self.assertEqual(provider.config.get("max_tokens"), 123)


class ModelSourceUnificationTests(unittest.TestCase):
    """P0-03: `se shema-ai model` must affect AgentRunner (single model source)."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.project = self.tmp / "project"
        self.project.mkdir()
        self.runner_config = self.tmp / "se-llm-config.json"
        self.runner_config.write_text(
            json.dumps(
                {
                    "provider": "dummy",
                    "model": "dummy",
                    "temperature": 0.3,
                    "max_tokens": 4096,
                }
            ),
            encoding="utf-8",
        )

    def test_save_model_config_mirrors_into_runner_config(self):
        save_model_config(
            self.project,
            "anthropic/claude-sonnet",
            {"analyst": AgentModelOverride(provider="openai", model="gpt-4o")},
            runner_config_path=self.runner_config,
        )

        opencode = json.loads(
            (self.project / "opencode.jsonc").read_text(encoding="utf-8")
        )
        self.assertEqual(opencode["model"], "anthropic/claude-sonnet")

        runner_cfg = json.loads(self.runner_config.read_text(encoding="utf-8"))
        self.assertEqual(runner_cfg["provider"], "anthropic")
        self.assertEqual(runner_cfg["model"], "claude-sonnet")
        self.assertEqual(runner_cfg["temperature"], 0.3)
        self.assertEqual(runner_cfg["max_tokens"], 4096)
        self.assertEqual(
            runner_cfg["agents"]["analyst"],
            {"provider": "openai", "model": "gpt-4o"},
        )

    def test_runner_reads_global_model_from_synced_config(self):
        save_model_config(
            self.project,
            "openai/gpt-4o",
            None,
            runner_config_path=self.runner_config,
        )
        # Simulate the repo layout AgentRunner resolves the config from.
        repo = self.tmp / "repo"
        target = repo / "SCRIPTS" / "se_core" / "llm" / "se-llm-config.json"
        target.parent.mkdir(parents=True)
        target.write_text(self.runner_config.read_text(encoding="utf-8"), encoding="utf-8")

        runner = AgentRunner.__new__(AgentRunner)
        runner.agent_name = "analyst"
        runner.root = repo

        resolved = runner._load_repo_llm_config()
        self.assertEqual(resolved["provider"], "openai")
        self.assertEqual(resolved["model"], "gpt-4o")
        self.assertNotIn("agents", resolved)

    def test_runner_applies_per_agent_override_from_synced_config(self):
        repo = self.tmp / "repo"
        target = repo / "SCRIPTS" / "se_core" / "llm" / "se-llm-config.json"
        target.parent.mkdir(parents=True)
        target.write_text(
            json.dumps(
                {
                    "provider": "openai",
                    "model": "gpt-4o",
                    "agents": {
                        "analyst": {"provider": "anthropic", "model": "claude-x"}
                    },
                }
            ),
            encoding="utf-8",
        )

        runner = AgentRunner.__new__(AgentRunner)
        runner.root = repo
        runner.agent_name = "analyst"
        resolved = runner._load_repo_llm_config()
        self.assertEqual(resolved["provider"], "anthropic")
        self.assertEqual(resolved["model"], "claude-x")

        runner.agent_name = "architect"
        resolved_global = runner._load_repo_llm_config()
        self.assertEqual(resolved_global["provider"], "openai")
        self.assertEqual(resolved_global["model"], "gpt-4o")


if __name__ == "__main__":
    unittest.main()
