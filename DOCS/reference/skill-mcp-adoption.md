# Skill & MCP Just-in-Time Activation and Adoption Policy

This document defines when `SYSTEM-ENGINEERING` activates existing Skills/MCPs during orchestration and when the coordinator should recommend adopting a new Skill or MCP in managed projects.

## 1. Just-in-Time Activation (Progressive Disclosure)

To minimize prompt token overhead and prevent tool clutter, Skills and MCPs are loaded in two levels via [`SCRIPTS/se_core/skill_mcp_router.py`](../../SCRIPTS/se_core/skill_mcp_router.py):

1. **Level 1 (Catalog Index):** Every node receives only a compact 1-line index (`name` + short `description`, ~15–20 tokens per entry).
2. **Level 2 (On-Demand Injection):** Full `SKILL.md` instructions or MCP tool bindings are injected **only** when:
   - Declarative `triggers` (`task_types`, `file_globs`, `keywords`, `gates`) match the active node.
   - `SCRIPTS/se_core/skills/security.py` reports `risk_level != "high"`.
   - Capability intersection (`agent.permissions ∩ task.authorized_actions`) permits the required access level (strict `DENY` precedence: read-only agents never receive write-capable Skills/MCPs).

## 2. Objective Criteria to Recommend Adopting a New Skill or MCP

The coordinator recommends adopting a new Skill or MCP **only** when at least one objective signal is met (evaluated by `recommend_adoption()`):

| Signal | Recommended Artifact | Rationale |
|---|---|---|
| Same manual procedure, checklist, or failure repeats **>= 3 times** | **Skill** (`SKILLS/`) | Captures reusable domain knowledge and local scripts with zero extra runtime infrastructure |
| Workflow requires **live data or authenticated actions** on an external system (GitHub, DB, Sentry, Cloud, Docs) | **MCP Server** | Avoids manual copy/paste, brittle scraping, and raw secrets in prompts |
| Measured benchmark shows **>= 30% token reduction** or eliminates recurring failures | **Skill or MCP** (with `EVD`) | Provable ROI in cost and reliability |

## 3. Mandatory Governance Checklist Before Adoption

1. **Security scan:** passes `skills/security.py` with `risk_level != "high"` (no `curl|bash`, no opaque execution, no plaintext secrets).
2. **Least privilege:** starts read-only by default; external mutations require explicit `authorized_actions` or a `HAR`.
3. **Multi-runtime portability:** representable in `SCRIPTS/se_core/adapter_ir.py` across all supported targets (including Antigravity) with zero `{env:...}` leaks.
4. **Traceability:** introducing a permanent capability for `MANAGED` projects requires a short `ADR` and explicit owner approval.
