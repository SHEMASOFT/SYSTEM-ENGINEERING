"""Tests for the read-only targeted test selection (``se.affected/1``)."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "SCRIPTS"))

from se_core.affected import AffectedError, select_affected  # noqa: E402


def git(cwd: Path, *args: str) -> str:
    completed = subprocess.run(
        ["git", *args],
        cwd=str(cwd),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if completed.returncode != 0:
        raise AssertionError(f"git {' '.join(args)} failed: {completed.stderr or completed.stdout}")
    return completed.stdout.strip()


@unittest.skipUnless(shutil.which("git"), "git is required for affected tests")
class AffectedTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="se-affected-")
        self.repo = Path(self.temp.name) / "repo"
        self.repo.mkdir(parents=True)
        files = {
            "SCRIPTS/se.py": "# entry\n",
            "SCRIPTS/se_core/alpha.py": "THING = 1\n",
            "SCRIPTS/se_core/beta.py": "OTHER = 2\n",
            "SCRIPTS/se_core/cli.py": "def build_parser():\n    pass\n",
            "TESTS/test_alpha.py": "from se_core.alpha import THING\n",
            "TESTS/test_beta.py": "from se_core.beta import OTHER\n",
            "TESTS/test_gamma.py": "from se_core.gamma import FUTURE\n",
            "TESTS/test_doc_links.py": "def test_links():\n    pass\n",
            "TESTS/test_guide.py": "GUIDE = 'DOCS/reference/guide.md'\n",
            "TESTS/support.py": "HELPER = True\n",
            "DOCS/reference/guide.md": "# Guide\n",
            "INTEGRATIONS/demo/scripts/tool.py": "X = 1\n",
            "INTEGRATIONS/demo/tests/test_demo.py": "def test_demo():\n    pass\n",
        }
        for relative, content in files.items():
            target = self.repo / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
        git(self.repo, "init", "--quiet", "-b", "main")
        git(self.repo, "config", "user.email", "ci@example.invalid")
        git(self.repo, "config", "user.name", "CI")
        git(self.repo, "add", ".")
        git(self.repo, "commit", "--quiet", "-m", "base")

    def tearDown(self) -> None:
        self.temp.cleanup()

    def write(self, relative: str, content: str) -> None:
        target = self.repo / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")

    def test_changed_module_selects_referencing_test(self) -> None:
        self.write("SCRIPTS/se_core/alpha.py", "THING = 2\n")
        plan = select_affected(self.repo, base="main")
        self.assertFalse(plan["full_suite_recommended"])
        self.assertEqual([item["id"] for item in plan["selected"]], ["TESTS.test_alpha"])
        self.assertEqual(plan["commands"], ["python -m unittest TESTS.test_alpha"])
        self.assertTrue(any("se_core.alpha" in reason for reason in plan["selected"][0]["reasons"]))

    def test_changed_test_file_selects_itself(self) -> None:
        self.write("TESTS/test_beta.py", "from se_core.beta import OTHER  # edited\n")
        plan = select_affected(self.repo, base="main")
        self.assertEqual([item["id"] for item in plan["selected"]], ["TESTS.test_beta"])

    def test_untracked_module_is_included(self) -> None:
        self.write("SCRIPTS/se_core/gamma.py", "FUTURE = 3\n")
        plan = select_affected(self.repo, base="main")
        self.assertIn("SCRIPTS/se_core/gamma.py", plan["changed"])
        self.assertEqual([item["id"] for item in plan["selected"]], ["TESTS.test_gamma"])

    def test_broad_core_file_and_shared_helper_recommend_full_suite(self) -> None:
        self.write("SCRIPTS/se_core/cli.py", "def build_parser():\n    return None\n")
        plan = select_affected(self.repo, base="main")
        self.assertTrue(plan["full_suite_recommended"])
        self.assertEqual(plan["commands"], ["python TESTS/run_tests.py"])
        self.assertEqual(plan["selected"], [])
        self.write("TESTS/support.py", "HELPER = False\n")
        plan = select_affected(self.repo, base="main")
        self.assertTrue(plan["full_suite_recommended"])
        self.assertEqual(len(plan["full_suite_reasons"]), 2)

    def test_doc_change_selects_doc_tests_and_coverage_note(self) -> None:
        self.write("DOCS/reference/guide.md", "# Guide\n\nUpdated.\n")
        plan = select_affected(self.repo, base="main")
        ids = {item["id"] for item in plan["selected"]}
        self.assertEqual(ids, {"TESTS.test_doc_links", "TESTS.test_guide"})
        self.assertTrue(any("coverage rebase" in note for note in plan["notes"]))

    def test_integration_change_selects_integration_suite(self) -> None:
        self.write("INTEGRATIONS/demo/scripts/tool.py", "X = 2\n")
        plan = select_affected(self.repo, base="main")
        self.assertEqual(
            [item["id"] for item in plan["selected"]],
            ["INTEGRATIONS/demo/tests/test_demo.py"],
        )
        self.assertEqual(
            plan["commands"],
            ['python -m unittest discover -s INTEGRATIONS/demo/tests -p "test_*.py"'],
        )

    def test_changed_integration_test_file_selects_itself(self) -> None:
        self.write("INTEGRATIONS/demo/tests/test_demo.py", "def test_demo():\n    assert True\n")
        plan = select_affected(self.repo, base="main")
        self.assertEqual(
            [item["id"] for item in plan["selected"]],
            ["INTEGRATIONS/demo/tests/test_demo.py"],
        )
        self.assertTrue(plan["commands"][0].startswith("python -m unittest discover -s INTEGRATIONS/demo/tests"))

    def test_no_changes_yields_empty_plan_with_guidance(self) -> None:
        plan = select_affected(self.repo, base="main")
        self.assertEqual(plan["changed"], [])
        self.assertEqual(plan["selected"], [])
        self.assertEqual(plan["commands"], [])
        self.assertTrue(any("before opening or updating a pull request" in note for note in plan["notes"]))

    def test_not_a_git_repository_is_operational(self) -> None:
        plain = Path(self.temp.name) / "plain"
        plain.mkdir()
        with self.assertRaises(AffectedError):
            select_affected(plain, base=None)

    def test_cli_json_text_and_invalid_base(self) -> None:
        self.write("SCRIPTS/se_core/alpha.py", "THING = 9\n")
        script = ROOT / "SCRIPTS" / "se.py"
        process = subprocess.run(
            [sys.executable, str(script), "affected", "--root", str(self.repo), "--base", "main", "--json"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        self.assertEqual(process.returncode, 0, process.stderr)
        plan = json.loads(process.stdout)
        self.assertEqual(plan["schema"], "se.affected/1")
        self.assertEqual([item["id"] for item in plan["selected"]], ["TESTS.test_alpha"])
        text = subprocess.run(
            [sys.executable, str(script), "affected", "--root", str(self.repo), "--base", "main"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        self.assertEqual(text.returncode, 0, text.stderr)
        self.assertIn("se.affected/1", text.stdout)
        self.assertIn("Commands:", text.stdout)
        failed = subprocess.run(
            [sys.executable, str(script), "affected", "--root", str(self.repo), "--base", "no-such-ref"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        self.assertEqual(failed.returncode, 3)
        self.assertIn("FAIL:", failed.stdout)


if __name__ == "__main__":
    unittest.main()
