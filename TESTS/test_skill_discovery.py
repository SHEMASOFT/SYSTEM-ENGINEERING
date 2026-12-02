"""Hermetic tests for canonical capability-aware skill discovery (T36).

The engine root, project, skills, catalog and capability registry are temporary.
Schemas are read from the shipped repository; discovery never uses the network or
writes project/HOME state.
"""

from __future__ import annotations

import builtins
import hashlib
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import support  # noqa: E402

# Preload the lazy capability import before the read-only I/O guard is enabled.
from se_core import capabilities as _capabilities  # noqa: F401,E402
from se_core.schemas import validate  # noqa: E402
from se_core.skills.discovery import discover_skills  # noqa: E402

PROJECT_ID = "PRJ-TEST-001"


def snapshot(root: Path) -> dict:
    """Return content and metadata for every file below root."""
    state = {}
    for path in sorted(root.rglob("*")):
        if path.is_file():
            stat = path.stat()
            state[str(path.relative_to(root))] = (
                stat.st_size,
                stat.st_mtime_ns,
                hashlib.sha256(path.read_bytes()).hexdigest(),
            )
    return state


class SkillDiscoveryTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.sandbox = Path(temporary.name)
        self.root = self.sandbox / "master"
        self.home = self.sandbox / "home"
        self.home.mkdir(parents=True)

        support.write_json(
            self.root / "PROJECTS" / "Alpha" / "PROJECT.json",
            support.manifest(domains=[], criticality="low"),
        )
        support.write_json(
            self.root / "CORE" / "capabilities" / "capabilities.json",
            {
                "schema_version": "1",
                "providers": [
                    {"id": "local", "availability": "available"},
                    {"id": "offline", "availability": "unavailable"},
                ],
                "capabilities": [
                    {
                        "id": "filesystem.read",
                        "provider": "local",
                        "availability": "available",
                    },
                    {
                        "id": "filesystem.search",
                        "provider": "local",
                        "availability": "available",
                    },
                    {
                        "id": "web.search",
                        "provider": "offline",
                        "availability": "available",
                    },
                    {
                        "id": "visual.review",
                        "provider": "offline",
                        "availability": "unknown",
                    },
                ],
            },
        )

    def add_skill(
        self,
        skill_id: str,
        name: str,
        *,
        required=(),
        optional=(),
        metadata=None,
        description="Skill for controlled discovery tests.",
    ):
        support.write_json(
            self.root / "SKILLS" / name / "SKILL.json",
            {
                "schema_version": "1",
                "skill_id": skill_id,
                "name": name,
                "version": "1.0.0",
                "description": description,
                "capabilities": {
                    "required": list(required),
                    "optional": list(optional),
                },
                "metadata": metadata or {},
            },
        )

    def write_catalog(self, entries):
        support.write_json(
            self.root / "CATALOG" / "skills.json",
            {"catalog_version": "1", "skills": entries},
        )

    def discover(self, capabilities, **kwargs):
        return discover_skills(
            project_id=PROJECT_ID,
            capabilities=capabilities,
            root=self.root,
            **kwargs,
        )

    @staticmethod
    def candidate(result, skill_id):
        return next(c for c in result["candidates"] if c["skill_id"] == skill_id)

    def test_canonical_match_reads_required_optional_and_metadata_lists(self):
        self.add_skill(
            "SK-1001",
            "canonical-contract",
            required=["filesystem.read"],
            optional=["web.search"],
            metadata={"capabilities": ["visual.review"]},
        )

        for capability in ("filesystem.read", "web.search", "visual.review"):
            with self.subTest(capability=capability):
                result = self.discover([capability])
                candidate = self.candidate(result, "SK-1001")
                self.assertEqual(candidate["matched_capabilities"], [capability])
                self.assertEqual(candidate["match_score"], 1.0)
                self.assertIn("Canonical capability ID match", candidate["reason"])
                self.assertNotIn("Keyword fallback", candidate["reason"])

    def test_required_and_optional_object_keys_are_not_capabilities(self):
        self.add_skill(
            "SK-1001",
            "canonical-contract",
            required=["filesystem.read"],
            optional=["web.search"],
            description="No literal legacy key appears in this description.",
        )

        result = self.discover(["required", "optional"])

        self.assertEqual(result["candidates"], [])
        self.assertEqual(
            result["summary"]["capability_vocabulary"],
            {"canonical": 0, "free_form": 2},
        )

    def test_existing_capability_makes_candidate_complementary(self):
        self.add_skill("SK-1001", "reader", required=["filesystem.read"])

        result = self.discover(["filesystem.read"])
        summary = result["summary"]
        candidate = self.candidate(result, "SK-1001")

        self.assertEqual(summary["capabilities_existing"], ["filesystem.read"])
        self.assertEqual(summary["capabilities_covered_by_candidates"], [])
        self.assertEqual(summary["capabilities_uncovered"], [])
        self.assertTrue(summary["no_skill_needed"])
        self.assertIn("already available in the system", candidate["reason"])
        self.assertIn("Complementary candidate only", candidate["reason"])

    def test_free_form_match_prevents_no_skill_needed_for_mixed_request(self):
        self.add_skill(
            "SK-1001",
            "mixed-match",
            required=["filesystem.read"],
            description="Includes verification as legacy vocabulary.",
        )

        result = self.discover(["filesystem.read", "verification"])
        summary = result["summary"]
        candidate = self.candidate(result, "SK-1001")

        self.assertFalse(summary["no_skill_needed"])
        self.assertEqual(summary["capabilities_existing"], ["filesystem.read"])
        self.assertNotIn("Complementary candidate only", candidate["reason"])
        self.assertIn(
            "Canonical capability ID match (already available in the system; "
            "complementary): filesystem.read",
            candidate["reason"],
        )
        self.assertIn(
            "Keyword fallback match for non-canonical capability vocabulary: verification",
            candidate["reason"],
        )

    def test_uncovered_free_form_prevents_no_skill_needed_for_mixed_request(self):
        self.add_skill("SK-1001", "reader", required=["filesystem.read"])

        result = self.discover(["filesystem.read", "verification"])
        summary = result["summary"]
        candidate = self.candidate(result, "SK-1001")

        self.assertFalse(summary["no_skill_needed"])
        self.assertEqual(summary["capabilities_existing"], ["filesystem.read"])
        self.assertEqual(candidate["matched_capabilities"], ["filesystem.read"])
        self.assertNotIn("Keyword fallback", candidate["reason"])

    def test_available_canonical_only_request_still_needs_no_skill(self):
        self.add_skill("SK-1001", "reader", required=["filesystem.read"])

        result = self.discover(["filesystem.read"])

        self.assertTrue(result["summary"]["no_skill_needed"])
        self.assertEqual(result["summary"]["capabilities_existing"], ["filesystem.read"])

    def test_unavailable_capability_without_candidate_is_uncovered(self):
        result = self.discover(["visual.review"])

        self.assertEqual(result["candidates"], [])
        self.assertEqual(result["summary"]["capabilities_existing"], [])
        self.assertEqual(result["summary"]["capabilities_covered_by_candidates"], [])
        self.assertEqual(result["summary"]["capabilities_uncovered"], ["visual.review"])
        self.assertFalse(result["summary"]["no_skill_needed"])

    def test_summary_distinguishes_complementary_covered_and_uncovered(self):
        self.add_skill("SK-1001", "reader", required=["filesystem.read"])
        self.add_skill("SK-1002", "web-search", required=["web.search"])

        result = self.discover(["filesystem.read", "web.search", "visual.review"])
        summary = result["summary"]
        reader = self.candidate(result, "SK-1001")
        web_search = self.candidate(result, "SK-1002")

        self.assertEqual(summary["capabilities_existing"], ["filesystem.read"])
        self.assertEqual(summary["capabilities_covered_by_candidates"], ["web.search"])
        self.assertEqual(summary["capabilities_uncovered"], ["visual.review"])
        self.assertFalse(summary["no_skill_needed"])
        self.assertIn("complementary", reader["reason"])
        self.assertIn("Canonical capability ID match: web.search", web_search["reason"])
        self.assertNotIn("already available", web_search["reason"])

    def test_keyword_fallback_is_explicit_and_only_for_free_form_terms(self):
        self.add_skill(
            "SK-1001",
            "review-workflow",
            description="Verification workflow with evidence review.",
        )
        self.add_skill(
            "SK-1002",
            "undeclared-canonical",
            description="The literal filesystem.read text is not a declaration.",
        )

        free_form = self.discover(["verification"])
        candidate = self.candidate(free_form, "SK-1001")
        self.assertEqual(candidate["matched_capabilities"], ["verification"])
        self.assertIn("Keyword fallback", candidate["reason"])
        self.assertIn("non-canonical", candidate["reason"])
        self.assertNotIn("Canonical capability ID match", candidate["reason"])
        self.assertEqual(
            free_form["summary"]["capability_vocabulary"],
            {"canonical": 0, "free_form": 1},
        )
        self.assertFalse(free_form["summary"]["no_skill_needed"])

        canonical = self.discover(["filesystem.read"])
        self.assertEqual(canonical["candidates"], [])
        self.assertEqual(canonical["summary"]["capabilities_uncovered"], [])

    def test_score_uses_canonical_and_keyword_matches_over_all_requests(self):
        self.add_skill(
            "SK-1001",
            "mixed-match",
            required=["filesystem.read"],
            description="Includes verification as legacy vocabulary.",
        )

        result = self.discover(["filesystem.read", "web.search", "verification"])
        candidate = self.candidate(result, "SK-1001")

        self.assertEqual(
            candidate["matched_capabilities"], ["filesystem.read", "verification"]
        )
        self.assertEqual(candidate["match_score"], 0.667)
        self.assertEqual(
            result["summary"]["capability_vocabulary"],
            {"canonical": 2, "free_form": 1},
        )
        self.assertEqual(result["summary"]["capabilities_uncovered"], ["web.search"])

    def test_approval_policy_and_author_are_applied(self):
        self.add_skill("SK-1001", "web-search", required=["web.search"])

        result = self.discover(
            ["web.search"], policy={"require_approval": False}, author="tester"
        )

        candidate = self.candidate(result, "SK-1001")
        self.assertFalse(candidate["requires_approval"])
        self.assertEqual(result["summary"]["approval_required"], 0)
        self.assertEqual(result["summary"]["requested_by"], "tester")

        default = self.discover(["web.search"])
        self.assertTrue(self.candidate(default, "SK-1001")["requires_approval"])
        self.assertEqual(default["summary"]["approval_required"], 1)

    def test_catalog_status_experimental_filter_and_candidate_limit(self):
        self.add_skill("SK-1001", "stable", required=["web.search"])
        self.add_skill("SK-1002", "experimental", required=["web.search"])
        self.add_skill("SK-1003", "deprecated", required=["web.search"])
        self.add_skill("SK-1004", "disabled", required=["filesystem.read"])
        self.write_catalog(
            [
                {
                    "id": "SK-1001",
                    "name": "stable",
                    "installation_state": "installed",
                    "validation_status": "validated",
                },
                {
                    "id": "SK-1002",
                    "name": "experimental",
                    "installation_state": "installed",
                    "validation_status": "experimental",
                },
                {
                    "id": "SK-1003",
                    "name": "deprecated",
                    "installation_state": "installed",
                    "validation_status": "deprecated",
                },
                {
                    "id": "SK-1004",
                    "name": "disabled",
                    "installation_state": "disabled",
                    "validation_status": "validated",
                },
            ]
        )

        default = self.discover(["web.search"])
        self.assertEqual([c["skill_id"] for c in default["candidates"]], ["SK-1001"])
        self.assertEqual(default["candidates"][0]["status"], "installed")

        included = self.discover(
            ["web.search"], policy={"include_experimental": True}
        )
        self.assertEqual(
            {c["skill_id"]: c["status"] for c in included["candidates"]},
            {"SK-1001": "installed", "SK-1002": "experimental"},
        )

        limited = self.discover(
            ["web.search"],
            policy={"include_experimental": True, "max_candidates": 1},
        )
        self.assertEqual(len(limited["candidates"]), 1)
        self.assertEqual(limited["summary"]["total_candidates"], 1)

        disabled = self.discover(["filesystem.read"])
        disabled_candidate = self.candidate(disabled, "SK-1004")
        self.assertEqual(disabled_candidate["status"], "installed")
        self.assertIn("installation_state is disabled", disabled_candidate["reason"])

    def test_result_validates_against_the_real_discovery_schema(self):
        self.add_skill("SK-1001", "reader", required=["filesystem.read"])

        result = self.discover(["filesystem.read", "visual.review", "verification"])

        errors = validate(result, support.schemas()["skill_discovery_result"])
        self.assertEqual(errors, [])

    def test_discovery_performs_no_writes(self):
        self.add_skill("SK-1001", "reader", required=["filesystem.read"])
        before = snapshot(self.sandbox)
        real_open = builtins.open
        real_path_open = Path.open

        def checked_open(file, mode="r", *args, **kwargs):
            if any(flag in mode for flag in ("w", "a", "x", "+")):
                raise AssertionError(f"write attempted through open: {file} ({mode})")
            return real_open(file, mode, *args, **kwargs)

        def checked_path_open(path, mode="r", *args, **kwargs):
            if any(flag in mode for flag in ("w", "a", "x", "+")):
                raise AssertionError(f"write attempted through Path.open: {path} ({mode})")
            return real_path_open(path, mode, *args, **kwargs)

        environment = {
            "HOME": str(self.home),
            "USERPROFILE": str(self.home),
            "XDG_CONFIG_HOME": str(self.home / ".config"),
            "APPDATA": str(self.home / "AppData"),
        }
        with mock.patch.dict(os.environ, environment):
            with mock.patch("builtins.open", new=checked_open), mock.patch.object(
                Path, "open", new=checked_path_open
            ), mock.patch(
                "tempfile.mkstemp", side_effect=AssertionError("temporary write attempted")
            ):
                self.discover(["filesystem.read"])

        self.assertEqual(snapshot(self.sandbox), before)


if __name__ == "__main__":
    unittest.main()
