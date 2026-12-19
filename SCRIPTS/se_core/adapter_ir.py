"""Unified Multi-Runtime Adapter IR (AEO Phase 3 / REQ-0018 / GAP-0034).

Provides a single canonical Intermediate Representation (IR) for SE agents,
commands, and MCP servers with target-specific renderers (``render_agent``,
``render_command``, ``render_mcp``), strict ``{env:...}`` leak prevention, and
multi-runtime parity auditing integrated into ``se doctor``.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

from .paths import load_json


SUPPORTED_TARGETS: Tuple[str, ...] = (
    "opencode",
    "claude-code",
    "codex",
    "deepseek",
    "pi",
    "hermes",
    "antigravity",
)

_ENV_PLACEHOLDER_RE = re.compile(r"\{env:([A-Za-z_][A-Za-z0-9_]*)\}")


@dataclass(frozen=True)
class AgentIR:
    name: str
    role: str
    description: str
    responsibilities: Tuple[str, ...] = ()
    prohibitions: Tuple[str, ...] = ()
    permissions: Tuple[str, ...] = ()
    skills: Tuple[str, ...] = ()
    model_hint: str = ""


@dataclass(frozen=True)
class CommandIR:
    name: str
    description: str
    usage: str = ""
    category: str = ""
    args: Tuple[str, ...] = ()


@dataclass(frozen=True)
class McpServerIR:
    name: str
    command: str
    args: Tuple[str, ...] = ()
    env: Dict[str, str] = field(default_factory=dict)
    transport: str = "stdio"


@dataclass(frozen=True)
class RuntimeBundleIR:
    agents: Tuple[AgentIR, ...]
    commands: Tuple[CommandIR, ...]
    mcp_servers: Tuple[McpServerIR, ...]


def sanitize_env_placeholders(value: Any, target: str) -> Any:
    """Convert ``{env:VAR}`` placeholders so non-OpenCode targets never leak them.

    OpenCode natively understands ``{env:VAR}``. All other runtimes receive
    standard POSIX ``${VAR}`` notation.
    """
    if target == "opencode":
        return value
    if isinstance(value, str):
        return _ENV_PLACEHOLDER_RE.sub(r"${\1}", value)
    if isinstance(value, list):
        return [sanitize_env_placeholders(v, target) for v in value]
    if isinstance(value, tuple):
        return tuple(sanitize_env_placeholders(v, target) for v in value)
    if isinstance(value, dict):
        return {k: sanitize_env_placeholders(v, target) for k, v in value.items()}
    return value


def find_env_leaks(payload: Any, target: str) -> List[str]:
    """Return any ``{env:...}`` leaks found in rendered output for non-OpenCode targets."""
    if target == "opencode":
        return []
    text = payload if isinstance(payload, str) else json.dumps(payload, sort_keys=True, default=str)
    return sorted(set(_ENV_PLACEHOLDER_RE.findall(text)))


def _require_target(target: str) -> str:
    norm = str(target or "").strip().lower()
    if norm not in SUPPORTED_TARGETS:
        raise ValueError(
            f"Unsupported adapter target '{target}' (supported: {', '.join(SUPPORTED_TARGETS)})"
        )
    return norm


def load_bundle_ir(root: Path) -> RuntimeBundleIR:
    """Load canonical AgentIR, CommandIR, and McpServerIR collections from ``root``."""
    root_path = Path(root)

    # 1. Agents from AGENTS/*/agent.json
    agents: List[AgentIR] = []
    agents_dir = root_path / "AGENTS"
    if agents_dir.exists():
        for agent_file in sorted(agents_dir.glob("*/agent.json")):
            data = load_json(agent_file)
            llm_cfg = data.get("llm_config") or {}
            agents.append(
                AgentIR(
                    name=str(data.get("name") or agent_file.parent.name),
                    role=str(data.get("role") or data.get("name") or agent_file.parent.name),
                    description=str(data.get("description") or ""),
                    responsibilities=tuple(str(x) for x in (data.get("responsibilities") or [])),
                    prohibitions=tuple(str(x) for x in (data.get("prohibitions") or [])),
                    permissions=tuple(str(x) for x in (data.get("permissions") or [])),
                    skills=tuple(str(x) for x in (data.get("skills") or [])),
                    model_hint=str(llm_cfg.get("model") or ""),
                )
            )

    # 2. Commands from COMMANDS/commands.json
    commands: List[CommandIR] = []
    cmd_file = root_path / "COMMANDS" / "commands.json"
    if cmd_file.exists():
        raw_cmds = load_json(cmd_file)
        entries = raw_cmds.get("commands", raw_cmds) if isinstance(raw_cmds, dict) else raw_cmds
        if isinstance(entries, list):
            for item in entries:
                if not isinstance(item, dict) or not item.get("name"):
                    continue
                commands.append(
                    CommandIR(
                        name=str(item["name"]),
                        description=str(item.get("description") or ""),
                        usage=str(item.get("usage") or f"se {item['name']}"),
                        category=str(item.get("category") or ""),
                        args=tuple(str(a) for a in (item.get("args") or [])),
                    )
                )

    # 3. Canonical SE MCP servers
    mcp_servers: List[McpServerIR] = [
        McpServerIR(
            name="se-memory-server",
            command="python3",
            args=("-m", "se_core.mcp.memory_server"),
            env={"SE_ROOT": "{env:SE_ROOT}"},
        ),
        McpServerIR(
            name="se-skill-server",
            command="python3",
            args=("-m", "se_core.mcp.skill_server"),
            env={"SE_ROOT": "{env:SE_ROOT}"},
        ),
    ]

    return RuntimeBundleIR(
        agents=tuple(agents),
        commands=tuple(commands),
        mcp_servers=tuple(mcp_servers),
    )


def render_agent(agent: AgentIR, target: str) -> str:
    """Render an ``AgentIR`` into target-appropriate agent specification text."""
    t = _require_target(target)
    resp_lines = "\n".join(f"- {r}" for r in agent.responsibilities) or "- Follow SE contract"
    prohib_lines = "\n".join(f"- {p}" for p in agent.prohibitions) or "- Never bypass governance gates"
    perms = ", ".join(agent.permissions) if agent.permissions else "read-only"

    if t == "codex":
        body = (
            f'name = "{agent.name}"\n'
            f'role = "{agent.role}"\n'
            f'description = "{agent.description}"\n'
            f'permissions = "{perms}"\n'
            f'instructions = """\n'
            f"Responsibilities:\n{resp_lines}\n\n"
            f"Prohibitions:\n{prohib_lines}\n"
            f'"""\n'
        )
    elif t == "antigravity":
        body = (
            f"---\n"
            f"name: {agent.name}\n"
            f"role: {agent.role}\n"
            f"trigger: model_decision\n"
            f"description: {agent.description}\n"
            f"permissions: [{perms}]\n"
            f"---\n\n"
            f"# {agent.name}\n\n"
            f"## Responsibilities\n{resp_lines}\n\n"
            f"## Prohibitions\n{prohib_lines}\n"
        )
    else:
        body = (
            f"---\n"
            f"name: {agent.name}\n"
            f"role: {agent.role}\n"
            f"target: {t}\n"
            f"description: {agent.description}\n"
            f"permissions: [{perms}]\n"
            f"---\n\n"
            f"# {agent.name}\n\n"
            f"## Responsibilities\n{resp_lines}\n\n"
            f"## Prohibitions\n{prohib_lines}\n"
        )
    return sanitize_env_placeholders(body, t)


def render_command(command: CommandIR, target: str) -> str:
    """Render a ``CommandIR`` into target-appropriate command specification text."""
    t = _require_target(target)
    if t == "antigravity":
        body = (
            f"---\n"
            f"name: se-{command.name}\n"
            f"description: {command.description}\n"
            f"---\n\n"
            f"# se {command.name}\n\n"
            f"Run `{command.usage}`.\n"
        )
    else:
        body = (
            f"---\n"
            f"name: {command.name}\n"
            f"target: {t}\n"
            f"description: {command.description}\n"
            f"---\n\n"
            f"Run `{command.usage}`.\n"
        )
    return sanitize_env_placeholders(body, t)


def render_mcp(server: McpServerIR, target: str) -> Dict[str, Any]:
    """Render an ``McpServerIR`` into a target-appropriate MCP config dict without env leaks."""
    t = _require_target(target)
    env_clean = sanitize_env_placeholders(dict(server.env), t)
    args_clean = list(sanitize_env_placeholders(server.args, t))
    cmd_clean = sanitize_env_placeholders(server.command, t)

    if t == "opencode":
        return {
            "type": "local",
            "command": [cmd_clean, *args_clean],
            "environment": env_clean,
            "enabled": True,
        }
    if t == "antigravity":
        return {
            "command": cmd_clean,
            "args": args_clean,
            "env": env_clean,
        }
    return {
        "transport": server.transport,
        "command": cmd_clean,
        "args": args_clean,
        "env": env_clean,
    }


def generate_antigravity_workspace(
    root: Path,
    output_dir: Path,
    *,
    dry_run: bool = False,
) -> Dict[str, Any]:
    """Generate official Antigravity workspace customizations from SE canonical IR.

    Writes:
    - ``.agents/rules/<agent>.md`` (``trigger: model_decision``)
    - ``.agents/skills/se-<cmd>/SKILL.md`` (progressive disclosure)
    - ``.agents/skills/<skill>/SKILL.md`` (canonical SE skill surface)
    - ``mcp_config.json`` (with ``${VAR}`` env placeholders, zero ``{env:...}`` leaks)
    """
    bundle = load_bundle_ir(root)
    out = Path(output_dir)
    planned: Dict[Path, str] = {}

    for agent in bundle.agents:
        planned[out / ".agents" / "rules" / f"{agent.name}.md"] = render_agent(agent, "antigravity")

    for cmd in bundle.commands:
        planned[out / ".agents" / "skills" / f"se-{cmd.name}" / "SKILL.md"] = render_command(cmd, "antigravity")

    # Antigravity discovers workspace skills from `<workspace-root>/.agents/skills/`
    # (and each parent up to the repo root). Emit the canonical skill surface there
    # alongside the per-command progressive-disclosure wrappers above.
    catalog_skill_count = 0
    for skill_md in sorted((root / "SKILLS").glob("*/SKILL.md")):
        planned[out / ".agents" / "skills" / skill_md.parent.name / "SKILL.md"] = skill_md.read_text(
            encoding="utf-8"
        )
        catalog_skill_count += 1

    mcp_config = {
        "mcpServers": {
            srv.name: render_mcp(srv, "antigravity")
            for srv in bundle.mcp_servers
        }
    }
    planned[out / "mcp_config.json"] = json.dumps(mcp_config, indent=2, ensure_ascii=False) + "\n"

    leaks: List[str] = []
    for content in planned.values():
        leaks.extend(find_env_leaks(content, "antigravity"))
    if leaks:
        raise ValueError(f"Antigravity workspace generation leaked env placeholders: {sorted(set(leaks))}")

    if not dry_run:
        for target_path, content in planned.items():
            target_path.parent.mkdir(parents=True, exist_ok=True)
            with target_path.open("w", encoding="utf-8", newline="\n") as fh:
                fh.write(content)

    return {
        "status": "PASS",
        "target": "antigravity",
        "dry_run": dry_run,
        "counts": {
            "agents": len(bundle.agents),
            "commands": len(bundle.commands),
            "skills": catalog_skill_count,
            "mcp_servers": len(bundle.mcp_servers),
        },
        "files": sorted(str(p.relative_to(out).as_posix()) for p in planned),
    }


def audit_runtime_parity(
    root: Path,
    targets: Sequence[str] = SUPPORTED_TARGETS,
) -> Dict[str, Any]:
    """Audit multi-runtime parity across all supported targets using the common IR."""
    bundle = load_bundle_ir(root)
    errors: List[str] = []
    per_target: Dict[str, Dict[str, Any]] = {}

    for target in targets:
        t = _require_target(target)
        rendered_agents = 0
        rendered_commands = 0
        rendered_mcp = 0
        leaks: List[str] = []

        for agent in bundle.agents:
            out = render_agent(agent, t)
            rendered_agents += 1
            leaks.extend(find_env_leaks(out, t))

        for cmd in bundle.commands:
            out = render_command(cmd, t)
            rendered_commands += 1
            leaks.extend(find_env_leaks(out, t))

        for srv in bundle.mcp_servers:
            out = render_mcp(srv, t)
            rendered_mcp += 1
            leaks.extend(find_env_leaks(out, t))

        unique_leaks = sorted(set(leaks))
        if unique_leaks:
            errors.append(f"{t}: leaked {{env:...}} placeholders: {', '.join(unique_leaks)}")
        if rendered_agents != len(bundle.agents):
            errors.append(f"{t}: agent count mismatch ({rendered_agents} != {len(bundle.agents)})")
        if rendered_commands != len(bundle.commands):
            errors.append(f"{t}: command count mismatch ({rendered_commands} != {len(bundle.commands)})")

        per_target[t] = {
            "agents": rendered_agents,
            "commands": rendered_commands,
            "mcp_servers": rendered_mcp,
            "env_leaks": unique_leaks,
        }

    return {
        "status": "PASS" if not errors else "FAIL",
        "targets": list(targets),
        "counts": {
            "agents": len(bundle.agents),
            "commands": len(bundle.commands),
            "mcp_servers": len(bundle.mcp_servers),
        },
        "per_target": per_target,
        "errors": errors,
    }
