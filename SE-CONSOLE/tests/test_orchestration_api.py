"""Phase 3 (Increment 3.3) tests: SE-CONSOLE /api/orchestration observability endpoint."""

from __future__ import annotations

import unittest

from console import api


class OrchestrationApiTests(unittest.TestCase):
    def test_orchestration_route_registered_and_reads_external_aeo_project(self) -> None:
        self.assertIn("/api/orchestration", api.ROUTES)
        code, body = api.api_orchestration({"rel_path": "DOCS/initiatives/AEO"})
        self.assertEqual(code, 200, body)
        self.assertEqual(body["rel_path"], "DOCS/initiatives/AEO")
        self.assertIn("workflows", body)
        self.assertIn("checkpoints", body)
        self.assertIn("hars", body)
        self.assertIn("summary", body)

    def test_orchestration_accepts_project_alias(self) -> None:
        code, body = api.api_orchestration({"project": "DOCS/initiatives/AEO"})
        self.assertEqual(code, 200, body)
        self.assertEqual(body["rel_path"], "DOCS/initiatives/AEO")

    def test_orchestration_rejects_traversal_and_missing_projects(self) -> None:
        code, _ = api.api_orchestration({"rel_path": "../SCRIPTS"})
        self.assertEqual(code, 400)
        code2, _ = api.api_orchestration({"rel_path": "PROJECTS/DOES-NOT-EXIST-999"})
        self.assertEqual(code2, 404)


if __name__ == "__main__":
    unittest.main()
