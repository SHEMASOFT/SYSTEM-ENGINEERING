"""T32: user-level (global) install of the coordinator and its agent layer."""

from __future__ import annotations

import sys
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import support  # noqa: E402

from se_core import commands, global_adapters  # noqa: E402


class OpenCodeGlobalTests(unittest.TestCase):
    def test_layout_and_no_project_config_in_home(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "home" / ".config" / "opencode"
            result = global_adapters.install_global("opencode", support.REPO_ROOT, dest_root=dest)
            self.assertEqual(result["status"], "PASS")
            self.assertTrue((dest / "agents" / "shema-ai-coordinador.md").is_file())
            self.assertTrue((dest / "commands").is_dir())
            self.assertTrue((dest / "skills").is_dir())
            # The project config must never be written at user level.
            self.assertFalse((dest / "opencode.jsonc").exists())

    def test_second_run_is_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "global"
            global_adapters.install_global("opencode", support.REPO_ROOT, dest_root=dest)
            second = global_adapters.install_global("opencode", support.REPO_ROOT, dest_root=dest)
            self.assertTrue(second["files"])
            self.assertTrue(all(f["action"] == "unchanged" for f in second["files"]))

    def test_dry_run_writes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "global"
            result = global_adapters.install_global(
                "opencode", support.REPO_ROOT, dest_root=dest, dry_run=True
            )
            self.assertTrue(result["files"])
            self.assertFalse(dest.exists())


class ClaudeCodeGlobalTests(unittest.TestCase):
    def test_layout_maps_claude_md_into_dot_claude(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "home"
            global_adapters.install_global("claude-code", support.REPO_ROOT, dest_root=home)
            self.assertTrue((home / ".claude" / "agents" / "shema-ai-coordinador.md").is_file())
            self.assertTrue((home / ".claude" / "CLAUDE.md").is_file())
            self.assertTrue((home / ".claude" / "commands").is_dir())
            # Neither the project MCP file nor a stray CLAUDE.md in the home root.
            self.assertFalse((home / ".mcp.json").exists())
            self.assertFalse((home / "CLAUDE.md").exists())


class DeepSeekGlobalTests(unittest.TestCase):
    def _dsh_home(self, tmp: str) -> Path:
        home = Path(tmp) / ".dsh"
        profile = home / "profiles" / "desktop"
        profile.mkdir(parents=True)
        (profile / "cordis.patch.yml").write_text(
            "- id: ui-theme\n  name: '@deepseek-ai/dsh-client-ui-theme'\n", encoding="utf-8"
        )
        return home

    def test_layout_and_profile_preset(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = self._dsh_home(tmp)
            result = global_adapters.install_global("deepseek", support.REPO_ROOT, dest_root=home)
            self.assertEqual(result["status"], "PASS")
            self.assertTrue((home / "skills" / "checkpoint-release" / "SKILL.md").is_file())
            self.assertTrue((home / "AGENTS.md").is_file())
            self.assertTrue((home / "se.patch.yml").is_file())
            patch = (home / "profiles" / "desktop" / "cordis.patch.yml").read_text(encoding="utf-8")
            self.assertIn("ui-theme", patch)
            self.assertIn("preset-shema-ai-coordinador", patch)
            self.assertIn(global_adapters._DSH_BEGIN, patch)
            # No project-scoped config is written into the harness home.
            self.assertFalse((home / ".mcp.json").exists())

    def test_comment_only_profile_with_empty_list_is_merged(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = self._dsh_home(tmp)
            web = home / "profiles" / "web"
            web.mkdir()
            (web / "cordis.patch.yml").write_text(
                "# patch layer\n# a top-level YAML array\n[]\n", encoding="utf-8"
            )
            global_adapters.install_global("deepseek", support.REPO_ROOT, dest_root=home)
            patch = (web / "cordis.patch.yml").read_text(encoding="utf-8")
            self.assertIn("# patch layer", patch)
            self.assertNotIn("\n[]\n", "\n" + patch)
            self.assertIn("preset-shema-ai-coordinador", patch)

    def test_profile_merge_is_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = self._dsh_home(tmp)
            global_adapters.install_global("deepseek", support.REPO_ROOT, dest_root=home)
            second = global_adapters.install_global("deepseek", support.REPO_ROOT, dest_root=home)
            self.assertTrue(all(f["action"] == "unchanged" for f in second["files"]))
            patch = (home / "profiles" / "desktop" / "cordis.patch.yml").read_text(encoding="utf-8")
            self.assertEqual(patch.count("preset-shema-ai-coordinador"), 1)

    def test_dry_run_writes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = self._dsh_home(tmp)
            before = (home / "profiles" / "desktop" / "cordis.patch.yml").read_text(encoding="utf-8")
            result = global_adapters.install_global(
                "deepseek", support.REPO_ROOT, dest_root=home, dry_run=True
            )
            self.assertTrue(result["files"])
            self.assertFalse((home / "skills").exists())
            after = (home / "profiles" / "desktop" / "cordis.patch.yml").read_text(encoding="utf-8")
            self.assertEqual(before, after)

    def test_global_root_uses_dsh_home(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(global_adapters.global_root("deepseek", home=tmp), Path(tmp) / ".dsh")


class CodexGlobalTests(unittest.TestCase):
    def test_layout_and_no_config_fragment_in_home(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / ".codex"
            result = global_adapters.install_global("codex", support.REPO_ROOT, dest_root=home)
            self.assertEqual(result["status"], "PASS")
            self.assertTrue((home / "AGENTS.md").is_file())
            self.assertTrue((home / "agents" / "shema-ai-coordinador.toml").is_file())
            # Codex discovers user-scope skills from $CODEX_HOME/skills.
            self.assertTrue((home / "skills" / "checkpoint-release" / "SKILL.md").is_file())
            self.assertTrue((home / "skills" / "architecture-decision-gate" / "SKILL.md").is_file())
            # config.toml is a merge fragment owned by the user.
            self.assertFalse((home / "config.toml").exists())

    def test_second_run_is_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / ".codex"
            global_adapters.install_global("codex", support.REPO_ROOT, dest_root=home)
            second = global_adapters.install_global("codex", support.REPO_ROOT, dest_root=home)
            self.assertTrue(all(f["action"] == "unchanged" for f in second["files"]))


class PiGlobalTests(unittest.TestCase):
    def test_layout_uses_agent_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            agent = Path(tmp) / ".pi" / "agent"
            result = global_adapters.install_global("pi", support.REPO_ROOT, dest_root=agent)
            self.assertEqual(result["status"], "PASS")
            self.assertTrue((agent / "AGENTS.md").is_file())
            self.assertTrue((agent / "skills" / "checkpoint-release" / "SKILL.md").is_file())
            # Pi's settings schema and its user-owned mcp.json are not written.
            self.assertFalse((agent / "settings.json").exists())
            self.assertFalse((agent / "mcp.json").exists())

    def test_global_root_uses_pi_agent_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(
                global_adapters.global_root("pi", home=tmp),
                Path(tmp) / ".pi" / "agent",
            )


class HermesGlobalTests(unittest.TestCase):
    def test_only_the_skill_surface_is_installed(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / ".hermes"
            result = global_adapters.install_global("hermes", support.REPO_ROOT, dest_root=home)
            self.assertEqual(result["status"], "PASS")
            self.assertTrue((home / "skills" / "checkpoint-release" / "SKILL.md").is_file())
            # Hermes does not read context files from HERMES_HOME.
            self.assertFalse((home / "AGENTS.md").exists())
            self.assertFalse((home / "settings.json").exists())

    def test_global_root_uses_hermes_home(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(
                global_adapters.global_root("hermes", home=tmp), Path(tmp) / ".hermes"
            )


class InstructionMergeTests(unittest.TestCase):
    def test_existing_user_file_is_preserved_and_merged(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "home"
            (home / ".claude").mkdir(parents=True)
            target = home / ".claude" / "CLAUDE.md"
            target.write_text("# My notes\n\nkeep this\n", encoding="utf-8")
            result = global_adapters.install_global(
                "claude-code", support.REPO_ROOT, dest_root=home
            )
            merged = target.read_text(encoding="utf-8")
            self.assertIn("keep this", merged)
            self.assertIn(global_adapters._INSTRUCTIONS_BEGIN, merged)
            self.assertIn("shema-ai-coordinador", merged)
            actions = {Path(f["path"]).name: f["action"] for f in result["files"]}
            self.assertEqual(actions["CLAUDE.md"], "merge")

    def test_rerun_replaces_the_block_without_duplicating_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "home"
            (home / ".claude").mkdir(parents=True)
            target = home / ".claude" / "CLAUDE.md"
            target.write_text("# My notes\n", encoding="utf-8")
            global_adapters.install_global("claude-code", support.REPO_ROOT, dest_root=home)
            global_adapters.install_global("claude-code", support.REPO_ROOT, dest_root=home)
            merged = target.read_text(encoding="utf-8")
            self.assertEqual(merged.count(global_adapters._INSTRUCTIONS_BEGIN), 1)
            self.assertTrue(merged.startswith("# My notes"))


class GlobalCliTests(unittest.TestCase):
    def test_unknown_harness_fails_loudly(self):
        with self.assertRaises(ValueError):
            global_adapters.install_global("nope", support.REPO_ROOT)

    def test_global_and_output_are_exclusive(self):
        args = Namespace(global_=True, output="somewhere", dry_run=True)
        self.assertEqual(commands.cmd_adapter_opencode(args), 2)

    def test_global_root_uses_xdg_when_home_is_injected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = global_adapters.global_root("opencode", home=tmp)
            self.assertEqual(root, Path(tmp) / ".config" / "opencode")


class GlobalParserTests(unittest.TestCase):
    """End-to-end parser checks: `adapter <harness>` must reach its own parser."""

    def test_opencode_global_dry_run(self):
        from se_core import cli

        self.assertEqual(cli.main(["adapter", "opencode", "--global", "--dry-run"]), 0)

    def test_deepseek_global_dry_run(self):
        from se_core import cli

        self.assertEqual(cli.main(["adapter", "deepseek", "--global", "--dry-run"]), 0)

    def test_pi_global_dry_run(self):
        from se_core import cli

        self.assertEqual(cli.main(["adapter", "pi", "--global", "--dry-run"]), 0)

    def test_codex_global_dry_run(self):
        from se_core import cli

        self.assertEqual(cli.main(["adapter", "codex", "--global", "--dry-run"]), 0)


if __name__ == "__main__":
    unittest.main()
