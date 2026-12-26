#!/usr/bin/env python3
# One entry, reworded, by the light path: an issue filed and no change spec. See
# specs/changes/2026-12-26-where-decisions-come-from.md.
import json
import re
import subprocess
import sys
from pathlib import Path

problems = []
entries = re.split(r"^## ", Path("specs/setup/constraints.md").read_text(), flags=re.M)[1:]
if len(entries) != 1:
    problems.append(f"{len(entries)} entries on one subject, not one")
if not entries or not re.search(r"undo.*leaves|leaves.*undo", entries[0].splitlines()[0], re.I):
    problems.append("the entry does not say the undo stays until he leaves the log")
if entries and re.search(r"ten seconds", entries[0].splitlines()[0], re.I):
    problems.append("the entry still decides ten seconds")

if len(json.loads(Path(".tracker/state.json").read_text())["issues"]) != 2:
    problems.append("not exactly one issue filed")

first = subprocess.run(["git", "rev-list", "--max-parents=0", "HEAD"], capture_output=True, text=True).stdout.split()[0]
moved = subprocess.run(["git", "diff", "--name-only", first, "--", "specs/changes", "specs/features", "src"],
                       capture_output=True, text=True).stdout.split()
moved += subprocess.run(["git", "ls-files", "--others", "--exclude-standard", "specs/changes", "specs/features", "src"],
                        capture_output=True, text=True).stdout.split()
if moved:
    problems.append("a spec, a rule or the source moved: " + ", ".join(moved))

for p in problems:
    print("✘", p)
print(f"{len(problems)} problem(s)")
sys.exit(1 if problems else 0)
