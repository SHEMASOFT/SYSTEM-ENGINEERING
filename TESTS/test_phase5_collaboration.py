"""Unit & E2E tests for Phase B Multi-User Remote Collaboration (v0.15.0)."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "SCRIPTS"
CONSOLE_DIR = ROOT / "SE-CONSOLE"
for p in (str(SCRIPTS_DIR), str(CONSOLE_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from se_core.collaboration import (
    acquire_lease,
    check_lease_conflict,
    evaluate_console_rbac,
    list_leases,
    list_personal_memory,
    promote_personal_to_team,
    release_lease,
    resolve_actor_identity,
    write_personal_memory,
)


class PhaseBCollaborationTests(unittest.TestCase):
    def test_actor_identity_resolution_and_validation(self) -> None:
        ident = resolve_actor_identity(actor_id="alice.dev", harness="antigravity", session_origin="remote")
        self.assertEqual(ident["actor_id"], "alice.dev")
        self.assertEqual(ident["harness"], "antigravity")
        self.assertEqual(ident["session_origin"], "remote")
        with self.assertRaises(ValueError):
            resolve_actor_identity(actor_id="../bad/actor")

    def test_optimistic_lease_lifecycle_conflict_and_expiry(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            t0 = 1_700_000_000.0

            acq = acquire_lease(proj, "TASK-0042", actor_id="alice", harness="antigravity", ttl_seconds=120, now_ts=t0)
            self.assertEqual(acq["status"], "ACQUIRED")

            # Same actor renews cleanly
            ren = acquire_lease(proj, "TASK-0042", actor_id="alice", harness="antigravity", ttl_seconds=120, now_ts=t0 + 10)
            self.assertEqual(ren["status"], "RENEWED")

            # Second actor gets fail-closed CONFLICT
            conf = acquire_lease(proj, "TASK-0042", actor_id="bob", harness="opencode", ttl_seconds=120, now_ts=t0 + 20)
            self.assertEqual(conf["status"], "CONFLICT")
            self.assertIsNotNone(check_lease_conflict(proj, "TASK-0042", "bob", now_ts=t0 + 20))

            # Non-owner release is denied without force
            denied = release_lease(proj, "TASK-0042", actor_id="bob", force=False, now_ts=t0 + 20)
            self.assertEqual(denied["status"], "DENIED")

            # After TTL expires, bob can acquire cleanly
            acq_bob = acquire_lease(proj, "TASK-0042", actor_id="bob", harness="opencode", ttl_seconds=120, now_ts=t0 + 200)
            self.assertEqual(acq_bob["status"], "ACQUIRED")
            self.assertEqual(len(list_leases(proj, now_ts=t0 + 205)), 1)

            # Force release by admin works
            rel = release_lease(proj, "TASK-0042", actor_id="lead", force=True, now_ts=t0 + 210)
            self.assertEqual(rel["status"], "RELEASED")
            self.assertTrue(rel["forced"])
            self.assertEqual(list_leases(proj, now_ts=t0 + 215), [])

    def test_personal_vs_team_memory_promotion(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            entry = write_personal_memory(
                proj,
                kind="gotcha",
                summary="Always run se doctor with PYTHONPATH in offline mode",
                tags=["ci", "offline"],
                actor_id="alice",
                harness="antigravity",
            )
            self.assertEqual(entry["scope"], "personal")
            items = list_personal_memory(proj)
            self.assertEqual(len(items), 1)

            candidate = promote_personal_to_team(proj, entry["memory_id"], actor_id="alice")
            self.assertEqual(candidate["schema"], "se.memory-promotion/1")
            self.assertEqual(candidate["target_scope"], "team")
            self.assertTrue(candidate["review_required"])
            self.assertEqual(candidate["kind"], "GOTCHA")

    def test_console_rbac_and_collaboration_endpoint(self) -> None:
        self.assertFalse(evaluate_console_rbac("viewer", "run.checkpoint")["allowed"])
        self.assertFalse(evaluate_console_rbac("approver", "run.close")["allowed"])
        self.assertTrue(evaluate_console_rbac("approver", "transition.attest")["allowed"])
        self.assertTrue(evaluate_console_rbac("operator", "run.checkpoint")["allowed"])
        self.assertFalse(evaluate_console_rbac("superuser", "run.close")["allowed"])

        from console import api as console_api

        status, body = console_api.api_collaboration({"project": "DOCS/initiatives/AEO"})
        self.assertEqual(status, 200)
        self.assertEqual(body["schema"], "se.collaboration/1")
        self.assertIsInstance(body["active_leases"], list)

        bad_status, _ = console_api.api_collaboration({"project": "../outside"})
        self.assertEqual(bad_status, 400)

    def test_se_collab_cli_end_to_end(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cli = [sys.executable, str(ROOT / "SCRIPTS" / "se.py"), "collab"]
            p1 = subprocess.run(
                cli + ["claim", "--project", tmp, "--resource", "TASK-0100", "--actor", "alice", "--harness", "antigravity", "--json"],
                cwd=str(ROOT), capture_output=True, text=True, check=False,
            )
            self.assertEqual(p1.returncode, 0, p1.stderr)
            self.assertEqual(json.loads(p1.stdout)["status"], "ACQUIRED")

            p2 = subprocess.run(
                cli + ["claim", "--project", tmp, "--resource", "TASK-0100", "--actor", "bob", "--json"],
                cwd=str(ROOT), capture_output=True, text=True, check=False,
            )
            self.assertEqual(p2.returncode, 1)
            self.assertEqual(json.loads(p2.stdout)["status"], "CONFLICT")

            p3 = subprocess.run(
                cli + ["status", "--project", tmp, "--json"],
                cwd=str(ROOT), capture_output=True, text=True, check=False,
            )
            self.assertEqual(p3.returncode, 0)
            self.assertEqual(json.loads(p3.stdout)["count"], 1)

            p4 = subprocess.run(
                cli + ["release", "--project", tmp, "--resource", "TASK-0100", "--actor", "alice", "--json"],
                cwd=str(ROOT), capture_output=True, text=True, check=False,
            )
            self.assertEqual(p4.returncode, 0)
            self.assertEqual(json.loads(p4.stdout)["status"], "RELEASED")


if __name__ == "__main__":
    unittest.main()
