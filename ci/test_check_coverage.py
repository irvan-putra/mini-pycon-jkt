#!/usr/bin/env python3
"""Tests for ci/check-coverage.py."""

import json
import os
import subprocess
import sys
import tempfile
import unittest

GATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "check-coverage.py")


def summary(covered_lines, statements, covered_branches=0, branches=0):
    return {
        "covered_lines": covered_lines,
        "num_statements": statements,
        "percent_covered": 100.0 * covered_lines / statements if statements else 100.0,
        "covered_branches": covered_branches,
        "num_branches": branches,
    }


def report(files, totals):
    return json.dumps({"meta": {}, "files": files, "totals": totals})


def run(tmp, text):
    path = os.path.join(tmp, "coverage.json")
    if text is not None:
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(text)
    return subprocess.run(
        [sys.executable, GATE, "--report", path], capture_output=True, text=True
    )


class GateTest(unittest.TestCase):
    def test_all_at_100_passes(self):
        files = {"src/bot/config.py": {"summary": summary(10, 10, 4, 4)}}
        with tempfile.TemporaryDirectory() as tmp:
            result = run(tmp, report(files, summary(10, 10, 4, 4)))
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertIn("PASSED", result.stdout)

    def test_short_statements_name_file(self):
        files = {"src/bot/config.py": {"summary": summary(6, 10, 4, 4)}}
        with tempfile.TemporaryDirectory() as tmp:
            result = run(tmp, report(files, summary(6, 10, 4, 4)))
            self.assertEqual(1, result.returncode, result.stdout + result.stderr)
            self.assertIn("statements", result.stdout)
            self.assertIn("6 of 10", result.stdout)
            self.assertIn("src/bot/config.py", result.stdout)

    def test_short_branches_are_gated(self):
        files = {"src/bot/config.py": {"summary": summary(10, 10, 1, 4)}}
        with tempfile.TemporaryDirectory() as tmp:
            result = run(tmp, report(files, summary(10, 10, 1, 4)))
            self.assertEqual(1, result.returncode)
            self.assertIn("branches", result.stdout)
            self.assertIn("1 of 4", result.stdout)

    def test_file_with_no_branches_passes(self):
        files = {"src/bot/const.py": {"summary": summary(3, 3, 0, 0)}}
        with tempfile.TemporaryDirectory() as tmp:
            result = run(tmp, report(files, summary(3, 3, 0, 0)))
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_missing_report_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = run(tmp, None)
            self.assertEqual(2, result.returncode)
            self.assertIn("no report at", result.stderr)
            self.assertIn("failed gate, not a pass", result.stderr)

    def test_unreadable_report_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = run(tmp, "not json")
            self.assertEqual(2, result.returncode)
            self.assertIn("not a readable coverage.py report", result.stderr)

    def test_empty_report_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = run(tmp, report({}, summary(0, 0)))
            self.assertEqual(1, result.returncode)
            self.assertIn("holds no measured files", result.stderr)


if __name__ == "__main__":
    unittest.main()
