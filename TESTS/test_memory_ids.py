"""Hermetic tests for P3.1 Phase 2B safe ``memory_id`` reservation.

Covered contract:

  - ``MEM-####`` parsing/formatting and the ``MEM-9999`` ceiling;
  - the next id is ``max(record ids, ledger reserved/completed ids) + 1``;
  - ids reserved by failed operations are never reused;
  - ``reserve_memory_id`` requires an already-acquired ``FileLock`` for the same
    store (no implicit locking, no writes);
  - the session API reserves + persists under one lock;
  - real multi-process reservation produces unique, contiguous ids;
  - a multi-process stress run neither deadlocks nor duplicates ids.

Hermetic: temp directories only; no real store, no engine/CLI/MCP.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

import jsonschema

_REPO_ROOT = Path(__file__).resolve().parent.parent
_SCRIPTS = _REPO_ROOT / "SCRIPTS"
sys.path.insert(0, str(_SCRIPTS))

from se_core.memory import ids, ledger  # noqa: E402
from se_core.memory.canonical import canonical_dumps  # noqa: E402
from se_core.memory.ledger import (  # noqa: E402
    OPERATION_SCHEMA,
    build_audit_event,
    build_completed_event,
    build_pending_event,
    ledger_path,
    read_events,
    record_content_hash,
    record_fingerprint,
)
from se_core.memory.locking import FileLock  # noqa: E402
from se_core.memory.session import (  # noqa: E402
    SessionNotLockedError,
    store_session,
)

TS = "2024-01-01T00:00:00Z"
TS_LATER = "2024-01-01T00:05:00Z"
_PREFERRED_TMP = Path(os.environ.get("TEMP", tempfile.gettempdir())) / "opencode"
_CHILD_TIMEOUT = 60.0


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def _template(project="PRJ-TEST"):
    return {
        "schema_version": "1",
        "memory_id": "MEM-0001",
        "project_id": project,
        "type": "decision",
        "content": {"text": "payload"},
        "created_at": TS,
        "author": "alice",
    }


def _pending(memory_id, *, operation_id="op-1", project="PRJ-TEST", timestamp=TS):
    template = _template(project)
    return build_pending_event(
        project_id=project,
        operation_id=operation_id,
        memory_type="decision",
        memory_id_reserved=memory_id,
        content_hash=record_content_hash(template),
        fingerprint=record_fingerprint(template),
        timestamp=timestamp,
    )


def _write_raw(store, payload):
    path = ledger_path(store)
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(payload, str):
        payload = payload.encode("utf-8")
    path.write_bytes(payload)


def _lines_of(*events):
    return b"".join(canonical_dumps(e).encode("utf-8") + b"\n" for e in events)


def _reserve_child_code(root, project, idx, cycles=0) -> str:
    template = (
        "import sys, os, time\n"
        "sys.path.insert(0, __SCRIPTS__)\n"
        "from se_core.memory.locking import FileLock\n"
        "from se_core.memory import ids, ledger\n"
        "root = __ROOT__\n"
        "project = __PROJECT__\n"
        "idx = __IDX__\n"
        "cycles = __CYCLES__\n"
        "template = {'schema_version': '1', 'memory_id': 'MEM-0001',\n"
        "            'project_id': project, 'type': 'decision',\n"
        "            'content': {'text': 'payload'},\n"
        "            'created_at': '2024-01-01T00:00:00Z', 'author': 'alice'}\n"
        "ch = ledger.record_content_hash(template)\n"
        "fp = ledger.record_fingerprint(template)\n"
        "for _ in range(cycles):\n"
        "    with FileLock(root, timeout=30):\n"
        "        pass\n"
        "lock = FileLock(root, timeout=30)\n"
        "lock.acquire()\n"
        "try:\n"
        "    nid = ids.next_memory_id(root)\n"
        "    ev = ledger.build_pending_event(\n"
        "        project_id=project,\n"
        "        operation_id='op-%s-%s' % (os.getpid(), idx),\n"
        "        memory_type='decision', memory_id_reserved=nid,\n"
        "        content_hash=ch, fingerprint=fp,\n"
        "        timestamp='2024-01-01T00:00:00Z')\n"
        "    ledger.append_event(root, ev)\n"
        "    print(nid)\n"
        "finally:\n"
        "    lock.release()\n"
    )
    return (
        template.replace("__SCRIPTS__", repr(str(_SCRIPTS)))
        .replace("__ROOT__", repr(str(root)))
        .replace("__PROJECT__", repr(project))
        .replace("__IDX__", repr(idx))
        .replace("__CYCLES__", repr(cycles))
    )


class IdTestCase(unittest.TestCase):
    def setUp(self):
        _PREFERRED_TMP.mkdir(parents=True, exist_ok=True)
        self._tmp = tempfile.TemporaryDirectory(dir=str(_PREFERRED_TMP))
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)


# --------------------------------------------------------------------------- #
# Parse / format / ceiling
# --------------------------------------------------------------------------- #
class FormatTests(unittest.TestCase):
    def test_parse_valid(self):
        self.assertEqual(ids.parse_memory_id("MEM-0001"), 1)
        self.assertEqual(ids.parse_memory_id("MEM-9999"), 9999)
        self.assertEqual(ids.parse_memory_id("MEM-0000"), 0)

    def test_parse_invalid(self):
        for bad in ("MEM-1", "mem-0001", "MEM-10000", "MEM-abc", 1, None, "MEM-0001x"):
            with self.assertRaises(ids.MemoryIdError):
                ids.parse_memory_id(bad)

    def test_parse_rejects_non_ascii_digits(self):
        # \d in Python's re would accept Unicode decimal digits; the contract is
        # ASCII-only MEM-####.
        for bad in (
            "MEM-\uff11\uff12\uff13\uff14",  # fullwidth 1234
            "MEM-\u0660\u0660\u0660\u0661",  # Arabic-Indic 0001
            "MEM-\u0966\u0967\u0968\u0969",  # Devanagari 0123
            "MEM-\uff10\uff10\uff10\uff11",  # fullwidth 0001
        ):
            with self.assertRaises(ids.MemoryIdError):
                ids.parse_memory_id(bad)

    def test_format_valid(self):
        self.assertEqual(ids.format_memory_id(1), "MEM-0001")
        self.assertEqual(ids.format_memory_id(9999), "MEM-9999")
        for number in (1, 42, 9999):
            formatted = ids.format_memory_id(number)
            self.assertTrue(formatted.isascii())
            self.assertEqual(ids.parse_memory_id(formatted), number)

    def test_format_invalid(self):
        for bad in (0, 10000, -1, True, "1"):
            with self.assertRaises(ids.MemoryIdError):
                ids.format_memory_id(bad)

    def test_schema_and_code_agree_on_memory_id_pattern(self):
        # The persisted contract and the helper must accept exactly the same
        # strings: ASCII digits only, four of them, bounded by MEM-9999.
        schema = json.loads(
            (_REPO_ROOT / "SCHEMAS" / "memory" / "operation.v1.schema.json").read_text(
                encoding="utf-8"
            )
        )
        id_schema = schema["properties"]["memory_id_reserved"]
        candidates = (
            "MEM-0000",
            "MEM-0001",
            "MEM-1234",
            "MEM-9999",
            "MEM-10000",
            "MEM-1",
            "mem-0001",
            "MEM-0001x",
            "MEM-abc",
            "MEM-00a1",
            "MEM- 001",
            "MEM-\uff11\uff12\uff13\uff14",
            "MEM-\u0660\u0660\u0660\u0661",
            "MEM-\u0966\u0967\u0968\u0969",
            1,
            None,
        )
        for value in candidates:
            try:
                ids.parse_memory_id(value)
                code_accepts = True
            except ids.MemoryIdError:
                code_accepts = False
            try:
                jsonschema.validate(value, id_schema)
                schema_accepts = True
            except jsonschema.ValidationError:
                schema_accepts = False
            self.assertEqual(
                code_accepts,
                schema_accepts,
                "code/schema disagree for %r" % (value,),
            )


# --------------------------------------------------------------------------- #
# Max / next id
# --------------------------------------------------------------------------- #
class ReservationTests(IdTestCase):
    def test_empty_store_starts_at_one(self):
        self.assertEqual(ids.next_memory_id(self.root), "MEM-0001")

    def test_existing_record_ids_advance(self):
        self.assertEqual(
            ids.next_memory_id(self.root, existing_ids=["MEM-0005"]), "MEM-0006"
        )

    def test_invalid_existing_id_rejected(self):
        with self.assertRaises(ids.MemoryIdError):
            ids.next_memory_id(self.root, existing_ids=["bad"])

    def test_pending_reservation_counted(self):
        _write_raw(self.root, _lines_of(_pending("MEM-0003")))
        self.assertEqual(ids.next_memory_id(self.root), "MEM-0004")

    def test_completed_counted(self):
        pending = _pending("MEM-0002")
        completed = build_completed_event(pending, timestamp=TS_LATER)
        _write_raw(self.root, _lines_of(pending, completed))
        self.assertEqual(ids.next_memory_id(self.root), "MEM-0003")

    def test_failed_reservation_not_reused(self):
        pending = _pending("MEM-0007")
        failed = build_audit_event(
            event="operation_failed",
            project_id="PRJ-TEST",
            operation_id="op-1",
            motivo="aborted",
            memory_id_reserved="MEM-0007",
            timestamp=TS_LATER,
        )
        _write_raw(self.root, _lines_of(pending, failed))
        self.assertEqual(ids.next_memory_id(self.root), "MEM-0008")

    def test_ceiling_exhausted(self):
        _write_raw(self.root, _lines_of(_pending("MEM-9999")))
        with self.assertRaises(ids.MemoryIdExhaustedError):
            ids.next_memory_id(self.root)

    def test_max_used_combines_ledger_and_records(self):
        _write_raw(self.root, _lines_of(_pending("MEM-0004")))
        self.assertEqual(
            ids.max_used_memory_id(self.root, existing_ids=["MEM-0009"]), 9
        )


# --------------------------------------------------------------------------- #
# Corrupt / truncated ledger (fail-closed reservation)
# --------------------------------------------------------------------------- #
class CorruptLedgerTests(IdTestCase):
    def _assert_bytes_unchanged(self, before):
        self.assertEqual(ledger_path(self.root).read_bytes(), before)

    def test_corrupt_ledger_aborts_next_memory_id(self):
        _write_raw(self.root, b"not-json\n")
        before = ledger_path(self.root).read_bytes()
        with self.assertRaises(ledger.LedgerCorruptionError) as ctx:
            ids.next_memory_id(self.root)
        self.assertTrue(str(ctx.exception))
        self._assert_bytes_unchanged(before)

    def test_corrupt_ledger_aborts_reserve_under_lock(self):
        _write_raw(self.root, b"not-json\n")
        before = ledger_path(self.root).read_bytes()
        with FileLock(self.root, timeout=5) as lock:
            with self.assertRaises(ledger.LedgerCorruptionError):
                ids.reserve_memory_id(self.root, lock=lock)
        self._assert_bytes_unchanged(before)

    def test_truncated_ledger_aborts_next_memory_id(self):
        _write_raw(self.root, _lines_of(_pending("MEM-0001")) + b'{"schema": "operation.v1"')
        before = ledger_path(self.root).read_bytes()
        with self.assertRaises(ledger.LedgerCorruptionError) as ctx:
            ids.next_memory_id(self.root)
        self.assertTrue(str(ctx.exception))
        self._assert_bytes_unchanged(before)

    def test_truncated_ledger_aborts_reserve_under_lock(self):
        _write_raw(self.root, _lines_of(_pending("MEM-0001")) + b'{"schema": "operation.v1"')
        before = ledger_path(self.root).read_bytes()
        with FileLock(self.root, timeout=5) as lock:
            with self.assertRaises(ledger.LedgerCorruptionError):
                ids.reserve_memory_id(self.root, lock=lock)
        self._assert_bytes_unchanged(before)


# --------------------------------------------------------------------------- #
# Lock requirement (no implicit locking)
# --------------------------------------------------------------------------- #
class ReserveRequiresLockTests(IdTestCase):
    def test_not_a_filelock(self):
        with self.assertRaises(ids.LockReuseError):
            ids.reserve_memory_id(self.root, lock=object())

    def test_lock_not_acquired(self):
        with self.assertRaises(ids.LockReuseError):
            ids.reserve_memory_id(self.root, lock=FileLock(self.root, timeout=1))

    def test_foreign_lock(self):
        other = Path(tempfile.mkdtemp(dir=str(_PREFERRED_TMP)))
        self.addCleanup(lambda: __import__("shutil").rmtree(other, ignore_errors=True))
        with FileLock(other, timeout=5) as lock:
            with self.assertRaises(ids.LockReuseError):
                ids.reserve_memory_id(self.root, lock=lock)

    def test_acquired_same_store(self):
        with FileLock(self.root, timeout=5) as lock:
            self.assertEqual(
                ids.reserve_memory_id(self.root, lock=lock), "MEM-0001"
            )

    def test_reserve_does_not_write(self):
        with FileLock(self.root, timeout=5) as lock:
            ids.reserve_memory_id(self.root, lock=lock)
        self.assertFalse(ledger_path(self.root).exists())


# --------------------------------------------------------------------------- #
# Session API
# --------------------------------------------------------------------------- #
class SessionTests(IdTestCase):
    def test_outside_context_is_rejected(self):
        session = store_session(self.root)
        with self.assertRaises(SessionNotLockedError):
            session.append_event(_pending("MEM-0001"))
        with self.assertRaises(SessionNotLockedError):
            session.reserve_memory_id()

    def test_reserve_and_persist_under_one_lock(self):
        with store_session(self.root) as session:
            first = session.reserve_memory_id()
            session.append_event(_pending(first, operation_id="op-s1"))
        with store_session(self.root) as session:
            second = session.reserve_memory_id()
        self.assertEqual((first, second), ("MEM-0001", "MEM-0002"))

    def test_session_classify_recovery(self):
        with store_session(self.root) as session:
            report = session.classify_recovery(lambda p, m: None)
        self.assertEqual(report.ledger_state, "empty")


# --------------------------------------------------------------------------- #
# Real multi-process reservation
# --------------------------------------------------------------------------- #
class ProcessReservationTests(IdTestCase):
    def _spawn(self, n, cycles=0, timeout=_CHILD_TIMEOUT):
        procs = [
            subprocess.Popen(
                [
                    sys.executable,
                    "-B",
                    "-c",
                    _reserve_child_code(self.root, "PRJ-STRESS", idx, cycles),
                ],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            for idx in range(n)
        ]
        outputs = []
        try:
            for proc in procs:
                out, err = proc.communicate(timeout=timeout)
                outputs.append((proc.returncode, out.strip(), err.strip()))
        finally:
            for proc in procs:
                if proc.poll() is None:
                    proc.kill()
                    proc.wait()
        return outputs

    def _reserved_ids(self):
        events = read_events(self.root)
        result = []
        for event in events:
            if (
                event.get("schema") == OPERATION_SCHEMA
                and event.get("state") == "pending"
            ):
                result.append(event["memory_id_reserved"])
        return result

    def test_two_processes_reserve_unique_ids(self):
        outputs = self._spawn(4)
        for code, out, err in outputs:
            self.assertEqual(code, 0, err)
        printed = sorted(out for _code, out, _err in outputs)
        self.assertEqual(printed, ["MEM-0001", "MEM-0002", "MEM-0003", "MEM-0004"])
        reserved = self._reserved_ids()
        self.assertEqual(sorted(reserved), printed)
        self.assertEqual(len(set(reserved)), 4)

    def test_stress_many_processes_no_deadlock(self):
        start = time.monotonic()
        outputs = self._spawn(6, cycles=2)
        elapsed = time.monotonic() - start
        for code, _out, err in outputs:
            self.assertEqual(code, 0, err)
        reserved = self._reserved_ids()
        self.assertEqual(len(reserved), 6)
        self.assertEqual(len(set(reserved)), 6)
        self.assertLess(elapsed, 60.0)


if __name__ == "__main__":
    unittest.main()
