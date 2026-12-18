"""Phase 1 Increment 1.2: ceremony, authority, and capabilities hardening.

Ported from the phase-1 governance hardening work onto the current ``main``:

* ceremony: an RDD in ``DRAFT`` is an unfinished review and terminal statuses
  (``SUPERSEDED``/``ARCHIVED``) cannot satisfy ``receipt_required``; a receipt
  resting on ``FAIL`` evidence is rejected whatever its verdict, and a ``PASS``
  verdict still cannot rest on ``BLOCKED`` evidence;
* authority: whitespace or non-string operator tokens are never accepted;
* capabilities: canonical ``id`` keys resolve in the plan context and ``DENY``
  is sticky across layers (a more specific layer cannot silently re-grant).
"""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import support  # noqa: E402

from se_core import authority, capabilities, ceremony  # noqa: E402
from se_core.paths import load_json  # noqa: E402

REPO_ROOT = Path(support.REPO_ROOT)


def write_manifest(project: Path, **over) -> None:
    path = project / "PROJECT.json"
    data = load_json(path)
    data.update(over)
    support.write_json(path, data)


def profile(project: Path, scale="medium", risk="low") -> None:
    write_manifest(
        project,
        profiles={"work": {"type": "software", "scale": scale, "risk": risk}},
    )


def write_rdd(project: Path, **over) -> None:
    support.write_json(project / "rdds" / "RDD-0001.json", support.rdd(**over))


class Phase1GovernanceHardeningTests(unittest.TestCase):
    def test_ceremony_rejects_pass_verdict_with_failing_evidence_even_when_matching(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = support.make_full_project(Path(tmp) / "p")
            manifest = json.loads((project / "PROJECT.json").read_text(encoding="utf-8"))
            manifest["profiles"] = {"work": {"type": "feature", "scale": "large", "risk": "high"}}
            support.write_json(project / "PROJECT.json", manifest)
            support.write_json(project / "sdds" / "SDD-0001.json", support.sdd(status="APPROVED"))
            # FAIL==FAIL attack: EVD is FAIL, RDD claims evidence result FAIL AND overall verdict PASS
            support.write_json(project / "evidence" / "EVD-0001.json", support.evidence(result="FAIL"))
            support.write_json(
                project / "rdds" / "RDD-0001.json",
                support.rdd(
                    status="REVIEW",
                    verdict="PASS",
                    evidence=[{"id": "EVD-0001", "claim": "Tests", "result": "FAIL"}],
                ),
            )
            report = ceremony.check_project_ceremony(project)
            self.assertTrue(report["failures"], "FAIL==FAIL under PASS verdict must be rejected")
            self.assertTrue(
                any("reports FAIL" in f for f in report["failures"]), report["failures"]
            )

    def test_capabilities_resolve_plan_uses_canonical_ids_and_strict_deny_precedence(self):
        agent = {"id": "AG-0006", "name": "implementer", "capability_requires": ["filesystem.read"]}
        skill = {
            "skill_id": "SK-TEST",
            "capabilities": {"required": ["filesystem.read"]},
            "constraints": {"write": "forbidden"},
        }
        task = {
            "id": "TASK-0001",
            "capability_policy": {"allows": ["filesystem.write"]},
        }
        plan = capabilities.resolve_plan(root=REPO_ROOT, agent=agent, skill=skill, task=task)
        self.assertEqual(plan["status"], "CONFLICT")
        self.assertEqual(plan["context"]["agent"], "AG-0006")
        self.assertEqual(plan["context"]["task"], "TASK-0001")
        self.assertEqual(plan["capabilities"]["filesystem.write"]["status"], "DENY")

        # validate_agent_policy should report real id/name, never '?'
        errs = capabilities.validate_agent_policy(
            {"id": "AG-0006", "name": "implementer", "capability_requires": ["nonexistent.cap"]},
            capabilities.known_capabilities(REPO_ROOT),
            capabilities.operation_map(REPO_ROOT),
        )
        self.assertEqual(len(errs), 1)
        self.assertIn("AG-0006", errs[0])

    def test_authority_rejects_whitespace_or_non_string_token(self):
        ok_ws, proof_ws = authority.verify("   \n\t  ", source="flag")
        self.assertFalse(ok_ws)
        self.assertEqual(proof_ws, {})

        ok_none, proof_none = authority.verify(None, source="flag")  # type: ignore[arg-type]
        self.assertFalse(ok_none)
        self.assertEqual(proof_none, {})


class CeremonyReceiptHardeningTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.project = support.make_project(Path(self._tmp.name) / "p")

    def test_draft_rdd_is_not_a_receipt(self):
        profile(self.project)
        write_rdd(self.project, status="DRAFT")

        failures = ceremony.check_project_ceremony(self.project)["failures"]

        self.assertEqual(len(failures), 1, failures)
        self.assertIn("DRAFT", failures[0])

    def test_review_rdd_is_a_receipt(self):
        profile(self.project)
        support.write_json(self.project / "evidence" / "EVD-0001.json", support.evidence())
        write_rdd(self.project, status="REVIEW")

        self.assertEqual(ceremony.check_project_ceremony(self.project)["failures"], [])

    def test_terminal_rdd_status_is_not_a_receipt(self):
        profile(self.project)
        support.write_json(self.project / "evidence" / "EVD-0001.json", support.evidence())

        for status in ("SUPERSEDED", "ARCHIVED"):
            with self.subTest(status=status):
                write_rdd(self.project, status=status, verdict="PASS")
                failures = ceremony.check_project_ceremony(self.project)["failures"]
                self.assertEqual(len(failures), 1, failures)
                self.assertIn(status, failures[0])
                self.assertIn("terminal", failures[0])

    def test_failed_evidence_invalidates_the_receipt(self):
        profile(self.project)
        support.write_json(
            self.project / "evidence" / "EVD-0001.json",
            support.evidence(result="FAIL"),
        )

        for verdict in ("PASS", "PARTIAL"):
            with self.subTest(verdict=verdict):
                write_rdd(
                    self.project,
                    status="REVIEW",
                    verdict=verdict,
                    evidence=[{"id": "EVD-0001", "claim": "Tests pass", "result": "FAIL"}],
                )
                failures = ceremony.check_project_ceremony(self.project)["failures"]
                self.assertEqual(len(failures), 1, failures)
                self.assertIn("FAIL", failures[0])

    def test_pass_verdict_with_blocked_evidence_is_rejected(self):
        profile(self.project)
        support.write_json(
            self.project / "evidence" / "EVD-0001.json",
            support.evidence(result="BLOCKED"),
        )
        write_rdd(
            self.project,
            status="REVIEW",
            verdict="PASS",
            evidence=[{"id": "EVD-0001", "claim": "Tests pass", "result": "BLOCKED"}],
        )

        failures = ceremony.check_project_ceremony(self.project)["failures"]

        self.assertEqual(len(failures), 1, failures)
        self.assertIn("contradicts a PASS verdict", failures[0])

    def test_policy_file_declares_rejected_rdd_statuses(self):
        policy_file = json.loads(
            (support.REPO_ROOT / "CORE" / "policies" / "ceremony.json").read_text(encoding="utf-8")
        )
        rejected = policy_file["receipt_status_rejected"]

        self.assertIn("DRAFT", rejected)
        self.assertTrue({"SUPERSEDED", "ARCHIVED"} <= set(rejected))
        self.assertEqual(
            set(rejected), set(ceremony._DEFAULT_POLICY["receipt_status_rejected"])
        )
        rdd_statuses = set(support.schemas()["rdd"]["properties"]["status"]["enum"])
        self.assertTrue(set(rejected) <= rdd_statuses, rejected)


class CapabilityDenyPrecedenceTests(unittest.TestCase):
    def test_resolve_plan_reads_the_canonical_id_keys(self):
        plan = capabilities.resolve_plan(
            agent={"id": "AG-0007"},
            skill={"skill_id": "SKL-0001"},
            task={"id": "TASK-0001"},
        )

        self.assertEqual(plan["context"]["agent"], "AG-0007")
        self.assertEqual(plan["context"]["skill"], "SKL-0001")
        self.assertEqual(plan["context"]["task"], "TASK-0001")

    def test_skill_deny_is_not_regranted_by_a_task_allow(self):
        plan = capabilities.resolve_plan(
            skill={"skill_id": "SKL-0001", "constraints": {"write": "forbidden"}},
            task={"id": "TASK-0001", "capability_policy": {"allows": ["filesystem.write"]}},
        )

        self.assertEqual(plan["capabilities"]["filesystem.write"]["status"], "DENY")
        self.assertTrue(
            any("write" in conflict.lower() for conflict in plan["conflicts"]),
            plan["conflicts"],
        )
        self.assertIn("task", plan["capabilities"]["filesystem.write"]["sources"])

    def test_skill_required_write_is_still_reported_as_a_conflict(self):
        plan = capabilities.resolve_plan(
            skill={"skill_id": "SKL-0001", "constraints": {"write": "forbidden"}},
            task={"id": "TASK-0001", "capability_policy": {"requires": ["filesystem.write"]}},
        )

        self.assertEqual(plan["status"], "CONFLICT")
        self.assertTrue(
            any("filesystem.write" in conflict for conflict in plan["conflicts"]),
            plan["conflicts"],
        )


if __name__ == "__main__":
    unittest.main()
