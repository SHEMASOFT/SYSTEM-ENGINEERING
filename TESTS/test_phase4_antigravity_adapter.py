"""Tests for Antigravity as the 7th official runtime target in adapter_ir.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "SCRIPTS"))

from se_core.adapter_ir import (
    SUPPORTED_TARGETS,
    audit_runtime_parity,
    find_env_leaks,
    generate_antigravity_workspace,
    load_bundle_ir,
    render_agent,
    render_command,
    render_mcp,
)


class AntigravityRuntimeAdapterTests(unittest.TestCase):
    def test_antigravity_is_seventh_supported_target_with_full_parity(self) -> None:
        self.assertIn("antigravity", SUPPORTED_TARGETS)
        self.assertEqual(len(SUPPORTED_TARGETS), 7)

        report = audit_runtime_parity(ROOT)
        self.assertEqual(report["status"], "PASS", report.get("errors"))
        self.assertIn("antigravity", report["per_target"])
        self.assertEqual(report["per_target"]["antigravity"]["env_leaks"], [])

    def test_antigravity_renderers_follow_official_customization_conventions(self) -> None:
        bundle = load_bundle_ir(ROOT)
        agent_md = render_agent(bundle.agents[0], "antigravity")
        self.assertIn("trigger: model_decision", agent_md)
        self.assertEqual(find_env_leaks(agent_md, "antigravity"), [])

        cmd_md = render_command(bundle.commands[0], "antigravity")
        self.assertIn(f"name: se-{bundle.commands[0].name}", cmd_md)
        self.assertEqual(find_env_leaks(cmd_md, "antigravity"), [])

        mcp_cfg = render_mcp(bundle.mcp_servers[0], "antigravity")
        self.assertEqual(mcp_cfg["env"]["SE_ROOT"], "${SE_ROOT}")
        self.assertEqual(find_env_leaks(mcp_cfg, "antigravity"), [])

    def test_generate_antigravity_workspace_materializes_rules_skills_and_mcp_config(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "workspace"
            res = generate_antigravity_workspace(ROOT, out, dry_run=False)
            self.assertEqual(res["status"], "PASS")
            self.assertEqual(res["target"], "antigravity")

            rules = list((out / ".agents" / "rules").glob("*.md"))
            skills = list((out / ".agents" / "skills").glob("se-*/SKILL.md"))
            mcp_file = out / "mcp_config.json"

            self.assertGreaterEqual(len(rules), 12)
            self.assertGreaterEqual(len(skills), 27)
            self.assertTrue(mcp_file.exists())

            mcp_data = json.loads(mcp_file.read_text(encoding="utf-8"))
            self.assertIn("se-memory-server", mcp_data["mcpServers"])
            self.assertIn("se-skill-server", mcp_data["mcpServers"])
            self.assertEqual(find_env_leaks(mcp_data, "antigravity"), [])


if __name__ == "__main__":
    unittest.main()
