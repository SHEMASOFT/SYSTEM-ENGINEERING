"""Hermetic tests for the P3.1 Phase 2A.1 ledger hardening.

Covered contract (audit findings F-01 through F-09):

  - C1: ``operation_failed`` is never accepted while a record exists, and
    recovery consults the record provider for failed operations;
  - C2: ``operation_failed`` is terminal (no later completed, no duplicates);
  - C3: directory fsync is attempted on POSIX and documented/quiet on Windows;
  - C4: partial writes, short writes and flush/fsync failures are reported with
    ``complete``/``durability``/``offset`` and never faked as success;
  - C5: an audit ``memory_id`` must match the operation it describes;
  - C6: recovered records are validated against ``record.schema.json``.

Hermetic by construction: every test uses a temporary directory. No engine, CLI,
MCP server, real memory store or network is used. Failure paths are simulated by
patching only ``ledger.open`` (module-local) and ``ledger.os`` inside a narrow
``with`` block; the real builtins are always restored before assertions read the
ledger.
"""

from __future__ import annotations

import builtins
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
    LEDGER_CORRUPT,
    STATUS_COMPLETED_INVALID_RECORD,
    STATUS_FAILED,
    STATUS_FAILED_DIFFERENT_RECORD,
    STATUS_FAILED_INVALID_RECORD,
    STATUS_FAILED_MATCHING_RECORD,
    STATUS_PENDING_INVALID_RECORD,
    STATUS_PENDING_MATCHING_RECORD,
    LedgerConflictError,
    LedgerCorruptionError,
    LedgerValidationError,
    LedgerWriteError,
    _fsync_directory,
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
_REAL_OPEN = builtins.open


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def make_record(**overrides):
    """A valid ``record.schema.json`` shaped record."""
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


class _ControlledFile:
    """A real file wrapper that can inject write/flush failures deterministically.

    ``mode``:
      * ``ok``          - write everything to the real buffer;
      * ``write_error`` - write ``partial`` bytes, flush them, then raise OSError;
      * ``short_write`` - write ``partial`` bytes, flush them, return ``partial``.
    ``flush_error`` flushes the real buffer first (so the bytes are durable) and
    only then raises, which is exactly the "complete write, unknown durability"
    case. It never rewrites or truncates.
    """

    def __init__(self, real, *, mode="ok", partial=None, flush_error=False):
        self._real = real
        self._mode = mode
        self._partial = partial
        self._flush_error = flush_error

    def write(self, data):
        if self._mode == "write_error":
            n = self._partial if self._partial is not None else 0
            if n:
                self._real.write(data[:n])
                self._real.flush()
            raise OSError("simulated write error")
        if self._mode == "short_write":
            n = self._partial if self._partial is not None else 0
            self._real.write(data[:n])
            self._real.flush()
            return n
        self._real.write(data)
        return len(data)

    def flush(self):
        self._real.flush()
        if self._flush_error:
            raise OSError("simulated flush error")

    def fileno(self):
        return self._real.fileno()

    def close(self):
        self._real.close()


def _install_open(testcase, controller):
    target = str(ledger_path(testcase.root))

    def fake_open(file, mode="r", *args, **kwargs):
        if str(file) == target and "a" in mode and "b" in mode:
            return controller(_REAL_OPEN(file, mode, *args, **kwargs))
        return _REAL_OPEN(file, mode, *args, **kwargs)

    return mock.patch.object(ledger, "open", new=fake_open, create=True)


class HardeningTestCase(unittest.TestCase):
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

    def failed_event(self, **overrides):
        kwargs = {
            "event": "operation_failed",
            "project_id": "PRJ-TEST",
            "operation_id": "op-1",
            "motivo": "aborted",
            "timestamp": TS_LATER,
        }
        kwargs.update(overrides)
        return build_audit_event(**kwargs)


# --------------------------------------------------------------------------- #
# C1 - operation_failed must consult the real record
# --------------------------------------------------------------------------- #
class OperationFailedRecordTests(HardeningTestCase):
    def test_append_rejected_when_matching_record_exists(self):
        record = make_record()
        append_event(self.root, make_pending(record))
        with self.assertRaises(LedgerConflictError):
            append_event(
                self.root,
                self.failed_event(memory_id_reserved="MEM-0001"),
                record_provider=self.provider({("PRJ-TEST", "MEM-0001"): record}),
            )
        # Only the pending line was written; the failure was not recorded.
        self.assertEqual(len(read_events(self.root)), 1)

    def test_append_rejected_when_different_record_exists(self):
        pending = make_pending()
        append_event(self.root, pending)
        other = make_record(content={"text": "different"})
        with self.assertRaises(LedgerConflictError):
            append_event(
                self.root,
                self.failed_event(memory_id_reserved="MEM-0001"),
                record_provider=self.provider({("PRJ-TEST", "MEM-0001"): other}),
            )
        self.assertEqual(len(read_events(self.root)), 1)

    def test_append_requires_record_provider(self):
        append_event(self.root, make_pending())
        with self.assertRaises(LedgerValidationError):
            append_event(self.root, self.failed_event())
        self.assertEqual(len(read_events(self.root)), 1)

    def test_recovery_matching_record_is_ambiguous_conflict(self):
        record = make_record()
        write_raw(
            self.root,
            lines_of(make_pending(record), self.failed_event(memory_id_reserved="MEM-0001")),
        )
        report = classify_recovery(
            self.root, self.provider({("PRJ-TEST", "MEM-0001"): record})
        )
        self.assertEqual(report.operations[0].status, STATUS_FAILED_MATCHING_RECORD)
        self.assertTrue(report.operations[0].record_present)
        self.assertFalse(report.operations[0].recoverable)
        self.assertTrue(report.fail_closed)

    def test_recovery_different_record_is_conflict(self):
        record = make_record()
        other = make_record(content={"text": "different"})
        write_raw(
            self.root,
            lines_of(make_pending(record), self.failed_event(memory_id_reserved="MEM-0001")),
        )
        report = classify_recovery(
            self.root, self.provider({("PRJ-TEST", "MEM-0001"): other})
        )
        self.assertEqual(report.operations[0].status, STATUS_FAILED_DIFFERENT_RECORD)
        self.assertTrue(report.fail_closed)

    def test_recovery_absent_record_is_clean_failure(self):
        append_event(
            self.root,
            make_pending(),
        )
        append_event(
            self.root,
            self.failed_event(memory_id_reserved="MEM-0001"),
            record_provider=self.provider(),
        )
        report = classify_recovery(self.root, self.provider())
        self.assertEqual(report.operations[0].status, STATUS_FAILED)
        self.assertFalse(report.operations[0].record_present)
        self.assertFalse(report.operations[0].recoverable)
        self.assertFalse(report.fail_closed)


# --------------------------------------------------------------------------- #
# C2 - terminal state machine
# --------------------------------------------------------------------------- #
class TerminalStateTests(HardeningTestCase):
    def _failed_ledger(self):
        append_event(self.root, make_pending())
        append_event(
            self.root,
            self.failed_event(memory_id_reserved="MEM-0001"),
            record_provider=self.provider(),
        )

    def test_completed_after_failed_rejected_at_append(self):
        self._failed_ledger()
        completed = build_completed_event(make_pending(), timestamp=TS_LATER)
        with self.assertRaises(LedgerConflictError):
            append_event(self.root, completed)
        self.assertEqual(len(read_events(self.root)), 2)

    def test_completed_after_failed_is_corrupt(self):
        write_raw(
            self.root,
            lines_of(
                make_pending(),
                self.failed_event(memory_id_reserved="MEM-0001"),
                build_completed_event(make_pending(), timestamp=TS_LATER),
            ),
        )
        with self.assertRaises(LedgerCorruptionError):
            verify_ledger(self.root)
        report = classify_recovery(self.root, self.provider())
        self.assertEqual(report.ledger_state, LEDGER_CORRUPT)
        self.assertTrue(report.fail_closed)

    def test_duplicate_terminal_failure_rejected_at_append(self):
        self._failed_ledger()
        with self.assertRaises(LedgerConflictError):
            append_event(
                self.root,
                self.failed_event(memory_id_reserved="MEM-0001"),
                record_provider=self.provider(),
            )
        self.assertEqual(len(read_events(self.root)), 2)

    def test_duplicate_terminal_failure_is_corrupt(self):
        write_raw(
            self.root,
            lines_of(
                make_pending(),
                self.failed_event(memory_id_reserved="MEM-0001"),
                self.failed_event(memory_id_reserved="MEM-0001"),
            ),
        )
        with self.assertRaises(LedgerCorruptionError):
            verify_ledger(self.root)

    def test_audit_after_terminal_failure_rejected(self):
        self._failed_ledger()
        audit = build_audit_event(
            event="record_mismatch",
            project_id="PRJ-TEST",
            operation_id="op-1",
            motivo="late",
            mismatch_field="content_hash",
            timestamp=TS_LATER,
        )
        with self.assertRaises(LedgerConflictError):
            append_event(self.root, audit)


# --------------------------------------------------------------------------- #
# C5 - audit memory_id must match its operation
# --------------------------------------------------------------------------- #
class AuditIdentifierTests(HardeningTestCase):
    def test_inconsistent_memory_id_rejected_at_append(self):
        append_event(self.root, make_pending())
        audit = build_audit_event(
            event="record_mismatch",
            project_id="PRJ-TEST",
            operation_id="op-1",
            motivo="mislabeled",
            mismatch_field="content_hash",
            memory_id="MEM-9999",
            timestamp=TS_LATER,
        )
        with self.assertRaises(LedgerConflictError):
            append_event(self.root, audit)

    def test_inconsistent_memory_id_is_corrupt(self):
        audit = build_audit_event(
            event="record_mismatch",
            project_id="PRJ-TEST",
            operation_id="op-1",
            motivo="mislabeled",
            mismatch_field="content_hash",
            memory_id="MEM-9999",
            timestamp=TS_LATER,
        )
        write_raw(self.root, lines_of(make_pending(), audit))
        with self.assertRaises(LedgerCorruptionError):
            verify_ledger(self.root)


# --------------------------------------------------------------------------- #
# C6 - recovered records are validated against record.schema.json
# --------------------------------------------------------------------------- #
class RecordSchemaValidationTests(HardeningTestCase):
    def test_pending_invalid_record(self):
        good = make_record()
        append_event(self.root, make_pending(good))
        broken = dict(good)
        del broken["author"]
        report = classify_recovery(
            self.root, self.provider({("PRJ-TEST", "MEM-0001"): broken})
        )
        self.assertEqual(report.operations[0].status, STATUS_PENDING_INVALID_RECORD)
        self.assertTrue(report.fail_closed)

    def test_completed_invalid_record(self):
        good = make_record()
        pending = make_pending(good)
        append_event(self.root, pending)
        append_event(self.root, build_completed_event(pending, timestamp=TS_LATER))
        broken = dict(good)
        broken["schema_version"] = "2"
        report = classify_recovery(
            self.root, self.provider({("PRJ-TEST", "MEM-0001"): broken})
        )
        self.assertEqual(report.operations[0].status, STATUS_COMPLETED_INVALID_RECORD)
        self.assertTrue(report.fail_closed)

    def test_failed_invalid_record(self):
        good = make_record()
        broken = dict(good)
        broken["type"] = "not-a-type"
        write_raw(
            self.root,
            lines_of(
                make_pending(good),
                self.failed_event(memory_id_reserved="MEM-0001"),
            ),
        )
        report = classify_recovery(
            self.root, self.provider({("PRJ-TEST", "MEM-0001"): broken})
        )
        self.assertEqual(report.operations[0].status, STATUS_FAILED_INVALID_RECORD)
        self.assertTrue(report.fail_closed)

    def test_valid_record_still_matches(self):
        good = make_record()
        append_event(self.root, make_pending(good))
        report = classify_recovery(
            self.root, self.provider({("PRJ-TEST", "MEM-0001"): good})
        )
        self.assertEqual(report.operations[0].status, STATUS_PENDING_MATCHING_RECORD)
        self.assertTrue(report.operations[0].recoverable)


# --------------------------------------------------------------------------- #
# C3 - directory durability (POSIX + Windows documented behaviour)
# --------------------------------------------------------------------------- #
class DirectorySyncTests(HardeningTestCase):
    def test_fsync_directory_posix_opens_and_fsyncs(self):
        dir_fd = 4242
        with mock.patch.object(ledger.os, "name", "posix"), mock.patch.object(
            ledger.os, "open", return_value=dir_fd
        ) as m_open, mock.patch.object(ledger.os, "fsync") as m_fsync, mock.patch.object(
            ledger.os, "close"
        ) as m_close:
            _fsync_directory(self.root)
        m_open.assert_called_once()
        m_fsync.assert_called_once_with(dir_fd)
        m_close.assert_called_once_with(dir_fd)

    def test_fsync_directory_posix_failure_raises(self):
        with mock.patch.object(ledger.os, "name", "posix"), mock.patch.object(
            ledger.os, "open", return_value=7
        ), mock.patch.object(
            ledger.os, "fsync", side_effect=OSError("no dir sync")
        ), mock.patch.object(ledger.os, "close"):
            with self.assertRaises(LedgerWriteError) as ctx:
                _fsync_directory(self.root)
        self.assertEqual(ctx.exception.phase, "fsync_dir")
        self.assertTrue(ctx.exception.complete)
        self.assertEqual(ctx.exception.durability, "unknown")

    def test_fsync_directory_windows_is_noop(self):
        with mock.patch.object(ledger.os, "name", "nt"), mock.patch.object(
            ledger.os, "open"
        ) as m_open:
            _fsync_directory(self.root)
        m_open.assert_not_called()

    def test_append_line_syncs_parent_and_ledger_directory(self):
        with mock.patch.object(ledger, "_fsync_directory") as m_sync:
            append_event(self.root, make_pending())
        synced = [call.args[0] for call in m_sync.call_args_list]
        self.assertEqual(synced, [self.root, self.root / ".memory"])


# --------------------------------------------------------------------------- #
# C4 - write / flush / fsync failure semantics and post-failure state
# --------------------------------------------------------------------------- #
class WriteFailureTests(HardeningTestCase):
    def test_write_error_leaves_partial_truncated_tail(self):
        pending = make_pending()
        payload = canonical_dumps(pending).encode("utf-8") + b"\n"
        controller = lambda real: _ControlledFile(  # noqa: E731
            real, mode="write_error", partial=len(payload) // 2
        )
        with _install_open(self, controller):
            with self.assertRaises(LedgerWriteError) as ctx:
                append_event(self.root, pending)
        err = ctx.exception
        self.assertEqual(err.phase, "write")
        self.assertFalse(err.complete)
        self.assertEqual(err.durability, "none")
        self.assertEqual(err.offset, 0)
        # Post-failure state: a partial, non-LF-terminated tail.
        data = ledger_path(self.root).read_bytes()
        self.assertTrue(0 < len(data) < len(payload))
        self.assertFalse(data.endswith(b"\n"))
        with self.assertRaises(LedgerCorruptionError):
            read_events(self.root)
        report = classify_recovery(self.root, self.provider())
        self.assertTrue(report.fail_closed)

    def test_short_write_without_exception_is_detected(self):
        pending = make_pending()
        payload = canonical_dumps(pending).encode("utf-8") + b"\n"
        controller = lambda real: _ControlledFile(  # noqa: E731
            real, mode="short_write", partial=len(payload) - 1
        )
        with _install_open(self, controller):
            with self.assertRaises(LedgerWriteError) as ctx:
                append_event(self.root, pending)
        err = ctx.exception
        self.assertEqual(err.phase, "write")
        self.assertFalse(err.complete)
        self.assertEqual(err.durability, "none")
        data = ledger_path(self.root).read_bytes()
        self.assertFalse(data.endswith(b"\n"))
        with self.assertRaises(LedgerCorruptionError):
            read_events(self.root)

    def test_flush_failure_is_complete_but_not_durable(self):
        pending = make_pending()
        controller = lambda real: _ControlledFile(  # noqa: E731
            real, mode="ok", flush_error=True
        )
        with _install_open(self, controller):
            with self.assertRaises(LedgerWriteError) as ctx:
                append_event(self.root, pending)
        err = ctx.exception
        self.assertEqual(err.phase, "flush")
        self.assertTrue(err.complete)
        self.assertEqual(err.durability, "unknown")
        # The full line reached the file; a retry must be refused as a duplicate.
        self.assertEqual(read_events(self.root), [pending])
        with self.assertRaises(LedgerConflictError):
            append_event(self.root, pending)

    def test_fsync_failure_is_complete_but_not_durable(self):
        pending = make_pending()
        with mock.patch.object(ledger, "_fsync_directory"), mock.patch.object(
            ledger.os, "fsync", side_effect=OSError("disk gone")
        ):
            with self.assertRaises(LedgerWriteError) as ctx:
                append_event(self.root, pending)
        err = ctx.exception
        self.assertEqual(err.phase, "fsync")
        self.assertTrue(err.complete)
        self.assertEqual(err.durability, "unknown")
        # Full, readable line remains: the outcome is ambiguous, never lost.
        self.assertEqual(read_events(self.root), [pending])
        with self.assertRaises(LedgerConflictError):
            append_event(self.root, pending)

    def test_append_rejected_when_truncated_tail_exists(self):
        pending = make_pending()
        payload = canonical_dumps(pending).encode("utf-8") + b"\n"
        write_raw(self.root, payload[:-3])  # drop the LF and two bytes
        before = ledger_path(self.root).read_bytes()
        with self.assertRaises(LedgerCorruptionError):
            append_event(self.root, make_pending(operation_id="op-2"))
        self.assertEqual(ledger_path(self.root).read_bytes(), before)

    def test_mkdir_failure_is_reported(self):
        pending = make_pending()
        with mock.patch.object(
            type(ledger_path(self.root).parent), "mkdir", side_effect=OSError("denied")
        ):
            with self.assertRaises(LedgerWriteError) as ctx:
                append_event(self.root, pending)
        self.assertEqual(ctx.exception.phase, "mkdir")
        self.assertFalse(ctx.exception.complete)
        self.assertEqual(ctx.exception.durability, "none")


if __name__ == "__main__":
    unittest.main()
