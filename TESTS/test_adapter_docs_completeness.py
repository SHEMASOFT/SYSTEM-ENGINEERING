"""Completeness guard: every supported runtime target is documented in every surface.

The source of truth is ``global_adapters.SUPPORTED`` (the harnesses
``se adapter all --global`` covers). Adding a runtime target without its
per-runtime README, its row in ``DOCS/reference/adapters.md``, its link in
``INTEGRATIONS/README.md`` or its entry in the root ``README.md`` fails here
instead of surviving review.
"""

from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "SCRIPTS"))

from se_core import global_adapters  # noqa: E402
from se_core.adapter_ir import SUPPORTED_TARGETS  # noqa: E402

RUNTIME_ROW = re.compile(
    r"^\|\s*\*\*[^|]+\*\*\s*\|\s*`se adapter ([a-z0-9-]+)`",
    re.MULTILINE,
)


class AdapterDocsCompletenessTests(unittest.TestCase):
    def setUp(self) -> None:
        self.harnesses = tuple(global_adapters.SUPPORTED)
        self.adapters_doc = (ROOT / "DOCS" / "reference" / "adapters.md").read_text(
            encoding="utf-8"
        )
        self.integrations_index = (ROOT / "INTEGRATIONS" / "README.md").read_text(
            encoding="utf-8"
        )
        self.root_readme = (ROOT / "README.md").read_text(encoding="utf-8")

    def test_supported_harnesses_match_runtime_targets(self) -> None:
        self.assertEqual(set(self.harnesses), set(SUPPORTED_TARGETS))

    def test_every_harness_has_a_per_runtime_readme(self) -> None:
        missing = [
            harness
            for harness in self.harnesses
            if not (ROOT / "INTEGRATIONS" / harness / "README.md").is_file()
        ]
        self.assertEqual(missing, [])

    def test_reference_runtime_table_lists_every_harness(self) -> None:
        documented = set(RUNTIME_ROW.findall(self.adapters_doc))
        self.assertEqual(documented, set(self.harnesses))
        self.assertNotIn("six harnesses", self.adapters_doc)

    def test_reference_doc_links_every_per_runtime_readme(self) -> None:
        missing = [
            harness
            for harness in self.harnesses
            if f"INTEGRATIONS/{harness}/README.md" not in self.adapters_doc
        ]
        self.assertEqual(missing, [])

    def test_integrations_index_links_every_harness_readme(self) -> None:
        missing = [
            harness
            for harness in self.harnesses
            if f"({harness}/README.md)" not in self.integrations_index
        ]
        self.assertEqual(missing, [])

    def test_root_readme_names_every_harness(self) -> None:
        missing = [
            harness
            for harness in self.harnesses
            if f"`{harness}`" not in self.root_readme
        ]
        self.assertEqual(missing, [])


if __name__ == "__main__":
    unittest.main()
