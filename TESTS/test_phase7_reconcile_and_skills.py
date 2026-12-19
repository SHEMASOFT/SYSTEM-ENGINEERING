"""v0.17.0 tests: `se reconcile`, CLI/MCP surfaces, decision/spike skills & JIT routing."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import support  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "SCRIPTS"))
from se_core.mcp.skill_server import SkillServer  # noqa: E402
from se_core.opencode.validators import validate_skill  # noqa: E402
from se_core.paths import load_json  # noqa: E402
from se_core.reconcile import reconcile_project  # noqa: E402
from se_core.schemas import validate  # noqa: E402
from se_core.skill_mcp_router import route_skills_and_mcps  # noqa: E402


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _write_json(path: Path, data) -> None:
    _write_text(path, json.dumps(data, ensure_ascii=False, indent=2))


def _project(root: Path, **overrides) -> Path:
    project = root / "proj"
    manifest = {
        "schema_version": "1",
        "project_id": "PRJ-RECONCILE",
        "name": "Reconcile Test",
        "description": "Reconcile fixture. Lifecycle: ACTIVE.",
        "owner": "tester",
        "domains": ["software"],
        "criticality": "unknown",
        "lifecycle_state": "ACTIVE",
        "blocked": False,
        "version": "0.1.0",
        "created_at": "2026-01-01T00:00:00Z",
        "updated_at": "2026-01-01T00:00:00Z",
        "master_system_version": "0.17.0",
        "source": "test",
        "metadata": {},
    }
    manifest.update(overrides)
    _write_json(project / "PROJECT.json", manifest)
    return project


def _discovery(project: Path, resolution: dict) -> None:
    _write_json(
        project / "discovery.json",
        {
            "schema_version": "1",
            "summary": "fixture",
            "findings": [],
            "unknowns": [{"id": "UNK-0003", "question": "Stack?", "impact": "Architecture"}],
            "assumptions": [],
            "constraints": [],
            "risks": [],
            "metadata": {"refresh": {"unknowns_resolution": resolution}},
        },
    )


def _adr(project: Path, adr_id: str, status: str, *, closes=None, decision="PostgreSQL") -> None:
    metadata = {}
    if closes is not None:
        metadata["closes_unknown"] = closes
    _write_json(
        project / "decisions" / f"{adr_id}.json",
        {
            "schema_version": "1",
            "decision_id": adr_id,
            "project_id": "PRJ-RECONCILE",
            "category": "architecture",
            "date": "2026-12-19",
            "context": "fixture",
            "problem": "fixture",
            "options_considered": [],
            "decision": decision,
            "reason": "fixture",
            "consequences": "fixture",
            "affected_components": [],
            "status": status,
            "author": "tester",
            "created_at": "2026-12-19T00:00:00Z",
            "updated_at": "2026-12-19T00:00:00Z",
            "related_tasks": [],
            "related_requirements": [],
            "metadata": metadata,
        },
    )


class ReconcileRuleTests(unittest.TestCase):
    def test_clean_project_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = _project(Path(tmp))
            _write_text(project / "docs" / "notes.md", "Documento sin residuos.\n")
            result = reconcile_project(project)
            self.assertEqual(result["schema"], "se.reconcile/1")
            self.assertEqual(result["project_id"], "PRJ-RECONCILE")
            self.assertEqual(result["status"], "PASS")
            self.assertEqual(
                result["summary"], {"total": 0, "high": 0, "medium": 0, "low": 0}
            )
            self.assertEqual(result["findings"], [])

    def test_r1_manifest_lifecycle_drift(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = _project(
                Path(tmp),
                lifecycle_state="ACTIVE",
                description="Historical note. Lifecycle: PLANNING before G2/G3.",
            )
            result = reconcile_project(project)
            self.assertEqual(result["status"], "FAIL")
            findings = [f for f in result["findings"] if f["rule_id"] == "R1"]
            self.assertEqual(len(findings), 1)
            self.assertEqual(findings[0]["severity"], "HIGH")
            self.assertEqual(findings[0]["file"], "PROJECT.json")
            self.assertIn("PLANNING", findings[0]["summary"])
            self.assertTrue(findings[0]["suggested_action"])

    def test_r2_open_unknown_already_closed_by_accepted_adr(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = _project(
                Path(tmp),
                description="Open: stack (UNK-0003).",
            )
            _discovery(project, {"UNK-0003": "OPEN - pending owner decision"})
            _adr(project, "ADR-0006", "ACCEPTED", closes="UNK-0003")
            result = reconcile_project(project)
            self.assertEqual(result["status"], "FAIL")
            findings = [f for f in result["findings"] if f["rule_id"] == "R2"]
            self.assertEqual(len(findings), 1)
            self.assertEqual(findings[0]["severity"], "HIGH")
            self.assertIn("UNK-0003", findings[0]["summary"])
            self.assertIn("ADR-0006", findings[0]["summary"])

    def test_r2_resolved_unknown_with_non_accepted_adr(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = _project(Path(tmp))
            _discovery(project, {"UNK-0003": "RESOLVED - decision recorded"})
            _adr(project, "ADR-0006", "PROPOSED", closes="UNK-0003")
            result = reconcile_project(project)
            findings = [f for f in result["findings"] if f["rule_id"] == "R2"]
            self.assertEqual(len(findings), 1, result)
            self.assertEqual(findings[0]["severity"], "HIGH")
            self.assertEqual(findings[0]["file"], "decisions/ADR-0006.json")
            self.assertIn("PROPOSED", findings[0]["summary"])

    def test_r2_accepts_closes_unknowns_list(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = _project(Path(tmp))
            _discovery(project, {"UNK-0003": "UNRESOLVED"})
            _write_json(
                project / "decisions" / "ADR-0007.json",
                {
                    "decision_id": "ADR-0007",
                    "status": "ACCEPTED",
                    "decision": "PostgreSQL",
                    "metadata": {"closes_unknowns": ["UNK-0003"]},
                },
            )
            result = reconcile_project(project)
            self.assertTrue(any(f["rule_id"] == "R2" for f in result["findings"]), result)

    def test_r3_placeholder_and_unreferenced_draft_sdds(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = _project(Path(tmp))
            _write_json(
                project / "sdds" / "SDD-0001.json",
                {"sdd_id": "SDD-0001", "title": "Test SDD", "status": "DRAFT"},
            )
            _write_json(
                project / "sdds" / "SDD-0002.json",
                {"sdd_id": "SDD-0002", "title": "Dominio de prueba", "status": "DRAFT"},
            )
            result = reconcile_project(project)
            self.assertEqual(result["status"], "WARN")
            findings = [f for f in result["findings"] if f["rule_id"] == "R3"]
            self.assertEqual(len(findings), 2, findings)
            self.assertTrue(all(f["severity"] == "MEDIUM" for f in findings))
            self.assertEqual(
                sorted(f["file"] for f in findings),
                ["sdds/SDD-0001.json", "sdds/SDD-0002.json"],
            )

    def test_r3_referenced_non_placeholder_draft_is_not_flagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = _project(Path(tmp))
            _write_json(
                project / "sdds" / "SDD-0003.json",
                {"sdd_id": "SDD-0003", "title": "Diseño real", "status": "DRAFT"},
            )
            _write_json(
                project / "tasks" / "TASK-0001.json",
                {"task_id": "TASK-0001", "title": "Implementa SDD-0003"},
            )
            result = reconcile_project(project)
            self.assertEqual([f for f in result["findings"] if f["rule_id"] == "R3"], [])
            self.assertEqual(result["status"], "PASS")

    def test_r4_truncated_markdown_residue(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = _project(Path(tmp))
            _write_text(
                project / "docs" / "SDD" / "roto.md",
                "# Documento\n\nContenido.\n<tool_call><function=edit>\n</tool_call>\n",
            )
            result = reconcile_project(project)
            self.assertEqual(result["status"], "FAIL")
            findings = [f for f in result["findings"] if f["rule_id"] == "R4"]
            self.assertEqual(len(findings), 1)
            self.assertEqual(findings[0]["severity"], "HIGH")
            self.assertEqual(findings[0]["file"], "docs/SDD/roto.md")
            self.assertIn("<tool_call>", findings[0]["summary"])

    def test_r4_inline_code_mention_is_documentation_not_residue(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = _project(Path(tmp))
            _write_text(
                project / "docs" / "informe.md",
                "El archivo terminaba con el residuo `<tool_call>` y `</tool_call>`.\n",
            )
            result = reconcile_project(project)
            self.assertEqual([f for f in result["findings"] if f["rule_id"] == "R4"], [])
            self.assertEqual(result["status"], "PASS")

    def test_r5_stale_sdd_decision_note(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = _project(Path(tmp))
            _adr(project, "ADR-0002", "ACCEPTED", decision="Confirm SQLite as the local storage decision.")
            _write_text(
                project / "docs" / "SDD" / "13-aplicaciones-y-offline.md",
                "- SQLite está propuesta (no confirmada como decisión).\n",
            )
            _write_text(
                project / "docs" / "DECISIONES-VACIOS-PENDIENTE.md",
                "- SQLite propuesta no confirmada todavía.\n",
            )
            result = reconcile_project(project)
            self.assertEqual(result["status"], "WARN")
            findings = [f for f in result["findings"] if f["rule_id"] == "R5"]
            self.assertEqual(len(findings), 2, findings)
            self.assertTrue(all(f["severity"] == "MEDIUM" for f in findings))
            self.assertTrue(all("SQLite" in f["summary"] for f in findings))

    def test_findings_sorted_deterministically_by_severity_rule_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = _project(
                Path(tmp),
                description="Lifecycle: DISCOVERY.",
            )
            _write_text(project / "docs" / "a.md", "<tool_call>\n")
            _adr(project, "ADR-0002", "ACCEPTED", decision="Confirm SQLite locally.")
            _write_text(
                project / "docs" / "SDD" / "z.md",
                "- SQLite está propuesta (no confirmada como decisión).\n",
            )
            first = reconcile_project(project)
            second = reconcile_project(project)
            self.assertEqual(first, second)
            rules = [f["rule_id"] for f in first["findings"]]
            self.assertEqual(rules, sorted(rules))
            self.assertEqual(rules[0], "R1")
            self.assertEqual(rules[-1], "R5")


class ReconcileCliTests(unittest.TestCase):
    def test_cli_json_pass_and_ascii_safe_cp1252(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = _project(Path(tmp))
            _write_json(
                project / "sdds" / "SDD-0001.json",
                {"sdd_id": "SDD-0001", "title": "Test SDD ñandú", "status": "DRAFT"},
            )
            code, out = support.run_cli("reconcile", "--project", str(project), "--json")
            # cp1252-safe: ensure_ascii=True escapes the non-ASCII title.
            self.assertEqual(out.encode("cp1252"), out.encode("ascii"))
            payload = json.loads(out)
            self.assertEqual(payload["schema"], "se.reconcile/1")
            self.assertEqual(payload["status"], "WARN")
            self.assertIn("ñandú", payload["findings"][0]["summary"])
            # WARN without --strict exits 0; with --strict exits 1.
            self.assertEqual(code, 0, out)
            strict_code, _ = support.run_cli(
                "reconcile", "--project", str(project), "--json", "--strict"
            )
            self.assertEqual(strict_code, 1)

    def test_cli_fail_exit_code_and_human_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = _project(Path(tmp), description="Lifecycle: PLANNING.")
            code, out = support.run_cli("reconcile", "--project", str(project), "--json")
            self.assertEqual(code, 1, out)
            self.assertEqual(json.loads(out)["status"], "FAIL")
            human_code, human = support.run_cli("reconcile", "--project", str(project))
            self.assertEqual(human_code, 1)
            self.assertIn("RECONCILE: FAIL", human)

    def test_cli_missing_project_json_returns_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, out = support.run_cli("reconcile", "--project", tmp, "--json")
            self.assertEqual(code, 1)
            self.assertEqual(json.loads(out)["status"], "FAIL")


class ReconcileMcpToolTests(unittest.TestCase):
    def test_tool_listed_and_returns_envelope(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_json(
                root / "PROJECTS" / "demo" / "PROJECT.json",
                {
                    "schema_version": "1",
                    "project_id": "PRJ-DEMO",
                    "name": "demo",
                    "description": "Lifecycle: ACTIVE.",
                    "lifecycle_state": "ACTIVE",
                },
            )
            server = SkillServer()
            server.project_root = root
            self.assertIn(
                "skill_project_reconcile",
                [tool["name"] for tool in server.list_tools()],
            )
            result = server.call_tool("skill_project_reconcile", {"project": "demo"})
            self.assertEqual(result["schema"], "se.reconcile/1")
            self.assertEqual(result["project_id"], "PRJ-DEMO")
            self.assertEqual(result["status"], "PASS")

    def test_tool_rejects_path_traversal(self):
        server = SkillServer()
        for bad in ("../SCRIPTS", "..\\SCRIPTS", "a/b", ".."):
            with self.subTest(project=bad):
                result = server.call_tool("skill_project_reconcile", {"project": bad})
                self.assertIn("error", result)


class NewSkillsAndRoutingTests(unittest.TestCase):
    NEW_SKILLS = ("architecture-decision-gate", "spike-and-dogfood")

    def test_skills_validate_and_sidecars_match_contract(self):
        skills_root = Path(support.REPO_ROOT) / "SKILLS"
        schemas = support.schemas()["skill_contract"]
        for name in self.NEW_SKILLS:
            with self.subTest(skill=name):
                errors = validate_skill(skills_root / name / "SKILL.md", name)
                self.assertEqual(errors, [], f"{name}: {errors}")
                sidecar = load_json(skills_root / name / "SKILL.json")
                self.assertEqual(validate(sidecar, schemas), [])
                self.assertEqual(sidecar["skill_kind"], "workflow")
                self.assertEqual(sidecar["version"], "0.1.0")
                self.assertTrue(sidecar["triggers"]["keywords"])

    def test_catalog_registers_both_installed_validated_with_antigravity(self):
        catalog = load_json(Path(support.REPO_ROOT) / "CATALOG" / "skills.json")
        by_name = {skill["name"]: skill for skill in catalog["skills"]}
        for name in self.NEW_SKILLS:
            with self.subTest(skill=name):
                entry = by_name[name]
                self.assertEqual(entry["installation_state"], "installed")
                self.assertEqual(entry["validation_status"], "validated")
                self.assertEqual(entry["source"], "se-native")
                self.assertIn("antigravity", entry["supported_runtimes"])
                self.assertTrue((Path(support.REPO_ROOT) / entry["path"]).is_dir())
        ids = [skill["id"] for skill in catalog["skills"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(by_name["architecture-decision-gate"]["id"], "SK-0010")
        self.assertEqual(by_name["spike-and-dogfood"]["id"], "SK-0011")

    def test_jit_router_activates_decision_skill_on_adr_keywords(self):
        node = {
            "node_id": "n1",
            "agent": "architect",
            "action": "Evaluate architecture decision ADR for UNK-0003 stack",
            "inputs": {"title": "Architecture decision"},
        }
        routed = route_skills_and_mcps(
            Path(support.REPO_ROOT), node, agent_permissions=["READ"],
            task_authorized_actions=["READ"],
        )
        names = [skill["name"] for skill in routed["activated_skills"]]
        self.assertIn("architecture-decision-gate", names)
        self.assertEqual(routed["blocked_skills"], [])

    def test_jit_router_activates_spike_skill_on_dogfood_keywords(self):
        node = {
            "node_id": "n2",
            "agent": "implementer",
            "action": "Run spike dogfood integration PoC",
            "inputs": {"title": "Spike and dogfood"},
        }
        routed = route_skills_and_mcps(
            Path(support.REPO_ROOT), node, agent_permissions=["READ"],
            task_authorized_actions=["READ"],
        )
        names = [skill["name"] for skill in routed["activated_skills"]]
        self.assertIn("spike-and-dogfood", names)
        self.assertNotIn("architecture-decision-gate", names)
        self.assertEqual(routed["blocked_skills"], [])

    def test_jit_router_does_not_activate_unrelated_node(self):
        node = {
            "node_id": "n3",
            "agent": "tester",
            "action": "Run unrelated unit suite",
            "inputs": {"title": "Tarea sin relación"},
        }
        routed = route_skills_and_mcps(
            Path(support.REPO_ROOT), node, agent_permissions=["READ"],
            task_authorized_actions=["READ"],
        )
        names = [skill["name"] for skill in routed["activated_skills"]]
        self.assertNotIn("architecture-decision-gate", names)
        self.assertNotIn("spike-and-dogfood", names)


if __name__ == "__main__":
    unittest.main()
