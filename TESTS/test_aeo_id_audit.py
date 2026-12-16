"""Bateria hermética del auditor de identificadores AEO (``SCRIPTS/aeo_id_audit.py``).

Todos los casos sintéticos viven en ``tempfile.TemporaryDirectory()``; ningún test
escribe en el repositorio ni accede a la red. Los casos de corpus real solo leen
``DOCS/initiatives/AEO`` y, para la referencia fija D1 ``ef5f4ae``, el historial
local de git.

Nota deliberada: las pruebas de HEAD no fijan ``927`` ni ``360`` porque las
correcciones documentales pueden mover esos conteos. Solo se exigen invariantes
estables (heurística y ocurrencias mínimas).
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
REPO_ROOT = TESTS_DIR.parent
SCRIPTS_DIR = REPO_ROOT / "SCRIPTS"
sys.path.insert(0, str(TESTS_DIR))
sys.path.insert(0, str(SCRIPTS_DIR))

import aeo_id_audit  # noqa: E402
import support  # noqa: E402

AEO_ROOT = support.REPO_ROOT / "DOCS" / "initiatives" / "AEO"
D1_REF = "ef5f4ae"


def write_doc(root: Path, relpath: str, text: str) -> Path:
    """Create a Markdown document inside a temporary corpus root."""
    path = root / relpath
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


class CanonicalIdTests(unittest.TestCase):
    def test_navigation_prefix_is_stripped(self):
        self.assertEqual(aeo_id_audit.canonical_id("AEO-REQ-0001"), "REQ-0001")
        self.assertEqual(aeo_id_audit.canonical_id("REQ-0001"), "REQ-0001")
        self.assertEqual(aeo_id_audit.canonical_id("`AEO-EVD-0005`"), "EVD-0005")

    def test_dec_alias_maps_to_adr_1001(self):
        self.assertEqual(aeo_id_audit.canonical_id("AEO-DEC-0001"), "ADR-1001")
        self.assertEqual(aeo_id_audit.canonical_id("DEC-0001"), "ADR-1001")

    def test_backlog_short_id_is_preserved(self):
        self.assertEqual(aeo_id_audit.canonical_id("P0-T10"), "P0-T10")

    def test_phase_segment_is_preserved(self):
        self.assertEqual(aeo_id_audit.canonical_id("AEO-RSK-D1-0001"), "RSK-D1-0001")
        self.assertEqual(aeo_id_audit.canonical_id("AEO-SES-D2-0001"), "SES-D2-0001")


class SyntheticCorpusTests(unittest.TestCase):
    def test_requirements_heading_and_field_are_defined(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_doc(
                root,
                "REQUIREMENTS.md",
                "# Requisitos\n\n"
                "## AEO-REQ-0001 — Uno\n\n"
                "| Campo | Valor |\n"
                "|---|---|\n"
                "| ID canonico | `REQ-0002` |\n"
                "| Titulo | Dos |\n",
            )
            audit = aeo_id_audit.scan(root)

            req1 = audit.records["REQ-0001"]
            self.assertEqual(req1.status, "DEFINED")
            self.assertEqual(
                [site.kind for site in req1.canonical_definitions], ["heading"]
            )

            req2 = audit.records["REQ-0002"]
            self.assertEqual(req2.status, "DEFINED")
            self.assertEqual(
                [site.kind for site in req2.canonical_definitions], ["field"]
            )

    def test_tasks_table_is_index_definition_not_canonical(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_doc(
                root,
                "REGISTERS/TASKS.md",
                "# Tareas\n\n"
                "| ID | Alias | Estado |\n"
                "|---|---|---|\n"
                "| `AEO-TASK-0001` | `AEO-TASK-0001` | PENDING |\n",
            )
            audit = aeo_id_audit.scan(root)

            record = audit.records["TASK-0001"]
            self.assertEqual(record.status, "INDEX_ONLY")
            self.assertEqual(record.canonical_definitions, [])
            self.assertEqual(len(record.index_definitions), 1)
            site = record.index_definitions[0]
            self.assertEqual(site.kind, "index")
            self.assertFalse(site.canonical)

    def test_gaps_table_is_canonical_definition(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_doc(
                root,
                "ARCHITECTURE/GAPS.md",
                "# Huecos\n\n"
                "| ID | Descripcion |\n"
                "|---|---|\n"
                "| `AEO-GAP-0001` | Hueco de prueba |\n",
            )
            audit = aeo_id_audit.scan(root)

            record = audit.records["GAP-0001"]
            self.assertEqual(record.status, "DEFINED")
            self.assertEqual(len(record.canonical_definitions), 1)
            site = record.canonical_definitions[0]
            self.assertEqual(site.kind, "table")
            self.assertTrue(site.canonical)

    def test_external_id_is_classified_external(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_doc(root, "README.md", "# Doc\n\nVer ADR-0033 para contexto.\n")
            audit = aeo_id_audit.scan(root)

            record = audit.records["ADR-0033"]
            self.assertEqual(record.status, "EXTERNAL")
            self.assertEqual(record.definitions, [])
            self.assertEqual(record.reference_occurrences, 1)

    def test_unknown_reference_is_unresolved(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_doc(root, "README.md", "# Doc\n\nVer REQ-9999 pendiente.\n")
            audit = aeo_id_audit.scan(root)

            record = audit.records["REQ-9999"]
            self.assertEqual(record.status, "UNRESOLVED")
            self.assertEqual(audit.unresolved, ["REQ-9999"])

    def test_phased_risk_id_is_distinct_from_risk_0001(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_doc(root, "RISKS.md", "# Riesgos\n\nRiesgo AEO-RSK-D1-0001 heredado.\n")
            audit = aeo_id_audit.scan(root)

            self.assertIn("RSK-D1-0001", audit.records)
            self.assertNotIn("RSK-0001", audit.records)
            record = audit.records["RSK-D1-0001"]
            self.assertEqual(record.family, "RSK")
            self.assertEqual(record.status, "UNRESOLVED")


class RenderingTests(unittest.TestCase):
    def test_source_links_are_flattened_and_pipes_escaped(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_doc(
                root,
                "README.md",
                "# Documento\n\nREQ-0001 [vínculo](x.md) | visible\n",
            )
            report = aeo_id_audit.render_markdown(aeo_id_audit.scan(root))

            self.assertNotRegex(report, r"\[[^\]\n]+\]\([^)\n]+\)")
            self.assertEqual(report.count("vínculo (x.md)"), 2)
            self.assertEqual(report.count(r"\| visible"), 2)

    def test_report_distinguishes_live_corpus_from_d2_original_commit(self):
        audit = aeo_id_audit.Audit(
            root=Path("."),
            files=[],
            records={},
            encoding_issues={},
            ref="WORKTREE",
            legacy={},
            comparison={
                "ref": "ef5f4ae",
                "legacy": {},
                "summary": {},
            },
        )
        report = aeo_id_audit.render_markdown(audit)

        self.assertIn("commit D2 original", report)
        self.assertIn("6c9a87b", report)
        self.assertIn("--ref 6c9a87b", report)
        self.assertIn("Corpus vigente (`WORKTREE`)", report)
        self.assertIn("Comparación (`ef5f4ae`)", report)


class RealCorpusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.audit = aeo_id_audit.scan(AEO_ROOT)
        cls.summary = cls.audit.summary

    def test_corpus_has_no_unresolved_or_ambiguous_ids_and_four_external(self):
        self.assertEqual(self.summary["unresolved_ids"], 0)
        self.assertEqual(self.summary["ambiguous_ids"], 0)
        self.assertEqual(self.summary["external_ids"], 4)
        self.assertEqual(self.audit.unresolved, [])
        self.assertEqual(self.audit.ambiguous, [])

    def test_evd_0005_has_two_index_rows_and_one_canonical_definition(self):
        record = self.audit.records["EVD-0005"]
        self.assertEqual(record.status, "DEFINED")
        self.assertEqual(len(record.index_definitions), 2)
        self.assertEqual(len(record.canonical_definitions), 1)
        self.assertEqual(
            [site.kind for site in record.canonical_definitions], ["heading"]
        )

    def test_req_0010_is_defined_by_field(self):
        record = self.audit.records["REQ-0010"]
        self.assertEqual(record.status, "DEFINED")
        self.assertTrue(
            any(site.kind == "field" for site in record.canonical_definitions)
        )

    def test_adr_1001_is_defined_with_heading_and_field(self):
        record = self.audit.records["ADR-1001"]
        self.assertEqual(record.status, "DEFINED")
        self.assertNotEqual(record.status, "AMBIGUOUS")
        kinds = {site.kind for site in record.canonical_definitions}
        self.assertIn("heading", kinds)
        self.assertIn("field", kinds)

    def test_ses_d2_0001_exists_and_is_distinct_from_ses_0001(self):
        self.assertIn("SES-D2-0001", self.audit.records)
        self.assertIn("SES-0001", self.audit.records)
        self.assertNotEqual("SES-D2-0001", "SES-0001")
        self.assertEqual(self.audit.records["SES-D2-0001"].family, "SES")
        self.assertEqual(self.audit.records["SES-0001"].family, "SES")


class LegacyMetricsTests(unittest.TestCase):
    def test_d1_reference_metrics_are_exact(self):
        audit = aeo_id_audit.scan(AEO_ROOT, ref=D1_REF)
        legacy = audit.legacy

        self.assertEqual(legacy["files_scanned"], 53)
        self.assertEqual(legacy["textual_occurrences"], 919)
        self.assertEqual(legacy["unique_ids"], 63)
        self.assertEqual(legacy["id_file_pairs"], 355)
        self.assertEqual(legacy["heuristic_false_positives"], 17)
        self.assertEqual(legacy["heading_only_definitions"], 0)

    def test_head_metrics_keep_stable_invariants(self):
        audit = aeo_id_audit.scan(AEO_ROOT)
        legacy = audit.legacy

        self.assertGreaterEqual(legacy["heuristic_false_positives"], 17)
        self.assertEqual(legacy["heading_only_definitions"], 0)
        self.assertGreaterEqual(legacy["textual_occurrences"], 919)


class CliTests(unittest.TestCase):
    def test_fail_on_unresolved_returns_zero_for_real_corpus(self):
        result = subprocess.run(
            [
                sys.executable,
                "-X",
                "utf8",
                "SCRIPTS/aeo_id_audit.py",
                "--root",
                "DOCS/initiatives/AEO",
                "--fail-on-unresolved",
            ],
            cwd=support.REPO_ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=120,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("AEO ID AUDIT", result.stdout)


class ExcludedFileTests(unittest.TestCase):
    def test_generated_audit_report_is_excluded_from_scan(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_doc(root, "README.md", "# Doc\n\nVer REQ-0009.\n")
            baseline = aeo_id_audit.scan(root)

            rows = "\n".join(
                f"| `REQ-{number:04d}` | relleno |" for number in range(800, 850)
            )
            write_doc(
                root,
                "REGISTERS/ID-AUDIT.md",
                "# Informe generado\n\n| ID | Tipo |\n|---|---|\n" + rows + "\n",
            )
            audit = aeo_id_audit.scan(root)

            self.assertNotIn("REGISTERS/ID-AUDIT.md", audit.files)
            self.assertNotIn("REQ-0800", audit.records)
            self.assertEqual(audit.files, baseline.files)
            self.assertEqual(audit.summary, baseline.summary)


class EncodingTests(unittest.TestCase):
    def test_mojibake_is_normalized_and_counted(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_doc(
                root,
                "README.md",
                "## AEO-REQ-0001 \u00e2\u20ac\u201d T\u00edtulo\n\nTexto.\n",
            )
            audit = aeo_id_audit.scan(root)

            record = audit.records["REQ-0001"]
            self.assertEqual(record.status, "DEFINED")
            heading = record.canonical_definitions[0]
            self.assertEqual(heading.kind, "heading")
            self.assertIn("\u2014", heading.text)
            self.assertNotIn("\u00e2\u20ac", heading.text)
            self.assertEqual(audit.encoding_issues, {"README.md": 1})
            self.assertEqual(audit.summary["encoding_issues"], {"README.md": 1})


if __name__ == "__main__":
    unittest.main()
