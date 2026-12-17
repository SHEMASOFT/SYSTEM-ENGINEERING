"""v0.14.0 (Increment 4.1) tests: compact ODD/SDD slice injection & workflow RDD emission."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "SCRIPTS"))
sys.path.insert(0, str(ROOT / "TESTS"))

import support
from se_core.ceremony import check_project_ceremony
from se_core.orchestration.artifacts_emitter import (
    emit_node_execution_records,
    emit_workflow_rdd,
)
from se_core.orchestration.design_context import build_sdd_odd_slice
from se_core.paths import load_json
from se_core.schemas import load_schemas, validate


class SddOddRddOrchestrationTests(unittest.TestCase):
    def test_build_sdd_odd_slice_compacts_large_design_docs_and_preserves_chosen_alternative(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = Path(td) / "PRJ-DESIGN-01"
            support.make_project(project)
            project_id = load_json(project / "PROJECT.json")["project_id"]

            # Create a large APPROVED SDD with verbose prose and multiple components
            sdd = support.sdd(
                project_id=project_id,
                status="APPROVED",
                summary="Very long architecture summary " + ("details " * 200),
                context="Extensive background context " + ("history " * 200),
                architecture={
                    "overview": "Overview " + ("notes " * 200),
                    "components": [
                        {
                            "name": "auth-service",
                            "responsibility": "Handles JWT validation and session signing",
                            "interfaces": ["POST /auth/login", "POST /auth/refresh"],
                            "dependencies": ["token-store"],
                        },
                        {
                            "name": "billing-worker",
                            "responsibility": "Processes monthly invoices and webhooks",
                            "interfaces": ["POST /billing/charge"],
                            "dependencies": ["stripe-api"],
                        },
                    ],
                    "data_flow": "Flow " + ("step " * 150),
                    "deployment": "K8s " + ("node " * 150),
                },
                requirements_coverage=[],
            )
            support.write_json(project / "sdds" / "SDD-0001.json", sdd)

            # Create an APPROVED ODD with 1 chosen and 2 rejected alternatives
            odd = {
                "schema_version": "1",
                "odd_id": "ODD-0001",
                "project_id": project_id,
                "title": "Auth token storage RFC",
                "version": "1.0.0",
                "status": "APPROVED",
                "kind": "rfc",
                "summary": "Evaluate token storage options " + ("prose " * 150),
                "problem": "Need stateless revocable tokens",
                "context": "Multi-region deployment",
                "assumptions": ["Redis is available"],
                "constraints": ["Zero plaintext secrets in logs", "p99 < 20ms"],
                "alternatives": [
                    {
                        "id": "ALT-1",
                        "name": "Signed JWT + Redis revocation list",
                        "description": "Short-lived JWT with compact revocation set",
                        "pros": ["Fast verification"],
                        "cons": ["Needs Redis"],
                        "estimated_effort": "small",
                        "decision": "chosen",
                    },
                    {
                        "id": "ALT-2",
                        "name": "Opaque DB tokens only",
                        "description": "Lookup every request in primary SQL DB",
                        "pros": ["Simple"],
                        "cons": ["High DB load"],
                        "estimated_effort": "small",
                        "decision": "rejected",
                    },
                ],
                "proposed_design": {
                    "overview": "Use ALT-1",
                    "key_decisions": ["15m access token TTL"],
                    "components": [{"name": "auth-service", "role": "Token issuer & validator", "interfaces": ["POST /auth/login"]}],
                    "data_considerations": "Store only jti hash",
                    "operational_considerations": "Alert on Redis latency",
                },
                "evaluation": {
                    "criteria": [{"name": "latency", "weight": 0.5}, {"name": "security", "weight": 0.5}],
                    "scores": {"ALT-1": {"latency": 9, "security": 9}, "ALT-2": {"latency": 4, "security": 8}},
                    "winner": "ALT-1",
                    "rationale": "ALT-1 meets latency and security bounds",
                },
            }
            support.write_json(project / "odds" / "ODD-0001.json", odd)

            node = {
                "node_id": "task-0001",
                "agent": "shema-ai-implementer",
                "action": "execute:TASK-0001",
                "inputs": {"task_id": "TASK-0001", "title": "Implement auth-service JWT validation"},
            }
            design_slice, metrics = build_sdd_odd_slice(project, node, max_tokens=300)

            self.assertIn("sdd", design_slice)
            self.assertIn("odd", design_slice)
            self.assertLessEqual(metrics["slice_tokens"], 300)
            self.assertGreater(metrics["savings_pct"], 70.0)
            self.assertEqual(design_slice["sdd"][0]["components"][0]["name"], "auth-service")
            self.assertEqual(
                design_slice["odd"][0]["chosen_alternative"]["name"],
                "Signed JWT + Redis revocation list",
            )
            self.assertIn("Opaque DB tokens only", design_slice["odd"][0]["rejected_alternatives"])

    def test_emit_workflow_rdd_produces_schema_valid_receipt_satisfying_ceremony(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = Path(td) / "PRJ-RDD-01"
            support.make_project(project)
            manifest = load_json(project / "PROJECT.json")
            manifest["profiles"] = {"work": {"type": "software", "scale": "medium", "risk": "medium"}}
            support.write_json(project / "PROJECT.json", manifest)
            project_id = manifest["project_id"]

            # Add valid REQ + APPROVED SDD + TASK
            support.write_json(project / "requirements" / "REQ-0001.json", support.requirement(id="REQ-0001", project_id=project_id))
            support.write_json(
                project / "sdds" / "SDD-0001.json",
                support.sdd(project_id=project_id, status="APPROVED", requirements_coverage=["REQ-0001"]),
            )
            support.write_json(
                project / "tasks" / "TASK-0001.json",
                support.task(id="TASK-0001", status="READY", dependencies=[]),
            )

            # Emit per-node EVD/ART/EXR
            emitted = emit_node_execution_records(
                project,
                workflow_id="WF-0001",
                execution_id="WEX-0001",
                node={"node_id": "task-0001", "agent": "shema-ai-implementer", "inputs": {"task_id": "TASK-0001"}},
                node_result={"status": "COMPLETED", "outputs": {}},
            )
            self.assertIsNotNone(emitted["evidence_id"])

            # Emit workflow RDD from emitted EVD
            rdd = emit_workflow_rdd(
                project,
                workflow_id="WF-0001",
                execution_id="WEX-0001",
                evidence_ids=[emitted["evidence_id"]],
            )
            schemas = load_schemas(ROOT)
            self.assertEqual(validate(rdd, schemas["rdd"]), [])
            self.assertEqual(rdd["status"], "REVIEW")
            self.assertEqual(rdd["verdict"], "PASS")

            # Ceremony check must now PASS with our APPROVED SDD + emitted PASS RDD
            cer = check_project_ceremony(project)
            self.assertEqual(cer["failures"], [], cer)


if __name__ == "__main__":
    unittest.main()
