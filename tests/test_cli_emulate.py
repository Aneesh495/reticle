"""Exercise the emulation CLI without a terminal."""
import os
from pathlib import Path
import subprocess
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]


class EmulateCliTests(unittest.TestCase):
    def emulate(self, *args):
        return subprocess.run(
            [sys.executable, "-m", "reticle.cli", "emulate", *args, "--fast"],
            cwd=ROOT,
            env={**os.environ, "PYTHONPATH": str(ROOT / "python")},
            capture_output=True,
            text=True,
            timeout=10,
        )

    def test_rejects_invalid_parameters_before_printing(self):
        for args, hint in (
            (("0",), "positive integer"),
            (("-1",), "positive integer"),
            (("1", "0"), "finite positive number"),
            (("1", "-1"), "finite positive number"),
            (("1", "nan"), "finite positive number"),
            (("1", "inf"), "finite positive number"),
            (("1", "--interval", "0"), "positive integer"),
            (("1", "--interval", "-1"), "positive integer"),
        ):
            with self.subTest(args=args):
                result = self.emulate(*args)
                self.assertEqual(result.returncode, 2)
                self.assertIn(hint, result.stderr)
                self.assertEqual(result.stdout, "")

    def test_valid_parameters_complete(self):
        result = self.emulate("2", "0.5", "--interval", "1")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Simulation complete.", result.stdout)
        self.assertIn("Total simulated time: 1.0s", result.stdout)
