"""Regression tests for automated release_master.py documentation & workspace synchronization."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "SCRIPTS"))

import release_master as rm


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


class ReleaseMasterDocsSyncTests(unittest.TestCase):
    def test_plan_updates_and_consistency_cover_live_docs_ui_and_managed_projects(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _write(repo / "VERSION", "0.12.0\n")
            _write(repo / "SYSTEM.json", json.dumps({"master_system_version": "0.12.0"}))
            _write(repo / "MASTER SYSTEM/VERSION", "0.12.0\n")
            _write(repo / "MASTER SYSTEM/MANIFEST.json", json.dumps({"master_system_version": "0.12.0"}))
            _write(
                repo / ".opencode/adapter-manifest.json",
                json.dumps({"adapter_version": "0.12.0", "engine_version": "0.12.0"}),
            )
            _write(
                repo / "README.md",
                "> Version 0.12.0 — Status: FOUNDATION\n\n- Version 0.12.0 is *foundation / dev*.\n",
            )
            _write(
                repo / "DOCS/reference/versioning.md",
                "Current version: **0.12.0**\n",
            )
            _write(
                repo / "MASTER SYSTEM/CHANGELOG.md",
                "# Changelog\n\n## [Unreleased]\n\n## [0.12.0] - 2026-11-16\n",
            )
            _write(
                repo / "SCRIPTS/se_installer_web/static/index.html",
                '<span class="mono" id="hdr-version">v0.12.0</span>\n',
            )
            _write(
                repo / "DOCS/visualization/README.md",
                "The contract numbers (**0.12.0**, 27 commands)\n",
            )
            _write(
                repo / "DOCS/visualization/index.html",
                '<b>Contrato actual</b> 0.12.0 · contract: "0.12.0"\n',
            )
            _write(
                repo / "DOCS/visuals/hero/scene.html",
                "<div>System Engineering <i>· v0.12.0</i></div>\n",
            )
            _write(
                repo / "DOCS/initiatives/AEO/PROJECT.json",
                json.dumps({
                    "project_id": "PRJ-AEO",
                    "master_system_version": "0.12.0",
                    "metadata": {"category": "MANAGED"},
                }),
            )

            # Before bump: consistent
            self.assertEqual(rm.check_reference_consistency(repo), [])

            # Plan updates to 0.13.0 and apply
            updates = rm.plan_updates(repo, "0.13.0", "test automated sync")
            for p, content in updates.items():
                _write(p, content)
            # Also update adapter manifest as generate() does during apply_release
            _write(
                repo / ".opencode/adapter-manifest.json",
                json.dumps({"adapter_version": "0.13.0", "engine_version": "0.13.0"}),
            )

            # After bump: every single surface is 0.13.0 and passes consistency check
            self.assertEqual(rm.check_reference_consistency(repo), [])
            self.assertIn("Version 0.13.0 is *foundation", (repo / "README.md").read_text(encoding="utf-8"))
            self.assertIn("v0.13.0", (repo / "SCRIPTS/se_installer_web/static/index.html").read_text(encoding="utf-8"))
            self.assertIn("**0.13.0**, 27 commands", (repo / "DOCS/visualization/README.md").read_text(encoding="utf-8"))
            self.assertIn('contract: "0.13.0"', (repo / "DOCS/visualization/index.html").read_text(encoding="utf-8"))
            self.assertIn("· v0.13.0</i>", (repo / "DOCS/visuals/hero/scene.html").read_text(encoding="utf-8"))
            aeo = json.loads((repo / "DOCS/initiatives/AEO/PROJECT.json").read_text(encoding="utf-8"))
            self.assertEqual(aeo["master_system_version"], "0.13.0")

            # Introduce drift in installer web HTML -> check_reference_consistency must catch it
            _write(
                repo / "SCRIPTS/se_installer_web/static/index.html",
                '<span class="mono" id="hdr-version">v0.12.0</span>\n',
            )
            issues = rm.check_reference_consistency(repo)
            self.assertTrue(any("se_installer_web/static/index.html" in i for i in issues), issues)


if __name__ == "__main__":
    unittest.main()
