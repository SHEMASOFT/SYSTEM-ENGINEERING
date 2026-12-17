"""Budgeted Auto-Recall, Selective Auto-Capture & Git Promotion (v0.14.0 / Increment 4.2).

Keeps persistent memory useful across sessions and harnesses without inflating
prompts:
- Pre-node ``auto_recall_for_node`` fetches only Top-K active memories within a
  hard token budget (default ``K=5``, ``max_tokens=400``).
- Post-node ``auto_capture_node_memory`` persists only high-value structured
  memories (``constraint``/failure, ``decision``, ``pattern``) with deterministic
  ``topic_key`` upsert and TTL expiration for ``gc()``.
- Flags frequently reused memories as ``promotion_candidates`` for versioned
  Git ADRs/RISKS.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .context_envelope import estimate_tokens


_TYPE_PRIORITY = {
    "constraint": 3,
    "decision": 2,
    "pattern": 1,
}


def _extract_node_terms(node: Dict[str, Any]) -> set[str]:
    inputs = node.get("inputs") or {}
    raw = " ".join([
        str(node.get("node_id") or ""),
        str(node.get("agent") or ""),
        str(node.get("action") or ""),
        str(inputs.get("title") or ""),
        str(inputs.get("task_id") or ""),
    ]).lower()
    return {tok for tok in raw.replace(":", " ").replace("-", " ").replace("_", " ").split() if len(tok) >= 3}


def _score_memory(record: Dict[str, Any], node_terms: set[str]) -> Tuple[int, int, str]:
    mtype = str(record.get("type") or "").lower()
    base_prio = _TYPE_PRIORITY.get(mtype, 0)
    tags = {str(t).lower() for t in (record.get("tags") or [])}
    content_str = str(record.get("content") or "").lower()
    overlap = sum(1 for t in node_terms if t in tags or t in content_str)
    updated = str(record.get("updated_at") or record.get("created_at") or "")
    return (overlap, base_prio, updated)


def _compact_memory_entry(record: Dict[str, Any]) -> Dict[str, Any]:
    content = record.get("content")
    if isinstance(content, dict):
        summary = str(content.get("summary") or content.get("error") or str(content))[:200]
    else:
        summary = str(content or "")[:200]
    return {
        "memory_id": record.get("memory_id") or record.get("id"),
        "type": record.get("type"),
        "topic_key": record.get("topic_key"),
        "summary": summary,
        "tags": list(record.get("tags") or [])[:5],
    }


def auto_recall_for_node(
    memory_engine: Any,
    project_id: str,
    project_dir: Path,
    node: Dict[str, Any],
    *,
    top_k: int = 5,
    max_tokens: int = 400,
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """Retrieve bounded Top-K active project memories relevant to ``node``."""
    try:
        raw_query = memory_engine.query(
            project_id=project_id,
            state="active",
            project_dir=project_dir,
        )
        if isinstance(raw_query, dict):
            all_records = [
                r for r in (raw_query.get("memories") or raw_query.get("records") or [])
                if isinstance(r, dict)
            ]
        elif isinstance(raw_query, list):
            all_records = [r for r in raw_query if isinstance(r, dict)]
        else:
            all_records = []
    except Exception:
        all_records = []

    if not all_records:
        return [], {
            "raw_tokens": 0,
            "recalled_tokens": 0,
            "tokens_saved": 0,
            "savings_pct": 0.0,
            "count": 0,
            "total_active": 0,
            "promotion_candidates": [],
        }

    raw_tokens = estimate_tokens(all_records)
    node_terms = _extract_node_terms(node)

    ranked = sorted(
        all_records,
        key=lambda r: _score_memory(r, node_terms),
        reverse=True,
    )

    recalled: List[Dict[str, Any]] = []
    promotion_candidates: List[str] = []
    budget = max(64, int(max_tokens))

    for rec in ranked:
        meta = rec.get("metadata") or {}
        citations = int(meta.get("citations", 0) or 0)
        if citations >= 2 and str(rec.get("type", "")).lower() in {"decision", "constraint"}:
            mid = rec.get("memory_id") or rec.get("id")
            if mid:
                promotion_candidates.append(str(mid))

        if len(recalled) >= max(1, int(top_k)):
            continue
        entry = _compact_memory_entry(rec)
        candidate_list = recalled + [entry]
        if estimate_tokens(candidate_list) <= budget:
            recalled.append(entry)

    recalled_tokens = estimate_tokens(recalled)
    tokens_saved = max(0, raw_tokens - recalled_tokens)
    savings_pct = round((tokens_saved / raw_tokens) * 100.0, 2) if raw_tokens > 0 else 0.0

    return recalled, {
        "raw_tokens": raw_tokens,
        "recalled_tokens": recalled_tokens,
        "tokens_saved": tokens_saved,
        "savings_pct": savings_pct,
        "count": len(recalled),
        "total_active": len(all_records),
        "promotion_candidates": sorted(set(promotion_candidates)),
    }


def auto_capture_node_memory(
    memory_engine: Any,
    project_id: str,
    project_dir: Path,
    workflow_id: str,
    node: Dict[str, Any],
    node_result: Dict[str, Any],
    *,
    ttl_days: int = 30,
) -> Optional[Dict[str, Any]]:
    """Selectively persist high-value node outcomes with deterministic ``topic_key`` and TTL."""
    node_id = str(node.get("node_id") or "node")
    status = str(node_result.get("status") or "").upper()
    outputs = node_result.get("outputs") or {}
    expires_at = (
        datetime.now(timezone.utc) + timedelta(days=max(1, int(ttl_days)))
    ).strftime("%Y-%m-%dT%H:%M:%SZ")

    if status == "FAILED":
        mem_type = "constraint"
        topic_key = f"failure:{workflow_id}:{node_id}"
        content = {
            "summary": f"Node {node_id} failed: {str(node_result.get('error') or 'unknown')[:180]}",
            "node_id": node_id,
            "agent": node.get("agent"),
            "error": str(node_result.get("error") or "unknown")[:300],
        }
        tags = ["failure", "constraint", node_id, str(node.get("agent") or "")]
    elif status == "COMPLETED" and isinstance(outputs, dict) and (
        outputs.get("decisions") or outputs.get("patterns") or outputs.get("summary")
    ):
        mem_type = "decision" if outputs.get("decisions") else "discovery"
        topic_key = f"{mem_type}:{workflow_id}:{node_id}"
        content = {
            "summary": str(outputs.get("summary") or f"Node {node_id} {mem_type}")[:220],
            "node_id": node_id,
            "agent": node.get("agent"),
            "decisions": outputs.get("decisions") or [],
            "patterns": outputs.get("patterns") or [],
        }
        tags = [mem_type, node_id, str(node.get("agent") or "")]
    else:
        # Selective capture: do not store low-value noise
        return None

    try:
        res = memory_engine.add(
            project_id=project_id,
            type=mem_type,
            content=content,
            author="se-auto-memory",
            scope="project",
            tags=[t for t in tags if t],
            topic_key=topic_key,
            source="orchestration.auto_capture",
            state="active",
            review_after=expires_at,
            metadata={"expires_at": expires_at, "workflow_id": workflow_id},
            project_dir=project_dir,
        )
        if isinstance(res, dict) and isinstance(res.get("record"), dict):
            return res["record"]
        mid = res.get("memory_id") if isinstance(res, dict) else (res if isinstance(res, str) else None)
        if mid:
            fetched = memory_engine.get(mid, project_id=project_id, project_dir=project_dir)
            if isinstance(fetched, dict):
                return fetched
        return res if isinstance(res, dict) else None
    except Exception:
        return None
