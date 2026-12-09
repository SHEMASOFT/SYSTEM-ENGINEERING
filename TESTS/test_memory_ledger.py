"""Hermetic tests for the P3.1 Phase 2A operation ledger.

Covered contract:

  - append-only canonical JSONL, LF-terminated, validated before any write;
  - strict reading (duplicate keys, NaN/Infinity, non-canonical bytes, truncated
    tail, corrupt intermediate line);
  - cross-event coherence (pending -> completed, unique operation, unique
    reserved memory id, project membership, impossible sequences);
  - recovery classification (record present/missing/modified, failure, corrupt);
  - failure honesty (fsync/write errors are raised, never faked);
  - store isolation (no global store, no external directory modified).

Hermetic by construction: every test uses a temporary directory. No engine, CLI,
MCP server, real memory store or network is used.
"""

from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_REPO_ROOT / "SCRIPTS"))

from se_core.memory import ledger  # noqa: E402
from se_core.memory.canonical import canonical_dumps  # noqa: E402
from se_core.memory.ledger import (  # noqa: E402
    OPERATION_SCHEMA,
    LEDGER_CORRUPT,
    LEDGER_EMPTY,
    LEDGER_OK,
    STATUS_COMPLETED_MATCHING_RECORD,
    STATUS_COMPLETED_MISSING_RECORD,
    STATUS_COMPLETED_MODIFIED_RECORD,
    STATUS_FAILED,
    STATUS_PENDING_DIFFERENT_RECORD,
    STATUS_PENDING_MATCHING_RECORD,
    STATUS_PENDING_MISSING_RECORD,
    LedgerConflictError,
    LedgerCorruptionError,
    LedgerValidationError,
    LedgerWriteError,
    append_event,
    build_audit_event,
    build_completed_event,
    build_pending_event,
    classify_recovery,
    ledger_path,
    read_events,
    record_content_hash,
    record_fingerprint,
    verify_ledger,
)

TS = "2024-01-01T00:00:00Z"
TS_LATER = "2024-01-01T00:05:00Z"
_PREFERRED_TMP = Path(os.environ.get("TEMP", tempfile.gettempdir())) / "opencode"


def make_record(**overrides):
    """A valid record-like mapping (record.schema.json shape)."""
    record = {
        "schema_version": "1",
        "memory_id": "MEM-0001",
        "project_id": "PRJ-TEST",
        "type": "decision",
        "content": {"text": "payload", "n": 1},
        "created_at": TS,
        "author": "alice",
        "source": "unit-test",
        "scope": "project",
        "state": "active",
        "confidence": 1.0,
        "tags": ["t1"],
        "related_memories": [],
        "metadata": {"k": "v"},
        "revision_count": 0,
        "duplicate_count": 0,
        "last_seen_at": None,
        "review_after": None,
        "ttl_days": None,
        "gc_protected": False,
    }
    record.update(overrides)
    return record


def make_pending(record=None, **overrides):
    """A coherent pending event whose fingerprint matches ``record``."""
    record = record if record is not None else make_record()
    kwargs = {
        "project_id": record["project_id"],
        "operation_id": "op-1",
        "memory_type": record["type"],
        "memory_id_reserved": record["memory_id"],
        "content_hash": record_content_hash(record),
        "fingerprint": record_fingerprint(record),
        "timestamp": TS,
    }
    kwargs.update(overrides)
    return build_pending_event(**kwargs)


def write_raw(store, payload):
    path = ledger_path(store)
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(payload, str):
        payload = payload.encode("utf-8")
    path.write_bytes(payload)
    return path


def lines_of(*events):
    return b"".join(canonical_dumps(e).encode("utf-8") + b"\n" for e in events)


class LedgerTestCase(unittest.TestCase):
    def setUp(self):
        _PREFERRED_TMP.mkdir(parents=True, exist_ok=True)
        self._tmp = tempfile.TemporaryDirectory(dir=str(_PREFERRED_TMP))
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)

    def provider(self, records=None):
        records = records or {}

        def provide(project_id, memory_id):
            return records.get((project_id, memory_id))

        return provide


class EmptyAndAppendTests(LedgerTestCase):
    def test_empty_ledger(self):
        self.assertEqual(read_events(self.root), [])
        view = verify_ledger(self.root)
        self.assertEqual(view.events, ())
        self.assertEqual(view.operations, ())
        report = classify_recovery(self.root, self.provider())
        self.assertEqual(report.ledger_state, LEDGER_EMPTY)
        self.assertEqual(report.operations, ())
        self.assertEqual(report.integrity, "proven")
        self.assertFalse(report.fail_closed)
        self.assertFalse(ledger_path(self.root).exists())

    def test_append_and_read_is_canonical_lf(self):
        pending = make_pending()
        append_event(self.root, pending)
        data = ledger_path(self.root).read_bytes()
        self.assertTrue(data.endswith(b"\n"))
        self.assertEqual(data.count(b"\n"), 1)
        self.assertEqual(data, canonical_dumps(pending).encode("utf-8") + b"\n")
        self.assertEqual(read_events(self.root), [pending])

    def test_multiple_operations(self):
        first = make_pending()
        second_record = make_record(memory_id="MEM-0002", project_id="PRJ-OTHER")
        second = make_pending(record=second_record, operation_id="op-2")
        append_event(self.root, first)
        append_event(self.root, second)
        self.assertEqual(len(read_events(self.root)), 2)
        self.assertEqual(
            verify_ledger(self.root).operations,
            (("PRJ-TEST", "op-1"), ("PRJ-OTHER", "op-2")),
        )

    def test_pending_then_completed(self):
        record = make_record()
        pending = make_pending(record)
        completed = build_completed_event(pending, timestamp=TS_LATER)
        append_event(self.root, pending)
        append_event(self.root, completed)
        self.assertEqual(
            [event["state"] for event in read_events(self.root)],
            ["pending", "completed"],
        )
        verify_ledger(self.root)
        report = classify_recovery(
            self.root, self.provider({("PRJ-TEST", "MEM-0001"): record})
        )
        self.assertEqual(
            report.operations[0].status, STATUS_COMPLETED_MATCHING_RECORD
        )

    def test_duplicate_operation_rejected(self):
        pending = make_pending()
        append_event(self.root, pending)
        with self.assertRaises(LedgerConflictError):
            append_event(self.root, pending)
        self.assertEqual(len(read_events(self.root)), 1)

        completed = build_completed_event(pending, timestamp=TS_LATER)
        append_event(self.root, completed)
        with self.assertRaises(LedgerConflictError):
            append_event(self.root, completed)
        self.assertEqual(len(read_events(self.root)), 2)

    def test_duplicate_reserved_memory_id_rejected(self):
        append_event(self.root, make_pending())
        second = make_pending(record=make_record(), operation_id="op-2")
        with self.assertRaises(LedgerConflictError):
            append_event(self.root, second)
        self.assertEqual(len(read_events(self.root)), 1)

    def test_project_id_verification(self):
        bad = make_pending(project_id="not-a-project")
        with self.assertRaises(LedgerValidationError):
            append_event(self.root, bad)
        self.assertFalse(ledger_path(self.root).exists())

        pending = make_pending()
        append_event(self.root, pending)
        stray = build_completed_event(pending, timestamp=TS_LATER)
        stray["project_id"] = "PRJ-OTHER"
        with self.assertRaises(LedgerConflictError):
            append_event(self.root, stray)

        audit = build_audit_event(
            event="record_mismatch",
            project_id="PRJ-OTHER",
            operation_id="op-1",
            motivo="why",
            mismatch_field="content_hash",
            timestamp=TS_LATER,
        )
        with self.assertRaises(LedgerConflictError):
            append_event(self.root, audit)

    def test_invalid_candidate_does_not_create_store(self):
        with self.assertRaises(LedgerValidationError):
            append_event(self.root, {"schema": OPERATION_SCHEMA})
        self.assertFalse((self.root / ".memory").exists())
        self.assertFalse(ledger_path(self.root).exists())


class ReadStrictnessTests(LedgerTestCase):
    def test_duplicate_json_keys_rejected(self):
        event = make_pending()
        canonical = canonical_dumps(event)
        duplicate = canonical[:-1] + ',"state":"pending"}'
        write_raw(self.root, (duplicate + "\n").encode("utf-8"))
        with self.assertRaises(LedgerCorruptionError) as ctx:
            read_events(self.root)
        self.assertEqual(ctx.exception.kind, "invalid_json")
        report = classify_recovery(self.root, self.provider())
        self.assertEqual(report.ledger_state, LEDGER_CORRUPT)
        self.assertTrue(report.fail_closed)

    def test_nan_and_infinity_rejected(self):
        for token in ("NaN", "Infinity", "-Infinity"):
            with self.subTest(token=token):
                write_raw(
                    self.root,
                    (
                        '{"schema":"%s","kind":"memory.operation","value":%s}\n'
                        % (OPERATION_SCHEMA, token)
                    ).encode("utf-8"),
                )
                with self.assertRaises(LedgerCorruptionError) as ctx:
                    read_events(self.root)
                self.assertEqual(ctx.exception.kind, "invalid_json")

    def test_non_canonical_line_rejected(self):
        write_raw(self.root, b'{"state": "pending"}\n')
        with self.assertRaises(LedgerCorruptionError) as ctx:
            read_events(self.root)
        self.assertEqual(ctx.exception.kind, "non_canonical")

    def test_blank_line_rejected(self):
        payload = canonical_dumps(make_pending()).encode("utf-8") + b"\n\n"
        write_raw(self.root, payload)
        with self.assertRaises(LedgerCorruptionError) as ctx:
            read_events(self.root)
        self.assertEqual(ctx.exception.kind, "blank_line")

    def test_truncated_tail_detected(self):
        pending = make_pending()
        payload = canonical_dumps(pending).encode("utf-8") + b"\n" + b'{"partial":'
        write_raw(self.root, payload)
        with self.assertRaises(LedgerCorruptionError) as ctx:
            read_events(self.root)
        self.assertEqual(ctx.exception.kind, "truncated_tail")

        report = classify_recovery(self.root, self.provider())
        self.assertEqual(report.ledger_state, LEDGER_CORRUPT)
        self.assertEqual(report.corruption["kind"], "truncated_tail")
        self.assertTrue(report.fail_closed)
        self.assertEqual(report.integrity, "unknown")
        self.assertEqual(report.events, 1)
        self.assertEqual(
            report.operations[0].status, STATUS_PENDING_MISSING_RECORD
        )

    def test_intermediate_corrupt_line_detected(self):
        pending = make_pending()
        good = canonical_dumps(pending).encode("utf-8")
        write_raw(self.root, good + b"\n" + b"not json\n" + good + b"\n")
        with self.assertRaises(LedgerCorruptionError) as ctx:
            read_events(self.root)
        self.assertEqual(ctx.exception.line, 2)
        report = classify_recovery(self.root, self.provider())
        self.assertEqual(report.ledger_state, LEDGER_CORRUPT)
        self.assertEqual(report.events, 1)

    def test_append_refuses_corrupt_or_truncated_ledger(self):
        pending = make_pending()
        payload = canonical_dumps(pending).encode("utf-8") + b"\n" + b'{"partial":'
        write_raw(self.root, payload)
        before = ledger_path(self.root).read_bytes()
        with self.assertRaises(LedgerCorruptionError):
            append_event(
                self.root, build_completed_event(pending, timestamp=TS_LATER)
            )
        self.assertEqual(ledger_path(self.root).read_bytes(), before)

    def test_fsync_failure_is_reported_not_faked(self):
        with mock.patch.object(
            ledger.os, "fsync", side_effect=OSError("disk gone")
        ):
            with self.assertRaises(LedgerWriteError):
                append_event(self.root, make_pending())

    def test_append_never_overwrites_prior_lines(self):
        pending = make_pending()
        append_event(self.root, pending)
        before = ledger_path(self.root).read_bytes()
        completed = build_completed_event(pending, timestamp=TS_LATER)
        append_event(self.root, completed)
        after = ledger_path(self.root).read_bytes()
        self.assertTrue(after.startswith(before))
        self.assertEqual(
            after, before + canonical_dumps(completed).encode("utf-8") + b"\n"
        )

    def test_no_external_store_modified(self):
        external = self.root / "external"
        external.mkdir()
        marker = external / "keep.txt"
        marker.write_bytes(b"untouched")
        stat_before = marker.stat().st_mtime_ns

        store = self.root / "store"
        append_event(store, make_pending())
        report = classify_recovery(store, self.provider())
        self.assertEqual(report.ledger_state, LEDGER_OK)

        self.assertEqual(marker.read_bytes(), b"untouched")
        self.assertEqual(marker.stat().st_mtime_ns, stat_before)
        created = sorted(
            path.relative_to(store).as_posix()
            for path in store.rglob("*")
            if path.is_file()
        )
        self.assertEqual(created, [".memory/operations.jsonl"])


class RecoveryClassificationTests(LedgerTestCase):
    def test_pending_missing_record(self):
        append_event(self.root, make_pending())
        report = classify_recovery(self.root, self.provider())
        operation = report.operations[0]
        self.assertEqual(operation.status, STATUS_PENDING_MISSING_RECORD)
        self.assertEqual(operation.memory_id, "MEM-0001")
        self.assertFalse(operation.record_present)
        self.assertTrue(operation.recoverable)
        self.assertEqual(report.ledger_state, LEDGER_OK)
        self.assertFalse(report.fail_closed)

    def test_pending_matching_record(self):
        record = make_record()
        append_event(self.root, make_pending(record))
        report = classify_recovery(
            self.root, self.provider({("PRJ-TEST", "MEM-0001"): record})
        )
        self.assertEqual(
            report.operations[0].status, STATUS_PENDING_MATCHING_RECORD
        )
        self.assertTrue(report.operations[0].recoverable)
        self.assertFalse(report.fail_closed)

    def test_pending_different_record(self):
        record = make_record()
        append_event(self.root, make_pending(record))
        different = make_record(content={"text": "something else"})
        report = classify_recovery(
            self.root, self.provider({("PRJ-TEST", "MEM-0001"): different})
        )
        self.assertEqual(
            report.operations[0].status, STATUS_PENDING_DIFFERENT_RECORD
        )
        self.assertFalse(report.operations[0].recoverable)
        self.assertTrue(report.fail_closed)
        self.assertIn("content_hash", report.conflicts[-1])

    def test_completed_missing_record(self):
        pending = make_pending()
        append_event(self.root, pending)
        append_event(self.root, build_completed_event(pending, timestamp=TS_LATER))
        report = classify_recovery(self.root, self.provider())
        self.assertEqual(
            report.operations[0].status, STATUS_COMPLETED_MISSING_RECORD
        )
        self.assertFalse(report.operations[0].recoverable)
        self.assertTrue(report.fail_closed)

    def test_completed_matching_record(self):
        record = make_record()
        pending = make_pending(record)
        append_event(self.root, pending)
        append_event(self.root, build_completed_event(pending, timestamp=TS_LATER))
        report = classify_recovery(
            self.root, self.provider({("PRJ-TEST", "MEM-0001"): record})
        )
        self.assertEqual(
            report.operations[0].status, STATUS_COMPLETED_MATCHING_RECORD
        )
        self.assertTrue(report.operations[0].recoverable)
        self.assertFalse(report.fail_closed)

    def test_completed_modified_record(self):
        record = make_record()
        pending = make_pending(record)
        append_event(self.root, pending)
        append_event(self.root, build_completed_event(pending, timestamp=TS_LATER))
        tampered = make_record(content={"text": "tampered"})
        report = classify_recovery(
            self.root, self.provider({("PRJ-TEST", "MEM-0001"): tampered})
        )
        self.assertEqual(
            report.operations[0].status, STATUS_COMPLETED_MODIFIED_RECORD
        )
        self.assertFalse(report.operations[0].recoverable)
        self.assertTrue(report.fail_closed)

    def test_pending_terminal_failure(self):
        pending = make_pending()
        append_event(self.root, pending)
        audit = build_audit_event(
            event="operation_failed",
            project_id="PRJ-TEST",
            operation_id="op-1",
            motivo="crash before write",
            memory_id_reserved="MEM-0001",
            timestamp=TS_LATER,
        )
        append_event(self.root, audit, record_provider=self.provider())
        report = classify_recovery(self.root, self.provider())
        self.assertEqual(report.operations[0].status, STATUS_FAILED)
        self.assertFalse(report.operations[0].recoverable)

    def test_recovery_is_deterministic_and_idempotent(self):
        record = make_record()
        append_event(self.root, make_pending(record))
        provider = self.provider({("PRJ-TEST", "MEM-0001"): record})
        before = ledger_path(self.root).read_bytes()
        first = classify_recovery(self.root, provider)
        second = classify_recovery(self.root, provider)
        self.assertEqual(first, second)
        self.assertEqual(ledger_path(self.root).read_bytes(), before)
        self.assertEqual(
            first.operations[0].status, STATUS_PENDING_MATCHING_RECORD
        )


class LedgerCoherenceTests(LedgerTestCase):
    def _write_events(self, *events):
        write_raw(self.root, lines_of(*events))

    def test_completed_without_pending(self):
        pending = make_pending()
        completed = build_completed_event(pending, timestamp=TS_LATER)
        self._write_events(completed)
        self.assertEqual(len(read_events(self.root)), 1)
        with self.assertRaises(LedgerCorruptionError) as ctx:
            verify_ledger(self.root)
        self.assertEqual(ctx.exception.kind, "incoherent")
        report = classify_recovery(self.root, self.provider())
        self.assertEqual(report.ledger_state, LEDGER_CORRUPT)
        self.assertTrue(report.fail_closed)

    def test_duplicate_pending(self):
        pending = make_pending()
        self._write_events(pending, pending)
        with self.assertRaises(LedgerCorruptionError):
            verify_ledger(self.root)

    def test_duplicate_completed(self):
        pending = make_pending()
        completed = build_completed_event(pending, timestamp=TS_LATER)
        self._write_events(pending, completed, completed)
        with self.assertRaises(LedgerCorruptionError):
            verify_ledger(self.root)

    def test_pending_after_completed(self):
        pending = make_pending()
        completed = build_completed_event(pending, timestamp=TS_LATER)
        self._write_events(pending, completed, pending)
        with self.assertRaises(LedgerCorruptionError):
            verify_ledger(self.root)

    def test_completed_mismatch_content_hash(self):
        pending = make_pending()
        completed = build_completed_event(pending, timestamp=TS_LATER)
        completed["content_hash"] = "b" * 64
        self._write_events(pending, completed)
        with self.assertRaises(LedgerCorruptionError):
            verify_ledger(self.root)

    def test_completed_timestamp_precedes_pending(self):
        pending = make_pending()
        completed = build_completed_event(pending, timestamp="2023-12-31T23:59:59Z")
        self._write_events(pending, completed)
        with self.assertRaises(LedgerCorruptionError):
            verify_ledger(self.root)

    def test_reserved_memory_id_reuse(self):
        first = make_pending()
        second = make_pending(record=make_record(), operation_id="op-2")
        self._write_events(first, second)
        with self.assertRaises(LedgerCorruptionError):
            verify_ledger(self.root)

    def test_audit_before_operation(self):
        audit = build_audit_event(
            event="operation_failed",
            project_id="PRJ-TEST",
            operation_id="op-1",
            motivo="x",
            timestamp=TS,
        )
        self._write_events(audit)
        with self.assertRaises(LedgerCorruptionError):
            verify_ledger(self.root)

    def test_audit_before_operation_rejected_at_append(self):
        audit = build_audit_event(
            event="operation_failed",
            project_id="PRJ-TEST",
            operation_id="op-1",
            motivo="x",
            timestamp=TS,
        )
        with self.assertRaises(LedgerConflictError):
            append_event(self.root, audit)
        self.assertFalse(ledger_path(self.root).exists())


    def test_audit_builder_rejects_sensitive_payload_fields(self):
        with self.assertRaises(LedgerValidationError):
            build_audit_event(
                event="record_mismatch",
                project_id="PRJ-TEST",
                operation_id="op-1",
                motivo="why",
                mismatch_field="content_hash",
                content={"secret": "payload"},
                timestamp=TS,
            )


if __name__ == "__main__":
    unittest.main()
