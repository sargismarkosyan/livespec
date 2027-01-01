#!/usr/bin/env python3
"""Run the rule-bound tests, and refuse one that names no rule.

    python3 .github/scripts/tests.py [root]

`tests/` holds the ordinary tests this repository has — standard library
`unittest`, for the code it ships under `tools/` and the gates beside this one.
See specs/changes/0041.

Two things, in order. First the structural gate: every `test_*` method under
`tests/` is bound to a rule through `rulelib.rule()`, or to the workflow it
walks through `rulelib.workflow()` — on the method, or on the class it sits in — because a test outside a rule is an untraced test, and the
traceability gate reads those calls as claims. Then the tests themselves.

A root with no `tests/` directory is not a failure: the gates run on a fixture
that may carry none.
"""

from __future__ import annotations

import ast
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[2]
TESTS = ROOT / "tests"
SHARDS = min(8, os.cpu_count() or 2)
# Every test is discovered in each process and every nth one run there, so the suite takes as long
# as its slowest share. A shard with nothing in it exits 0 on every Python, which unittest does not.
SHARD = """
import sys, unittest
def flat(suite):
    for test in suite:
        yield from flat(test) if isinstance(test, unittest.TestSuite) else [test]
n, of = map(int, sys.argv[1:])
mine = list(flat(unittest.defaultTestLoader.discover("tests", top_level_dir=".")))[n::of]
sys.exit(not unittest.TextTestRunner().run(unittest.TestSuite(mine)).wasSuccessful())
"""


def bound(decorators: list[ast.expr]) -> bool:
    for node in decorators:
        call = node if isinstance(node, ast.Call) else None
        if call is not None and getattr(call.func, "id", getattr(call.func, "attr", "")) in ("rule", "workflow"):
            return True
    return False


def counted_tests(path: Path) -> int:
    """How many tests the tree holds in this file: every `test_*` method in a
    class, and every module-level `test_*` function. The runner is held to at
    least this many. See specs/changes/0051."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    held = 0
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            held += sum(1 for item in node.body if isinstance(item, ast.FunctionDef) and item.name.startswith("test_"))
        elif isinstance(node, ast.FunctionDef) and node.col_offset == 0 and node.name.startswith("test_"):
            held += 1
    return held


def unbound_tests(path: Path) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    loose: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            class_bound = bound(node.decorator_list)
            for item in node.body:
                if isinstance(item, ast.FunctionDef) and item.name.startswith("test_") and not (class_bound or bound(item.decorator_list)):
                    loose.append(f"{node.name}.{item.name}")
        elif isinstance(node, ast.FunctionDef) and node.name.startswith("test_") and node.col_offset == 0 and not bound(node.decorator_list):
            loose.append(node.name)
    return loose


def main() -> int:
    if not TESTS.exists():
        print("• no tests/ here — nothing to run")
        return 0
    files = sorted(TESTS.rglob("test_*.py"))
    problems: list[str] = []
    for path in files:
        for name in unbound_tests(path):
            problems.append(f"{path.relative_to(ROOT)}: {name} names no rule — wrap it in @rule('<id>'), or move it out of tests/")
    if problems:
        print("\n✘ tests outside any rule:\n", file=sys.stderr)
        for problem in problems:
            print(f"  ✘ {problem}", file=sys.stderr)
        return 1
    with ThreadPoolExecutor() as pool:
        runs = list(pool.map(lambda n: subprocess.run(
            [sys.executable, "-c", SHARD, str(n), str(SHARDS)], cwd=ROOT, capture_output=True, text=True), range(SHARDS)))
    if any(run.returncode for run in runs):
        print("\n✘ the tests are red:\n", file=sys.stderr)
        for run in runs:
            if run.returncode:
                print("\n".join(run.stderr.strip().splitlines()[-40:]), file=sys.stderr)
        return 1
    # A test that did not run claims nothing. The runner says how many it ran;
    # the tree says how many there are; fewer is a test nobody saw fail — a
    # class that is not a TestCase, a file the discovery pattern misses, a run
    # that stopped early. More is inheritance or generation, and not a failure.
    ran = sum(int(n) for run in runs for n in re.findall(r"^Ran (\d+) tests?", run.stderr, re.MULTILINE))
    held = sum(counted_tests(path) for path in files)
    if ran < held:
        print(
            f"\n✘ the tree holds {held} test(s) and the runner ran {ran}; a test that did not run claims nothing — "
            "a class that is not a TestCase, a file the discovery pattern misses, or a run that stopped early\n",
            file=sys.stderr,
        )
        return 1
    print(f"✔ tests: {len(files)} file(s), every test bound to a rule, {ran} run of {held} held — OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
