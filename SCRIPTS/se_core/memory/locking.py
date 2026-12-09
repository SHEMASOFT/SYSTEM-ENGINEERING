"""Cross-platform advisory file lock for the P3.1 memory store (Phase 2B).

The lock is a single persistent file at ``<store_root>/.memory/.memory.lock``.
It is used to serialise *mutating* store operations (ledger append, recovery
that mutates, add/update/supersede/link/gc and memory-id reservation). Pure
readers that do not mutate may stay lock-free; that is a design decision for the
caller, documented in :mod:`se_core.memory.session`.

Guarantees per platform
-----------------------

POSIX
    ``fcntl.flock(fd, LOCK_EX | LOCK_NB)`` on an open file descriptor. The lock
    is associated with the kernel open file description, so the kernel releases
    it when the descriptor is closed or the process dies. It is *advisory*: only
    cooperating processes that call ``flock`` are excluded.

Windows
    ``LockFileEx(handle, LOCKFILE_EXCLUSIVE_LOCK | LOCKFILE_FAIL_IMMEDIATELY)``
    over the whole file range. The lock is owned by the file handle and the
    kernel releases it on ``UnlockFileEx`` or when the handle/process is closed
    or terminated. ``LockFileEx`` is preferred over ``msvcrt.locking`` because it
    locks a byte range independent of the current file position, supports a
    non-blocking attempt and has well-defined process-termination semantics.

Explicitly out of scope
-----------------------
* No distributed lock and no claim of NFS/SMB or multi-host support. The scope
  is a local filesystem.
* No stale-lock detection, age-based takeover or lock-file deletion. The lock
  file is intentionally left in place after release; the kernel, not the file,
  is the source of truth.
* The lock is **not reentrant**. Acquiring a second time (same object, another
  object in the same process, or another thread) raises
  :class:`LockReentranceError` instead of deadlocking or waiting out the timeout.
* No automatic recovery of interrupted writes. A future engine may, while
  holding the lock, explicitly truncate a ``complete=False`` append to the
  offset exposed by ``LedgerWriteError``; this module never does it implicitly.

Path identity
-------------
The process-local reentrance registry (``_HELD``) and ``ids._same_store`` compare
``os.path.abspath`` + ``os.path.normcase``. That normalisation does **not** resolve
symlinks, Windows 8.3 short names or any other alias that points at the same
physical directory. Two different spellings of the same store can therefore evade
the *fail-fast* reentrance check. This is not a mutual-exclusion hole: both
spellings open the same lock file, so the operating system still serialises
cooperating processes (the second attempt simply waits or times out instead of
failing immediately). The registry is a convenience against self-deadlock, not a
security boundary. Alias resolution is explicitly out of scope for this phase.
"""

from __future__ import annotations

import errno
import os
import threading
import time
from pathlib import Path
from typing import Optional

try:  # POSIX only; imported for real use and for deterministic logic tests.
    import fcntl as _FCNTL
except ImportError:  # pragma: no cover - exercised on Windows
    _FCNTL = None

import ctypes

LOCK_DIRNAME = ".memory"
LOCK_FILENAME = ".memory.lock"
DEFAULT_LOCK_TIMEOUT = 10.0
_POLL_INTERVAL = 0.05

_O_BINARY = getattr(os, "O_BINARY", 0)

# --------------------------------------------------------------------------- #
# Errors
# --------------------------------------------------------------------------- #
class LockError(RuntimeError):
    """Base class for lock problems."""


class LockTimeoutError(LockError):
    """The lock could not be acquired before the timeout."""


class LockAcquisitionError(LockError):
    """The lock file could not be created/opened or the lock call failed."""


class LockReleaseError(LockError):
    """The lock could not be released or its descriptor could not be closed."""


class LockReentranceError(LockError):
    """The same lock was acquired again without being released (not reentrant)."""


# --------------------------------------------------------------------------- #
# Windows native primitive (LockFileEx)
# --------------------------------------------------------------------------- #
_LOCKFILE_FAIL_IMMEDIATELY = 0x00000001
_LOCKFILE_EXCLUSIVE_LOCK = 0x00000002
_ERROR_LOCK_VIOLATION = 33
_WHOLE_FILE_LOW = 0xFFFFFFFF
_WHOLE_FILE_HIGH = 0xFFFFFFFF

_kernel32 = None
_Overlapped = None
_msvcrt = None
if os.name == "nt":  # pragma: no cover - exercised on Windows
    import msvcrt as _msvcrt
    from ctypes import wintypes

    class _Overlapped(ctypes.Structure):
        _fields_ = [
            ("Internal", ctypes.c_size_t),
            ("InternalHigh", ctypes.c_size_t),
            ("Offset", wintypes.DWORD),
            ("OffsetHigh", wintypes.DWORD),
            ("hEvent", wintypes.HANDLE),
        ]

    _kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    _kernel32.LockFileEx.argtypes = [
        wintypes.HANDLE,
        wintypes.DWORD,
        wintypes.DWORD,
        wintypes.DWORD,
        wintypes.DWORD,
        ctypes.POINTER(_Overlapped),
    ]
    _kernel32.LockFileEx.restype = wintypes.BOOL
    _kernel32.UnlockFileEx.argtypes = [
        wintypes.HANDLE,
        wintypes.DWORD,
        wintypes.DWORD,
        wintypes.DWORD,
        ctypes.POINTER(_Overlapped),
    ]
    _kernel32.UnlockFileEx.restype = wintypes.BOOL


# --------------------------------------------------------------------------- #
# Process-wide reentrance registry (defence against self-deadlock)
# --------------------------------------------------------------------------- #
_HELD: set = set()
_HELD_GUARD = threading.Lock()


def lock_path(store_root) -> Path:
    """Return ``<store_root>/.memory/.memory.lock``."""
    return Path(store_root) / LOCK_DIRNAME / LOCK_FILENAME


def _registry_key(path: Path) -> str:
    return os.path.normcase(os.path.abspath(str(path)))


def _fsync_directory_posix(directory: Path) -> None:
    """Persist a freshly created directory entry on POSIX.

    Only used when the lock itself creates ``.memory``. On Windows this is a
    no-op because Python cannot fsync a directory handle; the entry is left to
    the filesystem journal and that is documented, not claimed as a guarantee.
    """
    if os.name == "nt":
        return
    flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0)
    try:
        fd = os.open(str(directory), flags)
    except OSError as exc:
        raise LockAcquisitionError(
            "cannot open directory for fsync: %s" % exc
        ) from exc
    try:
        os.fsync(fd)
    except OSError as exc:
        raise LockAcquisitionError(
            "cannot fsync lock directory: %s" % exc
        ) from exc
    finally:
        try:
            os.close(fd)
        except OSError:
            pass


# --------------------------------------------------------------------------- #
# POSIX logical helpers (single attempt; the retry loop lives in FileLock)
# --------------------------------------------------------------------------- #
def _posix_try_lock(fd: int, fcntl_module=None) -> bool:
    """One non-blocking ``flock`` attempt.

    Returns ``True`` when the lock was acquired and ``False`` when it was not
    (contention **or** a recoverable ``EINTR``). ``False`` means "retry": the
    single monotonic deadline is owned by :meth:`FileLock.acquire` and is not
    reset by a retry. Non-recoverable OS errors raise
    :class:`LockAcquisitionError` (fail-closed).
    """
    module = fcntl_module if fcntl_module is not None else _FCNTL
    if module is None:  # pragma: no cover - guarded by FileLock.__init__
        raise LockAcquisitionError("fcntl is not available")
    try:
        module.flock(fd, module.LOCK_EX | module.LOCK_NB)
        return True
    except OSError as exc:
        if exc.errno == errno.EINTR:
            # A signal interrupted the non-blocking flock call. It is a
            # recoverable interruption, not contention or a hard failure:
            # report "not acquired" so the caller retries without touching the
            # acquisition deadline.
            return False
        if exc.errno in (
            errno.EACCES,
            errno.EAGAIN,
            getattr(errno, "EWOULDBLOCK", errno.EAGAIN),
        ):
            return False
        raise LockAcquisitionError("flock failed: %s" % exc) from exc


def _posix_unlock(fd: int, fcntl_module=None) -> None:
    module = fcntl_module if fcntl_module is not None else _FCNTL
    if module is None:  # pragma: no cover
        raise LockReleaseError("fcntl is not available")
    try:
        module.flock(fd, module.LOCK_UN)
    except OSError as exc:
        raise LockReleaseError("flock unlock failed: %s" % exc) from exc


# --------------------------------------------------------------------------- #
# FileLock
# --------------------------------------------------------------------------- #
class FileLock:
    """A non-reentrant, kernel-backed exclusive lock on one store.

    Usage::

        with FileLock(store_root, timeout=10.0):
            ...  # mutate the store; no nested lock on the same store

    The lock file is created if missing (and ``.memory`` with it) but never
    deleted. Release only unlocks/closes; the file remains on disk.
    """

    def __init__(
        self,
        store_root,
        *,
        timeout: float = DEFAULT_LOCK_TIMEOUT,
        _backend: Optional[str] = None,
        _fcntl=None,
    ):
        self.store_root = Path(store_root)
        self.timeout = float(timeout)
        if self.timeout < 0:
            raise ValueError("timeout must be >= 0")
        self.path = lock_path(store_root)
        self._backend = _backend or ("windows" if os.name == "nt" else "posix")
        if self._backend == "windows" and _kernel32 is None:
            raise LockError("the Windows lock backend is unavailable")
        if self._backend == "posix":
            self._fcntl = _fcntl if _fcntl is not None else _FCNTL
            if self._fcntl is None:
                raise LockError("the POSIX lock backend is unavailable")
        else:
            self._fcntl = None
        self._fd: Optional[int] = None
        self._handle = None
        self._overlapped = None
        self._acquired = False
        self._key: Optional[str] = None

    # -- state ------------------------------------------------------------- #
    @property
    def acquired(self) -> bool:
        return self._acquired

    # -- acquisition ------------------------------------------------------- #
    def acquire(self) -> "FileLock":
        if self._acquired:
            raise LockReentranceError(
                "lock for %s is already held by this FileLock" % self.store_root
            )
        self._ensure_directory()
        self._key = _registry_key(self.path)
        with _HELD_GUARD:
            if self._key in _HELD:
                raise LockReentranceError(
                    "lock for %s is already held in this process; the lock is "
                    "not reentrant" % self.store_root
                )

        try:
            self._fd = os.open(
                str(self.path), os.O_RDWR | os.O_CREAT | _O_BINARY, 0o600
            )
        except OSError as exc:
            raise LockAcquisitionError(
                "cannot open lock file %s: %s" % (self.path, exc)
            ) from exc

        deadline = time.monotonic() + self.timeout
        try:
            # Handle/OVERLAPPED setup is part of acquisition: if it fails in any
            # way, the except block below closes the descriptor, so there is no
            # fd leak between opening the file and holding the lock.
            if self._backend == "windows":
                self._handle = ctypes.c_void_p(_msvcrt.get_osfhandle(self._fd))
                self._overlapped = _Overlapped()
            while True:
                if self._try_acquire():
                    self._acquired = True
                    with _HELD_GUARD:
                        _HELD.add(self._key)
                    return self
                now = time.monotonic()
                if now >= deadline:
                    raise LockTimeoutError(
                        "timed out after %.3fs acquiring %s"
                        % (self.timeout, self.path)
                    )
                time.sleep(min(_POLL_INTERVAL, max(0.0, deadline - now)))
        except BaseException:
            self._acquired = False
            self._close_fd()
            raise

    def _try_acquire(self) -> bool:
        if self._backend == "windows":
            flags = _LOCKFILE_EXCLUSIVE_LOCK | _LOCKFILE_FAIL_IMMEDIATELY
            ok = _kernel32.LockFileEx(
                self._handle,
                flags,
                0,
                _WHOLE_FILE_LOW,
                _WHOLE_FILE_HIGH,
                ctypes.byref(self._overlapped),
            )
            if ok:
                return True
            error = ctypes.get_last_error()
            if error == _ERROR_LOCK_VIOLATION:
                return False
            raise LockAcquisitionError(
                "LockFileEx failed for %s: winerror %d" % (self.path, error)
            )
        return _posix_try_lock(self._fd, self._fcntl)

    # -- release ----------------------------------------------------------- #
    def release(self) -> None:
        if not self._acquired:
            raise LockError("lock for %s is not held" % self.store_root)
        unlock_error = None
        try:
            if self._backend == "windows":
                ok = _kernel32.UnlockFileEx(
                    self._handle,
                    0,
                    _WHOLE_FILE_LOW,
                    _WHOLE_FILE_HIGH,
                    ctypes.byref(self._overlapped),
                )
                if not ok:
                    error = ctypes.get_last_error()
                    unlock_error = LockReleaseError(
                        "UnlockFileEx failed for %s: winerror %d"
                        % (self.path, error)
                    )
            else:
                try:
                    _posix_unlock(self._fd, self._fcntl)
                except LockReleaseError as exc:
                    unlock_error = exc
        finally:
            self._acquired = False
            close_error = self._close_fd()
            if self._key is not None:
                with _HELD_GUARD:
                    _HELD.discard(self._key)
                self._key = None
        if unlock_error is not None:
            raise unlock_error
        if close_error is not None:
            raise LockReleaseError(
                "cannot close lock file %s: %s" % (self.path, close_error)
            )

    def _close_fd(self):
        fd = self._fd
        self._fd = None
        self._handle = None
        self._overlapped = None
        if fd is None:
            return None
        try:
            os.close(fd)
            return None
        except OSError as exc:  # pragma: no cover - rare/OS specific
            return exc

    # -- directory --------------------------------------------------------- #
    def _ensure_directory(self) -> None:
        directory = self.path.parent
        existed = directory.is_dir()
        try:
            directory.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            raise LockAcquisitionError(
                "cannot create lock directory %s: %s" % (directory, exc)
            ) from exc
        if not existed:
            _fsync_directory_posix(directory.parent)

    # -- context manager --------------------------------------------------- #
    def __enter__(self) -> "FileLock":
        return self.acquire()

    def __exit__(self, exc_type, exc, tb) -> bool:
        self.release()
        return False


def store_lock(store_root, *, timeout: float = DEFAULT_LOCK_TIMEOUT) -> FileLock:
    """Return a :class:`FileLock` for ``store_root`` (not yet acquired)."""
    return FileLock(store_root, timeout=timeout)
