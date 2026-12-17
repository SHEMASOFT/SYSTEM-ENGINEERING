"""Just-in-Time Skill & MCP Router + Adoption Governance Evaluator (v0.14.0 / Increment 4.3).

Implements 2-level Progressive Disclosure:
- Level 1 (always loaded): compact ~15-20 token catalog entry per skill/MCP.
- Level 2 (on demand): full skill body / MCP tool binding loaded ONLY when
  declarative triggers match the node, ``skills/security.py`` reports
  ``risk_level != "high"``, and capability intersection (strict ``DENY``)
  allows it.
"""

from __future__ import annotations

import fnmatch
from pathlib import Path
from typing import Any, Dict, List, Sequence

from .orchestration.context_envelope import estimate_tokens
from .paths import load_json
from .skills.security import scan_skill_dir


_WRITE_PERMISSIONS = {"WRITE_FILES", "WRITE_MEMORY", "EXECUTE_COMMANDS", "DESTRUCTIVE"}


def _matches_triggers(
    triggers: Dict[str, Any],
    *,
    task_type: str,
    text_blob: str,
    changed_files: Sequence[str],
    gate_id: str,
) -> bool:
    if not triggers:
        return False

    t_types = {str(x).lower() for x in (triggers.get("task_types") or [])}
    if task_type and task_type.lower() in t_types:
        return True

    t_gates = {str(x).upper() for x in (triggers.get("gates") or [])}
    if gate_id and gate_id.upper() in t_gates:
        return True

    for kw in triggers.get("keywords") or []:
        if str(kw).lower() in text_blob:
            return True

    for pattern in triggers.get("file_globs") or []:
        pat = str(pattern)
        if any(fnmatch.fnmatch(str(f), pat) for f in changed_files):
            return True

    return False


def _load_skills_catalog(root: Path) -> List[Dict[str, Any]]:
    skills_dir = Path(root) / "SKILLS"
    catalog: List[Dict[str, Any]] = []
    if not skills_dir.is_dir():
        return catalog
    for skill_json in sorted(skills_dir.glob("*/SKILL.json")):
        try:
            meta = load_json(skill_json)
        except Exception:
            continue
        skill_dir = skill_json.parent
        skill_md = skill_dir / "SKILL.md"
        body = skill_md.read_text(encoding="utf-8", errors="replace") if skill_md.exists() else ""
        # Default triggers inferred from tags/name when not explicitly declared
        triggers = dict(meta.get("triggers") or {})
        if not triggers:
            kws = [str(meta.get("name") or skill_dir.name)]
            kws.extend(str(t) for t in (meta.get("tags") or []))
            triggers = {"keywords": [k for k in kws if k]}
        catalog.append({
            "name": str(meta.get("name") or skill_dir.name),
            "description": str(meta.get("description") or "")[:140],
            "triggers": triggers,
            "requires_write": bool(meta.get("requires_write", False)),
            "skill_dir": skill_dir,
            "body": body,
        })
    return catalog


def route_skills_and_mcps(
    root: Path,
    node: Dict[str, Any],
    *,
    agent_permissions: Sequence[str] = (),
    task_authorized_actions: Sequence[str] = (),
    changed_files: Sequence[str] = (),
    mcp_catalog: Sequence[Dict[str, Any]] = (),
    skills_override: Sequence[Dict[str, Any]] | None = None,
    project_dir: Path | None = None,
) -> Dict[str, Any]:
    """Select Level-1 index + Level-2 just-in-time skills/MCPs with strict security/DENY gates."""
    skills = list(skills_override) if skills_override is not None else _load_skills_catalog(root)

    effective_changed_files = list(changed_files)
    codegraph_expanded_files: List[str] = []
    if project_dir is not None and changed_files:
        from .codegraph import build_project_graph, path_to_module_id, query_impact

        graph = build_project_graph(project_dir)
        by_id = {n["id"]: n["path"] for n in graph.get("nodes", []) if "id" in n}
        extra: set[str] = set()
        for cf in changed_files:
            mod = path_to_module_id(cf)
            if not mod:
                continue
            for dep in query_impact(graph, mod, depth=1).get("dependents", []):
                dep_path = by_id.get(dep)
                if dep_path and dep_path not in effective_changed_files:
                    extra.add(dep_path)
        codegraph_expanded_files = sorted(extra)
        effective_changed_files.extend(codegraph_expanded_files)

    agent_perms = {str(p).upper() for p in agent_permissions}
    task_perms = {str(p).upper() for p in task_authorized_actions}
    # Strict intersection when both are declared; read-only if write not permitted
    effective_perms = (agent_perms & task_perms) if (agent_perms and task_perms) else agent_perms
    can_write = bool(effective_perms & _WRITE_PERMISSIONS)

    inputs = node.get("inputs") or {}
    task_type = str(inputs.get("type") or node.get("type") or "")
    gate_id = str(node.get("gate") or "")
    text_blob = " ".join([
        str(node.get("node_id") or ""),
        str(node.get("agent") or ""),
        str(node.get("action") or ""),
        str(inputs.get("title") or ""),
    ]).lower()

    level1_index: List[Dict[str, str]] = []
    activated_skills: List[Dict[str, Any]] = []
    blocked_skills: List[Dict[str, str]] = []

    raw_eager_payload = {
        "skills": [{"name": s["name"], "body": s.get("body", "")} for s in skills],
        "mcps": list(mcp_catalog),
    }
    raw_tokens = estimate_tokens(raw_eager_payload)

    for skill in skills:
        name = skill["name"]
        level1_index.append({"name": name, "description": skill.get("description", "")})

        if not _matches_triggers(
            skill.get("triggers") or {},
            task_type=task_type,
            text_blob=text_blob,
            changed_files=effective_changed_files,
            gate_id=gate_id,
        ):
            continue

        # Security scan gate (fail-closed on high risk)
        skill_dir = skill.get("skill_dir")
        if skill_dir is not None and Path(skill_dir).is_dir():
            sdir = Path(skill_dir)
            sjson_path = sdir / "SKILL.json"
            sjson = load_json(sjson_path) if sjson_path.exists() else {"name": name}
            scan = scan_skill_dir(sdir, skill.get("body", ""), sjson)
            if scan.get("risk_level") == "high":
                blocked_skills.append({"name": name, "reason": "security_high_risk"})
                continue

        # Strict DENY precedence on write-capable skills for read-only agents
        if skill.get("requires_write") and not can_write:
            blocked_skills.append({"name": name, "reason": "capability_deny_write"})
            continue

        activated_skills.append({
            "name": name,
            "description": skill.get("description", ""),
            "body": skill.get("body", ""),
        })

    activated_mcps: List[Dict[str, Any]] = []
    blocked_mcps: List[Dict[str, str]] = []
    for mcp in mcp_catalog:
        mname = str(mcp.get("name") or "")
        if not _matches_triggers(
            mcp.get("triggers") or {},
            task_type=task_type,
            text_blob=text_blob,
            changed_files=effective_changed_files,
            gate_id=gate_id,
        ):
            continue
        if mcp.get("requires_write") and not can_write:
            blocked_mcps.append({"name": mname, "reason": "capability_deny_write"})
            continue
        activated_mcps.append(dict(mcp))

    routed_payload = {
        "level1_index": level1_index,
        "activated_skills": activated_skills,
        "activated_mcps": activated_mcps,
    }
    routed_tokens = estimate_tokens(routed_payload)
    tokens_saved = max(0, raw_tokens - routed_tokens)
    savings_pct = round((tokens_saved / raw_tokens) * 100.0, 2) if raw_tokens > 0 else 0.0

    return {
        "level1_index": level1_index,
        "activated_skills": activated_skills,
        "blocked_skills": blocked_skills,
        "activated_mcps": activated_mcps,
        "blocked_mcps": blocked_mcps,
        "codegraph_expanded_files": codegraph_expanded_files,
        "metrics": {
            "raw_tokens": raw_tokens,
            "routed_tokens": routed_tokens,
            "tokens_saved": tokens_saved,
            "savings_pct": savings_pct,
        },
    }


def recommend_adoption(observations: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Evaluate observed project friction and recommend adopting a Skill or MCP only on objective criteria.

    Criteria:
    1. Repeated local procedure/error (``occurrences >= 3``) -> recommend ``SKILL``.
    2. Authenticated external system boundary (``external_system=True``) -> recommend ``MCP``.
    3. Measured token reduction (``estimated_token_savings_pct >= 30``) -> recommend ``SKILL`` or ``MCP``.
    """
    recommendations: List[Dict[str, Any]] = []
    for obs in observations:
        name = str(obs.get("name") or "unnamed")
        occurrences = int(obs.get("occurrences", 0) or 0)
        external = bool(obs.get("external_system", False))
        savings_pct = float(obs.get("estimated_token_savings_pct", 0.0) or 0.0)

        reasons: List[str] = []
        if external:
            reasons.append("authenticated_external_boundary")
        if occurrences >= 3:
            reasons.append(f"repeated_pattern({occurrences}x)")
        if savings_pct >= 30.0:
            reasons.append(f"token_savings({savings_pct:.1f}%)")

        if not reasons:
            continue

        kind = "MCP" if external else "SKILL"
        recommendations.append({
            "name": name,
            "recommended_kind": kind,
            "reasons": reasons,
            "governance_checklist": [
                "pass skills/security.py with risk_level != high",
                "default read-only permissions; write requires authorized_actions or HAR",
                "representable in adapter_ir.py across all supported targets with zero {env:...} leaks",
                "record short ADR + owner approval before enabling in MANAGED projects",
            ],
        })
    return recommendations
