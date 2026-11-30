"""Tests for the SE Installer Web backend (T29).

Nothing here installs anything: the orchestrator and every subprocess are
replaced by fakes, so the tests only pin the HTTP surface and the argv the
backend builds for the real CLI.
"""
from __future__ import annotations

import errno
import socket
import sys
import time
from pathlib import Path

import pytest
from fastapi.routing import APIRoute
from fastapi.testclient import TestClient

WEB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WEB_ROOT))

from se_installer_web import main as web  # noqa: E402
from se_installer import model_step  # noqa: E402


@pytest.fixture()
def client():
    web.current_installation["running"] = False
    web.current_installation["orchestrator"] = None
    return TestClient(web.app)


def _wait_for(predicate, timeout=5.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if predicate():
            return True
        time.sleep(0.02)
    return predicate()


# ---------- Read-only surface ----------


def test_components_and_status(client):
    components = client.get("/api/components")
    assert components.status_code == 200
    payload = components.json()["components"]
    assert len(payload) == 13
    ids = [c["id"] for c in payload]
    assert len(set(ids)) == len(ids)

    status = client.get("/api/status")
    assert status.status_code == 200
    body = status.json()
    assert body["total"] == len(payload)
    assert body["installing"] is False


def test_no_duplicate_routes():
    seen = [
        (route.path, method)
        for route in web.app.routes
        if isinstance(route, APIRoute)
        for method in route.methods
    ]
    assert len(seen) == len(set(seen)), "duplicated route registrations"


# ---------- Install ----------


class _FakeOrchestrator:
    instances = []

    def __init__(self, plan=None, dry_run=False, progress_callback=None):
        self.plan = plan
        self.dry_run = dry_run
        self.progress_callback = progress_callback
        self.prepared = None
        self.ran = False
        _FakeOrchestrator.instances.append(self)

    def prepare_plan(self, component_ids, runtimes):
        self.prepared = (list(component_ids), list(runtimes))

    def run_installation(self):
        self.ran = True
        return True

    def get_summary(self):
        return {"total": 0}


def test_install_dry_run_uses_orchestrator(client, monkeypatch):
    _FakeOrchestrator.instances = []
    monkeypatch.setattr(web, "InstallerOrchestrator", _FakeOrchestrator)

    response = client.post(
        "/api/install",
        json={"component_ids": ["context7"], "runtimes": ["opencode"], "dry_run": True},
    )
    assert response.status_code == 200
    assert response.json()["status"] == "started"
    assert _wait_for(lambda: not web.current_installation["running"])
    assert any(
        inst.prepared == (["context7"], ["opencode"]) and inst.ran
        for inst in _FakeOrchestrator.instances
    )


def test_install_conflict_returns_409(client):
    web.current_installation["running"] = True
    try:
        response = client.post("/api/install", json={"component_ids": ["context7"]})
        assert response.status_code == 409
    finally:
        web.current_installation["running"] = False


# ---------- Uninstall command ----------


def test_uninstall_command_maps_every_flag(monkeypatch):
    monkeypatch.setattr(web, "get_se_python", lambda: "py")
    monkeypatch.setattr(web, "get_se_cli", lambda: Path("se.py"))

    request = web.UninstallRequest(
        interactive=True,
        all=True,
        include_untracked_se_mcps=True,
        remove_opencode_dir=True,
        purge_adapter=True,
        keep_opencode_jsonc=True,
        force=True,
        apply=True,
        dry_run=False,
        project="PROJECTS/demo",
    )
    cmd = web.build_uninstall_command(request)
    assert cmd[:5] == ["py", "se.py", "uninstall", "--project", "PROJECTS/demo"]
    for flag in [
        "-i",
        "--all",
        "--include-untracked-se-mcps",
        "--remove-opencode-dir",
        "--purge-adapter",
        "--keep-opencode-jsonc",
        "--force",
        "--apply",
    ]:
        assert flag in cmd
    assert "--dry-run" not in cmd

    default_cmd = web.build_uninstall_command(web.UninstallRequest())
    assert "--dry-run" in default_cmd
    assert "--apply" not in default_cmd


# ---------- Subprocess-backed endpoints ----------


class _FakeStdout:
    def __init__(self, lines):
        self._lines = list(lines)

    def __aiter__(self):
        return self

    async def __anext__(self):
        if not self._lines:
            raise StopAsyncIteration
        return self._lines.pop(0)


class _FakeProc:
    def __init__(self):
        self.stdout = _FakeStdout([b"ok\n"])
        self.returncode = 0

    async def wait(self):
        return 0


def _fake_exec(calls):
    async def _exec(*cmd, **kwargs):
        calls.append((cmd, kwargs))
        return _FakeProc()

    return _exec


def test_uninstall_endpoint_runs_in_project(client, monkeypatch):
    calls = []
    monkeypatch.setattr(web.asyncio, "create_subprocess_exec", _fake_exec(calls))
    monkeypatch.setattr(web, "get_se_python", lambda: "py")

    response = client.post("/api/uninstall", json={"project": ".", "all": True})
    assert response.status_code == 200
    assert _wait_for(lambda: len(calls) == 1)
    cmd, kwargs = calls[0]
    assert "uninstall" in cmd
    assert "--all" in cmd
    assert kwargs["cwd"] == "."


def test_adapter_generate_invokes_cli_per_runtime(client, monkeypatch):
    calls = []
    monkeypatch.setattr(web.asyncio, "create_subprocess_exec", _fake_exec(calls))
    monkeypatch.setattr(web, "get_se_python", lambda: "py")

    response = client.post("/api/adapter/generate", json={"runtimes": ["opencode", "codex"]})
    assert response.status_code == 200
    assert response.json()["runtimes"] == ["opencode", "codex"]
    assert _wait_for(lambda: len(calls) == 2)
    for (_, kwargs), runtime in zip(calls, ["opencode", "codex"]):
        assert kwargs["cwd"] == str(web.REPO_ROOT)
    assert [call[0][call[0].index("adapter") + 1] for call in calls] == ["opencode", "codex"]


def test_adapter_remove_only_touches_generated_layer(client, monkeypatch, tmp_path):
    monkeypatch.setattr(web, "REPO_ROOT", tmp_path)
    generated = tmp_path / ".opencode"
    generated.mkdir()
    (generated / "agents").mkdir()

    first = client.post("/api/adapter/remove")
    assert first.status_code == 200
    assert first.json()["status"] == "removed"
    assert not generated.exists()

    second = client.post("/api/adapter/remove")
    assert second.json()["status"] == "not_found"


# ---------- Model selection ----------


def test_models_skip_writes_nothing(client, monkeypatch):
    def _fail(*args, **kwargs):
        raise AssertionError("apply_selection must not run when skip=true")

    monkeypatch.setattr(model_step, "apply_selection", _fail)
    response = client.post("/api/models", json={"skip": True})
    assert response.status_code == 200
    assert response.json()["written"] is False


def test_models_rejects_unknown_fields(client):
    response = client.post("/api/models", json={"skip": True, "bogus": 1})
    assert response.status_code == 422


def test_models_validates_roster_and_spec_format(client, monkeypatch):
    monkeypatch.setattr(model_step, "list_agents", lambda root: ["agent-a"])

    unknown = client.post("/api/models", json={"agents": {"ghost": "openai/gpt-4o"}})
    assert unknown.status_code == 400

    bad_spec = client.post("/api/models", json={"agents": {"agent-a": "gpt-4o"}})
    assert bad_spec.status_code == 400


def test_models_success_delegates_to_model_step(client, monkeypatch):
    captured = {}

    def _fake_apply(root, **kwargs):
        captured.update(kwargs)
        return {
            "status": "configured",
            "written": True,
            "errors": [],
            "adapters": [],
            "runtimes_refreshed": ["opencode"],
            "selection": {"global_model": "openai/gpt-4o", "agents": {}},
        }

    monkeypatch.setattr(model_step, "list_agents", lambda root: ["agent-a"])
    monkeypatch.setattr(model_step, "apply_selection", _fake_apply)

    response = client.post(
        "/api/models",
        json={"global": "openai/gpt-4o", "agents": {"agent-a": "openai/gpt-4o-mini"}},
    )
    assert response.status_code == 200
    assert response.json()["written"] is True
    assert captured["global_spec"] == "openai/gpt-4o"
    assert captured["agents"] == {"agent-a": "openai/gpt-4o-mini"}
    assert captured["save"] is True


# ---------- CLI entry point ----------


def test_parse_args_surface():
    assert web.parse_args([]) == {"host": "127.0.0.1", "port": 8765, "reload": False}
    assert web.parse_args(["--host", "0.0.0.0", "--port", "9000"]) == {
        "host": "0.0.0.0",
        "port": 9000,
        "reload": False,
    }
    # Unknown flags are ignored, exactly as before (documented limitation).
    assert web.parse_args(["--dev", "--all"])["port"] == 8765
    assert web.parse_args(["--reload"])["reload"] is True


def test_main_uses_import_string_only_for_reload(monkeypatch):
    calls = []

    def _fake_run(target, **kwargs):
        calls.append((target, kwargs))

    monkeypatch.setattr("uvicorn.run", _fake_run)
    monkeypatch.setattr(sys, "argv", ["se-installer-web", "--port", "9000"])
    web.main()
    monkeypatch.setattr(sys, "argv", ["se-installer-web", "--reload"])
    web.main()

    assert calls[0][0] is web.app
    assert calls[0][1]["port"] == 9000
    assert calls[1][0] == "se_installer_web.main:app"
    assert calls[1][1]["reload"] is True


# ---------- Port selection (T31) ----------


def test_probe_free_port_skips_occupied():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
        assert web.probe_free_port("127.0.0.1", port, attempts=3) != port


def test_probe_free_port_exhausts_range():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
        with pytest.raises(RuntimeError):
            web.probe_free_port("127.0.0.1", port, attempts=1)


def test_run_with_port_retry_advances_past_occupied_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
        calls = []

        def runner(target, **kwargs):
            calls.append(kwargs["port"])
            if kwargs["port"] == port:
                raise OSError(errno.EADDRINUSE, "address already in use")
            return "ok"

        result = web.run_with_port_retry(
            web.app,
            {"host": "127.0.0.1", "port": port, "reload": False},
            runner=runner,
        )
        assert result == "ok"
        assert calls == [port, port + 1]


def test_run_with_port_retry_reraises_unrelated_failures():
    def runner(target, **kwargs):
        raise ValueError("boom")

    with pytest.raises(ValueError):
        web.run_with_port_retry(
            web.app,
            {"host": "127.0.0.1", "port": 0, "reload": False},
            runner=runner,
        )


def test_main_auto_selects_a_port(monkeypatch, capsys):
    captured = {}

    def fake_run(target, options, runner=None):
        captured.update(options)
        return 0

    monkeypatch.setattr(web, "run_with_port_retry", fake_run)
    monkeypatch.setattr(sys, "argv", ["se-installer-web", "--port", "0"])
    web.main()

    assert captured["port"] != 0
    assert "http://127.0.0.1:" in capsys.readouterr().out
