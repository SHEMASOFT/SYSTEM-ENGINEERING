"""Continuous Evaluation Engine for SYSTEM-ENGINEERING (v0.16.0 / Phase C).

Aggregates workflow execution records and telemetry into deterministic quality,
token-economy, and reliability metrics with auditable (never auto-applied)
optimization recommendations.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Sequence


def evaluate_runs(runs: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """Compute quality, token-savings, retry, and HAR escalation metrics across ``runs``."""
    total = len(runs)
    if total == 0:
        return {
            "schema": "se.evaluation/1",
            "total_runs": 0,
            "first_pass_success_rate": 0.0,
            "completion_rate": 0.0,
            "retry_rate": 0.0,
            "har_escalation_rate": 0.0,
            "avg_token_savings_pct": 0.0,
            "by_agent": {},
            "by_tier": {},
            "recommendations": [],
        }

    completed = 0
    first_pass = 0
    with_retries = 0
    with_har = 0
    savings_samples: List[float] = []
    by_agent: Dict[str, Dict[str, Any]] = {}
    by_tier: Dict[str, Dict[str, Any]] = {}

    for run in runs:
        status = str(run.get("status") or "").upper()
        tel = run.get("workflow_telemetry") or {}
        retries = int(tel.get("retry_count", run.get("retries", 0)) or 0)
        har_hit = bool(run.get("har_id") or status == "PAUSED" or tel.get("har_escalations", 0))

        is_ok = status == "COMPLETED"
        if is_ok:
            completed += 1
            if retries == 0 and not har_hit:
                first_pass += 1
        if retries > 0:
            with_retries += 1
        if har_hit:
            with_har += 1

        ce = tel.get("context_envelope") or {}
        if "savings_pct" in ce:
            savings_samples.append(float(ce["savings_pct"]))
        elif "token_savings_pct" in run:
            savings_samples.append(float(run["token_savings_pct"]))

        agent = str(run.get("agent") or tel.get("primary_agent") or "").strip()
        if agent:
            bucket = by_agent.setdefault(agent, {"runs": 0, "completed": 0, "retries": 0})
            bucket["runs"] += 1
            if is_ok:
                bucket["completed"] += 1
            bucket["retries"] += retries

        tier = str(run.get("model_tier") or tel.get("model_tier") or "").strip().lower()
        if tier:
            tb = by_tier.setdefault(tier, {"runs": 0, "completed": 0, "retries": 0})
            tb["runs"] += 1
            if is_ok:
                tb["completed"] += 1
            tb["retries"] += retries

    first_pass_rate = round((first_pass / total) * 100.0, 2)
    completion_rate = round((completed / total) * 100.0, 2)
    retry_rate = round((with_retries / total) * 100.0, 2)
    har_rate = round((with_har / total) * 100.0, 2)
    avg_savings = round(sum(savings_samples) / len(savings_samples), 2) if savings_samples else 0.0

    recommendations: List[Dict[str, Any]] = []
    if har_rate >= 30.0:
        recommendations.append({
            "kind": "SPEC_CLARITY",
            "severity": "medium",
            "auto_applied": False,
            "detail": f"HAR escalation rate is {har_rate}% (>=30%): tighten SDD/ODD acceptance criteria before execution.",
        })
    if retry_rate >= 25.0:
        recommendations.append({
            "kind": "RELIABILITY",
            "severity": "medium",
            "auto_applied": False,
            "detail": f"Retry rate is {retry_rate}% (>=25%): inspect failing nodes and consider CodeGraph impact slicing.",
        })
    if savings_samples and avg_savings < 30.0:
        recommendations.append({
            "kind": "TOKEN_ECONOMY",
            "severity": "low",
            "auto_applied": False,
            "detail": f"Average token savings is {avg_savings}% (<30%): enable ContextEnvelope and SDD/ODD slices.",
        })
    reasoning_stats = by_tier.get("reasoning")
    if reasoning_stats and reasoning_stats["runs"] >= 3 and reasoning_stats["completed"] == reasoning_stats["runs"] and reasoning_stats["retries"] == 0:
        recommendations.append({
            "kind": "MODEL_TIER_DOWNGRADE",
            "severity": "low",
            "auto_applied": False,
            "detail": "Reasoning tier has 100% first-pass success with 0 retries: routine nodes may safely downgrade to balanced/fast.",
        })

    return {
        "schema": "se.evaluation/1",
        "total_runs": total,
        "first_pass_success_rate": first_pass_rate,
        "completion_rate": completion_rate,
        "retry_rate": retry_rate,
        "har_escalation_rate": har_rate,
        "avg_token_savings_pct": avg_savings,
        "by_agent": by_agent,
        "by_tier": by_tier,
        "recommendations": recommendations,
    }


def evaluate_project_runs(project_dir: Path | str) -> Dict[str, Any]:
    """Load persisted execution/checkpoint JSON records from ``project_dir`` and evaluate them."""
    root = Path(project_dir).resolve()
    runs: List[Dict[str, Any]] = []

    candidate_dirs = [
        root / ".workflows" / "executions",
        root / "executions",
        root / "runs",
    ]
    for cdir in candidate_dirs:
        if not cdir.is_dir():
            continue
        for jf in sorted(cdir.glob("*.json")):
            try:
                data = json.loads(jf.read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    runs.append(data)
            except Exception:
                continue

    report = evaluate_runs(runs)
    report["project"] = root.name
    return report
