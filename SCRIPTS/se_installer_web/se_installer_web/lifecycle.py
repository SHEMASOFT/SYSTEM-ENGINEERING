"""Pure CLI command builders for SE Installer Web lifecycle operations.

Kept free of FastAPI/Pydantic dependencies so ``TESTS/run_tests.py`` (stdlib
``unittest``) can verify exact flag mapping and runtime parity without extra
web packages.
"""

from __future__ import annotations

from pathlib import Path

SUPPORTED_RUNTIMES: tuple[str, ...] = (
    "opencode",
    "claude-code",
    "codex",
    "deepseek",
    "pi",
    "hermes",
    "antigravity",
)


def build_setup_command(
    python_exe: str,
    se_cli: Path,
    *,
    project: str = ".",
    harness: str = "auto",
    dry_run: bool = False,
    check: bool = False,
    explain: bool = False,
) -> list[str]:
    """Build argv for unified one-command ``se setup``."""
    cmd = [python_exe, str(se_cli), "setup", "--project", project, "--harness", harness]
    if dry_run:
        cmd.append("--dry-run")
    if check:
        cmd.append("--check")
    if explain:
        cmd.append("--explain")
    return cmd


def build_sync_command(
    python_exe: str,
    se_cli: Path,
    *,
    project: str = ".",
    dry_run: bool = False,
    check: bool = False,
) -> list[str]:
    """Build argv for ``se sync``."""
    cmd = [python_exe, str(se_cli), "sync", "--project", project]
    if dry_run:
        cmd.append("--dry-run")
    if check:
        cmd.append("--check")
    return cmd


def build_update_command(
    python_exe: str,
    se_cli: Path,
    *,
    project: str = ".",
    dry_run: bool = False,
    check: bool = False,
    force: bool = False,
) -> list[str]:
    """Build argv for ``se update``."""
    cmd = [python_exe, str(se_cli), "update", "--project", project]
    if dry_run:
        cmd.append("--dry-run")
    if check:
        cmd.append("--check")
    if force:
        cmd.append("--force")
    return cmd


def build_doctor_command(
    python_exe: str,
    se_cli: Path,
    *,
    as_json: bool = True,
) -> list[str]:
    """Build argv for read-only ``se doctor`` diagnostics."""
    cmd = [python_exe, str(se_cli), "doctor"]
    if as_json:
        cmd.append("--json")
    return cmd
