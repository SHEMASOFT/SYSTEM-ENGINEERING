"""Command catalog parity audit between COMMANDS/commands.json and cli.py (AEO Phase 3 / GAP-0036)."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any, Dict, Set

from ..cli import build_parser
from ..paths import load_json


def _extract_cli_subcommands(parser: argparse.ArgumentParser) -> Set[str]:
    names: Set[str] = set()
    for action in parser._actions:
        if isinstance(action, argparse._SubParsersAction):
            names.update(action.choices.keys())
    return names


def audit_command_catalog(root: Path) -> Dict[str, Any]:
    """Compare declared commands in ``COMMANDS/commands.json`` against ``cli.py`` subparsers."""
    root_path = Path(root)
    cmd_path = root_path / "COMMANDS" / "commands.json"
    raw = load_json(cmd_path) if cmd_path.exists() else {}
    entries = raw.get("commands", raw) if isinstance(raw, dict) else raw
    declared = {
        str(item["name"])
        for item in (entries or [])
        if isinstance(item, dict) and item.get("name")
    }

    cli_commands = _extract_cli_subcommands(build_parser())
    missing_in_cli = sorted(declared - cli_commands)
    undocumented_in_catalog = sorted(cli_commands - declared)

    return {
        "status": "PASS" if not missing_in_cli else "FAIL",
        "declared_count": len(declared),
        "cli_count": len(cli_commands),
        "missing_in_cli": missing_in_cli,
        "undocumented_in_catalog": undocumented_in_catalog,
    }
