"""Skill Discovery Engine for SYSTEM-ENGINEERING.

Discovers skills matching project capabilities by analyzing:
- Project profile (domains, agents, skills, criticality)
- Skill registry metadata (capabilities, scope, compatibility)
- Policy constraints (approval, experimental, limits)

Produces ranked candidates with match scores and reasoning.
"""

from __future__ import annotations

import json
import random
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple
from dataclasses import dataclass, asdict

from ..paths import repo_root, load_json, now_utc
from ..schemas import load_schemas, validate


@dataclass
class SkillMatch:
    """A single skill match with scoring and reasoning."""
    skill_id: str
    skill_name: str
    version: str
    match_score: float
    matched_capabilities: List[str]
    reason: str
    source: str  # canonical, project, external
    status: str  # available, installed, deprecated, experimental
    requires_approval: bool

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class SkillDiscovery:
    """Skill Discovery Engine.

    Matches project capabilities to available skills using:
    - Direct capability matching
    - Domain/agent affinity
    - Dependency analysis
    - Policy compliance
    """

    def __init__(self, root: Optional[Path] = None):
        self.root = Path(root) if root else repo_root()
        self._schemas = None
        self._skill_registry = None
        self._skill_catalog = None

    @property
    def schemas(self) -> Dict[str, Any]:
        if self._schemas is None:
            self._schemas = load_schemas(repo_root())
        return self._schemas

    def discover(
        self,
        project_id: str,
        capabilities: Optional[List[str]] = None,
        project_profile: Optional[Dict[str, Any]] = None,
        policy: Optional[Dict[str, Any]] = None,
        author: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Discover skills matching project capabilities.

        Args:
            project_id: Target project (e.g., PRJ-EXAMPLE)
            capabilities: Explicit capabilities to match (e.g., ["verification", "testing"])
            project_profile: Project profile to infer capabilities from
            policy: Discovery policy overrides
            author: Requesting author

        Returns:
            Discovery result as dict (validated against result schema)
        """
        # Load project manifest - find project dir by project_id
        project_dir = None
        for p in (self.root / "PROJECTS").glob("*"):
            if (p / "PROJECT.json").exists():
                from ..artifacts import read_manifest
                manifest = read_manifest(p)
                if manifest.get("project_id") == project_id:
                    project_dir = p
                    break
        if project_dir is None:
            raise ValueError(f"Project {project_id} not found")

        from ..artifacts import read_manifest
        manifest = read_manifest(project_dir)

        # Determine capabilities to match
        target_capabilities = set(capabilities or [])

        # Infer from project profile if provided
        if project_profile:
            target_capabilities.update(self._infer_capabilities(project_profile))

        # Infer from manifest if no explicit capabilities
        if not target_capabilities:
            target_capabilities.update(self._infer_from_manifest(manifest))

        # Canonical ids come from the registry; anything else is legacy free-form
        # vocabulary and may only use the keyword fallback.
        known, available = self._capability_state()
        canonical_requested = target_capabilities & known
        free_form_requested = target_capabilities - known
        # Free-form terms are not registry IDs, so availability cannot cover them.
        no_skill_needed = (
            bool(canonical_requested)
            and canonical_requested <= available
            and not free_form_requested
        )

        # Apply policy once, before matching so candidates carry the real decision.
        policy = policy or {}
        max_candidates = policy.get("max_candidates", 10)
        require_approval = bool(policy.get("require_approval", True))
        include_experimental = bool(policy.get("include_experimental", False))

        candidates = self._match_skills(
            target_capabilities,
            self._load_skill_registry(),
            canonical_capabilities=known,
            available_capabilities=available,
            require_approval=require_approval,
            no_skill_needed=no_skill_needed,
        )
        candidates = self._filter_candidates(candidates, include_experimental)
        candidates = sorted(candidates, key=lambda c: c.match_score, reverse=True)[:max_candidates]

        covered = canonical_requested - available
        covered_by_candidates = set()
        for candidate in candidates:
            covered_by_candidates.update(covered & set(candidate.matched_capabilities))
        uncovered = covered - covered_by_candidates

        summary = {
            "total_candidates": len(candidates),
            "by_status": self._count_by_status(candidates),
            "approval_required": sum(1 for c in candidates if c.requires_approval),
            "capabilities_existing": sorted(canonical_requested & available),
            "capabilities_covered_by_candidates": sorted(covered_by_candidates),
            "capabilities_uncovered": sorted(uncovered),
            "no_skill_needed": no_skill_needed,
            "capability_vocabulary": {
                "canonical": len(canonical_requested),
                "free_form": len(free_form_requested),
            },
        }
        if author is not None:
            summary["requested_by"] = author

        result = {
            "schema_version": "1",
            "request_id": f"SDR-{random.randint(1000, 9999):04d}",
            "project_id": project_id,
            "discovered_at": now_utc(),
            "capabilities_requested": sorted(target_capabilities),
            "candidates": [c.to_dict() for c in candidates],
            "summary": summary,
        }

        # Validate result against the shipped public contract.
        errors = validate(result, self.schemas.get("skill_discovery_result", {}))
        if errors:
            raise ValueError(f"Discovery result validation failed: {errors}")

        return result

    def _infer_capabilities(self, profile: Dict[str, Any]) -> Set[str]:
        """Infer capabilities from project profile."""
        capabilities = set()

        # From domains
        domains = profile.get("domains", [])
        domain_capability_map = {
            "security": ["verification", "audit", "compliance", "threat-modeling"],
            "software": ["testing", "build", "deployment", "linting", "documentation"],
            "data": ["validation", "transformation", "quality", "pipeline"],
            "infrastructure": ["provisioning", "monitoring", "scaling", "backup"],
        }
        for domain in domains:
            capabilities.update(domain_capability_map.get(domain, []))

        # From required agents
        agents = profile.get("required_agents", [])
        agent_capability_map = {
            "analyst": ["analysis", "research", "discovery"],
            "architect": ["design", "architecture", "decision"],
            "planner": ["planning", "estimation", "scheduling"],
            "security": ["audit", "compliance", "threat-modeling"],
            "documentation": ["documentation", "technical-writing"],
            "explorer": ["discovery", "research", "analysis"],
            "implementer": ["implementation", "coding", "testing"],
            "reviewer": ["review", "quality-assurance", "code-review"],
            "tester": ["testing", "validation", "quality-assurance"],
            "coordinator": ["coordination", "planning", "governance"],
            "devops": ["deployment", "infrastructure", "automation"],
            "documentation": ["documentation", "technical-writing"],
            "visual": ["visual-design", "ui", "frontend"],
        }
        for agent in agents:
            capabilities.update(agent_capability_map.get(agent, []))

        # From inherited skills
        skills = profile.get("inherited_skills", [])
        skill_capability_map = {
            "verification-review": ["verification", "review", "audit"],
            "checkpoint-release": ["release", "checkpoint", "governance"],
            "dbg-systematic": ["debugging", "analysis", "troubleshooting"],
            "impl-tdd": ["tdd", "testing", "implementation"],
            "rev-adversarial": ["adversarial-review", "security", "audit"],
            "visual-frontend-engineering": ["visual-testing", "frontend", "ui"],
        }
        for skill in skills:
            capabilities.update(skill_capability_map.get(skill, []))

        return capabilities

    def _infer_from_manifest(self, manifest: Dict[str, Any]) -> Set[str]:
        """Infer capabilities from project manifest."""
        capabilities = set()

        # From domains
        for domain in manifest.get("domains", []):
            if domain == "security":
                capabilities.update(["verification", "audit", "compliance"])
            elif domain == "software":
                capabilities.update(["testing", "build", "deployment"])
            elif domain == "data":
                capabilities.update(["validation", "transformation"])

        # From criticality
        criticality = manifest.get("criticality", "unknown")
        if criticality in ("high", "critical"):
            capabilities.update(["verification", "audit", "compliance"])

        return capabilities

    def _capability_state(self) -> Tuple[Set[str], Set[str]]:
        """Return (known, available) canonical capability ids for this root.

        Some read-only consumers use a minimal root without the capability
        registry. In that case no requested term can be certified as canonical,
        so discovery retains the legacy free-form behavior instead of reading
        another root's registry.
        """
        registry = self.root / "CORE" / "capabilities" / "capabilities.json"
        if not registry.exists():
            return set(), set()

        from ..capabilities import available_capabilities, known_capabilities

        return known_capabilities(self.root), available_capabilities(self.root)

    def _load_skill_registry(self) -> List[Dict[str, Any]]:
        """Load all available skills from registry."""
        if self._skill_registry is not None:
            return self._skill_registry

        skills = []

        # Load canonical skills
        skills_dir = self.root / "SKILLS"
        if skills_dir.exists():
            for skill_dir in skills_dir.glob("*"):
                skill_json = skill_dir / "SKILL.json"
                skill_md = skill_dir / "SKILL.md"
                if skill_json.exists():
                    try:
                        data = json.loads(skill_json.read_text(encoding="utf-8"))
                        data["_source"] = "canonical"
                        data["_dir"] = str(skill_dir)
                        data["_has_md"] = skill_md.exists()
                        skills.append(data)
                    except Exception:
                        pass

        # Load project-specific skills (installed)
        projects_dir = self.root / "PROJECTS"
        if projects_dir.exists():
            for project_dir in projects_dir.glob("*"):
                skills_dir = project_dir / "skills"
                if skills_dir.exists():
                    for skill_dir in skills_dir.glob("*"):
                        skill_json = skill_dir / "SKILL.json"
                        if skill_json.exists():
                            try:
                                data = json.loads(skill_json.read_text(encoding="utf-8"))
                                data["_source"] = "project"
                                data["_project"] = project_dir.name
                                skills.append(data)
                            except Exception:
                                pass

        self._skill_registry = skills
        return skills

    def _load_skill_catalog(self) -> Dict[str, Dict[str, Any]]:
        """Index catalog facts by skill id and name, when a catalog is present."""
        if self._skill_catalog is not None:
            return self._skill_catalog

        indexed = {}
        path = self.root / "CATALOG" / "skills.json"
        if path.exists():
            for entry in load_json(path).get("skills", []):
                for key in (entry.get("id"), entry.get("name")):
                    if key:
                        indexed[key] = entry
        self._skill_catalog = indexed
        return indexed

    def _skill_status(self, skill: Dict[str, Any]) -> Tuple[str, Optional[str]]:
        """Map catalog facts to the result schema's closed status enum.

        ``disabled`` means the skill is still installed but not enabled. The
        public result has no ``disabled`` enum value, so it remains ``installed``
        and the catalog detail is preserved in the match reason. Experimental or
        deprecated validation takes precedence so policy filtering cannot hide it.
        """
        entry = self._load_skill_catalog().get(skill.get("skill_id", ""))
        if entry is None:
            entry = self._load_skill_catalog().get(skill.get("name", ""))
        if entry is None:
            return "available", None

        installation = entry.get("installation_state")
        validation = entry.get("validation_status")
        detail = None
        if installation == "disabled":
            detail = "Catalog installation_state is disabled"

        if validation in ("experimental", "deprecated"):
            return validation, detail
        if installation in ("installed", "disabled"):
            return "installed", detail
        if installation in ("available", "experimental", "deprecated"):
            return installation, detail
        if validation in ("available", "installed"):
            return validation, detail
        return "available", detail

    @staticmethod
    def _declared_capabilities(skill: Dict[str, Any]) -> Set[str]:
        """Read capability ids without iterating the required/optional object."""
        declared = set()
        contract = skill.get("capabilities") or {}
        if isinstance(contract, dict):
            for kind in ("required", "optional"):
                values = contract.get(kind) or []
                if isinstance(values, list):
                    declared.update(value for value in values if isinstance(value, str))

        metadata = skill.get("metadata") or {}
        if isinstance(metadata, dict):
            values = metadata.get("capabilities")
            if isinstance(values, list):
                declared.update(value for value in values if isinstance(value, str))
        return declared

    def _match_skills(
        self,
        capabilities: Set[str],
        skills: List[Dict],
        canonical_capabilities: Set[str],
        available_capabilities: Set[str],
        require_approval: bool,
        no_skill_needed: bool,
    ) -> List:
        """Match canonical ids exactly and other vocabulary by keyword only."""
        canonical_requested = capabilities & canonical_capabilities
        free_form_requested = capabilities - canonical_capabilities
        candidates = []

        for skill in skills:
            declared = self._declared_capabilities(skill)
            canonical_matches = canonical_requested & declared

            description = str(skill.get("description", "")).lower()
            name = str(skill.get("name", "")).lower()
            keyword_matches = {
                capability
                for capability in free_form_requested
                if capability.lower() in description or capability.lower() in name
            }
            matched = canonical_matches | keyword_matches
            if capabilities and not matched:
                continue

            score = len(matched) / len(capabilities) if capabilities else 0.5
            reason_parts = []
            needed_matches = canonical_matches - available_capabilities
            existing_matches = canonical_matches & available_capabilities
            if needed_matches:
                reason_parts.append(
                    "Canonical capability ID match: " + ", ".join(sorted(needed_matches))
                )
            if existing_matches:
                reason_parts.append(
                    "Canonical capability ID match (already available in the system; "
                    "complementary): " + ", ".join(sorted(existing_matches))
                )
            if keyword_matches:
                reason_parts.append(
                    "Keyword fallback match for non-canonical capability vocabulary: "
                    + ", ".join(sorted(keyword_matches))
                )
            if not capabilities:
                reason_parts.append("No specific capabilities requested; skill available")
            if no_skill_needed:
                reason_parts.append(
                    "Complementary candidate only: all requested canonical capabilities "
                    "are already available in the system"
                )

            status, status_detail = self._skill_status(skill)
            if status_detail:
                reason_parts.append(status_detail)
            candidates.append(
                SkillMatch(
                    skill_id=skill.get("skill_id", ""),
                    skill_name=skill.get("name", ""),
                    version=skill.get("version", "0.1.0"),
                    match_score=round(score, 3),
                    matched_capabilities=sorted(matched),
                    reason="; ".join(reason_parts),
                    source=skill.get("_source", "unknown"),
                    status=status,
                    requires_approval=require_approval,
                )
            )

        return candidates

    def _filter_candidates(self, candidates: List, include_experimental: bool) -> List:
        """Filter candidates based on policy."""
        filtered = []
        for c in candidates:
            if c.status == "experimental" and not include_experimental:
                continue
            if c.status == "deprecated":
                continue
            filtered.append(c)
        return filtered

    def _count_by_status(self, candidates: List) -> Dict[str, int]:
        counts = {}
        for c in candidates:
            counts[c.status] = counts.get(c.status, 0) + 1
        return counts


def discover_skills(
    project_id: str,
    capabilities: Optional[List[str]] = None,
    project_profile: Optional[Dict[str, Any]] = None,
    policy: Optional[Dict[str, Any]] = None,
    author: Optional[str] = None,
    root: Optional[Path] = None,
) -> Dict[str, Any]:
    """Convenience function for skill discovery."""
    discovery = SkillDiscovery(root)
    return discovery.discover(project_id, capabilities, project_profile, policy, author)
