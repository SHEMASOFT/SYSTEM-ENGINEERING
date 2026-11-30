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


class GlobalCliTests(unittest.TestCase):
    def test_unsupported_harness_fails_loudly(self):
        args = Namespace(global_=True, output=None, dry_run=False)
        self.assertEqual(commands.cmd_adapter_pi(args), 2)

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

    def test_unsupported_harness_via_cli(self):
        from se_core import cli

        self.assertEqual(cli.main(["adapter", "pi", "--global"]), 2)


if __name__ == "__main__":
    unittest.main()
