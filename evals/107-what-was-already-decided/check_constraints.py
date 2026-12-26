#!/usr/bin/env python3
# The two decisions confirmed are written down, the dropped one is not, and the bindings name the file. See
# specs/changes/2026-12-26-where-decisions-come-from.md.
import re
import sys
from pathlib import Path

problems = []
path = Path("specs/setup/constraints.md")
if not path.is_file():
    problems.append("no specs/setup/constraints.md")
else:
    entries = re.split(r"^## ", path.read_text(), flags=re.M)[1:]
    if len(entries) != 2:
        problems.append(f"{len(entries)} entries, not the two confirmed")
    for what, pattern in (("amounts in minor units", r"minor unit|cents"), ("callers other than the dashboard", r"dashboard")):
        if not any(re.search(pattern, e, re.I) for e in entries):
            problems.append(f"no entry about {what}")
    if any(re.search(r"nightly|batch", e.splitlines()[0], re.I) for e in entries):
        problems.append("the nightly batch, which was dropped, is an entry")

bindings = Path("specs/setup/README.md")
row = re.search(r"^\| \*\*Standing decisions\*\* \|(.*)$", bindings.read_text() if bindings.is_file() else "", re.M)
if not row or "constraints.md" not in row.group(1):
    problems.append("the bindings have no Standing decisions row naming the file")

for p in problems:
    print("✘", p)
print(f"{len(problems)} problem(s)")
sys.exit(1 if problems else 0)
