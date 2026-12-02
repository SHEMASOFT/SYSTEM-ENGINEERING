"""Tests for ``se install`` (operator setup for a runtime).

Hermetic: every external boundary (platform, executable lookup, subprocess runner)
is injected, so these tests never spawn the real ``opencode`` CLI and never mutate a
real OpenCode configuration.
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import support  # noqa: E402

from se_core import install  # noqa: E402
from se_core import lifecycle_state as lc  # noqa: E402
from se_core import transaction  # noqa: E402


class DetectOsTests(unittest.TestCase):
    def test_windows(self):
        self.assertEqual(install.detect_os("win32"), "windows")

    def test_linux(self):
        for value in ("linux", "linux2"):
            self.assertEqual(install.detect_os(value), "linux")

    def test_macos(self):
        self.assertEqual(install.detect_os("darwin"), "macos")

    def test_current_platform_is_supported(self):
        self.assertIn(install.detect_os(), install.SUPPORTED_OS)

    def test_unknown_platform_raises(self):
        with self.assertRaises(ValueError):
            install.detect_os("plan9")


class LoadMcpTemplatesTests(unittest.TestCase):
    def test_loads_all_four_servers(self):
        templates = install.load_mcp_templates(support.REPO_ROOT)
        keys = [t["key"] for t in templates]
        self.assertEqual(
            keys, ["context7", "filesystem", "memory-server", "skill-server"]
        )

    def test_template_records_expose_command_and_args(self):
        by_key = {t["key"]: t for t in install.load_mcp_templates(support.REPO_ROOT)}
        self.assertTrue(by_key["context7"]["command"])
        self.assertIsInstance(by_key["context7"]["args"], list)
        self.assertIsInstance(by_key["filesystem"]["env"], dict)

    def test_context7_is_pinned_to_a_working_release(self):
        # 4.4.4 ships an exports map pointing at dist/index.mjs, which is
        # missing from the published tarball; npx exits before the handshake.
        by_key = {t["key"]: t for t in install.load_mcp_templates(support.REPO_ROOT)}
        self.assertIn("@upstash/context7-mcp@4.4.0", by_key["context7"]["args"])

    def test_registered_name_can_differ_from_key(self):
        by_key = {t["key"]: t for t in install.load_mcp_templates(support.REPO_ROOT)}
        self.assertEqual(by_key["skill-server"]["key"], "skill-server")
        self.assertEqual(by_key["skill-server"]["name"], "se-skill-server")

    def test_template_path_is_relative(self):
        for template in install.load_mcp_templates(support.REPO_ROOT):
            self.assertFalse(Path(template["template"]).is_absolute())
            self.assertTrue(template["template"].startswith("TEMPLATES/"))


class SelectServersTests(unittest.TestCase):
    def setUp(self):
        self.templates = install.load_mcp_templates(support.REPO_ROOT)

    def test_all_by_default(self):
        self.assertEqual(
            install.select_servers(self.templates),
             ["context7", "filesystem", "memory-server", "skill-server"],
        )

    def test_with_selects_subset(self):
        self.assertEqual(
            install.select_servers(self.templates, with_list="filesystem,context7"),
            ["context7", "filesystem"],
        )

    def test_with_accepts_spaces(self):
        self.assertEqual(
            install.select_servers(self.templates, with_list=" filesystem , skill-server "),
            ["filesystem", "skill-server"],
        )

    def test_unknown_server_raises(self):
        with self.assertRaises(ValueError):
            install.select_servers(self.templates, with_list="filesystem,nope")


class BuildPlanTests(unittest.TestCase):
    def _plan(self, **over):
        kwargs = dict(
            os_name="windows",
            se_root=support.REPO_ROOT,
            project=support.REPO_ROOT,
            dry_run=True,
        )
        kwargs.update(over)
        return install.build_plan(**kwargs)

    def test_plan_core_fields(self):
        plan = self._plan()
        self.assertEqual(plan["os"], "windows")
        self.assertEqual(plan["scope"], "project")
        self.assertTrue(plan["dry_run"])
        self.assertEqual(plan["status"], "PASS")
        self.assertIn("se_root", plan)
        self.assertIn("project", plan)

    def test_plan_lists_servers(self):
        plan = self._plan()
        self.assertEqual(
            plan["servers"],
             ["context7", "filesystem", "memory-server", "skill-server"],
        )

    def test_global_scope_recorded(self):
        plan = self._plan(scope="global")
        self.assertEqual(plan["scope"], "global")

    def test_env_vars_from_templates(self):
        plan = self._plan()
        self.assertIn("CONTEXT7_API_KEY", plan["env_vars"])
        self.assertIn("SE_ROOT", plan["env_vars"])
        self.assertIn("SE_PROJECT_ROOT", plan["env_vars"])

    def test_no_register_recorded(self):
        plan = self._plan(register=False)
        self.assertFalse(plan["register"])


class RenderPlanTests(unittest.TestCase):
    def _plan(self, **over):
        kwargs = dict(
            os_name="linux",
            se_root=support.REPO_ROOT,
            project=support.REPO_ROOT,
            dry_run=True,
        )
        kwargs.update(over)
        return install.build_plan(**kwargs)

    def test_render_mentions_os_and_dry_run(self):
        text = install.render_plan(self._plan())
        self.assertIn("OS: linux", text)
        self.assertIn("dry-run", text)

    def test_render_lists_servers(self):
        text = install.render_plan(self._plan())
        self.assertIn("context7", text)
        self.assertIn("skill-server", text)

    def test_render_is_deterministic(self):
        plan = self._plan()
        self.assertEqual(install.render_plan(plan), install.render_plan(plan))

    def test_render_no_register_note(self):
        text = install.render_plan(self._plan(register=False))
        self.assertIn("--no-register", text)


class CliInstallDryRunTests(unittest.TestCase):
    def test_dry_run_exit_zero_and_mentions_os(self):
        code, out = support.run_cli("install", "--dry-run")
        self.assertEqual(code, 0, out)
        self.assertIn("OS:", out)
        self.assertIn("dry-run", out)

    def test_dry_run_in_temp_project_writes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, out = support.run_cli("install", "--project", tmp, "--dry-run")
            self.assertEqual(code, 0, out)
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_dry_run_json_envelope(self):
        import json

        code, out = support.run_cli("install", "--dry-run", "--json")
        self.assertEqual(code, 0, out)
        envelope = json.loads(out)
        self.assertEqual(envelope["report"], "se.report/1")
        self.assertEqual(envelope["operation"], "install")
        self.assertIn("details", envelope)
        self.assertEqual(envelope["details"]["os"], install.detect_os())

    def test_all_and_with_are_mutually_exclusive(self):
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            code, _ = support.run_cli("install", "--dry-run", "--all", "--with", "context7")
        self.assertEqual(code, 2)

    def test_server_verification_is_on_by_default_and_can_be_disabled(self):
        from se_core.cli import build_parser

        parser = build_parser()
        self.assertTrue(parser.parse_args(["install"]).verify_servers)
        self.assertFalse(
            parser.parse_args(["install", "--no-verify-servers"]).verify_servers
        )


class ResolvePythonInterpreterTests(unittest.TestCase):
    def test_prefers_python3(self):
        which = lambda name: "/usr/bin/" + name
        self.assertEqual(install.resolve_python_interpreter(which), "python3")

    def test_falls_back_to_python(self):
        self.assertEqual(
            install.resolve_python_interpreter(lambda name: name == "python"), "python"
        )

    def test_none_when_missing(self):
        self.assertIsNone(install.resolve_python_interpreter(lambda name: None))

class PreflightTests(unittest.TestCase):
    def test_all_present_in_declared_order(self):
        which = lambda name: "/usr/bin/" + name
        # With context7 and filesystem selected, node should be included
        items = install.preflight_dependencies("linux", which=which, selected_servers=["context7", "filesystem"])
        self.assertEqual(
            [i["name"] for i in items],
            ["python", "node", "npx", "opencode"],
        )
        for item in items:
            self.assertEqual(item["status"], "PASS", item)
            self.assertTrue(item["guidance"])

    def test_node_is_required_for_selected_mcp_servers(self):
        which = lambda name: "/usr/bin/python3" if name == "python3" else None
        items = {i["name"]: i for i in install.preflight_dependencies(
            "linux", which=which, selected_servers=["context7"]
        )}
        self.assertEqual(items["node"]["status"], "WARN")
        self.assertIn("node", items["node"]["detail"])
        self.assertEqual(items["npx"]["status"], "WARN")
        self.assertIn("npx", items["npx"]["detail"])

    def test_node_is_required_by_the_python_launcher(self):
        which = lambda name: "/usr/bin/" + name
        items = install.preflight_dependencies(
            "linux", which=which, selected_servers=["skill-server"]
        )
        self.assertEqual(
            [i["name"] for i in items],
            ["python", "node", "opencode"],
        )

    def test_node_skipped_when_no_mcp_is_selected(self):
        which = lambda name: "/usr/bin/" + name
        items = install.preflight_dependencies("linux", which=which, selected_servers=[])
        self.assertEqual(
            [i["name"] for i in items],
            ["python", "opencode"],
        )

    def test_missing_reports_warn_with_detail_and_guidance(self):
        items = {i["name"]: i for i in install.preflight_dependencies("windows", which=lambda name: None)}
        self.assertEqual(items["opencode"]["status"], "WARN")
        self.assertIn("not found", items["opencode"]["detail"])
        self.assertIn("opencode", items["opencode"]["guidance"].lower())

    def test_guidance_is_os_specific(self):
        which = lambda name: None
        win = {i["name"]: i for i in install.preflight_dependencies("windows", which=which, selected_servers=["context7"])}
        mac = {i["name"]: i for i in install.preflight_dependencies("macos", which=which, selected_servers=["context7"])}
        self.assertNotEqual(win["node"]["guidance"], mac["node"]["guidance"])

    def test_python_uses_resolved_interpreter(self):
        which = lambda name: name == "python"
        items = {i["name"]: i for i in install.preflight_dependencies("linux", which=which)}
        self.assertEqual(items["python"]["status"], "PASS")
        self.assertIn("python", items["python"]["detail"])


class BuildPlanPreflightTests(unittest.TestCase):
    def test_plan_carries_preflight_and_missing_dependencies(self):
        preflight = [
            {"name": "python", "status": "PASS", "detail": "python3", "guidance": "g", "purpose": "p"},
            {"name": "codegraph", "status": "WARN", "detail": "not found", "guidance": "g", "purpose": "p"},
        ]
        plan = install.build_plan(
            os_name="windows", se_root=support.REPO_ROOT, project=support.REPO_ROOT,
            dry_run=True, preflight=preflight,
        )
        self.assertEqual(plan["preflight"], preflight)
        self.assertEqual(plan["missing_dependencies"], ["codegraph"])


class RenderPreflightTests(unittest.TestCase):
    def test_render_shows_warn_detail_and_guidance(self):
        preflight = [
            {"name": "codegraph", "status": "WARN", "detail": "not found",
             "guidance": "Install CodeGraph.", "purpose": "p"},
        ]
        plan = install.build_plan(
            os_name="windows", se_root=support.REPO_ROOT, project=support.REPO_ROOT,
            dry_run=True, preflight=preflight,
        )
        text = install.render_plan(plan)
        self.assertIn("[WARN] codegraph: not found", text)
        self.assertIn("Install CodeGraph.", text)


class CliPreflightTests(unittest.TestCase):
    def test_dry_run_shows_preflight_section(self):
        code, out = support.run_cli("install", "--dry-run")
        self.assertEqual(code, 0, out)
        self.assertIn("Preflight:", out)


class ResolvePlaceholdersTests(unittest.TestCase):
    def setUp(self):
        self.context = {"se_root": "/se", "se_project_root": "/proj", "project_id": "PRJ-X"}

    def test_resolves_paths_and_project_id_in_args_mode(self):
        self.assertEqual(install.resolve_placeholders("${SE_ROOT}", self.context, env_mode=False), "/se")
        self.assertEqual(install.resolve_placeholders("${SE_PROJECT_ROOT}", self.context, env_mode=False), "/proj")
        self.assertEqual(install.resolve_placeholders("{{project_id}}", self.context, env_mode=False), "PRJ-X")

    def test_unknown_env_ref_is_left_literal_in_args_mode(self):
        self.assertEqual(install.resolve_placeholders("${OTHER}", self.context, env_mode=False), "${OTHER}")

    def test_unknown_env_ref_becomes_runtime_reference_in_env_mode(self):
        self.assertEqual(
            install.resolve_placeholders("${CONTEXT7_API_KEY}", self.context, env_mode=True),
            "{env:CONTEXT7_API_KEY}",
        )


class ProbeMcpServerTests(unittest.TestCase):
    """The runtime check speaks MCP, because --help is not portable across servers."""

    def _script(self, directory, body):
        path = Path(directory) / "fake_mcp.py"
        path.write_text(body, encoding="utf-8")
        return path

    def test_initialize_handshake_reports_server_info(self):
        with tempfile.TemporaryDirectory() as tmp:
            script = self._script(tmp, """
import json, sys
request = json.loads(sys.stdin.readline())
print(json.dumps({
    "jsonrpc": "2.0",
    "id": request["id"],
    "result": {
        "protocolVersion": "2024-11-05",
        "capabilities": {},
        "serverInfo": {"name": "fake-server", "version": "1.2.3"},
    },
}), flush=True)
sys.stdin.readline()
""")
            ok, detail = install.probe_mcp_server(
                {"name": "fake", "command": [sys.executable, str(script)]},
                timeout=10,
            )
        self.assertTrue(ok, detail)
        self.assertIn("fake-server", detail)
        self.assertIn("1.2.3", detail)

    def test_silent_server_is_a_probe_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            script = self._script(tmp, "import time\ntime.sleep(30)\n")
            ok, detail = install.probe_mcp_server(
                {"name": "fake", "command": [sys.executable, str(script)]},
                timeout=1,
            )
        self.assertFalse(ok)
        self.assertIn("initialize", detail)

    def test_missing_executable_is_a_probe_failure(self):
        ok, detail = install.probe_mcp_server(
            {"name": "fake", "command": ["definitely-not-a-real-mcp-xyz"]},
            timeout=1,
        )
        self.assertFalse(ok)
        self.assertIn("not found", detail)

    def test_transient_silence_is_retried_and_can_succeed(self):
        with tempfile.TemporaryDirectory() as tmp:
            flag = Path(tmp) / "warm"
            script = self._script(tmp, f"""
import json, os, sys, time
flag = r"{flag}"
if not os.path.exists(flag):
    with open(flag, "w"):
        pass
    time.sleep(0.2)
    sys.exit(0)
request = json.loads(sys.stdin.readline())
print(json.dumps({{"jsonrpc": "2.0", "id": request["id"],
    "result": {{"serverInfo": {{"name": "flaky", "version": "1"}}}}}}), flush=True)
""")
            ok, detail = install.probe_mcp_server(
                {"name": "flaky", "command": [sys.executable, str(script)]},
                timeout=1, attempts=3, backoff=0,
            )
        self.assertTrue(ok, detail)
        self.assertIn("flaky", detail)

    def test_deterministic_failure_is_not_retried(self):
        sleeps = []
        ok, detail = install.probe_mcp_server(
            {"name": "fake", "command": ["definitely-not-a-real-mcp-xyz"]},
            timeout=1, attempts=3, backoff=1, sleep=sleeps.append,
        )
        self.assertFalse(ok)
        self.assertEqual(sleeps, [])
        self.assertNotIn("intentos", detail)

    def test_exhausted_retries_report_the_attempt_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            script = self._script(tmp, "import time\ntime.sleep(30)\n")
            sleeps = []
            ok, detail = install.probe_mcp_server(
                {"name": "fake", "command": [sys.executable, str(script)]},
                timeout=0.2, attempts=2, backoff=0.01, sleep=sleeps.append,
            )
        self.assertFalse(ok)
        self.assertEqual(len(sleeps), 1)
        self.assertIn("tras 2 intentos", detail)


class VerifyMcpServersTests(unittest.TestCase):
    def setUp(self):
        self.templates = install.load_mcp_templates(support.REPO_ROOT)
        self.preflight = [
            {"name": "python", "status": "PASS", "detail": "python", "guidance": "g", "purpose": "p"},
            {"name": "node", "status": "PASS", "detail": "npx", "guidance": "g", "purpose": "p"},
        ]

    def test_probes_only_npx_servers(self):
        seen = []

        def probe(spec, **kwargs):
            seen.append(spec["name"])
            return True, "ok"

        results = install.verify_mcp_servers(
            self.templates,
            se_root="/se",
            project="/proj",
            project_id="PRJ-X",
            interpreter="python3",
            preflight=self.preflight,
            probe=probe,
        )
        self.assertEqual(seen, ["context7", "filesystem"])
        self.assertEqual([r["server"] for r in results], ["context7", "filesystem"])
        self.assertTrue(all(r["status"] == "PASS" for r in results))

    def test_skips_when_node_preflight_failed(self):
        calls = []
        results = install.verify_mcp_servers(
            self.templates,
            se_root="/se",
            project="/proj",
            project_id="PRJ-X",
            interpreter="python3",
            preflight=[{"name": "node", "status": "WARN"}],
            probe=lambda spec, **kwargs: calls.append(spec) or (True, "ok"),
        )
        self.assertEqual(results, [])
        self.assertEqual(calls, [])

    def test_probe_exception_becomes_warn(self):
        def probe(spec, **kwargs):
            raise RuntimeError("boom")

        results = install.verify_mcp_servers(
            self.templates,
            se_root="/se",
            project="/proj",
            project_id="PRJ-X",
            interpreter="python3",
            preflight=self.preflight,
            probe=probe,
        )
        self.assertTrue(results)
        self.assertTrue(all(r["status"] == "WARN" for r in results))
        self.assertIn("boom", results[0]["detail"])


class BuildRegistrationsTests(unittest.TestCase):
    def setUp(self):
        self.templates = {t["key"]: t for t in install.load_mcp_templates(support.REPO_ROOT)}

    def _preflight(self, missing=()):
        return [
            {"name": name, "status": "WARN" if name in missing else "PASS",
             "detail": "x", "guidance": "g", "purpose": "p"}
            for name in ("python", "node", "npx", "opencode", "codegraph")
        ]

    def _build(self, keys, **over):
        kwargs = dict(
            se_root="/se", project="/proj", project_id="PRJ-X",
            interpreter="python3", scope="project", register=True,
            preflight=self._preflight(),
        )
        kwargs.update(over)
        return install.build_registrations([self.templates[k] for k in keys], **kwargs)

    def test_plain_local_command(self):
        reg = self._build(["skill-server"])[0]
        self.assertEqual(
            reg["command"],
            ["opencode", "mcp", "add", "se-skill-server", "--",
             "node", "/se/SCRIPTS/se_core/mcp/launch.mjs",
             "/se/SCRIPTS/se_core/mcp/skill_server.py"],
        )
        self.assertEqual(reg["status"], "planned")
        self.assertEqual(reg["requires"], ["node", "python"])

    def test_args_placeholder_resolved(self):
        by_key = {r["server"]: r for r in self._build(["filesystem"])}
        self.assertEqual(
            by_key["filesystem"]["command"],
            ["opencode", "mcp", "add", "filesystem", "--",
             "npx", "-y", "@modelcontextprotocol/server-filesystem", "/proj"],
        )

    def test_env_flag_uses_runtime_reference_and_sorts_keys(self):
        # Synthetic template so the ordering of multiple env entries is pinned
        # independently of any real server's env set.
        template = {
            "key": "synthetic", "name": "synthetic", "command": "tool",
            "args": ["serve"],
            "env": {"Z_LAST": "${Z_LAST}", "A_FIRST": "${A_FIRST}"},
        }
        kwargs = dict(
            se_root="/se", project="/proj", project_id="PRJ-X",
            interpreter="python3", scope="project", register=True,
            preflight=self._preflight(),
        )
        [reg] = install.build_registrations([template], **kwargs)
        self.assertEqual(
            reg["command"],
            ["opencode", "mcp", "add",
             "--env", "A_FIRST={env:A_FIRST}",
             "--env", "Z_LAST={env:Z_LAST}",
             "synthetic", "--", "tool", "serve"],
        )

    def test_secret_env_ref_becomes_env_substitution(self):
        reg = self._build(["context7"])[0]
        self.assertIn("--env", reg["command"])
        self.assertIn("CONTEXT7_API_KEY={env:CONTEXT7_API_KEY}", reg["command"])

    def test_interpreter_substituted_for_legacy_python_templates(self):
        template = {
            "key": "legacy", "name": "legacy", "command": "python3",
            "args": ["${SE_ROOT}/legacy.py"], "env": {},
        }
        [reg] = install.build_registrations(
            [template],
            se_root="/se", project="/proj", project_id="PRJ-X",
            interpreter="python", scope="project", register=True,
            preflight=self._preflight(),
        )
        self.assertEqual(reg["command"][-2:], ["python", "/se/legacy.py"])

    def test_global_scope_inserts_flag(self):
        reg = self._build(["filesystem"], scope="global")[0]
        self.assertEqual(reg["command"][:4], ["opencode", "mcp", "add", "--global"])

    def test_missing_dependency_skips_server(self):
        # context7 depends on node; if node is missing, context7 should be skipped
        reg = self._build(["context7"], preflight=self._preflight(missing=("node",)))[0]
        self.assertEqual(reg["status"], "skipped")
        self.assertIn("missing dependency: node", reg["reason"])

    def test_python_server_checks_both_node_and_python(self):
        missing_node = self._build(
            ["skill-server"], preflight=self._preflight(missing=("node",))
        )[0]
        self.assertIn("missing dependency: node", missing_node["reason"])
        missing_python = self._build(
            ["skill-server"], preflight=self._preflight(missing=("python",))
        )[0]
        self.assertIn("missing dependency: python", missing_python["reason"])

    def test_failed_server_probe_skips_server(self):
        reg = self._build(
            ["context7", "filesystem"],
            server_probes=[
                {"server": "context7", "status": "WARN", "detail": "exit 1"},
                {"server": "filesystem", "status": "PASS", "detail": "ok"},
            ],
        )
        by_key = {r["server"]: r for r in reg}
        self.assertEqual(by_key["context7"]["status"], "skipped")
        self.assertIn("server probe failed: exit 1", by_key["context7"]["reason"])
        self.assertEqual(by_key["filesystem"]["status"], "planned")

    def test_no_register_skips_everything(self):
        regs = self._build(["filesystem", "context7"], register=False)
        self.assertTrue(all(r["status"] == "skipped" for r in regs))
        self.assertTrue(all("--no-register" in r["reason"] for r in regs))


class FakeResult:
    def __init__(self, returncode=0, stdout="", stderr=""):
        self.returncode = returncode
        self.stdout = stdout
        self.stderr = stderr


class FakeRunner:
    def __init__(self, result=None):
        self.calls = []
        self.result = result or FakeResult(0)

    def __call__(self, command):
        self.calls.append(list(command))
        return self.result


class ExecuteRegistrationsTests(unittest.TestCase):
    def test_planned_servers_are_executed_and_status_updates(self):
        regs = [
            {"server": "a", "name": "a", "status": "planned", "reason": None,
             "command": ["opencode", "mcp", "add", "a", "--", "x"]},
            {"server": "b", "name": "b", "status": "planned", "reason": None,
             "command": ["opencode", "mcp", "add", "b", "--", "y"]},
        ]
        codes = iter([0, 2])
        calls = []

        def runner(command):
            calls.append(command)
            return FakeResult(next(codes), stderr="boom")

        install.execute_registrations(regs, runner)
        self.assertEqual([r["status"] for r in regs], ["registered", "skipped"])
        self.assertIn("boom", regs[1]["reason"])
        self.assertTrue(all(command[0] == "opencode" for command in calls))

    def test_skipped_servers_are_not_executed(self):
        regs = [{"server": "c", "name": "c", "status": "skipped", "reason": "x",
                 "command": ["opencode", "mcp", "add", "c"]}]
        calls = []

        def runner(command):
            calls.append(command)
            return FakeResult(0)

        install.execute_registrations(regs, runner)
        self.assertEqual(calls, [])


class RunServerVerificationTests(unittest.TestCase):
    def test_failed_probe_skips_registration_and_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            args = types.SimpleNamespace(**{
                "project": str(project), "global": False, "no_register": False,
                "generate_adapter": False, "dry_run": False, "json": True,
                "with_": "context7,filesystem", "verify_servers": True,
            })
            buffer = io.StringIO()
            with contextlib.redirect_stdout(buffer):
                code = install.run(
                    args,
                    platform_name="windows",
                    which=lambda name: name if name in ("python3", "node", "npx", "opencode") else None,
                    server_probe=lambda spec, **kwargs: (
                        False, "node exited 1"
                    ) if spec["name"] == "context7" else (True, "ok"),
                )
            self.assertEqual(code, 0, buffer.getvalue())
            details = json.loads(buffer.getvalue())["details"]
            probes = {item["server"]: item for item in details["server_probes"]}
            registrations = {item["server"]: item for item in details["registrations"]}
            self.assertEqual(probes["context7"]["status"], "WARN")
            self.assertEqual(registrations["context7"]["status"], "skipped")
            self.assertIn("server probe failed", registrations["context7"]["reason"])
            self.assertEqual(registrations["filesystem"]["status"], "registered")


class ProjectIdTests(unittest.TestCase):
    def test_reads_project_id_from_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            support.write_json(root / "PROJECT.json", {"project_id": "PRJ-9"})
            self.assertEqual(install.read_project_id(root), "PRJ-9")

    def test_falls_back_to_directory_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(install.read_project_id(Path(tmp)), Path(tmp).name)


class AdapterSelectionTests(unittest.TestCase):
    def test_skipped_without_flag(self):
        entry = install.plan_adapter_selection(support.REPO_ROOT, support.REPO_ROOT, generate=False)
        self.assertEqual(entry["status"], "skipped")

    def test_planned_for_consumer_project(self):
        with tempfile.TemporaryDirectory() as tmp:
            entry = install.plan_adapter_selection(support.REPO_ROOT, Path(tmp), generate=True)
            self.assertEqual(entry["status"], "planned")

    def test_refuses_the_se_repository_itself(self):
        entry = install.plan_adapter_selection(support.REPO_ROOT, support.REPO_ROOT, generate=True)
        self.assertEqual(entry["status"], "BLOCKED")
        self.assertIn(".opencode", entry["reason"])


class CliRegistrationTests(unittest.TestCase):
    def test_with_selects_subset_in_plan(self):
        code, out = support.run_cli("install", "--with", "skill-server", "--dry-run")
        self.assertEqual(code, 0, out)
        self.assertIn("Servers to register (1): skill-server", out)

    def test_no_register_writes_nothing_and_skips(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, out = support.run_cli("install", "--no-register", "--project", tmp)
            self.assertEqual(code, 0, out)
            self.assertIn("--no-register", out)
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_dry_run_json_lists_registration_commands(self):
        import json

        code, out = support.run_cli("install", "--dry-run", "--json")
        self.assertEqual(code, 0, out)
        details = json.loads(out)["details"]
        commands = {r["server"]: r["command"] for r in details["registrations"]}
        self.assertIn("skill-server", commands)
        # Planned registrations carry the opencode argv. Servers whose external
        # dependency is missing in this environment (the CLI probes real binaries)
        # are skipped and carry no command, which is environment-dependent by
        # design; skill-server only needs python, so it is planned everywhere.
        self.assertTrue(all((not command) or command[0] == "opencode" for command in commands.values()))
        self.assertNotEqual(commands["skill-server"], [])
        self.assertIn("opencode", commands["skill-server"][:3])

    def test_generate_adapter_refused_in_se_repo(self):
        code, out = support.run_cli(
            "install", "--dry-run", "--generate-adapter", "--project", str(support.REPO_ROOT)
        )
        self.assertEqual(code, 1, out)
        self.assertIn("BLOCKED", out)


# --------------------------------------------------------------------------- #
# T5: resolved spec + lifecycle-state recording + `--global` runtime probe
# --------------------------------------------------------------------------- #


class ResolvedServerSpecTests(unittest.TestCase):
    def _template(self, **over):
        data = {
            "key": "demo",
            "name": "demo",
            "command": "python",
            "args": ["-m", "demo", "${SE_ROOT}/x"],
            "env": {"KEY": "${CONTEXT7_API_KEY}", "PATH_REF": "${SE_PROJECT_ROOT}/data"},
            "template": "TEMPLATES/mcp/demo.json.tmpl",
        }
        data.update(over)
        return data

    def _spec(self, **over):
        kwargs = dict(se_root="/se", project="/proj", project_id="PRJ-X", interpreter="python3")
        kwargs.update(over)
        return install.resolved_server_spec(self._template(), **kwargs)

    def test_spec_shape_is_plain_dict(self):
        spec = self._spec()
        self.assertEqual(spec["name"], "demo")
        self.assertEqual(spec["command"], ["python3", "-m", "demo", "/se/x"])
        self.assertEqual(
            spec["environment"],
            {"KEY": "{env:CONTEXT7_API_KEY}", "PATH_REF": "/proj/data"},
        )

    def test_python_interpreter_substituted(self):
        spec = self._spec(interpreter="python")
        self.assertEqual(spec["command"][0], "python")

    def test_placeholder_resolution_matches_registrations(self):
        spec = self._spec()
        template = self._template()
        registration = install.build_registrations(
            [template],
            se_root="/se", project="/proj", project_id="PRJ-X",
            interpreter="python3", scope="project", register=True,
            preflight=[{"name": "python", "status": "PASS", "detail": "x", "guidance": "g", "purpose": "p"}],
        )[0]
        self.assertIn("demo", registration["command"])
        self.assertEqual(spec["command"], registration["command"][registration["command"].index("--") + 1:])


class RecordLifecycleStateTests(unittest.TestCase):
    def test_state_written_after_registration(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            runner = FakeRunner()
            args = types.SimpleNamespace(**{
                "project": str(project), "global": False, "no_register": False,
                "generate_adapter": False, "dry_run": False, "json": False, "with_": None,
            })
            buffer = io.StringIO()
            with contextlib.redirect_stdout(buffer):
                code = install.run(args, platform_name="windows", runner=runner,
                                   which=lambda name: name in ("python", "node", "npx", "opencode"))
            self.assertEqual(code, 0, buffer.getvalue())
            self.assertTrue(lc.state_path(project).exists())
            state = lc.load_state(project)
            self.assertIsNotNone(state)
            self.assertIn("se-skill-server", state["servers"])
            self.assertEqual(len(state["servers"]["se-skill-server"]["declared"]), 64)
            self.assertTrue(state["se_version"])
            self.assertEqual(state["os"], "windows")

    def test_dry_run_writes_no_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            args = types.SimpleNamespace(**{
                "project": str(project), "global": False, "no_register": False,
                "generate_adapter": False, "dry_run": True, "json": False, "with_": None,
            })
            buffer = io.StringIO()
            with contextlib.redirect_stdout(buffer):
                code = install.run(args, platform_name="windows", runner=FakeRunner(),
                                   which=lambda name: name in ("python", "node", "npx", "opencode"))
            self.assertEqual(code, 0, buffer.getvalue())
            self.assertFalse(lc.state_path(project).exists())


class ProbeGlobalSupportTests(unittest.TestCase):
    def test_probe_detects_global_from_help(self):
        runner = FakeRunner(FakeResult(0, stdout="--global  Register into the user config"))
        self.assertTrue(install.probe_global_support(runner))

    def test_probe_misses_global(self):
        runner = FakeRunner(FakeResult(0, stdout="--url   Register a remote server"))
        self.assertFalse(install.probe_global_support(runner))

    def test_probe_scans_stderr_too(self):
        runner = FakeRunner(FakeResult(0, stdout="", stderr="supports --global"))
        self.assertTrue(install.probe_global_support(runner))


class GlobalScopeRunTests(unittest.TestCase):
    def _args(self, project, global_scope):
        return types.SimpleNamespace(**{
            "project": str(project), "global": global_scope, "no_register": False,
            "generate_adapter": False, "dry_run": False, "json": False, "with_": None,
        })

    def test_global_supported_proceeds(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            runner = FakeRunner(FakeResult(0, stdout="--global"))
            buffer = io.StringIO()
            with mock.patch.dict(os.environ, {"XDG_CONFIG_HOME": str(project / "xdg")}):
                with contextlib.redirect_stdout(buffer):
                    code = install.run(self._args(project, True), platform_name="windows",
                                       runner=runner, which=lambda name: name in ("python", "node", "npx", "opencode"))
            self.assertEqual(code, 0, buffer.getvalue())
            self.assertTrue(lc.state_path(project).exists())
            state = lc.load_state(project)
            self.assertEqual(state["servers"]["se-skill-server"]["scope"], "global")

    def test_global_unsupported_blocks_without_registering(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            runner = FakeRunner(FakeResult(0, stdout="--url only"))
            buffer = io.StringIO()
            with contextlib.redirect_stdout(buffer):
                code = install.run(self._args(project, True), platform_name="windows",
                                   runner=runner, which=lambda name: name in ("python", "node", "npx", "opencode"))
            self.assertEqual(code, 1, buffer.getvalue())
            self.assertIn("does not support --global", buffer.getvalue())
            self.assertEqual(len(runner.calls), 1)
            self.assertFalse(lc.state_path(project).exists())


class GlobalServerOmissionTests(unittest.TestCase):
    """``filesystem`` is project-scoped: it is omitted from implicit --global installs."""

    PRESENT = ("python", "python3", "node", "npx", "opencode")

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name).resolve()
        self.project = self.root / "project"
        self.project.mkdir()

    def tearDown(self):
        self._tmp.cleanup()

    def _args(self, *, global_scope, with_=None, json_output=True):
        return types.SimpleNamespace(**{
            "project": str(self.project), "global": global_scope,
            "no_register": False, "generate_adapter": False,
            "dry_run": True, "json": json_output, "with_": with_,
            "verify_servers": False,
        })

    def _run(self, args):
        buffer = io.StringIO()
        with mock.patch.dict(os.environ, {"XDG_CONFIG_HOME": str(self.root / "xdg")}):
            with contextlib.redirect_stdout(buffer):
                code = install.run(
                    args,
                    platform_name="windows",
                    runner=FakeRunner(FakeResult(0, stdout="--global")),
                    which=lambda name: name in self.PRESENT,
                )
        return code, buffer.getvalue()

    def test_global_dry_run_omits_filesystem_by_default(self):
        code, out = self._run(self._args(global_scope=True))
        self.assertEqual(code, 0, out)
        details = json.loads(out)["details"]
        self.assertEqual(details["scope"], "global")
        self.assertNotIn("filesystem", details["servers"])
        self.assertEqual(
            details["servers"], ["context7", "memory-server", "skill-server"]
        )
        registered = {r["server"] for r in details["registrations"]}
        self.assertNotIn("filesystem", registered)
        self.assertEqual(details["omitted_servers"], ["filesystem"])

    def test_global_explicit_with_filesystem_is_honored(self):
        code, out = self._run(self._args(global_scope=True, with_="filesystem"))
        self.assertEqual(code, 0, out)
        details = json.loads(out)["details"]
        self.assertIn("filesystem", details["servers"])
        self.assertIn("filesystem", {r["server"] for r in details["registrations"]})
        self.assertEqual(details["omitted_servers"], [])

    def test_project_dry_run_keeps_filesystem(self):
        code, out = self._run(self._args(global_scope=False))
        self.assertEqual(code, 0, out)
        details = json.loads(out)["details"]
        self.assertEqual(details["scope"], "project")
        self.assertIn("filesystem", details["servers"])
        self.assertEqual(details["omitted_servers"], [])

    def test_text_render_shows_omitted_line(self):
        code, out = self._run(self._args(global_scope=True, json_output=False))
        self.assertEqual(code, 0, out)
        self.assertIn(
            "Omitted in --global: filesystem "
            "(per-project server; pass --with filesystem to include it)",
            out,
        )
        self.assertIn("Servers to register (3): context7, memory-server, skill-server", out)


if __name__ == "__main__":
    unittest.main()


class EnvironmentTargetTests(unittest.TestCase):
    """Fase 2: env target detection, path translation and real binary probes."""

    def test_detect_env_target_windows(self):
        self.assertEqual(install.detect_env_target("win32"), "windows")

    def test_detect_env_target_wsl(self):
        self.assertEqual(install.detect_env_target("linux", wsl_distro="Ubuntu"), "wsl")

    def test_detect_env_target_plain_linux(self):
        self.assertEqual(install.detect_env_target("linux", wsl_distro=""), "linux")

    def test_translate_windows_to_wsl(self):
        self.assertEqual(install.translate_host_path("D:\\a\\b", "windows", "wsl"), "/mnt/d/a/b")
        self.assertEqual(install.translate_host_path("D:\\", "windows", "wsl"), "/mnt/d")

    def test_translate_wsl_to_windows(self):
        self.assertEqual(install.translate_host_path("/mnt/d/a/b", "wsl", "windows"), "D:\\a\\b")

    def test_translate_same_env_is_noop(self):
        self.assertEqual(install.translate_host_path("D:\\a", "windows", "windows"), "D:\\a")

    def test_path_mapper_none_when_same(self):
        self.assertIsNone(install.path_mapper_for("windows", "windows"))
        self.assertIsNone(install.path_mapper_for("windows", "auto"))
        self.assertIsNotNone(install.path_mapper_for("windows", "wsl"))

    def test_python_interpreter_prefers_native_spelling(self):
        both = lambda name: name in ("python", "python3")
        self.assertEqual(install.resolve_python_interpreter(both, env_target="windows"), "python")
        self.assertEqual(install.resolve_python_interpreter(both, env_target="wsl"), "python3")
        only_python = lambda name: name == "python"
        self.assertEqual(install.resolve_python_interpreter(only_python, env_target="windows"), "python")

    def test_probe_reports_stub_failure_with_remedy(self):
        class R:
            returncode = 1
            stdout = ""
            stderr = "Error: @opencode/cli's postinstall script was not run.\n"

        ok, version, detail = install.probe_command_version(
            "opencode", runner=lambda cmd, timeout=20: R()
        )
        self.assertFalse(ok)
        self.assertIn("postinstall", detail)
        status, _note, remedy = install.classify_opencode(
            ok=ok, version=version, detail=detail, os_name="windows"
        )
        self.assertEqual(status, "WARN")
        self.assertIn("npm rebuild -g @opencode/cli", remedy)

    def test_probe_reports_v1(self):
        class R:
            returncode = 0
            stdout = "1.19.0\n"
            stderr = ""

        ok, version, _ = install.probe_command_version(
            "opencode", runner=lambda cmd, timeout=20: R()
        )
        status, note, _remedy = install.classify_opencode(
            ok=ok, version=version, detail=None, os_name="linux"
        )
        self.assertEqual(status, "WARN")
        self.assertIn("v1", note.lower())

    def test_probe_reports_v2_pass(self):
        class R:
            returncode = 0
            stdout = "opencode v2.0.27\n"
            stderr = ""

        ok, version, _ = install.probe_command_version(
            "opencode", runner=lambda cmd, timeout=20: R()
        )
        status, _note, _remedy = install.classify_opencode(
            ok=ok, version=version, detail=None, os_name="windows"
        )
        self.assertEqual(status, "PASS")

    def test_preflight_probe_marks_broken_opencode(self):
        which = lambda name: name in ("opencode", "python")

        def fake_probe(command):
            if command == "opencode":
                return False, None, "postinstall script was not run"
            return True, "v1.0", None

        items = install.preflight_dependencies(
            "windows", which=which, selected_servers=[], probe=fake_probe
        )
        item = next(i for i in items if i["name"] == "opencode")
        self.assertEqual(item["status"], "WARN")
        self.assertIn("npm rebuild", item["guidance"])

    def test_resolved_spec_uses_path_mapper(self):
        template = {"name": "x", "command": "python3", "args": ["${SE_ROOT}/s.py"], "env": {}}
        mapper = install.path_mapper_for("windows", "wsl")
        spec = install.resolved_server_spec(
            template, se_root="D:\\se", project="D:\\se",
            project_id="p", interpreter="python3", path_mapper=mapper,
        )
        self.assertEqual(spec["command"], ["python3", "/mnt/d/se/s.py"])


class TransactionalInstallTests(unittest.TestCase):
    """RP5: a failed direct write restores config + lifecycle state bytes."""

    PRESENT = ("python", "python3", "node", "npx", "opencode")
    SKELETON = (
        '{\n  "mcp": {"servers": {"foreign-server": '
        '{"type": "local", "command": ["/opt/foreign/bin/server"]}}}\n}\n'
    )

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.project = Path(self._tmp.name).resolve()
        self.which = lambda name: name in self.PRESENT
        self.config = self.project / "opencode.jsonc"

    def tearDown(self):
        self._tmp.cleanup()

    def _args(self, with_=None):
        return types.SimpleNamespace(**{
            "project": str(self.project), "global": False, "no_register": False,
            "generate_adapter": False, "dry_run": False, "json": True,
            "with_": with_,
        })

    def _run(self, args=None, **overrides):
        kwargs = {"platform_name": "windows", "which": self.which}
        kwargs.update(overrides)
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = install.run(args or self._args(), **kwargs)
        return code, buffer.getvalue()

    def _seed(self):
        self.config.write_text(self.SKELETON, encoding="utf-8")
        state = lc.new_state(
            se_version=lc.read_se_version(support.REPO_ROOT),
            os_name="windows",
            target=str(self.project),
        )
        lc.save_state(state, self.project)
        return self.config.read_bytes(), lc.state_path(self.project).read_bytes()

    def test_write_failure_on_second_server_rolls_back_config_and_state(self):
        config_before, state_before = self._seed()
        original = install.write_server_configs_direct
        calls = []

        def fake_write(templates, **kwargs):
            template = templates[0]
            calls.append(template["name"])
            if template["name"] == "filesystem":
                return [{
                    "server": template["key"],
                    "name": template["name"],
                    "status": "skipped",
                    "reason": "injected write failure",
                    "added": False,
                    "updated": False,
                }]
            return original(templates, **kwargs)

        with mock.patch.object(
            install, "write_server_configs_direct", side_effect=fake_write
        ):
            code, out = self._run()

        self.assertEqual(code, 1, out)
        details = json.loads(out)["details"]
        self.assertEqual(details["status"], "FAIL")
        self.assertTrue(
            any("injected write failure" in blocker for blocker in details["blockers"]),
            details["blockers"],
        )
        self.assertIn("rollback", details)
        self.assertTrue(details["rollback"]["ok"], details["rollback"])
        self.assertEqual(self.config.read_bytes(), config_before)
        self.assertEqual(lc.state_path(self.project).read_bytes(), state_before)
        # writing stops at the first failure: later servers are never written
        self.assertEqual(calls, ["context7", "filesystem"])

    def test_state_save_failure_rolls_back_config(self):
        config_before, state_before = self._seed()

        def boom(state, target):
            raise OSError("injected state write failure")

        with mock.patch.object(lc, "save_state", side_effect=boom):
            code, out = self._run()

        self.assertEqual(code, 1, out)
        details = json.loads(out)["details"]
        self.assertEqual(details["status"], "FAIL")
        self.assertTrue(
            any(
                "failed to record lifecycle state" in blocker
                and "injected state write failure" in blocker
                for blocker in details["blockers"]
            ),
            details["blockers"],
        )
        self.assertIn("rollback", details)
        self.assertTrue(details["rollback"]["ok"], details["rollback"])
        self.assertEqual(self.config.read_bytes(), config_before)
        self.assertEqual(lc.state_path(self.project).read_bytes(), state_before)

    def test_success_commits_the_journal(self):
        config_before, state_before = self._seed()

        code, out = self._run()

        self.assertEqual(code, 0, out)
        details = json.loads(out)["details"]
        self.assertEqual(details["status"], "PASS")
        self.assertNotIn("rollback", details)
        self.assertNotEqual(self.config.read_bytes(), config_before)
        self.assertNotEqual(lc.state_path(self.project).read_bytes(), state_before)

        manifests = sorted(lc.backup_dir(self.project).glob("install-*/manifest.json"))
        self.assertEqual(len(manifests), 1)
        manifest = json.loads(manifests[0].read_text(encoding="utf-8"))
        self.assertEqual(manifest["status"], "committed")
        self.assertEqual(manifest["operation"], "install")
        state = lc.load_state(self.project)
        self.assertEqual(
            set(state["servers"]),
            {"context7", "filesystem", "se-memory-server", "se-skill-server"},
        )

    def test_commit_failure_rolls_back_config_and_state(self):
        config_before, state_before = self._seed()

        with mock.patch.object(
            transaction, "commit", side_effect=OSError("injected commit failure")
        ):
            code, out = self._run()

        self.assertEqual(code, 1, out)
        details = json.loads(out)["details"]
        self.assertEqual(details["status"], "FAIL")
        self.assertTrue(
            any(
                "cannot commit transaction" in blocker
                for blocker in details["blockers"]
            ),
            details["blockers"],
        )
        self.assertIn("rollback", details)
        self.assertTrue(details["rollback"]["ok"], details["rollback"])
        self.assertEqual(self.config.read_bytes(), config_before)
        self.assertEqual(lc.state_path(self.project).read_bytes(), state_before)

    def test_no_planned_servers_creates_no_journal(self):
        self._seed()
        backups = lc.backup_dir(self.project)
        backups.mkdir(parents=True, exist_ok=True)
        before = sorted(p.name for p in backups.iterdir())

        # context7 needs node/npx; without them it is skipped, so nothing is
        # planned and no transaction journal may be created.
        code, out = self._run(
            args=self._args(with_="context7"),
            which=lambda name: name in ("python", "python3", "opencode"),
        )

        self.assertEqual(code, 0, out)
        details = json.loads(out)["details"]
        self.assertEqual(details["status"], "PASS")
        self.assertEqual(
            {r["server"]: r["status"] for r in details["registrations"]},
            {"context7": "skipped"},
        )
        after = sorted(p.name for p in backups.iterdir())
        self.assertEqual(after, before)


class AuditInstallRegressionTests(unittest.TestCase):
    """Regressions for scope routing, fail-closed state and CLI usage."""

    PRESENT = ("python", "python3", "node", "npx", "opencode")

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name).resolve()
        self.project = self.root / "project"
        self.project.mkdir()
        self.xdg = self.root / "xdg"
        self.which = lambda name: name in self.PRESENT

    def tearDown(self):
        self._tmp.cleanup()

    def _args(self, *, global_scope=False, with_="skill-server", generate_adapter=False):
        return types.SimpleNamespace(**{
            "project": str(self.project), "global": global_scope,
            "no_register": False, "generate_adapter": generate_adapter,
            "dry_run": False, "json": True, "with_": with_,
            "verify_servers": False,
        })

    def _run(self, args, runner=None):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = install.run(
                args,
                platform_name="windows",
                runner=runner,
                which=self.which,
            )
        return code, buffer.getvalue()

    @property
    def global_config(self):
        return self.xdg / "opencode" / "opencode.jsonc"

    def test_global_install_writes_only_user_config_and_journals_it(self):
        project_config = self.project / "opencode.jsonc"
        original = b'{"mcp":{"servers":{"foreign":{"command":["foreign"]}}}}\n'
        project_config.write_bytes(original)

        with mock.patch.dict(os.environ, {"XDG_CONFIG_HOME": str(self.xdg)}):
            code, out = self._run(
                self._args(global_scope=True),
                runner=FakeRunner(FakeResult(0, stdout="--global")),
            )

        self.assertEqual(code, 0, out)
        self.assertEqual(project_config.read_bytes(), original)
        self.assertTrue(self.global_config.exists())
        self.assertIn("se-skill-server", self.global_config.read_text(encoding="utf-8"))
        state = lc.load_state(self.project)
        self.assertEqual(state["servers"]["se-skill-server"]["scope"], "global")
        manifests = sorted(lc.backup_dir(self.project).glob("install-*/manifest.json"))
        self.assertEqual(len(manifests), 1)
        journal = json.loads(manifests[0].read_text(encoding="utf-8"))
        journaled = {entry["absolute"] for entry in journal["files"]}
        self.assertIn(str(self.global_config.resolve()), journaled)
        self.assertIn(str(lc.state_path(self.project).resolve()), journaled)
        self.assertNotIn(str(project_config.resolve()), journaled)

    def test_mixed_project_and_global_installs_keep_per_server_ownership(self):
        code, out = self._run(self._args(global_scope=False, with_="skill-server"))
        self.assertEqual(code, 0, out)
        project_before = (self.project / "opencode.jsonc").read_bytes()

        with mock.patch.dict(os.environ, {"XDG_CONFIG_HOME": str(self.xdg)}):
            code, out = self._run(
                self._args(global_scope=True, with_="memory-server"),
                runner=FakeRunner(FakeResult(0, stdout="--global")),
            )

        self.assertEqual(code, 0, out)
        self.assertEqual((self.project / "opencode.jsonc").read_bytes(), project_before)
        self.assertTrue(self.global_config.exists())
        state = lc.load_state(self.project)
        self.assertEqual(state["servers"]["se-skill-server"]["scope"], "project")
        self.assertEqual(state["servers"]["se-memory-server"]["scope"], "global")

    def test_corrupt_state_blocks_before_adapter_or_config_writes(self):
        config = self.project / "opencode.jsonc"
        config.write_bytes(b'{"mcp":{"servers":{"foreign":{"command":["x"]}}}}\n')
        state_path = lc.state_path(self.project)
        state_path.parent.mkdir(parents=True)
        state_path.write_bytes(b"{ corrupt state\n")
        config_before = config.read_bytes()
        state_before = state_path.read_bytes()

        code, out = self._run(self._args(generate_adapter=True))

        self.assertEqual(code, 1, out)
        self.assertEqual(json.loads(out)["status"], "BLOCKED")
        self.assertEqual(config.read_bytes(), config_before)
        self.assertEqual(state_path.read_bytes(), state_before)
        self.assertFalse((self.project / ".opencode").exists())

    def test_record_lifecycle_state_refuses_to_overwrite_corrupt_state(self):
        state_path = lc.state_path(self.project)
        state_path.parent.mkdir(parents=True)
        original = b"{ corrupt state\n"
        state_path.write_bytes(original)

        with self.assertRaises(ValueError):
            install.record_lifecycle_state(
                target=self.project,
                se_root=support.REPO_ROOT,
                os_name="windows",
                scope="project",
                project_id="PRJ-X",
                interpreter="python",
                templates=[],
                registrations=[],
                adapter={},
            )
        self.assertEqual(state_path.read_bytes(), original)

    def test_global_probe_oserror_is_blocked_without_writes(self):
        runner = mock.Mock(side_effect=OSError("executable disappeared"))
        with mock.patch.dict(os.environ, {"XDG_CONFIG_HOME": str(self.xdg)}):
            code, out = self._run(self._args(global_scope=True), runner=runner)

        self.assertEqual(code, 1, out)
        self.assertEqual(json.loads(out)["status"], "BLOCKED")
        self.assertFalse((self.project / "opencode.jsonc").exists())
        self.assertFalse(self.global_config.exists())
        self.assertFalse(lc.state_path(self.project).exists())

    @unittest.skipUnless(os.name == "nt", "Windows .cmd shim regression")
    def test_global_probe_runs_windows_cmd_shim(self):
        shim_dir = self.root / "bin"
        shim_dir.mkdir()
        (shim_dir / "opencode.cmd").write_text("@echo off\r\necho --global\r\n", encoding="utf-8")
        path = str(shim_dir) + os.pathsep + os.environ.get("PATH", "")
        with mock.patch.dict(os.environ, {"PATH": path}):
            self.assertTrue(install.probe_global_support(install.default_runner))


class AuditInstallCliRegressionTests(unittest.TestCase):
    def test_install_accepts_yes_as_noninteractive_compatibility_flag(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, out = support.run_cli(
                "install", "--project", tmp, "--dry-run", "--yes"
            )
            self.assertEqual(code, 0, out)
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_unknown_with_is_usage_error_without_writes(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, out = support.run_cli(
                "install", "--project", tmp, "--dry-run", "--with", "not-a-server"
            )
            self.assertEqual(code, 2, out)
            self.assertNotIn("unexpected error", out)
            self.assertIn("available:", out)
            self.assertIn("context7", out)
            self.assertEqual(list(Path(tmp).iterdir()), [])


if __name__ == "__main__":
    unittest.main()

