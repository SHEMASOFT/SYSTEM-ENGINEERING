"""
SE Installer Web - FastAPI + WebSocket backend for interactive installer.
"""
from __future__ import annotations

import asyncio
import json
import socket
import subprocess
import sys
from pathlib import Path
from typing import Any, Optional

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field

# Add parent paths for imports
REPO_ROOT = Path(__file__).resolve().parents[3]
SE_INSTALLER_ROOT = REPO_ROOT / "SE-INSTALLER"
SCRIPTS_ROOT = REPO_ROOT / "SCRIPTS"
# Must add SE-INSTALLER and SCRIPTS to path so modules are found
sys.path.insert(0, str(SE_INSTALLER_ROOT))
sys.path.insert(0, str(SCRIPTS_ROOT))
sys.path.insert(0, str(REPO_ROOT))

from se_installer.orchestrator import InstallerOrchestrator
from se_installer.components import get_all_components, get_recommended_components
from se_installer.models import InstallationPlan, ComponentType, InstallStatus, OSType
from se_installer_web.lifecycle import (
    SUPPORTED_RUNTIMES,
    build_doctor_command,
    build_setup_command,
    build_sync_command,
    build_update_command,
)


app = FastAPI(title="SE Installer Web", version="1.0.0")

# CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files (frontend)
STATIC_DIR = Path(__file__).parent.parent / "static"
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


# ---------- Models ----------
class InstallRequest(BaseModel):
    component_ids: list[str]
    runtimes: list[str] = ["opencode"]
    dry_run: bool = False
    force: bool = False
    skip_verification: bool = False
    create_shortcuts: bool = False


class AdapterGenerateRequest(BaseModel):
    runtimes: list[str] = ["opencode"]


class SetupRequest(BaseModel):
    project: str = "."
    harness: str = "auto"
    dry_run: bool = False
    check: bool = False
    explain: bool = False


class SyncRequest(BaseModel):
    project: str = "."
    dry_run: bool = False
    check: bool = False


class UpdateRequest(BaseModel):
    project: str = "."
    dry_run: bool = False
    check: bool = False
    force: bool = False


class UninstallRequest(BaseModel):
    interactive: bool = False
    all: bool = False
    include_untracked_se_mcps: bool = False
    remove_opencode_dir: bool = False
    purge_adapter: bool = False
    keep_opencode_jsonc: bool = False
    force: bool = False
    apply: bool = False
    dry_run: bool = True
    project: str = "."


class ConnectionManager:
    """Manages WebSocket connections for real-time updates."""

    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                pass


manager = ConnectionManager()

# Global state for installation tracking
current_installation: dict[str, Any] = {
    "running": False,
    "orchestrator": None,
    "task": None,
}


# ---------- Helper Functions ----------
def get_repo_root() -> Path:
    return REPO_ROOT


def get_se_cli() -> Path:
    return REPO_ROOT / "SCRIPTS" / "se.py"


def get_se_python() -> str:
    """Get the Python interpreter from the SE-INSTALLER venv."""
    venv_py = SE_INSTALLER_ROOT / ".venv" / "Scripts" / "python.exe"
    if venv_py.exists():
        return str(venv_py)
    return sys.executable


def build_uninstall_command(request: UninstallRequest) -> list[str]:
    """Argv for `se uninstall`, kept pure so the flag mapping is testable."""
    cmd = [get_se_python(), str(get_se_cli()), "uninstall", "--project", request.project]
    if request.interactive:
        cmd += ["-i"]
    if request.all:
        cmd += ["--all"]
    if request.include_untracked_se_mcps:
        cmd += ["--include-untracked-se-mcps"]
    if request.remove_opencode_dir:
        cmd += ["--remove-opencode-dir"]
    if request.purge_adapter:
        cmd += ["--purge-adapter"]
    if request.keep_opencode_jsonc:
        cmd += ["--keep-opencode-jsonc"]
    if request.force:
        cmd += ["--force"]
    if request.apply:
        cmd += ["--apply"]
    if request.dry_run:
        cmd += ["--dry-run"]
    return cmd


# ---------- API Routes ----------
@app.get("/")
async def root():
    """Serve the main HTML page."""
    index_file = STATIC_DIR / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    return HTMLResponse("<h1>SE Installer Web</h1><p>Frontend not built yet. Visit <a href='/static/index.html'>/static/index.html</a></p>")


@app.get("/api/components")
async def list_components():
    """List all available components with their status."""
    components = get_all_components()
    result = []
    for c in components:
        result.append({
            "id": c.id,
            "name": c.name,
            "description": c.description,
            "category": c.category,
            "component_type": c.component_type.value,
            "status": c.status.value,
            "installed_version": c.installed_version,
            "requires": c.requires,
            "recommended": c.recommended,
            "install_method": c.install_method,
            "homepage": c.homepage,
            "docs_url": c.docs_url,
        })
    return {"components": result}


@app.get("/api/status")
async def get_status():
    """Get current installation status."""
    components = get_all_components()
    installed = [c for c in components if c.status == InstallStatus.SUCCESS]
    pending = [c for c in components if c.status == InstallStatus.PENDING]
    failed = [c for c in components if c.status == InstallStatus.FAILED]

    return {
        "total": len(components),
        "installed": len(installed),
        "pending": len(pending),
        "failed": len(failed),
        "installing": current_installation.get("running", False),
        "installed_components": [{"id": c.id, "name": c.name, "version": c.installed_version} for c in installed],
    }


@app.post("/api/install")
async def install_components(request: InstallRequest):
    """Start installation of selected components."""
    if current_installation.get("running"):
        raise HTTPException(status_code=409, detail="Installation already in progress")

    # Create plan
    plan = InstallationPlan()
    plan.dry_run = request.dry_run
    plan.force_reinstall = request.force
    plan.skip_verification = request.skip_verification
    plan.create_shortcuts = request.create_shortcuts

    orchestrator = InstallerOrchestrator(plan=plan, dry_run=request.dry_run)
    orchestrator.prepare_plan(request.component_ids, request.runtimes)

    # Store for progress tracking
    current_installation["running"] = True
    current_installation["orchestrator"] = orchestrator

    # Run in background
    async def run_installation():
        try:
            # Use the orchestrator with a progress callback
            def progress_cb(event: str, data: dict):
                asyncio.run_coroutine_threadsafe(
                    manager.broadcast({"event": event, "data": data}),
                    asyncio.get_event_loop()
                )

            # Create new orchestrator with callback
            orch = InstallerOrchestrator(plan=plan, dry_run=request.dry_run, progress_callback=progress_cb)
            orch.prepare_plan(request.component_ids, request.runtimes)
            success = orch.run_installation()

            # Broadcast completion
            await manager.broadcast({
                "event": "completed",
                "data": {"success": success, "summary": orch.get_summary()}
            })
        except Exception as e:
            await manager.broadcast({"event": "error", "data": {"message": str(e)}})
        finally:
            current_installation["running"] = False
            current_installation["orchestrator"] = None

    current_installation["task"] = asyncio.create_task(run_installation())

    return {"status": "started", "components": request.component_ids, "dry_run": request.dry_run}


@app.post("/api/uninstall")
async def uninstall_components(request: UninstallRequest):
    """Run uninstall/purge of SE artifacts."""
    cmd = build_uninstall_command(request)

    # Run in background and stream output
    async def run_uninstall():
        await manager.broadcast({"event": "started", "data": {"command": " ".join(cmd)}})
        try:
            proc = await asyncio.create_subprocess_exec(
                *cmd,
                cwd=str(request.project),
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.STDOUT,
            )
            async for line in proc.stdout:
                await manager.broadcast({"event": "output", "data": {"line": line.decode().rstrip()}})
            await proc.wait()
            await manager.broadcast({"event": "completed", "data": {"exit_code": proc.returncode}})
        except Exception as e:
            await manager.broadcast({"event": "error", "data": {"message": str(e)}})

    asyncio.create_task(run_uninstall())
    return {"status": "started", "command": " ".join(cmd)}


@app.post("/api/adapter/generate")
async def generate_adapter(request: AdapterGenerateRequest):
    """Generate adapters for specified runtimes."""
    se_cli = get_se_cli()
    py = get_se_python()

    async def run_generate():
        await manager.broadcast({"event": "started", "data": {"command": "adapter generate"}})
        try:
            for rt in request.runtimes:
                await manager.broadcast({"event": "output", "data": {"line": f"Generating adapter for {rt}..."}})
                proc = await asyncio.create_subprocess_exec(
                    py, str(se_cli), "adapter", rt,
                    cwd=str(REPO_ROOT),
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.STDOUT,
                )
                async for line in proc.stdout:
                    await manager.broadcast({"event": "output", "data": {"line": line.decode().rstrip()}})
                await proc.wait()
            await manager.broadcast({"event": "completed", "data": {"exit_code": 0}})
        except Exception as e:
            await manager.broadcast({"event": "error", "data": {"message": str(e)}})

    asyncio.create_task(run_generate())
    return {"status": "started", "runtimes": request.runtimes}


@app.post("/api/adapter/remove")
async def remove_adapter():
    """Remove generated OpenCode adapter (.opencode/)."""
    opencode_dir = REPO_ROOT / ".opencode"
    if opencode_dir.exists():
        import shutil
        shutil.rmtree(opencode_dir)
        return {"status": "removed", "path": str(opencode_dir)}
    return {"status": "not_found", "path": str(opencode_dir)}


@app.get("/api/runtimes")
async def list_runtimes():
    """List all official SE runtime targets (including Antigravity)."""
    return {"runtimes": list(SUPPORTED_RUNTIMES)}


def _run_cli_sync(cmd: list[str]) -> dict[str, Any]:
    proc = subprocess.run(
        cmd,
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=False,
    )
    return {
        "returncode": proc.returncode,
        "ok": proc.returncode == 0,
        "command": cmd,
        "stdout": proc.stdout,
        "stderr": proc.stderr,
    }


@app.post("/api/setup")
async def run_web_setup(request: SetupRequest):
    """Run unified one-command `se setup` (install + adapter + doctor)."""
    cmd = build_setup_command(
        get_se_python(),
        get_se_cli(),
        project=request.project,
        harness=request.harness,
        dry_run=request.dry_run,
        check=request.check,
        explain=request.explain,
    )
    return _run_cli_sync(cmd)


@app.post("/api/sync")
async def run_web_sync(request: SyncRequest):
    """Run `se sync` to synchronize workspace and runtime adapters."""
    cmd = build_sync_command(
        get_se_python(),
        get_se_cli(),
        project=request.project,
        dry_run=request.dry_run,
        check=request.check,
    )
    return _run_cli_sync(cmd)


@app.post("/api/update")
async def run_web_update(request: UpdateRequest):
    """Run `se update` to check or apply System Engineering updates."""
    cmd = build_update_command(
        get_se_python(),
        get_se_cli(),
        project=request.project,
        dry_run=request.dry_run,
        check=request.check,
        force=request.force,
    )
    return _run_cli_sync(cmd)


@app.get("/api/doctor")
async def run_web_doctor():
    """Run read-only `se doctor --json` diagnostics."""
    cmd = build_doctor_command(get_se_python(), get_se_cli(), as_json=True)
    result = _run_cli_sync(cmd)
    try:
        result["report"] = json.loads(result["stdout"])
    except json.JSONDecodeError:
        result["report"] = None
    return result


# ---------- WebSocket ----------
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    # Handle WebSocket CORS - accept all origins for local development
    origin = websocket.headers.get("origin")
    if origin:
        # For local development, accept all origins
        # In production, you'd validate against allowed origins
        pass
    
    await manager.connect(websocket)
    try:
        # Send initial status
        await websocket.send_json({"event": "connected", "data": await get_status()})
        while True:
            # Keep connection alive, listen for client messages
            msg = await websocket.receive_text()
            try:
                data = json.loads(msg)
                if data.get("type") == "ping":
                    await websocket.send_json({"event": "pong"})
            except json.JSONDecodeError:
                pass
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception:
        manager.disconnect(websocket)


# ---------- Model Selection API ----------
@app.get("/api/models")
async def get_models():
    """Get current model selection state, agent roster, and known model catalogue."""
    from se_installer.model_step import describe_selection, list_agents
    from se_installer.model_registry import MODEL_REGISTRY
    
    repo_root = get_repo_root()
    
    # Current selection
    selection = describe_selection(repo_root)
    
    # Agent roster
    roster = list_agents(repo_root)
    
    # Model catalogue
    catalogue = {}
    for model in MODEL_REGISTRY.models.values():
        if model.provider not in catalogue:
            catalogue[model.provider] = []
        catalogue[model.provider].append({
            "id": model.id,
            "name": model.name,
            "capabilities": [c.value for c in model.capabilities],
            "is_free": model.is_free,
            "context_window": model.context_window,
        })
    
    return {
        "selection": selection,
        "roster": roster,
        "catalogue": catalogue,
    }


class ModelApplyRequest(BaseModel):
    """One answer to the MODEL SELECTION step.

    ``global`` and ``agents`` are the model specs; an empty body means "clear",
    ``skip`` means "write nothing". Unknown fields are rejected so a typo does
    not look like an answer nobody applied.
    """

    model_config = ConfigDict(populate_by_name=True, extra="forbid")

    global_model: Optional[str] = Field(default=None, alias="global")
    agents: dict[str, Optional[str]] = Field(default_factory=dict)
    skip: bool = False


@app.post("/api/models")
async def apply_models(request: Optional[ModelApplyRequest] = None):
    """Apply a model selection from the web UI."""
    from se_installer.model_step import apply_selection, list_agents
    
    repo_root = get_repo_root()
    
    payload = request or ModelApplyRequest()
    skip = payload.skip
    global_spec = payload.global_model
    agents = payload.agents or {}
    
    if skip:
        return {
            "status": "cleared",
            "written": False,
            "errors": [],
            "adapters": [],
            "runtimes_refreshed": [],
            "message": "Model selection cleared by user",
        }
    
    # Validate roster
    roster = list_agents(repo_root)
    for agent_name in agents.keys():
        if agent_name not in roster:
            raise HTTPException(status_code=400, detail=f"Unknown agent: {agent_name}")
        spec = agents[agent_name]
        if spec and "/" not in spec:
            raise HTTPException(status_code=400, detail=f"Agent model for {agent_name} must be provider/model format")
    
    # Apply selection directly via model_step.apply_selection
    report = apply_selection(
        repo_root,
        global_spec=global_spec,
        agents=agents,
        skip=False,
        save=True,
        runtimes=["opencode"],
    )
    
    return {
        "status": report.get("status", "failed"),
        "written": report.get("written", False),
        "errors": report.get("errors", []),
        "adapters": report.get("adapters", []),
        "runtimes_refreshed": report.get("runtimes_refreshed", []),
        "selection": {
            "global": report.get("selection", {}).get("global_model"),
            "agents": {k: v.to_dict() for k, v in report.get("selection", {}).get("agents", {}).items()},
        },
    }


if __name__ == "__main__":
    # `python main.py --host ... --port ...` is what the wrappers invoke: honour
    # the same CLI surface as the `se-installer-web` entry point.
    main()


# ---------- Port selection (T31) ----------
DEFAULT_PORT = 8765
PORT_ATTEMPTS = 20


def probe_free_port(host: str, start: int = DEFAULT_PORT, attempts: int = PORT_ATTEMPTS) -> int:
    """Return the first port in ``start..start+attempts-1`` that binds on ``host``.

    Binding is the only meaningful check: a listening-socket scan (`ss`, netstat)
    misses sockets that are bound but not yet listening, and `ss` does not exist
    on macOS. The port is released right away, so callers must still tolerate a
    lost race -- that is what `run_with_port_retry` is for.
    """
    for port in range(start, start + attempts):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                sock.bind((host, port))
            return port
        except OSError:
            continue
    raise RuntimeError(f"no free port in range {start}-{start + attempts - 1} on {host}")


def _port_occupied(host: str, port: int) -> bool:
    """True when ``host:port`` cannot be bound right now."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.bind((host, port))
        return False
    except OSError:
        return True


def run_with_port_retry(target, options: dict[str, Any], runner=None, attempts: int = PORT_ATTEMPTS):
    """Run uvicorn, moving to the next port if the bind loses the race.

    A pre-check can never close the TOCTOU window, so the real bind decides:
    when startup fails and the port really is taken, we retry on the next one
    instead of dying with a raw traceback. Any other failure is re-raised.
    """
    import uvicorn

    runner = runner or uvicorn.run
    port = options["port"]
    for _ in range(attempts):
        try:
            return runner(target, log_level="info", **{**options, "port": port})
        except (OSError, SystemExit):
            if not _port_occupied(options["host"], port):
                raise  # not a bind conflict: surface the original failure
            port += 1
    raise RuntimeError(f"could not bind {options['host']} after {attempts} attempts")


def parse_args(argv: list[str]) -> dict[str, Any]:
    """Parse the small CLI surface of `se-installer-web`.

    Only `--host`, `--port` and `--reload` are honoured; anything else is
    ignored, exactly as before. `--port 0` asks for a free port on `--host`.
    Kept pure so the mapping is testable.
    """
    host = "127.0.0.1"
    port = DEFAULT_PORT
    reload = False
    i = 0
    while i < len(argv):
        if argv[i] == "--host" and i + 1 < len(argv):
            host = argv[i + 1]
            i += 2
        elif argv[i] == "--port" and i + 1 < len(argv):
            port = int(argv[i + 1])
            i += 2
        elif argv[i] == "--reload":
            reload = True
            i += 1
        else:
            i += 1
    return {"host": host, "port": port, "reload": reload}


def main():
    """Entry point for `se-installer-web` command."""
    import uvicorn

    options = parse_args(sys.argv[1:])
    if options["port"] == 0:
        options["port"] = probe_free_port(options["host"])
    # uvicorn needs an import string for --reload; the app object is fine otherwise.
    target = "se_installer_web.main:app" if options["reload"] else app
    print(f"[se-installer-web] http://{options['host']}:{options['port']}", flush=True)
    run_with_port_retry(target, options, runner=uvicorn.run)















