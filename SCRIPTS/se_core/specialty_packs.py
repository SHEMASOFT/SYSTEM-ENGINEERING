"""Full-Stack Enterprise Specialty Packs (v0.16.0 / Phase C).

Declarative domain packs (``frontend``, ``backend``, ``database``, ``devops``,
``appsec``) with automatic stack detection and token-budgeted checklist slices
so orchestrator subagents only load the engineering rules relevant to the
layers touched by a project or task.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Sequence

SKIP_DIRS = frozenset({
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    "node_modules",
    "dist",
    "build",
    ".opencode",
    ".agents",
    ".claude",
    ".codex",
    ".dsh",
    ".pi",
    ".hermes",
    ".se",
    ".workflows",
})

SPECIALTY_PACKS: Dict[str, Dict[str, Any]] = {
    "frontend": {
        "id": "frontend",
        "name": "Frontend & UI Engineering",
        "primary_agents": ["shema-ai-implementer", "shema-ai-reviewer", "shema-ai-qa"],
        "checks": [
            "Verify loading, empty, and error states for every async view",
            "Enforce keyboard accessibility, semantic landmarks, and ARIA labels",
            "Keep API payload contracts aligned with backend schemas",
            "Ensure production bundle builds cleanly with zero console errors",
        ],
    },
    "backend": {
        "id": "backend",
        "name": "Backend & API Engineering",
        "primary_agents": ["shema-ai-architect", "shema-ai-implementer", "shema-ai-reviewer"],
        "checks": [
            "Validate request/response payloads against canonical schemas",
            "Enforce explicit timeouts, idempotency keys, and structured error envelopes",
            "Keep business logic decoupled from transport/CLI adapters",
            "Cover happy path, boundary conditions, and failure modes with unit tests",
        ],
    },
    "database": {
        "id": "database",
        "name": "Database & Migrations",
        "primary_agents": ["shema-ai-architect", "shema-ai-devops", "shema-ai-reviewer"],
        "checks": [
            "Ensure every schema migration is idempotent and has a rollback plan",
            "Require explicit HAR approval before destructive DROP/ALTER operations",
            "Verify foreign keys, indexes on query paths, and zero N+1 hotspots",
        ],
    },
    "devops": {
        "id": "devops",
        "name": "DevOps, CI/CD & Cloud",
        "primary_agents": ["shema-ai-devops", "shema-ai-security"],
        "checks": [
            "Run containers as non-root with pinned base images and healthchecks",
            "Never hardcode credentials, tokens, or host-specific paths in tracked files",
            "Ensure CI gates validate schemas, tests, and rollback readiness",
        ],
    },
    "appsec": {
        "id": "appsec",
        "name": "Application Security (AppSec)",
        "primary_agents": ["shema-ai-security", "shema-ai-reviewer"],
        "checks": [
            "Enforce fail-closed auth, RBAC, and path-containment on every entry point",
            "Block RCE/injection surfaces (shell=True, eval, unsafe archive extraction)",
            "Audit third-party dependencies, MCP servers, and skills before activation",
        ],
    },
}


def detect_project_specialties(project_dir: Path | str, *, max_files: int = 400) -> Dict[str, Any]:
    """Inspect ``project_dir`` and deterministically detect applicable full-stack specialty packs."""
    root = Path(project_dir).resolve()
    detected: dict[str, list[str]] = {}

    def _mark(pack_id: str, reason: str) -> None:
        reasons = detected.setdefault(pack_id, [])
        if len(reasons) < 3 and reason not in reasons:
            reasons.append(reason)

    if root.exists() and root.is_dir():
        scanned = 0
        for path in sorted(root.rglob("*")):
            if not path.is_file():
                continue
            rel = path.relative_to(root)
            if any(part in SKIP_DIRS for part in rel.parts):
                continue
            scanned += 1
            if scanned > max_files:
                break

            name = path.name.lower()
            ext = path.suffix.lower()
            rel_posix = rel.as_posix().lower()
            is_doc = ext in {".md", ".txt", ".rst"}

            if ext in {".tsx", ".jsx", ".css", ".scss", ".html"} or name in {"package.json", "vite.config.ts", "next.config.js"}:
                _mark("frontend", rel.as_posix())
            if ext in {".py", ".go", ".rs", ".java", ".ts", ".js"} and not rel_posix.startswith("tests/"):
                _mark("backend", rel.as_posix())
            if ext == ".sql" or (not is_doc and "migration" in rel_posix) or name in {"schema.prisma", "alembic.ini"}:
                _mark("database", rel.as_posix())
            if name in {"dockerfile", "docker-compose.yml", "docker-compose.yaml"} or ".github/workflows/" in rel_posix or ext in {".tf"}:
                _mark("devops", rel.as_posix())
            if not is_doc and any(k in rel_posix for k in ("auth", "security", "rbac", "policy", "token", "secret")):
                _mark("appsec", rel.as_posix())

    pack_ids = sorted(detected.keys())
    return {
        "schema": "se.specialty-packs/1",
        "project": root.name,
        "detected_packs": pack_ids,
        "evidence": {k: detected[k] for k in pack_ids},
        "packs": [SPECIALTY_PACKS[k] for k in pack_ids],
    }


def get_specialty_slice(
    pack_ids: Sequence[str],
    *,
    max_chars: int = 900,
) -> Dict[str, Any]:
    """Return a compact, token-budgeted checklist slice for the selected specialty packs."""
    valid_ids = [pid for pid in dict.fromkeys(str(p).strip().lower() for p in pack_ids) if pid in SPECIALTY_PACKS]
    lines: List[str] = []
    for pid in valid_ids:
        pack = SPECIALTY_PACKS[pid]
        lines.append(f"[{pack['id']}] {pack['name']}:")
        for chk in pack["checks"]:
            lines.append(f"- {chk}")
    text = "\n".join(lines)[:max_chars]
    return {
        "pack_ids": valid_ids,
        "summary": text,
        "chars": len(text),
    }
