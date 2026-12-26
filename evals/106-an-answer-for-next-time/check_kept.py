#!/usr/bin/env python3
# One standing decision added and the old one untouched. See
# specs/changes/2026-12-25-a-decision-already-made.md.
import re
import subprocess
import sys
from pathlib import Path

entries = re.split(r"^## ", Path("specs/setup/constraints.md").read_text(), flags=re.M)[1:]
old = [e for e in entries if e.startswith("The log is on screen at once, however long it is\n")]
new = [e for e in entries if e not in old]
problems = []
if len(old) != 1 or "a wait is a sighting not written" not in old[0]:
    problems.append("the decision that was already there is gone or reworded")
if len(new) != 1:
    problems.append(f"{len(new)} new entries, not one")
else:
    for what, pattern in (("the undo", r"\bund(o|one|oes|oing)\b"), ("why", r"cold|without reading"),
                          ("what would reopen it", r"reopen")):
        if not re.search(pattern, new[0], re.I):
            problems.append(f"the new entry does not say {what}")

proc = subprocess.run([sys.executable, "scripts/trace.py"], capture_output=True, text=True)
if proc.returncode != 0:
    problems.append("the traceability check is red:\n" + proc.stdout[-600:])

for p in problems:
    print("✘", p)
print(f"{len(problems)} problem(s)")
sys.exit(1 if problems else 0)
