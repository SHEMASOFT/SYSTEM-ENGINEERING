"""Phase 1 Increment 1.2: Ceremony FAIL==FAIL bypass, authority, and capabilities hardening."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import support  # noqa: E402

from se_core import authority, capabilities, ceremony  # noqa: E402

REPO_ROOT = Path(support.REPO_ROOT)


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
                    verdict="PASS",
                    evidence=[{"id": "EVD-0001", "claim": "Tests", "result": "FAIL"}],
                ),
            )
            report = ceremony.check_project_ceremony(project)
            self.assertTrue(report["failures"], "FAIL==FAIL under PASS verdict must be rejected")
            self.assertTrue(any("contradicts a PASS verdict" in f for f in report["failures"]), report["failures"])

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


if __name__ == "__main__":
    unittest.main()
