"""Tests for ``se uninstall`` (plan-by-default, SE-owned surgical removal)."""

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

from se_core import lifecycle_state as lc  # noqa: E402
from se_core import mcpconfig  # noqa: E402
from se_core import uninstall  # noqa: E402


def make_args(project, apply=False, dry_run=False, json=False, **over):
    values = dict(project=str(project), apply=apply, dry_run=dry_run, json=json)
    values.update(over)
    return types.SimpleNamespace(**values)


def write_state(target: Path, names, scope="project"):
    state = lc.new_state(
        se_version="0.10.0", os_name="windows", target=str(target), scope=scope
    )
    for index, name in enumerate(names):
        lc.record_server(
            state, name,
            declared=f"{index:064x}",
            source="TEMPLATES/mcp/sample.json.tmpl",
            registered_at="2026-10-09T00:00:00Z",
            scope=scope,
        )
    lc.save_state(state, target)
    return state


class PlanUninstallTests(unittest.TestCase):
    def test_classifies_managed_in_config_state_only_and_foreign(self):
        state = {
            "schema_version": "1",
            "servers": {
                "both": {"declared": "h", "source": "s", "scope": "project"},
                "absent": {"declared": "h", "source": "s", "scope": "project"},
            },
        }
        cfg = {
            "mcp": {"servers": {"both": {"type": "local"}, "foreign-v2": {"type": "local"}}},
            "mcpServers": {"foreign-legacy": {"command": ["x"]}},
        }
        plan = uninstall.plan_uninstall(state, cfg)
        self.assertEqual(plan["managed"], ["absent", "both"])
        self.assertEqual(plan["in_config"], ["both"])
        self.assertEqual(plan["state_only"], ["absent"])
        self.assertEqual(
            [(entry["name"], entry["scopes"]) for entry in plan["foreign"]],
            [("foreign-legacy", ["legacy"]), ("foreign-v2", ["v2"])],
        )

    def test_empty_state_has_no_foreign(self):
        plan = uninstall.plan_uninstall({"schema_version": "1", "servers": {}}, {})
        self.assertEqual(plan["managed"], [])
        self.assertEqual(plan["foreign"], [])

    def test_foreign_only_when_not_managed(self):
        cfg = {"mcp": {"servers": {"x": {}}}}
        plan = uninstall.plan_uninstall(None, cfg)
        self.assertEqual(plan["managed"], [])
        self.assertEqual([entry["name"] for entry in plan["foreign"]], ["x"])


class RenderUninstallTests(unittest.TestCase):
    REPORT = {
        "target": "/t", "dry_run": True, "managed": ["a", "b"], "in_config": ["a"],
        "state_only": ["b"], "foreign": [{"name": "z", "scopes": ["v2"]}],
        "removed": [], "backups": {}, "errors": [], "blockers": [], "status": "PASS",
    }

    def test_render_is_deterministic(self):
        self.assertEqual(uninstall.render_uninstall(self.REPORT), uninstall.render_uninstall(self.REPORT))

    def test_render_shows_managed_and_dry_run(self):
        text = uninstall.render_uninstall(self.REPORT)
        self.assertIn("dry-run", text)
        self.assertIn("a", text)
        self.assertIn("Would remove", text)


class CmdUninstallTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.project = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def _capture(self, func):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = func()
        return code, buffer.getvalue()

    def _run(self, **over):
        kwargs = {"project": self.project, "apply": False, "dry_run": False, "json": False}
        kwargs.update(over)
        return uninstall.cmd_uninstall(make_args(**kwargs), platform_name="windows")

    def test_nothing_managed_when_no_state(self):
        code, out = self._capture(self._run)
        self.assertEqual(code, 0, out)
        self.assertIn("nothing managed", out)

    def test_cli_nothing_managed_exit_zero(self):
        code, out = support.run_cli("uninstall", "--project", str(self.project))
        self.assertEqual(code, 0, out)
        self.assertIn("nothing managed", out)

    def test_dry_run_mutates_nothing(self):
        write_state(self.project, ["managed-a"])
        config = self.project / "opencode.jsonc"
        config.write_text(
            '{"mcp": {"servers": {"managed-a": {"type": "local", "command": ["x"]}}}}',
            encoding="utf-8",
        )
        state_before = lc.state_path(self.project).read_bytes()
        config_before = config.read_bytes()
        code, out = self._capture(lambda: self._run(dry_run=True))
        self.assertEqual(code, 0, out)
        self.assertIn("Would remove", out)
        self.assertEqual(lc.state_path(self.project).read_bytes(), state_before)
        self.assertEqual(config.read_bytes(), config_before)

    def test_corrupt_state_is_blocked(self):
        path = lc.state_path(self.project)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("{ corrupt", encoding="utf-8")
        code, out = self._capture(self._run)
        self.assertEqual(code, 1, out)
        self.assertIn("BLOCKED", out)

    def test_unparseable_config_is_blocked(self):
        write_state(self.project, ["managed-a"])
        (self.project / "opencode.jsonc").write_text("{ bad json", encoding="utf-8")
        code, out = self._capture(lambda: self._run(apply=True))
        self.assertEqual(code, 1, out)
        self.assertIn("BLOCKED", out)

    def test_apply_removes_only_managed_and_keeps_foreign(self):
        write_state(self.project, ["managed-a", "managed-legacy"])
        config = self.project / "opencode.jsonc"
        config.write_text(
            '{\n'
            '  "mcp": {"servers": {\n'
            '    "managed-a": {"type": "local", "command": ["a"]},\n'
            '    "foreign-x": {"type": "local", "command": ["fx"]},\n'
            '  }},\n'
            '  "mcpServers": {"managed-legacy": {"command": "legacy", "args": ["--x"]}},\n'
            '}\n',
            encoding="utf-8",
        )
        code, out = self._capture(lambda: self._run(apply=True))
        self.assertEqual(code, 0, out)
        self.assertIn("Removed", out)
        parsed = mcpconfig.read_config(self.project / "opencode.jsonc")
        self.assertNotIn("managed-a", parsed["mcp"]["servers"])
        self.assertNotIn("managed-legacy", parsed["mcpServers"])
        self.assertEqual(list(parsed["mcp"]["servers"]), ["foreign-x"])

        state = lc.load_state(self.project)
        self.assertEqual(state["servers"], {})
        uninstalled = {entry["name"] for entry in state["uninstalled"]}
        self.assertEqual(uninstalled, {"managed-a", "managed-legacy"})
        backups = (self.project / ".se" / "backups").glob("*")
        self.assertTrue(list(backups))

    def test_apply_keeps_backup_of_removed_server(self):
        write_state(self.project, ["managed-a"])
        (self.project / "opencode.jsonc").write_text(
            '{"mcp": {"servers": {"managed-a": {"type": "local", "command": ["x"]}}}}',
            encoding="utf-8",
        )
        self._run(apply=True)
        backups = list((self.project / ".se" / "backups").glob("managed-a-*.jsonc"))
        self.assertEqual(len(backups), 1)
        self.assertIn("managed-a", backups[0].read_text(encoding="utf-8"))

    def test_missing_config_file_is_state_only_cleanup(self):
        write_state(self.project, ["managed-a"])
        code, out = self._capture(lambda: self._run(apply=True))
        self.assertEqual(code, 0, out)
        self.assertIn("State-only", out)
        state = lc.load_state(self.project)
        self.assertEqual(state["servers"], {})
        self.assertEqual(len(state["uninstalled"]), 1)
        self.assertFalse((self.project / "opencode.jsonc").exists())

    def test_json_envelope_shape(self):
        write_state(self.project, ["managed-a"])
        (self.project / "opencode.jsonc").write_text(
            '{"mcp": {"servers": {"managed-a": {"type": "local", "command": ["x"]}}}}',
            encoding="utf-8",
        )
        code, out = self._capture(lambda: self._run(dry_run=True, json=True))
        self.assertEqual(code, 0, out)
        envelope = json.loads(out)
        self.assertEqual(envelope["report"], "se.report/1")
        self.assertEqual(envelope["operation"], "uninstall")
        self.assertEqual(envelope["details"]["dry_run"], True)

    def test_apply_never_deletes_state_dir(self):
        write_state(self.project, ["managed-a"])
        (self.project / "opencode.jsonc").write_text(
            '{"mcp": {"servers": {"managed-a": {"type": "local", "command": ["x"]}}}}',
            encoding="utf-8",
        )
        code = self._run(apply=True)
        self.assertEqual(code, 0)
        self.assertTrue(lc.state_dir(self.project).exists())
        self.assertTrue(lc.state_path(self.project).exists())


class AuditUninstallRegressionTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name).resolve()
        self.project = self.root / "project"
        self.project.mkdir()
        self.xdg = self.root / "xdg"
        self.global_config = self.xdg / "opencode" / "opencode.jsonc"

    def tearDown(self):
        self._tmp.cleanup()

    def _run(self, **over):
        kwargs = {"project": self.project, "apply": False, "dry_run": False, "json": False}
        kwargs.update(over)
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = uninstall.cmd_uninstall(make_args(**kwargs), platform_name="windows")
        return code, buffer.getvalue()

    def _write_global(self, text):
        self.global_config.parent.mkdir(parents=True, exist_ok=True)
        self.global_config.write_text(text, encoding="utf-8")

    def _interactive_fixture(self):
        write_state(self.project, ["managed-a"])
        config = self.project / "opencode.jsonc"
        config.write_text(
            '{\n'
            '  "mcp": {"servers": {\n'
            '    "managed-a": {"type": "local", "command": ["a"]},\n'
            '    "shared-se": {"type": "local", "command": ["node", "SCRIPTS/se_core/mcp/launch.mjs"]},\n'
            '    "foreign": {"type": "local", "command": ["keep"]}\n'
            '  }}\n'
            '}\n',
            encoding="utf-8",
        )
        return config

    def test_global_uninstall_does_not_touch_project_config(self):
        write_state(self.project, ["global-a"], scope="global")
        project_config = self.project / "opencode.jsonc"
        original = b'{"mcp":{"servers":{"global-a":{"command":["project-copy"]}}}}\n'
        project_config.write_bytes(original)
        self._write_global(
            '{"mcp":{"servers":{"global-a":{"command":["global"]},'
            '"foreign-global":{"command":["keep"]}}}}\n'
        )

        with mock.patch.dict(os.environ, {"XDG_CONFIG_HOME": str(self.xdg)}):
            code, out = self._run(apply=True)

        self.assertEqual(code, 0, out)
        self.assertEqual(project_config.read_bytes(), original)
        parsed = mcpconfig.read_config(self.global_config)
        self.assertNotIn("global-a", parsed["mcp"]["servers"])
        self.assertIn("foreign-global", parsed["mcp"]["servers"])
        self.assertEqual(lc.load_state(self.project)["servers"], {})

    def test_mixed_state_removes_each_server_from_its_own_config(self):
        state = write_state(self.project, [])
        lc.record_server(state, "project-a", declared="a" * 64, source="s", scope="project")
        lc.record_server(state, "global-a", declared="b" * 64, source="s", scope="global")
        lc.save_state(state, self.project)
        (self.project / "opencode.jsonc").write_text(
            '{"mcp":{"servers":{"project-a":{"command":["p"]},'
            '"foreign-project":{"command":["keep"]}}}}\n', encoding="utf-8"
        )
        self._write_global(
            '{"mcp":{"servers":{"global-a":{"command":["g"]},'
            '"foreign-global":{"command":["keep"]}}}}\n'
        )

        with mock.patch.dict(os.environ, {"XDG_CONFIG_HOME": str(self.xdg)}):
            code, out = self._run(apply=True)

        self.assertEqual(code, 0, out)
        project_cfg = mcpconfig.read_config(self.project / "opencode.jsonc")
        global_cfg = mcpconfig.read_config(self.global_config)
        self.assertEqual(set(project_cfg["mcp"]["servers"]), {"foreign-project"})
        self.assertEqual(set(global_cfg["mcp"]["servers"]), {"foreign-global"})
        self.assertEqual(lc.load_state(self.project)["servers"], {})

    def test_interactive_dry_run_confirmation_never_applies(self):
        config = self._interactive_fixture()
        config_before = config.read_bytes()
        state_before = lc.state_path(self.project).read_bytes()
        tty = mock.Mock()
        tty.isatty.return_value = True

        with mock.patch.object(uninstall.sys, "stdin", tty), mock.patch(
            "builtins.input", side_effect=["2", "y"]
        ) as prompt:
            code, out = self._run(interactive=True, dry_run=True)

        self.assertEqual(code, 0, out)
        self.assertEqual(prompt.call_count, 2)
        self.assertIn("Nothing removed (dry-run)", out)
        self.assertEqual(config.read_bytes(), config_before)
        self.assertEqual(lc.state_path(self.project).read_bytes(), state_before)

    def test_interactive_apply_opens_menu_and_honors_untracked_selection(self):
        config = self._interactive_fixture()
        tty = mock.Mock()
        tty.isatty.return_value = True

        with mock.patch.object(uninstall.sys, "stdin", tty), mock.patch(
            "builtins.input", side_effect=["2", "y"]
        ) as prompt:
            code, out = self._run(interactive=True, apply=True)

        self.assertEqual(code, 0, out)
        self.assertEqual(prompt.call_count, 2)
        parsed = mcpconfig.read_config(config)
        self.assertNotIn("managed-a", parsed["mcp"]["servers"])
        self.assertNotIn("shared-se", parsed["mcp"]["servers"])
        self.assertIn("foreign", parsed["mcp"]["servers"])

    def test_interactive_json_is_rejected_as_usage_error(self):
        self._interactive_fixture()
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            code, out = self._run(interactive=True, dry_run=True, json=True)

        self.assertEqual(code, 2, out)
        self.assertEqual(out, "")
        self.assertIn("--interactive", stderr.getvalue())
        self.assertIn("--json", stderr.getvalue())

    def test_keep_opencode_jsonc_preserves_config_state_and_avoids_backups(self):
        config = self._interactive_fixture()
        config_before = config.read_bytes()
        state_before = lc.state_path(self.project).read_bytes()

        code, out = self._run(
            apply=True, include_untracked_se_mcps=True,
            keep_opencode_jsonc=True, json=True,
        )

        self.assertEqual(code, 0, out)
        details = json.loads(out)["details"]
        self.assertEqual(config.read_bytes(), config_before)
        self.assertEqual(lc.state_path(self.project).read_bytes(), state_before)
        self.assertIn("managed-a", lc.load_state(self.project)["servers"])
        self.assertEqual(set(details["kept"]), {"managed-a", "shared-se"})
        backups = self.project / ".se" / "backups"
        self.assertEqual(list(backups.glob("*.jsonc")) if backups.exists() else [], [])

    def test_untracked_scoped_removal_preserves_foreign_legacy_occurrence(self):
        legacy_fragment = (
            '"mcpServers": {"shared-server": '
            '{"command": "foreign", "args": ["--keep"]}}'
        )
        config = self.project / "opencode.jsonc"
        config.write_text(
            '{\n'
            '  "mcp": {"servers": {"shared-server": '
            '{"type": "local", "command": ["node", "SCRIPTS/se_core/mcp/launch.mjs"]}}},\n'
            f'  {legacy_fragment}\n'
            '}\n',
            encoding="utf-8",
        )

        code, out = self._run(apply=True, include_untracked_se_mcps=True)

        self.assertEqual(code, 0, out)
        text = config.read_text(encoding="utf-8")
        self.assertIn(legacy_fragment, text)
        parsed = mcpconfig.parse_jsonc(text)
        self.assertNotIn("shared-server", parsed["mcp"]["servers"])
        self.assertEqual(
            parsed["mcpServers"]["shared-server"],
            {"command": "foreign", "args": ["--keep"]},
        )


if __name__ == "__main__":
    unittest.main()