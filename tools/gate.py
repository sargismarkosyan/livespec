#!/usr/bin/env python3
"""The gate a repository copies in: every rule has a test, and the specs hold together.

    python3 gate.py                     # read the specs and the tests, run the tests, measure coverage
    python3 gate.py --spec              # only the reading: fast, runs nothing
    python3 gate.py --json              # the counts, for a report
    python3 gate.py --page product.html # what is built, and why, as one page to read
    python3 gate.py --promised          # only `promised` below, beside a gate of your own
    python3 gate.py --prove             # break a copy of this repository on purpose, once per fault
    python3 gate.py --prove --with "npm run trace"   # the same faults, against a gate of your own

An optional first argument is the repository; the folder it runs in otherwise.

It is one file with nothing to install, so CI runs the copy in the repository and
never a plugin's. Do not edit the copy: upgrading is replacing it. What differs
between repositories is in `specs/setup/gate.json`, every key optional:

    tests     globs of the files that hold tests            ["tests/**/*"]
    claim     how a test names its rule or workflow: a `pattern` with the groups
              `kind` and `id`, and an `example` of it with {kind} and {id}
    skip      how a test is marked not to run: a `pattern`, and an `example` line
    doubles   a boundary's name -> the pattern of a double standing in for it
    recorded_days   how old a recorded reply may be          90
    run       {"command", "ran": pattern of the count the runner prints,
               "test": pattern of one test in a file} - fewer ran than exist fails
    coverage  {"command"} - it fails by itself under the repository's thresholds
    promised  {"command": runs only the tests that claim a rule, with coverage,
               "report": where that leaves an lcov report, one glob or several,
               "at_least": the percent of the product they must reach} - a line this
              change adds that they do not reach fails, and at_least never goes down.
              100 asks it of everything from the first day. "base" names the branch to
              compare with, where that is not the pull request's own or the remote's default

Exit 0 green, 1 red, 2 a settings file it cannot read.
"""

from __future__ import annotations

import fnmatch
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import date
from pathlib import Path

BINDINGS = "specs/setup/README.md"
SETTINGS = "specs/setup/gate.json"
DEFAULTS = {
    "tests": ["tests/**/*"],
    "claim": {"pattern": r"\b(?P<kind>rule|workflow)\(\s*['\"](?P<id>[a-z0-9]+(?:-[a-z0-9]+)*)['\"]", "example": '{kind}("{id}")'},
    "skip": {"pattern": r"\.(?:skip|only|todo|fails)\b|@(?:\w+\.)*(?:skip\w*|expectedFailure|Disabled|Ignore)\b", "example": 'it.skip("x")'},
    "doubles": {},
    "recorded_days": 90,
}

NS_TAG = re.compile(r"@(feature|rule|workflow|persona|journey|phase|crosses):([A-Za-z0-9][A-Za-z0-9._-]*)")
FLAG = re.compile(r"@(planned|retired)\b")
# @uses:<feature-id> is opt-in and one-way, on the Feature: line.
USES_TAG = re.compile(r"@uses:([A-Za-z0-9][A-Za-z0-9._-]*)")
BOUNDARY = re.compile(r"^\|\s*`boundary:([a-z0-9][a-z0-9-]*)`\s*\|(.*)\|\s*$", re.M)
# Soft limits: small per-component files are the point, and a hard cap on them
# is not. Past these, add a file rather than grow one.
MAX_FEATURE_LINES = 120
MAX_RULES_PER_FEATURE = 6
MAX_LOOP_STEPS = 8
# The one number the method carries: see method/claude-md.md, Length.
MAX_CONTEXT_FILE_LINES = 200
CONTEXT_FILE_NAMES = ("AGENTS.override.md", "AGENTS.md", "CLAUDE.md")
CONTEXT_ROW = re.compile(r"^\|\s*\*\*Context file\*\*\s*\|(.*)\|\s*$", re.IGNORECASE)
CEILING_ROW = re.compile(r"^\|\s*\*\*(?:Context file|CLAUDE\.md) ceiling\*\*\s*\|(.*)\|\s*$", re.IGNORECASE)
FENCE = re.compile(r"^\s*(```|~~~)")
ORDERED = re.compile(r"^\s*(\d+)\.\s")
LINK_TARGET = re.compile(r"\]\((?!https?:|#|mailto:)([^)\s]+)\)")
CEILINGS_ROW = re.compile(r"^\|\s*\*\*Ceilings\*\*\s*\|(.*)\|\s*$", re.IGNORECASE)
CEILING_ENTRY = re.compile(r"`([^`\n]+)`\s*(\d[\d,]*)\s*lines")
MAP_HEADING = re.compile(r"^##\s+The map\s*$", re.IGNORECASE)


def uses_of(lines: list[str]) -> list[str]:
    return [value for line in lines for value in USES_TAG.findall(line)]


def tags_of(lines: list[str]) -> tuple[dict[str, list[str]], set[str]]:
    """Namespaced ids and bare flags from a run of tag lines."""
    ids: dict[str, list[str]] = {}
    flags: set[str] = set()
    for line in lines:
        for namespace, value in NS_TAG.findall(line):
            ids.setdefault(namespace, []).append(value)
        flags.update(FLAG.findall(line))
    return ids, flags


def parse_gherkin(path: Path, rel, fail) -> dict:
    """One Gherkin file, read for its tags and its shape."""
    lines = path.read_text(encoding="utf-8").splitlines()
    doc = {
        "path": path,
        "lines": len(lines),
        "ids": {},
        "flags": set(),
        "name": "",
        "features": 0,
        "rules": [],
        "loose_examples": 0,
        "uses": [],
    }
    pending: list[str] = []
    current: dict | None = None
    for number, raw in enumerate(lines, 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("@"):
            pending.append(line)
            continue
        if line.startswith("Feature:"):
            doc["features"] += 1
            doc["ids"], doc["flags"] = tags_of(pending)
            doc["uses"] = uses_of(pending)
            doc["name"] = line[len("Feature:") :].strip()
            if not doc["name"]:
                fail(rel(path), f"line {number}: the Feature: line has no name")
            current = None
        elif line.startswith("Rule:"):
            ids, flags = tags_of(pending)
            name = line[len("Rule:") :].strip()
            if not name:
                fail(rel(path), f"line {number}: the Rule: line has no name")
            current = {
                "id": (ids.get("rule") or [None])[0],
                "name": name,
                "planned": "planned" in flags,
                "crosses": ids.get("crosses", []),
                "uses": uses_of(pending),
                "examples": 0,
                "line": number,
            }
            doc["rules"].append(current)
        elif line.startswith(("Example:", "Scenario:", "Scenario Outline:")):
            if not line.split(":", 1)[1].strip():
                fail(rel(path), f"line {number}: the {line.split(':')[0]}: line has no name")
            if current is None:
                doc["loose_examples"] += 1
            else:
                current["examples"] += 1
        else:
            continue
        pending = []
    return doc


def parse_markdown_tags(path: Path) -> tuple[dict[str, list[str]], set[str]]:
    """A persona or journey declares itself on its first non-empty line."""
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            return tags_of([line])
    return {}, set()


def phase_name(heading: str) -> str:
    text = re.sub(r"[*_`]", "", heading).lower()
    text = re.sub(r"['\u2019]", "", text)
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def phases_of(path: Path) -> list[str]:
    """The phase names of a journey's map, left to right; empty where it has none."""
    in_map = False
    for line in path.read_text(encoding="utf-8").splitlines():
        if MAP_HEADING.match(line.strip()):
            in_map = True
            continue
        if in_map and line.startswith("## "):
            return []
        if in_map and line.strip().startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            return [name for name in (phase_name(c) for c in cells[1:]) if name]
    return []


def context_file_named(bindings_text: str) -> str:
    """The file the bindings' Context file row names, or '' where there is no row."""
    for line in bindings_text.splitlines():
        match = CONTEXT_ROW.match(line)
        if match:
            span = re.search(r"`([^`\n]+)`", match.group(1))
            return (span.group(1) if span else match.group(1).strip().split(" ")[0]).strip()
    return ""


def ceiling_in(bindings_text: str) -> int | None:
    """The first number in the bindings' CLAUDE.md ceiling row, or None where there is no row."""
    for line in bindings_text.splitlines():
        match = CEILING_ROW.match(line)
        if match:
            number = re.search(r"\d[\d,]*", match.group(1))
            return int(number.group(0).replace(",", "")) if number else None
    return None


def longest_numbered_run(lines: list[str]) -> int:
    """The longest run of consecutive 1., 2., 3. … items outside fenced blocks —
    the loop, if there is one. Blank and indented lines inside a run continue it."""
    longest = run = expected = 0
    fenced = False
    for raw in lines:
        if FENCE.match(raw):
            fenced = not fenced
            continue
        if fenced:
            continue
        match = ORDERED.match(raw)
        if match and int(match.group(1)) == 1:
            run, expected = 1, 2
        elif match and int(match.group(1)) == expected:
            run, expected = run + 1, expected + 1
        elif match or (raw.strip() and not raw.startswith((" ", "\t"))):
            run, expected = 0, 0
        longest = max(longest, run)
    return longest


def ceilings_in(bindings_text: str) -> list[tuple[str, int]]:
    """Each part the Ceilings row names with its number, or [] where there is no row."""
    for line in bindings_text.splitlines():
        match = CEILINGS_ROW.match(line)
        if match:
            return [(part, int(n.replace(",", ""))) for part, n in CEILING_ENTRY.findall(match.group(1))]
    return []


def lines_under(root: Path, part: str) -> int:
    """Lines in the text files under a part, skipping caches and hidden directories below it."""
    base = root / part
    if base.is_file():
        files = [base]
    else:
        files = [p for p in base.rglob("*") if p.is_file()
                 and not any(s.startswith(".") or s == "__pycache__" for s in p.relative_to(base).parts[:-1])]
    total = 0
    for path in files:
        data = path.read_bytes()
        total += 0 if b"\0" in data else data.count(b"\n")
    return total


class Unreadable(Exception):
    """A settings file the gate cannot act on."""


def settings_of(root: Path) -> dict:
    path = root / SETTINGS
    try:
        given = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
        settings = {**DEFAULTS, **given}
        claim, skip = re.compile(settings["claim"]["pattern"], re.M), re.compile(settings["skip"]["pattern"], re.M)
        for pattern in settings["doubles"].values():
            re.compile(pattern)
    except (json.JSONDecodeError, re.error, KeyError, TypeError, AttributeError) as error:
        raise Unreadable(f"{SETTINGS}: {error!r}") from error
    unknown = set(given) - set(DEFAULTS) - {"run", "coverage", "promised"}
    if unknown:
        raise Unreadable(f"{SETTINGS}: no such key: {', '.join(sorted(unknown))}")
    if "promised" in given and not (isinstance(given["promised"], dict) and {"command", "report"} <= set(given["promised"])):
        raise Unreadable(f"{SETTINGS}: promised needs a command and the report it writes")
    # A pattern that misses its own example reads nothing in the tests either, and
    # a gate that reads nothing passes.
    found = claim.search(claimed(settings, "rule", "a-rule")) if {"kind", "id"} <= set(claim.groupindex) else None
    if not found or (found["kind"], found["id"]) != ("rule", "a-rule"):
        raise Unreadable(f"{SETTINGS}: claim.pattern does not read `kind` and `id` out of claim.example")
    if not skip.search(settings["skip"]["example"]):
        raise Unreadable(f"{SETTINGS}: skip.pattern does not match skip.example")
    return settings


def claimed(settings: dict, kind: str, value: str) -> str:
    return settings["claim"]["example"].replace("{kind}", kind).replace("{id}", value)


def test_files(root: Path, settings: dict) -> list[Path]:
    return sorted({p for glob in settings["tests"] for p in root.glob(glob)
                   if p.is_file() and not {"node_modules", "__pycache__"} & set(p.parts)})


def block(lines: list[str], at: int) -> range:
    """The lines one statement governs: its neighbours at the same indent, which is where a
    decorator sits, and everything deeper that follows.

    ponytail: indentation stands in for a parser, in every language at once. Two one-line
    tests on neighbouring lines read as one statement; a blank line between them parts them.
    """
    def depth(n: int) -> int:
        return len(lines[n]) - len(lines[n].lstrip()) if 0 <= n < len(lines) and lines[n].strip() else -1

    here, first, last = depth(at), at, at
    while depth(first - 1) == here:
        first -= 1
    while depth(last + 1) == here:
        last += 1
    while last + 1 < len(lines) and (not lines[last + 1].strip() or depth(last + 1) > here):
        last += 1
    return range(first, last + 1)


def claims_in(path: Path, settings: dict) -> list[tuple[int, str, str, str]]:
    """(line, kind, id, the marker that stops the test, or '') for each claim in a file."""
    text = path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    line_of = lambda match: text.count("\n", 0, match.start() + len(match[0]) - len(match[0].lstrip()))  # noqa: E731
    marks = [(line_of(m), m) for m in re.finditer(settings["skip"]["pattern"], text, re.M)]
    found = []
    for match in re.finditer(settings["claim"]["pattern"], text, re.M):
        at = line_of(match)
        marker = next((lines[n].strip() for n, _ in marks if n in block(lines, at) or at in block(lines, n)), "")
        found.append((at + 1, match["kind"], match["id"], marker))
    return found


def read(root: Path, settings: dict) -> dict:
    """Everything a reading of the tree can decide. Runs nothing."""
    failures: list[str] = []
    warnings: list[str] = []
    fail = lambda where, message: failures.append(f"{where}: {message}")  # noqa: E731
    warn = lambda where, message: warnings.append(f"{where}: {message}")  # noqa: E731
    rel = lambda path: str(path.relative_to(root))  # noqa: E731
    bindings_text = (root / BINDINGS).read_text(encoding="utf-8") if (root / BINDINGS).is_file() else ""
    rows = {name: (cells[1].strip(" *").lower(), " ".join(cells[2:]))
            for name, cells in ((n, rest.split("|")) for n, rest in BOUNDARY.findall(bindings_text)) if len(cells) > 2}
    crossable = {name for name, _ in BOUNDARY.findall(bindings_text)}

    feature_files = sorted((root / "specs" / "features").rglob("*.feature")) if (root / "specs" / "features").is_dir() else []
    workflow_files = sorted((root / "specs" / "workflows").glob("*.feature")) if (root / "specs" / "workflows").is_dir() else []
    persona_files = sorted(p for p in (root / "specs" / "personas").glob("*.md") if p.name != "README.md") if (root / "specs" / "personas").is_dir() else []
    journey_files = sorted(p for p in (root / "specs" / "journeys").glob("*.md") if p.name != "README.md") if (root / "specs" / "journeys").is_dir() else []

    features = [parse_gherkin(p, rel, fail) for p in feature_files]
    workflows = [parse_gherkin(p, rel, fail) for p in workflow_files]

    seen_ids: dict[str, str] = {}


    def unique(kind: str, value: str, where: str) -> None:
        """Ids are permanent and unique across the whole repository."""
        key = f"{kind}:{value}"
        if key in seen_ids:
            fail(where, f"@{key} is already declared in {seen_ids[key]}; ids are unique across the repository")
        else:
            seen_ids[key] = where


    personas: dict[str, dict] = {}
    for path in persona_files:
        ids, flags = parse_markdown_tags(path)
        value = (ids.get("persona") or [None])[0]
        if not value:
            fail(rel(path), "declares no @persona: on its first line")
            continue
        unique("persona", value, rel(path))
        personas[value] = {"path": path, "retired": "retired" in flags}

    journeys: dict[str, dict] = {}
    for path in journey_files:
        ids, _ = parse_markdown_tags(path)
        value = (ids.get("journey") or [None])[0]
        if not value:
            fail(rel(path), "declares no @journey: on its first line")
            continue
        unique("journey", value, rel(path))
        journeys[value] = {"path": path, "phases": phases_of(path)}

    live_rules: dict[str, dict] = {}
    planned_rules: dict[str, dict] = {}
    for doc in features:
        where = rel(doc["path"])
        if doc["features"] != 1:
            fail(where, f"holds {doc['features']} Feature: lines; one feature per file")
        if not doc["ids"].get("feature"):
            fail(where, "declares no @feature: id")
        for value in doc["ids"].get("feature", []):
            unique("feature", value, where)
        if doc["loose_examples"]:
            fail(where, f"has {doc['loose_examples']} example(s) outside any Rule:; every example belongs to a rule")
        if doc["lines"] > MAX_FEATURE_LINES:
            warn(where, f"is {doc['lines']} lines (soft limit {MAX_FEATURE_LINES}); add a file rather than grow this one")
        if len(doc["rules"]) > MAX_RULES_PER_FEATURE:
            warn(where, f"holds {len(doc['rules'])} rules (soft limit {MAX_RULES_PER_FEATURE})")
        for rule in doc["rules"]:
            if not rule["id"]:
                fail(where, f"line {rule['line']}: rule {rule['name']!r} carries no @rule: id")
                continue
            unique("rule", rule["id"], where)
            if not rule["examples"]:
                fail(where, f"@rule:{rule['id']} has no Example:; a rule with no example is an opinion")
            for cross in rule["crosses"]:
                if cross not in crossable:
                    fail(where, f"@rule:{rule['id']} @crosses:{cross}, a boundary the bindings declare no row for; add a boundary row, or name one that exists")
            if rule["crosses"] and rule["examples"] < 2:
                warn(where, f"@rule:{rule['id']} crosses {', '.join(rule['crosses'])} and has {rule['examples']} example(s); a crossing with no example of the boundary misbehaving has specced the demo")
            (planned_rules if rule["planned"] else live_rules)[rule["id"]] = {"doc": doc, "rule": rule}

    feature_ids = {value for doc in features for value in doc["ids"].get("feature", [])}
    for doc in features:
        where = rel(doc["path"])
        for value in doc["uses"]:
            if value not in feature_ids:
                fail(where, f"@uses:{value}, which names no feature; name the id that feature carries now, or remove the tag")
        for rule in doc["rules"]:
            for value in rule["uses"]:
                fail(where, f"@rule:{rule['id']} carries @uses:{value}; @uses goes on the Feature: line, and the rule's own words say which rule it builds on")

    workflow_index: dict[str, dict] = {}
    for doc in workflows:
        where = rel(doc["path"])
        value = (doc["ids"].get("workflow") or [None])[0]
        if doc["rules"]:
            fail(where, "holds a Rule:; a workflow is one bounded attempt, and its examples hang off the Feature: line")
        if not value:
            fail(where, "declares no @workflow: id")
            continue
        unique("workflow", value, where)
        workflow_index[value] = {
            "doc": doc,
            "personas": doc["ids"].get("persona", []),
            "journeys": doc["ids"].get("journey", []),
            "phases": doc["ids"].get("phase", []),
            "planned": "planned" in doc["flags"],
            "features": [],
            "walked_by": [],
        }

    # --- direction 1: rule -> test, feature -> workflow -------------------------

    claimed_rules: dict[str, list[str]] = {}
    claiming = 0
    for path in test_files(root, settings):
        where = rel(path)
        for line, kind, value, marker in claims_in(path, settings):
            if marker:
                fail(f"{where}:{line}", f"claims @{kind}:{value} under `{marker}`; a test that did not run claims nothing, and the {kind} is untested until the marker comes off")
                continue
            claiming += 1
            if value not in (workflow_index if kind == "workflow" else {**live_rules, **planned_rules}):
                fail(f"{where}:{line}", f"claims @{kind}:{value}, which does not exist. Ids are permanent; this is usually a typo or a rename.")
            elif kind == "workflow":
                workflow_index[value]["walked_by"].append(where)
            else:
                claimed_rules.setdefault(value, []).append(where)

    for value, entry in sorted(live_rules.items()):
        if value not in claimed_rules:
            fail(
                rel(entry["doc"]["path"]),
                f"@rule:{value} is live and no test claims it. Write the test, or tag the rule @planned if it is not built yet.",
            )

    for value, entry in sorted(planned_rules.items()):
        if value in claimed_rules:
            fail(
                rel(entry["doc"]["path"]),
                f"@rule:{value} is @planned but {', '.join(claimed_rules[value])} claims it; the tag should have come off in the change that made it true",
            )

    for doc in features:
        where = rel(doc["path"])
        named = doc["ids"].get("workflow", [])
        if not named:
            fail(where, "names no @workflow:; it serves nothing anybody wrote down")
        for value in named:
            if value not in workflow_index:
                fail(where, f"names @workflow:{value}, which does not exist — a typo, or a renamed id; name one that exists")
            else:
                workflow_index[value]["features"].append(where)

    # --- direction 2: workflow -> everything ------------------------------------

    for value, entry in sorted(workflow_index.items()):
        where = rel(entry["doc"]["path"])
        if not entry["features"] and not entry["planned"]:
            fail(where, f"@workflow:{value} is claimed by no feature; tag a feature with it, or tag this workflow @planned")
        if entry["features"] and entry["planned"]:
            fail(where, f"@workflow:{value} is @planned but {', '.join(entry['features'])} claims it; the tag should have come off")
        if not entry["walked_by"] and not entry["planned"]:
            fail(where, f"@workflow:{value} is walked by no test; its Example: blocks are a costume until one walks it")
        live_personas = [p for p in entry["personas"] if p in personas and not personas[p]["retired"]]
        for named in entry["personas"]:
            if named not in personas:
                fail(where, f"names @persona:{named}, which does not exist — a typo, or a renamed id; name one that exists")
        if not live_personas:
            fail(where, f"@workflow:{value} names no live @persona:; a workflow for nobody, or one pointing only at a @retired persona")
        for named in entry["journeys"]:
            if named not in journeys:
                fail(where, f"names @journey:{named}, which does not exist — a dangling reference; name a journey that exists")
        # A phase is optional, so naming none says nothing; naming one the
        # journeys it names do not have is a dangling reference. See 0084.
        known = [j for j in entry["journeys"] if j in journeys]
        for phase in entry["phases"]:
            if not entry["journeys"]:
                fail(where, f"names @phase:{phase} and no @journey: to find it in")
            elif known and not any(phase in journeys[j]["phases"] for j in known):
                have = "; ".join(f"{j} has {', '.join(journeys[j]['phases']) or 'no map'}" for j in known)
                fail(where, f"names @phase:{phase}, which no journey it names has — {have}")
        if not entry["journeys"]:
            # Where an attempt sits in the arc is a judgment, so this warns. A warning
            # surviving two versions either becomes an error or gets deleted.
            warn(where, f"@workflow:{value} names no @journey:; where it sits in the arc is unrecorded")

    named_personas = {p for entry in workflow_index.values() for p in entry["personas"]}
    for value, entry in sorted(personas.items()):
        if value not in named_personas and not entry["retired"]:
            fail(
                rel(entry["path"]),
                f"@persona:{value} is named by no workflow; nobody does anything as them. Give them a workflow, or tag the file @retired.",
            )

    # The file every session reads first, for what a script can decide and never its
    # prose; then the parts that only grow.
    named_file = context_file_named(bindings_text)
    context_name = named_file or next((n for n in CONTEXT_FILE_NAMES if (root / n).is_file()), "CLAUDE.md")
    context_path = root / context_name
    if not context_path.is_file():
        if named_file:
            fail(context_name, f"no {context_name} at the root, which the bindings name as the context file; the file every session reads first is missing")
        else:
            fail(context_name, f"no context file at the root — looked for {', '.join(CONTEXT_FILE_NAMES)}, and the bindings name none; the file every session reads first is missing")
    else:
        context_lines = context_path.read_text(encoding="utf-8").splitlines()
        ceiling = ceiling_in(bindings_text)
        if ceiling is None:
            fail(BINDINGS, f"names no context file ceiling for {context_name}; a number nobody wrote is not a pass — write the row from the file's size")
        elif ceiling > MAX_CONTEXT_FILE_LINES:
            fail(
                BINDINGS,
                f"names a context file ceiling of {ceiling} lines, above the {MAX_CONTEXT_FILE_LINES} the reader's own "
                "documentation allows; the number is the repository's only up to there",
            )
        elif len(context_lines) > ceiling:
            fail(
                context_name,
                f"is {len(context_lines)} lines against a ceiling of {ceiling} in {BINDINGS}; move a copy to the "
                "bindings and link it, or raise the number in this change with the reason beside it",
            )
        steps = longest_numbered_run(context_lines)
        if steps == 0:
            fail(context_name, "carries no numbered list; the loop, numbered, is what an agent follows")
        elif steps > MAX_LOOP_STEPS:
            fail(context_name, f"carries a numbered list of {steps} steps; the loop is at most {MAX_LOOP_STEPS}")
        if sum(1 for line in context_lines if FENCE.match(line)) < 2:
            fail(context_name, "carries no fenced block; the commands go in one")
        targets = LINK_TARGET.findall("\n".join(context_lines))
        resolved = {(context_path.parent / target.split("#", 1)[0]).resolve() for target in targets}
        if (root / BINDINGS).resolve() not in resolved:
            fail(context_name, f"does not link to {BINDINGS}, the bindings; every command a session runs is read from there")

    ceilings = ceilings_in(bindings_text)
    if not ceilings:
        fail(BINDINGS, "carries no Ceilings row naming a part and its size in lines; a number nobody wrote is not a pass — write each part's size once the change has finished")
    for part, ceiling in ceilings:
        size = lines_under(root, part)
        if size > ceiling:
            fail(part, f"is {size:,} lines against a ceiling of {ceiling:,} in {BINDINGS}; cut it back, or raise the number in this change with the reason beside it")

    # What world the tests ran in: the boundaries table, over the files that claim a rule.
    if claiming and not rows:
        fail(BINDINGS, "holds no boundaries table and tests claim rules; nobody said what world the tests ran in. Write the rows")
    for name, (state, evidence) in sorted(rows.items()):
        if state.startswith("real") and name in settings["doubles"]:
            for path in test_files(root, settings):
                hit = re.search(settings["doubles"][name], path.read_text(encoding="utf-8", errors="replace"), re.M)
                if hit and claims_in(path, settings):
                    fail(rel(path), f"doubles boundary:{name} with `{hit[0].strip()}` and claims a rule, and its row reads *real*; it tests the double. Reach the real thing, or change the row honestly")
        if state.startswith("fake") and not any((root / s).is_file() for s in re.findall(r"`([^`\s]+)`|\]\(([^)#\s]+)", evidence) for s in s if s):
            fail(BINDINGS, f"boundary:{name} reads *fake* and names no suite against the real thing; a fake nothing checks is *mocked*. Name the suite's file, or say *mocked*")
        if state.startswith("recorded"):
            days = [date.fromisoformat(d) for d in re.findall(r"\b\d{4}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d)\b", evidence)]
            if not days or (date.today() - max(days)).days > settings["recorded_days"]:
                fail(BINDINGS, f"boundary:{name} reads *recorded*, and its last recording is {max(days) if days else 'undated'}, past {settings['recorded_days']} days; the replies may no longer be what the service says. Record again")

    return {"failures": failures, "warnings": warnings, "features": features, "workflows": workflow_index, "personas": personas,
            "journeys": journeys, "live": live_rules, "planned": planned_rules, "claimed": claimed_rules, "claiming": claiming, "boundaries": rows}


def show(root: Path, got: dict) -> None:
    """The map: generated, never typed."""
    features, workflow_index, journeys = got["features"], got["workflows"], got["journeys"]
    live, planned_rules, claimed_rules = got["live"], got["planned"], got["claimed"]
    if not features and not workflow_index and not got["personas"]:
        # An empty layer and a broken one look the same to a gate that reports a
        # percentage. This one says which it is.
        print("    the spec layer is empty — 0 features, 0 rules, 0 workflows. Nothing to trace yet;")
        print("    the gate arms itself the moment the first feature file lands.")
    else:
        for doc in features:
            traced = sum(1 for r in doc["rules"] if r["id"] in claimed_rules)
            planned = sum(1 for r in doc["rules"] if r["planned"])
            total = len(doc["rules"])
            print(f"    {str(doc['path'].relative_to(root)):<52} {traced}/{total} traced, {planned} planned")
        print(f"    {len(live)} live rule(s), {len(planned_rules)} planned, "
              f"{len(claimed_rules)} claimed by {got['claiming']} claim(s) in the tests")

    if workflow_index:
        print("\n  the map — every workflow, who it is for, what serves it")
        for value, entry in sorted(workflow_index.items()):
            who = ", ".join(entry["personas"]) or "nobody"
            print(f"    @workflow:{value}  for {who}")
            for served in entry["features"] or ["(nothing yet)"]:
                print(f"      {served}")

    # The second half: every journey's phases in order, and the workflows naming
    # each. Generated, never typed. See specs/changes/0084.
    if journeys:
        print("\n  the journeys — every phase in order, and the workflows made in it")
        for value, journey in sorted(journeys.items()):
            print(f"    @journey:{value}")
            on_it = {w: e for w, e in sorted(workflow_index.items()) if value in e["journeys"]}
            for phase in journey["phases"]:
                named = [f"@workflow:{w}" for w, e in on_it.items() if phase in e["phases"]]
                print(f"      {phase}: {', '.join(named) or '(nothing names it)'}")
            unplaced = [f"@workflow:{w}" for w, e in on_it.items() if not any(p in journey["phases"] for p in e["phases"])]
            if unplaced:
                print(f"      not yet placed in a phase: {', '.join(unplaced)}")



def counts(got: dict) -> dict:
    retired = sum(1 for p in got["personas"].values() if p["retired"])
    return {
        "personas": {"live": len(got["personas"]) - retired, "retired": retired},
        "journeys": len(got["journeys"]),
        "workflows": {"total": len(got["workflows"]), "planned": sum(1 for w in got["workflows"].values() if w["planned"])},
        "features": len(got["features"]),
        "rules": {"live": len(got["live"]), "planned": len(got["planned"])},
        "tests": got["claiming"],
        "failures": len(got["failures"]),
        "warnings": len(got["warnings"]),
    }


# --- the page -----------------------------------------------------------------

DECIDED_BY_AGENT = re.compile(r"^\*\*The agent's\b.*?(?=^\*\*The |^## |\Z)", re.M | re.S)
BULLET = re.compile(r"^- (.+?)(?=^- |^\s*$|\Z)", re.M | re.S)
LOOKED_AT = re.compile(r"\blooked at, \d{4}-\d{2}-\d{2}\W*$")
NOT_CHECKED = re.compile(r"^\*\*Not checked:\*\*\s*(.+?)(?=^\s*$|\Z)", re.M | re.S)
STYLE = """
:root{color-scheme:light;--ink:#1f2328;--soft:#59636e;--line:#d1d9e0;--wash:#f6f8fa;--link:#0969da}
body{margin:0;color:var(--ink);background:#fff;font:16px/1.55 system-ui,sans-serif}
main{max-width:1080px;margin:0 auto;padding:40px 24px 80px}
h1{font-size:30px;line-height:1.2;margin:0 0 8px}h2{font-size:22px;margin:56px 0 4px}h3{font-size:17px;margin:28px 0 4px}
p{margin:4px 0 12px;max-width:72ch}.soft,small{color:var(--soft)}a{color:var(--link)}
nav{display:flex;flex-wrap:wrap;gap:8px 24px;padding:14px 0;border-block:1px solid var(--line);margin-top:20px}
.wide{overflow-x:auto}table{border-collapse:collapse;width:100%;min-width:680px;table-layout:fixed}
th,td{text-align:left;vertical-align:top;padding:10px 16px 10px 0;border-bottom:1px solid var(--line)}
th{font-size:14px;color:var(--soft);font-weight:600}th:first-child{width:52%}
code{font:.88em ui-monospace,monospace;background:var(--wash);padding:1px 4px;border-radius:4px;overflow-wrap:anywhere}
li{margin:6px 0;max-width:80ch}
details{border-bottom:1px solid var(--line);padding:12px 0}summary{cursor:pointer}summary h2{display:inline;margin:0 8px 0 4px;font-size:20px}
"""


def prose(text: str) -> str:
    """A line of Markdown as HTML: code, bold, and links that lead somewhere from here."""
    out = html.escape(" ".join(text.split()))
    out = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', out)
    out = re.sub(r"\[([^\]]+)\]\([^)\s]+\)", r"\1", out)
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", re.sub(r"`([^`]+)`", r"<code>\1</code>", out))


def web_address(root: Path) -> str:
    """Where a file of this repository is read in a browser, from its remote and without any login in it; or nothing."""
    try:
        remote = subprocess.run(["git", "remote", "get-url", "origin"], cwd=root, capture_output=True, text=True).stdout.strip()
    except OSError:
        return ""
    found = re.match(r"(?:https?://|ssh://)?(?:[^@/]+@)?([\w.-]+)(?::\d+(?=/))?[:/](.+?)(?:\.git)?/?$", remote)
    return f"https://{found[1]}/{found[2]}/blob/HEAD/" if found else ""


def change_specs(root: Path) -> list[dict]:
    """Every change spec, oldest first: numbers before days, as the names sort."""
    specs = []
    for path in sorted((root / "specs" / "changes").glob("*.md")):
        text = path.read_text(encoding="utf-8")
        title = re.search(r"^# (?:(?:Spec|Change) )?(?:[\d-]+:?\s*(?:—\s*)?)?(.+)$", text, re.M)
        decided = [b for part in DECIDED_BY_AGENT.findall(text) for b in BULLET.findall(part)]
        unchecked = NOT_CHECKED.search(text)
        specs.append({
            "path": path.relative_to(root).as_posix(), "title": (title[1][0].upper() + title[1][1:]) if title else path.stem,
            "when": re.match(r"\d{4}-\d{2}-\d{2}|\d+|", path.name)[0],
            "ids": set(re.findall(r"`([a-z0-9][a-z0-9-]*)`", text)),
            "decided": [b for b in decided if not b.startswith("<") and not LOOKED_AT.search(b.strip())],
            "unchecked": unchecked[1] if unchecked and not unchecked[1].startswith("<") else "",
        })
    return [s for s in specs if not re.search(r"/[A-Z_]+\.md$", s["path"])]  # README, TEMPLATE


def page(root: Path, got: dict) -> str:
    """What is built and why, for a person: every rule with its tests and its changes, then what nobody has looked at."""
    base, specs = web_address(root), change_specs(root)

    def link(path: str, words: str = "") -> str:
        said = prose(words) if words else f"<code>{html.escape(path)}</code>"
        return f'<a href="{html.escape(base + path)}">{said}</a>' if base else said

    def came(rule: str) -> str:
        named = [s for s in specs if rule in s["ids"]]
        if not named:
            return '<span class="soft">no change spec names it</span>'
        later = f"<br><small>changed by {', '.join(link(s['path'], s['title']) for s in named[1:])}</small>" if named[1:] else ""
        return link(named[0]["path"], named[0]["title"]) + f"<br><small>{named[0]['when']}</small>" + later

    def rules(doc: dict) -> str:
        rows = []
        for rule in doc["rules"]:
            tests = sorted(set(got["claimed"].get(rule["id"], [])))
            held = "not built yet" if rule["planned"] else ", ".join(link(t) for t in tests) or "<b>no test</b>"
            rows.append(f"<tr><td>{prose(rule['name'])}<br><small><code>{html.escape(str(rule['id']))}</code></small></td><td>{came(rule['id'])}</td><td>{held}</td></tr>")
        where = doc["path"].relative_to(root).as_posix()
        return (f"<h3>{link(where, doc['name'])}</h3><div class=wide><table><tr><th>What it promises</th><th>Came with</th><th>Held by</th></tr>"
                + "".join(rows) + "</table></div>")

    count = lambda n, one: f"{n} {one if n == 1 else one + 's'}"
    body, shown = [], set()
    for value, entry in got["workflows"].items():
        doc = entry["doc"]
        mine = [f for f in got["features"] if value in f["ids"].get("workflow", [])]
        shown.update(f["path"] for f in mine)
        # Closed where there are several, so the first screen is the list of them. The browser's search opens the right one.
        body.append(f"<details{' open' if len(got['workflows']) == 1 else ''}><summary><h2>{prose(doc['name'])}</h2> <small>{count(sum(len(f['rules']) for f in mine), 'rule')}</small></summary>"
                    f"<p class=soft>For {html.escape(', '.join(entry['personas']) or 'nobody')}." + (" Planned, not built yet." if entry["planned"] else "") + "</p>"
                    + "".join(rules(f) for f in mine) + "</details>")
    rest = [f for f in got["features"] if f["path"] not in shown]
    if rest:
        body.append(f"<details><summary><h2>Serving no workflow</h2> <small>{count(sum(len(f['rules']) for f in rest), 'rule')}</small></summary>" + "".join(rules(f) for f in rest) + "</details>")

    def by_change(key: str) -> str:
        return "".join(f"<h3>{link(s['path'], s['title'])}</h3><ul>" + "".join(f"<li>{prose(b)}</li>" for b in ([s[key]] if isinstance(s[key], str) else s[key])) + "</ul>"
                       for s in reversed(specs) if s[key]) or "<p>None.</p>"

    decided, unchecked = sum(len(s["decided"]) for s in specs), sum(bool(s["unchecked"]) for s in specs)
    outside = [(n, state, why) for n, (state, why) in sorted(got["boundaries"].items()) if not state.startswith("real")]
    body += [f"<h2 id=decided>Decided by the agent, not looked at</h2><p class=soft>Newest first. In the spec, a line ending <code>looked at, &lt;date&gt;</code> leaves this list.</p>{by_change('decided')}",
             f"<h2 id=unchecked>Known to be unchecked</h2>{by_change('unchecked')}"]
    if outside:
        body.append("<h3>What the tests do not reach for real</h3><ul>" + "".join(f"<li><b>{html.escape(n)}</b>, {html.escape(state)}: {prose(why)}</li>" for n, state, why in outside) + "</ul>")
    name = base.split("/blob/")[0].rsplit("/", 1)[-1] if base else root.name
    return (f"<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><title>{html.escape(name)}: what is built, and why</title>"
            f"<style>{STYLE}</style><main><h1>{html.escape(name)}: what is built, and why</h1><p class=soft>Written by the gate from the specs and the tests. Nobody types it.</p>"
            f"<nav><span>{count(len(set(got['live']) & set(got['claimed'])), 'rule')} held by tests</span><span>{count(len(got['planned']), 'rule')} planned</span>"
            f"<a href=#decided>{count(decided, 'decision')} not looked at</a><a href=#unchecked>{count(unchecked + len(outside), 'thing')} known to be unchecked</a></nav>"
            + "".join(body) + "</main></html>\n")


def run(command: str, root: Path) -> tuple[int, str]:
    """Run it where a person can watch, and keep what it printed."""
    print(f"\n$ {command}", flush=True)
    process = subprocess.Popen(command, shell=True, cwd=root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    kept = []
    for line in process.stdout:
        print(line, end="", flush=True)
        kept.append(line)
    return process.wait(), "".join(kept)


def run_tests(root: Path, settings: dict) -> list[str]:
    """The runner's own verdict, and the count it prints against the tests the tree holds."""
    problems = []
    if "run" in settings:
        given = settings["run"]
        code, output = run(given["command"], root)
        if code:
            problems.append(f"the tests are red: `{given['command']}` exited {code}")
        if "ran" in given and "test" in given:
            seen = re.findall(given["ran"], output, re.M)
            ran = sum(int(n) for n in seen)
            held = sum(len(re.findall(given["test"], p.read_text(encoding="utf-8", errors="replace"), re.M)) for p in test_files(root, settings))
            if not seen or ran < held:
                problems.append(f"the tree holds {held} test(s) and the runner ran {ran if seen else 'a number this gate could not read'}; a test that did not run claims nothing")
    if "coverage" in settings:
        code, _ = run(settings["coverage"]["command"], root)
        if code:
            problems.append(f"coverage: `{settings['coverage']['command']}` exited {code}; a module under the thresholds is one the tests do not reach. Test it, or name it in the tool's exclusions with why")
    if "promised" in settings:
        problems += check_promised(root, settings)
    return problems


# --- what the specs promise ---------------------------------------------------

HUNK = re.compile(r"^@@ -\S+ \+(\d+)(?:,(\d+))? @@")


def git(root: Path, *args: str) -> str:
    result = subprocess.run(["git", "-c", "core.quotePath=false", *args], cwd=root, capture_output=True, text=True, errors="replace")
    return result.stdout if result.returncode == 0 else ""


def base_of(root: Path, named: str | None) -> str:
    """The commit this change left from, or '' where it cannot be seen."""
    target = os.environ.get("GITHUB_BASE_REF") or os.environ.get("CI_MERGE_REQUEST_TARGET_BRANCH_NAME")
    for name in [named] if named else [f"origin/{target}"] if target else ["origin/HEAD", "origin/main", "origin/master", "main", "master"]:
        commit = git(root, "rev-parse", "--verify", "-q", "--end-of-options", f"{name}^{{commit}}").strip()
        if commit:
            return git(root, "merge-base", commit, "HEAD").strip()
    return ""


def added_since(root: Path, base: str) -> dict[str, set[int]]:
    """Each file's lines that are new or moved since the base, committed or not."""
    added: dict[str, set[int]] = {}
    path = None
    for line in git(root, "diff", "-U0", "-M", "--no-color", "--no-ext-diff", "--relative", "--src-prefix=a/", "--dst-prefix=b/", base).splitlines():
        if line.startswith("+++ "):
            path = line[6:].rstrip("\t").strip('"') if line.startswith(("+++ b/", '+++ "b/')) else None
        elif path and (hunk := HUNK.match(line)):
            start, size = int(hunk[1]), int(hunk[2] or 1)
            added.setdefault(path, set()).update(range(start, start + size))
    for name in git(root, "ls-files", "--others", "--exclude-standard", "-z").split("\0"):
        if name and (root / name).is_file():
            added[name] = set(range(1, len((root / name).read_bytes().splitlines()) + 1))
    return added


def reached_in(root: Path, reports: list[Path]) -> dict[str, dict]:
    """What lcov reports say of each file: a line's hits, its branches taken and not, its functions called and not.

    Reports add up. Tools number anonymous functions by what ran, so a function is its line and its place on that line.
    """
    seen: dict[str, dict] = {}
    for report in reports:
        entry, starts, calls = None, [], {}
        for line in [*report.read_text(encoding="utf-8", errors="replace").splitlines(), "end_of_record"]:
            kind, _, rest = line.partition(":")
            if kind in ("SF", "end_of_record"):
                for place, (number, name) in enumerate(starts):
                    if calls.get(name):
                        key = (number, sum(1 for n, _ in starts[:place] if n == number))
                        entry["functions"][key] = entry["functions"].get(key, 0) + calls[name].pop(0)
                starts, calls = [], {}
            if kind == "SF":
                # A package of a larger repository names its files from its own folder.
                entry = None
                for folder in [root, *(p for p in report.resolve().parents if p.is_relative_to(root.resolve()))]:
                    path = (folder / rest.strip()).resolve()
                    if path.is_file() and path.is_relative_to(root.resolve()):
                        entry = seen.setdefault(path.relative_to(root.resolve()).as_posix(), {"lines": {}, "branches": {}, "functions": {}})
                        break
            elif entry is not None and kind == "DA":
                number, hits = rest.split(",")[:2]
                entry["lines"][int(number)] = entry["lines"].get(int(number), 0) + int(float(hits))
            elif entry is not None and kind == "BRDA":
                number, rest = rest.split(",", 1)
                branch, taken = rest.rsplit(",", 1)
                key = (int(number), branch)
                entry["branches"][key] = entry["branches"].get(key, 0) + (0 if taken.strip() == "-" else int(float(taken)))
            elif entry is not None and kind == "FN":
                number, _, name = rest.partition(",")
                starts.append((int(number), re.sub(r"^\d+,", "", name)))
            elif entry is not None and kind == "FNDA":
                hits, _, name = rest.partition(",")
                calls.setdefault(name, []).append(int(float(hits)))
    return seen


def spans(numbers: list[int]) -> str:
    """3, 4, 5, 9 as 3-5, 9."""
    out: list[list[int]] = []
    for n in sorted(numbers):
        if out and n == out[-1][1] + 1:
            out[-1][1] = n
        else:
            out.append([n, n])
    return ", ".join(str(a) if a == b else f"{a}-{b}" for a, b in out)


def check_promised(root: Path, settings: dict) -> list[str]:
    """Code no rule asked for: none of it new, and the old never more than it was."""
    given, started = settings["promised"], time.time()
    code, _ = run(given["command"], root)
    if code:
        return [f"promised: `{given['command']}` exited {code}"]
    globs = [given["report"]] if isinstance(given["report"], str) else given["report"]
    reports = sorted({p for glob in globs for p in root.glob(glob) if p.is_file() and "node_modules" not in p.parts})
    # Two seconds, because some disks keep time no finer.
    stale = [p.relative_to(root).as_posix() for p in reports if p.stat().st_mtime < started - 2]
    if not reports or stale:
        return [f"promised: `{given['command']}` left no new report at {', '.join(stale or globs)}; an old one says nothing about this change"]
    tests = {p.relative_to(root).as_posix() for p in test_files(root, settings)}
    seen = {path: entry for path, entry in reached_in(root, reports).items() if path not in tests}
    hits = [n for entry in seen.values() for part in ("lines", "branches") for n in entry[part].values()]
    if not hits:
        return [f"promised: {', '.join(globs)} measures no file of this repository; 100% of nothing is a false green"]
    base = base_of(root, given.get("base"))
    if not base:
        return ["promised: the branch this change goes into cannot be seen from here, so what is new cannot be told from what is old. Fetch it with its history (on GitHub Actions `fetch-depth: 0`, on GitLab `GIT_DEPTH: 0`), or name it as `base`"]
    problems, added = [], added_since(root, base)
    unmeasured = [p for p in sorted(added) if p not in seen and p not in tests and Path(p).suffix in {Path(s).suffix for s in seen}]
    if unmeasured:
        print(f"    changed here and not in the report, so not asked about: {', '.join(unmeasured)}")
    for path, lines in sorted(added.items()):
        entry = seen.get(path, {"lines": {}, "branches": {}, "functions": {}})
        unreached = {n for n, hit in entry["lines"].items() if not hit and n in lines}
        # Written on one line, a function nobody calls has its line run as the file loads. Not in the share, which may only rise.
        half = {n for part in ("branches", "functions") for (n, _), hit in entry[part].items() if not hit and n in lines} - unreached
        said = [f"on line {spans(list(unreached))}"] if unreached else []
        said += [f"in a branch or function on line {spans(list(half))}"] if half else []
        if said:
            problems.append(f"{path}: new code {' and '.join(said)} that no test naming a rule reaches. Write the rule it keeps, in words the person using this would recognise, and its test — or delete the code")
    share = int(1000 * sum(1 for n in hits if n) / len(hits)) / 10
    wanted = given.get("at_least", 0)
    try:
        before = json.loads(git(root, "show", f"{base}:./{SETTINGS}") or "{}").get("promised", {}).get("at_least", 0)
    except (ValueError, AttributeError):
        before = 0
    print(f"    rules reach {share:g}% of the product's lines and branches; at least {wanted:g}% is asked")
    if wanted < before:
        problems.append(f"{SETTINGS}: promised.at_least went from {before:g} to {wanted:g}; it only goes up")
    if share < wanted:
        problems.append(f"rules reach {share:g}% of the product and {SETTINGS} asks for {wanted:g}%; a rule's test went, or code nobody asked for came")
    elif share > wanted:
        print(f"    set promised.at_least to {share:g} in {SETTINGS}, so it cannot slip back")
    return problems


# --- broken on purpose --------------------------------------------------------
#
# A gate that has never failed is not known to be one. --prove copies the bindings
# and the settings - the whole repository, for another gate - adds a small green
# sample that uses every part, and breaks the sample one fault at a time. So it works the same in every repository, on the
# day there is no rule yet too, and another gate can be held to the same faults.

FEATURE, FLOW, MAP = "specs/features/gate-sample.feature", "specs/workflows/gate-sample.feature", "specs/journeys/gate-sample.md"
WHO = "specs/personas/gate-sample.md"
RULE = "  @rule:gate-sample-{n}{tags}\n  Rule: thing {n} is true\n\n"
EXAMPLE = "    Example: it shows thing {n}\n      Given a list\n      When they look\n      Then it is there\n\n"
SAMPLE_RULES = "".join((RULE + EXAMPLE).format(n=n, tags="") for n in ("one", "two"))
CONTEXT = "# A repository\n\n1. Spec.\n2. Build.\n\n```sh\npython3 gate.py\n```\n\nThe bindings: [README]({to}).\n"


class Copy:
    """A copy of the repository that faults are written into and taken out of again."""

    def __init__(self, root: Path, into: Path, settings: dict, whole: bool):
        self.root = into
        self.changed: dict[str, bytes | None] = {}
        listed = subprocess.run(["git", "ls-files", "-z"], cwd=root, capture_output=True, text=True)
        names = [n for n in listed.stdout.split("\0") if n] if listed.returncode == 0 and listed.stdout else [
            str(p.relative_to(root)) for p in root.rglob("*") if p.is_file() and not {"node_modules", ".git"} & set(p.parts)]
        for name in names:
            if (root / name).is_file() and (whole or name.startswith("specs/setup/")):
                (into / name).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(root / name, into / name)
        glob = settings["tests"][0]
        self.test = glob.replace("**/", "").replace("*", "gate_sample")
        if not fnmatch.fnmatch(self.test, glob.replace("**/", "")):
            raise Unreadable(f"{SETTINGS}: no file name can be made that matches {glob}")
        self.claims = [claimed(settings, "rule", "gate-sample-one"), claimed(settings, "rule", "gate-sample-two"), claimed(settings, "workflow", "gate-sample")]
        self.skip = settings["skip"]["example"]
        bindings = (root / BINDINGS).read_text(encoding="utf-8") if (root / BINDINGS).is_file() else ""
        self.context = context_file_named(bindings) or next((n for n in CONTEXT_FILE_NAMES if (root / n).is_file()), "CLAUDE.md")
        # The repository's own rows, with room for the sample in them.
        lines = [line for line in bindings.splitlines() if not CEILINGS_ROW.match(line) and not CEILING_ROW.match(line)]
        at = next((n + 1 for n, line in enumerate(lines) if re.match(r"\|\s*-", line)), None)
        if at is None:
            lines, at = ["# Bindings", "", "| | |", "|---|---|"] + lines, 4
        lines[at:at] = ["| **Context file ceiling** | 50 lines |", "| **Ceilings** | `specs/` 9,999,999 lines |"]
        text = "\n".join(lines) + "\n"
        store = "| `boundary:gate-sample` | a sample | real | 0001 | started by the tests |\n"
        found = BOUNDARY.search(text)
        text = text[: found.start()] + store + text[found.start():] if found else text + "\n| id | boundary | state | since | evidence |\n|---|---|---|---|---|\n" + store
        if not whole:  # only the sample: its verdict must not hang on what else the repository holds
            text = "\n".join(line for line in text.split("\n") if not BOUNDARY.match(line) or line + "\n" == store)
        given = json.loads((root / SETTINGS).read_text(encoding="utf-8")) if (root / SETTINGS).is_file() else {}
        given["doubles"] = {**given.get("doubles", {}), "gate-sample": "gate_sample_double"}
        for name, content in {
            BINDINGS: text, SETTINGS: json.dumps(given), self.context: CONTEXT.replace("{to}", BINDINGS),
            WHO: "@persona:gate-sample\n\n# Somebody\n",
            MAP: "@journey:gate-sample\n\n# An arc\n\n## The map\n\n| | Before | After |\n|---|---|---|\n| Doing | a | b |\n",
            FLOW: "@workflow:gate-sample @persona:gate-sample @journey:gate-sample @phase:after\nFeature: A sample\n\n  Example: it opens\n    Given a list\n",
            FEATURE: "@feature:gate-sample @workflow:gate-sample\nFeature: A sample\n\n" + SAMPLE_RULES,
            self.test: "\n\n".join(self.claims) + "\n",
        }.items():
            self.write(name, content)
        self.changed.clear()

    def write(self, name: str, content: str | None) -> None:
        path = self.root / name
        self.changed.setdefault(name, path.read_bytes() if path.is_file() else None)
        if content is None:
            path.unlink()
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")

    def swap(self, name: str, old: str, new: str) -> None:
        text = (self.root / name).read_text(encoding="utf-8")
        if old not in text:
            raise Unreadable(f"{name} in the sample holds no {old!r}")
        self.write(name, text.replace(old, new, 1))

    def undo(self) -> None:
        for name, content in self.changed.items():
            path = self.root / name
            path.unlink(missing_ok=True) if content is None else path.write_bytes(content)
        self.changed.clear()


def more_rules(count: int, padding: int = 0) -> str:
    rules = "".join((RULE + EXAMPLE).format(n=f"more-{n}", tags=" @planned") for n in range(count))
    return "@feature:gate-more @workflow:gate-sample\nFeature: More\n\n" + "  # one more line\n" * padding + rules


STORE = "| a sample | real | 0001 | started by the tests |"
MORE = "specs/features/gate-more.feature"
# (the fault, how to break the sample, fails or warns, words the message must carry)
FAULTS = [
    ("live rule with no test", lambda c: c.swap(c.test, c.claims[0], ""), "fails", "no test claims it"),
    ("a test claiming a rule that does not exist", lambda c: c.swap(c.test, "gate-sample-two", "gate-nope"), "fails", "@rule:gate-nope, which does not exist"),
    ("@planned rule that has a test", lambda c: c.swap(FEATURE, "@rule:gate-sample-one", "@rule:gate-sample-one @planned"), "fails", "should have come off"),
    ("a skipped rule-bound test claiming a rule", lambda c: c.swap(c.test, c.claims[1], re.match(r"\s*", c.claims[1])[0] + c.skip.strip() + "\n" + c.claims[1]), "fails", "claims nothing"),
    ("feature naming no workflow", lambda c: c.swap(FEATURE, " @workflow:gate-sample", ""), "fails", "names no @workflow:"),
    ("feature naming a workflow that does not exist", lambda c: c.swap(FEATURE, "@workflow:gate-sample", "@workflow:gate-nope"), "fails", "@workflow:gate-nope, which does not exist"),
    ("a feature using a feature that does not exist", lambda c: c.swap(FEATURE, "@feature:gate-sample", "@uses:gate-nope @feature:gate-sample"), "fails", "names no feature"),
    ("a feature's @uses on a rule rather than the feature", lambda c: c.swap(FEATURE, "@rule:gate-sample-one", "@rule:gate-sample-one @uses:gate-sample"), "fails", "goes on the Feature: line"),
    ("workflow claimed by no feature", lambda c: c.write(FLOW.replace("sample", "more"), (c.root / FLOW).read_text().replace("@workflow:gate-sample", "@workflow:gate-more")), "fails", "claimed by no feature"),
    ("workflow walked by no test", lambda c: c.swap(c.test, c.claims[2], ""), "fails", "walked by no test"),
    ("a test walking a workflow that does not exist", lambda c: c.swap(c.test, c.claims[2], c.claims[2].replace("gate-sample", "gate-nope")), "fails", "claims @workflow:gate-nope, which does not exist"),
    ("@planned workflow that a feature claims", lambda c: c.swap(FLOW, "@workflow:gate-sample", "@workflow:gate-sample @planned"), "fails", "should have come off"),
    ("workflow naming a persona that does not exist", lambda c: c.swap(FLOW, "@persona:gate-sample", "@persona:gate-nope"), "fails", "@persona:gate-nope, which does not exist"),
    ("workflow naming no persona", lambda c: c.swap(FLOW, " @persona:gate-sample", ""), "fails", "names no live @persona:"),
    ("persona named by no workflow", lambda c: c.write("specs/personas/gate-nobody.md", "@persona:gate-nobody\n\n# Nobody\n"), "fails", "named by no workflow"),
    ("persona retired while a workflow still names them", lambda c: c.swap(WHO, "@persona:gate-sample", "@persona:gate-sample @retired"), "fails", "names no live @persona:"),
    ("workflow naming a journey that does not exist", lambda c: c.swap(FLOW, "@journey:gate-sample", "@journey:gate-nope"), "fails", "@journey:gate-nope, which does not exist"),
    ("workflow naming no journey", lambda c: c.swap(FLOW, " @journey:gate-sample @phase:after", ""), "warns", "names no @journey:"),
    ("a workflow naming a phase its journey does not have", lambda c: c.swap(FLOW, "@phase:after", "@phase:gate-nope"), "fails", "which no journey it names has"),
    ("duplicate rule id", lambda c: c.write(MORE, more_rules(1).replace("gate-sample-more-0 @planned", "gate-sample-one")), "fails", "ids are unique"),
    ("rule with no example", lambda c: c.swap(FEATURE, EXAMPLE.format(n="one"), ""), "fails", "no example is an opinion"),
    ("example outside any rule", lambda c: c.swap(FEATURE, "Feature: A sample\n\n", "Feature: A sample\n\n" + EXAMPLE.format(n="loose")), "fails", "outside any Rule:"),
    ("two features in one file", lambda c: c.swap(FEATURE, "Feature: A sample\n", "Feature: A sample\n\n@feature:gate-more @workflow:gate-sample\nFeature: Another\n"), "fails", "one feature per file"),
    ("a feature holding more rules than the soft limit", lambda c: c.write(MORE, more_rules(MAX_RULES_PER_FEATURE + 1)), "warns", "soft limit"),
    ("a feature longer than the soft limit", lambda c: c.write(MORE, more_rules(1, MAX_FEATURE_LINES)), "warns", "soft limit"),
    ("a rule crossing a boundary the bindings have no row for", lambda c: c.swap(FEATURE, "@rule:gate-sample-one", "@rule:gate-sample-one @crosses:gate-nope"), "fails", "no row for"),
    ("a crossing rule with a single example", lambda c: c.swap(FEATURE, "@rule:gate-sample-one", "@rule:gate-sample-one @crosses:gate-sample"), "warns", "boundary misbehaving"),
    ("a rule-bound test doubling a boundary declared real", lambda c: c.swap(c.test, c.claims[0], c.claims[0] + "\ngate_sample_double"), "fails", "it tests the double"),
    ("a fake boundary with no suite against the real thing", lambda c: c.swap(BINDINGS, STORE, STORE.replace("real", "fake")), "fails", "names no suite"),
    ("a recorded boundary past its age", lambda c: c.swap(BINDINGS, STORE, "| a sample | recorded | 0001 | recorded 2001-01-01 |"), "fails", "Record again"),
    ("rule-bound tests and no boundaries table", lambda c: c.write(BINDINGS, BOUNDARY.sub("", (c.root / BINDINGS).read_text(encoding="utf-8"))), "fails", "no boundaries table"),
    ("a context file past its ceiling", lambda c: c.write(c.context, CONTEXT.replace("{to}", BINDINGS) + "One more line.\n" * 60), "fails", "against a ceiling of"),
    ("a context file with no ceiling row", lambda c: c.swap(BINDINGS, "| **Context file ceiling** | 50 lines |\n", ""), "fails", "names no context file ceiling"),
    ("a ceiling above the reader's limit", lambda c: c.swap(BINDINGS, "ceiling** | 50 lines", "ceiling** | 250 lines"), "fails", f"above the {MAX_CONTEXT_FILE_LINES}"),
    ("no context file at the root", lambda c: c.write(c.context, None), "fails", "at the root"),
    ("a context file with no numbered list", lambda c: c.swap(c.context, "1. Spec.\n2. Build.\n", ""), "fails", "no numbered list"),
    ("a loop of nine steps", lambda c: c.swap(c.context, "2. Build.\n", "".join(f"{n}. Step.\n" for n in range(2, 10))), "fails", f"at most {MAX_LOOP_STEPS}"),
    ("a context file with no fenced block", lambda c: c.swap(c.context, "```sh\npython3 gate.py\n```\n", ""), "fails", "no fenced block"),
    ("a context file that does not link to the bindings", lambda c: c.swap(c.context, f"({BINDINGS})", "(specs/README.md)"), "fails", "does not link to"),
    ("a part past its ceiling", lambda c: c.swap(BINDINGS, "`specs/` 9,999,999 lines", "`specs/` 1 lines"), "fails", "against a ceiling of 1 "),
    ("no Ceilings row", lambda c: c.swap(BINDINGS, "| **Ceilings** | `specs/` 9,999,999 lines |\n", ""), "fails", "carries no Ceilings row"),
]
# What another gate cannot be held to, because the sample says it in this gate's own settings.
OWN_SETTINGS = {"a rule-bound test doubling a boundary declared real"}


def prove(root: Path, command: str | None = None) -> list[str]:
    """Break the copy once per fault, print each, and return the ones nobody caught."""
    settings = settings_of(root)
    with tempfile.TemporaryDirectory(prefix="gate-prove-") as folder:
        copy = Copy(root, Path(folder), settings, whole=command is not None)

        if command and (root / "node_modules").is_dir() and not (copy.root / "node_modules").exists():
            (copy.root / "node_modules").symlink_to(root / "node_modules")

        def verdict() -> tuple[bool, str]:
            if command:
                # One tag a line: another gate's reader may take no other form, and every reader takes this one.
                sample = {p: p.read_text(encoding="utf-8") for p in (copy.root / "specs" / "features").glob("gate-*.feature")}
                for path, text in sample.items():
                    path.write_text(re.sub(r"^( *)(@\S+(?: +@\S+)+)$", lambda m: "\n".join(m[1] + tag for tag in m[2].split()), text, flags=re.M), encoding="utf-8")
                result = subprocess.run(command, shell=True, cwd=copy.root, capture_output=True, text=True, errors="replace")
                for path, text in sample.items():
                    path.write_text(text, encoding="utf-8")
                return result.returncode != 0, result.stdout + result.stderr
            got = read(copy.root, settings_of(copy.root))
            return bool(got["failures"]), "\n".join(got["failures"] + got["warnings"])

        red, output = verdict()
        if red:
            if command:
                raise Unreadable(f"`{command}` refuses the sample before anything in it is broken, so it cannot be judged this way: it asks for more than the sample holds, or the repository is red. "
                                 "Hold its own fault run to these instead:\n" + "\n".join(f"    • {name}" for name, _, expected, _ in FAULTS if expected == "fails" and name not in OWN_SETTINGS) + f"\n\n{output}")
            return [f"the repository is red before anything is broken, so a fault proves nothing. Make it green first:\n{output}"]
        missed = []
        for name, breaks, expected, words in FAULTS:
            if command and (name in OWN_SETTINGS or expected == "warns"):
                print(f"    • {name:<58} not asked of another gate")
                continue
            breaks(copy)
            red, output = verdict()
            copy.undo()
            ok = red == (expected == "fails") and (command is not None or words in output)
            print(f"    {'✔' if ok else '✘'} {name:<58} {expected}")
            if not ok:
                missed.append(f"{name}: expected it to {expected.rstrip('s') if expected == 'fails' else 'warn'}" + ("" if command else f", saying {words!r}") + f"; it said:\n{output}")
    return missed


def main(argv: list[str]) -> int:
    command = argv[argv.index("--with") + 1] if "--with" in argv[:-1] else None
    wanted = argv[argv.index("--page") + 1] if "--page" in argv[:-1] else None
    places = [a for a in argv if not a.startswith("--") and a not in (command, wanted)]
    root = Path(places[0] if places else ".").resolve()
    try:
        if "--prove" in argv:
            missed = prove(root, command)
            for problem in missed:
                print(f"\n  ✘ {problem}", file=sys.stderr)
            print(f"{'✘' if missed else '✔'} {len(FAULTS)} faults, {len(missed) or 'none'} missed")
            return 1 if missed else 0
        settings = settings_of(root)
        if "--promised" in argv:
            if "promised" not in settings:
                raise Unreadable(f"{SETTINGS}: --promised needs a promised entry")
            problems = check_promised(root, settings)
            for problem in problems:
                print(f"  ✘ {problem}", file=sys.stderr)
            return 1 if problems else 0
        got = read(root, settings)
        if "--json" in argv:
            print(json.dumps(counts(got), indent=2))
            return 1 if got["failures"] else 0
        if wanted:
            Path(wanted).write_text(page(root, got), encoding="utf-8")
            print(f"✔ {wanted}: {len(got['live'])} rule(s), {len(got['failures'])} problem(s) in the specs")
            return 0
        show(root, got)
        for warning in got["warnings"]:
            print(f"  ⚠ {warning}")
        problems = got["failures"] + ([] if "--spec" in argv else run_tests(root, settings))
    except Unreadable as error:
        print(f"✘ {error}", file=sys.stderr)
        return 2
    if problems:
        print(f"\n{len(problems)} problem(s):\n", file=sys.stderr)
        for problem in problems:
            print(f"  ✘ {problem}", file=sys.stderr)
        return 1
    print(f"✔ traceability: {len(got['live'])} live rule(s) traced, {len(got['workflows'])} workflow(s) mapped")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
