"""Hermetic tests for the P3.1 Phase 2B cross-platform file lock.

Covered contract:

  - acquire/release on the real backend of the running OS;
  - deterministic POSIX backend logic (retry, would-block, timeout, unlock and
    non-would-block errors) using an injected ``fcntl`` fake, so the POSIX code
    path is exercised even on Windows;
  - two real processes contending for the same lock (timeout for the loser);
  - kernel release when a holder process is terminated;
  - the lock file persists and is never deleted;
  - controlled creation of ``.memory``;
  - no external store is touched.

Real kernel behaviour is executed only on the OS the tests run on. POSIX kernel
tests are marked ``skipUnless(posix)`` and are *not* executed on Windows; the
POSIX logic tests are clearly labelled and use a fake module.
"""

from __future__ import annotations

import errno
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

_REPO_ROOT = Path(__file__).resolve().parent.parent
_SCRIPTS = _REPO_ROOT / "SCRIPTS"
sys.path.insert(0, str(_SCRIPTS))

from se_core.memory.locking import (  # noqa: E402
    DEFAULT_LOCK_TIMEOUT,
    LockAcquisitionError,
    LockError,
    LockReentranceError,
    LockReleaseError,
    LockTimeoutError,
    FileLock,
    lock_path,
    store_lock,
)

_PREFERRED_TMP = Path(os.environ.get("TEMP", tempfile.gettempdir())) / "opencode"
_CHILD_TIMEOUT = 30.0


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def _wait_for(path: Path, timeout: float) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if path.exists():
            return True
        time.sleep(0.02)
    return False


def _run_child(code: str):
    return subprocess.Popen(
        [sys.executable, "-B", "-c", code],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )


def _hold_child_code(root, ready, release, done) -> str:
    return (
        "import sys, time, pathlib\n"
        "sys.path.insert(0, %r)\n"
        "from se_core.memory.locking import FileLock\n"
        "root = %r\n"
        "ready = pathlib.Path(%r)\n"
        "release = pathlib.Path(%r)\n"
        "done = pathlib.Path(%r)\n"
        "lock = FileLock(root, timeout=10)\n"
        "lock.acquire()\n"
        "try:\n"
        "    ready.write_text('1')\n"
        "    deadline = time.time() + 30\n"
        "    while time.time() < deadline and not release.exists():\n"
        "        time.sleep(0.02)\n"
        "finally:\n"
        "    lock.release()\n"
        "done.write_text('1')\n"
    ) % (str(_SCRIPTS), str(root), str(ready), str(release), str(done))


def _sleep_child_code(root, ready) -> str:
    return (
        "import sys, time, pathlib\n"
        "sys.path.insert(0, %r)\n"
        "from se_core.memory.locking import FileLock\n"
        "root = %r\n"
        "ready = pathlib.Path(%r)\n"
        "lock = FileLock(root, timeout=10)\n"
        "lock.acquire()\n"
        "ready.write_text('1')\n"
        "time.sleep(60)\n"
    ) % (str(_SCRIPTS), str(root), str(ready))


class LockTestCase(unittest.TestCase):
    def setUp(self):
        _PREFERRED_TMP.mkdir(parents=True, exist_ok=True)
        self._tmp = tempfile.TemporaryDirectory(dir=str(_PREFERRED_TMP))
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)


# --------------------------------------------------------------------------- #
# Deterministic POSIX backend logic (fake fcntl, any host OS)
# --------------------------------------------------------------------------- #
class _FakeFcntl:
    LOCK_EX = 1
    LOCK_NB = 2
    LOCK_UN = 4

    def __init__(self, outcomes=None, always=None, unlock_error=False):
        self.outcomes = list(outcomes or [])
        self.always = always
        self.unlock_error = unlock_error
        self.calls = []

    def flock(self, fd, op):
        self.calls.append(op)
        if op == self.LOCK_UN:
            if self.unlock_error:
                raise OSError(errno.EIO, "unlock failed")
            return None
        if self.always == "block":
            raise OSError(errno.EAGAIN, "busy")
        if self.always == "error":
            raise OSError(errno.EIO, "io error")
        if self.always == "eintr":
            raise OSError(errno.EINTR, "interrupted")
        outcome = self.outcomes.pop(0) if self.outcomes else "ok"
        if outcome == "block":
            raise OSError(errno.EAGAIN, "busy")
        if outcome == "error":
            raise OSError(errno.EIO, "io error")
        if outcome == "eintr":
            raise OSError(errno.EINTR, "interrupted")
        return None


class PosixBackendLogicTests(LockTestCase):
    def _lock(self, fake, timeout=1.0):
        return FileLock(self.root, timeout=timeout, _backend="posix", _fcntl=fake)

    def test_acquire_and_release_calls_flock(self):
        fake = _FakeFcntl(always=None)
        lock = self._lock(fake)
        lock.acquire()
        self.assertTrue(lock.acquired)
        lock.release()
        self.assertFalse(lock.acquired)
        self.assertEqual(fake.calls, [fake.LOCK_EX | fake.LOCK_NB, fake.LOCK_UN])

    def test_would_block_then_succeeds(self):
        fake = _FakeFcntl(outcomes=["block", "block", "ok"])
        lock = self._lock(fake, timeout=2.0)
        lock.acquire()
        self.assertTrue(lock.acquired)
        lock.release()

    def test_timeout_when_always_busy(self):
        fake = _FakeFcntl(always="block")
        lock = self._lock(fake, timeout=0.2)
        start = time.monotonic()
        with self.assertRaises(LockTimeoutError):
            lock.acquire()
        elapsed = time.monotonic() - start
        self.assertGreaterEqual(elapsed, 0.15)
        self.assertLess(elapsed, 3.0)
        self.assertFalse(lock.acquired)

    def test_eintr_is_retried_and_deadline_preserved(self):
        fake = _FakeFcntl(outcomes=["eintr", "eintr", "ok"])
        lock = self._lock(fake, timeout=2.0)
        lock.acquire()
        self.assertTrue(lock.acquired)
        lock.release()
        # Three EX|NB attempts plus one unlock; the two EINTRs did not abort.
        self.assertEqual(
            fake.calls,
            [
                fake.LOCK_EX | fake.LOCK_NB,
                fake.LOCK_EX | fake.LOCK_NB,
                fake.LOCK_EX | fake.LOCK_NB,
                fake.LOCK_UN,
            ],
        )

    def test_eintr_forever_times_out_not_acquisition_error(self):
        fake = _FakeFcntl(always="eintr")
        lock = self._lock(fake, timeout=0.2)
        start = time.monotonic()
        with self.assertRaises(LockTimeoutError):
            lock.acquire()
        elapsed = time.monotonic() - start
        # If EINTR reset the deadline the loop would never end; the single
        # monotonic deadline must still expire.
        self.assertGreaterEqual(elapsed, 0.15)
        self.assertLess(elapsed, 3.0)
        self.assertFalse(lock.acquired)

    def test_eintr_then_non_recoverable_error_still_fails_closed(self):
        fake = _FakeFcntl(outcomes=["eintr", "error"])
        lock = self._lock(fake, timeout=2.0)
        with self.assertRaises(LockAcquisitionError):
            lock.acquire()
        self.assertFalse(lock.acquired)

    def test_non_would_block_error_is_acquisition_error(self):
        fake = _FakeFcntl(always="error")
        lock = self._lock(fake)
        with self.assertRaises(LockAcquisitionError):
            lock.acquire()

    def test_unlock_error_is_release_error(self):
        fake = _FakeFcntl(unlock_error=True)
        lock = self._lock(fake)
        lock.acquire()
        with self.assertRaises(LockReleaseError):
            lock.release()
        self.assertFalse(lock.acquired)

    def test_release_without_acquire_is_error(self):
        lock = self._lock(_FakeFcntl())
        with self.assertRaises(LockError):
            lock.release()

    def test_lock_file_persists_after_release(self):
        lock = self._lock(_FakeFcntl())
        lock.acquire()
        lock.release()
        self.assertTrue(lock_path(self.root).exists())


# --------------------------------------------------------------------------- #
# Real backend of the running OS
# --------------------------------------------------------------------------- #
class WindowsBackendTests(LockTestCase):
    @unittest.skipUnless(os.name == "nt", "Windows only")
    def test_selects_windows_backend(self):
        self.assertEqual(FileLock(self.root)._backend, "windows")

    @unittest.skipUnless(os.name == "nt", "Windows only")
    def test_real_acquire_release_and_persist(self):
        lock = FileLock(self.root, timeout=5)
        lock.acquire()
        self.assertTrue(lock.acquired)
        self.assertTrue(lock_path(self.root).exists())
        lock.release()
        self.assertFalse(lock.acquired)
        self.assertTrue(lock_path(self.root).exists())
        self.assertEqual(lock_path(self.root).stat().st_size, 0)

    @unittest.skipUnless(os.name == "nt", "Windows only")
    def test_handle_prep_failure_closes_fd_and_registry(self):
        from se_core.memory import locking as locking_module

        lock = FileLock(self.root, timeout=5)
        with mock.patch.object(
            locking_module, "_Overlapped", side_effect=RuntimeError("prep failed")
        ):
            with self.assertRaises(RuntimeError):
                lock.acquire()
        self.assertFalse(lock.acquired)
        self.assertIsNone(lock._fd)
        self.assertIsNone(lock._handle)
        self.assertIsNone(lock._overlapped)
        # No stale registration: the same store can be locked again immediately.
        with FileLock(self.root, timeout=5) as again:
            self.assertTrue(again.acquired)

    @unittest.skipUnless(os.name == "nt", "Windows only")
    def test_reacquire_after_release(self):
        for _ in range(3):
            with FileLock(self.root, timeout=5) as lock:
                self.assertTrue(lock.acquired)
        self.assertTrue(lock_path(self.root).exists())


class PosixBackendRealTests(LockTestCase):
    @unittest.skipUnless(os.name == "posix", "POSIX only")
    def test_selects_posix_backend(self):
        self.assertEqual(FileLock(self.root)._backend, "posix")

    @unittest.skipUnless(os.name == "posix", "POSIX only")
    def test_real_acquire_release_and_persist(self):
        lock = FileLock(self.root, timeout=5)
        lock.acquire()
        self.assertTrue(lock.acquired)
        self.assertTrue(lock_path(self.root).exists())
        lock.release()
        self.assertFalse(lock.acquired)
        self.assertTrue(lock_path(self.root).exists())


# --------------------------------------------------------------------------- #
# Directory creation and reentrance
# --------------------------------------------------------------------------- #
class DirectoryAndReentranceTests(LockTestCase):
    def test_creates_memory_directory_controlled(self):
        self.assertFalse((self.root / ".memory").exists())
        with FileLock(self.root, timeout=5) as lock:
            self.assertTrue((self.root / ".memory").is_dir())
            self.assertTrue(lock_path(self.root).exists())
        self.assertTrue((self.root / ".memory").is_dir())

    def test_existing_memory_directory_preserved(self):
        memory = self.root / ".memory"
        memory.mkdir()
        sentinel = memory / "keep.txt"
        sentinel.write_text("keep")
        with FileLock(self.root, timeout=5):
            pass
        self.assertEqual(sentinel.read_text(), "keep")

    def test_reentrance_same_object(self):
        lock = FileLock(self.root, timeout=5)
        lock.acquire()
        try:
            with self.assertRaises(LockReentranceError):
                lock.acquire()
        finally:
            lock.release()

    def test_reentrance_different_object_same_process(self):
        first = FileLock(self.root, timeout=5)
        first.acquire()
        try:
            with self.assertRaises(LockReentranceError):
                FileLock(self.root, timeout=5).acquire()
        finally:
            first.release()

    def test_two_distinct_stores_can_lock_concurrently(self):
        other = Path(tempfile.mkdtemp(dir=str(_PREFERRED_TMP)))
        self.addCleanup(lambda: __import__("shutil").rmtree(other, ignore_errors=True))
        with FileLock(self.root, timeout=5) as a, FileLock(other, timeout=5) as b:
            self.assertTrue(a.acquired and b.acquired)

    def test_store_lock_factory(self):
        lock = store_lock(self.root)
        self.assertIsInstance(lock, FileLock)
        self.assertEqual(lock.timeout, DEFAULT_LOCK_TIMEOUT)


# --------------------------------------------------------------------------- #
# Real multi-process contention (default backend of this OS)
# --------------------------------------------------------------------------- #
class CrossProcessTests(LockTestCase):
    def _finish(self, proc, timeout=_CHILD_TIMEOUT):
        try:
            out, err = proc.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            proc.kill()
            out, err = proc.communicate()
        return out, err

    def test_two_processes_same_lock_loser_times_out(self):
        ready = self.root / "ready"
        release = self.root / "release"
        done = self.root / "done"
        proc = _run_child(_hold_child_code(self.root, ready, release, done))
        try:
            self.assertTrue(_wait_for(ready, _CHILD_TIMEOUT), "child never acquired")
            lock = FileLock(self.root, timeout=0.5)
            with self.assertRaises(LockTimeoutError):
                lock.acquire()
            release.write_text("1")
            _out, err = self._finish(proc)
            self.assertEqual(proc.returncode, 0, err)
            with FileLock(self.root, timeout=5) as lock:
                self.assertTrue(lock.acquired)
        finally:
            if proc.poll() is None:
                proc.kill()
                self._finish(proc)

    def test_process_death_releases_kernel_lock(self):
        ready = self.root / "ready"
        proc = _run_child(_sleep_child_code(self.root, ready))
        try:
            self.assertTrue(_wait_for(ready, _CHILD_TIMEOUT), "child never acquired")
            with self.assertRaises(LockTimeoutError):
                FileLock(self.root, timeout=0.3).acquire()
            proc.kill()
            self._finish(proc, timeout=15)
            with FileLock(self.root, timeout=10) as lock:
                self.assertTrue(lock.acquired)
        finally:
            if proc.poll() is None:
                proc.kill()
                self._finish(proc)

    def test_lock_file_survives_timeout_and_death(self):
        ready = self.root / "ready"
        proc = _run_child(_sleep_child_code(self.root, ready))
        try:
            self.assertTrue(_wait_for(ready, _CHILD_TIMEOUT))
            with self.assertRaises(LockTimeoutError):
                FileLock(self.root, timeout=0.3).acquire()
            self.assertTrue(lock_path(self.root).exists())
            proc.kill()
            self._finish(proc, timeout=15)
            self.assertTrue(lock_path(self.root).exists())
        finally:
            if proc.poll() is None:
                proc.kill()
                self._finish(proc)


if __name__ == "__main__":
    unittest.main()
