"""AEO-RSK-0015 regression tests: cooperative timeout cancellation & fail-closed retry guard."""

from __future__ import annotations

import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "SCRIPTS"))
sys.path.insert(0, str(ROOT / "TESTS"))

import support
from se_core.orchestration.compiler import compile_project_plan
from se_core.orchestration.engine import OrchestrationEngine
from se_core.paths import load_json


class CooperativeTimeoutCancellationTests(unittest.TestCase):
    def test_cooperative_worker_cancels_on_timeout_and_retries_safely(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = Path(td) / "PRJ-COOP-01"
            support.make_project(project)
            project_id = load_json(project / "PROJECT.json")["project_id"]
            support.write_json(
                project / "tasks" / "TASK-0001.json",
                support.task(id="TASK-0001", status="READY", dependencies=[]),
            )
            wf, _ = compile_project_plan(
                project,
                save=True,
                emit_artifacts=False,
                default_timeout_seconds=1,
                default_retry_policy={"max_retries": 1, "backoff_seconds": 1},
            )

            calls = 0
            cancel_observed = threading.Event()

            def cooperative_node(node, proj_dir, ctx, workflow, cancel_event=None):
                nonlocal calls
                calls += 1
                if calls == 1:
                    assert cancel_event is not None
                    if cancel_event.wait(timeout=3.0):
                        cancel_observed.set()
                    return {"status": "FAILED", "error": "cancelled"}
                return {"status": "COMPLETED", "outputs": {"out_task_0001": "recovered"}}

            engine = OrchestrationEngine(root=ROOT)
            with (
                patch.object(engine, "_execute_node", side_effect=cooperative_node),
                patch("se_core.orchestration.engine.time.sleep", return_value=None),
            ):
                res = engine.execute(wf["workflow_id"], project_id, project_dir=project)

            self.assertTrue(cancel_observed.is_set(), "cancel_event was not signalled on timeout")
            self.assertEqual(res["status"], "COMPLETED")
            self.assertEqual(calls, 2)
            self.assertEqual(res["node_states"]["task-0001"]["retry_count"], 1)

    def test_non_cooperative_worker_aborts_retry_fail_closed_to_prevent_overlap(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = Path(td) / "PRJ-NONCOOP-01"
            support.make_project(project)
            project_id = load_json(project / "PROJECT.json")["project_id"]
            support.write_json(
                project / "tasks" / "TASK-0001.json",
                support.task(id="TASK-0001", status="READY", dependencies=[]),
            )
            wf, _ = compile_project_plan(
                project,
                save=True,
                emit_artifacts=False,
                default_timeout_seconds=1,
                default_retry_policy={"max_retries": 2, "backoff_seconds": 1},
            )

            calls = 0
            release_bg = threading.Event()

            def stubborn_node(node, proj_dir, ctx, workflow):
                nonlocal calls
                calls += 1
                release_bg.wait(timeout=2.0)
                return {"status": "COMPLETED", "outputs": {}}

            engine = OrchestrationEngine(root=ROOT)
            try:
                with (
                    patch.object(engine, "_execute_node", side_effect=stubborn_node),
                    patch("se_core.orchestration.engine.time.sleep", return_value=None),
                ):
                    res = engine.execute(wf["workflow_id"], project_id, project_dir=project)
            finally:
                release_bg.set()

            self.assertEqual(res["status"], "FAILED")
            self.assertEqual(calls, 1, "must not spawn overlapping retry while worker is still running")
            self.assertEqual(res["node_states"]["task-0001"]["retry_count"], 0)
            self.assertIn("aborting retry to prevent overlapping side effects", res["error"])


if __name__ == "__main__":
    unittest.main()
