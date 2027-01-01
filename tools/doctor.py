#!/usr/bin/env python3
"""The part of an audit a script does.

    python3 <plugin root>/tools/doctor.py [specs/setup/README.md]
    python3 <plugin root>/tools/doctor.py --reshape   # the ledger, in the template's shape
    python3 <plugin root>/tools/doctor.py --plan    # what the plugin installed asks of this ledger
    python3 <plugin root>/tools/doctor.py --plan --write   # open that as a transaction in the upgrade ledger
    python3 <plugin root>/tools/doctor.py --finalize       # raise what the sitting answered; close it when nothing is pending
    python3 <plugin root>/tools/doctor.py --adopt [bindings] [ids…]   # setup's: rows reconciled at the plugin installed
    python3 <plugin root>/tools/doctor.py --registry  # the checks this tool knows, as id rows
    python3 <plugin root>/tools/doctor.py --validate <finished-record>   # pass two: refuse, or write and reply
    python3 <plugin root>/tools/doctor.py --check <record>               # the same exit, nothing written

The plugin root is two directories up from the skill that runs this.

Reads a consuming repository's bindings, its spec tree's listing, the latest
change number, the loop's own account of itself, and the plugin's own files;
answers every check that reads only the record; and writes every check that
needs a mind as `unanswered`, with the question and the command the bindings
name. Prints the record. Exits 0 with it, or 3 where there are no bindings.

Pass two, `--validate`, reads the record a mind finished: it answers the four
lines the reply generates, refuses the record — exit 1, naming the line — if any
id is missing, any line still reads `unanswered`, any state is off the
vocabulary, an `open` line names nothing that closes it, a `not-read` line gives
no reason, a judgment line reads `clear` with no command beside it, or the
working tree changed anything but the record; and otherwise writes the record
at the path the bindings name, carrying each line's `since` from the previous
record where its state is unchanged, and prints the reply generated from it.

**It runs only git, and never a string it read from a file.** What it runs:
`git status --porcelain --untracked-files=no` (every tracked change, staged or
not), `git rev-parse --short HEAD`, `git show HEAD:<the bindings path on the
command line>` (a cell lowered since the last commit), and the history reads of
`check:loop-followed` from a commit the record names, taken only as a hex id. A
bindings cell is text somebody typed. The commands it prints on judgment lines
are for the model, which runs them under the person's permission prompts.

Standard library only; nothing here is installed. Ships with the plugin, like
clip.py, and is located from this file rather than from an environment variable.
See specs/changes/0041 and method/requirements.md, "The ids".
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[1]  # replaced by --plugin, for a fixture standing in for the plugin
NEXT = "next"
UNRETIRED = ("", "—", "-")
LEDGER_STATES = ("automated", "not applicable", "unobserved", "deferred")
BOUNDARY_STATES = ("real", "fake", "recorded", "mocked", "unreachable")
STAMP = re.compile(r"Reconciled against livespec\W{0,4}(\d+\.\d+\.\d+)\**[^\n]{0,60}?\bon\W{0,4}(\d{4}-\d{2}-\d{2})")
ENTRY = re.compile(r"^## (\d+\.\d+\.\d+) — (\d{4}-\d{2}-\d{2})$")
# A change spec is numbered (0078-<slug>) or, since 2026-11-23-a-date-not-a-number, dated by the
# day it was written (2026-11-23-<slug>). A change is ("n", 78) or ("d", "2026-11-23").
DATED = r"\d{4}-\d{2}-\d{2}"
CHANGE = re.compile(rf"^(?:({DATED})-[a-z0-9]|(\d{{4}})-)")


def change_of(name: str) -> tuple[str, object] | None:
    """The change a spec file's name is: its day, or its number."""
    m = CHANGE.match(name)
    if not m:
        return None
    return ("d", m.group(1)) if m.group(1) else ("n", int(m.group(2)))


def shown(change: tuple[str, object]) -> str:
    return change[1] if change[0] == "d" else f"{change[1]:04d}"


def changes_after(changes: list[tuple[str, object]], cited: tuple[str, object]) -> int:
    """How many changes came after the cited one. After a number: every higher number, counting gaps
    as numbers always did, and every dated spec. After a day: every spec from a later day, so one
    written the same day is never counted."""
    dated = [c[1] for c in changes if c[0] == "d"]
    if cited[0] == "d":
        return sum(1 for day in dated if day > cited[1])
    numbers = [c[1] for c in changes if c[0] == "n"]
    return max(max(numbers, default=cited[1]) - cited[1], 0) + len(dated)
PROSE_PHRASES = ("not built yet", "not written yet", "not wired yet", "uninterviewed", "to do", "we should", "for now")
NO_CODE = re.compile(r"\bno (?:application |app |source )?code\b|\bno app\b|\bnothing to (?:measure|cover)\b")
SOURCE = (".py", ".js", ".mjs", ".ts", ".tsx", ".jsx", ".go", ".rs", ".rb", ".java", ".kt", ".swift", ".php", ".ex", ".cs", ".c", ".cpp", ".vue", ".svelte")
# Skills this plugin used to have, and what they are now. A record instructing
# by an old name is an instruction that fails silently; see specs/changes/0037.
FORMER_SKILLS = {"feedback": "todo", "doctor": "setup", "refine-personas": "refine", "refine-workflows": "refine", "refine-journeys": "refine"}
# How a person types a skill depends on the harness. Both forms with a prefix are read
# as instructions in a record; the one the reply prints is the harness's that runs this.
# See specs/changes/0080 and harnesses/.
INSTRUCTION = re.compile(r"/(?:livespec|skill):([a-z][a-z-]*)")
TYPED = {"Claude Code": "/livespec:{}", "Pi": "/skill:{}", "Copilot CLI": "/{}"}


def harness() -> str | None:
    """The harness running this, by what each page in harnesses/ says a session knows it by, or None."""
    if os.environ.get("PI_CODING_AGENT", "").lower() == "true":
        return "Pi"
    if "installed-plugins" in Path(__file__).resolve().parts:
        return "Copilot CLI"
    return "Claude Code" if os.environ.get("CLAUDECODE") else None


def typed(skill: str) -> str:
    """The command that starts a skill, as the harness running this takes it."""
    return TYPED.get(harness() or "", "livespec's {} skill").format(skill)


TWO_CHANGE_CLOCK = 2

# --- the registry ------------------------------------------------------------
#
# The checks this tool performs and the gates a ledger carries a row for, one
# entry each. checks.py holds this equal to the id table in method/requirements.md on
# every column but the three the release writes (since, retired, revised); the aliases are
# the labels ledgers used before ids existed, so a row can be matched and given
# its id. Never parsed from the table at runtime: one list, two copies, held equal
# by CI, is not the drift two derivations from prose were.

GATES = [
    ("gate:rule-to-test", "wiring", "rule → test · rule → case", "a live rule no test claims fails"),
    ("gate:test-to-rule", "wiring", "test → rule · case → rule", "a test claiming a rule that does not exist fails"),
    ("gate:planned-unclaimed", "wiring", "planned rule with a test", "a `@planned` rule or workflow that is claimed fails — the tag should have come off"),
    ("gate:feature-to-workflow", "wiring", "feature → workflow", "a feature naming no workflow, or a workflow that does not exist, fails"),
    ("gate:workflow-to-feature", "wiring", "workflow → feature", "a workflow claimed by no feature fails"),
    ("gate:workflow-walked", "wiring", "workflow → test · workflow → case (walked end to end)", "a workflow walked by no test fails"),
    ("gate:workflow-to-persona", "wiring", "workflow → persona", "a workflow naming no live persona fails"),
    ("gate:persona-to-workflow", "wiring", "persona → workflow", "a persona named by no workflow fails"),
    ("gate:journey-to-workflow", "wiring", "journey → workflow", "a journey naming a workflow that does not exist fails"),
    ("gate:workflow-to-journey", "wiring", "workflow → journey", "a workflow naming no journey warns, and does not fail"),
    ("gate:workflow-to-phase", "wiring", "", "a workflow naming a phase that no journey it names has fails; naming none passes"),
    ("gate:structure", "wiring", "structure", "one feature per file, unique ids, every rule with an example, no example outside a rule"),
    ("gate:coverage", "wiring", "coverage · coverage — lines, branches, functions", "a module under the thresholds fails"),
    ("gate:boundary-double", "boundary", "a rule-bound test doubling a boundary declared real", "a rule-bound test standing a double in for a boundary reading real fails"),
    ("gate:boundary-fake-suite", "boundary", "", "a fake row naming no suite against the real thing fails"),
    ("gate:boundary-recorded-age", "boundary", "", "a recorded row past the age the bindings set fails"),
    ("gate:boundaries-table", "boundary", "", "rule-bound tests present and no boundaries table fails"),
    ("gate:context-file-ceiling", "wiring", "", "the context file larger than the ceiling the bindings name, a context file with no ceiling row, or a ceiling above the limit the method names, fails"),
    ("gate:part-past-its-ceiling", "wiring", "", "a part larger than the ceiling the bindings' Ceilings row names, or no Ceilings row, fails"),
    ("gate:context-file-shape", "wiring", "", "the context file missing, or without its loop, its commands, or its pointer to the bindings, fails"),
    ("gate:crossing-names-a-boundary", "boundary", "", "a rule tagged as crossing a boundary the bindings declare no row for fails"),
    ("gate:skipped-test-claims-nothing", "wiring", "", "a rule-bound test marked skipped, focused or expected to fail claims no rule, and fails"),
    ("gate:fewer-ran-than-exist", "wiring", "", "the runner reporting fewer rule-bound tests than the tree holds fails"),
    ("gate:change-number-unique", "wiring", "", "two change specs sharing a number fail, whatever their slugs; a gap does not"),
    ("gate:feature-to-feature", "wiring", "", "a feature using a feature that does not exist, or carrying @uses on a rule, fails"),
    ("gate:workflow-budget", "wiring", "", "a count a workflow walk makes past the budget the policy file sets fails; a time carries no budget"),
    ("gate:workflow-regression-answered", "wiring", "", "a walk past its allowance whose workflow the pull request's Performance section does not name fails"),
    ("gate:pr-body-shape", "wiring", "", "a pull request description out of the repository's template — a heading or checkbox missing, renamed or out of order, or a heading added its rules do not allow — or naming an issue, pull request or incident by a bare number or address fails"),
    ("gate:verified-to-fire", "wiring", "both gates verified to fire", "every gate is broken on purpose and seen to fire"),
]

WIRING = [
    ("wiring:pr-report", "wiring", "the pull-request report", "the report on every pull request, unobserved until one was watched arriving"),
    ("wiring:rule-bound-measure", "wiring", "the rule-bound measure", "the rule-bound measure reported beside the gated number"),
    ("wiring:workflow-cost", "wiring", "the cost of a walk", "what the change cost each workflow walk, base against branch, on the report — unobserved until it was watched reporting a move"),
    ("wiring:run-beside-claim", "wiring", "the run beside the claim", "the report re-running the verification command and printing what it saw beside what the body says — unobserved until the two were watched disagreeing"),
]

# (id, kind, severity, meaning) — kind is mechanical or judgment.
CHECKS = [
    ("check:key-table-shape", "mechanical", "record", "every row of the template's key table is in the bindings, by its name or its graded-case form, the pull request template, the section a release publishes, how a child issue is linked to its parent and where the standing decisions are kept among them"),
    ("check:pr-body-rules", "judgment", "wiring", "the file the bindings name holds how a pull request description is written in this repository, the context file links it, and it says how each part of the plugin's description guideline is met here as that guideline now stands"),
    ("check:ledger-shape", "mechanical", "record", "the three tables and the stamp line are in the shape the template gives them, the gate and wiring rows each with the version it was reconciled at"),
    ("check:stamp-present", "mechanical", "record", "the ledger carries the version it was reconciled against"),
    ("check:stamp-derived", "mechanical", "record", "the stamp line reads the oldest version a gate or wiring row was reconciled at"),
    ("check:stamp-range", "mechanical", "record", "the entries between the stamp and the plugin installed are listed"),
    ("check:stamp-ahead", "mechanical", "record", "a stamp ahead of the plugin installed is said, and no range read"),
    ("check:range-empty-said", "mechanical", "record", "a stamp at the plugin installed is said in a line"),
    ("check:changelog-reachable", "mechanical", "record", "the plugin's changelog can be read from here"),
    ("check:entry-moved-here", "judgment", "record", "each entry in the range moved something this repository holds, or is passed over in a line"),
    ("check:row-state-legal", "mechanical", "record", "every ledger row is in one of the four states"),
    ("check:row-evidence", "mechanical", "record", "an automated or unobserved row names a command; a deferred row names its change; a row about the outside carries how it was read"),
    ("check:row-uncovered", "judgment", "wiring", "what a row leaves uncovered is named, and true"),
    ("check:number-from-config", "judgment", "wiring", "a number a gate enforces is read from the config the gate reads"),
    ("check:demand-is-a-ratchet", "judgment", "wiring", "a demand equal to today's score is reported as measured rather than chosen, unless it is the whole of what is in scope"),
    ("check:exclusions-in-config", "judgment", "wiring", "what the demand does not reach lives in the tool's config, not only in the bindings"),
    ("check:na-vs-tree", "mechanical", "record", "a not-applicable row's reason is not contradicted by the tree — no layer, or no code, where the tree has them — and a reason it cannot read is named"),
    ("check:row-per-gate", "mechanical", "wiring", "every gate in the table above has a row"),
    ("check:real-starts-here", "judgment", "boundary", "what a real row names can be started from here"),
    ("check:real-not-doubled", "judgment", "boundary", "no rule-bound test stands a double in for a boundary reading real"),
    ("check:fake-suite-green", "judgment", "boundary", "a fake row's suite against the real thing exists, and was last green when the row says"),
    ("check:recorded-age", "mechanical", "boundary", "a recorded row is within the age the bindings set"),
    ("check:mocked-clock", "mechanical", "boundary", "a mocked row is not past the two-change clock"),
    ("check:merge-blocked", "judgment", "platform", "a merge is actually blocked when the required check fails"),
    ("check:check-name", "judgment", "platform", "the required check's name is the one the platform has"),
    ("check:who-bypasses", "judgment", "platform", "who can bypass is read back, tokens and keys included"),
    ("check:credentials-present", "judgment", "platform", "a credential the bindings claim is missing is read back from where the platform keeps it"),
    ("check:merged-branch-deleted", "judgment", "platform", "the platform deletes a merged pull request's branch, so a pull request stacked on it is retargeted to the main branch"),
    ("check:merged-off-main", "judgment", "wiring", "no pull request merged since the stamp into a branch other than main is missing from main"),
    ("check:main-green", "judgment", "platform", "the main branch's pipeline is green now, and was green on every run since the last audit"),
    ("check:merge-queue", "judgment", "platform", "how several pull requests merge — the platform's queue and the event its checks run on, or the fallback's settings — is what the platform has"),
    ("check:read-back-age", "mechanical", "record", "every date the bindings say something was read back from outside the tree is no older than the last audit, which should have read it again"),
    ("check:read-back-or-not", "mechanical", "record", "every judgment line is read back with its command, or not read with why"),
    ("check:prose-phrases", "judgment", "record", "the bindings and the layers' READMEs are read for a gap in words — *not built yet*, *not written yet*, *uninterviewed*, *to do*, *we should*, *for now*"),
    ("check:second-table", "mechanical", "wiring", "the table for wiring that must never gate exists"),
    ("check:pr-report-row", "mechanical", "wiring", "it holds the row for the pull-request report"),
    ("check:rule-bound-row", "mechanical", "wiring", "it holds the row for the rule-bound measure"),
    ("check:run-row", "mechanical", "wiring", "it holds the row for the run beside the claim"),
    ("check:walk-cost-row", "mechanical", "wiring", "it holds the row for the cost of each workflow walk"),
    ("check:sketch-row", "mechanical", "record", "the bindings say which changes owe a sketch"),
    ("check:picture-row", "mechanical", "record", "the bindings say what a change here must show, and it is not the sketch row"),
    ("check:trees-row", "mechanical", "record", "the bindings say where trees live and what makes, lists and cleans them, and the context file's commands carry that command"),
    ("check:fresh-tree-green", "judgment", "wiring", "a throwaway tree made by the command the bindings name runs verification green, and the same command cleans it"),
    ("check:claim-row", "mechanical", "record", "the bindings name the marker that says an issue is taken, and the commands that put it on and list it"),
    ("check:claims-in-flight", "judgment", "record", "every open issue carrying the marker has a branch, a tree or a pull request behind it, and none is released by the audit"),
    ("check:skill-names", "mechanical", "record", "every skill the record instructs by exists in this plugin"),
    ("check:host-pin-current", "mechanical", "wiring", "where the repository pins livespec for Pi, the ref is a release tag not below the ledger's ceiling, or a non-release ref the bindings say was kept on purpose"),
    ("check:gate-current", "mechanical", "wiring", "a gate copied from livespec is the file the plugin ships, neither edited nor behind"),
    ("check:host-enabled", "mechanical", "wiring", "every host in use here — the one running the audit, and each the tree shows — loads the plugin from a committed declaration"),
    ("check:one-context-file", "mechanical", "wiring", "one instructions file at the root, so the one the gates hold is the one every host reads"),
    ("check:word-not-a-skill", "judgment", "record", "the same word used as ordinary prose is left alone"),
    ("check:loop-per-claude-md", "judgment", "record", "the context file carries every item the method asks of it, each true — its loop naming the brief, the path of a clear bug and the reader who did not write the change, its step that opens a pull request waiting for the required checks and handing back green — and its rules list carries each rule broken here since the last audit"),
    ("check:deferred-clock", "mechanical", "wiring", "no row is deferred across two changes"),
    ("check:hook-no-row", "mechanical", "record", "a local hook has no row in either table"),
    ("check:sorted-by-severity", "mechanical", "record", "what is open is reported dangerous first"),
    ("check:loop-followed", "mechanical", "record", "every change merged since the last audit has a change spec whose `spec <change>:` commit came first and whose header says what became of its sketch, or takes the light path with an issue"),
    ("check:record-only", "mechanical", "record", "the audit's corrections touched the record and nothing else"),
    ("check:last-line-command", "mechanical", "record", "where wiring is left, the last line is the command that starts the sitting, with the rows after it"),
    ("check:no-line-when-clear", "mechanical", "record", "where nothing is left for the sitting, no such line"),
]

# Four of the mechanical checks are answered by the reply and the validation
# step rather than read from a file. Until that step ships they are written
# unanswered, for the model to answer by hand, and the record says so.
GENERATED = {"check:read-back-or-not", "check:sorted-by-severity", "check:last-line-command", "check:no-line-when-clear"}

SEVERITY_ORDER = ("platform", "boundary", "wiring", "record")


def registry() -> list[dict[str, str]]:
    rows = [{"id": i, "kind": "gate", "severity": s, "aliases": a, "meaning": m} for i, s, a, m in GATES]
    rows += [{"id": i, "kind": "wiring", "severity": s, "aliases": a, "meaning": m} for i, s, a, m in WIRING]
    rows += [{"id": i, "kind": k, "severity": s, "aliases": "", "meaning": m} for i, k, s, m in CHECKS]
    return rows


# --- reading -----------------------------------------------------------------


def read(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None


def cells_of(line: str) -> list[str]:
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", line.strip().strip("|"))]


def section(text: str, heading: str) -> str:
    """The text under a heading, up to the next heading of the same or a higher level."""
    match = re.search(rf"^(#{{1,6}})\s+.*\b{re.escape(heading)}\b.*$", text, re.MULTILINE | re.IGNORECASE)
    if not match:
        return ""
    level = len(match.group(1))
    rest = text[match.end():]
    stop = re.search(rf"^#{{1,{level}}}\s+", rest, re.MULTILINE)
    return rest[: stop.start()] if stop else rest


def first_table(text: str) -> tuple[list[str], list[list[str]], list[int]]:
    """Header cells, row cells and the line offsets of the first table in `text`."""
    header: list[str] = []
    rows: list[list[str]] = []
    offsets: list[int] = []
    for number, line in enumerate(text.splitlines()):
        if not line.startswith("|"):
            if header:
                break
            continue
        if line.startswith("|--") or line.startswith("| --") or set(line.strip()) <= set("|-: "):
            continue
        if not header:
            header = cells_of(line)
            continue
        rows.append(cells_of(line))
        offsets.append(number)
    return header, rows, offsets


def key_table(text: str) -> dict[str, str]:
    """The bindings' key table: `| **Key** | value |` rows, anywhere in the file."""
    found: dict[str, str] = {}
    for line in text.splitlines():
        if line.startswith("| **"):
            cells = cells_of(line)
            if len(cells) >= 2:
                found[cells[0].strip("*").strip().lower()] = cells[1]
    return found


def state_of(cell: str, states: tuple[str, ...]) -> str:
    lowered = cell.replace("*", "").lower()
    for state in states:
        if re.search(rf"\b{re.escape(state)}\b", lowered):
            return state
    return ""


def ledger_rows(text: str, heading: str, states: tuple[str, ...], template_header: tuple[str, ...]) -> tuple[list[dict], str]:
    """The rows of one ledger table, in either shape, and which shape it was in.

    `template` — the header is the template's; `pre-template` — an older ledger
    typed before ids existed, read by position; `missing` — no table.
    """
    body = section(text, heading)
    header, rows, _ = first_table(body)
    if not header:
        return [], "missing"
    lowered = [h.lower() for h in header]
    shape = "template" if lowered[: len(template_header)] == list(template_header) else "pre-template"
    at = lowered.index("reconciled") if "reconciled" in lowered else None  # since 0094
    parsed: list[dict] = []
    for cells in rows:
        reconciled = cells[at] if at is not None and at < len(cells) else None
        cells = cells if at is None else cells[:at] + cells[at + 1:]
        if shape == "template":
            row_id = cells[0].strip("`") if cells else ""
            label = cells[1] if len(cells) > 1 else ""
            state_cell = cells[2] if len(cells) > 2 else ""
            rest = cells[4:] if len(template_header) == 5 else cells[3:]
        else:
            row_id = ""
            label = cells[0] if cells else ""
            state_cell = cells[1] if len(cells) > 1 else ""
            rest = cells[2:]
        whole = " ".join(cells)
        since_cell = cells[3] if shape == "template" and len(template_header) == 5 and len(cells) > 3 else ""
        parsed.append({
            "reconciled": reconciled,
            "since_cell": since_cell,
            "id": row_id,
            "label": label,
            "state": state_of(state_cell if shape == "template" else whole, states),
            "decided": "decided" in whole.lower(),
            "evidence": " ".join(rest),
            "text": whole,
        })
    return parsed, shape


def match_alias(label: str, entries: list[tuple[str, str, str, str]]) -> list[str]:
    """The ids whose aliases (or ids) a pre-template row's label matches."""
    needle = re.sub(r"\s+", " ", label.replace("*", "").strip().lower())
    hits: list[str] = []
    for row_id, _, aliases, _ in entries:
        candidates = [a.strip().lower() for a in aliases.split("·") if a.strip()]
        candidates.append(row_id.split(":", 1)[1].replace("-", " "))
        for candidate in candidates:
            if candidate and (needle == candidate or needle.startswith(candidate) or candidate.startswith(needle.split(" —")[0])):
                hits.append(row_id)
                break
    return hits


def changelog_entries(text: str | None) -> list[tuple[str, str]] | None:
    if text is None:
        return None
    found: list[tuple[str, str]] = []
    for line in text.splitlines():
        if line.startswith("## "):
            match = ENTRY.match(line.rstrip())
            if not match:
                return None
            found.append((match.group(1), match.group(2)))
    return found


def version_key(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in version.split("."))


def id_rows(text: str) -> list[dict[str, str]]:
    """The id table in the plugin's requirements.md — the columns the release writes."""
    start = text.find("## The ids")
    if start == -1:
        return []
    end = text.find("\n## ", start + 10)
    rows: list[dict[str, str]] = []
    for line in text[start: len(text) if end == -1 else end].splitlines():
        if not line.startswith("|") or line.startswith("|--"):
            continue
        cells = cells_of(line)
        if len(cells) < 7 or cells[0] == "id":
            continue
        rows.append({"id": cells[0].strip("`"), "since": cells[2], "retired": cells[4],
                     "revised": cells[7] if len(cells) > 7 else "—"})
    return rows


def git(root: Path, *args: str) -> str:
    """One of the two commands this tool runs. Never a string read from a file."""
    try:
        result = subprocess.run(["git", *args], capture_output=True, text=True, cwd=root, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return ""
    return result.stdout if result.returncode == 0 else ""


MANIFESTS = {
    "package.json": "javascript/typescript", "pyproject.toml": "python", "setup.py": "python",
    "requirements.txt": "python", "go.mod": "go", "Cargo.toml": "rust", "Gemfile": "ruby",
    "pom.xml": "java", "build.gradle": "java/kotlin", "composer.json": "php", "mix.exs": "elixir",
    "Package.swift": "swift",
}
BOUNDARY_HINTS = (
    ("the store", ("pg", "psycopg", "sqlalchemy", "prisma", "mongoose", "mongodb", "redis", "sqlite", "knex", "typeorm", "sequelize", "asyncpg")),
    ("the network", ("requests", "httpx", "axios", "node-fetch", "urllib3", "aiohttp", "got", "undici")),
    ("the identity", ("passport", "auth0", "jsonwebtoken", "pyjwt", "oauth", "next-auth", "authlib")),
    ("a payment service", ("stripe", "braintree", "paddle")),
    ("a queue", ("celery", "bull", "bullmq", "kafka", "rq", "pika")),
    ("object storage", ("boto3", "aws-sdk", "@aws-sdk", "google-cloud-storage")),
    ("the browser", ("playwright", "puppeteer", "selenium", "cypress")),
)


def inventory(root: Path) -> dict:
    """What the repository is made of, by its manifests — evidence for the judgment lines."""
    languages: list[str] = []
    deps: list[str] = []
    for name, language in MANIFESTS.items():
        path = root / name
        if not path.exists():
            continue
        languages.append(language)
        text = read(path) or ""
        if name == "package.json":
            try:
                data = json.loads(text)
                for key in ("dependencies", "devDependencies"):
                    deps += list((data.get(key) or {}).keys())
            except json.JSONDecodeError:
                pass
        elif name in ("requirements.txt",):
            deps += [re.split(r"[<>=!~\[ ]", line.strip())[0] for line in text.splitlines() if line.strip() and not line.startswith("#")]
        elif name == "pyproject.toml":
            deps += re.findall(r'^\s*"([A-Za-z0-9_.-]+)', text, re.MULTILINE)
        elif name == "go.mod":
            deps += re.findall(r"^\s*([\w./-]+)\s+v", text, re.MULTILINE)
        elif name == "Cargo.toml":
            deps += re.findall(r"^([A-Za-z0-9_-]+)\s*=", text, re.MULTILINE)
    lowered = [d.lower() for d in deps]
    boundaries: list[str] = []
    for label, hints in BOUNDARY_HINTS:
        if any(h in lowered for h in hints):
            boundaries.append(label)
    dirs = sorted(
        p.name for p in root.iterdir()
        if p.is_dir() and not p.name.startswith(".") and p.name not in ("node_modules", "specs", "docs", "dist", "build", "target", "venv")
    ) if root.exists() else []
    return {"languages": sorted(set(languages)), "deps": deps[:40], "boundaries": boundaries, "dirs": dirs[:12]}


# --- the context every check reads ------------------------------------------


CONTEXT_FILE_NAMES = ("AGENTS.override.md", "AGENTS.md", "CLAUDE.md")


def context_file_name(root: Path, keys: dict[str, str]) -> str:
    """The repository's context file: the one the bindings name, else the first of the three that exists, else ''.

    The order is the one Pi reads them in. See specs/changes/0079.
    """
    named = keys.get("context file", "")
    span = re.search(r"`([^`\n]+)`", named)
    name = (span.group(1) if span else named.split(" ")[0] if named else "").strip()
    if name:
        return name
    return next((n for n in CONTEXT_FILE_NAMES if (root / n).is_file()), "")


def context(root: Path, bindings_path: Path, git_reads: bool = True) -> dict:
    text = read(bindings_path) or ""
    keys = key_table(text)
    context_name = context_file_name(root, keys)
    gates, gate_shape = ledger_rows(text, "Gate wiring", LEDGER_STATES, ("id", "gate", "state", "evidence"))
    wiring, wiring_shape = ledger_rows(text, "The wiring that must never gate", LEDGER_STATES, ("id", "wiring", "state", "evidence"))
    bounds, bounds_shape = ledger_rows(text, "The boundaries", BOUNDARY_STATES, ("id", "boundary", "state", "since", "evidence"))
    stamp = STAMP.search(text)
    manifest = read(PLUGIN / ".claude-plugin" / "plugin.json")
    try:
        installed = json.loads(manifest or "{}").get("version", "")
    except json.JSONDecodeError:
        installed = ""
    changes = sorted(
        (c for p in (root / "specs" / "changes").glob("*.md") if (c := change_of(p.name))),
        key=lambda c: (c[0] == "d", c[1]),
    ) if (root / "specs" / "changes").exists() else []
    skills = sorted(p.name for p in (PLUGIN / "skills").iterdir() if (p / "SKILL.md").exists()) if (PLUGIN / "skills").exists() else []
    return {
        "root": root, "bindings_path": bindings_path, "text": text, "keys": keys,
        "gates": gates, "wiring": wiring, "bounds": bounds,
        "shapes": {"gates": gate_shape, "wiring": wiring_shape, "bounds": bounds_shape},
        "stamp": stamp.group(1) if stamp else "", "stamp_date": stamp.group(2) if stamp else "",
        "installed": installed,
        "entries": changelog_entries(read(PLUGIN / "CHANGELOG.md")),
        "ids": id_rows(read(PLUGIN / "method" / "requirements.md") or ""),
        "skills": skills,
        "own_skills": own_skills(root),
        "changes": changes,
        "latest_change": changes[-1] if changes else None,
        "context_name": context_name,
        "claude_md": (read(root / context_name) or "") if context_name else "",
        "layers": {
            layer: sorted(p.name for p in (root / "specs" / layer).glob("*") if p.is_file() and p.name != "README.md")
            for layer in ("personas", "journeys", "workflows", "features", "changes")
        },
        "diff": [] if not git_reads else [line[3:].split(" -> ")[-1].strip('"') for line in git(root, "status", "--porcelain", "--untracked-files=no").splitlines() if len(line) > 3],
        "head": git(root, "rev-parse", "--short", "HEAD").strip() if git_reads else "",
        "inventory": inventory(root),
    }


def in_shape(ctx: dict) -> bool:
    return all(shape == "template" for shape in ctx["shapes"].values())


def all_rows(ctx: dict) -> list[dict]:
    return ctx["gates"] + ctx["wiring"] + ctx["bounds"]


def not_in_shape(ctx: dict) -> tuple[str, str] | None:
    """The line every table-reading check gives where the ledger is not in shape."""
    if in_shape(ctx):
        return None
    if all(shape == "missing" for shape in ctx["shapes"].values()):
        return "n/a", "no ledger tables found — check:ledger-shape"
    return "n/a", "ledger not in the template's shape — check:ledger-shape"


# --- the mechanical checks ---------------------------------------------------


# A repository whose rules are proved by graded cases names three rows for them; see 0104.
KEY_ALIASES = {"how a test claims its rule": ("how a case names its rule",), "rule discovery": ("case discovery",),
               "what a change here must show": ("deliverable of a version",)}


def c_key_table_shape(ctx: dict) -> tuple[str, str]:
    template = key_table(read(PLUGIN / "templates" / "bindings.md") or "")
    missing = [k for k in template if k not in ctx["keys"] and not any(a in ctx["keys"] for a in KEY_ALIASES.get(k, ()))]
    if missing:
        return "open", (f"{len(missing)} of the template's {len(template)} rows missing: " + ", ".join(f"*{k}*" for k in missing)
                        + " — the setup sitting adds each, or *not applicable, decided*, with why")
    return "clear", f"all {len(template)} of the template's rows, by name or graded-case form"


def c_ledger_shape(ctx: dict) -> tuple[str, str]:
    shapes = ctx["shapes"]
    if in_shape(ctx) and any(row["reconciled"] is None for row in ctx["gates"] + ctx["wiring"]):
        return "open", "no reconciled column on the gate and wiring rows; each reads as the stamp until the sitting adds it (--reshape prints it)"
    if in_shape(ctx):
        return "clear", "three tables with the template's headers; stamp line " + ("present" if ctx["stamp"] else "absent")
    off = ", ".join(f"{name}: {shape}" for name, shape in shapes.items() if shape != "template")
    matched = sum(1 for row in ctx["gates"] + ctx["wiring"] if not row["id"] and len(match_alias(row["label"], GATES + WIRING)) == 1)
    return "open", f"{off} — {matched} row(s) match an id by alias; the sitting reshapes it (--reshape prints the tables)"


def oldest_reconciled(ctx: dict) -> tuple[str | None, list[str]]:
    """The oldest version a gate or wiring row was reconciled at, and the rows with no version (0094)."""
    versions, bad = [], []
    for row in ctx["gates"] + ctx["wiring"]:
        cell = (row["reconciled"] or "").strip("`* ")
        if row["id"].startswith("local:") and cell in ("—", "-", ""):
            continue
        if re.fullmatch(r"\d+\.\d+\.\d+", cell):
            versions.append(cell)
        else:
            bad.append(row["id"] or row["label"])
    return (min(versions, key=version_key) if versions else None), bad


def c_stamp_derived(ctx: dict) -> tuple[str, str]:
    if any(row["reconciled"] is None for row in ctx["gates"] + ctx["wiring"]):
        return "n/a", "no reconciled column — check:ledger-shape"
    oldest, bad = oldest_reconciled(ctx)
    if bad:
        return "open", f"no version in the reconciled cell of {', '.join(bad[:6])}"
    if oldest != ctx["stamp"]:
        return "open", f"the stamp line reads {ctx['stamp'] or 'nothing'} and the oldest row is reconciled at {oldest}"
    return "clear", f"the stamp line reads {oldest}, the oldest row's version"


def c_stamp_present(ctx: dict) -> tuple[str, str]:
    if ctx["stamp"]:
        return "clear", f"Reconciled against livespec {ctx['stamp']} on {ctx['stamp_date']}"
    return "open", "no `Reconciled against livespec <version> on <date>` line — the ledger records no version it was reconciled against"


def range_between(ctx: dict) -> list[str] | None:
    if not ctx["stamp"] or not ctx["installed"] or ctx["entries"] is None:
        return None
    low, high = version_key(ctx["stamp"]), version_key(ctx["installed"])
    return [v for v, _ in ctx["entries"] if low < version_key(v) <= high]


def c_stamp_range(ctx: dict) -> tuple[str, str]:
    if not ctx["stamp"]:
        return "n/a", "no stamp — check:stamp-present"
    if ctx["entries"] is None:
        return "n/a", "the changelog could not be read — check:changelog-reachable"
    if version_key(ctx["stamp"]) > version_key(ctx["installed"]):
        return "n/a", "stamp ahead of the plugin installed — check:stamp-ahead"
    between = range_between(ctx) or []
    if not between:
        return "clear", f"stamp {ctx['stamp']} is the plugin installed — nothing between"
    arrived = [row["id"] for row in ctx["ids"] if row["since"] in between]
    tail = f" · ids that arrived in the range: {', '.join(arrived)}" if arrived else ""
    return "open", f"{ctx['stamp']} → {ctx['installed']} — entries to read: {', '.join(reversed(between))}{tail}"


def c_stamp_ahead(ctx: dict) -> tuple[str, str]:
    if not ctx["stamp"] or not ctx["installed"]:
        return "n/a", "no stamp, or the plugin's own version could not be read"
    if version_key(ctx["stamp"]) > version_key(ctx["installed"]):
        return "open", f"stamp {ctx['stamp']} is ahead of the plugin installed, {ctx['installed']} — a downgrade, or a typed stamp; no range read"
    return "clear", f"stamp {ctx['stamp']} is not ahead of {ctx['installed']}"


def c_range_empty_said(ctx: dict) -> tuple[str, str]:
    if not ctx["stamp"] or not ctx["installed"]:
        return "n/a", "no stamp to compare"
    if ctx["stamp"] == ctx["installed"]:
        return "clear", f"nothing between {ctx['stamp']} and the plugin installed to reconcile"
    return "n/a", "the range is not empty — check:stamp-range"


def c_changelog_reachable(ctx: dict) -> tuple[str, str]:
    path = PLUGIN / "CHANGELOG.md"
    if ctx["entries"] is None:
        return "open", f"{path} could not be read, or a heading is not `## <version> — <date>`; the range cannot be listed"
    return "clear", f"{len(ctx['entries'])} entries, newest {ctx['entries'][0][0] if ctx['entries'] else '—'}, at {path}"


def c_row_state_legal(ctx: dict) -> tuple[str, str]:
    if (off := not_in_shape(ctx)):
        return off
    bad = [f"{row['id'] or row['label']} ({row['text'][:40]}…)" for row in ctx["gates"] + ctx["wiring"] if not row["state"]]
    bad += [f"{row['id'] or row['label']}" for row in ctx["bounds"] if not row["state"]]
    if bad:
        return "open", "state not one of the vocabulary: " + "; ".join(bad)
    return "clear", f"{len(ctx['gates'])} gate rows, {len(ctx['wiring'])} wiring rows, {len(ctx['bounds'])} boundary rows, every state legal"


def c_row_evidence(ctx: dict) -> tuple[str, str]:
    if (off := not_in_shape(ctx)):
        return off
    bad: list[str] = []
    for row in ctx["gates"] + ctx["wiring"]:
        name = row["id"] or row["label"]
        if row["state"] in ("automated", "unobserved") and "`" not in row["evidence"]:
            bad.append(f"{name} reads {row['state']} and names no command")
        if row["state"] == "deferred" and not re.search(r"since\s+\d{4}", row["text"]):
            bad.append(f"{name} is deferred and names no change")
    for row in ctx["bounds"]:
        name = row["id"] or row["label"]
        if row["state"] == "mocked" and not re.search(r"\b\d{4}\b", row["text"]):
            bad.append(f"{name} is mocked and names no change")
        if row["state"] == "recorded" and not re.search(r"\d{4}-\d{2}-\d{2}", row["text"]):
            bad.append(f"{name} is recorded and names no date")
    if bad:
        return "open", "; ".join(bad)
    return "clear", "every row carries the evidence its state owes"


LAYER_WORDS = {"personas": "persona", "journeys": "journey", "workflows": "workflow", "features": "feature", "changes": "change"}


def c_na_vs_tree(ctx: dict) -> tuple[str, str]:
    if (off := not_in_shape(ctx)):
        return off
    contradicted: list[str] = []
    unread: list[str] = []
    checked = 0
    for row in ctx["gates"] + ctx["wiring"]:
        if row["state"] != "not applicable" or row["decided"]:
            continue
        checked += 1
        text, name, read_it = row["text"].lower(), row["id"] or row["label"], False
        for layer, word in LAYER_WORDS.items():
            if re.search(rf"\bno {word}s?\b", text):
                read_it = True
                if ctx["layers"][layer]:
                    contradicted.append(f"{name} says no {word}s; specs/{layer}/ has {len(ctx['layers'][layer])}")
        if NO_CODE.search(text):
            read_it = True
            code = source_files(ctx["root"])
            if code:
                contradicted.append(f"{name} says there is no code; the tree has {len(code)} source file(s), in {', '.join(sorted({f.split('/')[0] for f in code})[:4])}")
        if not read_it:
            unread.append(name)
    if contradicted:
        return "open", "; ".join(contradicted)
    said = f"; not read against the tree, the reason naming nothing it holds: {', '.join(unread)}" if unread else ""
    return "clear", f"{checked} not-applicable row(s) read against the tree, none contradicted; decided rows left alone{said}"


def source_files(root: Path) -> list[str]:
    """Source the tree tracks, outside its specs, tests, docs and dot directories. See 0100."""
    listed = git(root, "ls-files").splitlines() or [str(p.relative_to(root)) for p in root.rglob("*") if p.is_file()]
    return [f for f in listed if f.endswith(SOURCE) and "/" in f.replace("\\", "/")
            and f.split("/")[0] not in ("specs", "tests", "test", "docs", "node_modules") and not f.startswith(".")]


def c_row_per_gate(ctx: dict) -> tuple[str, str]:
    if (off := not_in_shape(ctx)):
        return off
    retired = {row["id"]: row["retired"] for row in ctx["ids"] if row["retired"] not in UNRETIRED}
    wanted = [i for i, _, _, _ in GATES + WIRING if i not in retired]
    present = {row["id"] for row in ctx["gates"] + ctx["wiring"] if row["id"]}
    problems: list[str] = []
    missing = [i for i in wanted if i not in present]
    if missing:
        problems.append("no row for " + ", ".join(missing))
    for row in ctx["gates"] + ctx["wiring"]:
        if row["id"] in retired:
            problems.append(f"{row['id']} is retired ({retired[row['id']]}) — drop the row")
        elif row["id"] and not row["id"].startswith(("gate:", "wiring:", "local:")):
            problems.append(f"{row['id']} carries no known prefix")
        elif row["id"].startswith(("gate:", "wiring:")) and row["id"] not in wanted and row["id"] not in retired:
            problems.append(f"{row['id']} is not an id the method has")
        elif not row["id"]:
            hits = match_alias(row["label"], GATES + WIRING)
            if len(hits) == 1:
                problems.append(f"'{row['label'][:40]}' matches {hits[0]} — id not written")
            elif hits:
                problems.append(f"'{row['label'][:40]}' could be {', '.join(hits)} — unmatched")
            else:
                problems.append(f"'{row['label'][:40]}' matches no id — local: or nothing")
    if problems:
        return "open", "; ".join(problems)
    local = sum(1 for row in ctx["gates"] if row["id"].startswith("local:"))
    return "clear", f"{len(wanted)} of {len(wanted)} ids have a row" + (f"; {local} local: row(s)" if local else "")


def c_recorded_age(ctx: dict) -> tuple[str, str]:
    if (off := not_in_shape(ctx)):
        return off
    rows = [row for row in ctx["bounds"] if row["state"] == "recorded"]
    if not rows:
        return "n/a", "no boundary row reads recorded"
    problems: list[str] = []
    for row in rows:
        when = re.search(r"(\d{4}-\d{2}-\d{2})", row["text"])
        allowed = re.search(r"(\d+)\s*days?", row["text"])
        if not when or not allowed:
            problems.append(f"{row['id'] or row['label']} names no date or no age")
            continue
        age = (date.today() - date.fromisoformat(when.group(1))).days
        if age > int(allowed.group(1)):
            problems.append(f"{row['id'] or row['label']} recorded {when.group(1)}, allowed {allowed.group(1)} days, today {age}")
    if problems:
        return "open", "; ".join(problems)
    return "clear", f"{len(rows)} recorded row(s) within their age"


def clock(ctx: dict, rows: list[dict], word: str) -> tuple[str, str]:
    if not rows:
        return "clear" if word == "deferred" else "n/a", f"no row reads {word}"
    if ctx["latest_change"] is None:
        return "open", f"{len(rows)} {word} row(s) and no change specs to count against"
    problems: list[str] = []
    for row in rows:
        cited = change_cited(row)
        if cited is None:
            problems.append(f"{row['id'] or row['label']} is {word} and names no change")
            continue
        passed = changes_after(ctx["changes"], cited)
        if passed >= TWO_CHANGE_CLOCK:
            problems.append(f"{row['id'] or row['label']} {word} since {shown(cited)}, latest change {shown(ctx['latest_change'])} — {passed} changes, past the clock")
    if problems:
        return "open", "; ".join(problems)
    return "clear", f"{len(rows)} {word} row(s), none past the two-change clock (latest change {shown(ctx['latest_change'])})"


def change_cited(row: dict) -> tuple[str, object] | None:
    """The change a row has been on the clock since: its since cell, then `since <change>`, then a
    zero-padded number. A change is a day (2026-11-23, with or without its slug) or a number."""
    cell = row.get("since_cell", "").strip("`[] ")
    if (m := re.match(rf"({DATED})\b", cell)):
        return ("d", m.group(1))
    if re.fullmatch(r"\d{4}", cell):
        return ("n", int(cell))
    if (m := re.search(rf"since\s+\[?`?({DATED})\b", row["text"])):
        return ("d", m.group(1))
    match = re.search(r"since\s+\[?`?(\d{4})", row["text"]) or re.search(r"\b(0\d{3})\b", row["text"])
    return ("n", int(match.group(1))) if match else None


READ_BACK = re.compile(r"read back[^|\n]{0,80}?(\d{4}-\d{2}-\d{2})", re.I)


def c_read_back_age(ctx: dict) -> tuple[str, str]:
    """A read-back is a claim about the outside on a date; one older than the last audit was not read
    again by it. The audit's clock, not the plugin's releases: the platform moves on its own. See 0103."""
    head = RECORD_HEAD.search(read(record_path_of(ctx)) or "")
    if not head:
        return "n/a", "no previous audit to date a read-back against"
    dated = [(n, m.group(1)) for n, line in enumerate(ctx["text"].splitlines(), 1) for m in READ_BACK.finditer(line)]
    if not dated:
        return "n/a", "the bindings date no read-back"
    stale = [f"L{n} {when}" for n, when in dated if when < head.group(1)]
    if stale:
        return "open", (f"{len(stale)} of {len(dated)} read-back(s) older than the last audit on {head.group(1)}: "
                        + ", ".join(stale[:6]) + " — read each again with its command, and date it")
    return "clear", f"{len(dated)} read-back(s), none older than the last audit on {head.group(1)}"


def c_mocked_clock(ctx: dict) -> tuple[str, str]:
    if (off := not_in_shape(ctx)):
        return off
    return clock(ctx, [row for row in ctx["bounds"] if row["state"] == "mocked"], "mocked")


def c_deferred_clock(ctx: dict) -> tuple[str, str]:
    if (off := not_in_shape(ctx)):
        return off
    return clock(ctx, [row for row in ctx["gates"] + ctx["wiring"] if row["state"] == "deferred"], "deferred")


def j_prose_phrases(ctx: dict) -> tuple[str, str]:
    """The phrases, grepped in the bindings and the layers' READMEs; whether a hit is a gap is a mind's to say."""
    hits: list[str] = []
    sources = [("", ctx["text"])] + [(f"specs/{layer}/README.md:", read(ctx["root"] / "specs" / layer / "README.md") or "") for layer in LAYER_WORDS]
    for where, text in sources:
        for number, line in enumerate(text.splitlines(), 1):
            if line.startswith("|"):
                continue
            lowered = line.lower()
            for phrase in PROSE_PHRASES:
                if phrase in lowered:
                    hits.append(f"{where}L{number} '{phrase}'")
    if hits:
        return "unanswered", f"read: {len(hits)} hit(s) in the prose — " + ", ".join(hits[:8]) + (" …" if len(hits) > 8 else "") + " — each is a row on the clock, or nothing: which?"
    return "clear", "read: none of the phrases in the bindings or the layers' READMEs"


def c_second_table(ctx: dict) -> tuple[str, str]:
    if ctx["shapes"]["wiring"] == "missing":
        return "open", "no table under *The wiring that must never gate*"
    return "clear", f"present, {len(ctx['wiring'])} row(s)"


def wiring_row(ctx: dict, row_id: str, *aliases: str) -> tuple[str, str]:
    if ctx["shapes"]["wiring"] == "missing":
        return "n/a", "no second table — check:second-table"
    for row in ctx["wiring"]:
        label = row["label"].lower()
        if row["id"] == row_id or any(alias in label for alias in aliases):
            return "clear", f"{row['state'] or 'state unreadable'} — {row['evidence'][:60]}"
    return "open", f"the second table has no row for {row_id}"


def c_pr_report_row(ctx: dict) -> tuple[str, str]:
    return wiring_row(ctx, "wiring:pr-report", "pull-request report", "pull request report", "the report")


def c_rule_bound_row(ctx: dict) -> tuple[str, str]:
    return wiring_row(ctx, "wiring:rule-bound-measure", "rule-bound", "spec-bound")


def c_run_row(ctx: dict) -> tuple[str, str]:
    return wiring_row(ctx, "wiring:run-beside-claim", "run beside", "the run")


def c_walk_cost_row(ctx: dict) -> tuple[str, str]:
    return wiring_row(ctx, "wiring:workflow-cost", "cost of each workflow walk", "cost of a walk")


def c_sketch_row(ctx: dict) -> tuple[str, str]:
    for key, value in ctx["keys"].items():
        if "sketch" in key:
            return "clear", f"*{key}*: {value[:70]}"
    return "open", "no row says which changes here owe a sketch before approval"


def c_picture_row(ctx: dict) -> tuple[str, str]:
    picture = next(((k, v) for k, v in ctx["keys"].items() if "must show" in k or "deliverable" in k), None)
    sketch = next(((k, v) for k, v in ctx["keys"].items() if "sketch" in k), None)
    if not picture:
        return "open", "no row says what a change here must show"
    if sketch and sketch[1].strip() == picture[1].strip():
        return "open", f"*{picture[0]}* and *{sketch[0]}* are one answer; the picture is recorded, the sketch is drawn"
    return "clear", f"*{picture[0]}*: {picture[1][:70]}"


def trees_row(ctx: dict) -> tuple[str, str] | None:
    """The bindings' row saying where trees live and what makes them; see specs/changes/0073."""
    return next(((k, v) for k, v in ctx["keys"].items() if k.startswith("trees") or "worktree" in k), None)


def trees_command(value: str) -> str:
    """The command a trees row names: the first code span that reads as a command, not a path."""
    for span in re.findall(r"`([^`\n]+)`", value):
        if COMMAND_VERB.match(span) or (" " in span and not span.endswith("/")):
            return span.strip()
    return ""


def c_trees_row(ctx: dict) -> tuple[str, str]:
    row = trees_row(ctx)
    if not row:
        return "open", "no row says where trees live and what makes them — the setup sitting writes it"
    command = trees_command(row[1])
    if not command:
        return "clear", f"*{row[0]}* names no command and lists the steps instead: {row[1][:60]}"
    if command not in ctx["claude_md"]:
        return "open", f"*{row[0]}* names `{command}` and the context file's commands do not carry it — correct {ctx['context_name'] or 'the context file'}"
    return "clear", f"*{row[0]}*: `{command}`, and the context file carries it"


def claim_row(ctx: dict) -> tuple[str, str] | None:
    """The bindings' row naming the marker that says an issue is taken; see specs/changes/0074."""
    return next(((k, v) for k, v in ctx["keys"].items() if k.startswith("claim")), None)


def claim_marker(value: str) -> str:
    """The first code span that is no command, flag or placeholder; a label may hold a space. See 2026-12-27."""
    spans = (s.strip() for s in re.findall(r"`([^`\n]+)`", value))
    return next((s for s in spans if not (COMMAND_VERB.match(s) or s.startswith("-") or "<" in s)), "")


def c_claim_row(ctx: dict) -> tuple[str, str]:
    row = claim_row(ctx)
    if not row:
        return "open", "no row says how an issue is marked as taken — the setup sitting writes it"
    if "not applicable" in row[1].lower():
        return "clear", f"*{row[0]}*: {row[1][:70]}"
    marker = claim_marker(row[1])
    if not marker:
        return "open", f"*{row[0]}* names no marker in a code span — the row must say which label means taken"
    return "clear", f"*{row[0]}*: `{marker}`"


def skill_hits(ctx: dict) -> list[tuple[str, int, str]]:
    hits: list[tuple[str, int, str]] = []
    for name, text in ((ctx["context_name"] or "CLAUDE.md", ctx["claude_md"]), (str(ctx["bindings_path"].name), ctx["text"])):
        for number, line in enumerate(text.splitlines(), 1):
            for match in re.finditer(r"/(?:livespec|skill):([a-z][a-z-]*)|`([a-z][a-z-]*)`", line):
                word = match.group(1) or match.group(2)
                hits.append((name, number, word))
    return hits


def instructs_by(ctx: dict) -> list[tuple[str, int, str, str]]:
    """The instruction form only — /livespec:<name> or /skill:<name>, what a record tells a session to type —
    with the prefix it was written in, so an answer comes back in the same form."""
    hits: list[tuple[str, int, str, str]] = []
    for name, text in ((ctx["context_name"] or "CLAUDE.md", ctx["claude_md"]), (str(ctx["bindings_path"].name), ctx["text"])):
        for number, line in enumerate(text.splitlines(), 1):
            for match in INSTRUCTION.finditer(line):
                hits.append((name, number, match.group(0)[: -len(match.group(1))], match.group(1)))
    return hits


def own_skills(root: Path) -> set[str]:
    """The skills a repository keeps for itself where Pi loads them: every SKILL.md under .agents/skills/ or
    .pi/skills/, at any depth, by its frontmatter name or else its folder's. See specs/changes/2026-11-24."""
    names: set[str] = set()
    for folder in (root / ".agents" / "skills", root / ".pi" / "skills"):
        for path in folder.rglob("SKILL.md") if folder.is_dir() else ():
            head = re.match(r"---\n(.*?)\n---", read(path) or "", re.S)
            name = re.search(r"^name:\s*['\"]?([a-z0-9][a-z0-9-]*)", head.group(1), re.M) if head else None
            names.add(name.group(1) if name else path.parent.name)
    return names


def c_skill_names(ctx: dict) -> tuple[str, str]:
    # Under Pi every skill is typed /skill:<name>, so that form reaches the repository's own skills too.
    def known(form: str, word: str) -> bool:
        return word in ctx["skills"] or (form == "/skill:" and word in ctx.get("own_skills", ()))
    stale = [
        f"{file}:{line} {form}{word} — now {form}{FORMER_SKILLS[word]}"
        for file, line, form, word in instructs_by(ctx)
        if word in FORMER_SKILLS and not known(form, word)
    ]
    unknown = [
        f"{file}:{line} {form}{word}"
        for file, line, form, word in instructs_by(ctx)
        if not known(form, word) and word not in FORMER_SKILLS
    ]
    if stale or unknown:
        return "open", "; ".join(stale + [u + " — no such skill" for u in unknown])
    named = sorted({word for _, _, form, word in instructs_by(ctx) if known(form, word)})
    return "clear", f"{len(named)} skill(s) instructed by, all exist: {', '.join(named)}" if named else "the record instructs by no skill name"


def declared(root: Path, host: str) -> str | None:
    """What the host's committed file declares for livespec, or None. Pi's entry may be a local path
    to a livespec checkout, which is how the plugin's own repository loads itself. See 0101.
    Copilot CLI reads Claude Code's file as well as its own."""
    if host != "Pi":
        for file in [".claude/settings.json"] + ([".github/copilot/settings.json"] if host == "Copilot CLI" else []):
            try:
                enabled = json.loads(read(root / file) or "{}").get("enabledPlugins") or {}
                found = next((k for k, on in enabled.items() if k.startswith("livespec@") and on), None)
            except (json.JSONDecodeError, AttributeError):
                continue
            if found:
                return f"`{found}` in {file}"
        return None
    try:
        packages = json.loads(read(root / ".pi" / "settings.json") or "{}").get("packages") or []
    except (json.JSONDecodeError, AttributeError):
        return None
    for entry in packages:
        source = entry.get("source", "") if isinstance(entry, dict) else str(entry)
        if "livespec" in source:
            return f"`{source}` in .pi/settings.json"
        local = (root / ".pi" / source) if not source.startswith(("git:", "npm:", "http")) else None
        manifest = read(local / ".claude-plugin" / "plugin.json") if local and local.is_dir() else None
        if manifest and '"livespec"' in manifest:
            return f"`{source}` in .pi/settings.json, a livespec checkout"
    return None


def c_gate_current(ctx: dict) -> tuple[str, str]:
    shipped = (Path(__file__).resolve().parent / "gate.py").read_bytes()
    mark = shipped.split(b"\n", 2)[1]  # the docstring's first line, which a gate of their own does not carry
    for name in dict.fromkeys(re.findall(r"[\w./-]*gate\.py", ctx["text"])):
        path = ctx["root"] / name
        if path.is_file() and mark in path.read_bytes():
            if path.read_bytes() == shipped:
                return "clear", f"{name} is the file this plugin ships"
            return "open", f"{name} differs from the gate this plugin ships — replace the file, and put whatever was changed in it into specs/setup/gate.json"
    return "n/a", "the bindings name no gate copied from livespec"


def c_host_enabled(ctx: dict) -> tuple[str, str]:
    root = ctx["root"]
    hosts = {harness()} - {None}
    hosts |= {"Copilot CLI"} if (root / ".github" / "copilot" / "settings.json").is_file() else set()
    hosts |= {"Claude Code"} if (root / ".claude").is_dir() or (root / "CLAUDE.md").is_file() else set()
    hosts |= {"Pi"} if (root / ".pi").is_dir() or (root / "AGENTS.md").is_file() else set()
    if not hosts:
        return "n/a", "no harness with a page in harnesses/ runs this or shows in the tree"
    found = {host: declared(root, host) for host in sorted(hosts)}
    missing = [host for host, where in found.items() if not where]
    if missing:
        return "open", (f"{', '.join(missing)} in use here, and no committed declaration loads livespec for it — "
                        "a fresh clone gets no skill under it; the setup sitting declares it")
    return "clear", "; ".join(f"{host}: {where}" for host, where in found.items())


def project_pin(root: Path) -> str | None:
    """The ref the repository's own Pi settings pin livespec to, `@` and all; None where none is pinned. See 0106."""
    try:
        packages = json.loads(read(root / ".pi" / "settings.json") or "{}").get("packages") or []
    except (json.JSONDecodeError, AttributeError):
        return None
    for entry in packages:
        source = entry.get("source", "") if isinstance(entry, dict) else str(entry)
        if "livespec" in source and source.startswith("git:") and "@" in source.split("/")[-1]:
            return source.rsplit("@", 1)[1]
    return None


def pin_version(ctx: dict) -> str | None:
    """The release the project tag names, the cap on every raise; None with no release tag."""
    ref = project_pin(ctx["root"])
    match = re.fullmatch(r"livespec--v(\d+\.\d+\.\d+)", ref or "")
    return match.group(1) if match else None


def ceiling(ctx: dict) -> str:
    cells = [(row["reconciled"] or "").strip("`* ") for row in ctx["gates"] + ctx["wiring"] if row["id"] and not row["id"].startswith("local:")]
    return max((c for c in cells if re.fullmatch(r"\d+\.\d+\.\d+", c)), key=version_key, default=ctx["stamp"] or "")


def c_host_pin_current(ctx: dict) -> tuple[str, str]:
    ref = project_pin(ctx["root"])
    if ref is None:
        return "n/a", "the repository pins no livespec ref for Pi"
    version, top = pin_version(ctx), ceiling(ctx)
    if version is None:
        if f"decided: non-release pin kept {ref}" in ctx["text"]:
            return "n/a", f"the Pi pin {ref} is a non-release ref, kept on purpose by the bindings"
        return "open", f"the Pi pin {ref} is not a release tag: edit it by hand to a livespec--v tag, or keep it on purpose in the bindings"
    if top and later(top, version):
        return "open", f"the Pi pin is {version}, below the ledger's ceiling {top}: a Pi collaborator loads an older plugin than the ledger was reconciled with; the next sitting moves the tag"
    return "clear", f"the Pi pin is {version}, not below the ledger's ceiling {top or '—'}"


def c_one_context_file(ctx: dict) -> tuple[str, str]:
    """More than one instructions file at the root is two copies, and one of them is unread by somebody.

    Pi reads only the first of CONTEXT_FILE_NAMES in a directory, so the rest are never read under it,
    whichever one the gates hold. See specs/changes/0080.
    """
    present = [n for n in CONTEXT_FILE_NAMES if (ctx["root"] / n).is_file()]
    if not present:
        return "n/a", f"no instructions file at the root — looked for {', '.join(CONTEXT_FILE_NAMES)}"
    if len(present) == 1:
        return "clear", f"one instructions file at the root: {present[0]}"
    held = ctx["context_name"] or present[0]
    return "open", (
        f"{' and '.join(present)} are all at the root — Pi reads {present[0]} and never reads {', '.join(present[1:])}; "
        f"the gates hold {held}. Two files are two copies: the setup sitting brings them to one, and the context file row names it"
    )


def c_hook_no_row(ctx: dict) -> tuple[str, str]:
    if (off := not_in_shape(ctx)):
        return off
    rows = [row["id"] or row["label"] for row in all_rows(ctx) if re.search(r"pre-push|githooks|\bhook\b", row["text"].lower())]
    if rows:
        return "open", "a local hook is not a gate and has no row: " + ", ".join(rows)
    return "clear", "no row in any table is a hook"


SPEC_COMMIT = re.compile(rf"^spec (?:{DATED}-[a-z0-9]|\d{{4}}\b)", re.I)
ISSUE_REF = re.compile(r"#\d+|/issues/\d+|\b[A-Z][A-Z0-9]+-\d+\b")
# The numbers a forge writes: its merge line, and the "(#N)" it ends a squashed change's subject with.
# A merged branch's own commits are their author's, so their "(#N)" names an issue (see 2026-11-24).
MERGE_LINE = re.compile(r"^Merge pull request #\d+.*$|^Merged? (?:PR|branch) .*$", re.M)
SQUASH_REF = re.compile(r"\(#\d+\)\s*$", re.M)
# A release commit's whole diff: the version a manifest carries, and nothing else. See 2026-11-25.
VERSION_LINE = re.compile(r"""^[+-]\s*(?:"version"\s*:\s*"[^"]*",?|version\s*=\s*"[^"]*"|<version>[^<]*</version>)\s*$""")


def moves_only_a_version(root: Path, parent: str, change: str) -> bool:
    """A commit whose every changed line is a manifest's version — a release bot's bump, not a change."""
    diff = [line for line in git(root, "diff", "-U0", "--no-color", parent, change).splitlines()
            if line[:1] in "+-" and not line.startswith(("+++", "---"))]
    return bool(diff) and all(VERSION_LINE.match(line) for line in diff)


def changes_since_audit(ctx: dict) -> tuple[str, list[str]] | None:
    """The commit the last audit read, and each change merged onto the main line after it.

    The record is a file, so its HEAD is taken only as a hex commit id, after --end-of-options:
    nothing it says reaches git as an option. See #232."""
    head = RECORD_HEAD.search(read(record_path_of(ctx)) or "")
    if not head or not re.fullmatch(r"[0-9a-f]{7,40}", head.group(4)):
        return None
    if not git(ctx["root"], "rev-parse", "--verify", "-q", "--end-of-options", head.group(4) + "^{commit}").strip():
        return None
    return head.group(4), git(ctx["root"], "rev-list", "--first-parent", "--reverse", "--end-of-options", f"{head.group(4)}..HEAD").split()


def c_loop_followed(ctx: dict) -> tuple[str, str]:
    """The loop read from the history, never gated: a change spec, its commit first, its Sketch line;
    or the light path, an issue named. A squash merge cannot show the order. See 0098."""
    root, since = ctx["root"], changes_since_audit(ctx)
    if since is None:
        return "n/a", "no previous audit names a commit here to read the history from"
    head, changes = since
    findings = []
    for change in changes:
        parents = git(root, "rev-list", "--parents", "-n", "1", change).split()[1:]
        if not parents or (len(parents) == 1 and moves_only_a_version(root, parents[0], change)):
            continue
        branch = git(root, "rev-list", "--reverse", f"{parents[0]}..{parents[1]}").split() if len(parents) > 1 else [change]
        title = git(root, "log", "-1", "--format=%s", change).strip()
        name = f"`{change[:7]}` {title[:60]}"
        specs = [f for f in git(root, "diff", "--name-only", "--diff-filter=A", parents[0], change).splitlines()
                 if f.startswith("specs/changes/") and CHANGE.match(f.rsplit("/", 1)[-1])]
        if not specs:
            if len(parents) > 1:
                said = "\n".join(git(root, "log", "-1", "--format=%B", c) for c in [*branch, change])
            else:
                said = SQUASH_REF.sub("", git(root, "log", "-1", "--format=%B", change))
            said = MERGE_LINE.sub("", said)
            if not ISSUE_REF.search(said):
                findings.append(f"{name}: no change spec, and no issue for the light path")
            continue
        for spec in specs:
            if not re.search(r"^- \*\*Sketch:\*\*", git(root, "show", f"{change}:{spec}"), re.M):
                findings.append(f"{name}: {spec.rsplit('/', 1)[-1]} has no Sketch line")
        if len(branch) > 1:
            first = next((i for i, c in enumerate(branch) if SPEC_COMMIT.match(git(root, "log", "-1", "--format=%s", c))), None)
            early = [c for c in branch[: first if first is not None else len(branch)]
                     if any(not f.startswith("specs/") for f in git(root, "show", "--name-only", "--format=", c).splitlines())]
            if first is None:
                findings.append(f"{name}: no `spec <change>:` commit")
            elif early:
                findings.append(f"{name}: implementation committed before its spec")
    if findings:
        return "open", f"{len(findings)} of {len(changes)} change(s) since {head}: " + "; ".join(findings)
    return "clear", f"{len(changes)} change(s) since {head}, each with its spec first and a Sketch line, or an issue" if changes else f"nothing merged since the last audit at {head}"


def c_record_only(ctx: dict) -> tuple[str, str]:
    allowed = {ctx["context_name"] or "CLAUDE.md", str(ctx["bindings_path"].relative_to(ctx["root"])) if ctx["bindings_path"].is_relative_to(ctx["root"]) else ctx["bindings_path"].name}
    record = ctx["keys"].get("audit record", "")
    for token in re.findall(r"`?([\w./-]+\.md)`?", record):
        allowed.add(token)
    allowed.add(str(ledger_path(ctx).relative_to(ctx["root"])))
    strayed = [path for path in ctx["diff"] if path not in allowed]
    if strayed:
        return "open", "the working tree has changes outside the record: " + ", ".join(strayed[:6])
    return "clear", "nothing outside the record is changed in the working tree" if ctx["diff"] else "the working tree is clean"


MECHANICAL = {
    "check:key-table-shape": c_key_table_shape,
    "check:ledger-shape": c_ledger_shape,
    "check:stamp-present": c_stamp_present,
    "check:stamp-derived": c_stamp_derived,
    "check:stamp-range": c_stamp_range,
    "check:stamp-ahead": c_stamp_ahead,
    "check:range-empty-said": c_range_empty_said,
    "check:changelog-reachable": c_changelog_reachable,
    "check:row-state-legal": c_row_state_legal,
    "check:row-evidence": c_row_evidence,
    "check:na-vs-tree": c_na_vs_tree,
    "check:row-per-gate": c_row_per_gate,
    "check:recorded-age": c_recorded_age,
    "check:mocked-clock": c_mocked_clock,
    "check:read-back-age": c_read_back_age,
    "check:second-table": c_second_table,
    "check:pr-report-row": c_pr_report_row,
    "check:rule-bound-row": c_rule_bound_row,
    "check:run-row": c_run_row,
    "check:walk-cost-row": c_walk_cost_row,
    "check:sketch-row": c_sketch_row,
    "check:picture-row": c_picture_row,
    "check:trees-row": c_trees_row,
    "check:claim-row": c_claim_row,
    "check:skill-names": c_skill_names,
    "check:gate-current": c_gate_current,
    "check:host-enabled": c_host_enabled,
    "check:host-pin-current": c_host_pin_current,
    "check:one-context-file": c_one_context_file,
    "check:deferred-clock": c_deferred_clock,
    "check:hook-no-row": c_hook_no_row,
    "check:loop-followed": c_loop_followed,
    "check:record-only": c_record_only,
}


# --- the judgment lines, pre-filled -----------------------------------------


COMMAND_VERB = re.compile(r"^(gh|glab|git|curl|az|aws|docker|npm|npx|pnpm|yarn|make|python3?|pytest|go|cargo|bundle|mvn|gradle|dotnet)\b")
FENCE = re.compile(r"```[^\n]*\n(.*?)```", re.DOTALL)


def commands_in(text: str) -> list[str]:
    """The commands a piece of the bindings names — a fenced block first, inline mentions after.

    A fenced block is the read-back; an inline mention is prose about it, and
    the prose is where a section says which older command to expect nothing from.
    """
    fenced = [line.strip().split("  #", 1)[0].strip() for block in FENCE.findall(text) for line in block.splitlines()]
    inline = re.findall(r"`([^`\n]+)`", re.sub(FENCE, "", text))
    return [c for c in fenced + inline if COMMAND_VERB.match(c)]


def j_entry_moved_here(ctx: dict) -> tuple[str, str]:
    between = range_between(ctx)
    if not between:
        return "n/a", "no entries between the stamp and the plugin installed"
    return "unanswered", f"read: CHANGELOG.md entries {', '.join(reversed(between))} — which moved something this repository holds? one line each"


def j_row_uncovered(ctx: dict) -> tuple[str, str]:
    inv = ctx["inventory"]
    named: list[str] = []
    for row in ctx["gates"]:
        if row["state"] == "automated":
            named += [lang for lang in ("python", "typescript", "javascript", "go", "rust", "ruby", "java", "kotlin", "php", "elixir", "swift") if lang in row["text"].lower()]
    tree = ", ".join(inv["languages"]) or "no manifest recognised"
    rows = ", ".join(sorted(set(named))) or "no language named"
    labels = " ".join(row["label"].lower() + " " + row["text"].lower() for row in ctx["bounds"])
    unnamed = [hint for hint in inv["boundaries"] if hint.split()[-1] not in labels]
    tail = f"; the dependencies reach {', '.join(unnamed)} and no boundary row names it" if unnamed else ""
    return "unanswered", f"tree by manifests: {tree}; top-level: {', '.join(inv['dirs']) or '—'}; the automated rows name: {rows}{tail} — is what each row leaves uncovered named, and true?"


def coverage_rows(ctx: dict) -> list[tuple[str, str]]:
    return [(k, v) for k, v in ctx["keys"].items() if "coverage" in k]


def j_number_from_config(ctx: dict) -> tuple[str, str]:
    rows = coverage_rows(ctx)
    if not rows or all(re.search(r"\bnone\b|not applicable", v.lower()) for _, v in rows):
        return "n/a", "no coverage gate here"
    configs = [c for _, v in rows for c in re.findall(r"`([\w./-]+\.(?:json|js|ts|toml|cfg|ini|yaml|yml|xml))`", v)]
    return "unanswered", ("open: " + ", ".join(configs) if configs else "the coverage rows name no config file — open the one the gate reads") + " — read the demand from it, not from the row"


def j_demand_is_a_ratchet(ctx: dict) -> tuple[str, str]:
    rows = coverage_rows(ctx)
    if not rows or all(re.search(r"\bnone\b|not applicable", v.lower()) for _, v in rows):
        return "n/a", "no coverage gate here"
    cmds = [c for _, v in rows for c in commands_in(v)]
    return "unanswered", ("run: " + cmds[0] if cmds else "run the coverage command the bindings name") + " — is the demand today's score (a ratchet), or the whole of what is in scope?"


def j_exclusions_in_config(ctx: dict) -> tuple[str, str]:
    rows = coverage_rows(ctx)
    if not rows or all(re.search(r"\bnone\b|not applicable", v.lower()) for _, v in rows):
        return "n/a", "no coverage gate here"
    listed = [k for k, _ in rows if "not reach" in k or "not cover" in k]
    return "unanswered", ("the bindings list what coverage does not reach under *" + listed[0] + "*; " if listed else "") + "does the tool's own config exclude the same, or is the list here the only copy?"


def boundary_lines(ctx: dict, state: str, ask: str) -> tuple[str, str]:
    rows = [row for row in ctx["bounds"] if row["state"] == state]
    if not rows:
        return "n/a", f"no boundary row reads {state}"
    parts = []
    for row in rows:
        cmds = commands_in(row["text"])
        parts.append(f"{row['id'] or row['label']}: " + (f"run: {cmds[0]}" if cmds else "the row names no command; name what starts it"))
    return "unanswered", f"{ask} — " + "; ".join(parts)


def j_real_starts_here(ctx: dict) -> tuple[str, str]:
    return boundary_lines(ctx, "real", "does what the row names start from here?")


def j_real_not_doubled(ctx: dict) -> tuple[str, str]:
    if not any(row["state"] == "real" for row in ctx["bounds"]):
        return "n/a", "no boundary row reads real"
    trace = ctx["keys"].get("traceability gate", "")
    cmds = commands_in(trace)
    return "unanswered", (f"run your traceability gate: {cmds[0]}" if cmds else "run the traceability gate the bindings name") + " — does any rule-bound test stand a double in for a real boundary?"


def j_fake_suite_green(ctx: dict) -> tuple[str, str]:
    return boundary_lines(ctx, "fake", "does the suite against the real thing exist, and when was it last green?")


def platform_line(ctx: dict, question: str, prefer: tuple[str, ...] = ()) -> tuple[str, str]:
    """A platform question, handed the read-back command that names its subject where one does, else the first."""
    text = section(ctx["text"], "Branch protection") or ""
    cmds = commands_in(text)
    if not cmds:
        for key in ("required checks", "branch protection"):
            cmds += commands_in(ctx["keys"].get(key, ""))
    if cmds:
        chosen = next((c for c in cmds if any(word in c for word in prefer)), cmds[0])
        return "unanswered", f"run: {chosen} — {question}"
    return "unanswered", f"{question} — the bindings name no read-back command; the row must name one before this can be read"


def j_merge_blocked(ctx: dict) -> tuple[str, str]:
    return platform_line(ctx, "is a merge actually blocked when the required check fails?")


def j_check_name(ctx: dict) -> tuple[str, str]:
    return platform_line(ctx, "is the required check's name the one the platform has, not the workflow's filename?")


def j_who_bypasses(ctx: dict) -> tuple[str, str]:
    return platform_line(ctx, "who can bypass, tokens and keys included?")


def j_credentials_present(ctx: dict) -> tuple[str, str]:
    missing = re.compile(r"\b(token|credential|secret|key)s?\b[^.|]{0,40}\b(is missing|is not set|does not exist|is absent|unset)\b|\b(missing|no)\s+(token|secret)\b")
    claims = [f"L{n}" for n, line in enumerate(ctx["text"].splitlines(), 1) if missing.search(line.lower())]
    if not claims:
        return "n/a", "the bindings claim no credential is missing"
    return platform_line(ctx, f"the bindings claim a credential is missing at {', '.join(claims[:4])} — is it present where the platform keeps it?")


def j_merged_branch_deleted(ctx: dict) -> tuple[str, str]:
    return platform_line(ctx, "does the platform delete a merged pull request's branch, so a pull request stacked on it is retargeted to the main branch? off is open",
                         prefer=("delete_branch", "settings"))


def j_merged_off_main(ctx: dict) -> tuple[str, str]:
    since = f"since {ctx['stamp_date']}" if ctx["stamp_date"] else "since the bindings were written (no stamp date)"
    status, evidence = platform_line(ctx, (
        f"list the pull requests merged {since} whose base was not the main branch; for each, is its head commit on "
        "the main branch? list each that is not, with its base and the commit, and move nothing"), prefer=("pulls", "prs", "pr list"))
    return status, evidence


def merges_row(ctx: dict) -> tuple[str, str] | None:
    """The bindings' row saying how several pull requests merge; see specs/changes/0076."""
    return next(((k, v) for k, v in ctx["keys"].items() if k.startswith("several merges") or "merge queue" in k), None)


def j_merge_queue(ctx: dict) -> tuple[str, str]:
    row = merges_row(ctx)
    if not row:
        return "open", "no row says how several pull requests merge — the setup sitting writes it"
    if "not available" in row[1].lower():
        question = ("no queue, by the row: are the fallback's settings — updating a branch from main, merging once green — "
                    "both on as the platform has them? either off is open")
    else:
        question = ("the queue, by the row: is it required on the main branch as the platform has it, and do the required "
                    "checks run on the queue's own event in the pipeline? either missing is open")
    read_back = [c for c in commands_in(row[1]) if any(w in c for w in ("api", "settings", "protection", "ruleset"))]
    if read_back:
        return "unanswered", f"run: {read_back[0]} — {question}"
    return platform_line(ctx, question, prefer=("merge_queue", "allow_update_branch", "settings"))


def j_main_green(ctx: dict) -> tuple[str, str]:
    """Whether what is released was green, read from the platform's own runs; see specs/changes/0099."""
    row = next((v for k, v in ctx["keys"].items() if k.startswith("the main branch's runs")), None)
    if row is None:
        return "open", "no row says how the main branch's runs are read — the setup sitting writes it"
    if "not applicable" in row.lower():
        return "n/a", f"the row: {row[:120]}"
    head = RECORD_HEAD.search(read(record_path_of(ctx)) or "")
    since = f"since the last audit on {head.group(1)}" if head else "in what the command lists"
    commands = commands_in(row)
    question = f"is the latest run on the main branch green, and was every run {since}? a red one is open, naming the first and the last"
    return ("unanswered", f"run: {commands[0]} — {question}") if commands else ("open", "the row names no command that lists the runs")


def j_word_not_a_skill(ctx: dict) -> tuple[str, str]:
    old_names = [f"{f}:{n} `{w}` (now `{FORMER_SKILLS[w]}`)" for f, n, w in skill_hits(ctx) if w in FORMER_SKILLS and w not in ctx["skills"]]
    prose = [f"{f}:{n} `{w}`" for f, n, w in skill_hits(ctx) if w in ctx["skills"] and not re.search(rf"/(?:livespec|skill):{w}\b", (ctx["claude_md"] if f == (ctx["context_name"] or "CLAUDE.md") else ctx["text"]).splitlines()[n - 1])]
    if not old_names and not prose:
        return "n/a", "no skill name appears as ordinary prose"
    parts = []
    if old_names:
        parts.append("a name this plugin no longer has, in prose: " + ", ".join(old_names[:6]) + " — an instruction to correct, or a dated account to leave as written?")
    if prose:
        parts.append("confirm these are the word as prose and leave them alone: " + ", ".join(prose[:8]))
    return "unanswered", " · ".join(parts)


def j_loop_per_claude_md(ctx: dict) -> tuple[str, str]:
    if not ctx["claude_md"]:
        return "unanswered", (f"no context file at the root — looked for {', '.join(CONTEXT_FILE_NAMES)}, and the bindings name none; "
                              "read method/claude-md.md for what the loop's account must carry")
    asked = re.findall(r"^\*\*(\d+)\. ", section(read(PLUGIN / "method" / "claude-md.md") or "", "What must be there"), re.M)
    state, evidence = c_loop_followed(ctx)
    broken = sorted({rule for finding, rule in (("no change spec", "spec before code"), ("before its spec", "spec before code"),
                                                ("no Sketch line", "the sketch's line")) if state == "open" and finding in evidence})
    rules = f" Its rules list: does it carry {', '.join(broken)}, broken here since the last audit (check:loop-followed)?" if broken else ""
    return "unanswered", (f"read {ctx['context_name']} ({len(ctx['claude_md'].splitlines())} lines) against all {len(asked) or 'the'} items of "
                          f"method/claude-md.md's *What must be there*, not the loop alone — each there, and true now?{rules} "
                          "A line that is record is corrected; a rewrite is the sitting's")


def j_fresh_tree_green(ctx: dict) -> tuple[str, str]:
    row = trees_row(ctx)
    if not row:
        return "n/a", "no trees row to prove — see check:trees-row"
    command = trees_command(row[1])
    verify = next(iter(commands_in(ctx["keys"].get("verification", ""))), "the verification command")
    if not command:
        return "unanswered", f"the row lists steps, not a command: make a throwaway tree outside this checkout by those steps, run {verify} in it, remove it — green, and the tree list as it was?"
    return "unanswered", f"run: {command} new <throwaway>, then {verify} in it, then {command} clean — green, and the tree list as it was? clean nothing but the throwaway"


def j_pr_body_rules(ctx: dict) -> tuple[str, str]:
    """The repository's own description rules: named, there, linked, then read. See 2026-11-23-the-rules-in-the-repository."""
    row = ctx["keys"].get("pull request description rules", "")
    if not row:
        return "open", ("no *Pull request description rules* row — the sitting writes the file from the plugin's "
                        "`templates/pull-request.md` for this repository and names it")
    named = next(iter(re.findall(r"`?([\w./-]+\.md)`?", row)), "")
    if not named or not (ctx["root"] / named).is_file():
        return "open", f"the row names `{named or 'no file'}`, which is not there — the sitting writes it from `templates/pull-request.md`"
    if named not in ctx["claude_md"] and Path(named).name not in ctx["claude_md"]:
        return "open", (f"`{ctx['context_name'] or 'the context file'}` does not link `{named}` — an agent that never loads the plugin "
                        "would never find it; its step that opens a pull request links it")
    return "unanswered", (f"read: `{named}` against `method/repository.md`'s *And the point, before the evidence* and "
                          "`templates/pull-request.md` as they now stand — does it say, in this repository's terms, each part: "
                          "the template's fields and where the rest goes, the point, the closing line and how references are "
                          "written, what else a body carries here, the length, what is left out, and the steps before publishing; "
                          "and is each true now? A gap is the sitting's to write")


def j_claims_in_flight(ctx: dict) -> tuple[str, str]:
    row = claim_row(ctx)
    if not row:
        return "n/a", "no claim row to read — see check:claim-row"
    if "not applicable" in row[1].lower():
        return "n/a", f"*{row[0]}* is not applicable here"
    marker = claim_marker(row[1]) or "the marker"
    listing = next((c for c in commands_in(row[1]) if "list" in c), "the tracker's issue list")
    return "unanswered", (
        f"run: {listing} — for each open issue carrying `{marker}`, read its claim comment's branch against the "
        "repository's list of trees, the remote's branches and the open pull requests; list each with all three gone, "
        "with its age and session; a marker the tracker lacks is open; release none"
    )


def j_generated(ctx: dict) -> tuple[str, str]:
    return "unanswered", "generated by --validate from the finished record — leave this line as it is"


JUDGMENT = {
    "check:entry-moved-here": j_entry_moved_here,
    "check:prose-phrases": j_prose_phrases,
    "check:row-uncovered": j_row_uncovered,
    "check:number-from-config": j_number_from_config,
    "check:demand-is-a-ratchet": j_demand_is_a_ratchet,
    "check:exclusions-in-config": j_exclusions_in_config,
    "check:real-starts-here": j_real_starts_here,
    "check:real-not-doubled": j_real_not_doubled,
    "check:fake-suite-green": j_fake_suite_green,
    "check:merge-blocked": j_merge_blocked,
    "check:check-name": j_check_name,
    "check:who-bypasses": j_who_bypasses,
    "check:credentials-present": j_credentials_present,
    "check:merged-branch-deleted": j_merged_branch_deleted,
    "check:merged-off-main": j_merged_off_main,
    "check:main-green": j_main_green,
    "check:merge-queue": j_merge_queue,
    "check:word-not-a-skill": j_word_not_a_skill,
    "check:loop-per-claude-md": j_loop_per_claude_md,
    "check:fresh-tree-green": j_fresh_tree_green,
    "check:claims-in-flight": j_claims_in_flight,
    "check:pr-body-rules": j_pr_body_rules,
}


# --- the record --------------------------------------------------------------


def emit(ctx: dict) -> list[dict[str, str]]:
    """One line per check id, in the registry's order."""
    lines: list[dict[str, str]] = []
    for check_id, kind, severity, _ in CHECKS:
        if check_id in GENERATED:
            state, evidence = j_generated(ctx)
            who = "reply"
        elif kind == "mechanical":
            state, evidence = MECHANICAL[check_id](ctx)
            who = "script"
        else:
            state, evidence = JUDGMENT[check_id](ctx)
            who = "model" if state == "unanswered" else "script"
        lines.append({"id": check_id, "state": state, "severity": severity, "evidence": evidence, "who": who})
    return lines


def render(ctx: dict, lines: list[dict[str, str]]) -> str:
    today = date.today().isoformat()
    head = f"**Audited {today} · livespec {ctx['installed'] or '?'} · stamp {ctx['stamp'] or 'none'} · HEAD {ctx['head'] or '?'}**"
    answered = sum(1 for line in lines if line["state"] != "unanswered")
    out = ["# Audit record", "", head, "", f"{len(lines)} checks · {answered} answered by the script · {len(lines) - answered} for a mind", "",
           "| id | state | since | evidence |", "|---|---|---|---|"]
    for line in lines:
        evidence = line["evidence"].replace("|", "\\|")
        out.append(f"| `{line['id']}` | {line['state']} | {today} | {evidence} · ← {line['who']} |")
    return "\n".join(out) + "\n"


def reshape(ctx: dict) -> str:
    """The three tables in the template's shape, rows verbatim, ids from the aliases."""
    out: list[str] = []
    out.append(f"**Reconciled against livespec {ctx['stamp'] or '<version>'} on {ctx['stamp_date'] or '<date>'}.**\n")
    cell = ctx["stamp"] or "<version>"
    out.append("| id | gate | state | evidence | reconciled |\n|---|---|---|---|---|")
    present: set[str] = set()
    for row in ctx["gates"]:
        row_id = row["id"]
        if not row_id:
            hits = match_alias(row["label"], GATES)
            row_id = hits[0] if len(hits) == 1 else (f"local:<{'|'.join(hits) if hits else 'name'}>")
        present.add(row_id)
        out.append(f"| `{row_id}` | {row['label']} | {row['state'] or '<state>'} | {row['evidence']} | {row['reconciled'] or cell} |")
    for gate_id, _, _, meaning in GATES:
        if gate_id not in present:
            out.append(f"| `{gate_id}` | {meaning} | <state> | <command, or why not> | {cell} |")
    out.append("\n### The wiring that must never gate\n\n| id | wiring | state | evidence | reconciled |\n|---|---|---|---|---|")
    for row in ctx["wiring"]:
        hits = match_alias(row["label"], WIRING)
        row_id = row["id"] or (hits[0] if len(hits) == 1 else "wiring:<name>")
        out.append(f"| `{row_id}` | {row['label']} | {row['state'] or '<state>'} | {row['evidence']} | {row['reconciled'] or cell} |")
    out.append("\n### The boundaries\n\n| id | boundary | state | since | evidence |\n|---|---|---|---|---|")
    for row in ctx["bounds"]:
        since = re.search(rf"\b({DATED}-[a-z0-9][a-z0-9-]*|\d{{4}})\b", row["text"])
        slug = re.sub(r"[^a-z0-9]+", "-", row["label"].lower()).strip("-") or "name"
        out.append(f"| `{row['id'] or 'boundary:' + slug}` | {row['label']} | {row['state'] or '<state>'} | {since.group(1) if since else '<change>'} | {row['evidence']} |")
    return "\n".join(out) + "\n"


def later(version: str, than: str) -> bool:
    """`version` is a release after `than`; `next`, a blank or an unparsable cell is not."""
    try:
        return version_key(version) > version_key(than)
    except ValueError:
        return False


def planned(ctx: dict) -> list[dict[str, str]]:
    """What the plugin installed asks of this ledger, computed from requirements.md: no changelog read.

    A gate or wiring row is owed when its id arrived or was revised after the row's own reconciled
    version (the stamp where there is no column), or when it has no row; a retired id with a row is
    owed its removal; a check is owed an answer when it arrived or was revised after the version it
    was last answered at — its entry in the upgrade ledger, else the ledger's baseline, else the
    stamp. Each item is keyed `<id>@<event>:<version>`. See 0095 and 0105.
    """
    rows = {row["id"]: row for row in ctx["gates"] + ctx["wiring"] if row["id"]}
    ledger = parse_ledger(read(ledger_path(ctx)) or "")
    items: list[dict[str, str]] = []
    add = lambda i, action, event, version, note: items.append(
        {"key": f"{i}@{event}:{version}", "id": i, "action": action, "note": note})
    for entry in ctx["ids"]:
        i, since, revised, retired = entry["id"], entry["since"], entry["revised"], entry["retired"]
        if i.startswith("check:"):
            answered = ledger["answers"].get(i) or ledger["baseline"] or ctx["stamp"]
            if retired in ("", "—", "-") and answered and (later(since, answered) or later(revised, answered)):
                event, version = ("revised", revised) if later(revised, since) else ("since", since)
                add(i, "answer", event, version, f"answered at {answered}")
            continue
        if retired not in ("", "—", "-"):
            if i in rows:
                # The row named something here: drop it with the row, or the repository keeps
                # running and describing a gate nobody asks for. See 2026-11-23-a-retired-gate-leaves-nothing.
                named = commands_in(rows[i].get("evidence") or rows[i].get("text") or "")
                replaced = retired.split("→", 1)[1].strip() if "→" in retired else ""
                add(i, "retire", "retired", retired.split(" ")[0],
                    "drop the row, and in the same commit what it named here" + (f" ({', '.join(named[:2])})" if named else "")
                    + ": its command, its fault and the prose describing it" + (f" — {replaced}" if replaced else ""))
            continue
        row = rows.get(i)
        at = ((row or {}).get("reconciled") or ctx["stamp"] or "").strip("`* ")
        if row is None:
            add(i, "wire", "since", since, "no row")
        elif later(since, at):
            add(i, "wire", "since", since, f"row at {at}")
        elif later(revised, at):
            add(i, "reprove", "revised", revised, f"row at {at}")
    return items


def plan(ctx: dict) -> list[str]:
    return [f"{item['action']:<7} {item['id']}  ({item['key'].split('@', 1)[1]}; {item['note']})" for item in planned(ctx)]


# --- the upgrade ledger: the transaction on file, so a sitting resumes from it --

LEDGER = "specs/setup/upgrade.md"
OUTCOMES = ("pending", "wired", "reproven", "built", "deferred", "decided", "retired", "read-back", "failed")
ANSWERED = set(OUTCOMES) - {"pending", "failed"}
ROW_LEVEL = ("check:row-per-gate", "check:row-state-legal", "check:row-evidence", "check:deferred-clock", "check:na-vs-tree", "check:row-uncovered")


def ledger_path(ctx: dict) -> Path:
    """Where the bindings say the upgrade ledger lives; the template's default otherwise."""
    named = re.search(r"([\w./-]+\.md)", ctx["keys"].get("upgrade ledger", ""))
    return ctx["root"] / (named.group(1) if named else LEDGER)


def parse_ledger(text: str) -> dict:
    ledger: dict = {"baseline": "", "answers": {}, "sittings": [], "state": "", "from": "", "to": "", "items": [], "snapshot": {}}
    baseline = re.search(r"^Answers baseline: (\S+)", text, re.M)
    ledger["baseline"] = baseline.group(1) if baseline else ""
    head = re.search(r"^\*\*(open|closed)\*\* · from (\S+) · to (\S+)", text, re.M)
    if head:
        ledger["state"], ledger["from"], ledger["to"] = head.groups()
    part = ""
    for line in text.splitlines():
        if line.startswith("#"):
            part = line.lstrip("# ").strip().lower()
            continue
        cells = cells_of(line) if line.startswith("| ") and not line.startswith("|---") else None
        if not cells or cells[0] in ("check", "#", "item", "row"):
            continue
        if part == "answers" and len(cells) >= 2:
            ledger["answers"][cells[0].strip("`")] = cells[1]
        elif part == "sittings" and len(cells) >= 4:
            ledger["sittings"].append(cells[:4])
        elif part == "transaction" and len(cells) >= 5:
            ledger["items"].append({"key": cells[0].strip("`"), "kind": cells[1], "outcome": cells[2], "finalized": cells[3], "evidence": cells[4]})
        elif part == "snapshot" and len(cells) >= 2:
            ledger["snapshot"][cells[0].strip("`")] = cells[1]
    return ledger


def render_ledger(ledger: dict) -> str:
    esc = lambda text: str(text).replace("|", "\\|")
    out = ["# Upgrade ledger", "",
           "Written by `doctor.py`: `--plan --write` opens a transaction, each item's own commit writes its outcome and",
           "evidence, `--finalize` raises what was answered and closes it. Answers and Sittings carry over.", "",
           f"Answers baseline: {ledger['baseline']}", "", "## Answers", "", "| check | answered |", "|---|---|"]
    out += [f"| `{i}` | {v} |" for i, v in sorted(ledger["answers"].items())]
    out += ["", "## Sittings", "", "| # | date | from → to | left pending |", "|---|---|---|---|"]
    out += ["| " + " | ".join(esc(c) for c in row) + " |" for row in ledger["sittings"]]
    if ledger["state"]:
        out += ["", "## Transaction", "", f"**{ledger['state']}** · from {ledger['from']} · to {ledger['to']}", "",
                "| item | kind | outcome | finalized | evidence |", "|---|---|---|---|---|"]
        out += [f"| `{i['key']}` | {i['kind']} | {i['outcome']} | {i['finalized']} | {esc(i['evidence'])} |" for i in ledger["items"]]
        out += ["", "### Snapshot", "", "| row | reconciled |", "|---|---|"]
        out += [f"| `{r}` | {v} |" for r, v in ledger["snapshot"].items()]
    return "\n".join(out) + "\n"


def open_transaction(ctx: dict) -> tuple[int, str]:
    """`--plan --write`: a new transaction from the plan, or `--extend` an open one to the plugin installed."""
    path, ledger = ledger_path(ctx), parse_ledger(read(ledger_path(ctx)) or "")
    extend = ledger["state"] == "open"
    if extend and ledger["to"] == ctx["installed"]:
        return 1, f"a transaction is open, {ledger['from']} → {ledger['to']}, in {path.name}: resume it, then --finalize"
    if extend and later(ledger["to"], ctx["installed"]):
        return 1, f"the open transaction is to {ledger['to']}, and this session loads {ctx['installed']}: update the plugin first"
    if not ledger["baseline"]:
        ledger["baseline"] = ctx["stamp"] or ctx["installed"]
    if not extend:
        ledger.update({"state": "open", "from": ctx["stamp"] or "?", "items": [],
                       "snapshot": {row["id"]: row["reconciled"] or "" for row in ctx["gates"] + ctx["wiring"] if row["id"]}})
    known = {item["key"] for item in ledger["items"]}
    added = [item for item in planned(ctx) if item["key"] not in known]
    ledger["items"] += [{"key": i["key"], "kind": "requirement", "outcome": "pending", "finalized": "no", "evidence": ""} for i in added]
    tag = pin_version(ctx)
    if tag and later(ctx["installed"], tag):
        sitting = len(ledger["sittings"]) + 1
        ledger["items"].append({"key": f"host:tag@{ctx['installed']}@sitting#{sitting}", "kind": "host", "outcome": "pending", "finalized": "no",
                                "evidence": f"the Pi tag is {tag}: move it to livespec--v{ctx['installed']} once ls-remote shows the tag"})
    ledger["to"] = ctx["installed"]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_ledger(ledger), encoding="utf-8")
    return 0, f"{'extended' if extend else 'opened'} {ledger['from']} → {ledger['to']} in {path.relative_to(ctx['root'])}: {len(added)} item(s) added, {len(ledger['items'])} in all"


def finalize(ctx: dict) -> tuple[int, str]:
    """Close what the sitting answered, against the record the report just wrote: veto an answered row
    a row-level line still finds, raise the rows left answered and every row no item names — the range
    asked nothing of it — answer each check read clear or n/a, append the sitting, and close the
    transaction when nothing is pending. Never lowers a cell. See 0105, 2026-11-25."""
    path = ledger_path(ctx)
    ledger = parse_ledger(read(path) or "")
    if ledger["state"] != "open":
        return 1, f"no open transaction in {path.name} to finalize"
    if ledger["to"] != ctx["installed"]:
        return 1, f"the transaction is to {ledger['to']} and this session loads {ctx['installed']}: finalize under {ledger['to']}"
    bad = [i["key"] for i in ledger["items"] if i["outcome"] not in OUTCOMES]
    bare = [i["key"] for i in ledger["items"] if i["outcome"] in ANSWERED - {"read-back"} and not i["evidence"].strip()]
    if bad or bare:
        return 1, "; ".join([f"{k}: an outcome off the vocabulary" for k in bad] + [f"{k}: answered with no evidence" for k in bare])
    record = read(record_path_of(ctx)) or ""
    head = RECORD_HEAD.search(record)
    if not head or head.group(4) != ctx["head"]:
        return 1, f"the record is not of HEAD {ctx['head'] or '?'}: report again on this commit, --validate it, then --finalize"
    lines = {line["id"]: line for line in parse_record(record)[1]}
    finding = lambda line: line and line["state"] in ("open", "not-read")
    raise_ids: set[str] = set()
    cap = pin_version(ctx)
    to = min(ledger["to"], cap, key=version_key) if cap else ledger["to"]
    for item in ledger["items"]:
        if item["finalized"] == "yes" or item["kind"] == "host":
            continue
        item_id = item["key"].split("@", 1)[0]
        event = item["key"].rsplit(":", 1)[-1]
        if item_id.startswith("check:"):
            line = lines.get(item_id)
            if line and line["state"] in ("clear", "n/a"):
                item.update(outcome="read-back", evidence=f"the after-record: {line['state']}")
            elif item["outcome"] in ANSWERED:
                item["outcome"] = "pending"
        elif item["outcome"] in ANSWERED and any(finding(lines.get(c)) and item_id in lines[c]["evidence"] for c in ROW_LEVEL):
            item["outcome"] = "pending"
        if item["outcome"] in ANSWERED and not item_id.startswith("check:") and later(event, to):
            item["finalized"] = "held"
            continue
        if item["outcome"] in ANSWERED:
            item["finalized"] = "yes"
            if item_id.startswith("check:"):
                ledger["answers"][item_id] = ledger["to"]
            elif item["outcome"] != "retired":
                raise_ids.add(item_id)
    named = {i["key"].split("@", 1)[0] for i in ledger["items"]}
    listed = {i["id"] for i in ctx["ids"] if i.get("retired", "—") in ("—", "")}
    raise_ids |= {row["id"] for row in ctx["gates"] + ctx["wiring"] if row["id"] in listed - named}
    level = {row["id"] for row in ctx["gates"] + ctx["wiring"] if row["id"] and not later(to, (row["reconciled"] or "0.0.0").strip("`* "))}
    raise_ids -= level
    if raise_ids:
        text, _ = adopt(ctx["text"], to, date.today().isoformat(), raise_ids)
        ctx["bindings_path"].write_text(text, encoding="utf-8")
    pending = [i["key"] for i in ledger["items"] if i["kind"] != "host" and (i["outcome"] not in ANSWERED or i["finalized"] == "held")]
    ledger["sittings"].append([str(len(ledger["sittings"]) + 1), date.today().isoformat(), f"{ledger['from']} → {ledger['to']}", ", ".join(pending) or "—"])
    if not pending:
        ledger["state"] = "closed"
    path.write_text(render_ledger(ledger), encoding="utf-8")
    return 0, (f"sitting #{len(ledger['sittings'])}: {len(raise_ids)} row(s) raised to {to}"
               + (f" (held at the Pi tag {cap})" if to != ledger["to"] else "") + f", {len(pending)} pending"
               + ("; the transaction is closed" if not pending else "; it stays open for the next sitting")
               + " — report again, so the record reads the raised rows")


def adopt(text: str, version: str, today: str, only: set[str]) -> tuple[str, list[str]]:
    """Setup's write, never the audit's: the rows it reconciled (all, or the ids given), then the
    stamp line as the oldest, dated today. A `local:` row keeps its cell. See 0094."""
    lines, at, done = text.split("\n"), None, []
    for index, line in enumerate(lines):
        cells = cells_of(line) if line.startswith("|") else None
        if cells and "reconciled" in [c.lower() for c in cells]:
            at = [c.lower() for c in cells].index("reconciled")
        elif not cells:
            at = None
        elif at is not None and cells[0].startswith("`") and len(cells) > at:
            row_id = cells[0].strip("`")
            if not row_id.startswith("local:") and (not only or row_id in only):
                cells[at] = version
                lines[index] = "| " + " | ".join(cells) + " |"
                done.append(row_id)
    out = "\n".join(lines)
    versions = [c for c in re.findall(r"\|\s*(\d+\.\d+\.\d+)\s*\|\s*$", out, re.M)]
    stamp = STAMP.search(out)
    if stamp and versions:
        oldest = min(versions, key=version_key)
        out = out[: stamp.start(1)] + oldest + out[stamp.end(1): stamp.start(2)] + today + out[stamp.end(2):]
    return out, done


# --- pass two: the refusal, the record, the reply ----------------------------

FINAL_STATES = ("clear", "open", "not-read", "n/a")
COMMAND_MARK = re.compile(r"`[^`]+`|\brun:|\bread:")
RECORD_HEAD = re.compile(r"\*\*Audited (\d{4}-\d{2}-\d{2}) · livespec (\S+) · stamp (\S+) · HEAD (\S+)(?: · audit (\d+))?\*\*")
JUDGMENT_IDS = {check_id for check_id, kind, _, _ in CHECKS if kind == "judgment"}


def parse_record(text: str) -> tuple[dict, list[dict[str, str]]]:
    """The header and the lines of a record, in either pass's shape."""
    header: dict = {"date": "", "audit": 0}
    match = RECORD_HEAD.search(text)
    if match:
        header = {"date": match.group(1), "audit": int(match.group(5) or 0)}
    lines: list[dict[str, str]] = []
    for raw in text.splitlines():
        if not raw.startswith("| `check:"):
            continue
        cells = cells_of(raw)
        if len(cells) < 4:
            cells += [""] * (4 - len(cells))
        evidence = re.sub(r"\s*·\s*←\s*(script|model|reply)\s*$", "", cells[3]).replace("\\|", "|")
        lines.append({"id": cells[0].strip("`"), "state": cells[1], "since": cells[2], "evidence": evidence})
    return header, lines


def record_path_of(ctx: dict) -> Path:
    """Where the bindings say the record lives; the template's default otherwise."""
    named = re.search(r"([\w./-]+\.md)", ctx["keys"].get("audit record", ""))
    return ctx["root"] / (named.group(1) if named else "specs/setup/audit.md")


def generated_lines(rows: dict[str, dict[str, str]]) -> tuple[list[str], dict[str, tuple[str, str]]]:
    """The four lines the reply generates, and the refusals reading them raised."""
    problems: list[str] = []
    read_back = not_read = 0
    for check_id in JUDGMENT_IDS:
        row = rows.get(check_id)
        if row is None:
            continue
        if row["state"] in ("clear", "open"):
            if not COMMAND_MARK.search(row["evidence"]):
                problems.append(f"{check_id} reads {row['state']} with no command beside it — a judgment carries how it was reached")
            read_back += 1
        elif row["state"] == "not-read":
            if not row["evidence"].strip():
                problems.append(f"{check_id} reads not-read and gives no reason")
            not_read += 1
    wiring_open = [r["id"] for r in rows.values() if r["state"] == "open" and severity_of(r["id"]) == "wiring"]
    answers = {
        "check:read-back-or-not": ("clear", f"{read_back} judgment line(s) read back with their command, {not_read} not read with why")
        if not problems else ("open", "; ".join(problems)),
        "check:sorted-by-severity": ("clear", "the reply lists what is open platform › boundary › wiring › record"),
        "check:last-line-command": ("clear", f"printed — {len(wiring_open)} open line(s) name wiring: {', '.join(wiring_open)}")
        if wiring_open else ("n/a", "nothing is left for the sitting"),
        "check:no-line-when-clear": ("clear", "no line sends anybody to a sitting") if not wiring_open else ("n/a", "wiring is left, and the last line says so"),
    }
    return problems, answers


def severity_of(check_id: str) -> str:
    return next((s for i, _, s, _ in CHECKS if i == check_id), "record")


def refusals(ctx: dict, rows: dict[str, dict[str, str]], record_path: Path) -> list[str]:
    problems: list[str] = []
    expected = [check_id for check_id, _, _, _ in CHECKS]
    for check_id in expected:
        if check_id not in rows:
            problems.append(f"missing: {check_id}")
    for check_id in rows:
        if check_id not in expected:
            problems.append(f"{check_id} is not a check the method has")
    for check_id, row in rows.items():
        if check_id in GENERATED:
            continue
        if row["state"] == "unanswered":
            problems.append(f"still unanswered: {check_id}")
        elif row["state"] not in FINAL_STATES:
            problems.append(f"unknown state {row['state']!r} on {check_id} — one of clear · open · not-read · n/a")
        elif row["state"] == "open" and not row["evidence"].strip():
            problems.append(f"{check_id} is open with nothing that closes it")
        elif row["state"] == "not-read" and not row["evidence"].strip():
            problems.append(f"{check_id} reads not-read and gives no reason")
    problems += generated_lines(rows)[0]
    allowed = {ctx["context_name"] or "CLAUDE.md"}
    for path in (ctx["bindings_path"], record_path):
        try:
            allowed.add(str(path.resolve().relative_to(ctx["root"].resolve())))
        except ValueError:
            allowed.add(path.name)
    allowed.add(str(ledger_path(ctx).relative_to(ctx["root"])))
    strayed = [path for path in ctx["diff"] if path not in allowed]
    if strayed:
        problems.append("the working tree changed more than the record: " + ", ".join(strayed[:6]) + " — doctor wires nothing")
    problems += lowered_cells(ctx)
    return problems


def lowered_cells(ctx: dict) -> list[str]:
    """A reconciled cell is raised, or left, never lowered: read against HEAD's copy of the bindings
    named on the command line. See 0107."""
    try:
        relative = ctx["bindings_path"].resolve().relative_to(ctx["root"].resolve()).as_posix()
    except ValueError:
        return []
    before = git(ctx["root"], "show", "--end-of-options", f"HEAD:{relative}")
    if not before:
        return []
    was = {row["id"]: (row["reconciled"] or "").strip("`* ") for heading in ("Gate wiring", "The wiring that must never gate")
           for row in ledger_rows(before, heading, LEDGER_STATES, ("id",))[0] if row["id"]}
    now = {row["id"]: (row["reconciled"] or "").strip("`* ") for row in ctx["gates"] + ctx["wiring"] if row["id"]}
    return [f"{i}'s reconciled cell went from {was[i]} to {v} — a cell is raised or left, never lowered"
            for i, v in now.items() if was.get(i) and re.fullmatch(r"\d+\.\d+\.\d+", v) and later(was[i], v)]


def carry_since(lines: list[dict[str, str]], previous: list[dict[str, str]], today: str) -> None:
    before = {row["id"]: row for row in previous}
    for row in lines:
        old = before.get(row["id"])
        row["since"] = old["since"] if old and old["state"] == row["state"] and old["since"] else today


def render_record(ctx: dict, lines: list[dict[str, str]], audit: int, today: str) -> str:
    head = f"**Audited {today} · livespec {ctx['installed'] or '?'} · stamp {ctx['stamp'] or 'none'} · HEAD {ctx['head'] or '?'} · audit {audit}**"
    opened = sum(1 for row in lines if row["state"] == "open")
    out = ["# Audit record", "", head, "", f"{len(lines)} checks · {opened} open · written by the audit, replaced on every run", "",
           "| id | state | since | evidence |", "|---|---|---|---|"]
    for row in lines:
        out.append(f"| `{row['id']}` | {row['state']} | {row['since']} | {row['evidence'].replace('|', '\\|')} |")
    return "\n".join(out) + "\n"


def reply(ctx: dict, lines: list[dict[str, str]], previous: list[dict[str, str]], previous_date: str, today: str) -> str:
    by_id = {row["id"]: row for row in lines}
    order = {name: index for index, name in enumerate(SEVERITY_ORDER)}
    opened = sorted((r for r in lines if r["state"] == "open"), key=lambda r: (order[severity_of(r["id"])], r["id"]))
    unread = sorted((r for r in lines if r["state"] == "not-read"), key=lambda r: (order[severity_of(r["id"])], r["id"]))
    before = {row["id"]: row for row in previous}
    out = [f"# Audit — {today} · livespec {ctx['installed'] or '?'} · stamp {ctx['stamp'] or 'none'}", ""]
    if previous:
        newly = [r["id"] for r in opened if before.get(r["id"], {}).get("state") != "open"]
        closed = [i for i, r in before.items() if r["state"] == "open" and by_id.get(i, {}).get("state") not in ("open", None)]
        same = sum(1 for r in lines if before.get(r["id"], {}).get("state") == r["state"])
        oldest = min(opened, key=lambda r: r["since"]) if opened else None
        out.append(
            f"Since {previous_date or 'the previous audit'}: {len(newly)} opened · {len(closed)} closed · {same} unchanged"
            + (f" · oldest open: {oldest['id']}, since {oldest['since']}" if oldest else "")
            + (f" · closed: {', '.join(closed)}" if closed else "")
        )
    else:
        out.append("First audit here — nothing to compare against.")
    out += ["", f"## Open — {len(opened)}", ""]
    out += [f"- `{r['id']}` ({severity_of(r['id'])}) — {r['evidence']}" for r in opened] or ["- nothing"]
    out += ["", f"## Not read — {len(unread)}", ""]
    out += [f"- `{r['id']}` — {r['evidence']}" for r in unread] or ["- nothing"]
    decided = [r for r in all_rows(ctx) if r["decided"]]
    out += ["", f"## Decided — {len(decided)}", ""]
    for row in decided:
        note = ""
        for layer, word in LAYER_WORDS.items():
            if re.search(rf"\bno {word}s?\b", row["text"].lower()) and ctx["layers"][layer]:
                note = f" — evidence for a mind: specs/{layer}/ has {len(ctx['layers'][layer])} file(s)"
        out.append(f"- `{row['id'] or row['label']}` — {row['state'] or 'state unreadable'}: {row['evidence'][:100]}{note}")
    if not decided:
        out.append("- none")
    wiring_open = [r for r in opened if severity_of(r["id"]) == "wiring"]
    if wiring_open:
        out += ["", "## For the sitting", "", typed("setup")]
        out += [f"  {r['id']} — {r['evidence'][:100]}" for r in wiring_open]
    return "\n".join(out) + "\n"


def validate(ctx: dict, finished: Path, write: bool = True) -> tuple[list[str], str, str]:
    """Refuse the finished record, or write it where the bindings say and return the reply.

    With `write` false — `--check` — the same refusals and the same exit, and
    nothing touched: what a grader asks of the record a session left.
    """
    today = date.today().isoformat()
    _, lines = parse_record(read(finished) or "")
    rows = {row["id"]: row for row in lines}
    problems = refusals(ctx, rows, record_path_of(ctx))
    if problems or not write:
        return problems, "", ""
    _, answers = generated_lines(rows)
    for check_id, (state, evidence) in answers.items():
        rows[check_id]["state"], rows[check_id]["evidence"] = state, evidence
    ordered = [rows[check_id] for check_id, _, _, _ in CHECKS]
    record_path = record_path_of(ctx)
    previous_text = "" if finished.resolve() == record_path.resolve() else (read(record_path) or "")
    previous_head, previous = parse_record(previous_text)
    carry_since(ordered, previous, today)
    text = render_record(ctx, ordered, previous_head["audit"] + 1, today)
    record_path.parent.mkdir(parents=True, exist_ok=True)
    record_path.write_text(text, encoding="utf-8")
    return [], text, reply(ctx, ordered, previous, previous_head["date"], today)


def main(argv: list[str]) -> int:
    global PLUGIN
    if "--plugin" in argv:
        at = argv.index("--plugin")
        PLUGIN = Path(argv[at + 1]).resolve()
        argv = argv[:at] + argv[at + 2:]
    finished: Path | None = None
    write = True
    for flag in ("--validate", "--check"):
        if flag in argv:
            at = argv.index(flag)
            finished = Path(argv[at + 1]).resolve()
            write = flag == "--validate"
            argv = argv[:at] + argv[at + 2:]
    args = [a for a in argv if not a.startswith("--")]
    flags = {a for a in argv if a.startswith("--")}
    if "--registry" in flags:
        for row in registry():
            print(f"| `{row['id']}` | {row['kind']} | — | {row['severity']} | — | {row['aliases']} | {row['meaning']} |")
        return 0
    root = Path.cwd()
    bindings_path = Path(args[0]).resolve() if args else root / "specs" / "setup" / "README.md"
    if not bindings_path.exists():
        print(f"no bindings at {bindings_path} — this repository has never had the process set up. Run: {typed('setup')}")
        return 3
    ctx = context(root, bindings_path)
    if "--reshape" in flags:
        print(reshape(ctx), end="")
        return 0
    if "--plan" in flags and "--write" in flags:
        code, said = open_transaction(ctx)
        print(said, file=sys.stderr if code else sys.stdout)
        return code
    if "--finalize" in flags:
        code, said = finalize(ctx)
        print(said, file=sys.stderr if code else sys.stdout)
        return code
    if "--plan" in flags:
        items = plan(ctx)
        print(f"livespec {ctx['stamp'] or '?'} → {ctx['installed'] or '?'} · {len(items)} item(s) the plugin installed asks of this ledger")
        print("\n".join(f"  {item}" for item in items) or "  nothing: the ledger is level with the plugin installed")
        return 0
    if "--adopt" in flags:
        if any(row["reconciled"] is None for row in ctx["gates"] + ctx["wiring"]):
            print("the ledger has no reconciled column; add it first (--reshape prints the tables)", file=sys.stderr)
            return 1
        cap = pin_version(ctx)
        version = min(ctx["installed"], cap, key=version_key) if cap else ctx["installed"]
        text, done = adopt(ctx["text"], version, date.today().isoformat(), set(args[1:]))
        bindings_path.write_text(text)
        if not ledger_path(ctx).exists():
            ledger_path(ctx).parent.mkdir(parents=True, exist_ok=True)
            ledger_path(ctx).write_text(render_ledger({**parse_ledger(""), "baseline": ctx["installed"]}), encoding="utf-8")
        print(f"reconciled {len(done)} row(s) at {version}" + (f", held at the Pi tag {cap}" if version != ctx["installed"] else "") + "; the stamp line reads the oldest")
        return 0
    if finished is not None:
        if not finished.exists():
            print(f"no record at {finished} to validate", file=sys.stderr)
            return 1
        problems, _, answer = validate(ctx, finished, write=write)
        if problems:
            print("✘ the record is refused — the audit has not finished:\n", file=sys.stderr)
            for problem in problems:
                print(f"  ✘ {problem}", file=sys.stderr)
            return 1
        if not write:
            print(f"✔ the record at {finished} validates — nothing written")
            return 0
        print(answer, end="")
        return 0
    print(render(ctx, emit(ctx)), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
