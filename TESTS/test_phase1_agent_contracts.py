"""Phase 1 Increment 1.1: Agent contract single source of truth & schema parity."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import support  # noqa: E402

from se_core.agents.runner import AgentRunner  # noqa: E402
from se_core.schemas import validate  # noqa: E402

REPO_ROOT = Path(support.REPO_ROOT)


class Phase1AgentContractTests(unittest.TestCase):
    def test_shema_ai_coordinador_allof_enforces_name_matches_role(self):
        schema = support.schemas()["agent_contract"]
        coord_path = REPO_ROOT / "AGENTS" / "shema-ai-coordinador" / "agent.json"
        coord = json.loads(coord_path.read_text(encoding="utf-8"))
        self.assertEqual(validate(coord, schema), [])

        bad = dict(coord)
        bad["role"] = "shema-ai-coordinador"
        bad["name"] = "analyst"
        errors = validate(bad, schema)
        self.assertTrue(errors, "role=shema-ai-coordinador with mismatched name must fail validation")

    def test_task_schema_accepts_write_memory_authorized_action(self):
        schema = support.schemas()["task"]
        t = support.task(authorized_actions=["READ", "ANALYZE", "WRITE_MEMORY"])
        self.assertEqual(validate(t, schema), [])

    def test_runner_system_prompt_uses_canonical_agent_json_not_stale_persona(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = support.make_project(Path(tmp) / "proj")
            runner = AgentRunner(agent_name="implementer", project_dir=project, root=REPO_ROOT)
            prompt = runner._cached_system_prompt
            # Must contain canonical agent.json purpose, permissions and restrictions
            self.assertIn(runner.agent_config["purpose"], prompt)
            for perm in runner.agent_config["permissions"]:
                self.assertIn(perm, prompt)
            self.assertIn(runner.agent_config["restrictions"][0], prompt)

    def test_runner_explicit_system_prompt_in_contract_takes_precedence(self):
        rendered = AgentRunner.render_contract_system_prompt(
            {"name": "analyst", "system_prompt": "Custom canonical prompt", "purpose": "Other"},
            "analyst",
        )
        self.assertEqual(rendered, "Custom canonical prompt")


if __name__ == "__main__":
    unittest.main()
