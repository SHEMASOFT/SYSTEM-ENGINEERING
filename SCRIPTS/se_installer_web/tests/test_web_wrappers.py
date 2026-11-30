"""Behavioural tests for the install-web wrappers (T29).

The wrappers are only exercised through their help/parse paths: starting the
server would open a browser and install dependencies, which a test must never
do. The `$Host` regression (an automatic read-only PowerShell variable that
also broke `"http://$Host:$Port"` interpolation) is pinned statically and by
parsing the script.
"""
from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[3]
PS_SCRIPT = REPO_ROOT / "SE-INSTALLER" / "install-web.ps1"
SH_SCRIPT = REPO_ROOT / "SE-INSTALLER" / "install-web.sh"

POWERSHELL = shutil.which("powershell") or shutil.which("pwsh")


def _run(cmd, timeout=90):
    return subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )


@pytest.mark.skipif(POWERSHELL is None, reason="PowerShell is not available")
def test_powershell_script_parses():
    command = (
        f"$text = Get-Content -Raw -LiteralPath '{PS_SCRIPT}'; "
        "$null = [scriptblock]::Create($text); Write-Output 'PARSE_OK'"
    )
    result = _run([POWERSHELL, "-NoProfile", "-Command", command])
    assert result.returncode == 0, result.stderr
    assert "PARSE_OK" in result.stdout


@pytest.mark.skipif(POWERSHELL is None, reason="PowerShell is not available")
def test_powershell_help_lists_single_dash_parameters():
    result = _run([POWERSHELL, "-NoProfile", "-ExecutionPolicy", "Bypass",
                   "-File", str(PS_SCRIPT), "-Help"])
    assert result.returncode == 0, result.stderr
    for flag in ["-Port", "-NoBrowser", "-Dev", "-Help"]:
        assert flag in result.stdout


def test_powershell_avoids_readonly_host_variable():
    text = PS_SCRIPT.read_text(encoding="utf-8")
    assert '[Alias("Host")]' in text
    assert "$BindHost" in text
    # `$Host` is automatic/read-only and `$Host:` used to fail at parse time.
    assert "$Host:" not in text
    assert "[string]$Host " not in text


def test_wrappers_probe_by_binding_not_by_scanning():
    ps_text = PS_SCRIPT.read_text(encoding="utf-8")
    assert "Find-FreePort -BindHost" in ps_text
    assert "TryParse" in ps_text

    sh_text = SH_SCRIPT.read_text(encoding="utf-8")
    # `ss` is absent on macOS and only sees listening sockets.
    assert "ss -ltn" not in sh_text
    assert "socket.socket" in sh_text


@pytest.mark.skipif(os.name == "nt", reason="bash.exe on Windows is WSL, not the target shell")
def test_bash_help_lists_gnu_flags():
    bash = shutil.which("bash")
    if bash is None:
        pytest.skip("bash is not available")
    result = _run([bash, str(SH_SCRIPT), "--help"])
    assert result.returncode == 0, result.stderr
    for flag in ["--port", "--host", "--no-browser", "--dev", "--help"]:
        assert flag in result.stdout
