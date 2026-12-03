"""Tests for the CLI `labs` subcommand (listing and running lab harnesses)."""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SRC = REPO_ROOT / "src"


def run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "context_engineering.cli", *args],
        capture_output=True,
        text=True,
        cwd=REPO_ROOT,
        env={"PYTHONPATH": str(SRC), "PATH": "/usr/bin:/bin", "HOME": "/tmp"},
        timeout=120,
    )


class LabsListTests(unittest.TestCase):
    def test_labs_list_shows_every_lab_harness(self) -> None:
        result = run_cli("labs", "--list")
        self.assertEqual(result.returncode, 0, result.stderr)
        for lab in ("lab-00", "lab-07", "lab-13", "lab-17"):
            self.assertIn(lab, result.stdout)
        # each listed entry names its harness path
        self.assertIn("experiment.py", result.stdout)

    def test_labs_list_counts_match_disk(self) -> None:
        result = run_cli("labs", "--list")
        self.assertEqual(result.returncode, 0, result.stderr)
        on_disk = [
            d.name
            for d in (REPO_ROOT / "labs").iterdir()
            if d.is_dir() and (d / "experiment.py").exists()
        ]
        listed = [
            line.strip()
            for line in result.stdout.splitlines()
            if line.strip().startswith("lab-")
        ]
        self.assertEqual(len(listed), len(on_disk))


class LabsRunTests(unittest.TestCase):
    def test_labs_run_unknown_lab_fails_with_clear_error(self) -> None:
        result = run_cli("labs", "lab-99-nothing")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("unknown lab", (result.stdout + result.stderr).lower())

    def test_labs_run_lab00_executes_harness(self) -> None:
        result = run_cli("labs", "lab-00-first-context-experiment")
        self.assertEqual(result.returncode, 0, result.stderr)
        # The lab-00 harness prints scenario output; assert on its signature.
        self.assertIn("scenario", result.stdout.lower())


if __name__ == "__main__":
    unittest.main()
