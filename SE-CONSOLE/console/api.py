"""SE-CONSOLE :: HTTP API.

Read-only is enforced in three independent layers, so no single mistake can
turn the console into a writer (DESIGN-5B §6 revises exactly layer 1):
  1. The route table contains GET handlers only. The single exception is the
     explicitly named `POST_ROUTES` surface (`/api/action`), which is
     authenticated, catalog-allowlisted, and validated before any subprocess.
  2. Any other non-GET/HEAD/OPTIONS method is rejected with 405 + Allow.
  3. Static file serving is confined to WEB_ROOT and refuses traversal.

No database, no ledger. Every request re-reads the canonical SE tree; the one
shared exception is the audit *engine output* (`se doctor` + `se capabilities`),
which is held as a single refreshed pass in `console/audit.py` so `/api/system`
does not re-run the full audit on every page load. It caches `se`'s own
envelope verbatim, carries its age, and computes no verdict of its own.
"""

from __future__ import annotations

import json
import os
import posixpath
import re
import sys
import urllib.parse
from typing import Any, Callable

from . import actions, auth, read_cache, read_model, project_memory, reports, se_cli, se_reader

WEB_ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "web")

CONTENT_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".svg": "image/svg+xml",
    ".ico": "image/x-icon",
    ".woff2": "font/woff2",
    ".map": "application/json; charset=utf-8",
}

#: Project rel paths must stay inside PROJECTS/ and contain no traversal.
_SAFE_RELPATH = re.compile(r"^PROJECTS/[A-Za-z0-9._\-/]+$")
_VALID_TYPES = frozenset(se_reader.RECORD_LAYOUT)
_ID_RE = re.compile(r"^[A-Za-z0-9._\-]{1,64}$")
#: Canonical SE root (re-exported from se_cli)
SE_ROOT = se_cli.SE_ROOT


def _error(status: int, message: str, **extra: Any) -> tuple[int, dict[str, Any]]:
    return status, {"status": "ERROR", "http_status": status, "message": message, **extra}


# --------------------------------------------------------------------------
# API handlers
# --------------------------------------------------------------------------


def api_health(_m: dict) -> tuple[int, dict[str, Any]]:
    """Liveness of the console process and its ability to reach `se`.

    `status` describes the CONSOLE, not SYSTEM-ENGINEERING. It is `OK` only when
    the engine is actually operational; when the engine cannot be invoked the
    endpoint answers `DEGRADED` and carries the reason. It must never report a
    green console while every governance read is failing -- that would let an
    outage look like a healthy system.
    """
    probe = se_cli.probe_se()
    operational = bool(probe["operational"])
    return 200, {
        "status": "OK" if operational else "DEGRADED",
        "console": "se-console",
        "version": read_model.CONSOLE_VERSION,
        "mode": "read-only",
        "se_available": operational,
        "se_probe": {
            "epistemic": "OBSERVED",
            "operational": operational,
            "entry_present": probe["entry_present"],
            "reason": probe["reason"],
            "detail": probe["detail"],
            "probed_at": probe["probed_at"],
        },
        "se_root": se_reader.SE_ROOT,
        "generated_at": read_model._now(),
    }


def api_system(_m: dict) -> tuple[int, dict[str, Any]]:
    return 200, read_model.build_system_overview()


def api_projects(_m: dict) -> tuple[int, dict[str, Any]]:
    return 200, read_cache.get("projects", read_model.build_project_list)


def api_project_detail(m: dict) -> tuple[int, dict[str, Any]]:
    rel = (m.get("rel_path") or "").strip("/")
    if not _SAFE_RELPATH.match(rel) or ".." in rel:
        return _error(400, "invalid project path", rel_path=rel)
    key = "project:" + rel
    detail = read_cache.get(key, lambda: read_model.build_project_detail(rel))
    # The list carries no per-project depth; mark freshness so the UI can tell
    # a served-from-cache read from a fresh one without inventing an age.
    detail = dict(detail)
    detail["_cache"] = {
        "key": key,
        "age_seconds": read_cache.age_of(key),
        "ttl_seconds": read_cache.ttl_seconds(),
    }
    return 200, detail


def warm_attention() -> None:
    """Pre-fill the attention cache off the request path.

    The first cold read costs ~45 s because it runs one deep read per managed
    project. Doing that once at startup (same shape as `audit.start_background`)
    means the first person to open the tab does not pay for it, and the next
    refresh replaces the value in place.
    """
    import threading

    def _bg() -> None:
        try:
            api_attention({})
        except Exception:  # a failed warm only costs a slow first read
            pass

    threading.Thread(target=_bg, daemon=True).start()


def attention_cause(item: dict[str, Any]) -> str:
    """A stable, UI-only root-cause bucket for an attention item.

    This is a grouping hint, NOT a governance verdict: it never changes the
    item's severity or its engine-derived fields. Gate failures bucket by gate,
    RUN interventions by their intervention point, and everything else by area
    plus a digit-normalised title so repeated instances stay together.
    """
    explicit = item.get("root_cause") or item.get("cause")
    if explicit:
        return str(explicit)[:80]
    area = str(item.get("area") or "other").lower()
    title = str(item.get("title") or "")
    if area == "gate":
        match = re.search(r"\b(G\d+)\b", title, flags=re.IGNORECASE)
        return f"gate:{(match.group(1) if match else 'unknown').upper()}"
    if area == "run":
        return "run:intervention"
    if area == "integrity":
        return "integrity:schema"
    normalized = re.sub(r"\d+", "#", title).strip()[:48] or "none"
    return f"{area}:{normalized}"


def api_attention(_m: dict) -> tuple[int, dict[str, Any]]:
    """Aggregate every managed project's attention items in ONE request.

    The Attention view used to fan out `/api/project` per project from the
    browser (one deep read each, in series), which is what made the tab slow.
    Here the same canonical reads are done server-side and reuse the bounded
    TTL cache, so the first load pays the cost and the rest are instant.
    """
    projects = read_cache.get("projects", read_model.build_project_list) or {}
    out_items: list[dict[str, Any]] = []
    for p in projects.get("projects", []) or []:
        if p.get("management") != "MANAGED":
            continue
        rel = p.get("rel_path")
        if not rel:
            continue
        key = "project:" + rel
        detail = read_cache.get(key, lambda r=rel: read_model.build_project_detail(r)) or {}
        for item in ((detail.get("attention") or {}).get("items") or []):
            it = dict(item)
            it["_project"] = rel
            it["_project_name"] = p.get("dir_name") or p.get("name") or rel
            it["_cause"] = attention_cause(it)
            out_items.append(it)
    order = {"BLOCKED": 0, "WARNING": 1, "UNKNOWN": 2, "INFO": 3}
    out_items.sort(key=lambda i: (order.get(str(i.get("severity", "")).upper(), 9),
                                  str(i.get("_project", "")), str(i.get("id", ""))))
    counts = {
        "total": len(out_items),
        "BLOCKED": sum(1 for i in out_items if i.get("severity") == "BLOCKED"),
        "WARNING": sum(1 for i in out_items if i.get("severity") == "WARNING"),
    }
    causes: dict[str, dict[str, Any]] = {}
    for item in out_items:
        bucket = causes.setdefault(
            item["_cause"], {"cause": item["_cause"], "total": 0, "BLOCKED": 0, "WARNING": 0}
        )
        bucket["total"] += 1
        if item.get("severity") in ("BLOCKED", "WARNING"):
            bucket[item["severity"]] += 1
    return 200, {
        "counts": counts,
        "causes": sorted(causes.values(), key=lambda c: (-c["BLOCKED"], -c["WARNING"], c["cause"])),
        "items": out_items,
        "projects": [p.get("rel_path") for p in (projects.get("projects", []) or [])
                     if p.get("management") == "MANAGED"],
        "note": "Aggregated per project from the same canonical reads as /api/project; "
                "severity orders attention, it is not a governance verdict.",
        "generated_at": read_model._now(),
    }


def api_record_detail(m: dict) -> tuple[int, dict[str, Any]]:
    rel = (m.get("rel_path") or "").strip("/")
    rtype = (m.get("type") or "").upper()
    rid = (m.get("id") or "").strip()
    if not _SAFE_RELPATH.match(rel) or ".." in rel:
        return _error(400, "invalid project path", rel_path=rel)
    if rtype not in _VALID_TYPES:
        return _error(400, f"unknown record type {rtype!r}", allowed=sorted(_VALID_TYPES))
    if not _ID_RE.match(rid):
        return _error(400, "invalid record id", id=rid)
    return 200, read_model.build_record_detail(rel, rtype, rid)


def api_provenance(_m: dict) -> tuple[int, dict[str, Any]]:
    return 200, read_model.build_provenance()


# --------------------------------------------------------------------------
# P3-B.1: Memory endpoints (read-only)
# --------------------------------------------------------------------------


def api_memory_get(m: dict) -> tuple[int, dict[str, Any]]:
    """Get a single memory by ID: GET /api/memory/get?project=...&memory_id=..."""
    project_rel = (m.get("project") or "").strip("/")
    memory_id = (m.get("memory_id") or "").strip()

    if not project_rel or not _SAFE_RELPATH.match(project_rel):
        return _error(400, "valid --project required (PROJECTS/...)", project=project_rel)
    if not memory_id:
        return _error(400, "--memory_id required")

    # Resolve project path
    project_path = os.path.join(SE_ROOT, project_rel)
    if not os.path.isdir(project_path):
        return _error(404, "project not found", project=project_rel)

    try:
        result, _ = se_cli.run_se(["memory", "get", "--project", project_path, "--memory-id", memory_id, "--json"])
    except se_cli.SeError as exc:
        return _error(500, f"memory get failed: {exc}")

    return 200, result


def api_memory_query(m: dict) -> tuple[int, dict[str, Any]]:
    """Query memories with filters: GET /api/memory/query?project=...&type=...&tags=..."""
    project_rel = (m.get("project") or "").strip("/")
    if not project_rel or not _SAFE_RELPATH.match(project_rel):
        return _error(400, "valid --project required (PROJECTS/...)", project=project_rel)

    project_path = os.path.join(SE_ROOT, project_rel)
    if not os.path.isdir(project_path):
        return _error(404, "project not found", project=project_rel)

    args = ["memory", "query", "--project", project_path, "--json"]
    for key, flag in [
        ("type", "--type"),
        ("tags", "--tags"),
        ("by", "--by"),
        ("since", "--since"),
        ("until", "--until"),
        ("tags_mode", "--tags-mode"),
        ("state", "--state"),
        ("limit", "--limit"),
        ("offset", "--offset"),
    ]:
        val = m.get(key)
        if val:
            args.extend([flag, val])

    try:
        result, _ = se_cli.run_se(args)
    except se_cli.SeError as exc:
        return _error(500, f"memory query failed: {exc}")

    return 200, result


def api_memory_search(m: dict) -> tuple[int, dict[str, Any]]:
    """Lexical search: GET /api/memory/search?project=...&query=..."""
    project_rel = (m.get("project") or "").strip("/")
    query = (m.get("query") or "").strip()

    if not project_rel or not _SAFE_RELPATH.match(project_rel):
        return _error(400, "valid --project required (PROJECTS/...)", project=project_rel)
    if not query:
        return _error(400, "--query required")

    project_path = os.path.join(SE_ROOT, project_rel)
    if not os.path.isdir(project_path):
        return _error(404, "project not found", project=project_rel)

    args = ["memory", "search", "--project", project_path, "--query", query, "--json"]
    for key, flag in [
        ("type", "--type"),
        ("limit", "--limit"),
        ("offset", "--offset"),
    ]:
        val = m.get(key)
        if val:
            args.extend([flag, val])

    try:
        result, _ = se_cli.run_se(args)
    except se_cli.SeError as exc:
        return _error(500, f"memory search failed: {exc}")

    return 200, result


def api_memory_gc(m: dict) -> tuple[int, dict[str, Any]]:
    """Garbage collect (dry-run by default): GET /api/memory/gc?project=...&older_than_days=...&dry_run=true"""
    project_rel = (m.get("project") or "").strip("/")
    if not project_rel or not _SAFE_RELPATH.match(project_rel):
        return _error(400, "valid --project required (PROJECTS/...)", project=project_rel)

    project_path = os.path.join(SE_ROOT, project_rel)
    if not os.path.isdir(project_path):
        return _error(404, "project not found", project=project_rel)

    args = ["memory", "gc", "--project", project_path, "--json"]

    # Optional filters
    for key, flag in [
        ("older_than_days", "--older-than-days"),
        ("tags", "--tags"),
        ("state", "--state"),
    ]:
        val = m.get(key)
        if val:
            args.extend([flag, val])

    # Default to dry-run for safety
    dry_run = (m.get("dry_run") or "true").lower() == "true"
    if dry_run:
        args.append("--dry-run")

    try:
        result, _ = se_cli.run_se(args)
    except se_cli.SeError as exc:
        return _error(500, f"memory gc failed: {exc}")

    return 200, result


def api_heartbeat(_m: dict) -> tuple[int, dict[str, Any]]:
    """Liveness ping for the console's LIFECYCLE, not a governance read.

    Added for DESIGN-5C (option A). The front end says "a client is still here"
    on a timer, and the server stops itself when nobody has said so for a while
    (`--idle-timeout`, off by default). The trigger is the ABSENCE of this call —
    which is exactly why it survives a browser crash or a kill, where
    `pagehide`/`sendBeacon` never fire at all.

    It reads no SE state and spawns no subprocess, so it cannot become a second
    cache of canonical data: there is nothing here to cache. And it is a GET,
    like every other route — no exception to the read-only surface is added or
    needed (DESIGN-5C §6).
    """
    return 200, {
        "status": "OK",
        "console": "se-console",
        "version": read_model.CONSOLE_VERSION,
        "purpose": "lifecycle heartbeat",
        "generated_at": read_model._now(),
    }


def api_memory_project_get(m: dict) -> tuple[int, dict[str, Any]]:
    """GET /api/memory/project?rel_path=PROJECTS/...

    Return the persistent project memory (focus, next steps, notes, context).
    Returns an empty skeleton when nothing has been saved yet.
    """
    rel = (m.get("rel_path") or "").strip("/")
    if not _SAFE_RELPATH.match(rel) or ".." in rel:
        return _error(400, "invalid project path", rel_path=rel)
    mem = project_memory.load_memory(rel, se_reader.SE_ROOT)
    return 200, mem


def api_memory_project_set(m: dict) -> tuple[int, dict[str, Any]]:
    """POST-equivalent via GET (local console, no SE state touched).

    Query params:
      rel_path  -- PROJECTS/...
      field     -- current_focus | context | next_step | note | done_step | delete_step | delete_note
      value     -- text value (for focus/context/next_step/note)
      step_id   -- step id (for done_step/delete_step)
      note_id   -- note id (for delete_note/update_note)
      done      -- "true"/"false" (for done_step)
    """
    rel = (m.get("rel_path") or "").strip("/")
    if not _SAFE_RELPATH.match(rel) or ".." in rel:
        return _error(400, "invalid project path", rel_path=rel)
    field = (m.get("field") or "").strip()
    value = m.get("value") or ""
    step_id = m.get("step_id") or ""
    note_id = m.get("note_id") or ""
    done_str = (m.get("done") or "").lower()

    try:
        if field == "current_focus":
            result = project_memory.set_focus(rel, se_reader.SE_ROOT, value)
        elif field == "context":
            result = project_memory.set_context(rel, se_reader.SE_ROOT, value)
        elif field == "next_step":
            result = project_memory.upsert_next_step(rel, se_reader.SE_ROOT, value, step_id or None)
        elif field == "done_step":
            result = project_memory.mark_step_done(rel, se_reader.SE_ROOT, step_id, done_str == "true")
            if result is None:
                return _error(404, "step not found", step_id=step_id)
        elif field == "delete_step":
            result = project_memory.delete_step(rel, se_reader.SE_ROOT, step_id)
            if result is None:
                return _error(404, "step not found", step_id=step_id)
        elif field == "add_note":
            result = project_memory.add_note(rel, se_reader.SE_ROOT, value, note_id or None)
        elif field == "update_note":
            result = project_memory.update_note(rel, se_reader.SE_ROOT, note_id, value)
            if result is None:
                return _error(404, "note not found", note_id=note_id)
        elif field == "delete_note":
            result = project_memory.delete_note(rel, se_reader.SE_ROOT, note_id)
            if result is None:
                return _error(404, "note not found", note_id=note_id)
        else:
            return _error(400, "unknown field", field=field)
    except OSError as exc:
        return _error(500, f"memory write failed: {exc}")
    return 200, result


def api_memory_project_auto(m: dict) -> tuple[int, dict[str, Any]]:
    """GET /api/memory/project/auto?rel_path=PROJECTS/...

    Auto-generated memory for a project: what's blocked, what's next,
    what's pending - all derived from canonical SE data. No manual input required.
    """
    rel = (m.get("rel_path") or "").strip("/")
    if not _SAFE_RELPATH.match(rel) or ".." in rel:
        return _error(400, "invalid project path", rel_path=rel)

    memory = {
        "project": rel,
        "generated_at": read_model._now(),
        "current_focus": "Estado no disponible",
        "next_steps": [],
        "notes": [],
        "context": "",
        "auto_generated": True,
    }

    try:
        detail = read_cache.get(
            f"project:{rel}", lambda: read_model.build_project_detail(rel)
        )
    except Exception:
        detail = None

    if not detail or detail.get("error"):
        return _error(404, "project not found", rel_path=rel)

    # Current lifecycle state + next transition
    lc = detail.get("lifecycle") or {}
    current_state = ((lc.get("state") or {}).get("value") or "UNKNOWN")
    nt_value = (lc.get("next_transition") or {}).get("value") or {}
    nt_to = nt_value.get("to") if isinstance(nt_value, dict) else None
    nt_gates = nt_value.get("gates") if isinstance(nt_value, dict) and isinstance(nt_value.get("gates"), list) else []

    state_descriptions = {
        "DRAFT": "Proyecto registrado, pendiente de iniciar descubrimiento",
        "DISCOVERY": "Identificando contexto, restricciones y desconocidos",
        "PLANNING": "Definiendo requisitos y plan de trabajo",
        "ACTIVE": "Implementando lo planificado",
        "VERIFICATION": "Verificando implementación contra requisitos",
        "ACCEPTANCE": "Esperando aceptación del propietario (UAT y liberación)",
        "RELEASED": "Versión publicada, preparando operación",
        "OPERATING": "Sistema en operación",
        "ARCHIVED": "Proyecto cerrado y preservado",
    }
    focus_base = state_descriptions.get(current_state, f"Estado: {current_state}")
    if nt_to:
        gate_suffix = f" vía {', '.join(nt_gates)}" if nt_gates else ""
        memory["current_focus"] = f"{focus_base} · Próxima transición: {current_state} → {nt_to}{gate_suffix}"
    else:
        memory["current_focus"] = focus_base

    # Actionable next_steps from CURRENT lifecycle gates (failing first, then manual)
    matrix = ((detail.get("gates") or {}).get("matrix") or {}).get("value") or []
    current_gates = [g for g in matrix if g.get("lifecycle_phase") == "CURRENT"]
    for g in current_gates:
        gid = g.get("id") or "?"
        for cond in g.get("failing") or []:
            cid = cond.get("id") or gid
            cdetail = cond.get("detail") or cond.get("description") or "Condición pendiente"
            memory["next_steps"].append({
                "id": f"gate-fail-{cid}",
                "text": f"[{gid} · {cid}] Resolver bloqueo: {cdetail}",
                "done": False,
                "type": "BLOCKED",
            })
        for cond in g.get("manual") or []:
            cid = cond.get("id") or gid
            cdesc = cond.get("description") or "Decisión humana requerida"
            prefix = "Tras resolver bloqueos, atestar" if g.get("failing") else "Firmar atestación humana"
            memory["next_steps"].append({
                "id": f"gate-manual-{cid}",
                "text": f"[{gid} · {cid}] {prefix}: {cdesc} ({g.get('from_state') or '?'} → {g.get('to_state') or '?'})",
                "done": False,
                "type": "WARNING",
            })

    # Open / in-progress tasks (if any remain)
    task_records = ((detail.get("records_detail") or {}).get("TASK") or {}).get("records") or []
    open_tasks = [
        t for t in task_records
        if str((t.get("data") or {}).get("status") or "").upper() not in ("DONE", "COMPLETED", "CANCELLED", "CLOSED")
    ]
    for t in open_tasks[:5]:
        tdata = t.get("data") or {}
        memory["next_steps"].append({
            "id": f"task-{t.get('id')}",
            "text": f"[{t.get('id')}] ({tdata.get('status') or 'OPEN'}) {tdata.get('title') or ''}",
            "done": False,
            "type": "INFO",
        })

    if not memory["next_steps"] and nt_to:
        memory["next_steps"].append({
            "id": f"next-transition-{nt_to}",
            "text": f"Listo para avanzar a {nt_to}" + (f" (gates {', '.join(nt_gates)} en orden)" if nt_gates else ""),
            "done": False,
            "type": "INFO",
        })

    # Developer-useful notes: real record counts, task completion, open unknowns
    records_summary = (detail.get("records") or {}).get("value") or {}
    parts = []
    for rtype, label in (
        ("OBJECTIVE", "OBJ"),
        ("REQUIREMENT", "REQ"),
        ("TASK", "TASK"),
        ("ARTIFACT", "ART"),
        ("EVIDENCE", "EVD"),
        ("DECISION", "ADR"),
        ("ACCEPTANCE", "ACC"),
        ("RELEASE", "REL"),
    ):
        cnt = (records_summary.get(rtype) or {}).get("count")
        if isinstance(cnt, int):
            parts.append(f"{cnt} {label}")
    if parts:
        done_tasks = len(task_records) - len(open_tasks)
        task_note = f" (tareas cerradas: {done_tasks}/{len(task_records)})" if task_records else ""
        memory["notes"].append({
            "id": "note-records-summary",
            "text": "Inventario del proyecto: " + " · ".join(parts) + task_note,
            "type": "info",
        })

    disc = detail.get("discovery") or {}
    unknowns = (disc.get("unknowns") or {}).get("value") or []
    if unknowns:
        unk_ids = [u.get("id") for u in unknowns if isinstance(u, dict) and u.get("id")]
        if unk_ids:
            memory["notes"].append({
                "id": "note-discovery-unknowns",
                "text": f"Incógnitas registradas en discovery.json ({len(unk_ids)}): {', '.join(unk_ids)}",
                "type": "info",
            })

    att_counts = ((detail.get("attention") or {}).get("counts") or {})
    if att_counts.get("BLOCKED") or att_counts.get("WARNING"):
        memory["notes"].append({
            "id": "note-attention-counts",
            "text": f"Atención activa: {att_counts.get('BLOCKED', 0)} bloqueos · {att_counts.get('WARNING', 0)} advertencias",
            "type": "info",
        })

    # Project context from PROJECT.json description or discovery.json summary
    manifest_data = ((detail.get("manifest") or {}).get("data") or {}).get("value") or {}
    disc_summary = (disc.get("summary") or {}).get("value") or ""
    desc = (manifest_data.get("description") or "").strip() if isinstance(manifest_data, dict) else ""
    memory["context"] = desc or (str(disc_summary).strip() if disc_summary else "")

    order = {"BLOCKED": 0, "WARNING": 1, "UNKNOWN": 2, "INFO": 3}
    memory["next_steps"].sort(key=lambda s: order.get(s.get("type", "INFO").upper(), 9))

    return 200, memory


def api_report(m: dict) -> tuple[int, dict[str, Any]]:
    """GET /api/report?report=<id>&project=PROJECTS/...: one allow-listed read.

    The argv is built by `console/reports.py` and re-parsed by `se_cli.run_se`,
    so a query string cannot smuggle `--create-tasks`, `--force` or an extra
    subcommand. `explore` is refused because it writes canonical state.
    """
    report = (m.get("report") or m.get("verb") or "").strip()
    params = {
        key: m[key]
        for key in ("project", "gate", "scope")
        if m.get(key) not in (None, "")
    }
    try:
        argv = reports.build_argv(report, params)
    except reports.Refused as exc:
        return _error(400, str(exc))
    try:
        result, meta = se_cli.run_se(argv, timeout=120)
    except se_cli.SeError as exc:
        return _error(400, f"report refused: {exc}")
    return 200, {**result, "report_request": report, "argv": meta["argv"]}


_SEARCH_LIMIT = 40


def _snippet(text: str, needle: str) -> str:
    """A short, honest excerpt around the first match (no invented context)."""
    index = text.casefold().find(needle)
    if index < 0:
        return text[:140]
    start = max(0, index - 40)
    end = min(len(text), index + len(needle) + 100)
    return ("…" if start else "") + text[start:end] + ("…" if end < len(text) else "")


def _build_search(q: str) -> dict[str, Any]:
    needle = q.casefold()
    projects = read_cache.get("projects", read_model.build_project_list) or {}
    results: list[dict[str, Any]] = []

    for p in projects.get("projects", []) or []:
        rel = p.get("rel_path")
        if not rel:
            continue
        name = p.get("dir_name") or p.get("name") or rel
        if needle in f"{rel} {name}".casefold():
            results.append(
                {"kind": "project", "project": rel, "title": name, "snippet": rel}
            )

        memory = project_memory.load_memory(rel, SE_ROOT)
        entries = [
            ("note", item.get("id"), item.get("text"))
            for item in (memory.get("notes") or [])
        ] + [
            ("step", item.get("id"), item.get("text"))
            for item in (memory.get("next_steps") or [])
        ]
        for kind, ident, text in entries:
            if isinstance(text, str) and needle in text.casefold():
                results.append(
                    {
                        "kind": "memory",
                        "project": rel,
                        "title": f"{kind}: {ident or ''}".strip(),
                        "snippet": _snippet(text, needle),
                    }
                )

        project_path = os.path.join(SE_ROOT, rel)
        for rtype in se_reader.RECORD_LAYOUT:
            loaded = se_reader.load_records(project_path, rtype)
            for record in loaded.get("records") or []:
                blob = json.dumps(record.get("data") or {}, ensure_ascii=False)
                if needle in blob.casefold():
                    results.append(
                        {
                            "kind": "record",
                            "project": rel,
                            "title": f"{rtype}/{record.get('id')}",
                            "snippet": _snippet(blob, needle),
                        }
                    )
        if len(results) >= _SEARCH_LIMIT:
            break

    return {
        "query": q,
        "results": results[:_SEARCH_LIMIT],
        "count": min(len(results), _SEARCH_LIMIT),
        "truncated": len(results) > _SEARCH_LIMIT,
        "note": "Lexical matches over canonical project names, console memory and records; "
                "not a governance verdict.",
        "generated_at": read_model._now(),
    }


def api_search(m: dict) -> tuple[int, dict[str, Any]]:
    """GET /api/search?q=... -- global lexical search across the console's reads."""
    q = str(m.get("q") or "").strip()
    if len(q) < 2 or len(q) > 200:
        return _error(400, "q must be between 2 and 200 characters", query=q)
    return 200, read_cache.get(f"search:{q.casefold()}", lambda: _build_search(q))


_SAFE_ORCHESTRATION_RELPATH = re.compile(r"^(PROJECTS|DOCS)/[A-Za-z0-9._\-/]+$")


def api_orchestration(m: dict) -> tuple[int, dict[str, Any]]:
    """Read-only orchestration snapshot (workflows, waves, checkpoints, HARs)."""
    import sys as _sys
    from pathlib import Path as _Path

    rel = (m.get("rel_path") or m.get("project") or "").strip("/")
    if not rel or not _SAFE_ORCHESTRATION_RELPATH.match(rel) or ".." in rel:
        return _error(400, "invalid project path", rel_path=rel)

    se_root = _Path(se_reader.SE_ROOT).resolve()
    target = (se_root / rel).resolve()
    try:
        target.relative_to(se_root)
    except ValueError:
        return _error(400, "project path escapes SE_ROOT", rel_path=rel)

    if not target.is_dir() or not (target / "PROJECT.json").exists():
        return _error(404, "project not found", rel_path=rel)

    scripts_dir = str(se_root / "SCRIPTS")
    if scripts_dir not in _sys.path:
        _sys.path.insert(0, scripts_dir)

    from se_core.services.orchestration_service import inspect_project_orchestration

    snapshot = inspect_project_orchestration(target)
    snapshot["rel_path"] = rel
    return 200, snapshot


def api_graph(m: dict) -> tuple[int, dict[str, Any]]:
    """Read-only native CodeGraph endpoint: GET /api/graph?project=...&impact=..."""
    import sys as _sys
    from pathlib import Path as _Path

    rel = (m.get("project") or m.get("rel_path") or "SCRIPTS/se_core").strip("/")
    if not rel or ".." in rel or rel.startswith("/"):
        return _error(400, "invalid project path", rel_path=rel)

    se_root = _Path(SE_ROOT).resolve()
    target = (se_root / rel).resolve()
    try:
        target.relative_to(se_root)
    except ValueError:
        return _error(400, "path escapes workspace root", rel_path=rel)
    if not target.is_dir():
        return _error(404, "directory not found", rel_path=rel)

    scripts_dir = str(se_root / "SCRIPTS")
    if scripts_dir not in _sys.path:
        _sys.path.insert(0, scripts_dir)

    from se_core.codegraph import build_project_graph, query_impact

    graph = build_project_graph(target)
    graph["rel_path"] = rel
    impact_target = (m.get("impact") or "").strip()
    if impact_target:
        graph["impact"] = query_impact(graph, impact_target)
    return 200, graph


def api_collaboration(m: dict) -> tuple[int, dict[str, Any]]:
    """Read-only collaboration snapshot: GET /api/collaboration?project=..."""
    import sys as _sys
    from pathlib import Path as _Path

    rel = (m.get("project") or m.get("rel_path") or "DOCS/initiatives/AEO").strip("/")
    if not rel or ".." in rel or rel.startswith("/"):
        return _error(400, "invalid project path", rel_path=rel)

    se_root = _Path(SE_ROOT).resolve()
    target = (se_root / rel).resolve()
    try:
        target.relative_to(se_root)
    except ValueError:
        return _error(400, "path escapes workspace root", rel_path=rel)
    if not target.is_dir():
        return _error(404, "project directory not found", rel_path=rel)

    scripts_dir = str(se_root / "SCRIPTS")
    if scripts_dir not in _sys.path:
        _sys.path.insert(0, scripts_dir)

    from se_core.collaboration import list_leases, list_personal_memory

    leases = list_leases(target)
    active_actors = sorted({str(l.get("actor_id", "")) for l in leases if l.get("actor_id")})
    return 200, {
        "schema": "se.collaboration/1",
        "rel_path": rel,
        "active_leases": leases,
        "active_actors": active_actors,
        "personal_memory_count": len(list_personal_memory(target)),
    }


def api_evaluation(m: dict) -> tuple[int, dict[str, Any]]:
    """Read-only continuous evaluation & specialty packs: GET /api/evaluation?project=..."""
    import sys as _sys
    from pathlib import Path as _Path

    rel = (m.get("project") or m.get("rel_path") or "DOCS/initiatives/AEO").strip("/")
    if not rel or ".." in rel or rel.startswith("/"):
        return _error(400, "invalid project path", rel_path=rel)

    se_root = _Path(SE_ROOT).resolve()
    target = (se_root / rel).resolve()
    try:
        target.relative_to(se_root)
    except ValueError:
        return _error(400, "path escapes workspace root", rel_path=rel)
    if not target.is_dir():
        return _error(404, "project directory not found", rel_path=rel)

    scripts_dir = str(se_root / "SCRIPTS")
    if scripts_dir not in _sys.path:
        _sys.path.insert(0, scripts_dir)

    from se_core.evaluation import evaluate_project_runs
    from se_core.specialty_packs import detect_project_specialties

    report = evaluate_project_runs(target)
    report["rel_path"] = rel
    report["specialties"] = detect_project_specialties(target)
    return 200, report


ROUTES: dict[str, Callable[[dict], tuple[int, dict]]] = {
    "/api/health": api_health,
    "/api/search": api_search,
    "/api/report": api_report,
    "/api/heartbeat": api_heartbeat,
    "/api/system": api_system,
    "/api/projects": api_projects,
    "/api/project": api_project_detail,
    "/api/orchestration": api_orchestration,
    "/api/graph": api_graph,
    "/api/collaboration": api_collaboration,
    "/api/evaluation": api_evaluation,
    "/api/attention": api_attention,
    "/api/record": api_record_detail,
    "/api/provenance": api_provenance,
    # P3-B.1: Memory endpoints
    "/api/memory/get": api_memory_get,
    "/api/memory/query": api_memory_query,
    "/api/memory/search": api_memory_search,
    "/api/memory/gc": api_memory_gc,
    # P3-C.1: Project memory (persistent workspace aid, read-only for se)
    "/api/memory/project/get": api_memory_project_get,
    "/api/memory/project/set": api_memory_project_set,
    "/api/memory/project/auto": api_memory_project_auto,
}


# --------------------------------------------------------------------------
# POST surface (DESIGN-5B): the single, named exception to GET-only
# --------------------------------------------------------------------------


def api_action(
    *,
    body: bytes,
    headers: Any,
    method: str,
    path: str,
    port: int,
) -> tuple[int, dict[str, Any]]:
    """Handle `POST /api/action`: delegate one catalog action to `se`.

    The order below is mandatory, not stylistic:

      (a) parse the body           -- malformed JSON is a 400, nothing runs;
      (b) auth guard               -- a refusal here means `se` is NEVER
                                      invoked (no token, bad Origin, bad Host);
      (c) action validation        -- catalog / project / run / params are
                                      validated hard BEFORE any subprocess;
      (d) extract the `se` result  -- the delegation itself;
      (e) audit line               -- the console records that it delegated.

    The response is the `se` result envelope plus the action id and the
    idempotency key, so a client can correlate a replay with its original.
    An `se`-side refusal (e.g. stale expected revision) is relayed as the
    envelope's own status -- the console does not translate engine verdicts
    into different HTTP codes and pretend to a verdict it did not make.
    """
    # (a) parse body
    try:
        payload = json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        return _error(400, f"malformed JSON body: {exc}")
    if not isinstance(payload, dict):
        return _error(400, "JSON body must be an object")

    # (b) auth guard -- before validation, before any `se` invocation.
    reason = auth.guard(headers, method=method, path=path, port=port)
    if reason is not None:
        return _error(auth.status_for(reason), f"refused: {reason}")

    # (c) action validation
    try:
        action_plan = actions.plan(payload)
    except actions.Refused as exc:
        return _error(400, str(exc))

    # (c.1) multi-user signed token & RBAC guard (fail-closed)
    verified_actor: str | None = None
    verified_role: str | None = None
    user_token = headers.get("X-SE-User-Token") if hasattr(headers, "get") else None
    req_role = headers.get("X-SE-Role") if hasattr(headers, "get") else None
    if user_token is not None or req_role is not None:
        import sys as _sys
        from pathlib import Path as _Path

        scripts_dir = str(_Path(SE_ROOT).resolve() / "SCRIPTS")
        if scripts_dir not in _sys.path:
            _sys.path.insert(0, scripts_dir)
        from se_core.collaboration import evaluate_console_rbac, verify_user_token

        if user_token is not None:
            secret = os.environ.get("SE_CONSOLE_SIGNING_SECRET", "")
            tok = verify_user_token(user_token, secret=secret)
            if not tok.get("valid"):
                return _error(401, f"invalid user token: {tok.get('reason')}")
            verified_actor = tok["actor_id"]
            verified_role = tok["role"]
        else:
            verified_role = req_role

        rbac = evaluate_console_rbac(verified_role, action_plan.action)
        if not rbac["allowed"]:
            return _error(403, f"rbac refused: {rbac['reason']}", role=rbac["role"], action=action_plan.action)

    # (d) extract the se result
    try:
        result, meta = se_cli.run_se(action_plan.argv)
    except se_cli.SeError as exc:
        # Defence in depth: validation should have caught this already.
        return _error(500, f"console refused to delegate: {exc}")

    # (e) audit line -- after the delegation, for every attempt, pass or fail.
    try:
        actions.write_audit(action_plan, meta, result, actor=verified_actor, role=verified_role)
    except OSError as exc:
        actions.audit_failure(exc)
        result.setdefault("warnings", []).append(
            f"console audit write failed: {exc} (se still applied the action)"
        )

    # A write is never followed by a stale cached read: drop every cached read
    # so the next GET re-reads the canonical tree the action just changed.
    read_cache.invalidate()

    return 200, {
        **result,
        "action": action_plan.action,
        "idempotency_key": action_plan.idempotency_key,
    }


#: Routes that accept POST. Everything else stays GET-only; `server.py`
#: dispatches POST to these and nothing more.
POST_ROUTES: dict[str, Callable[..., tuple[int, dict]]] = {
    "/api/action": api_action,
}


# --------------------------------------------------------------------------
# Static files (read-only, traversal-safe)
# --------------------------------------------------------------------------


def resolve_static(url_path: str) -> tuple[str | None, str]:
    """Map a URL to a file inside WEB_ROOT, or refuse."""
    if url_path in ("/", ""):
        url_path = "/index.html"
    # normalise then reject anything that tried to escape
    clean = posixpath.normpath(urllib.parse.unquote(url_path))
    if clean.startswith("..") or clean.startswith("/") is False and ".." in clean:
        return None, "text/plain; charset=utf-8"
    rel = clean.lstrip("/")
    if rel.startswith("../") or "..\\" in rel:
        return None, "text/plain; charset=utf-8"

    full = os.path.normpath(os.path.join(WEB_ROOT, rel))
    root = os.path.abspath(WEB_ROOT)
    if not os.path.abspath(full).startswith(root):
        return None, "text/plain; charset=utf-8"
    if not os.path.isfile(full):
        return None, "text/plain; charset=utf-8"
    ext = os.path.splitext(full)[1].lower()
    return full, CONTENT_TYPES.get(ext, "application/octet-stream")


def parse(path: str) -> tuple[str, dict[str, str]]:
    p = urllib.parse.urlsplit(path)
    query = {
        k: v[0] for k, v in urllib.parse.parse_qs(p.query, keep_blank_values=True).items()
    }
    return p.path, query
