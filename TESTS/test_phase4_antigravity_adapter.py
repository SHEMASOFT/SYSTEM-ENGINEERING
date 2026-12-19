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
            catalog = {
                p.parent.name
                for p in (out / ".agents" / "skills").glob("*/SKILL.md")
                if not p.parent.name.startswith("se-")
            }
            mcp_file = out / "mcp_config.json"

            self.assertGreaterEqual(len(rules), 12)
            self.assertGreaterEqual(len(skills), 27)
            # The canonical SE skill surface is materialized alongside the wrappers.
            self.assertEqual(res["counts"]["skills"], len(list((ROOT / "SKILLS").glob("*/SKILL.md"))))
            self.assertIn("checkpoint-release", catalog)
            self.assertIn("architecture-decision-gate", catalog)
            self.assertIn("spike-and-dogfood", catalog)
            self.assertTrue(mcp_file.exists())

            mcp_data = json.loads(mcp_file.read_text(encoding="utf-8"))
            self.assertIn("se-memory-server", mcp_data["mcpServers"])
            self.assertIn("se-skill-server", mcp_data["mcpServers"])
            self.assertEqual(find_env_leaks(mcp_data, "antigravity"), [])

    def test_all_seven_live_generators_have_zero_json_errors_and_zero_env_leaks(self) -> None:
        from se_core import global_adapters, runtimes
        from se_core.opencode.generator import generate as gen_opencode

        generators = {
            "opencode": lambda out: gen_opencode(ROOT, out, dry_run=False),
            "claude-code": lambda out: runtimes.generate_claude_code(ROOT, out, dry_run=False),
            "deepseek": lambda out: runtimes.generate_deepseek(ROOT, out, dry_run=False),
            "codex": lambda out: runtimes.generate_codex(ROOT, out, dry_run=False),
            "pi": lambda out: runtimes.generate_pi(ROOT, out, dry_run=False),
            "hermes": lambda out: runtimes.generate_hermes(ROOT, out, dry_run=False),
            "antigravity": lambda out: generate_antigravity_workspace(ROOT, out, dry_run=False),
        }

        for name, gen_fn in generators.items():
            self.assertIn(name, global_adapters.SUPPORTED)
            with tempfile.TemporaryDirectory() as td:
                out = Path(td)
                gen_fn(out)
                files = [p for p in out.rglob("*") if p.is_file()]
                self.assertTrue(files, f"{name} generated zero files")
                for f in files:
                    txt = f.read_text(encoding="utf-8", errors="replace")
                    if name != "opencode":
                        leaks = find_env_leaks(txt, name)
                        self.assertEqual(
                            leaks,
                            [],
                            f"{name} leaked {{env:...}} in {f.relative_to(out)}: {leaks}",
                        )
                    if f.suffix == ".json":
                        json.loads(txt)

    def test_antigravity_global_install_targets_gemini_config(self) -> None:
        from se_core import global_adapters

        with tempfile.TemporaryDirectory() as td:
            home = Path(td)
            dest = global_adapters.global_root("antigravity", home=home)
            self.assertEqual(dest, home / ".gemini" / "config")
            plan = global_adapters.install_global("antigravity", ROOT, dest_root=dest, dry_run=False)
            self.assertEqual(plan["status"], "PASS")
            self.assertTrue((dest / "rules").is_dir())
            self.assertTrue((dest / "skills").is_dir())
            # The canonical skill surface is installed at user level too.
            self.assertTrue((dest / "skills" / "checkpoint-release" / "SKILL.md").is_file())
            self.assertTrue((dest / "skills" / "spike-and-dogfood" / "SKILL.md").is_file())


if __name__ == "__main__":
    unittest.main()
