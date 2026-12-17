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

    def test_web_installer_ui_exposes_antigravity_and_lifecycle_buttons(self) -> None:
        html = (ROOT / "SCRIPTS" / "se_installer_web" / "static" / "index.html").read_text(encoding="utf-8")
        for token in (
            'id="rt-antigravity"',
            'id="ad-rt-antigravity"',
            "runLifecycle('setup')",
            "runLifecycle('sync')",
            "runLifecycle('update')",
            "runLifecycle('doctor')",
        ):
            self.assertIn(token, html)

    def test_console_ui_exposes_graph_and_orchestration_tab(self) -> None:
        html = (ROOT / "SE-CONSOLE" / "web" / "index.html").read_text(encoding="utf-8")
        js = (ROOT / "SE-CONSOLE" / "web" / "assets" / "console.js").read_text(encoding="utf-8")
        self.assertIn('data-view="graph"', html)
        self.assertIn("async function viewGraph()", js)
        self.assertIn("/api/graph?project=", js)
        self.assertIn("/api/orchestration?project=", js)

    def test_intelligence_engine_resolves_docs_initiatives_and_external_dir(self) -> None:
        from se_core.intelligence.engine import IntelligenceEngine

        eng = IntelligenceEngine(root=ROOT)
        aeo_dir = eng._find_project_dir("PRJ-AEO")
        self.assertIsNotNone(aeo_dir)
        self.assertEqual(aeo_dir.name, "AEO")

        direct = eng._find_project_dir("PRJ-AEO", project_dir=ROOT / "DOCS" / "initiatives" / "AEO")
        self.assertEqual(direct, ROOT / "DOCS" / "initiatives" / "AEO")


if __name__ == "__main__":
    unittest.main()
