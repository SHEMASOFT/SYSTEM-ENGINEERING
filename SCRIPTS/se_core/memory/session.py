"""Lock-aware mutation session for the P3.1 memory store (Phase 2B).

This is the single entry point the future engine is meant to use so it does not
have to re-implement locking around the ledger and id reservation. It is a
*primitive plus contract*; it does not integrate with the engine, CLI or MCP yet.

Contract
--------
::

    with store_session(store_root) as session:
        # 1) reserve + persist the id while the lock is held
        memory_id = session.reserve_memory_id(existing_ids=record_store_ids)
        pending = build_pending_event(..., memory_id_reserved=memory_id, ...)
        session.append_event(pending, record_provider=record_provider)

        # 2) write the record to the record store (engine responsibility)

        # 3) mark the operation completed, still under the same lock
        completed = build_completed_event(pending, ...)
        session.append_event(completed, record_provider=record_provider)

The lock is acquired on ``__enter__`` and released on ``__exit__``. It is **not
reentrant**: do not open a nested session (or acquire another ``FileLock``) for
the same store. Use one session per mutating operation and acquire locks in a
single, consistent order if a caller ever needs more than one store.

Ambiguous writes
----------------
``append_event`` preserves Phase 2A.1 semantics. A raised
:class:`~se_core.memory.ledger.LedgerWriteError` carries ``complete``,
``durability`` and ``offset``:

* ``complete is False``: the line was not fully accepted. A truncated tail may
  remain and later reads are fail-closed.
* ``complete is True``: the full line may have reached the file with unknown
  durability.

This session never truncates automatically. A future engine may, **while still
holding the lock**, explicitly truncate a ``complete is False`` append back to
``error.offset`` after verifying the tail; an ambiguous ``complete is True``
write must be reconciled, never silently overwritten.

Readers and recovery
--------------------
Read-only callers that do not mutate may skip the session.
``classify_recovery`` is a **strictly read-only** classification: it never writes,
deletes, renames, truncates or repairs the ledger or the record store, so it does
**not** need the store lock and may be called outside the session for pure
inspection. Any recovery step that would write (for example, truncating an
ambiguous ``complete=False`` tail) must run inside ``with store_session(...)`` so
it holds the lock. This module performs no automatic writes or repairs.
"""

from __future__ import annotations

from pathlib import Path

from . import ids, ledger
from .locking import DEFAULT_LOCK_TIMEOUT, FileLock


class SessionNotLockedError(RuntimeError):
    """A mutating session method was called outside an acquired session."""


class MemoryStoreSession:
    """Owns the store lock and exposes lock-safe mutating operations."""

    def __init__(self, store_root, *, timeout: float = DEFAULT_LOCK_TIMEOUT):
        self.store_root = Path(store_root)
        self._lock = FileLock(self.store_root, timeout=timeout)

    @property
    def lock(self) -> FileLock:
        return self._lock

    @property
    def acquired(self) -> bool:
        return self._lock.acquired

    def __enter__(self) -> "MemoryStoreSession":
        self._lock.acquire()
        return self

    def __exit__(self, exc_type, exc, tb) -> bool:
        self._lock.release()
        return False

    def _require_locked(self) -> None:
        if not self._lock.acquired:
            raise SessionNotLockedError(
                "the store session is not acquired; use 'with store_session(...)'"
            )

    def append_event(self, event, *, record_provider=None) -> None:
        """Append a ledger event while the store lock is held."""
        self._require_locked()
        ledger.append_event(
            self.store_root, event, record_provider=record_provider
        )

    def reserve_memory_id(self, *, existing_ids=()) -> str:
        """Return the next free ``MEM-####`` under the held lock."""
        self._require_locked()
        return ids.reserve_memory_id(
            self.store_root, existing_ids=existing_ids, lock=self._lock
        )

    def classify_recovery(self, record_provider):
        """Read-only classification; safe outside the lock, never repairs.

        ``ledger.classify_recovery`` does not write, delete, rename or truncate.
        A recovery that actually writes must be performed inside an acquired
        session so the lock is held.
        """
        return ledger.classify_recovery(self.store_root, record_provider)


def store_session(store_root, *, timeout: float = DEFAULT_LOCK_TIMEOUT):
    """Return a :class:`MemoryStoreSession` context manager (not yet acquired)."""
    return MemoryStoreSession(store_root, timeout=timeout)
