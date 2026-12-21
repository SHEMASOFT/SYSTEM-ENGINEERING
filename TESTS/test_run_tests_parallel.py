"""Tests for the parallel sharding mode of ``TESTS/run_tests.py``."""

from __future__ import annotations

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "TESTS"))

import run_tests  # noqa: E402


class RunTestsParallelTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="se-run-tests-")
        self.root = Path(self.temp.name)
        (self.root / "TESTS").mkdir()
        (self.root / "SCRIPTS").mkdir()

    def tearDown(self) -> None:
        self.temp.cleanup()

    def write(self, relative: str, content: str) -> None:
        target = self.root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")

    def test_plan_shards_assigns_every_unit_once_and_balances(self) -> None:
        units = [
            {"kind": "core", "module": f"TESTS.test_{name}", "weight": weight}
            for name, weight in (("a", 10), ("b", 5), ("c", 4), ("d", 3), ("e", 2), ("f", 1))
        ]
        shards = run_tests.plan_shards(units, 2)
        self.assertEqual(len(shards), 2)
        assigned = [unit["module"] for shard in shards for unit in shard]
        self.assertEqual(sorted(assigned), sorted(unit["module"] for unit in units))
        weights = [sum(unit["weight"] for unit in shard) for shard in shards]
        self.assertLessEqual(abs(weights[0] - weights[1]), 10)
        self.assertEqual(run_tests.plan_shards(units, 2), shards)

    def test_plan_shards_drops_empty_buckets(self) -> None:
        units = [
            {"kind": "core", "module": "TESTS.test_a", "weight": 1},
            {"kind": "core", "module": "TESTS.test_b", "weight": 1},
        ]
        shards = run_tests.plan_shards(units, 4)
        self.assertEqual(len(shards), 2)

    def test_discover_units_includes_core_and_integration(self) -> None:
        self.write("TESTS/test_a.py", "import unittest\n")
        self.write("INTEGRATIONS/demo/tests/test_demo.py", "import unittest\n")
        units = run_tests.discover_units(self.root)
        self.assertEqual(
            [(unit["kind"], unit.get("module") or unit.get("start_dir")) for unit in units],
            [
                ("core", "TESTS.test_a"),
                ("integration", "INTEGRATIONS/demo/tests"),
            ],
        )

    def test_split_serial_keeps_repo_mutating_module_out_of_parallel_shards(self) -> None:
        units = [
            {"kind": "core", "module": "TESTS.test_a", "weight": 1},
            {"kind": "core", "module": "TESTS.test_skill_catalog", "weight": 1},
            {"kind": "integration", "start_dir": "INTEGRATIONS/demo/tests", "weight": 1},
        ]
        serial, parallel = run_tests.split_serial(units)
        self.assertEqual([unit["module"] for unit in serial], ["TESTS.test_skill_catalog"])
        self.assertEqual(len(parallel), 2)

    def test_run_parallel_runs_serial_module_in_its_own_shard(self) -> None:
        self.write(
            "TESTS/test_a.py",
            "import unittest\n\nclass T(unittest.TestCase):\n"
            "    def test_a(self):\n        self.assertTrue(True)\n",
        )
        self.write(
            "TESTS/test_skill_catalog.py",
            "import unittest\n\nclass T(unittest.TestCase):\n"
            "    def test_serial(self):\n        self.assertTrue(True)\n",
        )
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = run_tests.run_parallel(self.root, 2)
        output = buffer.getvalue()
        self.assertEqual(code, 0)
        self.assertIn("TOTAL: 2 tests", output)
        self.assertIn("2 shard(s)", output)

    def test_run_parallel_runs_shards_and_counts_tests(self) -> None:
        self.write(
            "TESTS/test_one.py",
            "import unittest\n\nclass T(unittest.TestCase):\n"
            "    def test_one(self):\n        self.assertTrue(True)\n",
        )
        self.write(
            "TESTS/test_two.py",
            "import unittest\n\nclass T(unittest.TestCase):\n"
            "    def test_two(self):\n        self.assertTrue(True)\n",
        )
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = run_tests.run_parallel(self.root, 2)
        output = buffer.getvalue()
        self.assertEqual(code, 0)
        self.assertIn("TOTAL: 2 tests", output)
        self.assertIn("2 shard(s)", output)

    def test_run_parallel_reports_failure(self) -> None:
        self.write(
            "TESTS/test_ok.py",
            "import unittest\n\nclass T(unittest.TestCase):\n"
            "    def test_ok(self):\n        self.assertTrue(True)\n",
        )
        self.write(
            "TESTS/test_bad.py",
            "import unittest\n\nclass T(unittest.TestCase):\n"
            "    def test_bad(self):\n        self.assertTrue(False)\n",
        )
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = run_tests.run_parallel(self.root, 2)
        output = buffer.getvalue()
        self.assertEqual(code, 1)
        self.assertIn("TOTAL: 2 tests", output)
        self.assertIn("FAILED", output)


if __name__ == "__main__":
    unittest.main()
