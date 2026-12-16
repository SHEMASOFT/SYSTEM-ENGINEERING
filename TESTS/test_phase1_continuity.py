"""Phase 1 Increment 1.4: Multi-harness continuity (handoff, HAR, resume, context)."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import support  # noqa: E402


class Phase1ContinuityTests(unittest.TestCase):
    def test_handoff_create_and_load_json_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = support.make_full_project(Path(tmp) / "p")
            code, out = support.run_cli(
                "handoff", "create", "--project", str(project), "--by", "tester", "--json"
            )
            self.assertEqual(code, 0, out)
            created = json.loads(out)
            self.assertEqual(created["status"], "PASS")
            self.assertTrue(created["details"]["written"])
            self.assertTrue((project / "HANDOFF.json").exists())

            lcode, lout = support.run_cli("handoff", "load", "--project", str(project), "--json")
            self.assertEqual(lcode, 0, lout)
            loaded = json.loads(lout)
            self.assertEqual(loaded["status"], "PASS")
            self.assertEqual(loaded["details"]["handoff"]["project_id"], "PRJ-TEST-001")

    def test_resume_strips_duplicate_se_prefix_before_invoking_se_py(self):
        from se_core.commands import _har_store

        with tempfile.TemporaryDirectory() as tmp:
            project = support.make_full_project(Path(tmp) / "p")
            code, out = support.run_cli(
                "har", "create",
                "--project", str(project),
                "--requested-action", "Continue workflow?",
                "--by", "tester",
            )
            self.assertEqual(code, 0, out)
            har_id = "HAR-0001"
            with _har_store(project) as store:
                store.update_har(
                    har_id,
                    {
                        "state": "ANSWERED",
                        "answer": "yes",
                        "resume": {
                            "cwd": str(project.resolve()),
                            "command": f"se status --project {project}",
                            "adapter": "opencode",
                        },
                    },
                )

            captured = {}

            def fake_run(cmd_parts, **kwargs):
                captured["cmd"] = cmd_parts
                return mock.Mock(returncode=0, stdout="OK\n", stderr="")

            with mock.patch("se_core.commands.subprocess.run", side_effect=fake_run):
                rcode, rout = support.run_cli(
                    "resume", har_id, "--project", str(project), "--by", "owner"
                )
            self.assertEqual(rcode, 0, rout)
            # Must NOT contain a duplicate 'se' token right after se.py
            self.assertEqual(captured["cmd"][2], "status", captured["cmd"])


if __name__ == "__main__":
    unittest.main()
