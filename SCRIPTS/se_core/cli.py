"""Command-line interface for the Master System reference implementation."""

from __future__ import annotations

import argparse

from . import commands
from .setup import HARNESS_DIRS
from .lifecycle_state import read_se_version
from .paths import repo_root


def build_parser() -> argparse.ArgumentParser:
    version = read_se_version(repo_root())
    parser = argparse.ArgumentParser(
        prog="se",
        description=f"SYSTEM ENGINEERING reference CLI (v{version})",
        epilog="There is no `se console` command: the console is a separate, read-only web app "
               "in SE-CONSOLE/ (run `python -m console.server` from that directory).",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {version}")
    sub = parser.add_subparsers(dest="command", required=True)

    # init
    p_init = sub.add_parser("init", help="Create a managed project workspace / bootstrap an OpenCode layer")
    p_init.add_argument("project", nargs="?", default=None,
                        help="Existing or new project directory to bootstrap (.opencode layer from PROJECT.json)")
    p_init.add_argument("--dir", default=None, help="Target project directory (create-manifest mode)")
    p_init.add_argument("--name", default=None, help="Project name (used when creating PROJECT.json)")
    p_init.add_argument("--owner", default=None, help="Project owner (used when creating PROJECT.json)")
    p_init.add_argument("--domains", default="software", help="Comma-separated domain ids")
    p_init.add_argument("--agents", default=None, help="Comma-separated agent roles to install (bootstrap)")
    p_init.add_argument("--skills", default=None, help="Comma-separated skill ids to install (bootstrap)")
    p_init.add_argument("--criticality", default="unknown", choices=["low", "medium", "high", "critical", "unknown"], help="Declared criticality; defaults to 'unknown' (never a silent factual default)")
    p_init.add_argument("--id", default=None, help="Explicit project_id (PRJ-...)")
    p_init.add_argument("--description", default="", help="Short project description")
    p_init.add_argument("--force", action="store_true", help="Overwrite existing PROJECT.json")
    p_init.set_defaults(func=commands.cmd_init)

    # adopt
    p_adopt = sub.add_parser(
        "adopt",
        help="Adopt an existing/advanced project into the SE lifecycle (additive: writes PROJECT.json + workspace dirs, never overwrites project artifacts)",
    )
    p_adopt.add_argument("project", help="Existing project directory (absolute, or a name under PROJECTS/)")
    p_adopt.add_argument("--name", default=None, help="Project name (default: the directory name)")
    p_adopt.add_argument("--owner", default=None, help="Project owner (required)")
    p_adopt.add_argument("--domains", default="software", help="Comma-separated domain ids")
    p_adopt.add_argument("--criticality", default="unknown", choices=["low", "medium", "high", "critical", "unknown"], help="Declared criticality; defaults to 'unknown' (never a silent factual default)")
    p_adopt.add_argument("--type", default=None, choices=["greenfield", "brownfield"], help="Work type profile (default: brownfield, since the project already exists)")
    p_adopt.add_argument("--scale", default=None, choices=["small", "medium", "large"], help="Work scale profile; drives ceremony requirements")
    p_adopt.add_argument("--risk", default=None, choices=["low", "medium", "high"], help="Work risk profile; drives ceremony requirements")
    p_adopt.add_argument("--id", default=None, help="Explicit project_id (PRJ-...)")
    p_adopt.add_argument("--description", default="", help="Short project description")
    p_adopt.add_argument("--dry-run", dest="dry_run", action="store_true", help="Plan only; write nothing")
    p_adopt.add_argument("--json", action="store_true", help="Emit a machine-readable se.report/1 envelope")
    p_adopt.set_defaults(func=commands.cmd_adopt)

    # explore
    p_explore = sub.add_parser("explore", help="Produce a discovery report")
    p_explore.add_argument("--project", required=True)
    p_explore.add_argument("--force", action="store_true")
    p_explore.set_defaults(func=commands.cmd_explore)

    # plan
    p_plan = sub.add_parser("plan", help="Check coverage / scaffold tasks; with --json derive an ordered se.plan/1 envelope (READ-ONLY)")
    p_plan.add_argument("--project", required=True)
    p_plan.add_argument("--create-tasks", action="store_true")
    p_plan.add_argument("--intent", default=None,
                        help="Explicit intent file (se.intent/1 intent payload) used to derive the plan")
    p_plan.add_argument("--json", action="store_true",
                        help="Emit a machine-readable se.plan/1 envelope (READ-ONLY derivation)")
    p_plan.set_defaults(func=commands.cmd_plan)

    # intent (AUTO-03)
    p_intent = sub.add_parser("intent", help="Normalize an explicit structured intent into a se.intent/1 envelope (READ-ONLY)")
    p_intent.add_argument("--project", required=True)
    p_intent.add_argument("--file", default=None,
                          help="Explicit intent JSON file (objective, context, scope, restrictions, success_criteria)")
    p_intent.add_argument("--objective", default=None,
                          help="Derive the intent from an existing OBJECTIVE artifact (OBJ-xxxx)")
    p_intent.add_argument("--json", action="store_true",
                          help="Emit a machine-readable se.intent/1 envelope")
    p_intent.set_defaults(func=commands.cmd_intent)

    # execute (AUTO-04)
    p_execute = sub.add_parser("execute", help="Execute tasks in topological order with authorization, evidence, fail-closed")
    p_execute.add_argument("--project", required=True)
    p_execute.add_argument("--task", default=None, help="Execute a single task by ID (default: all actionable tasks in topological order)")
    p_execute.add_argument("--dry-run", action="store_true", help="Simulate execution without mutating state")
    p_execute.add_argument("--force", action="store_true", help="Re-execute already DONE tasks")
    p_execute.add_argument("--continue-on-error", action="store_true", help="Continue executing remaining tasks after a failure (default: fail-closed)")
    p_execute.add_argument("--json", action="store_true", help="Emit a machine-readable se.execute/1 envelope")
    p_execute.set_defaults(func=commands.cmd_execute)

    # observe (AUTO-04)
    p_observe = sub.add_parser("observe", help="Observe execution state: IN_PROGRESS tasks, evidence, artifacts, receipts (READ-ONLY)")
    p_observe.add_argument("--project", required=True)
    p_observe.add_argument("--json", action="store_true", help="Emit a machine-readable se.observe/1 envelope")
    p_observe.set_defaults(func=commands.cmd_observe)

    # implement
    p_implement = sub.add_parser("implement", help="Report actionable tasks")
    p_implement.add_argument("--project", required=True)
    p_implement.set_defaults(func=commands.cmd_implement)

    # verify
    p_verify = sub.add_parser("verify", help="Report verification readiness")
    p_verify.add_argument("--project", required=True)
    p_verify.add_argument("--json", action="store_true", help="Emit a machine-readable se.report/1 envelope")
    p_verify.set_defaults(func=commands.cmd_verify)

    # review
    p_review = sub.add_parser("review", help="Static review of artifacts")
    p_review.add_argument("--project", required=True)
    p_review.add_argument("--json", action="store_true", help="Emit a machine-readable se.report/1 envelope")
    p_review.set_defaults(func=commands.cmd_review)

    # release
    p_release = sub.add_parser("release", help="Create a release artifact")
    p_release.add_argument("--project", required=True)
    p_release.add_argument("--version", required=True)
    p_release.add_argument("--scope", default="")
    p_release.add_argument("--approve", action="store_true")
    p_release.add_argument("--by", default="")
    p_release.set_defaults(func=commands.cmd_release)

    # gate
    p_gate = sub.add_parser("gate", help="Evaluate one or all gates against a project")
    p_gate.add_argument("--project", required=True)
    p_gate_sel = p_gate.add_mutually_exclusive_group(required=True)
    p_gate_sel.add_argument("--gate", default=None, help="Single gate ID (e.g. G0..G8)")
    p_gate_sel.add_argument("--all", action="store_true", help="Evaluate all declared gates (G0..G8)")
    p_gate.add_argument("--json", action="store_true", help="Emit a machine-readable se.report/1 envelope")
    p_gate.set_defaults(func=commands.cmd_gate)

    # transition
    p_transition = sub.add_parser("transition", help="Advance the project lifecycle through its gates")
    p_transition.add_argument("--project", required=True)
    p_transition.add_argument("--to", required=True, help="Target lifecycle state")
    p_transition.add_argument("--attest", default=None, help="Human attestation required for MANUAL gate conditions")
    p_transition.add_argument("--by", default=None, help="Who is performing the transition")
    p_transition.add_argument("--console-token", dest="console_token", default=None,
                              help="SE-CONSOLE operator token proving authority to attest; "
                                   "WARNING: visible in shell history and the process list -- "
                                   "prefer SE_CONSOLE_TOKEN or --console-token-file")
    p_transition.add_argument("--console-token-file", dest="console_token_file", default=None,
                              help="Path to a file holding the SE-CONSOLE operator token")
    p_transition.add_argument("--condition", action="append", default=None,
                              help="MANUAL condition id being attested (repeatable, comma-separated accepted); "
                                   "omit to attest the whole set")
    p_transition.add_argument("--idempotency-key", dest="idempotency_key", default=None,
                              help="Replaying the same key returns the prior result instead of re-applying")
    p_transition.add_argument("--expected-revision", dest="expected_revision", default=None,
                              help="sha256 of PROJECT.json the caller saw; refuses before writing if it changed")
    p_transition.set_defaults(func=commands.cmd_transition)

    # har
    p_har = sub.add_parser("har", help="Human Action Request lifecycle: create, list, show, answer, cancel, expire")
    p_har_sub = p_har.add_subparsers(dest="har_subcommand", required=True)

    p_har_create = p_har_sub.add_parser("create", help="Create a HAR awaiting a human decision")
    p_har_create.add_argument("--project", required=True, help="Managed project workspace")
    p_har_create.add_argument("--requested-action", dest="requested_action", default=None,
                              help="What action is being requested of the human")
    p_har_create.add_argument("--condition", action="append", default=None,
                              help="MANUAL condition id being requested (repeatable, comma-separated accepted)")
    p_har_create.add_argument("--by", default=None, help="Who is creating the HAR")
    p_har_create.add_argument("--expires-at", dest="expires_at", default=None,
                              help="ISO 8601 timestamp after which an OPEN HAR becomes STALE")
    p_har_create.set_defaults(func=commands.cmd_har)

    p_har_list = p_har_sub.add_parser("list", help="List HARs for a project")
    p_har_list.add_argument("--project", required=True)
    p_har_list.add_argument("--state", default=None,
                            help="Filter by state: OPEN|ANSWERED|CANCELLED|EXPIRED|STALE")
    p_har_list.set_defaults(func=commands.cmd_har)

    p_har_show = p_har_sub.add_parser("show", help="Show a single HAR as JSON")
    p_har_show.add_argument("har_id")
    p_har_show.add_argument("--project", required=True)
    p_har_show.set_defaults(func=commands.cmd_har)

    p_har_answer = p_har_sub.add_parser("answer", help="Answer an OPEN HAR")
    p_har_answer.add_argument("har_id")
    p_har_answer.add_argument("--project", required=True)
    p_har_answer.add_argument("--answer", required=True, help="The human decision")
    p_har_answer.add_argument("--by", default=None, help="Who is answering")
    p_har_answer.set_defaults(func=commands.cmd_har)

    p_har_cancel = p_har_sub.add_parser("cancel", help="Cancel an OPEN HAR")
    p_har_cancel.add_argument("har_id")
    p_har_cancel.add_argument("--project", required=True)
    p_har_cancel.set_defaults(func=commands.cmd_har)

    p_har_expire = p_har_sub.add_parser("expire", help="Expire an OPEN HAR")
    p_har_expire.add_argument("har_id")
    p_har_expire.add_argument("--project", required=True)
    p_har_expire.set_defaults(func=commands.cmd_har)

    # resume
    p_resume = sub.add_parser("resume", help="Resume work from an ANSWERED HAR (dry-run)")
    p_resume.add_argument("har_id")
    p_resume.add_argument("--project", required=True)
    p_resume.add_argument("--by", default=None, help="Who is resuming the work")
    p_resume.set_defaults(func=commands.cmd_resume)

    # new
    p_new = sub.add_parser("new", help="Create a record from its template")
    p_new.add_argument("record", choices=["objective", "requirement", "task", "artifact", "evidence", "acceptance", "decision", "sdd", "odd", "rdd", "run"])
    p_new.add_argument("--project", required=True)
    p_new.add_argument("--title", default=None)
    p_new.add_argument("--description", default=None)
    p_new.add_argument("--status", default=None)
    p_new.add_argument("--type", default=None)
    p_new.add_argument("--priority", default=None)
    p_new.add_argument("--epistemic-status", dest="epistemic_status", default=None)
    p_new.add_argument("--rationale", default=None)
    p_new.add_argument("--objective", default=None)
    p_new.add_argument("--scope", default=None)
    p_new.add_argument("--kind", default=None)
    p_new.add_argument("--location", default=None)
    p_new.add_argument("--command", default=None)
    p_new.add_argument("--result", default=None)
    p_new.add_argument("--decided-by", dest="decided_by", default=None)
    p_new.add_argument("--authority", default=None)
    p_new.add_argument("--acceptance-criteria", dest="acceptance_criteria", default=None)
    p_new.add_argument("--produced-by", dest="produced_by", default=None)
    p_new.add_argument("--evidence", default=None)
    p_new.add_argument("--related-requirements", dest="related_requirements", default=None)
    p_new.add_argument("--related-tasks", dest="related_tasks", default=None)
    p_new.add_argument("--related-artifacts", dest="related_artifacts", default=None)
    p_new.add_argument("--related-decisions", dest="related_decisions", default=None)
    p_new.add_argument("--dependencies", default=None)
    p_new.add_argument("--category", default=None)
    p_new.add_argument("--context", default=None)
    p_new.add_argument("--problem", default=None)
    p_new.add_argument("--decision", default=None)
    p_new.add_argument("--reason", default=None)
    p_new.add_argument("--consequences", default=None)
    p_new.add_argument("--options", default=None)
    p_new.add_argument("--affected-components", dest="affected_components", default=None)
    p_new.set_defaults(func=commands.cmd_new)

    # update
    p_update = sub.add_parser(
        "update",
        help="Apply a controlled mutation to an existing record, or update SE-owned MCP servers (omit the record)",
    )
    p_update.add_argument("record", nargs="?", choices=commands.RECORD_TYPES, default=None,
                          help="Record type to mutate; omit to run the SE lifecycle update")
    p_update.add_argument("record_id", nargs="?", default=None)
    p_update.add_argument("--project", default=None,
                          help="Target project (record mutation) or directory (lifecycle update; default: current directory)")
    p_update.add_argument("--set", action="append", default=[], help="FIELD=VALUE (repeatable)")
    p_update.add_argument("--add", action="append", default=[], help="FIELD=VALUE append to a list (repeatable)")
    p_update.add_argument("--remove", action="append", default=[], help="FIELD=VALUE remove from a list (repeatable)")
    p_update.add_argument("--by", default=None, help="Human actor; required for controlled fields")
    p_update.add_argument("--dry-run", dest="dry_run", action="store_true",
                          help="Lifecycle update: report changes without applying")
    p_update.add_argument("--json", action="store_true",
                          help="Lifecycle update: emit a machine-readable se.report/1 envelope")
    p_update.set_defaults(func=commands.cmd_update)

    # run
    p_run = sub.add_parser("run", help="RUN artifact lifecycle: start, checkpoint, close")
    p_run_sub = p_run.add_subparsers(dest="run_command", required=True)

    p_run_start = p_run_sub.add_parser("start", help="Start a RUN: capture the runtime identity and record the intent")
    p_run_start.add_argument("--project", required=True, help="Managed project workspace")
    p_run_start.add_argument("--objective", default=None, help="Objective of this run")
    p_run_start.add_argument("--scope", default=None, help="Scope of this run")
    p_run_start.add_argument("--agent", default=None, help="Agent name whose contract contributes to the runtime capture")
    p_run_start.add_argument("--author", default=None, help="Who is starting the run (default: project owner)")
    p_run_start.add_argument("--task", default=None, help="TASK-id[,..] to record in execution.tasks")
    p_run_start.add_argument("--idempotency-key", dest="idempotency_key", default=None, help="Replay-safe key: if already applied, the command is a no-op returning 0")
    p_run_start.set_defaults(func=commands.cmd_run_start)

    p_run_checkpoint = p_run_sub.add_parser("checkpoint", help="Record a progress checkpoint on an existing RUN")
    p_run_checkpoint.add_argument("--project", required=True, help="Managed project workspace")
    p_run_checkpoint.add_argument("--run", required=True, help="RUN id (RUN-xxxx)")
    p_run_checkpoint.add_argument("--next-step", dest="next_step", default=None, help="Next step after this checkpoint")
    p_run_checkpoint.add_argument("--completed", default=None, help="Comma-separated ids completed so far")
    p_run_checkpoint.add_argument("--pending", default=None, help="Comma-separated ids still pending")
    p_run_checkpoint.add_argument("--blocked", default=None, help="Comma-separated ids blocked")
    p_run_checkpoint.add_argument("--state", default=None, help="State to record on the checkpoint")
    p_run_checkpoint.add_argument("--idempotency-key", dest="idempotency_key", default=None, help="Replay-safe key: if already applied, the checkpoint is a no-op returning 0")
    p_run_checkpoint.add_argument("--expected-revision", dest="expected_revision", default=None, help="sha256 of the run file's raw bytes; refuse to write when it differs")
    p_run_checkpoint.set_defaults(func=commands.cmd_run_checkpoint)

    p_run_close = p_run_sub.add_parser("close", help="Close a RUN with a final state")
    p_run_close.add_argument("--project", required=True, help="Managed project workspace")
    p_run_close.add_argument("--run", required=True, help="RUN id (RUN-xxxx)")
    p_run_close.add_argument("--state", required=True, help="Final state: COMPLETED|FAILED|BLOCKED|CANCELLED")
    p_run_close.add_argument("--summary", default=None, help="Closing summary (recorded in recovery.notes)")
    p_run_close.add_argument("--by", default=None, help="Human actor closing the run")
    p_run_close.add_argument("--idempotency-key", dest="idempotency_key", default=None, help="Replay-safe key: if already applied, the close is a no-op returning 0")
    p_run_close.add_argument("--expected-revision", dest="expected_revision", default=None, help="sha256 of the run file's raw bytes; refuse to write when it differs")
    p_run_close.set_defaults(func=commands.cmd_run_close)

    # adapter
    p_adapter = sub.add_parser("adapter", help="Distribution adapters")
    p_adapter_sub = p_adapter.add_subparsers(dest="adapter_command", required=True)
    p_opencode = p_adapter_sub.add_parser("opencode", help="Generate OpenCode assets from contracts")
    p_opencode.add_argument("--output", default=None, help="Output directory (default: <repo>/.opencode)")
    p_opencode.add_argument("--dry-run", action="store_true", help="Show the generation plan without writing files")
    p_opencode.set_defaults(func=commands.cmd_adapter_opencode)

    p_claude = p_adapter_sub.add_parser(
        "claude-code", help="Generate Claude Code assets (.claude/ + .mcp.json + CLAUDE.md)"
    )
    p_claude.add_argument("--output", default=None, help="Output directory (default: repo root)")
    p_claude.add_argument("--dry-run", action="store_true", help="Show the generation plan without writing files")
    p_claude.set_defaults(func=commands.cmd_adapter_claude_code)

    p_codex = p_adapter_sub.add_parser(
        "codex", help="Generate Codex assets (.codex/ + AGENTS.md)"
    )
    p_codex.add_argument("--output", default=None, help="Output directory (default: repo root)")
    p_codex.add_argument("--dry-run", action="store_true", help="Show the generation plan without writing files")
    p_codex.set_defaults(func=commands.cmd_adapter_codex)

    p_deepseek = p_adapter_sub.add_parser(
        "deepseek", help="Generate DeepSeek Harness assets (.dsh/ + AGENTS.local.md)"
    )
    p_deepseek.add_argument("--output", default=None, help="Output directory (default: repo root)")
    p_deepseek.add_argument("--dry-run", action="store_true", help="Show the generation plan without writing files")
    p_deepseek.set_defaults(func=commands.cmd_adapter_deepseek)

    p_pi = p_adapter_sub.add_parser(
        "pi", help="Generate Pi assets (settings.json + AGENTS.md + .pi/ + skills)"
    )
    p_pi.add_argument("--output", default=None, help="Output directory (default: repo root)")
    p_pi.add_argument("--dry-run", action="store_true", help="Show the generation plan without writing files")
    p_pi.set_defaults(func=commands.cmd_adapter_pi)

    p_hermes = p_adapter_sub.add_parser(
        "hermes", help="Generate Hermes assets (settings.json + AGENTS.md + .hermes/ + skills)"
    )
    p_hermes.add_argument("--output", default=None, help="Output directory (default: repo root)")
    p_hermes.add_argument("--dry-run", action="store_true", help="Show the generation plan without writing files")
    p_hermes.set_defaults(func=commands.cmd_adapter_hermes)

    p_antigravity = p_adapter_sub.add_parser(
        "antigravity", help="Generate Antigravity assets (.agents/rules + .agents/skills + mcp_config.json)"
    )
    p_antigravity.add_argument("--output", default=None, help="Output directory (default: repo root)")
    p_antigravity.add_argument("--dry-run", action="store_true", help="Show the generation plan without writing files")
    p_antigravity.set_defaults(func=commands.cmd_adapter_antigravity)

    p_adapter_all = p_adapter_sub.add_parser(
        "all",
        help="Generate claude-code, codex, deepseek and pi (Hermes writes shared AGENTS.md/settings.json: run adapter hermes separately)",
    )
    p_adapter_all.add_argument("--output", default=None, help="Output directory (default: repo root)")
    p_adapter_all.add_argument("--dry-run", action="store_true", help="Show the generation plan without writing files")
    p_adapter_all.set_defaults(func=commands.cmd_adapter_all)

    for adapter_parser in (p_opencode, p_claude, p_codex, p_deepseek, p_pi, p_hermes, p_antigravity, p_adapter_all):
        adapter_parser.add_argument(
            "--global",
            dest="global_",
            action="store_true",
            help="Install the agent layer at user level (supported harnesses; T32)",
        )

    # coverage
    p_coverage = sub.add_parser("coverage", help="Document coverage baseline (governed)")
    p_coverage_sub = p_coverage.add_subparsers(dest="coverage_command", required=True)
    p_rebase = p_coverage_sub.add_parser(
        "rebase",
        help="Rebase the coverage baseline after published docs change (journalled)",
    )
    p_rebase.add_argument(
        "--reason", required=True,
        help="Why the baseline changes; recorded in the ledger (a rebase is never anonymous)",
    )
    p_rebase.add_argument(
        "--by", default="operator", help="Actor recorded in the ledger (default: operator)",
    )
    p_rebase.set_defaults(func=commands.cmd_coverage_rebase)

    # install
    p_install = sub.add_parser(
        "install",
        help="Operator setup: detect the OS, preflight dependencies, register MCP servers in the runtime",
    )
    p_install.add_argument("--project", default=".", help="Target project directory (default: current directory)")
    p_install.add_argument("--global", action="store_true",
                           help="Register into the user config instead of the project config")
    install_group = p_install.add_mutually_exclusive_group()
    install_group.add_argument("--all", action="store_true", help="Register every MCP server (default)")
    install_group.add_argument("--with", dest="with_", default=None,
                               help="Comma-separated list of MCP servers to register (e.g. context7,filesystem)")
    p_install.add_argument("--no-register", dest="no_register", action="store_true",
                           help="Preflight and plan only; perform no registration")
    p_install.add_argument("--no-verify-servers", dest="verify_servers", action="store_false",
                           help="Skip the MCP initialize handshake before registering "
                                "(faster, but a server that cannot start may be registered)")
    p_install.add_argument("--generate-adapter", dest="generate_adapter", action="store_true",
                           help="Optionally generate the OpenCode adapter for the target project")
    p_install.add_argument("--env-target", dest="env_target", default="auto",
                           choices=["auto", "windows", "wsl", "linux", "macos"],
                           help="Runtime environment to target when resolving paths "
                                "(default: auto = this host; wsl translates Windows paths to /mnt/<drive>)")
    p_install.add_argument("--bootstrap", action="store_true",
                           help="Run the unified SE installer (se-installer) to install SE Core, Console, MCPs, runtimes, and generate runtime configs before MCP registration")
    p_install.add_argument("--bootstrap-components", dest="bootstrap_components", default=None,
                           help="Comma-separated component IDs for --bootstrap (default: recommended)")
    p_install.add_argument("--bootstrap-runtimes", dest="bootstrap_runtimes", default=None,
                           help="Comma-separated runtimes for --bootstrap (default: opencode)")
    p_install.add_argument("--dry-run", dest="dry_run", action="store_true",
                           help="Plan only; write nothing")
    p_install.add_argument("--yes", action="store_true",
                           help="Compatibility flag; install is already non-interactive")
    p_install.add_argument("--json", action="store_true",
                           help="Emit a machine-readable se.report/1 envelope")
    p_install.set_defaults(func=commands.cmd_install, verify_servers=True)

    # setup: one command for a newcomer (install + adapter + MCP + doctor).
    p_setup = sub.add_parser(
        "setup",
        help="One command: install + adapter (auto-detected) + MCP + doctor + console URL",
    )
    p_setup.add_argument(
        "--project", default=".",
        help="Target project directory (default: current directory)",
    )
    p_setup.add_argument(
        "--harness", default="auto", choices=["auto", *sorted(HARNESS_DIRS)],
        help="Adapter to generate (default: auto-detect from artifacts)",
    )
    setup_mode = p_setup.add_mutually_exclusive_group()
    setup_mode.add_argument(
        "--dry-run", action="store_true",
        help="Plan every step; write nothing and do not open the browser",
    )
    setup_mode.add_argument(
        "--explain", action="store_true",
        help="Describe each step and the surface it touches; run nothing",
    )
    setup_mode.add_argument(
        "--check", action="store_true",
        help="Run only the read-only diagnosis (doctor)",
    )
    p_setup.add_argument(
        "--open", action="store_true",
        help="Open the console URL after success (the server must already be running)",
    )
    p_setup.set_defaults(func=commands.cmd_setup)

    # sync
    p_sync = sub.add_parser(
        "sync",
        help="Reconcile declared MCP servers with the runtime config (register missing, never touch foreign entries)",
    )
    p_sync.add_argument("--project", default=".", help="Target project directory (default: current directory)")
    p_sync.add_argument("--dry-run", dest="dry_run", action="store_true",
                        help="Report the reconciliation without registering anything")
    p_sync.add_argument("--json", action="store_true",
                        help="Emit a machine-readable se.report/1 envelope")
    p_sync.set_defaults(func=commands.cmd_sync)

    # uninstall
    p_uninstall = sub.add_parser(
        "uninstall",
        help="Remove SE-managed MCP servers and optionally purge SE artifacts from OpenCode (plan by default; use --apply to perform)",
    )
    p_uninstall.add_argument("--project", default=".", help="Target project directory (default: current directory)")
    p_uninstall.add_argument("--apply", action="store_true",
                             help="Perform the removal (default is a plan-only dry-run)")
    p_uninstall.add_argument("--dry-run", dest="dry_run", action="store_true",
                             help="Force a plan-only run (the default)")
    p_uninstall.add_argument("-i", "--interactive", action="store_true",
                             help="Interactive purge with per-item selection")
    p_uninstall.add_argument("--all", action="store_true",
                             help="Select everything SE-related (managed + untracked SE MCPs + .opencode/)")
    p_uninstall.add_argument("--include-untracked-se-mcps", action="store_true",
                             help="Also remove SE-related MCPs not tracked in lifecycle-state (e.g., se-memory-server)")
    p_uninstall.add_argument("--remove-opencode-dir", action="store_true",
                             help="Remove generated .opencode/ directory (with backup)")
    p_uninstall.add_argument("--purge-adapter", action="store_true",
                             help="Alias for --remove-opencode-dir")
    p_uninstall.add_argument("--keep-opencode-jsonc", action="store_true",
                             help="Do not touch opencode.jsonc")
    p_uninstall.add_argument("--force", action="store_true",
                             help="Skip extra confirmations in non-interactive runs")
    p_uninstall.add_argument("--json", action="store_true",
                             help="Emit a machine-readable se.report/1 envelope")
    p_uninstall.set_defaults(func=commands.cmd_uninstall)

    # upgrade (fetch -> ff-only -> migrations -> adapters -> sync -> doctor)
    from . import upgrade as upgrade_cmd

    p_upgrade = sub.add_parser(
        "upgrade",
        help="Upgrade the system to a published tag (--check/--dry-run plan only; --recover repairs an interrupted run)",
    )
    p_upgrade.add_argument("--project", default=".", help="Target system directory (default: current directory)")
    p_upgrade.add_argument("--check", action="store_true",
                           help="Resolve the target version and run the read-only preflight (writes nothing)")
    p_upgrade.add_argument("--dry-run", dest="dry_run", action="store_true",
                           help="Same as --check; report the plan without writing")
    p_upgrade.add_argument("--json", action="store_true",
                           help="Emit a machine-readable se.report/1 envelope")
    p_upgrade.add_argument("--offline", action="store_true",
                           help="Use local tags only; never invoke git ls-remote")
    p_upgrade.add_argument("--git-path", dest="git_path", default=None,
                           help="Explicit path to the git binary (when git is not on PATH)")
    p_upgrade.add_argument("--include-projects", dest="include_projects", action="store_true",
                           help="Include PROJECTS/ in a snapshot (opt-in; never copied by default)")
    p_upgrade.add_argument("--allow-downgrade", dest="allow_downgrade", action="store_true",
                           help="Allow selecting a tag older than the current version")
    p_upgrade.add_argument("--allow-prerelease", dest="allow_prerelease", action="store_true",
                           help="Consider pre-release tags (-rc, -beta) as candidates")
    p_upgrade.add_argument("--no-sync", dest="no_sync", action="store_true",
                           help="Do not require the opencode CLI during preflight and skip the sync step")
    p_upgrade.add_argument("--recover", action="store_true",
                           help="Recover an interrupted upgrade from .se/upgrade-in-progress.json (restores the snapshot and resets HEAD)")
    p_upgrade.set_defaults(func=upgrade_cmd.cmd_upgrade)

    # doctor
    p_doctor = sub.add_parser("doctor", help="Validate the Master System")
    p_doctor.add_argument("--json", action="store_true", help="Emit a machine-readable se.report/1 envelope")
    p_doctor.set_defaults(func=commands.cmd_doctor)

    # ceremony
    p_ceremony = sub.add_parser(
        "ceremony",
        help="Show the effective ceremony requirements for a project's declared work profile, and whether they are met",
    )
    p_ceremony.add_argument("--project", required=True, help="Managed project workspace")
    p_ceremony.add_argument("--json", action="store_true", help="Emit a machine-readable se.report/1 envelope")
    p_ceremony.set_defaults(func=commands.cmd_ceremony)

    # reconcile (read-only deterministic drift audit, support command)
    p_reconcile = sub.add_parser(
        "reconcile",
        help="Read-only deterministic document/governance drift audit (se.reconcile/1)",
    )
    p_reconcile.add_argument("--project", required=True, help="Managed project workspace")
    p_reconcile.add_argument("--json", action="store_true",
                             help="Emit the se.reconcile/1 envelope as ASCII-safe JSON")
    p_reconcile.add_argument("--strict", action="store_true",
                             help="Exit 1 on WARN as well as FAIL")
    p_reconcile.set_defaults(func=commands.cmd_reconcile)

    # repo (read-only local vs GitHub repository state, support command)
    p_repo = sub.add_parser(
        "repo",
        help="Read-only local vs GitHub repo state: branch, open PRs, unmerged branches (se.repo/1)",
    )
    p_repo.add_argument("--root", default=None, help="Repository checkout to inspect (default: SE repository root)")
    p_repo.add_argument("--no-fetch", action="store_true", help="Skip git fetch --prune before comparing")
    p_repo.add_argument("--no-github", action="store_true", help="Skip GitHub PR lookup (local state only)")
    p_repo.add_argument("--json", action="store_true", help="Emit se.repo/1 as ASCII-safe JSON")
    p_repo.set_defaults(func=commands.cmd_repo)

    # affected (read-only targeted test selection, support command)
    p_affected = sub.add_parser(
        "affected",
        help="Read-only targeted test selection from changed files (se.affected/1)",
    )
    p_affected.add_argument("--root", default=None, help="Repository checkout to inspect (default: SE repository root)")
    p_affected.add_argument("--base", default=None, help="Base ref to diff against (default: origin/main, main or HEAD)")
    p_affected.add_argument("--json", action="store_true", help="Emit se.affected/1 as ASCII-safe JSON")
    p_affected.set_defaults(func=commands.cmd_affected)

    # close (deterministic task/session closure, support command)
    p_close = sub.add_parser(
        "close",
        help="Deterministic task/session closure: version bump + flows + docs audit + memory (se.close/1)",
    )
    p_close.add_argument("--project", required=True, help="Managed project workspace")
    p_close.add_argument("--task", help="TASK id to mark DONE")
    p_close.add_argument("--run", help="RUN id to close")
    p_close.add_argument("--state", default="COMPLETED",
                         choices=["COMPLETED", "FAILED", "BLOCKED", "CANCELLED"],
                         help="Final RUN state (used with --run)")
    p_close.add_argument("--summary", help="Closure summary (recorded in CHANGELOG, RUN notes and memory)")
    p_close.add_argument("--next", dest="next_step", help="Next step recorded in the memory")
    p_close_bump = p_close.add_mutually_exclusive_group()
    p_close_bump.add_argument(
        "--bump",
        choices=["patch", "minor", "major", "none"],
        default=None,
        help="Project SemVer bump (default: patch when a flow changes, none on a no-op re-close)",
    )
    p_close_bump.add_argument("--no-bump", action="store_true",
                              help="Do not bump the project version (alias for --bump none)")
    p_close.add_argument(
        "--section",
        choices=["added", "changed", "deprecated", "removed", "fixed", "security"],
        help="CHANGELOG.md section (default: derived from the bump kind)",
    )
    p_close.add_argument("--by", default="agent", help="Actor recorded in the memory")
    p_close.add_argument("--tags", help="Comma-separated memory tags")
    p_close.add_argument("--idempotency-key", help="Replay-safe key for the memory write")
    p_close.add_argument("--dry-run", action="store_true", help="Plan without writing anything")
    p_close.add_argument("--json", action="store_true",
                         help="Emit the se.close/1 envelope as ASCII-safe JSON")
    p_close.set_defaults(func=commands.cmd_close)

# validate
    p_validate = sub.add_parser("validate", help="Validate schemas/agents/domains and a project")
    p_validate.add_argument("--project", default=None)
    p_validate.add_argument("--json", action="store_true", help="Emit a machine-readable se.report/1 envelope")
    p_validate.set_defaults(func=commands.cmd_validate)

    # audit (DECLARED_SUPPORT: read-only reproducible audit, outside the governed contract)
    p_audit = sub.add_parser(
        "audit",
        help="Read-only reproducible audits (support command; not a governed contract command)",
    )
    p_audit_sub = p_audit.add_subparsers(dest="audit_command", required=True)
    p_audit_ids = p_audit_sub.add_parser("ids", help="Reproducible AEO identifier audit")
    p_audit_ids.add_argument("--project", required=True, help="Markdown root to audit")
    p_audit_ids.add_argument("--json", action="store_true", help="Emit se.report/1 envelope")
    p_audit_ids.add_argument("--report", help="Write the Markdown report to this path")
    p_audit_ids.add_argument("--ref", help="Git ref to audit instead of the working tree")
    p_audit_ids.add_argument(
        "--compare-ref", help="Second git ref for the comparison block"
    )
    p_audit_ids.add_argument(
        "--fail-on-unresolved",
        action="store_true",
        help="Exit 1 if there are non-external unresolved IDs",
    )
    p_audit_ids.set_defaults(func=commands.cmd_audit_ids)

    # capabilities
    p_capabilities = sub.add_parser("capabilities", help="Capability governance: registry, policy check and resolution")
    p_capabilities.add_argument("--check", action="store_true", help="Validate declared capability policies (canonical skills/agents + optional project/task)")
    p_capabilities.add_argument("--project", default=None, help="Project directory for policy check / resolved plan")
    p_capabilities.add_argument("--task", default=None, help="Task artifact id (TASK-xxxx) within --project for plan / check")
    p_capabilities.add_argument("--json", action="store_true", help="Emit a machine-readable se.report/1 envelope instead of human-readable output.")
    p_capabilities.set_defaults(func=commands.cmd_capabilities)



    # skill

    p_skill = sub.add_parser("skill", help="Skill discovery and management")

    p_skill_sub = p_skill.add_subparsers(dest="skill_command", required=True)



    p_discover = p_skill_sub.add_parser("discover", help="Discover skills matching project capabilities")

    p_discover.add_argument("--project", required=True, help="Managed project workspace")

    p_discover.add_argument("--capability", action="append", help="Capability to match (repeatable)")

    p_discover.add_argument("--profile", default=None, help="Project profile JSON for capability inference")

    p_discover.add_argument("--max-candidates", type=int, default=10, help="Max candidates to return")

    p_discover.add_argument("--include-experimental", action="store_true", help="Include experimental skills")

    p_discover.add_argument("--require-approval", action="store_true", help="Only show skills requiring approval")

    p_discover.add_argument("--by", default=None, help="Requesting actor")

    p_discover.add_argument("--json", action="store_true", help="Emit a machine-readable se.report/1 envelope")

    p_discover.set_defaults(func=commands.cmd_skill)



    # memory

    p_memory = sub.add_parser("memory", help="Memory operations: add, query, get, search, index, link, update, supersede")

    p_memory_sub = p_memory.add_subparsers(dest="memory_command", required=True)



    p_mem_add = p_memory_sub.add_parser("add", help="Add a new memory record")

    p_mem_add.add_argument("--project", default=None, help="Managed project workspace (optional: defaults to global memory store)")

    p_mem_add.add_argument("--type", required=True, help="Memory type (decision, architecture, discovery, constraint, capability, verification, checkpoint, relationship, session, prompt)")

    p_mem_add.add_argument("--content", required=True, help="Memory content as JSON")

    p_mem_add.add_argument("--scope", default="project", choices=["project", "global", "architecture"], help="Memory scope")

    p_mem_add.add_argument("--tags", default=None, help="Comma-separated tags")

    p_mem_add.add_argument("--confidence", type=float, default=1.0, help="Confidence score (0-1)")

    p_mem_add.add_argument("--related", default=None, help="Comma-separated related memory IDs")

    p_mem_add.add_argument("--supersedes", default=None, help="Memory ID this supersedes")

    p_mem_add.add_argument("--topic-key", default=None, help="Family key: an existing record with this key is revised in place instead of duplicated")

    p_mem_add.add_argument("--review-after", default=None, help="ISO date after which this memory should be reviewed")

    p_mem_add.add_argument("--state", default="active", choices=["active", "archived", "needs_review", "deprecated"], help="Lifecycle state")

    p_mem_add.add_argument("--dedupe", action="store_true", help="Idempotent by content: an identical record is counted, not copied")

    p_mem_add.add_argument("--operation-id", default=None, help="Stable operation identifier for idempotent retries")

    p_mem_add.add_argument("--idempotency-key", default=None, help="Alias for operation-id; conflict if both provided with different values")

    p_mem_add.add_argument("--by", default=None, help="Author")

    p_mem_add.add_argument("--json", action="store_true", help="Emit a machine-readable se.report/1 envelope")

    p_mem_add.set_defaults(func=commands.cmd_memory)



    p_mem_query = p_memory_sub.add_parser("query", help="Query memories with filters")

    p_mem_query.add_argument("--project", default=None, help="Managed project workspace (optional for cross-project)")

    p_mem_query.add_argument("--type", default=None, help="Comma-separated memory types to filter")

    p_mem_query.add_argument("--tags", default=None, help="Comma-separated tags to filter")

    p_mem_query.add_argument("--by", default=None, help="Filter by author")

    p_mem_query.add_argument("--since", default=None, help="Filter by created after (ISO date)")

    p_mem_query.add_argument("--until", default=None, help="Filter by created before (ISO date)")

    p_mem_query.add_argument("--tags-mode", choices=["any", "all"], default="any", help="Tag match mode")

    p_mem_query.add_argument("--state", default=None, choices=["active", "archived", "needs_review", "deprecated"], help="Filter by lifecycle state (default: all except deprecated)")

    p_mem_query.add_argument("--limit", type=int, default=50, help="Max results")

    p_mem_query.add_argument("--offset", type=int, default=0, help="Offset for pagination")

    p_mem_query.add_argument("--json", action="store_true", help="Emit a machine-readable se.report/1 envelope")

    p_mem_query.set_defaults(func=commands.cmd_memory)



    p_mem_get = p_memory_sub.add_parser("get", help="Get a single memory by ID")

    p_mem_get.add_argument("--memory-id", required=True, help="Memory ID (MEM-XXXX)")

    p_mem_get.add_argument("--project", default=None, help="Managed project workspace (optional)")

    p_mem_get.add_argument("--json", action="store_true", help="Emit a machine-readable se.report/1 envelope")

    p_mem_get.set_defaults(func=commands.cmd_memory)



    p_mem_link = p_memory_sub.add_parser("link", help="Link two memories")

    p_mem_link.add_argument("--memory-id", required=True, help="Source memory ID")

    p_mem_link.add_argument("--related-id", required=True, help="Related memory ID")

    p_mem_link.add_argument("--project", required=True, help="Managed project workspace (memory IDs are project-scoped)")

    p_mem_link.add_argument("--relation", default="related", choices=["related", "supersedes", "superseded_by"], help="Relation type")

    p_mem_link.set_defaults(func=commands.cmd_memory)



    p_mem_update = p_memory_sub.add_parser("update", help="Update a memory record")

    p_mem_update.add_argument("--memory-id", required=True, help="Memory ID to update")

    p_mem_update.add_argument("--project", required=True, help="Managed project workspace (memory IDs are project-scoped)")

    p_mem_update.add_argument("--updates", required=True, help="Updates as JSON")

    p_mem_update.set_defaults(func=commands.cmd_memory)



    p_mem_supersede = p_memory_sub.add_parser("supersede", help="Mark a memory as superseded by another")

    p_mem_supersede.add_argument("--memory-id", required=True, help="Old memory ID to supersede")

    p_mem_supersede.add_argument("--new-id", required=True, help="New memory ID that supersedes")

    p_mem_supersede.add_argument("--project", required=True, help="Managed project workspace (memory IDs are project-scoped)")

    p_mem_supersede.set_defaults(func=commands.cmd_memory)



    p_mem_search = p_memory_sub.add_parser("search", help="Lexical search over memory records (derived FTS5 index)")

    p_mem_search.add_argument("--query", required=True, help="Search text (all terms must match)")

    p_mem_search.add_argument("--project", default=None, help="Managed project workspace (optional for cross-project search)")

    p_mem_search.add_argument("--type", default=None, help="Comma-separated memory types to filter")

    p_mem_search.add_argument("--limit", type=int, default=10, help="Max results")

    p_mem_search.add_argument("--offset", type=int, default=0, help="Offset for pagination")

    p_mem_search.add_argument("--candidates", type=int, default=50, help="Lexical candidates offered to the semantic reranker")

    semantic = p_mem_search.add_mutually_exclusive_group()

    semantic.add_argument("--semantic", dest="semantic", action="store_true", default=None, help="Require the local embedding reranker; fail when no model is installed")

    semantic.add_argument("--no-semantic", dest="semantic", action="store_false", default=None, help="Disable the embedding reranker even when a model is installed")

    p_mem_search.add_argument("--json", action="store_true", help="Emit a machine-readable se.report/1 envelope")

    p_mem_search.set_defaults(func=commands.cmd_memory)



    p_mem_index = p_memory_sub.add_parser("index", help="Build or refresh the derived search index")

    p_mem_index.add_argument("--rebuild", action="store_true", help="Discard the index and rebuild it from the canonical records")

    p_mem_index.add_argument("--json", action="store_true", help="Emit a machine-readable se.report/1 envelope")

    p_mem_index.set_defaults(func=commands.cmd_memory)


    p_mem_gc = p_memory_sub.add_parser("gc", help="Garbage collect expired/eligible memories")

    p_mem_gc.add_argument("--project", default=None, help="Managed project workspace (optional for global GC)")

    p_mem_gc.add_argument("--older-than-days", type=int, default=None, help="Delete memories older than N days from created_at")

    p_mem_gc.add_argument("--tags", default=None, help="Comma-separated tags: only memories with ALL tags considered")

    p_mem_gc.add_argument("--state", default=None, help="Comma-separated states to consider (default: archived,deprecated)")

    p_mem_gc.add_argument("--dry-run", action="store_true", help="Only report what would be deleted without deleting")

    p_mem_gc.add_argument("--json", action="store_true", help="Emit a machine-readable se.report/1 envelope")

    p_mem_gc.set_defaults(func=commands.cmd_memory)


    # context

    # context
    p_context = sub.add_parser("context", help="Reconstruct the minimum relevant context (AUTO-02)")
    p_context.add_argument("--project", required=True, help="Managed project workspace")
    p_context.add_argument("--scope", default="identity", help="Context level: identity|work|authority|trace|deep (default: identity)")
    p_context.add_argument("--focus", default=None, help="Optional focus id (TASK-xxxx/REQ-xxxx/OBJ-xxxx/... or the project id)")
    p_context.add_argument("--json", action="store_true", help="Emit a machine-readable se.report/1 envelope")
    p_context.set_defaults(func=commands.cmd_context)

    # trace
    p_trace = sub.add_parser("trace", help="Trace record dependencies (READ-ONLY)")
    p_trace.add_argument("--project", required=True, help="Managed project workspace")
    p_trace.add_argument("record_id", help="Record ID to trace (e.g. REQ-0001, TASK-0005)")
    p_trace.add_argument(
        "--kind",
        default=None,
        choices=[
            "objective",
            "requirement",
            "task",
            "artifact",
            "evidence",
            "decision",
            "acceptance",
            "release",
            "sdd",
            "odd",
            "rdd",
            "run",
        ],
        help="Force record kind (required for SDD/ODD/RDD/RUN which have no prefix)",
    )
    p_trace.add_argument(
        "--depth", type=int, default=3, help="Traversal depth (default: 3)"
    )
    p_trace.add_argument(
        "--cap", type=int, default=100, help="Max nodes to visit (default: 100)"
    )
    p_trace.add_argument(
        "--direction",
        choices=["forward", "reverse", "both"],
        default="forward",
        help="Traversal direction: forward (descendants), reverse (ancestors), both (default: forward)",
    )
    p_trace.add_argument(
        "--json", action="store_true", help="Emit a machine-readable se.trace/1 envelope"
    )
    p_trace.set_defaults(func=commands.cmd_trace)

    # handoff
    p_handoff = sub.add_parser("handoff", help="Create or load a HANDOFF.json artifact for project continuity")
    p_handoff_sub = p_handoff.add_subparsers(dest="subcommand", required=True)
    p_handoff_create = p_handoff_sub.add_parser("create", help="Generate HANDOFF.json from current project state")
    p_handoff_create.add_argument("--project", required=True, help="Managed project workspace")
    p_handoff_create.add_argument("--scope", default="trace", help="Context level: identity|work|authority|trace|deep (default: trace)")
    p_handoff_create.add_argument("--focus", default=None, help="Optional focus id for context snapshot")
    p_handoff_create.add_argument("--by", default=None, help="Author of handoff")
    p_handoff_create.add_argument("--force", action="store_true", help="Overwrite existing HANDOFF.json")
    p_handoff_create.add_argument("--json", action="store_true", help="Emit machine-readable se.report/1 envelope")
    p_handoff_create.set_defaults(func=commands.cmd_handoff)
    p_handoff_load = p_handoff_sub.add_parser("load", help="Load and validate a HANDOFF.json artifact")
    p_handoff_load.add_argument("--project", required=True, help="Managed project workspace")
    p_handoff_load.add_argument("--file", default=None, help="Path to HANDOFF.json (default: <project>/HANDOFF.json)")
    p_handoff_load.add_argument("--json", action="store_true", help="Emit machine-readable se.report/1 envelope")
    p_handoff_load.set_defaults(func=commands.cmd_handoff)

    # archive
    p_archive = sub.add_parser("archive", help="Create a verified archive bundle of the project")
    p_archive.add_argument("--project", required=True, help="Managed project workspace")
    p_archive.add_argument("--output", default=None, help="Output archive path (default: <cwd>/<project_id>-<version>-<date>.tar.gz)")
    p_archive.add_argument("--by", default=None, help="Author of archive")
    p_archive.add_argument("--force", action="store_true", help="Archive even if validation fails")
    p_archive.add_argument("--json", action="store_true", help="Emit machine-readable se.report/1 envelope")
    p_archive.set_defaults(func=commands.cmd_archive)

    # restore
    p_restore = sub.add_parser("restore", help="Restore a project from an archive bundle")
    p_restore.add_argument("archive", help="Path to archive .tar.gz file")
    p_restore.add_argument("--target", default=None, help="Target directory (default: <cwd>/restored)")
    p_restore.add_argument("--force", action="store_true", help="Overwrite existing target / ignore hash mismatches")
    p_restore.add_argument("--json", action="store_true", help="Emit machine-readable se.report/1 envelope")
    p_restore.set_defaults(func=commands.cmd_restore)



    # status

    p_status = sub.add_parser("status", help="Aggregate project status: validate, gates, capabilities, memory (--doctor for canonical, --deep for doc scans)")

    p_status.add_argument("--project", required=True, help="Managed project workspace")

    p_status.add_argument("--gate", default=None, help="Evaluate a specific gate (default: all)")

    p_status.add_argument("--doctor", action="store_true", help="Include full canonical doctor checks (slow on DrvFs)")

    p_status.add_argument("--deep", action="store_true", help="Include deep document scans (slow on DrvFs)")

    p_status.add_argument("--json", action="store_true", help="Emit a machine-readable se.report/1 envelope")

    p_status.set_defaults(func=commands.cmd_status)





    # orchestrate

    p_orchestrate = sub.add_parser("orchestrate", help="Workflow orchestration: create, execute, list")

    p_orchestrate_sub = p_orchestrate.add_subparsers(dest="orchestrate_command", required=True)



    p_orch_create = p_orchestrate_sub.add_parser("create", help="Create a new workflow definition")

    p_orch_create.add_argument("--project", required=True, help="Managed project workspace")

    p_orch_create.add_argument("--name", required=True, help="Workflow name")

    p_orch_create.add_argument("--description", default="", help="Workflow description")

    p_orch_create.add_argument("--nodes", required=True, help="Nodes JSON file (array of node definitions)")

    p_orch_create.add_argument("--edges", default=None, help="Edges JSON file (array of edge definitions)")

    p_orch_create.add_argument("--gates", default=None, help="Gates JSON file (array of gate assignments)")

    p_orch_create.add_argument("--json", action="store_true", help="Emit machine-readable se.report/1 envelope")

    p_orch_create.set_defaults(func=commands.cmd_orchestrate)



    p_orch_execute = p_orchestrate_sub.add_parser("execute", help="Execute a workflow")

    p_orch_execute.add_argument("--workflow", required=True, help="Workflow ID (WF-XXXX)")

    p_orch_execute.add_argument("--project", required=True, help="Managed project workspace")

    p_orch_execute.add_argument("--execution-id", default=None, help="Explicit execution ID (auto-generated if omitted)")

    p_orch_execute.add_argument("--start-node", default=None, help="Node ID to start execution from (for resume)")

    p_orch_execute.add_argument("--dry-run", action="store_true", help="Validate and plan only, don't execute")

    p_orch_execute.add_argument("--native", action="store_true", help="Generate prompt for OpenCode-native execution via the subagent tool")

    p_orch_execute.add_argument("--resume-from", default=None, help="Resume execution from checkpoint ID (CP-XXXX)")

    p_orch_execute.add_argument("--json", action="store_true", help="Emit machine-readable se.report/1 envelope")

    p_orch_execute.set_defaults(func=commands.cmd_orchestrate)



    p_orch_checkpoint = p_orchestrate_sub.add_parser("checkpoint", help="Manage workflow checkpoints")
    p_orch_checkpoint_sub = p_orch_checkpoint.add_subparsers(dest="checkpoint_command", required=True)
    p_cp_list = p_orch_checkpoint_sub.add_parser("list", help="List checkpoints")
    p_cp_list.add_argument("--project", required=True, help="Managed project workspace")
    p_cp_list.add_argument("--workflow", default=None, help="Filter by workflow ID")
    p_cp_list.add_argument("--json", action="store_true", help="Emit machine-readable se.report/1 envelope")
    p_cp_list.set_defaults(func=commands.cmd_orchestrate_checkpoint)

    p_cp_clean = p_orch_checkpoint_sub.add_parser("clean", help="Clean old checkpoints")
    p_cp_clean.add_argument("--project", required=True, help="Managed project workspace")
    p_cp_clean.add_argument("--workflow", default=None, help="Filter by workflow ID")
    p_cp_clean.add_argument("--keep", type=int, default=10, help="Number of checkpoints to keep")
    p_cp_clean.set_defaults(func=commands.cmd_orchestrate_checkpoint)

    p_cp_delete = p_orch_checkpoint_sub.add_parser("delete", help="Delete a checkpoint")
    p_cp_delete.add_argument("--project", required=True, help="Managed project workspace")
    p_cp_delete.add_argument("--checkpoint", required=True, help="Checkpoint ID (CP-XXXX)")
    p_cp_delete.set_defaults(func=commands.cmd_orchestrate_checkpoint)

    p_orch_list = p_orchestrate_sub.add_parser("list", help="List workflows in a project")

    p_orch_list.add_argument("--project", required=True, help="Managed project workspace")

    p_orch_list.add_argument("--json", action="store_true", help="Emit machine-readable se.report/1 envelope")

    p_orch_list.set_defaults(func=commands.cmd_orchestrate)

    # subagent
    p_subagent = sub.add_parser(
        "subagent",
        help="Execute a subagent with full token economy (reuses AgentRunner)",
        epilog=(
            "Exit codes for this command only: 0=COMPLETED, "
            "1=failure/refusal/error, 2=argparse usage error, 3=SIMULATED. "
            "This mapping is not a global CLI convention."
        ),
    )
    p_subagent.add_argument("--project", required=True, help="Managed project workspace")
    p_subagent.add_argument("--agent", required=True, help="Agent role (analyst, architect, planner, implementer, tester, reviewer, security, documentation, explorer, devops, visual)")
    p_subagent.add_argument("--action", required=True, help="Action to execute (e.g., analyze_requirements, create_design, implement_task)")
    p_subagent.add_argument("--inputs", default="{}", help="JSON inputs for the action")
    p_subagent.add_argument("--context", default="{}", help="JSON context for the agent")
    p_subagent.add_argument("--max-tokens", type=int, default=None, help="Override max tokens (default: agent config)")
    p_subagent.add_argument("--temperature", type=float, default=None, help="Override temperature (default: agent config)")
    p_subagent.add_argument("--simulate", action="store_true", help="Run with the deterministic DummyProvider (no model call). Result is reported as SIMULATED and exits 3.")
    p_subagent.add_argument("--json", action="store_true", help="Emit machine-readable JSON output")
    p_subagent.set_defaults(func=commands.cmd_subagent)

    # intelligence
    p_intel = sub.add_parser("intelligence", help="Integration layer: skill discovery + memory + orchestration plan + gates (READ-ONLY)")
    p_intel.add_argument("--project", required=True, help="Managed project workspace")
    p_intel.add_argument("--capability", action="append", help="Capability to match (repeatable; inferred if omitted)")
    p_intel.add_argument("--workflow", default=None, help="Workflow ID (WF-XXXX) to plan (dry-run)")
    p_intel.add_argument("--by", default=None, help="Requesting actor")
    p_intel.add_argument("--memory", dest="memory", action="append", default=None, help="Topic this session is about; adds matching memories to the context (repeatable)")
    p_intel.add_argument("--memory-limit", dest="memory_limit", type=int, default=10, help="Maximum memories injected by --memory (default: 10)")
    p_intel.add_argument("--json", action="store_true", help="Emit a machine-readable se.report/1 envelope")
    p_intel.set_defaults(func=commands.cmd_intelligence)

    # health
    p_health = sub.add_parser("health", help="Aggregate health status from existing checks (doctor, validate, capabilities, review)")
    p_health.add_argument("--project", required=True, help="Managed project workspace")
    p_health.add_argument("--json", action="store_true", help="Emit a machine-readable se.report/1 envelope instead of human-readable output")
    p_health.add_argument("--scope", choices=["identity", "work", "authority", "trace", "deep", "consistency", "conformance"], default="identity", help="Health check scope (default: identity)")
    p_health.set_defaults(func=commands.cmd_health)

    # auto
    p_auto = sub.add_parser("auto", help="Deterministic decision engine: consumes health and emits next-action decision (se.auto/1)")
    p_auto.add_argument("--project", required=True, help="Managed project workspace")
    p_auto.add_argument("--json", action="store_true", help="Emit a machine-readable se.auto/1 envelope instead of human-readable output")
    p_auto.set_defaults(func=commands.cmd_auto)

    # graph (read-only support command)
    p_graph = sub.add_parser("graph", help="Inspect native Python CodeGraph and unified SE engineering graph (read-only)")
    p_graph.add_argument("--project", default=".", help="Project or code directory to inspect")
    p_graph.add_argument("--code-root", dest="code_root", default=None, help="Optional code directory when --project points to a governance workspace")
    p_graph.add_argument("--impact", default=None, help="Module ID or relative .py path to compute impact radius")
    p_graph.add_argument("--depth", type=int, default=2, help="Impact traversal depth (default: 2)")
    p_graph.add_argument("--tests", action="store_true", help="Include impacted test files for --impact")
    p_graph.add_argument("--unified", action="store_true", help="Build unified engineering graph (Code AST + SE governance records)")
    p_graph.add_argument("--json", action="store_true", help="Emit machine-readable JSON graph")
    p_graph.set_defaults(func=commands.cmd_graph)

    # collab (multi-user remote collaboration support command)
    p_collab = sub.add_parser("collab", help="Multi-user remote collaboration: actor identity and optimistic resource leases")
    p_collab_sub = p_collab.add_subparsers(dest="collab_action", required=False)

    p_cw = p_collab_sub.add_parser("whoami", help="Show resolved portable actor identity")
    p_cw.add_argument("--actor", default=None)
    p_cw.add_argument("--harness", default=None)
    p_cw.add_argument("--json", action="store_true")
    p_cw.set_defaults(func=commands.cmd_collab)

    p_cs = p_collab_sub.add_parser("status", help="List active leases in a project")
    p_cs.add_argument("--project", default=".")
    p_cs.add_argument("--json", action="store_true")
    p_cs.set_defaults(func=commands.cmd_collab)

    p_cc = p_collab_sub.add_parser("claim", help="Acquire or renew an optimistic lease on a TASK/WF/file")
    p_cc.add_argument("--project", default=".")
    p_cc.add_argument("--resource", required=True)
    p_cc.add_argument("--actor", default=None)
    p_cc.add_argument("--harness", default=None)
    p_cc.add_argument("--ttl", type=int, default=1800)
    p_cc.add_argument("--note", default="")
    p_cc.add_argument("--json", action="store_true")
    p_cc.set_defaults(func=commands.cmd_collab)

    p_cr = p_collab_sub.add_parser("release", help="Release an active lease")
    p_cr.add_argument("--project", default=".")
    p_cr.add_argument("--resource", required=True)
    p_cr.add_argument("--actor", default=None)
    p_cr.add_argument("--force", action="store_true")
    p_cr.add_argument("--json", action="store_true")
    p_cr.set_defaults(func=commands.cmd_collab)
    p_collab.set_defaults(func=commands.cmd_collab)

    # eval (continuous evaluation & full-stack specialty packs)
    p_eval = sub.add_parser("eval", help="Continuous evaluation metrics and full-stack specialty pack detection (read-only)")
    p_eval.add_argument("--project", default=".", help="Project directory to evaluate")
    p_eval.add_argument("--specialties", action="store_true", help="Include detected full-stack specialty packs")
    p_eval.add_argument("--json", action="store_true", help="Emit machine-readable JSON evaluation report")
    p_eval.set_defaults(func=commands.cmd_eval)

    # shema-ai
    p_shema = sub.add_parser(
        "shema-ai",
        help="SHEMA-AI Unified Interface: Model config, Install, Sync, Uninstall, Doctor",
        description="SE SHEMA-AI: Orchestration, Model Configuration, Installation, Sync, Uninstall",
    )
    p_shema_sub = p_shema.add_subparsers(dest="shema_command", required=False)

    # shema-ai model
    p_model = p_shema_sub.add_parser("model", help="Model configuration per agent (TUI)")
    p_model.add_argument("--tui", action="store_true", help="Launch TUI (default)")
    p_model.add_argument("--list", action="store_true", help="List current assignments")
    p_model.add_argument("--set", nargs=2, metavar=("AGENT", "MODEL"), help="Set agent model (provider/model[variant])")
    p_model.add_argument("--unset", metavar="AGENT", help="Unset agent override")
    p_model.add_argument("--providers", action="store_true", help="List providers & models")
    p_model.add_argument("--global-model", metavar="MODEL", help="Set global model (provider/model[variant])")
    p_model.add_argument("--json", action="store_true", help="Emit machine-readable output")
    p_model.set_defaults(func=commands.cmd_shema_model)

    # shema-ai install
    p_install = p_shema_sub.add_parser("install", help="Install/update components (TUI)")
    p_install.add_argument("--tui", action="store_true", help="Launch TUI (default)")
    p_install.add_argument("--components", help="Comma-separated components")
    p_install.add_argument("--runtimes", help="Comma-separated runtimes")
    p_install.add_argument("--dry-run", action="store_true")
    p_install.set_defaults(func=commands.cmd_shema_install)

    # shema-ai sync
    p_sync = p_shema_sub.add_parser("sync", help="Sync declared vs registered vs actual")
    p_sync.add_argument("--project", default=".", help="Target project directory")
    p_sync.add_argument("--dry-run", dest="dry_run", action="store_true")
    p_sync.add_argument("--json", action="store_true")
    p_sync.set_defaults(func=commands.cmd_sync)

    # shema-ai uninstall
    p_uninstall = p_shema_sub.add_parser("uninstall", help="Uninstall SE-managed MCPs")
    p_uninstall.add_argument("--project", default=".", help="Target project directory")
    p_uninstall.add_argument("--apply", action="store_true")
    p_uninstall.add_argument("--dry-run", dest="dry_run", action="store_true")
    p_uninstall.add_argument("--json", action="store_true")
    p_uninstall.set_defaults(func=commands.cmd_uninstall)

    # shema-ai doctor
    p_doctor = p_shema_sub.add_parser("doctor", help="Health check & diagnostics")
    p_doctor.add_argument("--project", default=".", help="Target project directory")
    p_doctor.add_argument("--json", action="store_true")
    p_doctor.set_defaults(func=commands.cmd_shema_ai_doctor)

    # If `se shema-ai` without subcommand -> main menu TUI
    p_shema.set_defaults(func=commands.cmd_shema_main)

    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if getattr(args, "command", None) == "upgrade" and getattr(args, "recover", False):
        if getattr(args, "check", False) or getattr(args, "dry_run", False):
            parser.error("--recover cannot be combined with --check or --dry-run")
    try:
        return args.func(args)
    except FileNotFoundError as exc:
        if getattr(args, "json", False):
            from .reporting import error_envelope, render_json
            print(render_json(error_envelope(getattr(args, "command", "unknown"), str(exc), status="BLOCKED")))
        else:
            print(f"FAIL: {exc}")
        return 1
    except Exception as exc:  # pragma: no cover - defensive top-level guard
        if getattr(args, "json", False):
            from .reporting import error_envelope, render_json
            print(render_json(error_envelope(getattr(args, "command", "unknown"), f"unexpected error: {exc}", status="FAIL")))
        else:
            print(f"FAIL: unexpected error: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())