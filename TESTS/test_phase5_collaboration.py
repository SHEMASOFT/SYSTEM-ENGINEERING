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

    def test_hmac_signed_user_tokens_fail_closed(self) -> None:
        from se_core.collaboration import issue_user_token, verify_user_token

        secret = "super-secret-signing-key-for-se-console-2026"
        t0 = 1_700_000_000.0
        tok = issue_user_token(actor_id="maria.qa", role="approver", secret=secret, ttl_seconds=600, now_ts=t0)
        ok = verify_user_token(tok, secret=secret, now_ts=t0 + 10)
        self.assertTrue(ok["valid"])
        self.assertEqual(ok["actor_id"], "maria.qa")
        self.assertEqual(ok["role"], "approver")

        # Tampered signature fails closed
        bad_sig = verify_user_token(tok[:-4] + "AAAA", secret=secret, now_ts=t0 + 10)
        self.assertFalse(bad_sig["valid"])

        # Expired token fails closed
        expired = verify_user_token(tok, secret=secret, now_ts=t0 + 700)
        self.assertFalse(expired["valid"])

    def test_remote_lease_merge_and_conflict_detection(self) -> None:
        from se_core.collaboration import merge_lease_stores, sync_leases_from_snapshot

        t0 = 1_700_000_000.0
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            acquire_lease(proj, "TASK-0001", actor_id="ana", ttl_seconds=600, now_ts=t0)
            remote_ok = {
                "schema": "se.leases/1",
                "leases": {
                    "TASK-0002": {
                        "resource_id": "TASK-0002",
                        "actor_id": "luis",
                        "acquired_at": "2026-12-17T10:00:00Z",
                        "expires_at_epoch": t0 + 600,
                    }
                },
            }
            merged = sync_leases_from_snapshot(proj, remote_ok, now_ts=t0 + 5)
            self.assertEqual(merged["status"], "MERGED")
            self.assertEqual(len(list_leases(proj, now_ts=t0 + 5)), 2)

            # Cross-actor conflict on TASK-0001 fails closed
            remote_conflict = {
                "schema": "se.leases/1",
                "leases": {
                    "TASK-0001": {
                        "resource_id": "TASK-0001",
                        "actor_id": "carlos",
                        "acquired_at": "2026-12-17T10:05:00Z",
                        "expires_at_epoch": t0 + 600,
                    }
                },
            }
            res = merge_lease_stores(merged["store"], remote_conflict, now_ts=t0 + 10)
            self.assertEqual(res["status"], "CONFLICT")
            self.assertEqual(res["conflicts"][0]["resource_id"], "TASK-0001")

    def test_workflow_engine_enforces_active_lease_fail_closed(self) -> None:
        import os
        from se_core.orchestration.engine import OrchestrationEngine

        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            (proj / "PROJECT.json").write_text(
                json.dumps({
                    "schema_version": "1",
                    "project_id": "PRJ-COLLAB",
                    "name": "Collab Test",
                    "owner": "team",
                    "lifecycle_state": "DRAFT",
                    "version": "0.1.0",
                }),
                encoding="utf-8",
            )
            wf_dir = proj / "workflows"
            wf_dir.mkdir()
            (wf_dir / "WF-0001.json").write_text(
                json.dumps({
                    "schema_version": "1",
                    "workflow_id": "WF-0001",
                    "project_id": "PRJ-COLLAB",
                    "name": "Lease Guard WF",
                    "version": "1.0.0",
                    "status": "READY",
                    "nodes": [{"node_id": "n1", "agent": "shema-ai-implementer", "action": "noop", "inputs": {"task_id": "TASK-0099"}, "outputs": {}}],
                    "edges": [],
                    "created_at": "2026-12-17T00:00:00Z",
                    "updated_at": "2026-12-17T00:00:00Z",
                }),
                encoding="utf-8",
            )
            acquire_lease(proj, "TASK-0099", actor_id="ana", harness="antigravity", ttl_seconds=600)

            old_actor = os.environ.get("SE_ACTOR")
            os.environ["SE_ACTOR"] = "luis"
            try:
                engine = OrchestrationEngine()
                res = engine.execute("WF-0001", "PRJ-COLLAB", project_dir=proj, dry_run=False)
                self.assertEqual(res["status"], "FAILED")
                self.assertIn("LEASE_CONFLICT", res["error"])
                self.assertEqual(res["lease_conflict"]["actor_id"], "ana")
            finally:
                if old_actor is None:
                    os.environ.pop("SE_ACTOR", None)
                else:
                    os.environ["SE_ACTOR"] = old_actor


if __name__ == "__main__":
    unittest.main()
