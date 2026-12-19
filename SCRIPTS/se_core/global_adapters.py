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
- Codex: ``$CODEX_HOME`` (``~/.codex``) with ``AGENTS.md``, ``agents/``
  (custom agents are standalone TOML files there) and ``skills/``. Codex also
  discovers user-scope skills from ``$CODEX_HOME/skills`` (and ``~/.agents/skills``),
  so the generated skill surface is copied into ``$CODEX_HOME/skills``.
  ``config.toml`` is a merge fragment and is never overwritten.
- Pi: ``$PI_CODING_AGENT_DIR`` (``~/.pi/agent``) with ``AGENTS.md`` and
  ``skills/``. Pi's ``settings.json`` schema is not the one the adapter renders
  and ``mcp.json`` is user-owned, so neither is written.
- Hermes: ``$HERMES_HOME`` (``~/.hermes``) only reads ``skills/`` from that
  directory; project context files (``AGENTS.md``) are discovered from the
  working directory, so a global install is the skill surface only.

Instruction files (``AGENTS.md``/``CLAUDE.md``) are merged as a marked block:
an existing user file is preserved and only the SE block is added or replaced.
"""

from __future__ import annotations

import os
import shutil
import tempfile
from pathlib import Path

SUPPORTED = ("opencode", "claude-code", "deepseek", "codex", "pi", "hermes", "antigravity")

#: ``(source in staging, path relative to the user-level destination, kind)``.
#: ``kind`` is ``copy`` for generated files and ``instructions`` for Markdown
#: instruction files, which are merged instead of replaced.
_LAYOUT = {
    "opencode": (
        ("agents", "agents", "copy"),
        ("commands", "commands", "copy"),
        ("skills", "skills", "copy"),
        ("AGENTS.md", "AGENTS.md", "instructions"),
    ),
    "claude-code": (
        (".claude/agents", ".claude/agents", "copy"),
        (".claude/commands", ".claude/commands", "copy"),
        (".claude/skills", ".claude/skills", "copy"),
        ("CLAUDE.md", ".claude/CLAUDE.md", "instructions"),
    ),
    "deepseek": (
        (".dsh/skills", "skills", "copy"),
        ("AGENTS.local.md", "AGENTS.md", "instructions"),
        (".dsh/se.patch.yml", "se.patch.yml", "copy"),
    ),
    "codex": (
        ("AGENTS.md", "AGENTS.md", "instructions"),
        (".codex/agents", "agents", "copy"),
        (".codex/skills", "skills", "copy"),
    ),
    "pi": (
        ("AGENTS.md", "AGENTS.md", "instructions"),
        (".pi/skills", "skills", "copy"),
    ),
    "hermes": (
        (".hermes/skills", "skills", "copy"),
    ),
    "antigravity": (
        (".agents/rules", "rules", "copy"),
        (".agents/skills", "skills", "copy"),
    ),
}

_DSH_BEGIN = "# >>> SE global presets (T32): managed block, do not edit"
_DSH_END = "# <<< SE global presets (T32)"

_INSTRUCTIONS_BEGIN = (
    "<!-- >>> SE global instructions (T32): managed block, do not edit -->"
)
_INSTRUCTIONS_END = "<!-- <<< SE global instructions (T32) -->"


def unsupported_reason(harness: str) -> str:
    return (
        f"{harness}: unsupported harness (supported: {', '.join(SUPPORTED)}); "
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
    if harness == "codex":
        if home is not None:
            return Path(home) / ".codex"
        return Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    if harness == "pi":
        if home is not None:
            return Path(home) / ".pi" / "agent"
        return Path(os.environ.get("PI_CODING_AGENT_DIR") or Path.home() / ".pi" / "agent")
    if harness == "hermes":
        if home is not None:
            return Path(home) / ".hermes"
        return Path(os.environ.get("HERMES_HOME") or Path.home() / ".hermes")
    if harness == "antigravity":
        if home is not None:
            return Path(home) / ".gemini" / "config"
        return Path(os.environ.get("ANTIGRAVITY_CONFIG_HOME") or Path.home() / ".gemini" / "config")
    raise ValueError(unsupported_reason(harness))


def _generate(harness: str, repo_root: Path, staging: Path) -> None:
    if harness == "opencode":
        from .opencode.generator import generate

        result = generate(repo_root, staging, dry_run=False)
        if result["status"] == "FAIL":
            raise ValueError("; ".join(result.get("errors", [])) or "opencode generator failed")
        return
    if harness == "antigravity":
        from .adapter_ir import generate_antigravity_workspace

        generate_antigravity_workspace(repo_root, staging, dry_run=False)
        return
    from . import runtimes

    if harness == "claude-code":
        runtimes.generate_claude_code(repo_root, staging, dry_run=False)
    elif harness == "deepseek":
        runtimes.generate_deepseek(repo_root, staging, dry_run=False)
    elif harness == "codex":
        runtimes.generate_codex(repo_root, staging, dry_run=False)
    elif harness == "pi":
        runtimes.generate_pi(repo_root, staging, dry_run=False)
        # Pi reads roles from AGENTS.md, which the Codex adapter renders.
        (staging / "AGENTS.md").write_text(
            runtimes.render_codex(repo_root)["AGENTS.md"], encoding="utf-8"
        )
    elif harness == "hermes":
        runtimes.generate_hermes(repo_root, staging, dry_run=False)
    else:  # pragma: no cover - guarded by SUPPORTED
        raise ValueError(unsupported_reason(harness))


def _instructions_block(text: str) -> str:
    return f"{_INSTRUCTIONS_BEGIN}\n{text.rstrip()}\n{_INSTRUCTIONS_END}\n"


def _replace_marked_block(
    current: str, block: str, begin: str, end: str
) -> str | None:
    """Swap a marker-delimited block; ``None`` when the markers are unbalanced."""
    if begin not in current:
        return None
    start = current.index(begin)
    stop = current.find(end, start)
    if stop == -1:
        return None
    stop += len(end)
    while stop < len(current) and current[stop] in "\r\n":
        stop += 1
    return current[:start] + block + current[stop:]


def _merge_instructions(current: str, block: str) -> str:
    """Add/replace the SE block while preserving the rest of the user file."""
    merged = _replace_marked_block(
        current, block, _INSTRUCTIONS_BEGIN, _INSTRUCTIONS_END
    )
    if merged is not None:
        return merged
    if _INSTRUCTIONS_END in current:
        raise ValueError("unbalanced SE instruction markers; fix the file by hand")
    prefix = current.rstrip("\r\n")
    return (prefix + "\n\n" if prefix else "") + block


def _plan(harness: str, staging: Path, dest: Path) -> list[dict]:
    """Copy plan: only the files the harness reads at user level."""
    plan = []
    for source, relative, kind in _LAYOUT[harness]:
        src = staging / source
        target = dest / relative
        if src.is_dir():
            pairs = [(p, target / p.relative_to(src)) for p in sorted(src.rglob("*")) if p.is_file()]
        elif src.is_file():
            pairs = [(src, target)]
        else:
            pairs = []
        for path, target_file in pairs:
            entry = {"source": str(path), "path": str(target_file), "kind": kind}
            if kind == "instructions":
                content = path.read_text(encoding="utf-8")
                current = (
                    target_file.read_text(encoding="utf-8")
                    if target_file.is_file()
                    else ""
                )
                merged = _merge_instructions(current, _instructions_block(content))
                entry["action"] = (
                    "unchanged"
                    if merged == current
                    else ("merge" if current.strip() else "write")
                )
            else:
                action = "write"
                if target_file.exists() and target_file.read_bytes() == path.read_bytes():
                    action = "unchanged"
                entry["action"] = action
            plan.append(entry)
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
    replaced = _replace_marked_block(current, block, _DSH_BEGIN, _DSH_END)
    if replaced is not None:
        return replaced
    if _DSH_END in current:
        return None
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
                elif entry.get("kind") == "instructions":
                    source = Path(entry["source"])
                    current = target.read_text(encoding="utf-8") if target.is_file() else ""
                    merged = _merge_instructions(
                        current,
                        _instructions_block(source.read_text(encoding="utf-8")),
                    )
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
