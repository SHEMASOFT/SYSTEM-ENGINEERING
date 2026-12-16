"""P0-06 regressions: agent writes stay inside the project workspace."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import support  # noqa: E402

from se_core.agents.runner import AgentRunner  # noqa: E402


class WriteSandboxTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.project = support.make_project(self.root / "proj")

    def tearDown(self):
        self._tmp.cleanup()

    def _runner(self, agent_name="analyst"):
        return AgentRunner(
            agent_name=agent_name,
            project_dir=self.project,
            root=support.REPO_ROOT,
        )

    def test_write_outside_project_is_rejected_even_inside_repo_root(self):
        probe = support.REPO_ROOT / "TESTS" / "_phase0_write_probe.txt"
        probe.unlink(missing_ok=True)
        try:
            result = self._runner()._tool_write(
                {"path": str(probe), "content": "should not land"}
            )
            self.assertEqual(result["status"], "ERROR", result)
            self.assertIn("sandbox", result["error"].lower())
            self.assertFalse(probe.exists())
        finally:
            probe.unlink(missing_ok=True)

    def test_write_docs_agent_can_write_markdown_inside_project(self):
        result = self._runner("analyst")._tool_write(
            {"path": "notes/phase0.md", "content": "# note\n"}
        )
        self.assertEqual(result["status"], "COMPLETED", result)
        self.assertTrue((self.project / "notes" / "phase0.md").exists())

    def test_write_docs_does_not_authorize_code_implementation(self):
        result = self._runner("analyst")._tool_write(
            {"path": "src/app.py", "content": "print('nope')\n"}
        )
        self.assertEqual(result["status"], "ERROR", result)
        self.assertIn("IMPLEMENT", result["error"])
        self.assertFalse((self.project / "src" / "app.py").exists())

    def test_implementer_can_write_code_inside_project(self):
        result = self._runner("implementer")._tool_write(
            {"path": "src/app.py", "content": "print('ok')\n"}
        )
        self.assertEqual(result["status"], "COMPLETED", result)
        self.assertTrue((self.project / "src" / "app.py").exists())


if __name__ == "__main__":
    unittest.main()
