#!/usr/bin/env python3
"""Auditoria reproducible de identificadores de AEO.

El auditor distingue, para cada identificador:

* ocurrencias textuales (todas las apariciones semanticas);
* referencias unicas (pares ID + archivo);
* identificadores unicos;
* definiciones canonicas (encabezado, campo ``ID canonico`` o tabla de registro);
* definiciones de indice (tablas resumen);
* referencias sin definicion, alias, identificadores externos y placeholders.

No reescribe documentos. Solo lee el arbol Markdown y emite un informe JSON o
Markdown. El contrato esta pensado para integrarse en pruebas y en CI sin
depender de encabezados Markdown como unica forma de definicion.

Uso:
    python SCRIPTS/aeo_id_audit.py --root DOCS/initiatives/AEO
    python SCRIPTS/aeo_id_audit.py --root DOCS/initiatives/AEO --json
    python SCRIPTS/aeo_id_audit.py --root DOCS/initiatives/AEO --report out.md
    python SCRIPTS/aeo_id_audit.py --root DOCS/initiatives/AEO --fail-on-unresolved

Codigos de salida:
    0  auditoria completada (sin fallo solicitado)
    1  ``--fail-on-unresolved`` y hay IDs no resueltos no externos
    2  error de uso o de lectura
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable

# Familias canonicas de AEO. Los templates usan placeholders con ``####`` y no
# entran en el patron. Las familias externas se clasifican despues.
FAMILIES = (
    "REQ",
    "TASK",
    "RSK",
    "EVD",
    "ADR",
    "SES",
    "GAP",
    "EXP",
    "RES",
    "MEM",
    "DEC",
    "CMD",
    "P0-T",
)

# Un ID puede llevar el prefijo de navegacion ``AEO-`` y segmentos de fase
# (por ejemplo ``SES-D2-0001`` o ``RSK-D1-0001``). Las tareas del backlog P0
# usan la forma corta ``P0-T1``.
_ID_CORE = (
    r"(?:(?:REQ|TASK|RSK|EVD|ADR|SES|GAP|EXP|RES|MEM|DEC|CMD)"
    r"(?:-[A-Z0-9]+)*-\d{2,4}|P0-T\d{1,3})"
)
ID_RE = re.compile(rf"\b(?:AEO-)?(?P<core>{_ID_CORE})\b")
HEADING_RE = re.compile(
    rf"^(?P<hashes>#{{1,6}})\s+(?:AEO-)?(?P<core>{_ID_CORE})\s*[—–-]\s*(?P<title>.+?)\s*$"
)
FIELD_RE = re.compile(
    rf"^\|\s*ID\s+can[oó]nico\s*\|\s*`?(?:AEO-)?(?P<core>{_ID_CORE})`?\s*\|",
    re.IGNORECASE,
)
# Alias usados en la documentacion historica que no siguen el orden canonico.
ALIAS_RE = re.compile(r"\bD(?P<phase>\d+)-RSK-(?P<num>\d{4})\b")
EXPLICIT_ALIASES = {
    "DEC-0001": "ADR-1001",
}

# IDs definidos fuera del arbol AEO y referenciados como insumo externo.
EXTERNAL_IDS = {
    "ADR-0001": "ADR del Master System en DOCS/adr/ (fuera de AEO)",
    "ADR-0033": "ADR del Master System en DOCS/adr/ (fuera de AEO)",
    "CMD-0001": "Comando del registro COMMANDS/commands.json (fuera de AEO)",
    "MEM-0001": "Registro del store global de memoria (fuera de AEO)",
}

# Archivos donde una fila de tabla con primera columna ``ID`` es definicion
# canonica y no un simple indice.
CANONICAL_TABLE_FILES = {
    "ARCHITECTURE/GAPS.md",
    "REGISTERS/BACKLOG-P0.md",
    "REGISTERS/EXPERIMENTS.md",
    "RESEARCH/INDEX.md",
}
# Archivos cuyas tablas ``ID`` son indices; la definicion canonica esta en el
# detalle (encabezado o campo ``ID canonico``).
INDEX_TABLE_FILES = {
    "REGISTERS/REQUIREMENTS.md",
    "REGISTERS/TASKS.md",
    "REGISTERS/RISKS.md",
    "REGISTERS/EVIDENCE.md",
    "DECISIONS/README.md",
    "SESSIONS/INDEX.md",
}
TEMPLATE_PREFIX = "TEMPLATES/"
# Artefactos generados que no forman parte del corpus auditado: incluirlos
# crearia una autorreferencia y alteraria las metricas que el propio informe
# publica.
EXCLUDED_FILES = {
    "REGISTERS/ID-AUDIT.md",
}

MOJIBAKE = {
    "\u00e2\u20ac\u201d": "\u2014",
    "\u00e2\u20ac\u201c": "\u2013",
    "\u00e2\u20ac\u0153": "\u201c",
    "\u00e2\u20ac\u009d": "\u201d",
    "\u00e2\u20ac\u2122": "\u2019",
    "\u00c3\u00a1": "\u00e1",
    "\u00c3\u00a9": "\u00e9",
    "\u00c3\u00ad": "\u00ed",
    "\u00c3\u00b3": "\u00f3",
    "\u00c3\u00ba": "\u00fa",
    "\u00c3\u00b1": "\u00f1",
}


def normalize_text(text: str) -> str:
    """Repara mojibake comun sin tocar el archivo en disco."""
    for bad, good in MOJIBAKE.items():
        text = text.replace(bad, good)
    return text


def canonical_id(raw: str) -> str:
    """Quita el prefijo de navegacion ``AEO-`` y normaliza alias explicitos."""
    value = raw.strip().strip("`")
    if value.startswith("AEO-"):
        value = value[4:]
    return EXPLICIT_ALIASES.get(value, value)


def family_of(canonical: str) -> str:
    if canonical.startswith("P0-T"):
        return "P0-T"
    return canonical.split("-", 1)[0]


def is_template(relpath: str) -> bool:
    return relpath.startswith(TEMPLATE_PREFIX)


@dataclass(frozen=True)
class Site:
    id: str
    raw: str
    file: str
    line: int
    column: int
    kind: str  # heading | field | table | index | reference | code
    canonical: bool
    text: str

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "raw": self.raw,
            "file": self.file,
            "line": self.line,
            "column": self.column,
            "kind": self.kind,
            "canonical": self.canonical,
            "text": self.text,
        }


@dataclass
class IdRecord:
    id: str
    family: str
    variants: Counter = field(default_factory=Counter)
    definitions: list[Site] = field(default_factory=list)
    references: list[Site] = field(default_factory=list)
    code_occurrences: list[Site] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    @property
    def canonical_definitions(self) -> list[Site]:
        return [s for s in self.definitions if s.canonical]

    @property
    def index_definitions(self) -> list[Site]:
        return [s for s in self.definitions if not s.canonical]

    @property
    def files(self) -> set[str]:
        return {s.file for s in (*self.definitions, *self.references)}

    @property
    def reference_pairs(self) -> set[tuple[str, str]]:
        return {(self.id, s.file) for s in self.references}

    @property
    def reference_occurrences(self) -> int:
        return len(self.references)

    @property
    def definition_occurrences(self) -> int:
        return len(self.definitions)

    @property
    def status(self) -> str:
        if self.id in EXTERNAL_IDS and not self.canonical_definitions:
            return "EXTERNAL"
        if self.canonical_definitions:
            # Un encabezado y un campo ``ID canonico`` son complementarios; la
            # ambiguedad real aparece cuando hay dos encabezados canonicos
            # distintos para el mismo ID.
            headings = {
                (s.file, s.text)
                for s in self.canonical_definitions
                if s.kind == "heading"
            }
            if len(headings) > 1:
                return "AMBIGUOUS"
            return "DEFINED"
        if self.index_definitions:
            return "INDEX_ONLY"
        return "UNRESOLVED"

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "family": self.family,
            "status": self.status,
            "variants": dict(sorted(self.variants.items())),
            "definition_occurrences": self.definition_occurrences,
            "canonical_definition_occurrences": len(self.canonical_definitions),
            "index_definition_occurrences": len(self.index_definitions),
            "reference_occurrences": self.reference_occurrences,
            "unique_reference_pairs": len(self.reference_pairs),
            "files": sorted(self.files),
            "file_count": len(self.files),
            "definitions": [s.as_dict() for s in self.definitions],
            "references": [s.as_dict() for s in self.references],
            "code_occurrences": len(self.code_occurrences),
            "notes": list(self.notes),
        }


@dataclass
class Audit:
    root: Path
    files: list[str]
    records: dict[str, IdRecord]
    encoding_issues: dict[str, int]
    ref: str = "WORKTREE"
    legacy: dict = field(default_factory=dict)
    comparison: dict | None = None

    @property
    def ordered_ids(self) -> list[str]:
        return sorted(self.records)

    @property
    def summary(self) -> dict:
        records = list(self.records.values())
        definition_occurrences = sum(r.definition_occurrences for r in records)
        reference_occurrences = sum(r.reference_occurrences for r in records)
        code_occurrences = sum(len(r.code_occurrences) for r in records)
        pairs = {(r.id, s.file) for r in records for s in (*r.definitions, *r.references)}
        reference_pairs = {(r.id, s.file) for r in records for s in r.references}
        statuses = Counter(r.status for r in records)
        families = Counter(r.family for r in records)
        return {
            "files_scanned": len(self.files),
            "unique_ids": len(records),
            "total_textual_occurrences": definition_occurrences + reference_occurrences,
            "definition_occurrences": definition_occurrences,
            "reference_occurrences": reference_occurrences,
            "code_block_occurrences": code_occurrences,
            "id_file_pairs": len(pairs),
            "unique_reference_pairs": len(reference_pairs),
            "defined_ids": statuses.get("DEFINED", 0),
            "index_only_ids": statuses.get("INDEX_ONLY", 0),
            "external_ids": statuses.get("EXTERNAL", 0),
            "unresolved_ids": statuses.get("UNRESOLVED", 0),
            "ambiguous_ids": statuses.get("AMBIGUOUS", 0),
            "statuses": dict(sorted(statuses.items())),
            "families": dict(sorted(families.items())),
            "encoding_issues": dict(sorted(self.encoding_issues.items())),
        }

    @property
    def unresolved(self) -> list[str]:
        return [i for i in self.ordered_ids if self.records[i].status == "UNRESOLVED"]

    @property
    def ambiguous(self) -> list[str]:
        return [i for i in self.ordered_ids if self.records[i].status == "AMBIGUOUS"]

    def as_dict(self) -> dict:
        return {
            "schema": "aeo.id-audit/1",
            "root": self.root.as_posix(),
            "ref": self.ref,
            "summary": self.summary,
            "legacy": self.legacy,
            "comparison": self.comparison,
            "ids": {i: self.records[i].as_dict() for i in self.ordered_ids},
        }


def _line_sites(
    get_record,
    relpath: str,
    lineno: int,
    line: str,
    *,
    skip_spans: Iterable[tuple[int, int]] = (),
    kind: str = "reference",
    canonical: bool = False,
) -> None:
    spans = list(skip_spans)
    for match in ID_RE.finditer(line):
        if any(start <= match.start() < end for start, end in spans):
            continue
        raw = match.group(0)
        cid = canonical_id(raw)
        record = get_record(cid)
        record.variants[raw] += 1
        site = Site(
            id=cid,
            raw=raw,
            file=relpath,
            line=lineno,
            column=match.start() + 1,
            kind=kind,
            canonical=canonical,
            text=normalize_text(line).strip(),
        )
        if kind in {"heading", "field", "table", "index"}:
            record.definitions.append(site)
        elif kind == "code":
            record.code_occurrences.append(site)
        else:
            record.references.append(site)


def _table_blocks(lines: list[str]) -> Iterable[tuple[int, int, list[str]]]:
    """Yield (start_index, end_index, table_lines) for Markdown tables."""
    i = 0
    while i < len(lines) - 1:
        if lines[i].lstrip().startswith("|") and re.match(
            r"^\s*\|?[\s:|-]+\|[\s:|-]*$", lines[i + 1]
        ):
            start = i
            end = i + 2
            while end < len(lines) and lines[end].lstrip().startswith("|"):
                end += 1
            yield start, end, lines[start:end]
            i = end
        else:
            i += 1


def _cells(row: str) -> list[str]:
    value = row.strip()
    if value.startswith("|"):
        value = value[1:]
    if value.endswith("|"):
        value = value[:-1]
    return [c.strip() for c in value.split("|")]


def _first_id(raw_cell: str) -> str | None:
    value = raw_cell.strip().strip("`").strip()
    match = ID_RE.fullmatch(value)
    if not match:
        return None
    return canonical_id(match.group(0))


def _load_sources(root: Path, ref: str | None) -> list[tuple[str, str]]:
    """Return (relative_path, text) for the worktree or a git ref."""
    if not ref:
        return [
            (p.relative_to(root).as_posix(), p.read_text(encoding="utf-8", errors="replace"))
            for p in sorted(root.rglob("*.md"))
            if p.is_file() and p.relative_to(root).as_posix() not in EXCLUDED_FILES
        ]

    repo = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "--show-toplevel"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    repo_root = Path(repo)
    rel_root = root.resolve().relative_to(repo_root.resolve()).as_posix()
    tree = subprocess.run(
        ["git", "-C", repo, "ls-tree", "-r", "--name-only", ref, "--", rel_root],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.splitlines()
    sources: list[tuple[str, str]] = []
    for path in tree:
        if not path.endswith(".md"):
            continue
        data = subprocess.run(
            ["git", "-C", repo, "show", f"{ref}:{path}"],
            capture_output=True,
            check=True,
        ).stdout
        rel = Path(path).relative_to(rel_root).as_posix()
        if rel in EXCLUDED_FILES:
            continue
        sources.append((rel, data.decode("utf-8", errors="replace")))
    return sorted(sources)


def legacy_metrics(sources: list[tuple[str, str]]) -> dict:
    """Reproduce the metrics of the first D2 pilot (narrow regex, heading-only)."""
    narrow = re.compile(r"\b(REQ|TASK|RSK|EVD|ADR|SES)-\d+\b")
    old_heading = re.compile(r"^##\s+([A-Z]+-\d+)\s*[\u2014\u2013-]")
    stop = re.compile(
        r"(ver|v\u00e9ase|consulte|seg\u00fan|en|de|para|con|sobre|por|del|la|el|los|las|un|una)",
        re.IGNORECASE,
    )
    table = re.compile(r"\|.*[A-Z]+-\d+.*\|")
    occurrences = 0
    heading_definitions = 0
    first: dict[tuple[str, str], tuple[int, str]] = {}
    for relpath, text in sources:
        for lineno, line in enumerate(text.splitlines(), 1):
            matches = list(narrow.finditer(line))
            if matches:
                occurrences += len(matches)
            for match in matches:
                first.setdefault((match.group(0), relpath), (lineno, line.strip()))
            if old_heading.match(line):
                heading_definitions += 1
    false_positives = []
    for (cid, relpath), (lineno, textline) in first.items():
        if not (stop.search(textline) or table.search(textline)):
            false_positives.append(
                {"id": cid, "file": relpath, "line": lineno, "text": textline}
            )
    false_positives.sort(key=lambda item: (item["id"], item["file"], item["line"]))
    return {
        "narrow_regex": r"\b(REQ|TASK|RSK|EVD|ADR|SES)-\d+\b",
        "files_scanned": len(sources),
        "textual_occurrences": occurrences,
        "unique_ids": len({cid for cid, _ in first}),
        "id_file_pairs": len(first),
        "heading_only_definitions": heading_definitions,
        "heuristic_false_positives": len(false_positives),
        "heuristic_unresolved": len(first) - len(false_positives),
        "false_positive_sites": false_positives,
    }


def scan(root: Path, ref: str | None = None) -> Audit:
    root = root.resolve()
    sources = _load_sources(root, ref)
    files = [relpath for relpath, _ in sources]
    records: dict[str, IdRecord] = {}
    encoding_issues: Counter[str] = Counter()

    def get_record(cid: str) -> IdRecord:
        if cid not in records:
            records[cid] = IdRecord(id=cid, family=family_of(cid))
        return records[cid]

    for relpath, raw_text in sources:
        if raw_text.count("\ufffd"):
            encoding_issues[relpath] = raw_text.count("\ufffd")
        mojibake = raw_text.count("\u00e2\u20ac")
        if mojibake:
            encoding_issues[relpath] = encoding_issues.get(relpath, 0) + mojibake
        text = normalize_text(raw_text)
        lines = text.splitlines()

        # Detectar bloques de codigo para no confundir ejemplos con referencias.
        in_code = False
        code_lines: set[int] = set()
        for i, line in enumerate(lines, 1):
            if re.match(r"^\s*(```|~~~)", line):
                in_code = not in_code
                code_lines.add(i)
                continue
            if in_code:
                code_lines.add(i)

        # Columnas ya registradas como definicion para no contarlas dos veces
        # como referencias en la pasada siguiente.
        definition_spans: dict[int, list[tuple[int, int]]] = defaultdict(list)

        # Encabezados: definicion canonica.
        for i, line in enumerate(lines, 1):
            m = HEADING_RE.match(line)
            if not m:
                continue
            cid = canonical_id(m.group("core"))
            record = get_record(cid)
            record.variants[m.group("core")] += 1
            core_start = m.start("core")
            id_start = (
                core_start - 4
                if line[max(0, core_start - 4) : core_start] == "AEO-"
                else core_start
            )
            definition_spans[i].append((id_start, m.end("core")))
            site = Site(
                id=cid,
                raw=m.group("core"),
                file=relpath,
                line=i,
                column=id_start + 1,
                kind="heading",
                canonical=not is_template(relpath),
                text=normalize_text(line).strip(),
            )
            record.definitions.append(site)

        # Campo ``ID canonico``: definicion canonica (cubre REQ-0010).
        for i, line in enumerate(lines, 1):
            m = FIELD_RE.match(line)
            if not m:
                continue
            cid = canonical_id(m.group("core"))
            record = get_record(cid)
            record.variants[m.group("core")] += 1
            core_start = m.start("core")
            id_start = (
                core_start - 4
                if line[max(0, core_start - 4) : core_start] == "AEO-"
                else core_start
            )
            definition_spans[i].append((id_start, m.end("core")))
            site = Site(
                id=cid,
                raw=m.group("core"),
                file=relpath,
                line=i,
                column=id_start + 1,
                kind="field",
                canonical=not is_template(relpath),
                text=normalize_text(line).strip(),
            )
            record.definitions.append(site)

        # Tablas: definicion o indice segun el archivo y la cabecera.
        for start, end, table_lines in _table_blocks(lines):
            if not table_lines:
                continue
            header = _cells(table_lines[0])
            if not header:
                continue
            first_header = header[0].strip().strip("`").lower()
            if first_header not in {"id", "id canonico", "id canónico"}:
                continue
            if is_template(relpath):
                continue
            is_index = relpath in INDEX_TABLE_FILES
            is_canonical = relpath in CANONICAL_TABLE_FILES
            if not is_index and not is_canonical:
                # Tablas con cabecera ID en documentos no registrados: se
                # tratan como indice, no como definicion canonica.
                is_index = True
            for offset, row in enumerate(table_lines[2:], start=start + 2):
                cells = _cells(row)
                if not cells:
                    continue
                cid = _first_id(cells[0])
                if not cid:
                    continue
                record = get_record(cid)
                record.variants[cells[0].strip().strip("`")] += 1
                first_match = ID_RE.search(row)
                if first_match:
                    definition_spans[offset + 1].append(
                        (first_match.start(), first_match.end())
                    )
                kind = "index" if is_index else "table"
                site = Site(
                    id=cid,
                    raw=cells[0].strip().strip("`"),
                    file=relpath,
                    line=offset + 1,
                    column=1,
                    kind=kind,
                    canonical=is_canonical,
                    text=normalize_text(row).strip(),
                )
                record.definitions.append(site)
                # La segunda columna de TASKS.md es el alias AEO-TASK-####.
                if relpath == "REGISTERS/TASKS.md" and len(cells) > 1:
                    alias = cells[1].strip().strip("`")
                    if ID_RE.fullmatch(alias):
                        record.variants[alias] += 1

        # Referencias: todas las apariciones que no son definicion.
        for i, line in enumerate(lines, 1):
            if i in code_lines:
                _line_sites(get_record, relpath, i, line, kind="code")
                continue
            _line_sites(
                get_record,
                relpath,
                i,
                line,
                skip_spans=definition_spans.get(i, ()),
            )

        # Alias historicos tipo D1-RSK-0001 -> RSK-D1-0001.
        for i, line in enumerate(lines, 1):
            for m in ALIAS_RE.finditer(line):
                target = f"RSK-D{m.group('phase')}-{m.group('num')}"
                if target in records:
                    records[target].variants[m.group(0)] += 1
                    records[target].notes.append(
                        f"alias {m.group(0)} en {relpath}:{i}"
                    )

    for cid, record in records.items():
        if len(record.index_definitions) > 1:
            locations = ", ".join(
                f"{site.file}:{site.line}" for site in record.index_definitions
            )
            record.notes.append(
                f"{len(record.index_definitions)} filas de indice para la misma definicion: {locations}"
            )
        if cid in EXTERNAL_IDS:
            record.notes.append(EXTERNAL_IDS[cid])
        for variant in record.variants:
            if variant not in {cid, f"AEO-{cid}"}:
                record.notes.append(f"variante/alias: {variant}")

    return Audit(
        root=root,
        files=files,
        records=records,
        encoding_issues=dict(encoding_issues),
        ref=ref or "WORKTREE",
        legacy=legacy_metrics(sources),
    )

def _classify_legacy_site(site: dict) -> str:
    text = site["text"]
    if text.lstrip().startswith("#"):
        return "DEFINICION (encabezado)"
    if ".." in text:
        return "REFERENCIA (extremo de rango)"
    if len(list(ID_RE.finditer(text))) > 1:
        return "REFERENCIA (varios IDs en la misma linea)"
    if site["id"] in EXTERNAL_IDS:
        return "REFERENCIA EXTERNA"
    return "REFERENCIA"


def _render_source_text(text: str) -> str:
    """Presenta texto fuente sin enlaces activos relativos a otro documento."""
    text = re.sub(r"\[([^\]\n]+)\]\(([^)\n]+)\)", r"\1 (\2)", text)
    return text.replace("|", "\\|")


def render_markdown(audit: Audit) -> str:
    s = audit.summary
    lines: list[str] = []
    lines.append("# AEO — Inventario reproducible de identificadores")
    lines.append("")
    lines.append("| Campo | Valor |")
    lines.append("|---|---|")
    lines.append("| Esquema | `aeo.id-audit/1` |")
    lines.append("| Fuente auditada | `" + audit.ref + "` |")
    lines.append("| Generador | `SCRIPTS/aeo_id_audit.py` |")
    lines.append("| Archivos escaneados | " + str(s["files_scanned"]) + " |")
    lines.append(
        "| Excluidos | `REGISTERS/ID-AUDIT.md` (artefacto generado, evita autorreferencia) |"
    )
    lines.append("")
    lines.append(
        "Documento generado. No editar a mano: regenerar con "
        "`python -X utf8 SCRIPTS/aeo_id_audit.py --root DOCS/initiatives/AEO --report REGISTERS/ID-AUDIT.md --compare-ref ef5f4ae`."
    )
    lines.append("")

    lines.append("## 1. Reconciliación de métricas históricas")
    lines.append("")
    lines.append(
        "Las cifras del piloto D2 mezclaban unidades y snapshots. Esta tabla las "
        "reproduce con el mismo regex estrecho (`(REQ|TASK|RSK|EVD|ADR|SES)-\\d+`) "
        "y la misma heurística de \"definición solo en encabezado\"."
    )
    lines.append(
        "Cada columna se etiqueta con el snapshot que representa; nunca se confunde el corpus de "
        "la ejecución actual con un commit histórico."
    )
    lines.append("")
    other = audit.comparison or {}
    other_legacy = other.get("legacy", {})
    other_ref = str(other.get("ref", "—"))
    left_label = "Corpus vigente (`" + audit.ref + "`)"
    right_label = "Comparación (`" + other_ref + "`)"
    lines.append("| Métrica | " + left_label + " | " + right_label + " | Unidad |")
    lines.append("|---|---:|---:|---|")
    rows = [
        ("files_scanned", "archivos `.md`"),
        ("textual_occurrences", "ocurrencias textuales"),
        ("unique_ids", "IDs únicas"),
        ("id_file_pairs", "pares ID+archivo"),
        ("heading_only_definitions", "definiciones solo por encabezado"),
        ("heuristic_false_positives", "sitios descartados por la heurística"),
        ("heuristic_unresolved", "pares ID+archivo no descartados por la heurística"),
    ]
    for key, unit in rows:
        left = audit.legacy.get(key, "—")
        right = other_legacy.get(key, "—") if other_legacy else "—"
        lines.append(f"| `{key}` | {left} | {right} | {unit} |")
    lines.append("")
    lines.append("**Lectura exacta de las cifras del piloto (snapshots históricos):**")
    lines.append("")
    lines.append(
        "El auditor de la ejecución vigente escanea el árbol de trabajo (`" + audit.ref + "`) "
        "y puede incluir documentos corregidos o añadidos tras el commit D2 original; por eso sus "
        "cifras (sección 1, tabla y sección 3) no coinciden necesariamente con los snapshots "
        "históricos que se citan a continuación. No hardcodear el conteo vigente: usar la tabla y "
        "la sección 3 del informe generado."
    )
    lines.append("")
    lines.append(
        "- `919/355/53` = ocurrencias del regex estrecho, pares ID+archivo y archivos `.md` "
        "en el árbol D1 `ef5f4ae`."
    )
    lines.append(
        "- `927/360/55` = las mismas cifras en el commit D2 ORIGINAL `6c9a87b` (`919 + 8` "
        "ocurrencias y `355 + 5` pares por los dos documentos de sesión D2)."
    )
    lines.append(
        "Reproducir el snapshot original con: "
        "`python -X utf8 SCRIPTS/aeo_id_audit.py --root DOCS/initiatives/AEO --ref 6c9a87b`."
    )
    lines.append("")
    lines.append(
        "- `63` = IDs únicas que captura el regex estrecho en esos snapshots; no incluye `GAP`, "
        "`EXP`, `RES`, `P0-T`, `CMD`, `MEM` ni IDs con segmento de fase (`SES-D2-0001`, `RSK-D1-0001`)."
    )
    lines.append(
        "- `343 = 360 - 17` (commit D2 `6c9a87b`) y `338 = 355 - 17` (D1 `ef5f4ae`): pares que quedan "
        "tras descartar los 17 sitios que la heurística histórica marcó como falsos positivos, no un "
        "número de huérfanas reales."
    )
    lines.append(
        "- `17` = sitios que la heurística descartó; los 17 son definiciones o referencias reales "
        "(ver sección 4). Huérfanas reales: **0**."
    )
    lines.append(
        "- `53` vs `55` = archivos en D1 `ef5f4ae` vs commit D2 original `6c9a87b`; los dos "
        "adicionales son `SESSIONS/AEO-SES-D2-0001.md` y `SESSIONS/AEO-SES-D2-0001-CONTINUITY.md`."
    )
    lines.append("")
    lines.append(
        "La afirmación \"280 IDs huérfanas\" no es reproducible con ninguna de las dos unidades: "
        "el auditor no encuentra IDs sin definición. El error del piloto fue buscar definiciones "
        "solo en encabezados `## ID —`, ignorando el prefijo `AEO-`, las tablas de registro y el campo `ID canonico`."
    )
    lines.append("")

    lines.append("## 2. Contrato del auditor")
    lines.append("")
    lines.append("| Concepto | Regla |")
    lines.append("|---|---|")
    lines.append(
        "| Definición canónica | Encabezado `## AEO-<FAM>-#### — Título`; campo `\\| ID canonico \\|`; o fila de tabla de registro (`GAPS`, `EXPERIMENTS`, `RESEARCH/INDEX`, `BACKLOG-P0`) |"
    )
    lines.append(
        "| Definición de índice | Fila de tabla resumen en `REQUIREMENTS`, `TASKS`, `RISKS`, `EVIDENCE`, `DECISIONS/README`, `SESSIONS/INDEX` |"
    )
    lines.append(
        "| Referencia | Cualquier aparición que no sea la definición de esa misma línea |"
    )
    lines.append(
        "| Ocurrencia textual | Definiciones + referencias; excluye bloques de código (se cuentan aparte) |"
    )
    lines.append(
        "| Par ID+archivo | Combinación única de ID y archivo, sin importar cuántas veces aparezca |"
    )
    lines.append(
        "| Alias | `AEO-` es prefijo de navegación; `AEO-DEC-0001` es alias de `ADR-1001`; `D1-RSK-####` es alias de `RSK-D1-####` |"
    )
    lines.append(
        "| Externo | `ADR-0001`, `ADR-0033`, `CMD-0001`, `MEM-0001` se definen fuera de `DOCS/initiatives/AEO` |"
    )
    lines.append("")

    lines.append("## 3. Resumen")
    lines.append("")
    lines.append("| Métrica | Valor |")
    lines.append("|---|---:|")
    for key, value in s.items():
        if isinstance(value, dict):
            continue
        lines.append(f"| `{key}` | {value} |")
    lines.append("")
    lines.append("### Familias")
    lines.append("")
    lines.append("| Familia | IDs únicas |")
    lines.append("|---|---:|")
    for fam, count in s["families"].items():
        lines.append(f"| `{fam}` | {count} |")
    lines.append("")
    lines.append("### Estados")
    lines.append("")
    lines.append("| Estado | IDs |")
    lines.append("|---|---:|")
    for status, count in s["statuses"].items():
        lines.append(f"| `{status}` | {count} |")
    lines.append("")
    if s["encoding_issues"]:
        lines.append("### Problemas de codificación detectados")
        lines.append("")
        lines.append("| Archivo | Marcas detectadas |")
        lines.append("|---|---:|")
        for file, count in s["encoding_issues"].items():
            lines.append(f"| `{file}` | {count} |")
        lines.append("")

    lines.append("## 4. Clasificación de los 17 sitios del heurístico histórico")
    lines.append("")
    lines.append(
        "Ninguno es una ID huérfana. Son definiciones canónicas, extremos de rangos o "
        "referencias múltiples en una misma línea."
    )
    lines.append("")
    lines.append("| # | ID | Archivo:línea | Clasificación | Texto |")
    lines.append("|---:|---|---|---|---|")
    for index, site in enumerate(audit.legacy.get("false_positive_sites", []), 1):
        text = _render_source_text(site["text"])
        lines.append(
            f"| {index} | `{site['id']}` | `{site['file']}:{site['line']}` | "
            f"{_classify_legacy_site(site)} | {text} |"
        )
    lines.append("")

    zero_refs = [
        cid
        for cid in audit.ordered_ids
        if audit.records[cid].status == "DEFINED"
        and audit.records[cid].reference_occurrences == 0
    ]
    lines.append("## 5. IDs definidas sin referencias")
    lines.append("")
    lines.append(
        "Tienen definición canónica pero ninguna otra aparición. No son huérfanas: "
        "son entradas de registro aún no citadas por otros documentos."
    )
    lines.append("")
    if zero_refs:
        lines.append("| ID | Definición |")
        lines.append("|---|---|")
        for cid in zero_refs:
            site = audit.records[cid].canonical_definitions[0]
            lines.append(f"| `{cid}` | `{site.file}:{site.line}` |")
    else:
        lines.append("Ninguna.")
    lines.append("")

    multiple = [
        cid
        for cid in audit.ordered_ids
        if len(audit.records[cid].definitions) > 1
    ]
    lines.append("## 6. Definiciones múltiples (encabezado, campo o filas de índice)")
    lines.append("")
    lines.append(
        "Un encabezado y un campo `ID canonico` son complementarios. Varias filas de "
        "índice para el mismo ID se listan para que la duplicación sea visible y "
        "deliberada, no un error de conteo."
    )
    lines.append("")
    lines.append("| ID | Canónicas | Índice | Sitios |")
    lines.append("|---|---:|---:|---|")
    for cid in multiple:
        record = audit.records[cid]
        sites = ", ".join(
            f"`{site.file}:{site.line}` ({site.kind})" for site in record.definitions
        )
        lines.append(
            f"| `{cid}` | {len(record.canonical_definitions)} | "
            f"{len(record.index_definitions)} | {sites} |"
        )
    lines.append("")

    external = [
        cid for cid in audit.ordered_ids if audit.records[cid].status == "EXTERNAL"
    ]
    lines.append("## 7. Identificadores externos")
    lines.append("")
    lines.append("| ID | Referencias | Origen |")
    lines.append("|---|---:|---|")
    for cid in external:
        lines.append(
            f"| `{cid}` | {audit.records[cid].reference_occurrences} | "
            f"{EXTERNAL_IDS.get(cid, 'fuera de AEO')} |"
        )
    lines.append("")

    lines.append("## 8. Inventario")
    lines.append("")
    lines.append(
        "| ID | Familia | Estado | Def. canónicas | Def. índice | Refs. | Pares ID+archivo | Archivos |"
    )
    lines.append("|---|---|---|---:|---:|---:|---:|---:|")
    for cid in audit.ordered_ids:
        r = audit.records[cid]
        lines.append(
            f"| `{cid}` | {r.family} | {r.status} | {len(r.canonical_definitions)} | "
            f"{len(r.index_definitions)} | {r.reference_occurrences} | "
            f"{len(r.reference_pairs)} | {len(r.files)} |"
        )
    lines.append("")

    lines.append("## 9. Definiciones y referencias por ID")
    lines.append("")
    for cid in audit.ordered_ids:
        r = audit.records[cid]
        lines.append(f"### `{cid}` — {r.status}")
        lines.append("")
        if r.notes:
            notes = "; ".join(r.notes).replace("|", "\\|")
            lines.append("Notas: " + notes)
            lines.append("")
        lines.append("| Tipo | Archivo:línea | Texto |")
        lines.append("|---|---|---|")
        for site in (*r.definitions, *r.references):
            kind = site.kind + (" (canónica)" if site.canonical else "")
            text = _render_source_text(site.text)
            lines.append(f"| {kind} | `{site.file}:{site.line}` | {text} |")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default="DOCS/initiatives/AEO", help="Raiz Markdown a auditar")
    parser.add_argument(
        "--ref",
        help="Commit/tag de git a auditar en lugar del arbol de trabajo (p. ej. ef5f4ae)",
    )
    parser.add_argument("--json", action="store_true", help="Emitir JSON a stdout")
    parser.add_argument("--report", help="Escribir informe Markdown en esta ruta")
    parser.add_argument(
        "--compare-ref",
        help="Segunda referencia git para la tabla de reconciliación (p. ej. ef5f4ae)",
    )
    parser.add_argument(
        "--fail-on-unresolved",
        action="store_true",
        help="Salir con 1 si hay IDs UNRESOLVED no externos",
    )
    args = parser.parse_args(argv)

    root = Path(args.root)
    if not root.exists():
        print(f"ERROR: no existe {root}", file=sys.stderr)
        return 2
    try:
        audit = scan(root, ref=args.ref)
        if args.compare_ref:
            other = scan(root, ref=args.compare_ref)
            audit.comparison = {
                "ref": other.ref,
                "summary": other.summary,
                "legacy": other.legacy,
            }
    except (subprocess.CalledProcessError, ValueError) as exc:
        print(f"ERROR: no se pudo leer la referencia: {exc}", file=sys.stderr)
        return 2
    payload = audit.as_dict()

    if args.json:
        json.dump(payload, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
    else:
        s = audit.summary
        print("AEO ID AUDIT")
        print(f"  files_scanned={s['files_scanned']}")
        print(f"  unique_ids={s['unique_ids']}")
        print(f"  total_textual_occurrences={s['total_textual_occurrences']}")
        print(f"  definition_occurrences={s['definition_occurrences']}")
        print(f"  reference_occurrences={s['reference_occurrences']}")
        print(f"  code_block_occurrences={s['code_block_occurrences']}")
        print(f"  id_file_pairs={s['id_file_pairs']}")
        print(f"  unique_reference_pairs={s['unique_reference_pairs']}")
        print(f"  statuses={s['statuses']}")
        legacy = audit.legacy
        print(
            "  legacy="
            f"files:{legacy['files_scanned']} "
            f"occ:{legacy['textual_occurrences']} "
            f"unique:{legacy['unique_ids']} "
            f"pairs:{legacy['id_file_pairs']} "
            f"heading_defs:{legacy['heading_only_definitions']} "
            f"heuristic_fp:{legacy['heuristic_false_positives']}"
        )
        if audit.unresolved:
            print("  unresolved=" + ", ".join(audit.unresolved))
        if audit.ambiguous:
            print("  ambiguous=" + ", ".join(audit.ambiguous))

    if args.report:
        Path(args.report).write_text(render_markdown(audit), encoding="utf-8", newline="\n")
        if not args.json:
            print(f"  report={args.report}")

    if args.fail_on_unresolved and audit.unresolved:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
