"""Phase 3 (Increment 3.1) tests: unified multi-runtime Adapter IR & parity audit."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "SCRIPTS"))

from se_core.adapter_ir import (
    McpServerIR,
    SUPPORTED_TARGETS,
    audit_runtime_parity,
    find_env_leaks,
    load_bundle_ir,
    render_agent,
    render_command,
    render_mcp,
)


class AdapterIrParityTests(unittest.TestCase):
    def test_render_mcp_prevents_env_placeholder_leaks_outside_opencode(self) -> None:
        srv = McpServerIR(
            name="se-memory-server",
            command="python3",
            args=("-m", "se_core.mcp.memory_server", "--root", "{env:SE_ROOT}"),
            env={"SE_ROOT": "{env:SE_ROOT}", "API_KEY": "{env:MY_KEY}"},
        )
        # OpenCode preserves {env:VAR}
        oc = render_mcp(srv, "opencode")
        self.assertEqual(oc["environment"]["SE_ROOT"], "{env:SE_ROOT}")

        # All other runtimes sanitize to ${VAR} with zero {env:...} leaks
        for target in SUPPORTED_TARGETS:
            if target == "opencode":
                continue
            rendered = render_mcp(srv, target)
            self.assertEqual(find_env_leaks(rendered, target), [], f"leak in {target}")
            self.assertEqual(rendered["env"]["SE_ROOT"], "${SE_ROOT}")
            self.assertIn("${SE_ROOT}", rendered["args"])

    def test_bundle_renders_all_agents_and_commands_with_zero_leaks(self) -> None:
        bundle = load_bundle_ir(ROOT)
        self.assertGreaterEqual(len(bundle.agents), 12)
        self.assertGreaterEqual(len(bundle.commands), 27)
        for target in SUPPORTED_TARGETS:
            agent_txt = render_agent(bundle.agents[0], target)
            cmd_txt = render_command(bundle.commands[0], target)
            self.assertIn(bundle.agents[0].name, agent_txt)
            self.assertIn(bundle.commands[0].name, cmd_txt)
            self.assertEqual(find_env_leaks(agent_txt, target), [])
            self.assertEqual(find_env_leaks(cmd_txt, target), [])

    def test_audit_runtime_parity_passes_for_all_six_targets(self) -> None:
        report = audit_runtime_parity(ROOT)
        self.assertEqual(report["status"], "PASS", report.get("errors"))
        self.assertEqual(set(report["targets"]), set(SUPPORTED_TARGETS))
        self.assertEqual(report["errors"], [])


if __name__ == "__main__":
    unittest.main()
