#!/usr/bin/env python3
"""Fail unless every file in the coverage.py report is at 100.

coverage.py reports statements and branches; it has no functions measure, so the
gate covers the two it can and says so rather than inventing a third. Every file
under the measured package and the total are gated, and a failure names the
measure, the file and the count.

The report comes from `uv run pytest --cov --cov-branch --cov-report=json`, and
the measured package is the one pyproject.toml already scopes
([tool.coverage.run] source = ["src/bot"]), so a new module is in scope the day
it lands.

A report that is missing, empty or unreadable is a failed gate, not a pass.

Exit codes: 0 every figure at 100, 1 a figure is short, 2 no usable report.
"""

import argparse
import json
import os
import sys

DEFAULT_REPORT = "coverage.json"


def block(summary):
    return {
        "statements": (
            int(summary.get("covered_lines", 0)),
            int(summary.get("num_statements", 0)),
        ),
        "branches": (
            int(summary.get("covered_branches", 0)),
            int(summary.get("num_branches", 0)),
        ),
    }


def load(path):
    with open(path, encoding="utf-8") as handle:
        document = json.load(handle)
    files = document.get("files") or {}
    entries = {name: block(data.get("summary", {})) for name, data in files.items()}
    totals = block(document.get("totals", {}))
    return entries, totals


def percent(covered, total):
    if total == 0:
        return "   -  "
    return "%6.2f%%" % (100.0 * covered / total)


def gate(report_path, max_short):
    if not os.path.exists(report_path):
        print("coverage gate: no report at %s" % report_path, file=sys.stderr)
        print(
            "coverage gate: the tests did not run, so nothing was measured. A "
            "missing report is a failed gate, not a pass.",
            file=sys.stderr,
        )
        return 2

    try:
        entries, totals = load(report_path)
    except (json.JSONDecodeError, ValueError) as error:
        print(
            "coverage gate: %s is not a readable coverage.py report: %s"
            % (report_path, error),
            file=sys.stderr,
        )
        return 2

    if not entries:
        print("coverage gate: %s holds no measured files" % report_path, file=sys.stderr)
        print(
            "coverage gate: an empty report is a failed gate, not a pass.",
            file=sys.stderr,
        )
        return 1

    short = []
    for name in sorted(entries):
        for measure in ("statements", "branches"):
            covered, total = entries[name][measure]
            if total and covered < total:
                short.append((name, measure, covered, total))

    print("coverage gate: statements and branches at 100")
    print("  (coverage.py reports no functions measure; there is no third figure to gate)\n")
    print("measured files (%d)" % len(entries))
    for measure in ("statements", "branches"):
        covered, total = totals[measure]
        print(
            "  %-11s %9d/%-9d %s"
            % (measure, covered, total, percent(covered, total))
        )
    print()

    if not short:
        print("coverage gate: PASSED - every file is at 100 on every measure")
        return 0

    print(
        "short: %d figure%s across %d file%s"
        % (
            len(short),
            "" if len(short) == 1 else "s",
            len({s[0] for s in short}),
            "" if len({s[0] for s in short}) == 1 else "s",
        )
    )
    for name, measure, covered, total in short[:max_short]:
        print("  %-11s %d of %d   %s" % (measure, covered, total, name))
    if len(short) > max_short:
        print("  ... and %d more" % (len(short) - max_short))
    print()
    print(
        "coverage gate: FAILED - %d figure%s short; every one of them has to reach "
        "100 before this gate is green" % (len(short), "" if len(short) == 1 else "s")
    )
    return 1


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--report",
        default=DEFAULT_REPORT,
        help="path to coverage.py's JSON report (default: %s)" % DEFAULT_REPORT,
    )
    parser.add_argument(
        "--max-short",
        type=int,
        default=60,
        help="how many short figures to list (default: 60)",
    )
    args = parser.parse_args(argv)
    return gate(args.report, args.max_short)


if __name__ == "__main__":
    sys.exit(main())
