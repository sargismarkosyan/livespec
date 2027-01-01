#!/usr/bin/env python3
"""Verification — the one command that means everything passes.

    repository checks      what only this repo knows about itself (checks.py)
    traceability           gate 1: rules <-> tests, features -> workflows
    unit tests             the code under tools/ and the gates, each test naming its rule
    gate fault injection   every gate broken on purpose, to prove they fire

CI, the pre-push hook and a person all run this same command. A longer list in
CI than a person can run locally is how a required check turns into something
nobody can reproduce.

It says nothing about whether a skill's prose works on a model. A release that
changes a skill is tried by hand first; CONTRIBUTING.md says how.

Exit 0 green, 1 something is broken.

Run: python3 .github/scripts/verify.py
"""

from __future__ import annotations

import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
SHIPPED = SCRIPTS.parents[1] / "tools"  # gate.py is the one repositories copy in

# Output is not swallowed: the traceability matrix and the map are worth reading
# on a green run, and a gate whose output nobody ever sees is one nobody checks.
GATES = [
    ("repository checks", "checks.py"),
    ("traceability", "gate.py"),
    ("unit tests", "tests.py"),
    ("gate fault injection", "inject.py"),
]


def main() -> int:
    failed: list[str] = []
    # No gate reads what another writes, so they run side by side; each one's
    # output is printed whole, in the order above.
    with ThreadPoolExecutor() as pool:
        runs = pool.map(lambda gate: subprocess.run(
            [sys.executable, str(next(d / gate[1] for d in (SCRIPTS, SHIPPED) if (d / gate[1]).is_file()))], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True), GATES)
        for (name, _), run in zip(GATES, runs):
            print(f"\n── {name} " + "─" * (56 - len(name)))
            print(run.stdout, end="", flush=True)
            if run.returncode != 0:
                failed.append(name)

    print()
    if failed:
        print(f"✘ verification failed: {', '.join(failed)}", file=sys.stderr)
        return 1
    print(f"✔ verification green — {len(GATES)} gates, all fired against injected faults")
    return 0


if __name__ == "__main__":
    sys.exit(main())
