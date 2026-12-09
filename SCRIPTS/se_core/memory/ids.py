"""Safe ``memory_id`` reservation for the P3.1 memory store (Phase 2B).

Identifiers use the fixed format ``MEM-####`` (four digits). The highest id
that may ever be handed out is ``MEM-9999`` (:data:`MAX_MEMORY_ID`). A new id is
``max(existing record ids, ids reserved in the ledger) + 1``.

The reservation is only meaningful while the store lock is held: the caller must
scan and then *persist* the choice (by appending a ``pending`` operation that
carries ``memory_id_reserved``) before releasing the lock. That ordering is what
prevents two processes from reserving the same id. :func:`reserve_memory_id`
therefore requires an already-acquired :class:`~se_core.memory.locking.FileLock`
for the same store; it never acquires a lock on its own and never writes.

Ids reserved by an operation are *never* reused, including operations that later
fail: their ``pending`` event keeps ``memory_id_reserved`` in the ledger and is
counted here.
"""

from __future__ import annotations

import os
import re

from . import ledger
from .locking import FileLock

MEMORY_ID_PATTERN = r"^MEM-[0-9]{4}$"
MEMORY_ID_RE = re.compile(MEMORY_ID_PATTERN)
MAX_MEMORY_ID = 9999
FIRST_MEMORY_ID = 1


class MemoryIdError(ValueError):
    """An id is malformed or outside the supported range."""


class MemoryIdExhaustedError(MemoryIdError):
    """No id remains below or at ``MEM-9999``."""


class LockReuseError(RuntimeError):
    """The lock supplied to a locked helper is missing, released or foreign."""


def parse_memory_id(value) -> int:
    """Return the numeric part of ``MEM-####`` (``MEM-0000`` parses to 0)."""
    if not isinstance(value, str):
        raise MemoryIdError("memory_id must be a string, got %r" % (value,))
    match = MEMORY_ID_RE.match(value)
    if match is None:
        raise MemoryIdError(
            "memory_id %r does not match %s" % (value, MEMORY_ID_PATTERN)
        )
    return int(value.split("-", 1)[1])


def format_memory_id(number: int) -> str:
    """Format ``1..9999`` as ``MEM-####``."""
    if isinstance(number, bool) or not isinstance(number, int):
        raise MemoryIdError("memory_id number must be an int, got %r" % (number,))
    if number < FIRST_MEMORY_ID or number > MAX_MEMORY_ID:
        raise MemoryIdError(
            "memory_id number %d is outside %d..%d"
            % (number, FIRST_MEMORY_ID, MAX_MEMORY_ID)
        )
    return "MEM-%04d" % number


def ledger_memory_ids(store_root) -> set:
    """Return every id reserved or completed in the ledger.

    Raises :class:`~se_core.memory.ledger.LedgerCorruptionError` when the ledger
    is corrupt or incoherent, so a reservation never proceeds on a ledger it
    cannot trust.
    """
    ids = set()
    view = ledger.verify_ledger(store_root)
    for event in view.events:
        if event.get("schema") != ledger.OPERATION_SCHEMA:
            continue
        for field in ("memory_id_reserved", "memory_id"):
            value = event.get(field)
            if value is not None:
                ids.add(parse_memory_id(value))
    return ids


def max_used_memory_id(store_root, *, existing_ids=()) -> int:
    """Return the highest id across ledger reservations and record ids."""
    used = set(ledger_memory_ids(store_root))
    for value in existing_ids:
        used.add(parse_memory_id(value))
    return max(used) if used else 0


def next_memory_id(store_root, *, existing_ids=()) -> str:
    """Return the next free ``MEM-####`` (no lock; use under the store lock).

    ``existing_ids`` is the iterable of ids already present in the record store;
    the engine supplies it. Ledger reservations are always included.
    """
    current = max_used_memory_id(store_root, existing_ids=existing_ids)
    if current >= MAX_MEMORY_ID:
        raise MemoryIdExhaustedError(
            "no memory_id available: %d reaches the maximum %d"
            % (current, MAX_MEMORY_ID)
        )
    return format_memory_id(current + 1)


def _same_store(left, right) -> bool:
    return os.path.normcase(os.path.abspath(str(left))) == os.path.normcase(
        os.path.abspath(str(right))
    )


def reserve_memory_id(store_root, *, existing_ids=(), lock: FileLock) -> str:
    """Return the next free id, requiring the store lock to already be held.

    The lock guarantees that the scan-then-persist sequence (caller appends the
    ``pending`` event) is atomic with respect to other processes.
    """
    if not isinstance(lock, FileLock):
        raise LockReuseError("reserve_memory_id requires a FileLock")
    if not lock.acquired:
        raise LockReuseError(
            "reserve_memory_id requires the store lock to be acquired"
        )
    if not _same_store(lock.store_root, store_root):
        raise LockReuseError(
            "the supplied lock belongs to a different store_root"
        )
    return next_memory_id(store_root, existing_ids=existing_ids)
