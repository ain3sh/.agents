import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

SCRIPT = (
    Path(__file__).resolve().parents[2]
    / "skills/linear-triage-cleanup/scripts/coverage.py"
)


class CoverageTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "matches").write_text("APP-103\nAPP-101\nAPP-102\nAPP-104\n")
        (self.root / "excluded").write_text("APP-102\n")

    def run_tool(self, *args):
        return subprocess.run(
            [sys.executable, SCRIPT, "matches", "excluded", *args],
            cwd=self.root,
            check=False,
            text=True,
            capture_output=True,
        )

    def test_disjoint_buckets_cover_only_eligible_issues(self):
        for workers in (1, 2, 8):
            with self.subTest(workers=workers):
                result = self.run_tool("--workers", str(workers))
                self.assertEqual(result.returncode, 0, result.stderr)
                buckets = [json.loads(row) for row in result.stdout.splitlines()]
                self.assertEqual(len(buckets), min(workers, 3))
                self.assertTrue(all(buckets))
                self.assertCountEqual(
                    [key for bucket in buckets for key in bucket],
                    ["APP-101", "APP-103", "APP-104"],
                )

    def test_no_work_when_everything_is_protected(self):
        (self.root / "excluded").write_bytes((self.root / "matches").read_bytes())
        result = self.run_tool("--workers", "2")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "")

    def test_reconcile_findings_by_identity_not_count(self):
        for last, error in [
            ("APP-103", None),
            ("APP-101", "repeated ID APP-101"),
            ("APP-102", "unexpected: ['APP-102']"),
            ("", "missing: ['APP-103']"),
        ]:
            with self.subTest(last=last):
                (self.root / "reviewed").write_text(f"APP-104\nAPP-101\n{last}")
                result = self.run_tool("--check", "reviewed")
                if error:
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn(error, result.stderr)
                else:
                    self.assertEqual(result.returncode, 0, result.stderr)

    def test_reject_bad_inputs_before_dispatch(self):
        for matches, workers, error in [
            ("APP-102\nAPP-102", "2", "repeated ID"),
            ("APP-102\n\nAPP-101", "2", "expected one ID"),
            ("APP-105", "2", "outside snapshot"),
            ("APP-101\nAPP-102", "0", "worker count must be positive"),
        ]:
            with self.subTest(matches=matches, workers=workers):
                (self.root / "matches").write_text(matches)
                result = self.run_tool("--workers", workers)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(error, result.stderr)
                self.assertEqual(result.stdout, "")
