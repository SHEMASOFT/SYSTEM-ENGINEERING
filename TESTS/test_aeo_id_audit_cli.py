"""Hermetic CLI tests for ``se audit ids`` (read-only support command).

All real-project tests only read ``DOCS/initiatives/AEO``; every write goes to a
``tempfile.TemporaryDirectory()``. No network, no subprocess to the network.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import support  # noqa: E402

sys.path.insert(0, str(support.REPO_ROOT / "SCRIPTS"))
import aeo_id_audit  # noqa: E402

SE_PY = support.REPO_ROOT / "SCRIPTS" / "se.py"
AEO_ROOT = support.REPO_ROOT / "DOCS" / "initiatives" / "AEO"
D1_REF = "ef5f4ae"


def run(args, *, cwd=None, encoding="utf-8", timeout=120):
    """Run ``se.py`` with the given args; return the CompletedProcess."""
    return subprocess.run(
        [sys.executable, str(SE_PY)] + args,
        cwd=cwd or support.REPO_ROOT,
        capture_output=True,
        text=True,
        encoding=encoding,
        timeout=timeout,
    )


class AuditCliRealCorpusTests(unittest.TestCase):
    def test_json_real_corpus_passes(self):
        result = run(["audit", "ids", "--project", str(AEO_ROOT), "--json"])
        self.assertEqual(result.returncode, 0, result.stderr)
        envelope = json.loads(result.stdout)
        self.assertEqual(envelope["report"], "se.report/1")
        self.assertEqual(envelope["operation"], "audit.ids")
        self.assertEqual(envelope["status"], "PASS")
        self.assertEqual(envelope["scope"], "audit")
        self.assertEqual(envelope["details"]["audit"]["summary"]["unresolved_ids"], 0)
        self.assertEqual(envelope["project"]["root"], str(AEO_ROOT))

    def test_text_real_corpus_contains_summary(self):
        result = run(["audit", "ids", "--project", str(AEO_ROOT)])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("AEO ID AUDIT", result.stdout)
        self.assertIn("files_scanned=", result.stdout)

    def test_metrics_match_motor_scan(self):
        result = run(["audit", "ids", "--project", str(AEO_ROOT), "--json"])
        self.assertEqual(result.returncode, 0, result.stderr)
        envelope = json.loads(result.stdout)
        motor = aeo_id_audit.scan(AEO_ROOT).summary
        cli_summary = envelope["details"]["audit"]["summary"]
        # Mismas métricas que el motor (no cifras congeladas).
        for key in (
            "files_scanned",
            "unique_ids",
            "total_textual_occurrences",
            "definition_occurrences",
            "reference_occurrences",
            "code_block_occurrences",
            "id_file_pairs",
            "unique_reference_pairs",
            "statuses",
        ):
            self.assertEqual(cli_summary[key], motor[key], key)

    def test_report_writes_tempdir_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = Path(tmp) / "id-audit.md"
            result = run(
                ["audit", "ids", "--project", str(AEO_ROOT), "--report", str(report)]
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(report.exists(), "report file was not created")
            content = report.read_text(encoding="utf-8")
            self.assertIn("# AEO — Inventario reproducible de identificadores", content)
            self.assertIn("## 9. Definiciones y referencias por ID", content)
            # El informe se escribió en el tempdir, no en el repo.
            self.assertEqual(str(report.parent), tmp)


class AuditCliRefTests(unittest.TestCase):
    def test_ref_ef5f4ae_matches_motor_d1_metrics(self):
        result = run(
            ["audit", "ids", "--project", str(AEO_ROOT), "--ref", D1_REF, "--json"]
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        envelope = json.loads(result.stdout)
        motor = aeo_id_audit.scan(AEO_ROOT, ref=D1_REF).summary
        cli_summary = envelope["details"]["audit"]["summary"]
        for key in (
            "files_scanned",
            "unique_ids",
            "total_textual_occurrences",
            "definition_occurrences",
            "reference_occurrences",
            "code_block_occurrences",
            "id_file_pairs",
            "unique_reference_pairs",
            "statuses",
        ):
            self.assertEqual(cli_summary[key], motor[key], key)

    def test_compare_ref_ef5f4ae_records_comparison(self):
        result = run(
            ["audit", "ids", "--project", str(AEO_ROOT), "--compare-ref", D1_REF, "--json"]
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        envelope = json.loads(result.stdout)
        self.assertEqual(envelope["details"]["audit"]["comparison"]["ref"], D1_REF)


class AuditCliUnresolvedTests(unittest.TestCase):
    def test_undefined_id_warns_without_flag_and_fails_with_flag(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            doc = root / "README.md"
            doc.write_text("# Doc\n\nVer AEO-REQ-9999 pendiente.\n", encoding="utf-8")

            # Sin bandera: exit 0, estado WARN.
            result = run(["audit", "ids", "--project", str(root), "--json"])
            self.assertEqual(result.returncode, 0, result.stderr)
            envelope = json.loads(result.stdout)
            self.assertEqual(envelope["status"], "WARN")
            self.assertEqual(envelope["details"]["audit"]["summary"]["unresolved_ids"], 1)

            # Con bandera: exit 1, estado FAIL.
            result = run(
                ["audit", "ids", "--project", str(root), "--fail-on-unresolved", "--json"]
            )
            self.assertEqual(result.returncode, 1, result.stderr + result.stdout)
            envelope = json.loads(result.stdout)
            self.assertEqual(envelope["status"], "FAIL")


class AuditCliErrorTests(unittest.TestCase):
    def test_missing_project_exits_2(self):
        result = run(["audit", "ids", "--project", str(support.REPO_ROOT / "no-such-dir")])
        self.assertEqual(result.returncode, 2, result.stderr + result.stdout)

    def test_report_to_nonexistent_dir_exits_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = Path(tmp) / "sub" / "id-audit.md"
            result = run(
                ["audit", "ids", "--project", str(AEO_ROOT), "--report", str(report)]
            )
            self.assertEqual(result.returncode, 2, result.stderr + result.stdout)


if __name__ == "__main__":
    unittest.main()
