"""Multi-user remote collaboration primitives for SYSTEM-ENGINEERING (v0.15.0 / Phase B).

Provides:
1. Portable actor identity resolution (``actor_id``, ``harness``, ``session_origin``).
2. Optimistic cooperative leases (``<project>/.se/leases.json``) with TTL expiration
   and fail-closed conflict detection across concurrent developers/agents.
3. Personal vs. team memory separation (``<project>/.se/local-memory.jsonl`` with
   explicit PR-governed promotion candidates).
4. Declarative RBAC policy evaluation for remote ``SE-CONSOLE`` actions.
"""

from __future__ import annotations

import json
import os
import re
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from .paths import write_json_atomic

_ACTOR_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._@\-]{0,63}$")
_RESOURCE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/\-]{0,127}$")

DEFAULT_LEASE_TTL_SECONDS = 1800

ROLE_ALLOWED_ACTIONS: Dict[str, frozenset[str]] = {
    "viewer": frozenset(),
    "approver": frozenset({"transition.attest"}),
    "operator": frozenset({"run.checkpoint", "run.close", "transition.attest"}),
}


def _utc_iso(ts: Optional[float] = None) -> str:
    dt = datetime.fromtimestamp(ts if ts is not None else time.time(), tz=timezone.utc)
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def resolve_actor_identity(
    *,
    actor_id: Optional[str] = None,
    harness: Optional[str] = None,
    session_origin: Optional[str] = None,
) -> Dict[str, str]:
    """Resolve a portable, host-path-free actor identity for audit & collaboration."""
    raw_actor = (
        actor_id
        or os.environ.get("SE_ACTOR")
        or os.environ.get("GITHUB_ACTOR")
        or "local-operator"
    ).strip()
    if not _ACTOR_RE.match(raw_actor):
        raise ValueError(f"Invalid actor_id: {raw_actor!r}")

    raw_harness = (harness or os.environ.get("SE_HARNESS") or "cli").strip().lower()
    raw_origin = (
        session_origin
        or os.environ.get("SE_SESSION_ORIGIN")
        or ("remote" if os.environ.get("SSH_CONNECTION") or os.environ.get("GITHUB_ACTIONS") else "local")
    ).strip().lower()
    if raw_origin not in {"local", "remote"}:
        raw_origin = "remote"

    return {
        "actor_id": raw_actor,
        "harness": raw_harness or "cli",
        "session_origin": raw_origin,
    }


def _leases_path(project_dir: Path | str) -> Path:
    return Path(project_dir).resolve() / ".se" / "leases.json"


def _load_leases_store(project_dir: Path | str, *, now_ts: Optional[float] = None) -> Dict[str, Any]:
    path = _leases_path(project_dir)
    now = now_ts if now_ts is not None else time.time()
    if not path.is_file():
        return {"schema": "se.leases/1", "leases": {}}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {"schema": "se.leases/1", "leases": {}}
    leases = data.get("leases") if isinstance(data, dict) else {}
    if not isinstance(leases, dict):
        leases = {}
    # Prune expired leases deterministically
    active = {
        rid: entry
        for rid, entry in leases.items()
        if isinstance(entry, dict) and float(entry.get("expires_at_epoch", 0)) > now
    }
    return {"schema": "se.leases/1", "leases": active}


def _save_leases_store(project_dir: Path | str, store: Dict[str, Any]) -> Path:
    path = _leases_path(project_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    write_json_atomic(path, store)
    return path


def list_leases(project_dir: Path | str, *, now_ts: Optional[float] = None) -> List[Dict[str, Any]]:
    """Return all currently active (non-expired) leases for ``project_dir``."""
    store = _load_leases_store(project_dir, now_ts=now_ts)
    return [store["leases"][k] for k in sorted(store["leases"].keys())]


def check_lease_conflict(
    project_dir: Path | str,
    resource_id: str,
    actor_id: str,
    *,
    now_ts: Optional[float] = None,
) -> Optional[Dict[str, Any]]:
    """Return the active lease dict if another actor holds ``resource_id``, else None."""
    store = _load_leases_store(project_dir, now_ts=now_ts)
    existing = store["leases"].get(resource_id)
    if existing and existing.get("actor_id") != actor_id:
        return existing
    return None


def acquire_lease(
    project_dir: Path | str,
    resource_id: str,
    *,
    actor_id: Optional[str] = None,
    harness: Optional[str] = None,
    session_origin: Optional[str] = None,
    ttl_seconds: int = DEFAULT_LEASE_TTL_SECONDS,
    note: str = "",
    now_ts: Optional[float] = None,
) -> Dict[str, Any]:
    """Acquire or renew an optimistic cooperative lease fail-closed on conflict."""
    res = str(resource_id or "").strip()
    if not _RESOURCE_RE.match(res):
        raise ValueError(f"Invalid resource_id: {resource_id!r}")
    ttl = max(30, min(int(ttl_seconds), 86400))
    now = now_ts if now_ts is not None else time.time()
    identity = resolve_actor_identity(actor_id=actor_id, harness=harness, session_origin=session_origin)

    store = _load_leases_store(project_dir, now_ts=now)
    existing = store["leases"].get(res)
    if existing and existing.get("actor_id") != identity["actor_id"]:
        return {
            "status": "CONFLICT",
            "resource_id": res,
            "held_by": existing,
            "requested_by": identity,
        }

    lease = {
        "resource_id": res,
        "lease_id": existing.get("lease_id") if existing else f"LSE-{uuid.uuid4().hex[:8].upper()}",
        "actor_id": identity["actor_id"],
        "harness": identity["harness"],
        "session_origin": identity["session_origin"],
        "acquired_at": existing.get("acquired_at") if existing else _utc_iso(now),
        "updated_at": _utc_iso(now),
        "expires_at": _utc_iso(now + ttl),
        "expires_at_epoch": now + ttl,
        "ttl_seconds": ttl,
        "note": str(note or "")[:240],
    }
    store["leases"][res] = lease
    _save_leases_store(project_dir, store)
    return {
        "status": "RENEWED" if existing else "ACQUIRED",
        "lease": lease,
    }


def release_lease(
    project_dir: Path | str,
    resource_id: str,
    *,
    actor_id: Optional[str] = None,
    force: bool = False,
    now_ts: Optional[float] = None,
) -> Dict[str, Any]:
    """Release an active lease; refuses non-owner release unless ``force=True``."""
    res = str(resource_id or "").strip()
    identity = resolve_actor_identity(actor_id=actor_id)
    store = _load_leases_store(project_dir, now_ts=now_ts)
    existing = store["leases"].get(res)
    if not existing:
        return {"status": "NOT_FOUND", "resource_id": res}
    if existing.get("actor_id") != identity["actor_id"] and not force:
        return {
            "status": "DENIED",
            "resource_id": res,
            "held_by": existing.get("actor_id"),
            "requested_by": identity["actor_id"],
        }
    store["leases"].pop(res, None)
    _save_leases_store(project_dir, store)
    return {
        "status": "RELEASED",
        "resource_id": res,
        "forced": bool(force and existing.get("actor_id") != identity["actor_id"]),
        "released_by": identity["actor_id"],
    }


# ---------- Personal vs. Team Memory Separation ----------

def _personal_memory_path(project_dir: Path | str) -> Path:
    return Path(project_dir).resolve() / ".se" / "local-memory.jsonl"


def write_personal_memory(
    project_dir: Path | str,
    *,
    kind: str,
    summary: str,
    tags: Optional[List[str]] = None,
    actor_id: Optional[str] = None,
    harness: Optional[str] = None,
) -> Dict[str, Any]:
    """Append a developer-local memory entry to ``.se/local-memory.jsonl`` (never Git-tracked)."""
    identity = resolve_actor_identity(actor_id=actor_id, harness=harness)
    entry = {
        "memory_id": f"PMEM-{uuid.uuid4().hex[:8].upper()}",
        "scope": "personal",
        "kind": str(kind or "NOTE").upper(),
        "summary": str(summary or "").strip(),
        "tags": sorted({str(t).strip().lower() for t in (tags or []) if str(t).strip()}),
        "actor_id": identity["actor_id"],
        "harness": identity["harness"],
        "created_at": _utc_iso(),
    }
    path = _personal_memory_path(project_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def list_personal_memory(project_dir: Path | str) -> List[Dict[str, Any]]:
    """Read developer-local memory entries from ``.se/local-memory.jsonl``."""
    path = _personal_memory_path(project_dir)
    if not path.is_file():
        return []
    entries: List[Dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
            if isinstance(obj, dict):
                entries.append(obj)
        except json.JSONDecodeError:
            continue
    return entries


def promote_personal_to_team(
    project_dir: Path | str,
    memory_id: str,
    *,
    actor_id: Optional[str] = None,
) -> Dict[str, Any]:
    """Create a Git-governed team promotion candidate from a personal memory entry."""
    identity = resolve_actor_identity(actor_id=actor_id)
    for item in list_personal_memory(project_dir):
        if item.get("memory_id") == memory_id:
            return {
                "schema": "se.memory-promotion/1",
                "status": "CANDIDATE",
                "target_scope": "team",
                "review_required": True,
                "source_memory_id": memory_id,
                "kind": item.get("kind", "NOTE"),
                "summary": item.get("summary", ""),
                "tags": item.get("tags", []),
                "authored_by": item.get("actor_id"),
                "promoted_by": identity["actor_id"],
                "promoted_at": _utc_iso(),
            }
    raise ValueError(f"Personal memory entry not found: {memory_id}")


# ---------- Remote SE-CONSOLE RBAC Policy ----------

def evaluate_console_rbac(role: Optional[str], action: str) -> Dict[str, Any]:
    """Fail-closed RBAC check for remote SE-CONSOLE action delegation."""
    norm_role = (role or "operator").strip().lower()
    allowed = ROLE_ALLOWED_ACTIONS.get(norm_role)
    if allowed is None:
        return {
            "allowed": False,
            "role": norm_role,
            "action": action,
            "reason": f"unknown role {norm_role!r}",
        }
    if action not in allowed:
        return {
            "allowed": False,
            "role": norm_role,
            "action": action,
            "reason": f"role {norm_role!r} is not authorized for action {action!r}",
        }
    return {
        "allowed": True,
        "role": norm_role,
        "action": action,
        "reason": "authorized",
    }


# ---------- Signed Multi-User Tokens (HMAC-SHA256) ----------

def _b64url_encode(raw: bytes) -> str:
    import base64

    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def _b64url_decode(encoded: str) -> bytes:
    import base64

    pad = "=" * ((4 - len(encoded) % 4) % 4)
    return base64.urlsafe_b64decode((encoded + pad).encode("ascii"))


def issue_user_token(
    *,
    actor_id: str,
    role: str,
    secret: str,
    harness: str = "remote-web",
    ttl_seconds: int = 86400,
    now_ts: Optional[float] = None,
) -> str:
    """Issue an HMAC-SHA256 signed user token binding ``actor_id`` and ``role``."""
    import hashlib
    import hmac

    if not secret or len(secret) < 16:
        raise ValueError("Signing secret must be at least 16 characters")
    ident = resolve_actor_identity(actor_id=actor_id, harness=harness, session_origin="remote")
    norm_role = str(role or "").strip().lower()
    if norm_role not in ROLE_ALLOWED_ACTIONS:
        raise ValueError(f"Unknown RBAC role: {role!r}")

    now = int(now_ts if now_ts is not None else time.time())
    ttl = max(60, min(int(ttl_seconds), 86400 * 30))
    payload = {
        "v": 1,
        "actor_id": ident["actor_id"],
        "role": norm_role,
        "harness": ident["harness"],
        "iat": now,
        "exp": now + ttl,
    }
    body = _b64url_encode(json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8"))
    sig = hmac.new(secret.encode("utf-8"), body.encode("ascii"), hashlib.sha256).digest()
    return f"{body}.{_b64url_encode(sig)}"


def verify_user_token(
    token: str,
    *,
    secret: str,
    now_ts: Optional[float] = None,
) -> Dict[str, Any]:
    """Verify an HMAC-SHA256 user token fail-closed (signature, expiry, and role)."""
    import hashlib
    import hmac

    if not token or not secret or "." not in token:
        return {"valid": False, "reason": "malformed token or missing secret"}
    parts = token.strip().split(".")
    if len(parts) != 2:
        return {"valid": False, "reason": "malformed token segments"}
    body, sig_b64 = parts
    expected_sig = _b64url_encode(
        hmac.new(secret.encode("utf-8"), body.encode("ascii"), hashlib.sha256).digest()
    )
    if not hmac.compare_digest(sig_b64, expected_sig):
        return {"valid": False, "reason": "invalid token signature"}

    try:
        payload = json.loads(_b64url_decode(body).decode("utf-8"))
    except Exception:
        return {"valid": False, "reason": "unreadable token payload"}
    if not isinstance(payload, dict):
        return {"valid": False, "reason": "invalid token payload type"}

    now = float(now_ts if now_ts is not None else time.time())
    if float(payload.get("exp", 0)) <= now:
        return {"valid": False, "reason": "token expired"}

    role = str(payload.get("role") or "").strip().lower()
    actor = str(payload.get("actor_id") or "").strip()
    if role not in ROLE_ALLOWED_ACTIONS or not _ACTOR_RE.match(actor):
        return {"valid": False, "reason": "invalid actor or role claim"}

    return {
        "valid": True,
        "actor_id": actor,
        "role": role,
        "harness": str(payload.get("harness") or "remote-web"),
        "exp": int(payload["exp"]),
    }


# ---------- Remote Multi-Developer Lease Store Merge & Sync ----------

def merge_lease_stores(
    local_store: Dict[str, Any],
    remote_store: Dict[str, Any],
    *,
    now_ts: Optional[float] = None,
) -> Dict[str, Any]:
    """Deterministically merge local and remote lease stores, flagging cross-actor conflicts."""
    now = now_ts if now_ts is not None else time.time()

    def _active(store: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
        raw = store.get("leases") if isinstance(store, dict) else {}
        if not isinstance(raw, dict):
            return {}
        return {
            rid: entry
            for rid, entry in raw.items()
            if isinstance(entry, dict) and float(entry.get("expires_at_epoch", 0)) > now
        }

    loc = _active(local_store)
    rem = _active(remote_store)
    merged: Dict[str, Dict[str, Any]] = {}
    conflicts: List[Dict[str, Any]] = []

    for rid in sorted(set(loc.keys()) | set(rem.keys())):
        a = loc.get(rid)
        b = rem.get(rid)
        if a and not b:
            merged[rid] = a
        elif b and not a:
            merged[rid] = b
        elif a and b:
            if a.get("actor_id") == b.get("actor_id"):
                merged[rid] = a if float(a.get("expires_at_epoch", 0)) >= float(b.get("expires_at_epoch", 0)) else b
            else:
                # Deterministic winner: earlier acquired_at keeps lock, conflict surfaced fail-closed
                winner = a if str(a.get("acquired_at", "")) <= str(b.get("acquired_at", "")) else b
                merged[rid] = winner
                conflicts.append({
                    "resource_id": rid,
                    "local_actor": a.get("actor_id"),
                    "remote_actor": b.get("actor_id"),
                    "winner_actor": winner.get("actor_id"),
                })

    return {
        "status": "CONFLICT" if conflicts else "MERGED",
        "conflicts": conflicts,
        "store": {"schema": "se.leases/1", "leases": merged},
    }


def sync_leases_from_snapshot(
    project_dir: Path | str,
    remote_store: Dict[str, Any],
    *,
    now_ts: Optional[float] = None,
) -> Dict[str, Any]:
    """Merge a remote lease snapshot into ``<project>/.se/leases.json`` fail-closed on conflicts."""
    local_store = _load_leases_store(project_dir, now_ts=now_ts)
    result = merge_lease_stores(local_store, remote_store, now_ts=now_ts)
    if result["status"] == "MERGED":
        _save_leases_store(project_dir, result["store"])
    return result

