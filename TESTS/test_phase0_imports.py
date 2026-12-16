"""P0-13 / runtime isolation regression: imports must not require httpx."""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import support  # noqa: E402


class OptionalDependencyImportTests(unittest.TestCase):
    def test_runtimes_import_without_httpx(self):
        scripts_dir = str(support.SCRIPTS_DIR).replace("\\", "/")
        code = (
            "import builtins, sys\n"
            "real_import = builtins.__import__\n"
            "def blocked(name, *args, **kwargs):\n"
            "    if name == 'httpx' or name.startswith('httpx.'):\n"
            "        raise ImportError('httpx blocked for test')\n"
            "    return real_import(name, *args, **kwargs)\n"
            "builtins.__import__ = blocked\n"
            f"sys.path.insert(0, {scripts_dir!r})\n"
            "import se_core.runtimes\n"
            "print('IMPORT_OK')\n"
        )
        proc = subprocess.run(
            [sys.executable, "-c", code],
            capture_output=True,
            text=True,
            timeout=60,
        )
        self.assertIn("IMPORT_OK", proc.stdout, proc.stderr)
        self.assertEqual(proc.returncode, 0, proc.stderr)


if __name__ == "__main__":
    unittest.main()
