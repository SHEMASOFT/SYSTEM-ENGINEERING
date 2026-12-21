"""Guardia hermetica de enlaces relativos Markdown (D3, documentation-maintenance).

Solo lectura: no hay red, no se validan URLs externas ni anchors dentro de pagina,
y ningun test escribe en el repositorio. El caso controlado prueba que la guardia
realmente falla cuando un enlace no resuelve, para que un PASS no sea vacio.
"""

from __future__ import annotations

import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import support  # noqa: E402

# Documentos vivos cuyos enlaces deben seguir resolviendo. Los historicos se
# incluyen: un enlace roto es un hallazgo a revisar, nunca una reescritura
# automatica del registro (D7).
DOC_GLOBS = ("README.md", "CONTRIBUTING.md", "DOCS/**/*.md")

LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
CODE_FENCE = re.compile(r"^```")
EXTERNAL_PREFIXES = ("http://", "https://", "mailto:", "data:", "tel:")


def repo_documents(root: Path) -> list[Path]:
    docs = []
    for pattern in DOC_GLOBS:
        docs.extend(root.glob(pattern))
    return sorted({path for path in docs if path.is_file()})


def find_broken_links(doc: Path, root: Path) -> list[str]:
    """Return 'archivo:linea -> destino' for every relative link that misses.

    Links are resolved relative to the document first, then against the
    repository root. Repository documents routinely write links from the repo
    root (``DOCS/adr/...``) even when the document lives in a subdirectory, so
    a single resolution base would report false positives.
    """
    findings = []
    relative_doc = doc.relative_to(root).as_posix()
    in_code = False
    for number, raw in enumerate(doc.read_text(encoding="utf-8").splitlines(), 1):
        if CODE_FENCE.match(raw.strip()):
            in_code = not in_code
            continue
        if in_code:
            continue
        for match in LINK.finditer(raw):
            target = match.group(1).strip().strip("<>")
            if not target or target.startswith(EXTERNAL_PREFIXES) or target.startswith("#"):
                continue
            path_part = target.split("#", 1)[0]
            if not path_part:
                continue
            candidates = [doc.parent / path_part, root / path_part]
            if not any(candidate.resolve().exists() for candidate in candidates):
                findings.append(f"{relative_doc}:{number} -> {target}")
    return findings


def scan(root: Path) -> list[str]:
    findings = []
    for doc in repo_documents(root):
        findings.extend(find_broken_links(doc, root))
    return findings


class DocumentationLinkTests(unittest.TestCase):
    def test_no_broken_relative_links_in_repository_docs(self):
        root = Path(support.REPO_ROOT)
        findings = scan(root)
        self.assertEqual(findings, [], "\n".join(findings))

    def test_controlled_broken_link_is_detected_with_file_and_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            doc = root / "DOCS" / "guide.md"
            doc.parent.mkdir(parents=True)
            doc.write_text(
                "# Guia\n\n[valido](guide.md)\n[roto](missing/file.md)\n",
                encoding="utf-8",
            )
            findings = scan(root)
            self.assertEqual(findings, ["DOCS/guide.md:4 -> missing/file.md"])

    def test_directory_links_must_exist(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            doc = root / "README.md"
            doc.write_text("[dir](docs/)\n", encoding="utf-8")
            self.assertEqual(scan(root), ["README.md:1 -> docs/"])
            (root / "docs").mkdir()
            self.assertEqual(scan(root), [])

    def test_external_and_anchor_links_are_out_of_scope(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            doc = root / "README.md"
            doc.write_text(
                "[web](https://example.com/x.md)\n"
                "[mail](mailto:a@b.c)\n"
                "[anchor](#seccion)\n"
                "[misma pagina con anchor](README.md#seccion)\n",
                encoding="utf-8",
            )
            self.assertEqual(scan(root), [])

    def test_code_fences_are_not_scanned(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            doc = root / "README.md"
            doc.write_text(
                "```\n[roto](missing/file.md)\n```\n\n[valido](README.md)\n",
                encoding="utf-8",
            )
            self.assertEqual(scan(root), [])


if __name__ == "__main__":
    unittest.main()
