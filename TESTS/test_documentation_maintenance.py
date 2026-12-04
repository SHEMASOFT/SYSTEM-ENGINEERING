"""Pruebas herméticas D1/D4/D7 para documentation-maintenance (CP-036).

No hay red ni motor de producción: el adapter se genera en temporales y las
comparaciones documentales de este test son el contrato verificable de la skill.
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import os
import re
import shlex
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import support  # noqa: E402

from se_core.cli import build_parser  # noqa: E402
from se_core.opencode.generator import generate  # noqa: E402

LIVING_DOCS = (
    "README.md",
    "DOCS/visualization/README.md",
    "DOCS/visualization/index.html",
    "DOCS/reference/deepseek-harness-install.es.md",
)
HISTORICAL_DOC = "DOCS/reference/roadmap-mejoras.es.md"
COUNT_LABELS = {
    "agents": r"(?:agent\s+roles|agents?|agentes?|roles|presets)",
    "commands": r"(?:commands?|comandos?)",
    "skills": r"(?:skills?|habilidades)",
}
COUNT_PATTERNS = {
    kind: (
        re.compile(rf"(?<![\d.])(?P<value>\d+)\s+(?:{labels})\b", re.IGNORECASE),
        re.compile(rf"\b(?:{labels})\b\s*(?::|=)\s*(?P<value>\d+)\b", re.IGNORECASE),
    )
    for kind, labels in COUNT_LABELS.items()
}


def _declared_counts(path: Path):
    """Yield (kind, value, line) without treating historical docs as living docs."""
    for line_number, raw_line in enumerate(
        path.read_text(encoding="utf-8").splitlines(), start=1
    ):
        line = re.sub(r"<[^>]+>", "", raw_line)
        for kind, patterns in COUNT_PATTERNS.items():
            for pattern in patterns:
                for match in pattern.finditer(line):
                    prefix = line[: match.start()]
                    if re.search(r"\b(?:otros|otras|other|remaining)\s+$", prefix, re.IGNORECASE):
                        continue  # "los otros 11 roles" no declara el total de agentes
                    yield kind, int(match.group("value")), line_number


def _count_drift(doc_root: Path, actual_counts: dict) -> list[str]:
    """Compare only the living allowlist; findings carry file:line and values."""
    findings = []
    for relative in LIVING_DOCS:
        path = doc_root / relative
        if not path.is_file():
            findings.append(f"{relative}:0: living document is missing")
            continue
        declarations = list(_declared_counts(path))
        seen = {kind for kind, _value, _line in declarations}
        for kind in COUNT_LABELS:
            if kind not in seen:
                findings.append(f"{relative}:0: no {kind} count declaration found")
        for kind, documented, line_number in declarations:
            expected = actual_counts[kind]
            if documented != expected:
                findings.append(
                    f"{relative}:{line_number}: {kind}: expected {expected}, got {documented}"
                )
    return findings


# Directorios que NO son fuente: estado de runtime y caches. Se excluyen porque un
# job de CI puede crearlos o refrescarlos durante la propia ejecucion, y el objetivo
# del test es detectar escrituras del chequeo en el arbol fuente, no actividad ajena.
# Ninguno contiene documentacion viva, skills, scripts ni tests.
RUNTIME_DIRS = {
    ".git",
    ".codegraph",
    ".se",
    ".local",
    "MEMORY",
    "__pycache__",
    ".pytest_cache",
    "node_modules",
    ".venv",
    "venv",
}

# Arboles fuente que el snapshot cubre expresamente: la documentacion viva del
# chequeo (LIVING_DOCS), SKILLS/, SCRIPTS/ y TESTS/, mas el resto del arbol fuente
# que el adapter lee (AGENTS/, COMMANDS/, CORE/, POLICIES/, SCHEMAS/, .opencode/...).
# Al recorrer el repo completo menos RUNTIME_DIRS no se excluye ninguna ruta fuente
# que el chequeo pudiera modificar por un defecto.


def _repo_snapshot(root: Path) -> dict[str, str]:
    """Hash the source tree, excluding only runtime/cache directories.

    The count check generates into a temporary output directory and reads the
    living docs, so nothing under the source tree may change. Hashing everything
    except RUNTIME_DIRS keeps that guarantee without depending on runtime state
    that a CI job can create or refresh while the suite runs.
    """
    snapshot = {}
    for directory, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(name for name in dirnames if name not in RUNTIME_DIRS)
        for filename in sorted(filenames):
            # Logs y temporales son salida, no fuente (mismo criterio que
            # IGNORED_ROOT_SUFFIXES en doctor): CI escribe tests.log con tee
            # mientras corre la suite, y ese crecimiento no es una escritura
            # del chequeo.
            if filename.endswith((".pyc", ".pyo", ".log", ".tmp")):
                continue
            path = Path(directory) / filename
            relative = path.relative_to(root).as_posix()
            snapshot[relative] = hashlib.sha256(path.read_bytes()).hexdigest()
    return snapshot


def _snapshot_differences(before: dict, after: dict, limit: int = 20) -> str:
    """Describe exactly which paths appeared, disappeared or changed."""
    added = sorted(set(after) - set(before))
    removed = sorted(set(before) - set(after))
    changed = sorted(k for k in before if k in after and before[k] != after[k])

    def render(label, paths):
        if not paths:
            return f"{label}: none"
        shown = "\n  ".join(paths[:limit])
        suffix = "" if len(paths) <= limit else f"\n  ... and {len(paths) - limit} more"
        return f"{label} ({len(paths)}):\n  {shown}{suffix}"

    return "\n".join(
        (
            render("added", added),
            render("removed", removed),
            render("modified", changed),
        )
    )


class DocumentationMaintenanceTests(unittest.TestCase):
    def _adapter_counts(self, output: Path) -> dict:
        result = generate(support.REPO_ROOT, output)
        self.assertEqual(result["status"], "PASS", result.get("errors"))
        return result["counts"]

    def test_living_docs_match_adapter_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            counts = self._adapter_counts(Path(tmp) / "adapter")
            findings = _count_drift(Path(support.REPO_ROOT), counts)
        self.assertEqual(findings, [], "\n".join(findings))

    def test_controlled_count_drift_is_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            docs = root / "docs"
            for relative in LIVING_DOCS:
                source = Path(support.REPO_ROOT) / relative
                target = docs / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, target)
                text = target.read_text(encoding="utf-8")
                # Caso controlado 8→7 del corpus previo; con SK-0009 el valor
                # vigente es 9, así que se sustituye cualquier valor declarado.
                text, replacements = re.subn(
                    r"(?i)(?<!\d)\d+(?=\s+skills\b)", "7", text
                )
                self.assertGreater(replacements, 0, relative)
                target.write_text(text, encoding="utf-8")
            counts = self._adapter_counts(root / "adapter")
            findings = _count_drift(docs, counts)

        joined = "\n".join(findings)
        self.assertIn(f"skills: expected {counts['skills']}, got 7", joined)
        self.assertTrue(findings, "the controlled drift must not pass")
        self.assertTrue(all(": skills:" in finding for finding in findings), joined)
        for relative in LIVING_DOCS:
            self.assertTrue(
                any(finding.startswith(f"{relative}:") for finding in findings),
                f"missing file:line finding for {relative}:\n{joined}",
            )

    def test_historical_documents_are_not_flagged(self):
        historical = Path(support.REPO_ROOT) / HISTORICAL_DOC
        self.assertIn("7 skills", historical.read_text(encoding="utf-8"))
        self.assertNotIn(HISTORICAL_DOC, LIVING_DOCS)
        with tempfile.TemporaryDirectory() as tmp:
            counts = self._adapter_counts(Path(tmp) / "adapter")
            findings = _count_drift(Path(support.REPO_ROOT), counts)
        self.assertEqual(findings, [], "\n".join(findings))
        self.assertFalse(any(HISTORICAL_DOC in finding for finding in findings))

    def test_documented_commands_exist(self):
        skill = (
            Path(support.REPO_ROOT)
            / "SKILLS"
            / "documentation-maintenance"
            / "SKILL.md"
        ).read_text(encoding="utf-8")
        invocations = re.findall(r"`(se(?:\s+[^`\n]+)?)`", skill)
        self.assertTrue(invocations, "the skill must cite executable se commands")
        for invocation in invocations:
            with self.subTest(invocation=invocation):
                tokens = shlex.split(invocation)
                self.assertEqual(tokens[0], "se")
                self.assertFalse(
                    any("<" in token or ">" in token for token in tokens),
                    f"use a concrete, checkable invocation: {invocation}",
                )
                arguments = tokens[1:]
                if "--help" not in arguments:
                    arguments.append("--help")
                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(
                    io.StringIO()
                ):
                    with self.assertRaises(SystemExit) as raised:
                        build_parser().parse_args(arguments)
                self.assertEqual(raised.exception.code, 0, invocation)

    def test_count_check_performs_no_writes(self):
        before = _repo_snapshot(Path(support.REPO_ROOT))
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "adapter"
            counts = self._adapter_counts(output)
            findings = _count_drift(Path(support.REPO_ROOT), counts)
            self.assertTrue((output / "adapter-manifest.json").is_file())
            after = _repo_snapshot(Path(support.REPO_ROOT))
        self.assertEqual(findings, [], "\n".join(findings))
        self.assertEqual(
            before,
            after,
            "source tree changed outside adapter output:\n"
            + _snapshot_differences(before, after),
        )


if __name__ == "__main__":
    unittest.main()
