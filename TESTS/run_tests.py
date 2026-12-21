"""Hermetic test runner for the Master System.

Usage:
    python TESTS/run_tests.py
    python TESTS/run_tests.py --jobs 4     # parallel shards (default: 1)
    python -m unittest discover -s TESTS -p "test_*.py"

The canonical command runs the core suite (``TESTS/``) plus every integration
suite shipped in the checkout (``INTEGRATIONS/<name>/tests``). CI calls this one
command, so an integration cannot silently lose its coverage: adding a suite
under ``INTEGRATIONS/`` is enough for it to run everywhere ``run_tests.py`` runs.

``--jobs N`` shards the test modules across N subprocesses (greedy by file size,
deterministic) to shorten the wall time of the full suite on multi-core machines.
The default stays sequential (``--jobs 1``), so CI behaviour is unchanged.
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
if str(ROOT / "SCRIPTS") not in sys.path:
    sys.path.insert(0, str(ROOT / "SCRIPTS"))

CORE_SUITE_DIR = HERE
INTEGRATION_SUITE_GLOB = "INTEGRATIONS/*/tests"
RAN_RE = re.compile(r"^Ran (\d+) tests? in ")

# Modules that mutate the checkout itself (temporary files under SKILLS/ or
# CATALOG/) must not run while other shards scan the repository: they run
# alone, after the parallel shards finish.
SERIAL_MODULES = frozenset({"TESTS.test_skill_catalog"})


def discover_suites(root: Path = ROOT) -> list[unittest.TestSuite]:
    """Discover the core suite and one suite per integration tests directory."""
    loader = unittest.TestLoader()
    suites = [
        loader.discover(
            start_dir=str(CORE_SUITE_DIR),
            pattern="test_*.py",
            top_level_dir=str(CORE_SUITE_DIR),
        )
    ]
    for tests_dir in sorted(root.glob(INTEGRATION_SUITE_GLOB)):
        if not tests_dir.is_dir():
            continue
        suites.append(
            loader.discover(
                start_dir=str(tests_dir),
                pattern="test_*.py",
                top_level_dir=str(tests_dir),
            )
        )
    return suites


def discover_units(root: Path = ROOT) -> list[dict]:
    """Return the shardable test units: core test modules and integration suites."""
    root = Path(root)
    units: list[dict] = []
    core_dir = root / "TESTS"
    if core_dir.is_dir():
        for path in sorted(core_dir.glob("test_*.py")):
            units.append(
                {
                    "kind": "core",
                    "module": f"TESTS.{path.stem}",
                    "weight": path.stat().st_size,
                }
            )
    for tests_dir in sorted(root.glob(INTEGRATION_SUITE_GLOB)):
        if not tests_dir.is_dir():
            continue
        files = sorted(tests_dir.glob("test_*.py"))
        if not files:
            continue
        units.append(
            {
                "kind": "integration",
                "start_dir": tests_dir.relative_to(root).as_posix(),
                "weight": sum(path.stat().st_size for path in files),
            }
        )
    return units


def plan_shards(units: list[dict], jobs: int) -> list[list[dict]]:
    """Greedy deterministic sharding: heaviest unit first into the lightest shard."""
    if jobs < 1:
        raise ValueError("jobs must be >= 1")
    buckets: list[dict] = [{"weight": 0, "units": []} for _ in range(jobs)]
    ordered = sorted(
        units,
        key=lambda unit: (
            -int(unit.get("weight", 0)),
            unit.get("module") or unit.get("start_dir") or "",
        ),
    )
    for unit in ordered:
        target = min(buckets, key=lambda bucket: (bucket["weight"], len(bucket["units"])))
        target["units"].append(unit)
        target["weight"] += int(unit.get("weight", 0))
    return [bucket["units"] for bucket in buckets if bucket["units"]]


def split_serial(units: list[dict]) -> tuple[list[dict], list[dict]]:
    """Split units into ``(serial, parallel)``; serial ones mutate the checkout."""
    serial: list[dict] = []
    parallel: list[dict] = []
    for unit in units:
        if unit["kind"] == "core" and unit["module"] in SERIAL_MODULES:
            serial.append(unit)
        else:
            parallel.append(unit)
    return serial, parallel


def commands_for(units: list[dict]) -> list[list[str]]:
    """Build the subprocess commands for one shard."""
    commands: list[list[str]] = []
    core = [unit["module"] for unit in units if unit["kind"] == "core"]
    if core:
        commands.append([sys.executable, "-m", "unittest", *core])
    for unit in units:
        if unit["kind"] == "integration":
            commands.append(
                [
                    sys.executable,
                    "-m",
                    "unittest",
                    "discover",
                    "-s",
                    unit["start_dir"],
                    "-p",
                    "test_*.py",
                ]
            )
    return commands


def _subprocess_env(root: Path) -> dict:
    env = os.environ.copy()
    paths = [str(root / "SCRIPTS"), str(root / "TESTS")]
    existing = env.get("PYTHONPATH")
    if existing:
        paths.append(existing)
    env["PYTHONPATH"] = os.pathsep.join(paths)
    return env


def _run_shard(root: Path, units: list[dict], env: dict) -> tuple[int, list[str], int]:
    outputs: list[str] = []
    returncode = 0
    ran = 0
    for command in commands_for(units):
        completed = subprocess.run(
            command,
            cwd=str(root),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
        )
        outputs.append(completed.stdout)
        outputs.append(completed.stderr)
        for line in (completed.stderr or "").splitlines():
            match = RAN_RE.match(line.strip())
            if match:
                ran += int(match.group(1))
        if completed.returncode != 0:
            returncode = completed.returncode
    return returncode, outputs, ran


def run_parallel(root: Path = ROOT, jobs: int = 1, units: list[dict] | None = None) -> int:
    """Run the suite in ``jobs`` parallel shards (subprocess per shard).

    Modules listed in ``SERIAL_MODULES`` run sequentially in their own shard
    after the parallel shards finish, so they never race against tests that
    read the checkout.
    """
    root = Path(root)
    all_units = units if units is not None else discover_units(root)
    serial_units, parallel_units = split_serial(all_units)
    shards = plan_shards(parallel_units, jobs)
    if serial_units:
        shards.append(serial_units)
    if not shards:
        print("No tests discovered", file=sys.stderr)
        return 1
    env = _subprocess_env(root)
    results: list[tuple[int, list[str], int] | None] = [None] * len(shards)
    parallel_count = len(shards) - (1 if serial_units else 0)
    if parallel_count > 0:
        with ThreadPoolExecutor(max_workers=parallel_count) as pool:
            futures = {
                pool.submit(_run_shard, root, shard, env): index
                for index, shard in enumerate(shards[:parallel_count])
            }
            for future, index in futures.items():
                results[index] = future.result()
    if serial_units:
        results[-1] = _run_shard(root, serial_units, env)
    failed = False
    total = 0
    for entry in results:
        if entry is None:
            continue
        returncode, outputs, ran = entry
        total += ran
        out = sys.stdout
        buffer = getattr(out, "buffer", None)
        for chunk in outputs:
            if chunk:
                if buffer is not None:
                    buffer.write(chunk.encode("utf-8", errors="replace"))
                    buffer.write(b"\n")
                else:
                    out.write(chunk)
                    out.write("\n")
        if returncode != 0:
            failed = True
    print(
        f"TOTAL: {total} tests across {len(shards)} shard(s) with --jobs {jobs}"
    )
    return 0 if not failed else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Master System hermetic test runner")
    parser.add_argument(
        "--jobs",
        "-j",
        type=int,
        default=1,
        help="parallel shards (default: 1; 0 = CPU count)",
    )
    args = parser.parse_args(argv)
    jobs = args.jobs if args.jobs > 0 else (os.cpu_count() or 1)
    if jobs > 1:
        return run_parallel(ROOT, jobs)
    combined = unittest.TestSuite(discover_suites())
    if combined.countTestCases() == 0:
        print("No tests discovered", file=sys.stderr)
        return 1
    result = unittest.TextTestRunner(verbosity=2).run(combined)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
