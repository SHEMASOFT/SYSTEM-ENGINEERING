"""Phase 2 (Increment 2.2) tests: parallel DAG waves, transient retries, per-node TASK/EVD/ART/EXR."""

from __future__ import annotations

import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "SCRIPTS"))
sys.path.insert(0, str(ROOT / "TESTS"))

import support
from se_core.orchestration.compiler import compile_project_plan
from se_core.orchestration.engine import OrchestrationEngine
from se_core.orchestration.schemas import load_execution_schema
from se_core.paths import load_json
from se_core.schemas import validate


class ParallelWavesAndArtifactsTests(unittest.TestCase):
    def test_parallel_wave_executes_concurrently_retries_transient_and_emits_records(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = Path(td) / "PRJ-P2-WAVE"
            support.make_project(project)
            project_id = load_json(project / "PROJECT.json")["project_id"]

            # Diamond DAG: TASK-0001 -> (TASK-0002 || TASK-0003) -> TASK-0004
            support.write_json(
                project / "tasks" / "TASK-0001.json",
                support.task(id="TASK-0001", status="READY", dependencies=[]),
            )
            support.write_json(
                project / "tasks" / "TASK-0002.json",
                support.task(id="TASK-0002", status="READY", dependencies=["TASK-0001"]),
            )
            support.write_json(
                project / "tasks" / "TASK-0003.json",
                support.task(id="TASK-0003", status="READY", dependencies=["TASK-0001"]),
            )
            support.write_json(
                project / "tasks" / "TASK-0004.json",
                support.task(id="TASK-0004", status="READY", dependencies=["TASK-0002", "TASK-0003"]),
            )

            wf, _ = compile_project_plan(
                project,
                save=True,
                parallel=True,
                emit_artifacts=True,
                default_retry_policy={"max_retries": 1, "backoff_seconds": 1},
            )

            # Barrier proves task-0002 and task-0003 actually run concurrently in wave 1
            wave1_barrier = threading.Barrier(2, timeout=5.0)
            attempts: dict[str, int] = {}
            lock = threading.Lock()

            def fake_execute_node(node, proj_dir, ctx, workflow):
                nid = node["node_id"]
                with lock:
                    attempts[nid] = attempts.get(nid, 0) + 1
                    attempt = attempts[nid]

                if nid in ("task-0002", "task-0003") and attempt == 1:
                    wave1_barrier.wait()

                # Simulate transient failure on first attempt of task-0003
                if nid == "task-0003" and attempt == 1:
                    return {"status": "FAILED", "error": "transient network blip"}

                return {
                    "status": "COMPLETED",
                    "outputs": {f"out_{nid.replace('-', '_')}": f"done:{nid}"},
                    "telemetry": {
                        "provider_usage": {"prompt_tokens": 50, "completion_tokens": 20, "total_tokens": 70},
                        "context_processing": {"estimated_prompt_tokens": 50},
                    },
                }

            engine = OrchestrationEngine(root=ROOT)
            with (
                patch.object(engine, "_execute_node", side_effect=fake_execute_node),
                patch("se_core.orchestration.engine.time.sleep", return_value=None),
            ):
                result = engine.execute(
                    workflow_id=wf["workflow_id"],
                    project_id=project_id,
                    project_dir=project,
                )

            self.assertEqual(result["status"], "COMPLETED")
            # Validate output against execution.schema.json
            self.assertEqual(validate(result, load_execution_schema()), [])

            # Parallel wave executed + transient retry succeeded
            self.assertGreaterEqual(result["workflow_telemetry"]["parallel_waves_executed"], 1)
            self.assertEqual(result["node_states"]["task-0003"]["retry_count"], 1)
            self.assertEqual(result["workflow_telemetry"]["retry_count"], 1)

            # Every task updated to DONE + EVD, ART, EXR emitted
            for tid in ("TASK-0001", "TASK-0002", "TASK-0003", "TASK-0004"):
                tdata = load_json(project / "tasks" / f"{tid}.json")
                self.assertEqual(tdata["status"], "DONE")
                self.assertTrue(tdata.get("evidence"), f"{tid} should link emitted EVD")

            evd_files = list((project / "evidence").glob("EVD-*.json"))
            art_files = list((project / "artifacts").glob("ART-*.json"))
            exr_files = list((project / "execution_receipts").glob("EXR-*.json"))
            self.assertEqual(len(evd_files), 4)
            self.assertEqual(len(art_files), 4)
            self.assertEqual(len(exr_files), 4)


if __name__ == "__main__":
    unittest.main()
