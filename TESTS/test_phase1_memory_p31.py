"""Phase 1 Increment 1.3: MemoryEngine P3.1 fingerprint, recovery, GC & MCP external project_dir."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import support  # noqa: E402

from se_core.mcp.memory_server import MemoryServer  # noqa: E402
from se_core.memory import fingerprint, ledger  # noqa: E402
from se_core.memory.engine import MemoryEngine  # noqa: E402

REPO_ROOT = Path(support.REPO_ROOT)


class Phase1MemoryP31Tests(unittest.TestCase):
    def test_fingerprint_ignores_internal_applied_operations_metadata(self):
        base_record = {
            "project_id": "PRJ-TEST-001",
            "type": "decision",
            "content": {"summary": "choose sqlite"},
            "scope": "project",
            "tags": ["arch"],
            "related_memories": [],
            "metadata": {"owner": "architect"},
            "state": "active",
            "confidence": 1.0,
            "gc_protected": False,
            "revision_count": 0,
            "duplicate_count": 0,
        }
        fp_before = ledger.record_fingerprint(base_record)

        persisted_record = dict(base_record)
        persisted_record["metadata"] = {
            "owner": "architect",
            "__applied_operations": {"op-123": fp_before},
        }
        fp_after = ledger.record_fingerprint(persisted_record)
        self.assertEqual(fp_before, fp_after)

    def test_mcp_memory_server_works_on_external_project_dir_outside_projects(self):
        with tempfile.TemporaryDirectory() as tmp:
            ext_project = support.make_project(Path(tmp) / "external_workspace")
            server = MemoryServer()

            saved = server.call_tool(
                "memory_save",
                {
                    "project": str(ext_project),
                    "type": "decision",
                    "content": {"summary": "external workspace memory"},
                    "tags": "phase1,external",
                    "topic_key": "ext:decision:1",
                },
            )
            self.assertNotIn("error", saved, saved)
            mem_id = saved["memory_id"]

            fetched = server.call_tool(
                "memory_get",
                {"project": str(ext_project), "memory_id": mem_id},
            )
            self.assertEqual(fetched.get("memory_id"), mem_id)
            self.assertEqual(fetched["content"]["summary"], "external workspace memory")

            listed = server.call_tool("memory_list", {"project": str(ext_project)})
            self.assertEqual(listed["total"], 1)

            searched = server.call_tool(
                "memory_search",
                {"project": str(ext_project), "query": "external workspace"},
            )
            self.assertGreaterEqual(searched["total"], 1)

    def test_gc_supports_external_project_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            ext_project = support.make_project(Path(tmp) / "ext_gc")
            engine = MemoryEngine(root=REPO_ROOT)
            added = engine.add(
                project_id="PRJ-TEST-001",
                type="decision",
                content={"summary": "obsolete"},
                author="tester",
                tags=["obsolete"],
                state="deprecated",
                project_dir=ext_project,
            )
            # Mark expires_at in the past so GC considers it expired
            import json as _json
            rec_path = ext_project / "memories" / f"{added['memory_id']}.json"
            rec_data = _json.loads(rec_path.read_text(encoding="utf-8"))
            rec_data["expires_at"] = "2020-01-01T00:00:00Z"
            rec_path.write_text(_json.dumps(rec_data, indent=2), encoding="utf-8")

            res = engine.gc(
                project_id="PRJ-TEST-001",
                tag_filter=["obsolete"],
                state_filter=["deprecated"],
                dry_run=True,
                project_dir=ext_project,
            )
            self.assertEqual(res["scanned_count"], 1)
            self.assertIn(added["memory_id"], res["deleted_ids"])


if __name__ == "__main__":
    unittest.main()
