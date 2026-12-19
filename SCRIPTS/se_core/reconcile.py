"""Deterministic, read-only project reconciliation (``se.reconcile/1``).

Audits the five documental/governance drift classes observed during the SE
dogfooding run without mutating any file:

* ``R1`` (``manifest_lifecycle_drift``): ``PROJECT.json`` describes a lifecycle
  state that differs from its ``lifecycle_state`` field.
* ``R2`` (``unknown_adr_drift``): an ``UNK-*`` is still reported open while an
  ``ACCEPTED`` ADR closes it (or a non-accepted ADR closes an unknown already
  reported resolved).
* ``R3`` (``orphan_draft_sdds``): placeholder or unreferenced ``DRAFT`` SDDs
  under ``sdds/``.
* ``R4`` (``truncated_markdown``): raw tool-call truncation residue inside
  ``docs/**/*.md`` (inline backtick mentions are documentation, not residue).
* ``R5`` (``stale_sdd_decision_note``): SDD/decision docs still label a
  technology as "propuesta (no confirmada" after an ``ACCEPTED`` ADR confirmed
  it.

The function is pure/read-only and returns a stable ``se.reconcile/1``
envelope. Findings are sorted deterministically by severity, rule id and file.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

SCHEMA = "se.reconcile/1"

_SEVERITY_ORDER = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}

_UNK_RE = re.compile(r"\bUNK-\d{4}\b")
_DESCRIPTION_STATE_RE = re.compile(
    r"\b(?:lifecycle|lifecycle_state|estado\s+del\s+ciclo\s+de\s+vida)\s*[:=]\s*([A-Za-z_]+)",
    re.IGNORECASE,
)
_INLINE_CODE_RE = re.compile(r"`[^`\n]*`")
_RESIDUE_RE = re.compile(r"<tool_call>|</tool_call>|<function=")
_STALE_DECISION_RE = re.compile(
    r"propuesta\s*[,(]?\s*no\s+confirmada", re.IGNORECASE
)
_OPEN_MARKERS = (
    "open",
    "abierto",
    "abierta",
    "unresolved",
    "sin resolver",
    "pendiente",
    "deferred",
    "diferido",
    "diferida",
)

_PLACEHOLDER_TITLES = {
    "test sdd",
    "tbd",
    "tbd.",
    "placeholder",
    "draft",
    "draft sdd",
    "todo",
}

# Technology names a decision note can mark as "propuesta (no confirmada".
_TECH_TERMS = (
    "SQLite",
    "PostgreSQL",
    "React Native",
    "Expo",
    "NestJS",
    "Node.js",
    "TypeScript",
    "Docker",
    "MinIO",
    "Traefik",
    "Vite",
    "React",
    "Flutter",
    "Valkey",
    "Redis",
    "n8n",
    "PostGIS",
)


def _finding(
    rule_id: str, severity: str, file: str, summary: str, suggested_action: str
) -> Dict[str, str]:
    return {
        "rule_id": rule_id,
        "severity": severity,
        "file": file,
        "summary": summary,
        "suggested_action": suggested_action,
    }


def _read_json(path: Path) -> Optional[Dict[str, Any]]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def _as_list(value: Any) -> List[str]:
    if value is None:
        return []
    if isinstance(value, str):
        return [value]
    if isinstance(value, (list, tuple, set)):
        return [str(item) for item in value]
    return [str(value)]


def _resolution_is_resolved(value: Any) -> bool:
    text = str(value or "").strip().upper()
    return text.startswith("RESOLVED") or text.startswith("RESUELTO")


def _description_open_unknowns(description: str) -> Set[str]:
    """Return UNK ids mentioned in clauses that describe an open/deferred unknown."""
    open_ids: Set[str] = set()
    for clause in re.split(r"[.;\n]", description):
        if not _UNK_RE.search(clause):
            continue
        low = clause.lower()
        if not any(marker in low for marker in _OPEN_MARKERS):
            continue
        # A clause that only states "RESOLVED ..." is not an open mention.
        if "resolved" in low and not any(
            marker in low
            for marker in ("unresolved", "not resolved", "sin resolver", "open", "abierto")
        ):
            continue
        open_ids.update(_UNK_RE.findall(clause))
    return open_ids


def _findings_r1_manifest_lifecycle_drift(
    manifest: Dict[str, Any], findings: List[Dict[str, str]]
) -> None:
    lifecycle = str(manifest.get("lifecycle_state") or "").strip().upper()
    description = str(manifest.get("description") or "")
    if not lifecycle or not description:
        return
    seen: Set[str] = set()
    for match in _DESCRIPTION_STATE_RE.finditer(description):
        token = match.group(1).strip().upper()
        if token and token != lifecycle and token not in seen:
            seen.add(token)
            findings.append(
                _finding(
                    "R1",
                    "HIGH",
                    "PROJECT.json",
                    f"PROJECT.json lifecycle_state is '{lifecycle}' but description mentions 'Lifecycle: {token}'.",
                    "Update PROJECT.json description to match lifecycle_state, or correct lifecycle_state.",
                )
            )


def _adr_closures(project: Path) -> List[Tuple[str, str, Set[str], str]]:
    """Return (adr_id, status, closed UNK ids, relative file) for every ADR file."""
    entries: List[Tuple[str, str, Set[str], str]] = []
    decisions = project / "decisions"
    if not decisions.is_dir():
        return entries
    for path in sorted(decisions.glob("ADR-*.json")):
        data = _read_json(path)
        if data is None:
            continue
        adr_id = str(data.get("decision_id") or path.stem)
        status = str(data.get("status") or "").strip().upper()
        closes: Set[str] = set()
        for container in (data.get("metadata"), data):
            if not isinstance(container, dict):
                continue
            for key in ("closes_unknown", "closes_unknowns"):
                for item in _as_list(container.get(key)):
                    closes.update(_UNK_RE.findall(item))
        entries.append((adr_id, status, closes, f"decisions/{path.name}"))
    return entries


def _findings_r2_unknown_adr_drift(
    project: Path, manifest: Dict[str, Any], findings: List[Dict[str, str]]
) -> None:
    discovery = _read_json(project / "discovery.json") or {}
    resolution: Dict[str, Any] = {}
    metadata = discovery.get("metadata") if isinstance(discovery, dict) else None
    if isinstance(metadata, dict):
        refresh = metadata.get("refresh")
        if isinstance(refresh, dict) and isinstance(refresh.get("unknowns_resolution"), dict):
            resolution = {
                str(key): value
                for key, value in refresh["unknowns_resolution"].items()
            }

    open_sources: Dict[str, Set[str]] = {}
    resolved_unknowns: Set[str] = set()
    for unk_id, value in resolution.items():
        if _resolution_is_resolved(value):
            resolved_unknowns.add(unk_id)
        else:
            open_sources.setdefault(unk_id, set()).add("discovery.json")
    description = str(manifest.get("description") or "")
    for unk_id in _description_open_unknowns(description):
        open_sources.setdefault(unk_id, set()).add("PROJECT.json")

    for adr_id, status, closes, rel_file in _adr_closures(project):
        if status == "ACCEPTED":
            for unk_id in sorted(closes):
                sources = open_sources.get(unk_id)
                if not sources:
                    continue
                file = sorted(sources)[0]
                findings.append(
                    _finding(
                        "R2",
                        "HIGH",
                        file,
                        f"{adr_id} (ACCEPTED) closes {unk_id} but {file} still reports it open.",
                        f"Record {unk_id} as RESOLVED consistently in discovery.json and PROJECT.json.",
                    )
                )
        else:
            for unk_id in sorted(closes):
                if unk_id in resolved_unknowns:
                    findings.append(
                        _finding(
                            "R2",
                            "HIGH",
                            rel_file,
                            f"{unk_id} is marked RESOLVED but its closing decision {adr_id} has status '{status or 'UNKNOWN'}'.",
                            f"Obtain Owner acceptance for {adr_id} or revert {unk_id} to open.",
                        )
                    )


def _reference_corpus(project: Path) -> str:
    chunks: List[str] = []
    for folder in ("tasks", "requirements", "decisions"):
        root = project / folder
        if not root.is_dir():
            continue
        for path in sorted(root.rglob("*.json")):
            try:
                chunks.append(path.read_text(encoding="utf-8", errors="replace"))
            except OSError:
                continue
    docs = project / "docs"
    if docs.is_dir():
        for path in sorted(docs.rglob("*")):
            if not path.is_file():
                continue
            if path.suffix.lower() not in {".md", ".json", ".txt"}:
                continue
            try:
                chunks.append(path.read_text(encoding="utf-8", errors="replace"))
            except OSError:
                continue
    return "\n".join(chunks)


def _is_placeholder_title(title: str) -> bool:
    normalized = title.strip().lower()
    if normalized in _PLACEHOLDER_TITLES:
        return True
    return normalized.startswith("test sdd") or "placeholder" in normalized


def _findings_r3_orphan_draft_sdds(
    project: Path, findings: List[Dict[str, str]]
) -> None:
    sdds = project / "sdds"
    if not sdds.is_dir():
        return
    corpus = _reference_corpus(project)
    for path in sorted(sdds.glob("SDD-*.json")):
        data = _read_json(path)
        rel_file = f"sdds/{path.name}"
        if data is None:
            continue
        if str(data.get("status") or "").strip().upper() != "DRAFT":
            continue
        sdd_id = str(data.get("sdd_id") or path.stem)
        title = str(data.get("title") or "")
        placeholder = _is_placeholder_title(title)
        referenced = (sdd_id in corpus) or (path.stem in corpus)
        if not placeholder and referenced:
            continue
        reasons = []
        if placeholder:
            reasons.append("placeholder title")
        if not referenced:
            reasons.append("no references from tasks/, requirements/, decisions/ or docs/")
        findings.append(
            _finding(
                "R3",
                "MEDIUM",
                rel_file,
                f"Draft SDD {sdd_id} ('{title}') is orphaned ({'; '.join(reasons)}).",
                "Remove the placeholder draft or replace it with a real, referenced SDD.",
            )
        )


def _findings_r4_truncated_markdown(
    project: Path, findings: List[Dict[str, str]]
) -> None:
    docs = project / "docs"
    if not docs.is_dir():
        return
    for path in sorted(docs.rglob("*.md")):
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        # Inline code spans that quote the residue are documentation, not
        # truncation (the dogfooding report cites `<tool_call>` literally).
        scrubbed = _INLINE_CODE_RE.sub("", text)
        match = _RESIDUE_RE.search(scrubbed)
        if not match:
            continue
        line_no = scrubbed.count("\n", 0, match.start()) + 1
        rel_file = path.relative_to(project).as_posix()
        findings.append(
            _finding(
                "R4",
                "HIGH",
                rel_file,
                f"Truncation/tool residue '{match.group(0)}' found on line {line_no}.",
                "Remove the tool-call residue and recover or complete the truncated document.",
            )
        )


def _confirmed_technologies(project: Path) -> Dict[str, Tuple[str, str]]:
    """Map lowercase technology -> (display name, ADR id) confirmed by ACCEPTED ADRs."""
    confirmed: Dict[str, Tuple[str, str]] = {}
    decisions = project / "decisions"
    if not decisions.is_dir():
        return confirmed
    for path in sorted(decisions.glob("ADR-*.json")):
        data = _read_json(path)
        if data is None:
            continue
        if str(data.get("status") or "").strip().upper() != "ACCEPTED":
            continue
        adr_id = str(data.get("decision_id") or path.stem)
        text = f"{data.get('decision') or ''} {data.get('reason') or ''}"
        for term in _TECH_TERMS:
            pattern = re.compile(
                r"(?<![A-Za-z0-9])" + re.escape(term) + r"(?![A-Za-z0-9])",
                re.IGNORECASE,
            )
            if pattern.search(text) and term.lower() not in confirmed:
                confirmed[term.lower()] = (term, adr_id)
    return confirmed


def _findings_r5_stale_sdd_decision_note(
    project: Path, findings: List[Dict[str, str]]
) -> None:
    confirmed = _confirmed_technologies(project)
    if not confirmed:
        return
    docs = project / "docs"
    if not docs.is_dir():
        return
    candidates: List[Path] = []
    sdd_dir = docs / "SDD"
    if sdd_dir.is_dir():
        candidates.extend(sorted(sdd_dir.glob("*.md")))
    candidates.extend(sorted(docs.glob("DECISIONES-*.md")))
    for path in candidates:
        try:
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        rel_file = path.relative_to(project).as_posix()
        for line_no, line in enumerate(lines, start=1):
            if not _STALE_DECISION_RE.search(line):
                continue
            matched: List[Tuple[str, str]] = []
            for display, adr_id in confirmed.values():
                pattern = re.compile(
                    r"(?<![A-Za-z0-9])" + re.escape(display) + r"(?![A-Za-z0-9])",
                    re.IGNORECASE,
                )
                if pattern.search(line):
                    matched.append((display, adr_id))
            if not matched:
                continue
            matched.sort(key=lambda item: item[0].lower())
            labels = ", ".join(f"{display} ({adr_id})" for display, adr_id in matched)
            findings.append(
                _finding(
                    "R5",
                    "MEDIUM",
                    rel_file,
                    f"Line {line_no} marks {labels} as 'propuesta (no confirmada' but the ADR is ACCEPTED.",
                    f"Update {rel_file} to reflect the ACCEPTED decision.",
                )
            )


def reconcile_project(project_dir: Path) -> Dict[str, Any]:
    """Audit a project deterministically without mutating any file."""
    project = Path(project_dir)
    manifest = _read_json(project / "PROJECT.json")
    if manifest is None:
        raise FileNotFoundError(f"PROJECT.json not found or unreadable in {project}")

    findings: List[Dict[str, str]] = []
    _findings_r1_manifest_lifecycle_drift(manifest, findings)
    _findings_r2_unknown_adr_drift(project, manifest, findings)
    _findings_r3_orphan_draft_sdds(project, findings)
    _findings_r4_truncated_markdown(project, findings)
    _findings_r5_stale_sdd_decision_note(project, findings)

    unique: Dict[Tuple[str, str, str], Dict[str, str]] = {}
    for finding in findings:
        key = (finding["rule_id"], finding["file"], finding["summary"])
        unique.setdefault(key, finding)

    ordered = sorted(
        unique.values(),
        key=lambda item: (
            _SEVERITY_ORDER.get(item["severity"], 99),
            item["rule_id"],
            item["file"],
            item["summary"],
        ),
    )
    counts = {"HIGH": 0, "MEDIUM": 0, "LOW": 0}
    for finding in ordered:
        counts[finding["severity"]] = counts.get(finding["severity"], 0) + 1
    if counts["HIGH"]:
        status = "FAIL"
    elif counts["MEDIUM"] or counts["LOW"]:
        status = "WARN"
    else:
        status = "PASS"

    return {
        "schema": SCHEMA,
        "project_id": str(manifest.get("project_id") or project.name),
        "status": status,
        "summary": {
            "total": len(ordered),
            "high": counts["HIGH"],
            "medium": counts["MEDIUM"],
            "low": counts["LOW"],
        },
        "findings": ordered,
    }
