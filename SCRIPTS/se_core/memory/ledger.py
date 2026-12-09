"""Durable JSONL operation ledger and recovery classification (P3.1 Phase 2A).

The ledger lives at ``<store_root>/.memory/operations.jsonl``. It is
append-only, UTF-8, LF-terminated, and every line is exactly one canonical JSON
event already defined by the Phase 1 schemas:

  - ``operation.v1`` (``memory.operation``): ``pending`` then ``completed``;
  - ``audit.v1`` (``memory.audit``): hash/record mismatch or operation failure.

This phase provides, and deliberately nothing more:

* **append** with full validation *before* any filesystem change, then
  ``write`` (checked for short writes), ``flush`` + ``os.fsync`` and, on POSIX,
  directory fsync so a freshly created ``.memory``/``operations.jsonl`` entry is
  persisted. No earlier line is ever rewritten. Windows cannot fsync a directory
  handle, so there the directory entry relies on the filesystem journal; this is
  documented, not claimed as a code guarantee.
* **failure honesty**: a failed write/flush/fsync raises ``LedgerWriteError``
  carrying the phase, whether the full line was accepted (``complete``), the
  durability (``none``/``unknown``) and the pre-append offset. It never truncates
  or fakes success; a partial line remains a fail-closed truncated tail.
* **read** strictly: canonical bytes, no duplicate keys, no
  ``NaN``/``Infinity``, schema validation and event coherence.
* **recovery classification** (detection only): it never repairs, deletes,
  reuses an id or rewrites a record, and it is fail-closed when integrity
  cannot be proven. It cross-checks the real record for every operation,
  including failed ones, and validates recovered records against
  ``record.schema.json``. ``operation_failed`` is terminal: no later completion
  or duplicate terminal event is coherent.
* audit events that carry identifiers, hashes and a reason only. Memory content,
  credentials, tokens and full payloads are never accepted by the schema or the
  builder.

Out of scope (Phase 2B): inter-process locks. This module is **not** concurrency
safe and makes no such claim. Two writers appending simultaneously can
interleave; that is an explicit limitation of this phase.
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from ..paths import now_utc
from ..schemas import load_schemas, validate as _validate_schema
from .canonical import CanonicalJSONError, canonical_dumps, canonical_loads
from .contracts import validate_audit_v1, validate_operation_v1
from .fingerprint import (
    EXCLUDED_FIELDS as _FINGERPRINT_EXCLUDED_FIELDS,
    FINGERPRINT_VERSION,
    INCLUDED_FIELDS as _FINGERPRINT_INCLUDED_FIELDS,
    FingerprintError,
    build_fingerprint_v1,
    content_hash as _content_hash,
    fingerprint_digest,
)


LEDGER_DIRNAME = ".memory"
LEDGER_FILENAME = "operations.jsonl"

OPERATION_SCHEMA = "operation.v1"
AUDIT_SCHEMA = "audit.v1"

STATE_PENDING = "pending"
STATE_COMPLETED = "completed"

# Ledger-level structural states.
LEDGER_EMPTY = "empty"
LEDGER_OK = "ok"
LEDGER_CORRUPT = "corrupt"

# Recovery status, one per operation.
STATUS_PENDING_MISSING_RECORD = "pending_missing_record"
STATUS_PENDING_MATCHING_RECORD = "pending_matching_record"
STATUS_PENDING_DIFFERENT_RECORD = "pending_different_record"
STATUS_PENDING_INVALID_RECORD = "pending_invalid_record"
STATUS_COMPLETED_MISSING_RECORD = "completed_missing_record"
STATUS_COMPLETED_MATCHING_RECORD = "completed_matching_record"
STATUS_COMPLETED_MODIFIED_RECORD = "completed_modified_record"
STATUS_COMPLETED_INVALID_RECORD = "completed_invalid_record"
STATUS_FAILED = "failed"
STATUS_FAILED_MATCHING_RECORD = "failed_matching_record"
STATUS_FAILED_DIFFERENT_RECORD = "failed_different_record"
STATUS_FAILED_INVALID_RECORD = "failed_invalid_record"

_CONFLICT_STATUSES = frozenset(
    {
        STATUS_PENDING_DIFFERENT_RECORD,
        STATUS_PENDING_INVALID_RECORD,
        STATUS_COMPLETED_MISSING_RECORD,
        STATUS_COMPLETED_MODIFIED_RECORD,
        STATUS_COMPLETED_INVALID_RECORD,
        STATUS_FAILED_MATCHING_RECORD,
        STATUS_FAILED_DIFFERENT_RECORD,
        STATUS_FAILED_INVALID_RECORD,
    }
)

_OPERATION_IDENTITY_FIELDS = (
    "project_id",
    "operation_id",
    "tipo_operacion",
    "type",
    "memory_id_reserved",
    "content_hash",
    "fingerprint",
    "fingerprint_version",
)


class LedgerError(Exception):
    """Base class for every ledger error."""


class LedgerReadError(LedgerError):
    """The ledger file could not be read."""


class LedgerCorruptionError(LedgerReadError):
    """The ledger is not a valid, coherent canonical JSONL file.

    ``kind`` separates the failure class (``truncated_tail``, ``invalid_json``,
    ``non_canonical``, ``schema``, ``incoherent``, ...) and ``line`` is 1-based.
    """

    def __init__(self, message: str, *, kind: str, line: Optional[int] = None):
        super().__init__(message)
        self.kind = kind
        self.line = line


class LedgerValidationError(LedgerError):
    """A candidate event/record is invalid on its own, before any write."""


class LedgerConflictError(LedgerError):
    """A candidate event conflicts with the state already recorded."""


class LedgerWriteError(LedgerError):
    """Appending to the ledger failed; never a faked success.

    ``phase`` is one of ``mkdir``, ``open``, ``write``, ``flush``, ``fsync`` or
    ``fsync_dir``. ``complete`` is True only when the full line was accepted by
    ``write``; ``durability`` is ``"none"`` for an incomplete write and
    ``"unknown"`` for a complete write whose flush/fsync (or directory fsync)
    failed. ``offset`` is the pre-append byte offset, useful for a future
    lock-protected rollback; this module never truncates on its own.
    """

    def __init__(
        self,
        message: str,
        *,
        phase: str = "unknown",
        complete: bool = False,
        durability: str = "unknown",
        offset: Optional[int] = None,
    ):
        super().__init__(message)
        self.phase = phase
        self.complete = complete
        self.durability = durability
        self.offset = offset


class LedgerRecoveryError(LedgerError):
    """Recovery could not be computed with the supplied record provider."""


@dataclass(frozen=True)
class OperationStatus:
    project_id: str
    operation_id: str
    status: str
    memory_id: Optional[str]
    record_present: bool
    recoverable: bool
    detail: str = ""


@dataclass(frozen=True)
class RecoveryReport:
    ledger_state: str
    operations: Tuple[OperationStatus, ...]
    conflicts: Tuple[str, ...]
    corruption: Optional[Dict[str, Any]]
    fail_closed: bool
    integrity: str
    events: int


@dataclass(frozen=True)
class LedgerView:
    events: Tuple[Dict[str, Any], ...]
    operations: Tuple[Tuple[str, str], ...]


_RECORD_SOURCE_FIELDS = (
    frozenset(_FINGERPRINT_INCLUDED_FIELDS) | frozenset(_FINGERPRINT_EXCLUDED_FIELDS)
) - frozenset({"fingerprint_version", "tipo_operacion", "content_hash"})

_SCHEMAS: Optional[Dict[str, Any]] = None


def _schemas() -> Dict[str, Any]:
    global _SCHEMAS
    if _SCHEMAS is None:
        _SCHEMAS = load_schemas()
    return _SCHEMAS


def ledger_path(store_root) -> Path:
    """Return ``<store_root>/.memory/operations.jsonl``."""
    return Path(store_root) / LEDGER_DIRNAME / LEDGER_FILENAME


def record_content_hash(record: Mapping[str, Any]) -> str:
    """Return the Phase 1 canonical hash of a stored record's ``content``."""
    if not isinstance(record, Mapping) or "content" not in record:
        raise LedgerValidationError("record must contain 'content'")
    try:
        return _content_hash(record["content"])
    except CanonicalJSONError as exc:
        raise LedgerValidationError(
            "record content is not canonical JSON: %s" % exc
        ) from exc


def record_fingerprint(record: Mapping[str, Any]) -> str:
    """Recompute the v1 fingerprint digest that a stored record implies.

    This is the bridge between a persisted record and its operation event: the
    projection keeps the record fields the fingerprint contract knows about,
    recomputes ``content_hash`` with the Phase 1 canonical hash, and hashes the
    canonical fingerprint. The same projection is used by recovery, so a caller
    building ``pending``/``completed`` events must use it too (:func:`new_*`).
    """
    if not isinstance(record, Mapping):
        raise LedgerValidationError("record must be a mapping")
    source = {
        name: record[name] for name in _RECORD_SOURCE_FIELDS if name in record
    }
    source["content_hash"] = record_content_hash(record)
    source["tipo_operacion"] = "add"
    source["fingerprint_version"] = FINGERPRINT_VERSION
    try:
        return fingerprint_digest(build_fingerprint_v1(source))
    except FingerprintError as exc:
        raise LedgerValidationError(
            "record cannot be fingerprinted: %s" % exc
        ) from exc


def build_pending_event(
    *,
    project_id: str,
    operation_id: str,
    memory_type: str,
    memory_id_reserved: str,
    content_hash: str,
    fingerprint: str,
    author: Optional[str] = None,
    source: Optional[str] = None,
    timestamp: Optional[str] = None,
    topic_key: Optional[str] = None,
) -> Dict[str, Any]:
    """Build a coherent ``operation.v1`` ``pending`` event."""
    event: Dict[str, Any] = {
        "schema": OPERATION_SCHEMA,
        "kind": "memory.operation",
        "state": STATE_PENDING,
        "project_id": project_id,
        "operation_id": operation_id,
        "tipo_operacion": "add",
        "type": memory_type,
        "memory_id_reserved": memory_id_reserved,
        "content_hash": content_hash,
        "fingerprint": fingerprint,
        "fingerprint_version": FINGERPRINT_VERSION,
        "timestamp": timestamp or now_utc(),
    }
    if author is not None:
        event["author"] = author
    if source is not None:
        event["source"] = source
    if topic_key is not None:
        event["topic_key"] = topic_key
    return event


def build_completed_event(
    pending: Mapping[str, Any],
    *,
    memory_id: Optional[str] = None,
    timestamp: Optional[str] = None,
) -> Dict[str, Any]:
    """Build the ``completed`` event for a ``pending`` event, staying coherent.

    Identity fields are copied from ``pending``; ``memory_id`` defaults to the
    reserved id. A different ``memory_id`` is allowed to be built but will be
    rejected by ``validate_operation_v1`` (it must equal the reserved id).
    """
    if pending.get("schema") != OPERATION_SCHEMA or pending.get("state") != STATE_PENDING:
        raise LedgerValidationError("pending must be a pending operation.v1 event")
    event: Dict[str, Any] = {
        "schema": OPERATION_SCHEMA,
        "kind": "memory.operation",
        "state": STATE_COMPLETED,
        "project_id": pending["project_id"],
        "operation_id": pending["operation_id"],
        "tipo_operacion": pending["tipo_operacion"],
        "type": pending["type"],
        "memory_id_reserved": pending["memory_id_reserved"],
        "memory_id": (
            memory_id if memory_id is not None else pending["memory_id_reserved"]
        ),
        "content_hash": pending["content_hash"],
        "fingerprint": pending["fingerprint"],
        "fingerprint_version": pending["fingerprint_version"],
        "timestamp": timestamp or now_utc(),
    }
    for name in ("author", "source", "topic_key"):
        if name in pending:
            event[name] = pending[name]
    return event


def build_audit_event(
    *,
    event: str,
    project_id: str,
    operation_id: str,
    motivo: str,
    timestamp: Optional[str] = None,
    **optional: Any,
) -> Dict[str, Any]:
    """Build a schema-shaped ``audit.v1`` event with no sensitive payload.

    Only the fields approved by ``audit.v1`` are accepted; anything else (for
    example raw ``content`` or a full payload) is dropped by construction because
    this builder never forwards unknown keys.
    """
    allowed_optional = {
        "memory_id_reserved",
        "memory_id",
        "expected_hash",
        "persisted_hash",
        "record_path",
        "mismatch_field",
        "exception_type",
        "exception_detail",
    }
    unknown = sorted(name for name in optional if name not in allowed_optional)
    if unknown:
        raise LedgerValidationError(
            "audit event does not accept field(s): %s" % ", ".join(unknown)
        )
    audit: Dict[str, Any] = {
        "schema": AUDIT_SCHEMA,
        "kind": "memory.audit",
        "event": event,
        "project_id": project_id,
        "operation_id": operation_id,
        "motivo": motivo,
        "timestamp": timestamp or now_utc(),
    }
    for name, value in optional.items():
        if value is not None:
            audit[name] = value
    return audit


def _parse_lines(data: bytes) -> Tuple[list, Optional[Dict[str, Any]]]:
    """Parse ledger bytes into events plus an optional corruption descriptor.

    Complete lines are fully parsed; a tail without LF is reported as
    ``truncated_tail`` and never trusted. Parsing stops at the first bad line so
    callers can classify the clean prefix without inventing later content.
    """
    if not data:
        return [], None

    truncated = not data.endswith(b"\n")
    lines = data.split(b"\n")
    complete = lines[:-1]  # trailing empty (LF) or the unterminated partial line
    events: list = []
    for index, raw in enumerate(complete, start=1):
        if raw == b"":
            return events, {
                "kind": "blank_line",
                "line": index,
                "detail": "empty line is not a valid ledger event",
            }
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            return events, {
                "kind": "invalid_utf8",
                "line": index,
                "detail": str(exc),
            }
        try:
            parsed = canonical_loads(text)
        except CanonicalJSONError as exc:
            return events, {
                "kind": "invalid_json",
                "line": index,
                "detail": str(exc),
            }
        if not isinstance(parsed, dict):
            return events, {
                "kind": "not_object",
                "line": index,
                "detail": "ledger line is not a JSON object",
            }
        try:
            canonical = canonical_dumps(parsed)
        except CanonicalJSONError as exc:
            return events, {
                "kind": "non_canonical",
                "line": index,
                "detail": str(exc),
            }
        if canonical != text:
            return events, {
                "kind": "non_canonical",
                "line": index,
                "detail": "line is valid JSON but not canonical (sorted/compact)",
            }
        events.append(parsed)

    if truncated:
        return events, {
            "kind": "truncated_tail",
            "line": len(complete) + 1,
            "detail": "last line does not end with LF",
        }
    return events, None


def _read_bytes(store_root) -> bytes:
    try:
        return ledger_path(store_root).read_bytes()
    except FileNotFoundError:
        return b""
    except OSError as exc:
        raise LedgerReadError("cannot read ledger: %s" % exc) from exc


def read_events(store_root) -> list:
    """Read and strictly validate the ledger lines (no coherence analysis).

    Raises :class:`LedgerCorruptionError` for a truncated tail, a bad line,
    duplicate JSON keys, non-finite constants or non-canonical bytes.
    """
    events, corruption = _parse_lines(_read_bytes(store_root))
    if corruption is not None:
        raise LedgerCorruptionError(
            "ledger corrupt at line %s (%s): %s"
            % (
                corruption.get("line"),
                corruption.get("kind"),
                corruption.get("detail"),
            ),
            kind=corruption["kind"],
            line=corruption.get("line"),
        )
    return events


def _validate_event_schema(event: Mapping[str, Any]) -> list:
    schema = event.get("schema")
    if schema == OPERATION_SCHEMA:
        return validate_operation_v1(event, _schemas()["memory_operation_v1"])
    if schema == AUDIT_SCHEMA:
        return validate_audit_v1(event, _schemas()["memory_audit_v1"])
    return ["schema must be %r or %r" % (OPERATION_SCHEMA, AUDIT_SCHEMA)]


def _parse_timestamp(value: Any):
    from datetime import datetime

    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None


def _check_completion(errors, line, pending, completed) -> None:
    for name in _OPERATION_IDENTITY_FIELDS:
        if pending.get(name) != completed.get(name):
            errors.append((line, "completed %s does not match pending" % name))
    if completed.get("memory_id") != pending.get("memory_id_reserved"):
        errors.append(
            (line, "completed memory_id does not equal pending memory_id_reserved")
        )
    for name in ("author", "source"):
        if (
            name in pending
            and name in completed
            and pending[name] != completed[name]
        ):
            errors.append((line, "completed %s differs from pending" % name))
    pending_ts = _parse_timestamp(pending.get("timestamp"))
    completed_ts = _parse_timestamp(completed.get("timestamp"))
    if (
        pending_ts is not None
        and completed_ts is not None
        and completed_ts < pending_ts
    ):
        errors.append((line, "completed timestamp precedes pending"))


def _analyze(events) -> Dict[str, Any]:
    """Validate schemas and cross-event coherence; return ops, order and errors."""
    ops: Dict[Tuple[str, str], Dict[str, Any]] = {}
    order: list = []
    errors: list = []
    reserved: Dict[str, Dict[str, Tuple[str, str]]] = {}

    for index, event in enumerate(events, start=1):
        if not isinstance(event, dict):
            errors.append((index, "event is not a JSON object"))
            continue
        schema_errors = _validate_event_schema(event)
        if schema_errors:
            errors.append((index, "; ".join(schema_errors)))
            continue

        key = (event["project_id"], event["operation_id"])
        state = ops.get(key)
        if state is None:
            state = {"pending": None, "completed": None, "failed": None, "audits": []}
            ops[key] = state
            order.append(key)

        if event["schema"] == AUDIT_SCHEMA:
            pending = state["pending"]
            if pending is None:
                errors.append((index, "audit event before its operation"))
            elif event.get("event") == "operation_failed":
                if state["failed"] is not None:
                    errors.append((index, "duplicate operation_failed"))
                elif state["completed"] is not None:
                    errors.append((index, "operation_failed after completed"))
                else:
                    state["failed"] = (index, event)
            elif state["failed"] is not None:
                errors.append(
                    (index, "audit event after terminal operation_failed")
                )
            if pending is not None:
                if (
                    "memory_id_reserved" in event
                    and event["memory_id_reserved"]
                    != pending[1]["memory_id_reserved"]
                ):
                    errors.append(
                        (
                            index,
                            "audit memory_id_reserved does not match its operation",
                        )
                    )
                if "memory_id" in event:
                    expected = (
                        state["completed"][1]["memory_id"]
                        if state["completed"] is not None
                        else pending[1]["memory_id_reserved"]
                    )
                    if event["memory_id"] != expected:
                        errors.append(
                            (index, "audit memory_id does not match its operation")
                        )
            state["audits"].append((index, event))
            continue

        if event["state"] == STATE_PENDING:
            if state["pending"] is not None:
                errors.append((index, "duplicate pending for the same operation"))
            elif state["completed"] is not None:
                errors.append((index, "pending event after completed"))
            else:
                state["pending"] = (index, event)
                memory_id = event["memory_id_reserved"]
                by_project = reserved.setdefault(event["project_id"], {})
                if memory_id in by_project:
                    errors.append(
                        (index, "memory_id_reserved %s already reserved" % memory_id)
                    )
                else:
                    by_project[memory_id] = key
        elif event["state"] == STATE_COMPLETED:
            if state["completed"] is not None:
                errors.append((index, "duplicate completed for the same operation"))
            elif state["pending"] is None:
                errors.append((index, "completed event without a pending"))
            elif state["failed"] is not None:
                errors.append(
                    (index, "completed after terminal operation_failed")
                )
            else:
                state["completed"] = (index, event)
                _check_completion(errors, index, state["pending"][1], event)
        else:
            errors.append((index, "invalid operation state %r" % event["state"]))

    return {"ops": ops, "order": order, "errors": errors}


def verify_ledger(store_root) -> LedgerView:
    """Read the ledger and require both strict parsing and cross-event coherence."""
    events = read_events(store_root)
    analysis = _analyze(events)
    if analysis["errors"]:
        line, message = analysis["errors"][0]
        raise LedgerCorruptionError(
            "ledger is incoherent at line %s: %s" % (line, message),
            kind="incoherent",
            line=line,
        )
    return LedgerView(events=tuple(events), operations=tuple(analysis["order"]))


def _validate_candidate(event: Any) -> str:
    """Validate an event completely and return its canonical line.

    Nothing is created on disk here: a bad candidate raises before the ledger
    directory exists.
    """
    if not isinstance(event, dict):
        raise LedgerValidationError("event must be a JSON object")
    errors = _validate_event_schema(event)
    if errors:
        raise LedgerValidationError("invalid event: %s" % "; ".join(errors))
    try:
        canonical = canonical_dumps(event)
    except CanonicalJSONError as exc:
        raise LedgerValidationError(
            "event is not canonical JSON: %s" % exc
        ) from exc
    try:
        parsed = canonical_loads(canonical)
    except CanonicalJSONError as exc:
        raise LedgerValidationError(
            "event does not round-trip: %s" % exc
        ) from exc
    if parsed != event:
        raise LedgerValidationError("event does not round-trip canonically")
    return canonical


def _fsync_directory(directory: Path) -> None:
    """Persist a directory entry on POSIX.

    Windows does not allow fsync on a directory handle; there the directory
    entry is left to the filesystem (NTFS journaling) and this function is a
    documented no-op. On POSIX a failure is surfaced as ``LedgerWriteError``
    because the directory-entry durability cannot be claimed.
    """
    if os.name == "nt":
        return
    flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0)
    try:
        fd = os.open(str(directory), flags)
    except OSError as exc:
        raise LedgerWriteError(
            "cannot open directory for fsync: %s" % exc,
            phase="fsync_dir",
            complete=True,
            durability="unknown",
        ) from exc
    try:
        os.fsync(fd)
    except OSError as exc:
        raise LedgerWriteError(
            "cannot fsync directory: %s" % exc,
            phase="fsync_dir",
            complete=True,
            durability="unknown",
        ) from exc
    finally:
        try:
            os.close(fd)
        except OSError:
            pass


def _append_line(store_root, canonical: str) -> None:
    """Append one canonical line with LF and durable bookkeeping.

    Failure semantics (never silently successful):

    * ``write`` fails or returns fewer bytes than ``len(payload)``: the full
      line was *not* accepted (``complete=False``, ``durability="none"``); a
      partial line may remain and is detected later as a truncated tail.
    * ``flush`` fails: the full line was accepted by ``write`` but not delivered
      (``complete=True``, ``durability="unknown"``).
    * file ``fsync`` fails: the full line is in the file, durability unknown.
    * directory ``fsync`` fails (POSIX): file data is durable, the directory
      entry is not confirmed.

    The function never truncates or rewrites; ``offset`` is reported so a future
    lock-protected recovery (Phase 2B) can roll back safely. It is compatible
    with, but does not implement, inter-process exclusion.
    """
    path = ledger_path(store_root)
    directory = path.parent
    directory_existed = directory.is_dir()
    try:
        directory.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise LedgerWriteError(
            "cannot create ledger directory: %s" % exc,
            phase="mkdir",
            complete=False,
            durability="none",
        ) from exc
    if not directory_existed:
        _fsync_directory(directory.parent)

    file_existed = path.exists()
    try:
        offset = path.stat().st_size
    except OSError:
        offset = 0
    payload = canonical.encode("utf-8") + b"\n"

    try:
        handle = open(path, "ab")
    except OSError as exc:
        raise LedgerWriteError(
            "cannot open ledger: %s" % exc,
            phase="open",
            complete=False,
            durability="none",
            offset=offset,
        ) from exc

    try:
        try:
            written = handle.write(payload)
        except OSError as exc:
            raise LedgerWriteError(
                "cannot write ledger line: %s" % exc,
                phase="write",
                complete=False,
                durability="none",
                offset=offset,
            ) from exc
        if written != len(payload):
            raise LedgerWriteError(
                "short write: %s of %d bytes accepted"
                % (written, len(payload)),
                phase="write",
                complete=False,
                durability="none",
                offset=offset,
            )
        try:
            handle.flush()
        except OSError as exc:
            raise LedgerWriteError(
                "cannot flush ledger line: %s" % exc,
                phase="flush",
                complete=True,
                durability="unknown",
                offset=offset,
            ) from exc
        try:
            os.fsync(handle.fileno())
        except OSError as exc:
            raise LedgerWriteError(
                "cannot fsync ledger line: %s" % exc,
                phase="fsync",
                complete=True,
                durability="unknown",
                offset=offset,
            ) from exc
    finally:
        try:
            handle.close()
        except OSError:
            pass

    if not file_existed:
        _fsync_directory(directory)


def append_event(store_root, event, *, record_provider=None) -> None:
    """Append a validated, coherent event; never overwrites and never fakes fsync.

    Order of operations is deliberate:

    1. the candidate is validated on its own (schema, canonical round-trip);
    2. the existing ledger is read strictly, so a corrupt or truncated ledger
       refuses the append instead of hiding the damage;
    3. the candidate is re-analyzed with the existing events; a conflict aborts;
    4. an ``operation_failed`` audit additionally requires ``record_provider``
       and is rejected if *any* record exists for the reserved id: a failed
       record state is only terminal when absence is proven, never when the
       write may have completed;
    5. only then the directory is created (if needed) and the line is appended
       with ``flush`` + ``os.fsync`` (plus directory fsync on POSIX).
    """
    canonical = _validate_candidate(event)

    existing = read_events(store_root)
    existing_analysis = _analyze(existing)
    if existing_analysis["errors"]:
        line, message = existing_analysis["errors"][0]
        raise LedgerCorruptionError(
            "existing ledger is incoherent at line %s: %s" % (line, message),
            kind="incoherent",
            line=line,
        )

    combined = _analyze(existing + [event])
    if combined["errors"]:
        line, message = combined["errors"][-1]
        raise LedgerConflictError("event conflicts with ledger: %s" % message)

    if event.get("schema") == AUDIT_SCHEMA and event.get("event") == "operation_failed":
        if not callable(record_provider):
            raise LedgerValidationError(
                "operation_failed requires a record_provider to verify that no "
                "record exists"
            )
        key = (event["project_id"], event["operation_id"])
        state = combined["ops"].get(key)
        if state is None or state["pending"] is None:
            raise LedgerConflictError(
                "operation_failed has no pending operation to fail"
            )
        reserved = state["pending"][1]["memory_id_reserved"]
        record = _load_record(record_provider, event["project_id"], reserved)
        if record is not None:
            raise LedgerConflictError(
                "operation_failed rejected: a record exists for %s; the outcome "
                "is ambiguous and must be reconciled before a terminal failure"
                % reserved
            )

    _append_line(store_root, canonical)


def _record_structural_errors(record) -> list:
    """Validate a recovered record against ``record.schema.json``.

    A structurally invalid record (missing required fields, wrong types, unknown
    properties) is never trusted for matching: recovery reports it explicitly
    instead of treating it as a coincidence or as a silent modification.
    """
    if not isinstance(record, Mapping):
        return ["record is not an object"]
    try:
        return list(_validate_schema(dict(record), _schemas()["memory_record"]))
    except Exception as exc:  # noqa: BLE001 - a bad record must not crash recovery
        return ["record schema validation failed: %s" % exc]


def _record_matches(record, event: Mapping[str, Any]) -> Tuple[bool, str]:
    """Return whether a persisted record corresponds to an operation event.

    Matching compares ``memory_id``/``project_id``/``type``, the canonical
    ``content_hash`` of ``content`` and the v1 ``fingerprint``. Limit of v1:
    fields excluded from the fingerprint (``author``, ``source``, ``created_at``,
    ``updated_at``, ``expires_at``, ``supersedes``, ``superseded_by``,
    ``topic_key``, ``schema_version``) are *not* covered, so an external edit to
    only those fields is not reported as "modified". This is the documented v1
    contract and is not silently changed here.
    """
    if not isinstance(record, Mapping):
        return False, "record is not an object"
    expected_id = event.get("memory_id") or event.get("memory_id_reserved")
    if record.get("memory_id") != expected_id:
        return False, "record memory_id does not match"
    if record.get("project_id") != event.get("project_id"):
        return False, "record project_id does not match"
    if record.get("type") != event.get("type"):
        return False, "record type does not match"
    try:
        if record_content_hash(record) != event.get("content_hash"):
            return False, "record content_hash does not match"
    except (LedgerValidationError, FingerprintError) as exc:
        return False, "record content_hash cannot be computed: %s" % exc
    try:
        if record_fingerprint(record) != event.get("fingerprint"):
            return False, "record fingerprint does not match"
    except (LedgerValidationError, FingerprintError) as exc:
        return False, "record fingerprint cannot be computed: %s" % exc
    return True, ""


def _load_record(record_provider, project_id: str, memory_id: Optional[str]):
    try:
        return record_provider(project_id, memory_id)
    except LedgerError:
        raise
    except Exception as exc:  # noqa: BLE001 - surfaced as a recovery error
        raise LedgerRecoveryError("record provider failed: %s" % exc) from exc


def classify_recovery(store_root, record_provider) -> RecoveryReport:
    """Classify the ledger and the persisted records without repairing anything.

    ``record_provider(project_id, memory_id)`` returns the persisted record
    mapping or ``None``. Abstracting the record lookup keeps this module isolated
    from the engine layout and makes the classification deterministic and
    hermetically testable. A corrupt ledger (bad line, truncated tail, incoherent
    events) is reported with ``integrity == "unknown"`` and ``fail_closed ==
    True``; classification of the clean prefix is still returned, but partial.

    No write, delete, rename, id reuse or record rewrite happens here.
    """
    if not callable(record_provider):
        raise TypeError("record_provider must be callable")

    data = _read_bytes(store_root)
    events, corruption = _parse_lines(data)
    analysis = _analyze(events)

    conflicts = ["line %s: %s" % (line, message) for line, message in analysis["errors"]]
    structural_problem = corruption is not None or bool(analysis["errors"])
    if not data:
        ledger_state = LEDGER_EMPTY
    elif structural_problem:
        ledger_state = LEDGER_CORRUPT
    else:
        ledger_state = LEDGER_OK

    fail_closed = structural_problem
    operations = []

    for key in analysis["order"]:
        state = analysis["ops"][key]
        project_id, operation_id = key

        if state["completed"] is not None:
            event = state["completed"][1]
            memory_id = event.get("memory_id")
            record = _load_record(record_provider, project_id, memory_id)
            if record is None:
                status = STATUS_COMPLETED_MISSING_RECORD
                present = False
                recoverable = False
                detail = "completed operation has no persisted record"
            else:
                present = True
                schema_errors = _record_structural_errors(record)
                if schema_errors:
                    status = STATUS_COMPLETED_INVALID_RECORD
                    recoverable = False
                    detail = "record is structurally invalid: %s" % "; ".join(
                        schema_errors
                    )
                else:
                    matches, detail = _record_matches(record, event)
                    if matches:
                        status = STATUS_COMPLETED_MATCHING_RECORD
                        recoverable = True
                    else:
                        status = STATUS_COMPLETED_MODIFIED_RECORD
                        recoverable = False
            if status in _CONFLICT_STATUSES:
                fail_closed = True
                conflicts.append("%s/%s: %s" % (project_id, operation_id, detail))
            operations.append(
                OperationStatus(
                    project_id, operation_id, status, memory_id, present, recoverable, detail
                )
            )
            continue

        if state["pending"] is not None:
            event = state["pending"][1]
            memory_id = event.get("memory_id_reserved")
            failed = any(
                audit.get("event") == "operation_failed"
                for _line, audit in state["audits"]
            )
            if failed:
                record = _load_record(record_provider, project_id, memory_id)
                if record is None:
                    status = STATUS_FAILED
                    present = False
                    detail = (
                        "pending terminated by operation_failed audit; no record "
                        "exists"
                    )
                else:
                    present = True
                    schema_errors = _record_structural_errors(record)
                    if schema_errors:
                        status = STATUS_FAILED_INVALID_RECORD
                        detail = (
                            "operation_failed but a structurally invalid record "
                            "exists: %s" % "; ".join(schema_errors)
                        )
                    else:
                        matches, mdetail = _record_matches(record, event)
                        if matches:
                            status = STATUS_FAILED_MATCHING_RECORD
                            detail = (
                                "operation_failed but a matching record exists; "
                                "the outcome is ambiguous"
                            )
                        else:
                            status = STATUS_FAILED_DIFFERENT_RECORD
                            detail = (
                                "operation_failed but a different record exists: %s"
                                % mdetail
                            )
                if status in _CONFLICT_STATUSES:
                    fail_closed = True
                    conflicts.append(
                        "%s/%s: %s" % (project_id, operation_id, detail)
                    )
                operations.append(
                    OperationStatus(
                        project_id,
                        operation_id,
                        status,
                        memory_id,
                        present,
                        False,
                        detail,
                    )
                )
                continue
            record = _load_record(record_provider, project_id, memory_id)
            if record is None:
                status = STATUS_PENDING_MISSING_RECORD
                present = False
                recoverable = True
                detail = "pending operation has no persisted record yet"
            else:
                present = True
                schema_errors = _record_structural_errors(record)
                if schema_errors:
                    status = STATUS_PENDING_INVALID_RECORD
                    recoverable = False
                    detail = "record is structurally invalid: %s" % "; ".join(
                        schema_errors
                    )
                else:
                    matches, detail = _record_matches(record, event)
                    if matches:
                        status = STATUS_PENDING_MATCHING_RECORD
                        recoverable = True
                    else:
                        status = STATUS_PENDING_DIFFERENT_RECORD
                        recoverable = False
            if status in _CONFLICT_STATUSES:
                fail_closed = True
                conflicts.append("%s/%s: %s" % (project_id, operation_id, detail))
            operations.append(
                OperationStatus(
                    project_id, operation_id, status, memory_id, present, recoverable, detail
                )
            )

    return RecoveryReport(
        ledger_state=ledger_state,
        operations=tuple(operations),
        conflicts=tuple(conflicts),
        corruption=corruption,
        fail_closed=fail_closed,
        integrity="unknown" if structural_problem else "proven",
        events=len(events),
    )
