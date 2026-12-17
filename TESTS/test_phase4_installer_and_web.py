"""Unit tests for unified installer lifecycle, Antigravity detection, and Web Installer builders."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "SCRIPTS"
WEB_INSTALLER_DIR = SCRIPTS_DIR / "se_installer_web"
for p in (str(SCRIPTS_DIR), str(WEB_INSTALLER_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from se_core import setup as se_setup
from se_installer_web import lifecycle


class UnifiedInstallerAndWebTests(unittest.TestCase):
    def test_setup_detects_antigravity_agents_dir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".agents").mkdir()
            self.assertEqual(se_setup.detect_harness(root), "antigravity")

    def test_web_installer_supports_all_seven_runtimes(self) -> None:
        expected = {
            "opencode",
            "claude-code",
            "codex",
            "deepseek",
            "pi",
            "hermes",
            "antigravity",
        }
        self.assertEqual(set(lifecycle.SUPPORTED_RUNTIMES), expected)

    def test_web_lifecycle_command_builders(self) -> None:
        cli = Path("/repo/SCRIPTS/se.py")
        setup_cmd = lifecycle.build_setup_command(
            "python3", cli, project=".", harness="antigravity", dry_run=True
        )
        self.assertEqual(
            setup_cmd,
            ["python3", str(cli), "setup", "--project", ".", "--harness", "antigravity", "--dry-run"],
        )

        sync_cmd = lifecycle.build_sync_command("python3", cli, project=".", check=True)
        self.assertEqual(
            sync_cmd,
            ["python3", str(cli), "sync", "--project", ".", "--check"],
        )

        update_cmd = lifecycle.build_update_command("python3", cli, project=".", dry_run=True, force=True)
        self.assertEqual(
            update_cmd,
            ["python3", str(cli), "update", "--project", ".", "--dry-run", "--force"],
        )

        doctor_cmd = lifecycle.build_doctor_command("python3", cli, as_json=True)
        self.assertEqual(doctor_cmd, ["python3", str(cli), "doctor", "--json"])


if __name__ == "__main__":
    unittest.main()
