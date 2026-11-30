"""User-level ("global") install of the SE agent layer (T32).

The project adapters write into a project. This module reuses those same
generators in a staging directory and copies only the files each harness
actually discovers at user level, so a global install never drops a project
config (``opencode.jsonc``, ``.mcp.json``) into somebody's home directory.

Verified discovery paths:
- OpenCode: ``~/.config/opencode/{agents,commands,skills}`` (opencode.ai/docs).
- Claude Code: ``~/.claude/{agents,commands,skills}`` and ``~/.claude/CLAUDE.md``.

Codex, DeepSeek Harness, Pi and Hermes have no verified user-level agent
discovery in their documentation, so they are refused instead of guessed.
"""

from __future__ import annotations

import os
import shutil
import tempfile
from pathlib import Path

SUPPORTED = ("opencode", "claude-code")

#: Relative paths copied out of the staging output, per harness.
_INCLUDE = {
    "opencode": ("agents", "commands", "skills", "AGENTS.md"),
    "claude-code": (".claude/agents", ".claude/commands", ".claude/skills"),
}
#: Single files that belong somewhere else at user level.
_REMAP = {
    "claude-code": {"CLAUDE.md": ".claude/CLAUDE.md"},
}


def unsupported_reason(harness: str) -> str:
    return (
        f"{harness}: no verified user-level agent discovery; "
        f"use `se adapter {harness} --output <dir>` or the project adapter"
    )


def global_root(harness: str, home: Path | str | None = None) -> Path:
    """User-level destination for ``harness`` (``home`` is injectable for tests)."""
    if harness == "opencode":
        if home is not None:
            return Path(home) / ".config" / "opencode"
        xdg = os.environ.get("XDG_CONFIG_HOME")
        return (Path(xdg) if xdg else Path.home() / ".config") / "opencode"
    if harness == "claude-code":
        return Path(home) if home is not None else Path.home()
    raise ValueError(unsupported_reason(harness))


def _generate(harness: str, repo_root: Path, staging: Path) -> None:
    if harness == "opencode":
        from .opencode.generator import generate

        result = generate(repo_root, staging, dry_run=False)
        if result["status"] == "FAIL":
            raise ValueError("; ".join(result.get("errors", [])) or "opencode generator failed")
    else:
        from . import runtimes

        runtimes.generate_claude_code(repo_root, staging, dry_run=False)


def _plan(harness: str, staging: Path, dest: Path) -> list[dict]:
    """Copy plan: only the files the harness reads at user level."""
    plan = []
    sources = [(staging / rel, dest / rel) for rel in _INCLUDE[harness]]
    sources += [(staging / src, dest / dst) for src, dst in _REMAP.get(harness, {}).items()]
    for src, target in sources:
        if src.is_dir():
            pairs = [(p, target / p.relative_to(src)) for p in sorted(src.rglob("*")) if p.is_file()]
        elif src.is_file():
            pairs = [(src, target)]
        else:
            pairs = []
        for path, target_file in pairs:
            action = "write"
            if target_file.exists() and target_file.read_bytes() == path.read_bytes():
                action = "unchanged"
            plan.append({"action": action, "source": str(path), "path": str(target_file)})
    return plan


def install_global(
    harness: str,
    repo_root: Path | str,
    *,
    dest_root: Path | str | None = None,
    dry_run: bool = False,
) -> dict:
    """Install the agent layer at user level and report each file action."""
    if harness not in SUPPORTED:
        raise ValueError(unsupported_reason(harness))
    repo_root = Path(repo_root)
    dest = Path(dest_root) if dest_root is not None else global_root(harness)
    with tempfile.TemporaryDirectory(prefix="se-global-adapter-") as tmp:
        staging = Path(tmp) / "out"
        _generate(harness, repo_root, staging)
        plan = _plan(harness, staging, dest)
        if not dry_run:
            for entry in plan:
                if entry["action"] == "unchanged":
                    continue
                target = Path(entry["path"])
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(entry["source"], target)
    return {
        "status": "PASS",
        "adapter": harness,
        "output": str(dest),
        "files": plan,
        "dry_run": dry_run,
    }
