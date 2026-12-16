"""Model configuration persistence for opencode.jsonc."""

from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Optional


class ModelSelectionError(Exception):
    """Raised when model selection is invalid or cannot be applied."""
    pass


@dataclass
class AgentModelOverride:
    """Override for a specific agent's model."""
    provider: Optional[str] = None
    model: Optional[str] = None
    variant: Optional[str] = None

    def to_dict(self) -> dict:
        result = {}
        if self.provider:
            result["providerID"] = self.provider
        if self.model:
            result["model"] = self.model
        if self.variant:
            result["variant"] = self.variant
        return result

    @classmethod
    def from_dict(cls, data: dict) -> "AgentModelOverride":
        return cls(
            provider=data.get("providerID"),
            model=data.get("model"),
            variant=data.get("variant"),
        )


@dataclass
class ModelConfig:
    """Model configuration from opencode.jsonc."""
    global_model: Optional[str] = None
    apply_to_all: bool = True
    agent_overrides: dict[str, AgentModelOverride] = field(default_factory=dict)

    @classmethod
    def from_opencode_config(cls, config: dict) -> "ModelConfig":
        """Parse model config from opencode.jsonc."""
        global_model = config.get("model")
        # If provider is also specified at top level, combine them
        provider = config.get("provider")
        if provider and global_model and isinstance(global_model, str) and "/" not in global_model:
            global_model = f"{provider}/{global_model}"

        agent_overrides = {}

        agents = config.get("agents", {})
        for agent_name, agent_config in agents.items():
            if isinstance(agent_config, dict) and "model" in agent_config:
                model_config = agent_config["model"]
                if isinstance(model_config, dict):
                    # Handle both providerID (from opencode) and provider (our format)
                    provider = model_config.get("providerID") or model_config.get("provider")
                    agent_overrides[agent_name] = AgentModelOverride(
                        provider=model_config.get("providerID") or model_config.get("provider"),
                        model=model_config.get("model"),
                        variant=model_config.get("variant"),
                    )
                elif isinstance(model_config, str):
                    # Simple string format "provider/model"
                    parts = model_config.split("/", 1)
                    agent_overrides[agent_name] = AgentModelOverride(
                        provider=parts[0] if len(parts) > 1 else None,
                        model=parts[1] if len(parts) > 1 else model_config,
                    )

        return cls(global_model=global_model, agent_overrides=agent_overrides)

    def to_opencode_config(self) -> dict:
        """Convert to opencode.jsonc format."""
        config = {"model": self.global_model}
        if self.agent_overrides:
            config["agents"] = {}
            for agent_name, override in self.agent_overrides.items():
                if override.provider or override.model:
                    model_dict = override.to_dict()
                    if model_dict:
                        config["agents"][agent_name] = {"model": model_dict}
        return config


def _parse_jsonc(content: str) -> dict:
    """Parse JSONC content (strip comments properly - not inside strings)."""
    lines = []
    in_string = False
    escape_next = False
    for line in content.splitlines():
        i = 0
        while i < len(line):
            ch = line[i]
            if ch == '"' and not escape_next:
                in_string = not in_string
            elif ch == '\\' and not escape_next:
                escape_next = True
                i += 1
                continue
            elif ch == '/' and i + 1 < len(line) and line[i + 1] == '/' and not in_string:
                line = line[:i]
                break
            escape_next = False
            i += 1
        stripped = line.strip()
        if stripped and not stripped.startswith("//"):
            lines.append(line)
    cleaned = "\n".join(lines)
    return json.loads(cleaned)


def load_model_config(project_root: Path) -> ModelConfig:
    """Load model configuration from opencode.jsonc."""
    config_path = project_root / "opencode.jsonc"
    if not config_path.exists():
        # Try .opencode/opencode.jsonc
        config_path = project_root / ".opencode" / "opencode.jsonc"
        if not config_path.exists():
            return ModelConfig()

    try:
        content = config_path.read_text(encoding="utf-8")
        config = _parse_jsonc(content)
        return ModelConfig.from_opencode_config(config)
    except Exception:
        return ModelConfig()


def resolve_agent_model(project_root: Path, agent_name: str) -> str | None:
    """Resolve the model for a specific agent from the project's opencode.jsonc.

    Returns the model string in "provider/model" format, or None if not configured.
    """
    config = load_model_config(project_root)

    # Check per-agent override first
    if agent_name and agent_name in config.agent_overrides:
        override = config.agent_overrides[agent_name]
        if override.provider and override.model:
            return f"{override.provider}/{override.model}"
        if override.model:
            return override.model

    # Fall back to global model
    if config.global_model:
        return config.global_model

    return None


def _runner_llm_config_path() -> Path:
    """Location of the repo-level LLM config consumed by ``AgentRunner``."""
    return Path(__file__).resolve().parents[3] / "SCRIPTS" / "se_core" / "llm" / "se-llm-config.json"


def _split_model_spec(model_spec: str | None) -> tuple[str | None, str | None, str | None]:
    """Split ``provider/model[variant]`` into ``(provider, model, variant)``."""
    if not model_spec:
        return None, None, None
    spec = model_spec.strip()
    variant = None
    if "[" in spec and spec.endswith("]"):
        spec, variant = spec[:-1].split("[", 1)
    if "/" in spec:
        provider, model = spec.split("/", 1)
    else:
        provider, model = None, spec
    return (provider or None), (model or None), variant or None


def sync_runner_llm_config(
    global_model: str | None,
    agent_overrides: dict | None,
    path: Path | None = None,
) -> bool:
    """Mirror the selected model into the config ``AgentRunner`` reads.

    ``se shema-ai model`` writes ``opencode.jsonc`` for the OpenCode runtime;
    the Python runner reads ``SCRIPTS/se_core/llm/se-llm-config.json``. Without
    this sync, configuring a model had no effect on ``se orchestrate`` or
    ``se subagent`` (P0-03 split-brain). Temperature, max_tokens and other
    runner-only settings already present in the file are preserved.
    """
    target = path or _runner_llm_config_path()
    if not target.parent.exists():
        return False

    data: dict = {}
    if target.exists():
        try:
            loaded = json.loads(target.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                data = loaded
        except (json.JSONDecodeError, OSError):
            data = {}

    provider, model, _variant = _split_model_spec(global_model)
    if provider:
        data["provider"] = provider
    if model:
        data["model"] = model

    agents: dict = {}
    for agent_name, override in (agent_overrides or {}).items():
        entry = {}
        for key in ("provider", "model", "variant"):
            value = getattr(override, key, None)
            if value:
                entry[key] = value
        if entry:
            agents[agent_name] = entry
    if agents:
        data["agents"] = agents
    else:
        data.pop("agents", None)

    target.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return True


def save_model_config(
    project_root: Path,
    global_model: str | None = None,
    agent_overrides: dict | None = None,
    runner_config_path: Path | None = None,
) -> bool:
    """Save model configuration to opencode.jsonc and the runner LLM config."""
    config_path = project_root / "opencode.jsonc"
    if not config_path.exists():
        config_path = project_root / ".opencode" / "opencode.jsonc"
        if not config_path.exists():
            # Create new config
            config_path = project_root / "opencode.jsonc"
            config = {"model": global_model}
        else:
            config = _parse_jsonc(config_path.read_text(encoding="utf-8"))
    else:
        config = _parse_jsonc(config_path.read_text(encoding="utf-8"))

    # Update config
    config["model"] = global_model
    if agent_overrides:
        config.setdefault("agents", {})
        for agent_name, override in agent_overrides.items():
            model_dict = override.to_dict()
            if model_dict:
                config["agents"][agent_name] = {"model": model_dict}
        # Remove agents not in agent_overrides
        existing_agents = list(config["agents"].keys())
        for agent_name in existing_agents:
            if agent_name not in agent_overrides:
                del config["agents"][agent_name]
    else:
        # No overrides provided - remove all agents
        config.pop("agents", None)

    # Write back preserving formatting as much as possible
    config_path.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")

    # Keep the runtime that actually executes agents (AgentRunner) in sync.
    sync_runner_llm_config(global_model, agent_overrides, path=runner_config_path)
    return True


async def reload_opencode_config(project_root: Path) -> bool:
    """Trigger OpenCode hot reload via API."""
    # httpx is optional: keep it lazy so importing this module (and the
    # runtime adapters that depend on it) never requires httpx installed.
    try:
        import httpx
    except ImportError:
        httpx = None

    # Try HTTP API
    ports = [49374, 49375, 49376, 49377, 49378]
    if httpx is not None:
        for port in ports:
            try:
                async with httpx.AsyncClient(timeout=10.0) as client:
                    resp = await client.post(f"http://localhost:{port}/api/config/reload")
                    if resp.status_code == 200:
                        return True
            except Exception:
                continue

    # Try CLI
    import subprocess

    try:
        result = subprocess.run(
            ["opencode", "config", "reload"],
            cwd=str(project_root),
            capture_output=True,
            text=True,
            timeout=10,
        )
        return result.returncode == 0
    except Exception:
        pass

    return False