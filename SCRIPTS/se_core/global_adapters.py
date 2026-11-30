"""User-level ("global") install of the SE agent layer (T32).

The project adapters write into a project. This module reuses those same
generators in a staging directory and copies only the files each harness
actually discovers at user level, so a global install never drops a project
config (``opencode.jsonc``, ``.mcp.json``) into somebody's home directory.

Verified discovery paths:
- OpenCode: ``~/.config/opencode/{agents,commands,skills}`` (opencode.ai/docs).
- Claude Code: ``~/.claude/{agents,commands,skills}`` and ``~/.claude/CLAUDE.md``.
- DeepSeek Harness: ``$DSH_HOME`` (``~/.dsh``) with ``skills/`` and
  ``AGENTS.md``; agent presets are not scanned, so the generated
  ``.dsh/se.patch.yml`` is merged into each existing profile's
  ``cordis.patch.yml``.

Codex, Pi and Hermes have no verified user-level agent discovery in their
documentation, so they are refused instead of guessed.
"""

from __future__ import annotations

import os
import shutil
import tempfile
from pathlib import Path

SUPPORTED = ("opencode", "claude-code", "deepseek")

#: ``(source in staging, path relative to the user-level destination)``.
_LAYOUT = {
    "opencode": (
        ("agents", "agents"),
        ("commands", "commands"),
        ("skills", "skills"),
        ("AGENTS.md", "AGENTS.md"),
    ),
    "claude-code": (
        (".claude/agents", ".claude/agents"),
        (".claude/commands", ".claude/commands"),
        (".claude/skills", ".claude/skills"),
        ("CLAUDE.md", ".claude/CLAUDE.md"),
    ),
    "deepseek": (
        (".dsh/skills", "skills"),
        ("AGENTS.local.md", "AGENTS.md"),
        (".dsh/se.patch.yml", "se.patch.yml"),
    ),
}

_DSH_BEGIN = "# >>> SE global presets (T32): managed block, do not edit"
_DSH_END = "# <<< SE global presets (T32)"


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
    if harness == "deepseek":
        if home is not None:
            return Path(home) / ".dsh"
        return Path(os.environ.get("DSH_HOME") or Path.home() / ".dsh")
    raise ValueError(unsupported_reason(harness))


def _generate(harness: str, repo_root: Path, staging: Path) -> None:
    if harness == "opencode":
        from .opencode.generator import generate

        result = generate(repo_root, staging, dry_run=False)
        if result["status"] == "FAIL":
            raise ValueError("; ".join(result.get("errors", [])) or "opencode generator failed")
    else:
        from . import runtimes

        if harness == "claude-code":
            runtimes.generate_claude_code(repo_root, staging, dry_run=False)
        elif harness == "deepseek":
            runtimes.generate_deepseek(repo_root, staging, dry_run=False)
        else:  # pragma: no cover - guarded by SUPPORTED
            raise ValueError(unsupported_reason(harness))


def _plan(harness: str, staging: Path, dest: Path) -> list[dict]:
    """Copy plan: only the files the harness reads at user level."""
    plan = []
    for source, relative in _LAYOUT[harness]:
        src = staging / source
        target = dest / relative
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


def _profile_patch_plan(staging: Path, dest: Path) -> list[dict]:
    """DSH reads presets from profile patches, not from a scanned directory."""
    patch = staging / ".dsh" / "se.patch.yml"
    if not patch.is_file():
        return []
    block = f"{_DSH_BEGIN}\n{patch.read_text(encoding='utf-8').rstrip()}\n{_DSH_END}\n"
    plan = []
    profiles = dest / "profiles"
    if not profiles.is_dir():
        return plan
    for profile in sorted(p for p in profiles.iterdir() if p.is_dir()):
        target = profile / "cordis.patch.yml"
        current = target.read_text(encoding="utf-8") if target.is_file() else ""
        new = _upsert_managed_block(current, block)
        if new is None:
            continue
        plan.append(
            {
                "action": "unchanged" if new == current else "merge",
                "source": str(patch),
                "path": str(target),
                "kind": "profile-patch",
            }
        )
    return plan


def _upsert_managed_block(current: str, block: str) -> str | None:
    """Replace our marker block, or append it to a list-shaped profile patch."""
    if _DSH_BEGIN in current:
        start = current.index(_DSH_BEGIN)
        end = current.find(_DSH_END, start)
        if end == -1:
            return None
        end += len(_DSH_END)
        while end < len(current) and current[end] in "\r\n":
            end += 1
        return current[:start] + block + current[end:]
    lines = current.splitlines(keepends=True)
    meaningful = [
        line for line in lines if line.strip() and not line.lstrip().startswith("#")
    ]
    if meaningful and not meaningful[0].lstrip().startswith(("-", "[")):
        return None
    if meaningful and all(line.strip() in ("[]", "[ ]") for line in meaningful):
        kept = [line for line in lines if line.strip() not in ("[]", "[ ]")]
        prefix = "".join(kept).rstrip("\r\n") + "\n"
        return prefix + block
    prefix = current if not current or current.endswith("\n") else current + "\n"
    return prefix + block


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
        if harness == "deepseek":
            plan += _profile_patch_plan(staging, dest)
        if not dry_run:
            for entry in plan:
                if entry["action"] == "unchanged":
                    continue
                target = Path(entry["path"])
                target.parent.mkdir(parents=True, exist_ok=True)
                if entry.get("kind") == "profile-patch":
                    patch = Path(entry["source"])
                    block = f"{_DSH_BEGIN}\n{patch.read_text(encoding='utf-8').rstrip()}\n{_DSH_END}\n"
                    current = target.read_text(encoding="utf-8") if target.is_file() else ""
                    merged = _upsert_managed_block(current, block)
                    if merged is not None:
                        target.write_text(merged, encoding="utf-8")
                else:
                    shutil.copyfile(entry["source"], target)
    return {
        "status": "PASS",
        "adapter": harness,
        "output": str(dest),
        "files": plan,
        "dry_run": dry_run,
    }
