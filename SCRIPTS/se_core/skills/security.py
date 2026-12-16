"""Static security scanner for skill content.

Treats third-party skills as untrusted input. Performs proportionate static
checks on SKILL.md and SKILL.json content. Cannot prove a skill is safe.
"""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any, Dict, List

# Patterns that indicate potential security risks in skill content
SUSPICIOUS_PATTERNS = [
    (r"rm\s+-rf", "destructive command: rm -rf"),
    (r"del\s+/[sfq]", "destructive command: del /s or /f or /q"),
    (r"shutil\.rmtree\s*\(", "destructive command: shutil.rmtree()"),
    (r"curl\s+.*\|\s*(bash|sh|python)", "pipe to shell: curl | bash/sh/python"),
    (r"wget\s+.*\|\s*(bash|sh|python)", "pipe to shell: wget | bash/sh/python"),
    (r"eval\s*\(", "dynamic code execution: eval()"),
    (r"exec\s*\(", "dynamic code execution: exec()"),
    (r"os\.system\s*\(", "shell execution: os.system()"),
    (r"subprocess\.(call|run|Popen)\s*\(", "shell execution: subprocess"),
    (r"__import__\s*\(", "dynamic import: __import__()"),
    (r"importlib\.import_module\s*\(", "dynamic import: importlib.import_module()"),
    (r"base64\.b64decode", "base64 decoding (possible obfuscation)"),
    (r"password|secret|token|api[_\s-]?key|credential", "possible credential reference"),
    (r"requests\.(get|post|put|delete)\s*\(", "network request: requests"),
    (r"urllib\.request", "network request: urllib"),
    (r"socket\.", "network socket usage"),
    (r"open\s*\(\s*['\"]/", "absolute path file access"),
]

# Severity levels
SEVERITY_HIGH = "high"
SEVERITY_MEDIUM = "medium"
SEVERITY_LOW = "low"

_HIGH_MARKERS = ("destructive", "pipe to shell", "dynamic import", "exec", "eval")
_MEDIUM_MARKERS = ("network", "credential", "shell")

# Bundled files scanned in addition to SKILL.md (which the caller passes in)
_SCANNED_DIRS = ("scripts", "references", "assets")
_MAX_SCAN_BYTES = 1024 * 1024


def _severity_for(description: str) -> str:
    if any(marker in description for marker in _HIGH_MARKERS):
        return SEVERITY_HIGH
    if any(marker in description for marker in _MEDIUM_MARKERS):
        return SEVERITY_MEDIUM
    return SEVERITY_LOW


def scan_skill_content(content: str, filename: str = "SKILL.md") -> List[Dict[str, Any]]:
    """Scan skill content for suspicious patterns.

    Returns a list of findings, each with:
    - pattern: the matched pattern description
    - severity: high/medium/low
    - line: line number (1-based)
    - snippet: matched text (truncated)

    This is a static check. It cannot prove a skill is safe.
    """
    findings = []
    lines = content.splitlines()
    for i, line in enumerate(lines, 1):
        for pattern, description in SUSPICIOUS_PATTERNS:
            match = re.search(pattern, line, re.IGNORECASE)
            if match:
                findings.append({
                    "pattern": description,
                    "severity": _severity_for(description),
                    "line": i,
                    "snippet": line.strip()[:120],
                    "file": filename,
                })
    return findings


def _iter_bundled_text_files(skill_dir: Path):
    """Yield (relative_name, text) for bundled text files, skipping unsafe or binary ones."""
    candidates: List[Path] = []
    sidecar = skill_dir / "SKILL.json"
    if sidecar.is_file() and not sidecar.is_symlink():
        candidates.append(sidecar)
    for sub in _SCANNED_DIRS:
        base = skill_dir / sub
        if not base.is_dir() or base.is_symlink():
            continue
        for root, dirs, files in os.walk(base, followlinks=False):
            dirs[:] = sorted(d for d in dirs if not (Path(root) / d).is_symlink())
            for fname in sorted(files):
                candidates.append(Path(root) / fname)
    for path in candidates:
        if path.is_symlink() or not path.is_file():
            continue
        try:
            if path.stat().st_size > _MAX_SCAN_BYTES:
                continue
            raw = path.read_bytes()
        except OSError:
            continue
        if b"\x00" in raw:
            continue  # binary
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            continue
        yield path.relative_to(skill_dir).as_posix(), text


def scan_skill_dir(skill_dir: str, skill_md_content: str, skill_json: Dict[str, Any]) -> Dict[str, Any]:
    """Scan a skill directory for security issues.

    Returns a report with:
    - findings: list of suspicious patterns found
    - risk_level: overall risk (low/medium/high)
    - has_license: whether license info is present
    - has_source: whether source URL is present
    - issues: list of structural issues
    """
    findings = scan_skill_content(skill_md_content, "SKILL.md")
    scanned_files = ["SKILL.md"]
    if skill_dir:
        root = Path(skill_dir)
        if root.is_dir() and not root.is_symlink():
            for rel_name, text in _iter_bundled_text_files(root):
                findings.extend(scan_skill_content(text, rel_name))
                scanned_files.append(rel_name)

    issues = []

    # Check for license
    has_license = bool(skill_json.get("license"))
    if not has_license:
        issues.append("missing license")

    # Check for source URL
    has_source = bool(skill_json.get("source_url"))
    if not has_source and skill_json.get("source") not in ("se-native", None):
        issues.append("missing source URL for third-party skill")

    # Check for description
    if not skill_json.get("description") and not skill_json.get("purpose"):
        issues.append("missing description/purpose")

    # Check for dependencies
    deps = skill_json.get("dependencies", [])
    if deps:
        issues.append(f"has {len(deps)} dependencies: {deps}")

    # Determine overall risk level
    if any(f["severity"] == SEVERITY_HIGH for f in findings):
        risk_level = SEVERITY_HIGH
    elif any(f["severity"] == SEVERITY_MEDIUM for f in findings):
        risk_level = SEVERITY_MEDIUM
    elif findings or issues:
        risk_level = SEVERITY_LOW
    else:
        risk_level = "none"

    return {
        "findings": findings,
        "risk_level": risk_level,
        "has_license": has_license,
        "has_source": has_source,
        "issues": issues,
        "finding_count": len(findings),
        "scanned_files": scanned_files,
    }
