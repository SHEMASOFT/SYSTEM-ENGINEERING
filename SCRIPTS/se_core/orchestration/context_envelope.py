"""Unified Context Envelope & token economy measurement (AEO Phase 2 / REQ-0017).

Builds a deterministic, compact context slice for each workflow node (both
internal AgentRunner and native subagent paths) and measures token savings
before vs. after enveloping.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any, Dict, List, Optional, Set, Tuple


def estimate_tokens(payload: Any) -> int:
    """Deterministic ~4 chars/token estimator for JSON-serializable payloads."""
    if payload is None:
        return 0
    try:
        serialized = json.dumps(payload, sort_keys=True, ensure_ascii=False, default=str)
    except Exception:
        serialized = str(payload)
    if not serialized or serialized in ("{}", "[]", '""'):
        return 0
    return max(1, (len(serialized) + 3) // 4)


def _referenced_context_keys(node: Dict[str, Any]) -> Set[str]:
    keys: Set[str] = set()
    for src in (node.get("inputs") or {}).values():
        if isinstance(src, str) and src.startswith("context:"):
            keys.add(src[len("context:"):])
    return keys


def _compact_value(value: Any, max_chars: int) -> Tuple[Any, bool]:
    """Compact an oversized value into a deterministic digest + preview."""
    serialized = (
        value
        if isinstance(value, str)
        else json.dumps(value, sort_keys=True, ensure_ascii=False, default=str)
    )
    if len(serialized) <= max_chars:
        return value, False

    digest = hashlib.sha256(serialized.encode("utf-8", errors="replace")).hexdigest()[:16]
    preview_len = max(48, max_chars - 120)
    return (
        {
            "_compacted": True,
            "sha256": digest,
            "original_chars": len(serialized),
            "preview": serialized[:preview_len],
        },
        True,
    )


def _focus_modules_from_node(node: Dict[str, Any]) -> List[str]:
    """Derive module IDs from node focus_modules / codegraph_focus / target_files."""
    focus: List[str] = []
    for field in ("focus_modules", "codegraph_focus"):
        vals = node.get(field)
        if isinstance(vals, list):
            for v in vals:
                if isinstance(v, str) and v.strip():
                    focus.append(v.strip())
    for field in ("target_files", "files"):
        vals = node.get(field)
        if isinstance(vals, list):
            for v in vals:
                if isinstance(v, str) and v.strip().endswith(".py"):
                    clean = v.strip().replace("\\", "/").lstrip("./")
                    mod = clean[:-3].replace("/", ".")
                    if mod.endswith(".__init__"):
                        mod = mod[: -len(".__init__")]
                    if mod:
                        focus.append(mod)
    # Deduplicate preserving order
    return list(dict.fromkeys(focus))


def build_context_envelope(
    node: Dict[str, Any],
    full_context: Dict[str, Any],
    *,
    project_id: str,
    workflow_id: str,
    execution_id: str,
    max_value_chars: int = 400,
    max_envelope_tokens: Optional[int] = None,
    project_dir: Any = None,
    include_codegraph: bool = False,
    max_codegraph_chars: int = 800,
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """Build a compact Context Envelope for ``node`` and measure token savings.

    Returns ``(envelope_context, metrics)`` where ``envelope_context`` is a
    dict safe to pass directly into node execution / native subagent input,
    and ``metrics`` quantifies before/after token counts.
    """
    raw_tokens = estimate_tokens(full_context)
    wanted = _referenced_context_keys(node)
    # Preserve continuity keys if present in context
    continuity_keys = {"har_id", "checkpoint_id"}

    keys_kept: List[str] = []
    keys_dropped: List[str] = []
    keys_compacted: List[str] = []
    envelope_context: Dict[str, Any] = {}

    for key in sorted(full_context.keys()):
        if key in wanted or key in continuity_keys:
            val, compacted = _compact_value(full_context[key], max_value_chars)
            envelope_context[key] = val
            keys_kept.append(key)
            if compacted:
                keys_compacted.append(key)
        else:
            keys_dropped.append(key)

    # Optional/automatic CodeGraph impact slice when project_dir is supplied
    focus_modules = _focus_modules_from_node(node)
    codegraph_included = False
    codegraph_tokens = 0
    if project_dir is not None and (include_codegraph or focus_modules):
        from ..codegraph import graph_summary_for_context

        cg_slice = graph_summary_for_context(
            project_dir,
            focus_modules=focus_modules,
            max_chars=max_codegraph_chars,
        )
        if cg_slice.get("stats", {}).get("nodes", 0) > 0:
            envelope_context["_codegraph"] = cg_slice["summary"]
            keys_kept.append("_codegraph")
            codegraph_included = True
            codegraph_tokens = estimate_tokens(cg_slice["summary"])

    # Enforce hard token cap if configured on node/caller
    budget = max_envelope_tokens or node.get("max_context_tokens")
    if isinstance(budget, int) and budget > 0:
        while envelope_context and estimate_tokens(envelope_context) > budget:
            # Drop the largest non-continuity key first
            candidates = [k for k in envelope_context if k not in continuity_keys]
            if not candidates:
                break
            largest = max(candidates, key=lambda k: estimate_tokens(envelope_context[k]))
            envelope_context.pop(largest, None)
            if largest in keys_kept:
                keys_kept.remove(largest)
            if largest == "_codegraph":
                codegraph_included = False
                codegraph_tokens = 0
            keys_dropped.append(largest)

    envelope_tokens = estimate_tokens(envelope_context)
    tokens_saved = max(0, raw_tokens - envelope_tokens)
    savings_pct = round((tokens_saved / raw_tokens) * 100.0, 2) if raw_tokens > 0 else 0.0

    metrics = {
        "contract": "se.context-envelope/1",
        "project_id": project_id,
        "workflow_id": workflow_id,
        "execution_id": execution_id,
        "node_id": node.get("node_id"),
        "raw_tokens": raw_tokens,
        "envelope_tokens": envelope_tokens,
        "tokens_saved": tokens_saved,
        "savings_pct": savings_pct,
        "keys_kept": keys_kept,
        "keys_dropped": sorted(set(keys_dropped)),
        "keys_compacted": keys_compacted,
        "codegraph_included": codegraph_included,
        "codegraph_tokens": codegraph_tokens,
        "codegraph_focus": focus_modules,
    }
    return envelope_context, metrics


def aggregate_envelope_metrics(per_node: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    """Aggregate before/after token economy metrics across a workflow run."""
    total_raw = sum(int(m.get("raw_tokens", 0)) for m in per_node.values())
    total_env = sum(int(m.get("envelope_tokens", 0)) for m in per_node.values())
    total_saved = max(0, total_raw - total_env)
    savings_pct = round((total_saved / total_raw) * 100.0, 2) if total_raw > 0 else 0.0
    return {
        "contract": "se.context-envelope/1",
        "total_raw_tokens": total_raw,
        "total_envelope_tokens": total_env,
        "total_tokens_saved": total_saved,
        "savings_pct": savings_pct,
        "by_node": per_node,
    }
