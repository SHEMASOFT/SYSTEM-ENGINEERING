"""Compact ODD & SDD slice extraction for orchestrated nodes (v0.14.0 / Increment 4.1).

Prevents subagents from loading entire design/RFC documents or re-exploring
rejected alternatives by extracting only the bounded slice relevant to the
active workflow node/task and measuring exact before/after token savings.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from ..artifacts import collection
from .context_envelope import estimate_tokens


_PREFERRED_STATUSES = {"APPROVED", "IMPLEMENTED"}


def _select_active_records(project_dir: Path, kind: str) -> List[Dict[str, Any]]:
    items, _ = collection(project_dir, kind)
    records = [data for _, data in items if isinstance(data, dict)]
    if not records:
        return []
    preferred = [r for r in records if str(r.get("status", "")).upper() in _PREFERRED_STATUSES]
    return preferred if preferred else records


def _compact_sdd(sdd: Dict[str, Any], hints: List[str]) -> Dict[str, Any]:
    scope = sdd.get("scope") or {}
    arch = sdd.get("architecture") or {}
    components = arch.get("components") or []
    interfaces = sdd.get("interfaces") or []

    # Match components relevant to node hints; fall back to first 2 components
    matched_components: List[Dict[str, Any]] = []
    lower_hints = [h.lower() for h in hints if h]
    for comp in components:
        if not isinstance(comp, dict):
            continue
        blob = f"{comp.get('name', '')} {comp.get('responsibility', '')}".lower()
        if any(h in blob for h in lower_hints):
            matched_components.append({
                "name": comp.get("name"),
                "responsibility": str(comp.get("responsibility", ""))[:180],
                "interfaces": list(comp.get("interfaces") or [])[:5],
            })
    if not matched_components and components:
        for comp in components[:2]:
            if isinstance(comp, dict):
                matched_components.append({
                    "name": comp.get("name"),
                    "responsibility": str(comp.get("responsibility", ""))[:180],
                    "interfaces": list(comp.get("interfaces") or [])[:5],
                })

    compact_interfaces = []
    for iface in interfaces[:4]:
        if isinstance(iface, dict):
            compact_interfaces.append({
                "name": iface.get("name") or iface.get("id") or "interface",
                "type": iface.get("type") or iface.get("kind") or "",
            })
        elif isinstance(iface, str):
            compact_interfaces.append(iface[:120])

    return {
        "sdd_id": sdd.get("sdd_id"),
        "title": sdd.get("title"),
        "status": sdd.get("status"),
        "in_scope": [str(x)[:120] for x in (scope.get("in_scope") or [])[:5]],
        "out_of_scope": [str(x)[:120] for x in (scope.get("out_of_scope") or [])[:5]],
        "components": matched_components[:3],
        "interfaces": compact_interfaces,
    }


def _compact_odd(odd: Dict[str, Any]) -> Dict[str, Any]:
    alternatives = odd.get("alternatives") or []
    chosen = None
    rejected: List[str] = []
    for alt in alternatives:
        if not isinstance(alt, dict):
            continue
        decision = str(alt.get("decision", "")).lower()
        if decision == "chosen" and chosen is None:
            chosen = {
                "id": alt.get("id"),
                "name": alt.get("name"),
                "description": str(alt.get("description", ""))[:180],
            }
        elif decision == "rejected":
            rejected.append(str(alt.get("name") or alt.get("id") or ""))

    return {
        "odd_id": odd.get("odd_id"),
        "title": odd.get("title"),
        "kind": odd.get("kind"),
        "status": odd.get("status"),
        "chosen_alternative": chosen,
        "rejected_alternatives": [r for r in rejected if r][:6],
        "constraints": [str(c)[:120] for c in (odd.get("constraints") or [])[:5]],
    }


def build_sdd_odd_slice(
    project_dir: Path,
    node: Dict[str, Any],
    *,
    max_tokens: int = 350,
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """Build a bounded SDD + ODD design slice for ``node`` and measure token savings.

    Returns ``(design_slice, metrics)``. When the project contains no valid
    SDD/ODD records, returns ``({}, metrics)`` with zero tokens.
    """
    proj = Path(project_dir)
    sdds = _select_active_records(proj, "sdd")
    odds = _select_active_records(proj, "odd")

    if not sdds and not odds:
        return {}, {
            "raw_tokens": 0,
            "slice_tokens": 0,
            "tokens_saved": 0,
            "savings_pct": 0.0,
            "sdd_ids": [],
            "odd_ids": [],
        }

    raw_payload = {"sdds": sdds, "odds": odds}
    raw_tokens = estimate_tokens(raw_payload)

    inputs = node.get("inputs") or {}
    hints = [
        str(node.get("node_id") or ""),
        str(node.get("agent") or ""),
        str(node.get("action") or ""),
        str(inputs.get("title") or ""),
        str(inputs.get("task_id") or ""),
    ]

    design_slice: Dict[str, Any] = {}
    if sdds:
        design_slice["sdd"] = [_compact_sdd(s, hints) for s in sdds[:2]]
    if odds:
        design_slice["odd"] = [_compact_odd(o) for o in odds[:2]]

    # Enforce hard token budget deterministically
    budget = max(64, int(max_tokens))
    while estimate_tokens(design_slice) > budget:
        trimmed = False
        if "sdd" in design_slice:
            for item in design_slice["sdd"]:
                for field in ("interfaces", "components", "in_scope", "out_of_scope"):
                    if item.get(field):
                        item[field] = item[field][:-1]
                        trimmed = True
                        break
                if trimmed:
                    break
        if not trimmed and "odd" in design_slice:
            for item in design_slice["odd"]:
                for field in ("constraints", "rejected_alternatives"):
                    if item.get(field):
                        item[field] = item[field][:-1]
                        trimmed = True
                        break
                if trimmed:
                    break
        if not trimmed:
            break

    slice_tokens = estimate_tokens(design_slice)
    tokens_saved = max(0, raw_tokens - slice_tokens)
    savings_pct = round((tokens_saved / raw_tokens) * 100.0, 2) if raw_tokens > 0 else 0.0

    metrics = {
        "raw_tokens": raw_tokens,
        "slice_tokens": slice_tokens,
        "tokens_saved": tokens_saved,
        "savings_pct": savings_pct,
        "sdd_ids": [s.get("sdd_id") for s in sdds if s.get("sdd_id")],
        "odd_ids": [o.get("odd_id") for o in odds if o.get("odd_id")],
    }
    return design_slice, metrics
