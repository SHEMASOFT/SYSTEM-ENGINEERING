"""v0.17 tests: deterministic `se close` (version bump + flows + docs audit + memory)."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import support  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "SCRIPTS"))
from se_core.close import SCHEMA, bump_patch, close_project  # noqa: E402
from se_core.memory.engine import MemoryEngine  # noqa: E402
from se_core.paths import load_json  # noqa: E402

TS = support.TS


def _write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def _project(root: Path) -> Path:
    project = root / "proj"
    _write_json(project / "PROJECT.json", support.manifest())
    return project


def _task(project: Path, task_id="TASK-0001", status="IN_PROGRESS") -> None:
    _write_json(
        project / "tasks" / f"{task_id}.json",
        {
            "schema_version": "1",
            "id": task_id,
            "project_id": "PRJ-TEST-001",
            "title": "Close test task",
            "objective": "Verify se close marks the task DONE.",
            "type": "implementation",
            "status": status,
            "authorized_actions": ["READ", "WRITE_DOCS", "WRITE_MEMORY"],
            "created_at": TS,
            "updated_at": TS,
        },
    )


def _run(project: Path, run_id="RUN-0001", state="RUNNING") -> None:
    _write_json(
        project / "runs" / f"{run_id}.json",
        {
            "schema_version": "1",
            "run_id": run_id,
            "project_id": "PRJ-TEST-001",
            "state": state,
            "created_at": TS,
        },
    )


def _engine(root: Path) -> MemoryEngine:
    return MemoryEngine(root=root, global_store=root / "_gmem")


class BumpPatchTests(unittest.TestCase):
    def test_bump_patch_increments_last_component(self):
        self.assertEqual(bump_patch("0.1.0"), "0.1.1")
        self.assertEqual(bump_patch("1.2.9"), "1.2.10")
        self.assertEqual(bump_patch("0.16.3"), "0.16.4")

    def test_bump_patch_rejects_non_semver(self):
        for bad in ("", "1.0", "x.y.z", "1.0.0.0", None):
            with self.subTest(version=bad):
                with self.assertRaises(ValueError):
                    bump_patch(bad)


class CloseProjectTests(unittest.TestCase):
    def test_close_bumps_version_marks_task_done_closes_run_and_persists_memory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            project = _project(root)
            _task(project)
            _run(project)

            result = close_project(
                project,
                engine=_engine(root),
                task="TASK-0001",
                run="RUN-0001",
                summary="Done.",
                next_step="Ship it.",
                by="tester",
                tags=["close", "test"],
            )

            self.assertEqual(result["schema"], SCHEMA)
            self.assertEqual(result["status"], "PASS", result["errors"])
            self.assertEqual(result["project_id"], "PRJ-TEST-001")

            # Versioning: project patch bumped, manifest still valid on disk.
            self.assertTrue(result["version"]["bumped"])
            self.assertEqual(result["version"]["before"], "0.1.0")
            self.assertEqual(result["version"]["after"], "0.1.1")
            manifest = load_json(project / "PROJECT.json")
            self.assertEqual(manifest["version"], "0.1.1")

            # Flows: task DONE, run COMPLETED.
            self.assertEqual(load_json(project / "tasks" / "TASK-0001.json")["status"], "DONE")
            run = load_json(project / "runs" / "RUN-0001.json")
            self.assertEqual(run["state"], "COMPLETED")
            self.assertEqual(run["recovery"]["notes"], "Done.")

            # Docs: read-only reconcile reported.
            self.assertIn(result["documentation"]["reconcile"]["status"], ("PASS", "WARN", "FAIL"))
            self.assertTrue(result["documentation"]["manifest_valid"])

            # Memories: persisted and confirmed queryable.
            self.assertTrue(result["memory"]["confirmed"], result["memory"])
            self.assertTrue(str(result["memory"]["memory_id"]).startswith("MEM-"))
            self.assertEqual(result["errors"], [])

    def test_close_no_bump_leaves_version_untouched(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            project = _project(root)
            result = close_project(project, engine=_engine(root), bump_version=False)
            self.assertEqual(result["status"], "PASS", result["errors"])
            self.assertFalse(result["version"]["bumped"])
            self.assertEqual(load_json(project / "PROJECT.json")["version"], "0.1.0")

    def test_close_dry_run_writes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            project = _project(root)
            _task(project)
            _run(project)

            result = close_project(
                project, engine=_engine(root), task="TASK-0001", run="RUN-0001", dry_run=True
            )

            self.assertTrue(result["dry_run"])
            self.assertEqual(result["status"], "PASS", result["errors"])
            # Nothing mutated on disk.
            self.assertEqual(load_json(project / "PROJECT.json")["version"], "0.1.0")
            self.assertEqual(load_json(project / "tasks" / "TASK-0001.json")["status"], "IN_PROGRESS")
            self.assertEqual(load_json(project / "runs" / "RUN-0001.json")["state"], "RUNNING")
            # No memory written during a dry run.
            self.assertIsNone(result["memory"]["memory_id"])
            self.assertFalse(result["memory"]["confirmed"])

    def test_close_missing_task_id_is_a_soft_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            project = _project(root)
            result = close_project(project, engine=_engine(root), task="TASK-9999")
            self.assertEqual(result["status"], "FAIL")
            self.assertTrue(any("TASK-9999 not found" in e for e in result["errors"]))

    def test_close_reclosing_same_task_revises_memory_not_duplicating(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            project = _project(root)
            _task(project)
            engine = _engine(root)

            first = close_project(project, engine=engine, task="TASK-0001")
            second = close_project(project, engine=engine, task="TASK-0001")
            self.assertEqual(first["status"], "PASS", first["errors"])
            self.assertEqual(second["status"], "PASS", second["errors"])

            query = engine.query(project_id="PRJ-TEST-001", types=["session"], project_dir=project)
            session_memories = query["memories"]
            self.assertEqual(len(session_memories), 1, "topic-keyed close must not duplicate")
            self.assertTrue(second["memory"]["confirmed"])

    def test_close_rejects_invalid_run_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = _project(Path(tmp))
            with self.assertRaises(ValueError):
                close_project(project, engine=_engine(Path(tmp)), state="TECHNICOLOR")

    def test_close_requires_project_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError):
                close_project(Path(tmp) / "missing", engine=_engine(Path(tmp)))


class CloseCliTests(unittest.TestCase):
    def test_cli_close_json_is_ascii_safe_and_exits_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = _project(Path(tmp))
            _task(project)
            code, out = support.run_cli(
                "close", "--project", str(project), "--task", "TASK-0001",
                "--summary", "Listo.", "--json",
            )
            self.assertEqual(code, 0, out)
            # cp1252/ASCII-safe: non-ASCII summary must be escaped, never raw.
            self.assertEqual(out.encode("cp1252"), out.encode("ascii"))
            payload = json.loads(out)
            self.assertEqual(payload["schema"], SCHEMA)
            self.assertEqual(payload["status"], "PASS")
            self.assertEqual(payload["version"]["after"], "0.1.1")
            self.assertTrue(payload["memory"]["confirmed"])

    def test_cli_close_fail_exits_one_on_missing_task(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = _project(Path(tmp))
            code, out = support.run_cli("close", "--project", str(project), "--task", "NOPE", "--json")
            self.assertEqual(code, 1, out)
            self.assertEqual(json.loads(out)["status"], "FAIL")

    def test_cli_close_dry_run_changes_nothing_on_disk(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = _project(Path(tmp))
            _task(project)
            code, out = support.run_cli(
                "close", "--project", str(project), "--task", "TASK-0001", "--dry-run", "--json"
            )
            self.assertEqual(code, 0, out)
            self.assertTrue(json.loads(out)["dry_run"])
            self.assertEqual(load_json(project / "PROJECT.json")["version"], "0.1.0")
            self.assertEqual(load_json(project / "tasks" / "TASK-0001.json")["status"], "IN_PROGRESS")

    def test_cli_close_missing_project_exits_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, out = support.run_cli("close", "--project", tmp, "--json")
            self.assertEqual(code, 1, out)


if __name__ == "__main__":
    unittest.main()