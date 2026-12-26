#!/usr/bin/env python3
"""Break every gate on purpose, one fault at a time, and check each one fires.

A gate that has never failed is not known to be a gate. This builds a minimal
green fixture in a temporary directory — one persona, one journey, one workflow,
one feature, one rule, three eval cases — proves both gates pass on it, then
applies each fault in the table below to a fresh copy and reads the message that
comes back.

The release gate needs no fixture: `releaselib` is pure, so its faults are a
label list and a pull request body handed straight to the function that reads
them.

The fixture is synthetic on purpose. It has to keep proving the gates fire while
this repository's own spec layer is still empty, and it must not go green again
just because somebody deleted the file it was pointed at.

Run: python3 .github/scripts/inject.py
"""

from __future__ import annotations

import json
import shutil
import os
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
CHECKS = SCRIPTS / "checks.py"
TRACE = SCRIPTS / "trace.py"
SUITE = SCRIPTS / "evalsuite.py"
BOARD = SCRIPTS / "board.py"
TESTS = SCRIPTS / "tests.py"
DOCTOR = SCRIPTS.parents[1] / "tools" / "doctor.py"
REPO = SCRIPTS.parents[1]
REPORT = SCRIPTS / "report.py"

GRADER = """---
type: llm
focus: last_message
weight: 1
---
The reply does the thing.
"""


def grader_for(rule: str) -> str:
    """The fixture's grader naming the rule it tests — the claim on the case is
    held to a grader that can fail (0066)."""
    return GRADER.replace("weight: 1\n", f"weight: 1\nrule: {rule}\n")

# The repository's own description rules, linked from the context file. See
# 2026-11-23-the-rules-in-the-repository.
RULES_LINE = "A pull request's description follows [specs/setup/pull-requests.md](specs/setup/pull-requests.md).\n"


def context_file(steps: int = 3) -> str:
    """A CLAUDE.md in the shape the gate reads — a numbered loop, a fenced block
    of commands, a link to the bindings. `steps` is the length of its loop. The
    ceiling row in green_bindings() is this file's own size. See specs/changes/0048."""
    loop = "".join(f"{n}. Step {n} of the loop.\n" for n in range(1, steps + 1))
    return (
        "# fixture\n\nA synthetic repository, not an application.\n\n"
        "## The loop\n\n" + loop
        + "\n## Commands\n\n```sh\npython3 gate.py\npython3 trees.py new <name>   # a tree for the next change\n```\n\n"
        "The bindings are [specs/setup/README.md](specs/setup/README.md).\n"
        + RULES_LINE
    )


CONTEXT_FILE = context_file()
ROW_CONTEXT = "| **Context file** | `CLAUDE.md` |"
ROW_CEILING = f"| **Context file ceiling** | {len(CONTEXT_FILE.splitlines())} lines, `wc -l CLAUDE.md`, set at 0001 |"
ROW_CEILINGS = "| **Ceilings** | `specs/` 1,000 lines · `tests/` 1,000 lines, set at 0001 |"

FIXTURE: dict[str, str] = {
    "CLAUDE.md": CONTEXT_FILE,
    "specs/setup/pull-requests.md": "# How a pull request description is written here\n",
    ".claude/settings.json": '{"enabledPlugins": {"livespec@livespec": true}}\n',
    # The key table the audit holds the bindings to, two rows of the real one. See specs/changes/0104.
    "templates/bindings.md": "# Bindings\n\n| | |\n|---|---|\n| **Verification** | <command> |\n| **Before the push** | <the local hook, if any> |\n",
    ".pi/settings.json": '{"packages": ["git:github.com/sargismarkosyan/livespec@livespec--v1.0.0"]}\n',
    "skills/refine-spec/SKILL.md": "---\nname: refine-spec\ndescription: Turns a request into a spec.\n---\n\n# Refine\n\nThe gates are in [requirements.md](../../method/requirements.md); the bindings' shape in [bindings.md](../../templates/bindings.md).\n",
    "specs/personas/reader.md": "@persona:reader\n\n# Reader — wants the thing in front of them\n",
    # A map with two phases, and the workflow naming one: the fixture holds the
    # phase gate green before a fault breaks it. See specs/changes/0084.
    "specs/journeys/arc.md": (
        "@journey:arc\n\n# Arriving with a list already in hand\n\n## The map\n\n"
        "| | **Before** | **Coming back** |\n|---|---|---|\n| **Doing** | 1. Keeps a list | 2. Reads it |\n"
    ),
    "specs/workflows/read-it.feature": (
        "@workflow:read-it @persona:reader @journey:arc @phase:coming-back\n"
        "Feature: Read the thing\n\n"
        "  Example: it opens on what was left\n"
        "    Given a list\n"
        "    When they come back\n"
        "    Then it is as they left it\n"
    ),
    "specs/features/core/core.feature": (
        "@feature:core @workflow:read-it\n"
        "Feature: The core of it\n\n"
        "  @rule:one\n"
        "  Rule: the thing is true\n\n"
        "    Example: it shows the thing\n"
        "      Given a list\n"
        "      When they look\n"
        "      Then the thing is there\n\n"
        "  @rule:two @refusal\n"
        "  Rule: nothing happens when nobody asked\n\n"
        "    Example: it stays out of the way\n"
        "      Given a list\n"
        "      When they ask about something else\n"
        "      Then nothing has been added\n"
    ),
    "evals/README.md": (
        "# The eval suite\n\n"
        "```\npython3 evals/runner/run.py --ablation with-without --judge-model sonnet --model claude-sonnet-5 --allow-tools Write\n```\n"
    ),
    "evals/case-rule/prompt.md": (
        "---\ntags: [skill:refine-spec, rule:one]\nallowed_tools: [Skill, Write]\nruns: 3\nworkspace: empty — the fixture's cases run in no repository\n---\nDo the thing.\n"
    ),
    "evals/case-rule/graders/outcome.md": grader_for("one"),
    "evals/case-walk/prompt.md": "---\ntags: [skill:refine-spec, workflow:read-it]\nruns: 3\nworkspace: empty — the fixture's cases run in no repository\n---\nWalk it.\n",
    "evals/case-walk/graders/outcome.md": GRADER,
    "evals/case-neg/prompt.md": "---\ntags: [should-not-fire, rule:two]\nruns: 3\nworkspace: empty — the fixture's cases run in no repository\n---\nWrite me a commit message.\n",
    "evals/case-neg/graders/outcome.md": grader_for("two"),
    # checks.py reads these two against each other. Minimal on purpose: the
    # fixture is here to be broken, not to be a second copy of the plugin.
    ".claude-plugin/plugin.json": json.dumps(
        {
            "name": "livespec",
            "version": "0.0.0",
            "description": "A synthetic fixture, not the plugin.",
            "license": "MIT",
            "repository": "https://example.test/fixture",
        },
        indent=1,
    ),
    ".claude-plugin/marketplace.json": json.dumps(
        {"name": "fixture", "plugins": [{"name": "livespec", "source": "./"}]}, indent=1
    ),
    # checks.py holds this to the shape an audit reads by, against the manifest.
    "CHANGELOG.md": "# Changelog\n\n## 0.0.0 — 2026-01-01\n\nThe fixture's one release.\n",
    # The latest change number, for the two-change clocks the tool reads.
    "specs/changes/0001-first.md": "# Spec 0001: the first\n",
    # The one test: standard library, bound to a rule through rulelib.rule().
    # tests.py holds every test to a rule; trace.py reads the call as a claim.
    "tests/__init__.py": "",
    "tests/test_thing.py": (
        "import sys\nimport unittest\nfrom pathlib import Path\n\n"
        "sys.path.insert(0, str(Path(__file__).resolve().parent))\n"
        "from rulelib import rule  # noqa: E402\n\n\n"
        "class Thing(unittest.TestCase):\n"
        "    @rule(\"two\")\n"
        "    def test_nothing_happens(self):\n"
        "        self.assertTrue(True)\n"
    ),
}


def record_rows() -> list[tuple[str, str]]:
    """Every fault this module holds, in the order it applies them.

    The one definition, called by the fixture below and by checks.py against the
    real bindings. A fourth list of faults is wired in here and nowhere else —
    the previous shape had this expression written out twice, and the second copy
    was found by adding a list and watching only one of them notice.
    """
    return (
        [(f[0], f[3]) for f in FAULTS]
        + [(f[0], "fails") for f in RELEASE_FAULTS]
        + [(f[0], "fails") for f in DOCTOR_FAULTS]
        + [(f[0], "fails") for f in VALIDATE_FAULTS]
    )


ROW_STRUCTURE = "| `gate:structure` | one feature per file, unique ids, every rule with an example, no example outside a rule | automated | `python3 gate.py` |"
ROW_COVERAGE = "| `gate:coverage` | lines, branches, functions | not applicable | no coverage here |"
ROW_PR_REPORT = "| `wiring:pr-report` | the pull-request report | unobserved | `report.py`, posted by CI |"
ROW_RULE_BOUND = "| `wiring:rule-bound-measure` | the rule-bound measure, reported beside the gated number | not applicable | no coverage here |"
ROW_WALK = "| `wiring:workflow-cost` | the cost of each workflow walk | not applicable | its walks cannot be repeated on every change |"
ROW_RUN = "| `wiring:run-beside-claim` | the run beside the claim | unobserved | `report.py` prints the pipeline's run beside the body's block |"
ROW_STORE = "| `boundary:store` | the store | real | 0001 | `docker compose up db` starts it; leaves uncovered: production volume |"
ROW_CLOCK = "| `boundary:clock` | the clock | mocked | 0001 | a fake clock nothing checks; cover: none |"
ROW_SKETCH = "| **A sketch is owed** | by every change spec, before approval |"
ROW_SHOW = "| **What a change here must show** | a screenshot of the list, on docs/screenshots/ |"
ROW_TREES = "| **Trees** | `.worktrees/`, ignored; `python3 trees.py` with `new`, `list` and `clean`; a throwaway tree last went green 2026-01-01 |"
ROW_CLAIM = "| **Claiming an issue** | label `in-progress`: `gh issue edit <n> --add-label in-progress` puts it on and `--remove-label` takes it off; `gh issue list --label in-progress` lists the claimed |"
ROW_MAIN_RUNS = "| **The main branch's runs** | `gh run list --branch main --limit 20` |"
ROW_MERGES = "| **Several merges at once** | not available, decided: the platform offers no queue here; `gh pr update-branch <n>` then `gh pr merge <n> --auto --merge`, one at a time; settings read back with `gh api repos/o/r --jq .allow_update_branch` |"
GATE_HEADER = "| id | gate | state | evidence |\n|---|---|---|---|"
WIRING_HEADING = "### The wiring that must never gate"


def green_bindings(version: str) -> str:
    return with_reconciled(_green_bindings(version), version)


def with_reconciled(text: str, version: str) -> str:
    """Each gate and wiring row reconciled at `version`, as setup's --adopt writes it. See 0094."""
    out, inside = [], False
    for line in text.split("\n"):
        if line.startswith(("| id | gate | state | evidence |", "| id | wiring | state | evidence |")):
            line, inside = line + " reconciled |", True
        elif inside and line == "|---|---|---|---|":
            line += "---|"
        elif inside and line.startswith("| `"):
            line += f" {version} |"
        elif not line.startswith("|"):
            inside = False
        out.append(line)
    return "\n".join(out)


def _green_bindings(version: str) -> str:
    """templates/bindings.md, filled so that every line the audit tool answers reads clear or n/a.

    The one bindings text three things read: the fixture the faults are injected
    into, the tests under tests/, and — through the tool — the shape a consuming
    repository's ledger is held to. Generated, so the fault injection record and
    the *What it runs* row cannot fall behind what owns them.
    """
    record = "\n".join(
        f"| {name} | {'**warns, does not fail**' if outcome == 'warns' else 'fails'} | \u2714 |"
        for name, outcome in record_rows()
    )
    runs = ", ".join(f"`{script}`" for _, script in VERIFY_GATES)
    gates = "\n".join(
        [
            "| `gate:rule-to-test` | a live rule no test claims | automated | `python3 gate.py` |",
            "| `gate:test-to-rule` | a test claiming a rule that does not exist | automated | `python3 gate.py` |",
            "| `gate:planned-unclaimed` | a `@planned` rule or workflow that is claimed | automated | `python3 gate.py` |",
            "| `gate:feature-to-workflow` | a feature naming no workflow, or one that does not exist | automated | `python3 gate.py` |",
            "| `gate:workflow-to-feature` | a workflow claimed by no feature | automated | `python3 gate.py` |",
            "| `gate:workflow-walked` | a workflow walked by no test | automated | `python3 gate.py` |",
            "| `gate:workflow-to-persona` | a workflow naming no live persona | automated | `python3 gate.py` |",
            "| `gate:persona-to-workflow` | a persona named by no workflow | automated | `python3 gate.py` |",
            "| `gate:journey-to-workflow` | a journey naming a workflow that does not exist | automated | `python3 gate.py` |",
            "| `gate:workflow-to-journey` | a workflow naming no journey — warns | automated | `python3 gate.py` |",
            "| `gate:workflow-to-phase` | a workflow naming a phase that no journey it names has | automated | `python3 gate.py` |",
            ROW_STRUCTURE,
            ROW_COVERAGE,
            "| `gate:boundary-double` | a rule-bound test doubling a boundary declared real | not applicable | no rule-bound doubles here |",
            "| `gate:boundary-fake-suite` | a fake row naming no suite against the real thing | not applicable | no rule-bound doubles here |",
            "| `gate:boundary-recorded-age` | a recorded row past its age | not applicable | no rule-bound doubles here |",
            "| `gate:boundaries-table` | rule-bound tests present and no boundaries table | not applicable | no rule-bound doubles here |",
            "| `gate:context-file-ceiling` | the context file past the ceiling the bindings name, or with no ceiling row | automated | `python3 gate.py` |",
            "| `gate:part-past-its-ceiling` | a part larger than the ceiling the bindings name, or no Ceilings row | automated | `python3 gate.py` |",
            "| `gate:context-file-shape` | the context file missing, or without its loop, its commands, or its pointer to the bindings | automated | `python3 gate.py` |",
            "| `gate:crossing-names-a-boundary` | a rule crossing a boundary the bindings have no row for | automated | `python3 gate.py` |",
            "| `gate:skipped-test-claims-nothing` | a rule-bound test marked skipped, focused or expected to fail claims no rule | automated | `python3 gate.py` |",
            "| `gate:fewer-ran-than-exist` | the runner reporting fewer rule-bound tests than the tree holds | automated | `python3 gate.py test` |",
            "| `gate:feature-to-feature` | a feature using a feature that does not exist | automated | `python3 gate.py` |",
            "| `gate:workflow-budget` | a count a workflow walk makes past its budget | not applicable | its walks cannot be repeated on every change |",
            "| `gate:workflow-regression-answered` | a walk past its allowance the pull request does not answer | not applicable | its walks cannot be repeated on every change |",
            "| `gate:verified-to-fire` | every gate broken on purpose and seen to fire | automated | `python3 gate.py inject` |",
        ]
    )
    return (
        "# Bindings\n\n"
        "The bindings of a synthetic fixture. Nothing here is a real repository.\n\n"
        "## The table\n\n"
        "| | |\n|---|---|\n"
        "| **Verification** | `python3 gate.py` |\n"
        "| **What it returns** | 0 green, 1 red |\n"
        f"| **What it runs** | {runs} |\n"
        "| **Language** | JavaScript |\n"
        "| **Package manager** | npm |\n"
        "| **Traceability gate** | `python3 gate.py trace` |\n"
        "| **Coverage gate** | none — see *What has no gate* |\n"
        "| **What coverage does not reach** | not applicable — no coverage gate |\n"
        "| **Before the push** | none |\n"
        "| **Upgrade ledger** | `specs/setup/upgrade.md` |\n"
        "| **What trees share** | nothing — the fixture has no services |\n"
        "| **What a pull request will close** | `gh pr view <n> --json closingIssuesReferences`, watched 2026-01-01 |\n"
        "| **Coverage thresholds** | none |\n"
        "| **Fault injection** | `python3 gate.py inject` — the record is below |\n"
        "| **Required checks** | `checks` |\n"
        "| **Tracker** | GitHub Issues, via `gh issue create` |\n"
        "| **Where the app runs** | `npm start` |\n"
        f"{ROW_SKETCH}\n"
        f"{ROW_SHOW}\n"
        f"{ROW_TREES}\n"
        f"{ROW_CLAIM}\n"
        f"{ROW_MERGES}\n"
        f"{ROW_MAIN_RUNS}\n"
        f"{ROW_CONTEXT}\n"
        f"{ROW_CEILING}\n"
        f"{ROW_CEILINGS}\n"
        "| **Deliverable of a version** | the screenshot |\n"
        "| **What proves a rule** | an ordinary test suite |\n"
        "| **How a test claims its rule** | `rule()` from tests/rulelib.py |\n"
        "| **Rule discovery** | specs/features/**/*.feature |\n"
        "| **Spec-bound coverage** | not applicable — no coverage here |\n"
        "| **Pull-request report** | `report.py`, posted by CI |\n"
        "| **Audit record** | `specs/setup/audit.md` |\n"
        "| **Pull request template** | none, decided; the release copies `## Changelog` |\n"
        "| **Parent and child issues** | none; a child names its parent in its first line |\n"
        "| **Standing decisions** | none yet, asked 2026-01-01 |\n"
        "| **Pull request description rules** | `specs/setup/pull-requests.md` |\n"
        "| **What a contributor owes a release** | a label and a changelog section |\n\n"
        "## Gate wiring\n\n"
        f"**Reconciled against livespec {version} on 2026-01-01.**\n\n"
        f"{GATE_HEADER}\n{gates}\n\n"
        f"{WIRING_HEADING}\n\n"
        "| id | wiring | state | evidence |\n|---|---|---|---|\n"
        f"{ROW_PR_REPORT}\n{ROW_RULE_BOUND}\n{ROW_RUN}\n{ROW_WALK}\n\n"
        "### The boundaries\n\n"
        "| id | boundary | state | since | evidence |\n|---|---|---|---|---|\n"
        f"{ROW_STORE}\n{ROW_CLOCK}\n\n"
        "### Workarounds\n\n"
        "| instead | gap | filed | ends when |\n|---|---|---|---|\n\n"
        "## The fault injection record\n\n"
        "| Injected fault | Expected | Result |\n|---|---|---|\n"
        f"{record}\n\n"
        "## Branch protection\n\n"
        "Read back with `gh api repos/o/r/rulesets` on 2026-01-01: a merge is blocked when `checks` fails, and one deploy key can bypass.\n\n"
        "## What has no gate, and what that misses\n\n"
        "No coverage gate: the fixture has three lines of code, and a threshold over them would measure nothing.\n\n"
        "## Notes from the sitting\n\n"
        "Nothing runs on one machine that the pipeline does not.\n"
    )


def bindings(root: Path) -> None:
    """The bindings the fixture carries: the template filled green, at the fixture's own version."""
    path = root / "specs" / "setup" / "README.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(green_bindings("0.0.0"))


def id_table(root: Path) -> None:
    """The plugin's own id table, with every version rewritten to the fixture's one release.

    checks.py holds the table equal to the tool's registry, so the fixture must
    carry the real list rather than a stand-in for it; only the two columns the
    release writes are rewritten, to the version the fixture's changelog has.
    """
    real = (REPO / "method" / "requirements.md").read_text()
    start = real.index("## The ids")
    end = real.find("\n## ", start + 10)
    lines: list[str] = []
    for line in real[start: end if end != -1 else len(real)].splitlines():
        if line.startswith("|") and not line.startswith("|--"):
            segments = line.split("|")
            if len(segments) >= 9 and segments[1].strip() != "id":
                segments[3] = " 0.0.0 "
                if segments[5].strip() not in ("", "—", "-"):
                    segments[5] = " 0.0.0 " + segments[5].strip().split(" ", 1)[1] + " " if " " in segments[5].strip() else " 0.0.0 "
                if len(segments) >= 10 and segments[8].strip() not in ("", "—", "-"):
                    segments[8] = " 0.0.0 "  # revised, the third column the release writes (0093)
                line = "|".join(segments)
        lines.append(line)
    path = root / "method" / "requirements.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("# What a setup must hold\n\n" + "\n".join(lines) + "\n")


def build(root: Path) -> None:
    for relative, content in FIXTURE.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
    # The board is generated rather than written literally: its entries carry
    # the measurement-inputs hash of the fixture as built, so the stale fault
    # below is one edit away and the unbroken fixture is fully measured.
    entries = {
        case["name"]: {
            "delta": 0.5, "with": 1.0, "without": 0.5, "runs": 3,
            "at": "2026-08-25", "sha": "0000000", "cost": 0.1,
            "inputs": measurement_inputs(case, root),
            # A row names its model and its harness (0057): the fixture's rows
            # are made on the bindings' model by the harness as it stands.
            "model": SESSION_MODEL, "judge": SESSION_MODEL, "harness": harness_fingerprint(root),
        }
        for case in cases(root)
    }
    # The tiers (0072), measured the same way: every case routed, every case
    # with a first move judged in both arms, every skill reviewed — so the
    # unbroken fixture is fresh in the tiers and each fault below is one edit.
    suite = cases(root)
    stamp = {"at": "2026-09-27", "sha": "0000000", "cost": 0.01, "harness": tier_harness_fingerprint(root)}
    route = {case["name"]: dict(stamp, runs=3, hits=3, score=1.0, fired=["refine-spec"] * 3, expected="refine-spec",
                                model=SESSION_MODEL, inputs=route_inputs(case, root)) for case in suite}
    first = {case["name"]: dict(stamp, runs=3, delta=0.5, applicable=1, model=SESSION_MODEL, judge="sonnet",
                                inputs=measurement_inputs(case, root, "with"),
                                inputs_without=measurement_inputs(case, root, "without"),
                                graders=grader_inputs(case), rubrics={}, **{"with": 1.0, "without": 0.5})
             for case in suite if first_move_holds(case)}
    review = {skill.parent.name: dict(stamp, held=1, rules=1, not_held=[], judge="sonnet",
                                      inputs=review_inputs(skill.parent.name, suite, root))
              for skill in sorted((root / "skills").glob("*/SKILL.md"))}
    (root / "evals" / "board.json").write_text(json.dumps(
        {"format": 1, "cases": entries, "route": route, "first": first, "review": review}, indent=1))
    # The case table, for the same reason as the bindings: generated from what it
    # describes, so the unbroken fixture is green by construction.
    readme = root / "evals" / "README.md"
    rows = "\n".join(
        f"| `{case['name']}` | holds the thing | it stops holding it |" for case in cases(root)
    )
    readme.write_text(
        readme.read_text()
        + "\n## What each case is for\n\n| Case | Holds | Fails when |\n|---|---|---|\n"
        + rows
        + "\n"
    )
    bindings(root)
    id_table(root)
    (root / "tests" / "rulelib.py").write_text((REPO / "tests" / "rulelib.py").read_text())


def drop_board_entry(root: Path, name: str, section: str = "cases") -> None:
    path = root / "evals" / "board.json"
    data = json.loads(path.read_text())
    del data[section][name]
    path.write_text(json.dumps(data, indent=1))


def board_field(root: Path, name: str, field: str, value: str, section: str = "cases") -> None:
    """Rewrite one field of one board row — the model it was made on, the
    harness that made it — leaving the inputs hash true. The two faults that
    use it are rows a Sonnet board may not carry as measurements (0057)."""
    path = root / "evals" / "board.json"
    data = json.loads(path.read_text())
    data[section][name][field] = value
    path.write_text(json.dumps(data, indent=1))


def board_runs(root: Path, name: str, runs: int) -> None:
    """Put one entry below the floor without touching anything it measured.

    The inputs hash stays valid on purpose: this is the fault where the number
    is perfectly fresh and still not a measurement, which is the one the board
    could not see until #75.
    """
    path = root / "evals" / "board.json"
    data = json.loads(path.read_text())
    data["cases"][name]["runs"] = runs
    path.write_text(json.dumps(data, indent=1))


def edit(root: Path, relative: str, old: str, new: str) -> None:
    path = root / relative
    text = path.read_text()
    if old not in text:  # the fixture moved and the fault stopped being the fault
        raise SystemExit(f"inject: {relative} no longer contains {old!r}; the fixture and the faults disagree")
    path.write_text(text.replace(old, new, 1))


def write(root: Path, relative: str, content: str) -> None:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)


def drop(root: Path, relative: str) -> None:
    target = root / relative
    shutil.rmtree(target) if target.is_dir() else target.unlink()


# --- the release gate ----------------------------------------------------------
#
# `version_gate.py` and `release.py` read a pull request's label and body through
# `releaselib`, which is pure — no git, no network, no filesystem. That is the
# whole reason it is a module rather than two copies of a regex: it can be broken
# here. The gate this replaced was never injectable, and so shipped for three
# versions without ever being known to fire.

sys.path.insert(0, str(SCRIPTS))
from caselib import (  # noqa: E402
    SESSION_MODEL, cases, first_move_holds, grader_inputs, harness_fingerprint, measurement_inputs, review_inputs,
    route_inputs, tier_harness_fingerprint,
)
from verify import GATES as VERIFY_GATES  # noqa: E402
from releaselib import (  # noqa: E402
    ReleaseInputError,
    bump_manifest,
    entries,
    extract_entry,
    extract_gherkin,
    extract_run,
    moves_spec,
    touches_the_run,
    verification_command,
    next_version,
    prepend_entry,
    select_increment,
    stamp_ids,
    stamp_ledger,
    check_ids_section,
    moves_audit_surface,
    owes_ids,
    extract_ids,
    NEXT,
)

# The id table, in the three shapes the release contract is held against: as
# the base has it, with a row that arrived (reading next, as a new row must),
# and with the same row typed as a version somebody guessed. See 0042.
TABLE_BASE = (
    "# The gates\n\n## The ids\n\n"
    "| id | kind | since | severity | retired | aliases | meaning |\n"
    "|---|---|---|---|---|---|---|\n"
    "| `gate:rule-to-test` | gate | 0.0.0 | wiring | — | rule → test | a live rule no test claims fails |\n"
)
TABLE_ADDED = TABLE_BASE + "| `check:new-thing` | mechanical | next | record | — | | arrived with this change |\n"
TABLE_TYPED = TABLE_BASE + "| `check:new-thing` | mechanical | 0.0.0 | record | — | | arrived with this change |\n"

GOOD_BODY = (
    "Intro.\n\n## Changelog\n\nBody of the entry.\n\n## Notes\n\nnot part of it\n\n"
    "```gherkin\n  Rule: it holds\n```\n"
)

BODY_IDS_ADDED = GOOD_BODY + "\n## Ids\n\nadded: check:new-thing\n"
BODY_IDS_UNCHANGED = GOOD_BODY + "\n## Ids\n\nunchanged — a reword; nothing a repository holds names it\n"
# A folded block after the blank line is not a reason. See #247.
BODY_IDS_BARE = GOOD_BODY + "\n## Ids\n\nunchanged\n\n<details><summary>The run</summary>ok</details>\n"
BODY_IDS_GHOST = GOOD_BODY + "\n## Ids\n\nadded: check:ghost\n"
BODY_IDS_BULLETS = GOOD_BODY + "\n## Ids\n\n- added: check:new-thing\n- retired: none\n"
BODY_IDS_BULLET_RETIRES = GOOD_BODY + "\n## Ids\n\n- retired: check:new-thing\n"

# A meaning that moves under the same id: revised, or only reworded. See 0093.
_R = "| `gate:rule-to-test` | gate | 0.0.0 | wiring | — | rule → test | {m} | {r} |\n"
_RH = "# The gates\n\n## The ids\n\n| id | kind | since | severity | retired | aliases | meaning | revised |\n|---|---|---|---|---|---|---|---|\n"
TABLE_R_BASE = _RH + _R.format(m="a live rule no test claims fails", r="—")
TABLE_R_REVISED = _RH + _R.format(m="a live rule no test or case claims fails", r="next")
TABLE_R_REWORDED = _RH + _R.format(m="a live rule no test claims, fails", r="—")
TABLE_R_TYPED = _RH + _R.format(m="a live rule no test or case claims fails", r="0.0.0")
BODY_IDS_REVISED = GOOD_BODY + "\n## Ids\n\nrevised: gate:rule-to-test\n"
BODY_IDS_REWORDED = GOOD_BODY + "\n## Ids\n\nreworded: gate:rule-to-test\n"

# A check revised because what it reads moved, its meaning untouched. See
# 2026-11-23-the-rules-in-the-repository.
_P = "| `check:pr-body-rules` | judgment | 0.0.0 | wiring | — | | the rules file says how the guideline is met here | {r} |\n"
TABLE_P_BASE = _RH + _P.format(r="—")
TABLE_P_REVISED = _RH + _P.format(r="next")
BODY_IDS_P_REVISED = GOOD_BODY + "\n## Ids\n\nrevised: check:pr-body-rules\n"

# (name, what to try, a phrase the refusal must contain)
RELEASE_FAULTS = [
    ("shipping change with no release label",
     lambda: select_increment(["bug", "needs-spec"]), "no release label"),
    ("two release labels at once",
     lambda: select_increment(["minor", "patch"]), "nobody decided"),
    ("pull request body with no changelog section",
     lambda: extract_entry("Intro.\n\n## Notes\n\nnothing here"), "no `## Changelog` section"),
    ("changelog section left empty",
     lambda: extract_entry("## Changelog\n\n## Notes\n\ntext"), "is empty"),
    ("a version that already has an entry",
     lambda: prepend_entry("# Changelog\n\n## 0.9.0 — 2026-01-01\n\nold\n", "0.9.0", "2026-01-02", "e"),
     "already has an entry"),
    ("a manifest with no version field",
     lambda: bump_manifest('{"name": "livespec"}', "0.9.0"), "no `version` field"),
    ("a version that is not major.minor.patch",
     lambda: next_version("0.8", "minor"), "not major.minor.patch"),
    ("spec-moving change whose body carries no gherkin",
     lambda: extract_gherkin("Intro.\n\n## Changelog\n\nBody."), "carries no Gherkin"),
    ("a gherkin block with nothing in it",
     lambda: extract_gherkin("Intro.\n\n```gherkin\n\n```\n"), "gherkin block is empty"),
    # The list an audit is held to moves only where somebody said so, and the
    # version it moved in is written by the release, never typed. See 0042.
    ("a new id row with a typed version",
     lambda: check_ids_section(BODY_IDS_ADDED, TABLE_BASE, TABLE_TYPED), "reads next"),
    ("the audit surface moved with no ## Ids section",
     lambda: check_ids_section(GOOD_BODY, TABLE_BASE, TABLE_ADDED), "no `## Ids` section"),
    # Everything that ships owes the section, and *unchanged* says what the
    # change asks of a consuming repository: an update brings only what an id
    # carries. See #247.
    ("a method change with no ## Ids section",
     lambda: extract_ids(GOOD_BODY) if owes_ids(["method/repository.md"]) else None, "no `## Ids` section"),
    ("## Ids reading unchanged with no reason",
     lambda: extract_ids(BODY_IDS_BARE), "and not why"),
    ("## Ids reading unchanged while a row was added",
     lambda: check_ids_section(BODY_IDS_UNCHANGED, TABLE_BASE, TABLE_ADDED), "says unchanged"),
    ("## Ids naming an id the table does not have",
     lambda: check_ids_section(BODY_IDS_GHOST, TABLE_BASE, TABLE_BASE), "does not have"),
    ("a row still reading next after the release",
     lambda: stamp_ids(TABLE_ADDED, NEXT), "still read next"),
    # The release refuses, rather than skips, a missing list. See 0088.
    ("a release with method/requirements.md missing",
     lambda: stamp_ids("", "0.9.0"), "is missing"),
    ("a release whose method/requirements.md has no id section",
     lambda: stamp_ids("# What a setup must hold\n", "0.9.0"), "no '## The ids' section"),
    ("a ledger whose stamp the release cannot find",
     lambda: stamp_ledger("# Bindings\n\nno stamp here\n", "0.9.0", "2026-01-02"), "no stamp line"),
    ("a meaning changed and ## Ids says unchanged",
     lambda: check_ids_section(BODY_IDS_UNCHANGED, TABLE_R_BASE, TABLE_R_REWORDED), "meaning of gate:rule-to-test"),
    ("revised: declared with the revised cell not reading next",
     lambda: check_ids_section(BODY_IDS_REVISED, TABLE_R_BASE, TABLE_R_REWORDED), "revised cell read next"),
    ("a revised cell set to next and declared reworded",
     lambda: check_ids_section(BODY_IDS_REWORDED, TABLE_R_BASE, TABLE_R_REVISED), "now reads next"),
    ("a revised cell typed as a version",
     lambda: check_ids_section(BODY_IDS_REVISED, TABLE_R_BASE, TABLE_R_TYPED), "typed revised version"),
    ("the description guideline moved and ## Ids does not revise its check",
     lambda: check_ids_section(BODY_IDS_UNCHANGED, TABLE_P_BASE, TABLE_P_BASE, ["check:pr-body-rules"]), "does not revise it"),
    ("a bullet list that retires what the table added",
     lambda: check_ids_section(BODY_IDS_BULLET_RETIRES, TABLE_BASE, TABLE_ADDED), "was added and `## Ids` does not name it"),
    # The run a claim of green rests on: the body quotes the verification
    # command as the bindings name it, with the runner's output beneath, or a
    # change touching the tests cannot merge. See specs/changes/0052.
    ("a change to the tests whose body carries no run block",
     lambda: extract_run(GOOD_BODY, "python3 gate.py"), "carries no run block"),
    ("a run block quoting a different command",
     lambda: extract_run(GOOD_BODY + "\n```\n$ npm test\nok\n```\n", "python3 gate.py"), "not the verification command"),
    ("a run block with no output under the command",
     lambda: extract_run(GOOD_BODY + "\n```\n$ python3 gate.py\n```\n", "python3 gate.py"), "no output under it"),
]

BODY_WITH_RUN = GOOD_BODY + "\n```\n$ python3 gate.py\n✔ 3 tests, every gate green\n```\n"


def tiers_control() -> None:
    """The cheap tiers are wired as they claim (0072). Against the stand-in
    `claude`: a routing turn runs the real system prompt with the plugin and
    Skill alone, and is scored against what the case holds; a first move is one
    reply under a system prompt of our own, both arms, the skill's body only in
    one, judged per rubric; a review reads every rule the skill answers for; a
    row carries its model, harness and inputs, reads fresh at once, and a pilot
    never takes a measurement's row; the account's limit stops the run rather
    than being retried; and a real session's firing is found, cut from the
    person's request, and graded. A body edit stales no routing row."""
    import argparse
    import importlib

    with tempfile.TemporaryDirectory(prefix="livespec-tiers-") as workspace:
        ws = Path(workspace)
        stub_dir = ws / "bin"
        stub_dir.mkdir()
        (stub_dir / "claude").write_text(STUB_CLAUDE)
        (stub_dir / "claude").chmod(0o755)
        log = ws / "argv.jsonl"
        original = dict(os.environ)
        os.environ.update({"PATH": f"{stub_dir}{os.pathsep}{os.environ.get('PATH', '')}",
                           "LIVESPEC_STUB_LOG": str(log), "LIVESPEC_ROOT": str(REPO)})
        sys.path.insert(0, str(REPO / "evals" / "runner"))
        try:
            tiers = importlib.import_module("tiers")
            tiers.BOARD = ws / "board.json"
            tiers.RESULTS = ws / "results"
            suite = {c["name"]: c for c in cases(REPO)}
            stop = __import__("threading").Event()

            # route
            held = next(c for c in suite.values() if "refine-spec" in c["claims"]["skills"] and c["scaffold"])
            negative = next(c for c in suite.values() if c["negative"])
            row = tiers.measure_route(held, 3, SESSION_MODEL, True, stop)
            assert row["hits"] == 3 and row["fired"] == ["refine-spec"] * 3, f"a right routing was not scored: {row}"
            wrong = tiers.measure_route(negative, 1, SESSION_MODEL, True, stop)
            assert wrong["hits"] == 0, f"a should-not-fire case that fired was scored right: {wrong}"
            os.environ["LIVESPEC_STUB_SKILL"] = ""
            quiet = tiers.measure_route(negative, 1, SESSION_MODEL, True, stop)
            assert quiet["hits"] == 1 and quiet["fired"] == ["none"], f"nothing firing was not read as none: {quiet}"
            del os.environ["LIVESPEC_STUB_SKILL"]
            # an errored turn is refused, never scored as none (#264)
            os.environ["LIVESPEC_STUB_ROUTE_ERROR"] = "1"
            napping, tiers.time.sleep = tiers.time.sleep, lambda _seconds: None
            try:
                tiers.measure_route(negative, 1, SESSION_MODEL, True, stop)
                raise AssertionError("an errored routing turn was scored, not refused")
            except RuntimeError as refused:
                assert "OAuth session expired" in str(refused), f"the refusal does not say why: {refused}"
            finally:
                tiers.time.sleep = napping
                del os.environ["LIVESPEC_STUB_ROUTE_ERROR"]
            turn = next(json.loads(l) for l in log.read_text().splitlines() if "Skill" in l)
            for flag, value in (("--plugin-dir", str(REPO)), ("--tools", "Skill"), ("--model", SESSION_MODEL),
                                ("--max-turns", "1")):
                assert flag in turn and turn[turn.index(flag) + 1] == value, f"the routing turn lacks {flag} {value}: {turn}"
            assert "--system-prompt" not in turn, "the routing turn replaced the system prompt it exists to test"

            # first
            world = "=== CLAUDE.md ===\nhello"
            with_arm, bare = tiers.first_prompt(held, world, "with"), tiers.first_prompt(held, world, "without")
            assert '<skill name="livespec:refine-spec">' in with_arm and "<skill" not in bare, "the arms differ in more or less than the skill"
            evidence = ws / "evidence"
            evidence.mkdir()
            first = tiers.measure_first(held, ["with", "without"], 1, SESSION_MODEL, "sonnet", True, stop, None, evidence)
            assert first["with"] == 1.0 and first["without"] == 1.0 and first["applicable"] >= 1, f"the first move was not scored: {first}"
            reply = next(json.loads(l) for l in log.read_text().splitlines() if "--system-prompt" in l and "--json-schema" not in l)
            assert reply[reply.index("--tools") + 1] == "" and reply[reply.index("--model") + 1] == SESSION_MODEL, (
                f"a first reply may reach for tools or runs on another model: {reply}")
            assert len(list(evidence.glob("*.json"))) == 2, "a reply and its verdicts were not kept as evidence"

            # review
            review = tiers.measure_review("refine-spec", list(suite.values()), "sonnet", stop)
            assert review["rules"] >= 1 and review["held"] == review["rules"], f"the review lost a rule: {review}"

            # the board
            assert tiers.record("route", held["name"], row, "0000000"), "a routing row was not written"
            assert tiers.record("first", held["name"], first, "0000000"), "a pilot may fill a row that holds nothing"
            board = json.loads(tiers.BOARD.read_text())
            written = board["route"][held["name"]]
            assert written["harness"] == tier_harness_fingerprint(REPO) and written["model"] == SESSION_MODEL, (
                f"the row does not name its harness and model: {written}")
            from caselib import tier_why_stale  # noqa: E402
            assert tier_why_stale("route", held["name"], written, list(suite.values()), REPO) == [], "a row just written is stale"
            pilot = dict(row, runs=1)
            assert tiers.record("route", held["name"], pilot, "0000000") is False, "a pilot took a measurement's row"

            # a body edit stales no routing row; a description edit does
            copy = ws / "copy"
            shutil.copytree(REPO / "skills", copy / "skills")
            shutil.copytree(held["dir"], copy / "evals" / held["name"])
            case = next(c for c in cases(copy) if c["name"] == held["name"])
            before = route_inputs(case, copy)
            skill_md = copy / "skills" / "refine-spec" / "SKILL.md"
            skill_md.write_text(skill_md.read_text() + "\nOne more sentence of body.\n")
            assert route_inputs(case, copy) == before, "a body edit staled a routing row"
            skill_md.write_text(skill_md.read_text().replace("description:", "description: Always", 1))
            assert route_inputs(case, copy) != before, "a description edit left routing fresh"

            # the limit
            limit_file = ws / "limit"
            limit_file.write_text("")
            os.environ["LIVESPEC_STUB_LIMIT_JUDGE"] = str(limit_file)
            try:
                tiers.ask("x", model="sonnet", system="s", schema={"type": "object", "properties": {"pass": {"type": "boolean"}}})
            except tiers.Limit:
                pass
            else:
                raise AssertionError("the account's limit was not read as the limit")

            # the sessions already had
            project = ws / "projects" / "-home-someone-app"
            project.mkdir(parents=True)
            session = [
                {"type": "user", "message": {"role": "user", "content": "I wish the list could be cleared at once"}},
                {"type": "assistant", "message": {"content": [{"type": "text", "text": "Filing it."},
                                                              {"type": "tool_use", "name": "Skill", "input": {"skill": "livespec:todo"}}]}},
                {"type": "user", "message": {"content": [{"type": "tool_result", "content": "Launching skill: livespec:todo"}]}},
                {"type": "user", "isMeta": True, "message": {"content": "Base directory for this skill: x"}},
                {"type": "assistant", "message": {"content": [{"type": "text", "text": "Filed as #3."}]}},
            ]
            (project / "s1.jsonl").write_text("\n".join(json.dumps(e) for e in session) + "\n")
            events, firings = tiers.read_session(project / "s1.jsonl", {"todo", "refine-spec"})
            assert [f["skill"] for f in firings] == ["todo"], f"the firing was not found: {firings}"
            cut = tiers.segment(events, firings, 0)
            assert cut.startswith("PERSON: I wish") and "Base directory" not in cut, f"the segment is not the person's request onward: {cut[:200]}"
            args = argparse.Namespace(source=str(ws / "projects"), include_self=False, regrade=False, limit=None,
                                      approved=True, judge_model="sonnet", max_concurrency=1)
            assert tiers.transcripts(args, list(suite.values())) == 0, "grading real sessions failed"
            graded = json.loads((ws / "results" / "transcripts" / "graded.json").read_text())
            assert "s1.jsonl#0" in graded["firings"] and "s1.jsonl" in graded["sessions"], f"nothing was graded: {graded}"
            assert all(r["verdict"] == "held" for r in graded["firings"]["s1.jsonl#0"]["rules"]), "the rules were not read back"
            args.approved = False
            assert tiers.transcripts(args, list(suite.values())) == 0, "what was graded was graded again"
        finally:
            os.environ.clear()
            os.environ.update(original)
            sys.path.remove(str(REPO / "evals" / "runner"))


def report_control() -> None:
    """The report may never exit non-zero, whatever it is handed.

    Not a fault table: there is nothing to break, because the whole promise is
    that nothing breaks. `gates.md` declares the report **not a gate** and
    `always-green` is what a report step going red would cost — so the check is
    that every degenerate input still leaves a zero exit and something printable.
    """
    import tempfile as _tempfile

    with _tempfile.TemporaryDirectory(prefix="livespec-report-") as workspace:
        good = Path(workspace) / "good.json"
        code, output = run(TRACE, SCRIPTS.parents[1], extra=["--json"])
        assert code == 0, "the traceability gate did not produce JSON for the report"
        good.write_text(output)
        bad = Path(workspace) / "bad.json"
        bad.write_text("not json at all")
        missing = Path(workspace) / "absent.json"

        for name, args in [
            ("both readings", [str(good), str(good)]),
            ("no base to compare against", [str(good), str(missing)]),
            ("an unreadable base", [str(good), str(bad)]),
            ("nothing readable at all", [str(bad)]),
            ("no arguments", []),
        ]:
            result = subprocess.run(
                [sys.executable, str(REPORT), *args], capture_output=True, text=True
            )
            assert result.returncode == 0, f"the report exited {result.returncode} on {name}"
            assert result.stdout.strip(), f"the report printed nothing on {name}"

        # The body is read twice — for its run block and, since 0082, for the
        # words it says before its evidence. Neither may cost a zero exit, and a
        # body that could be counted is counted.
        bodies = {
            "an empty body": b"",
            "a body that is only a folded block": b"<details><summary>Run</summary>\n\nlog\n</details>\n",
            "a fence that never closes": b"The point.\n```\n$ run\nno end\n",
            "bytes that are not text": bytes(range(256)) * 4,
            "a body of ten thousand words": b"word " * 10000,
        }
        for name, content in bodies.items():
            body = Path(workspace) / "body.md"
            body.write_bytes(content)
            result = subprocess.run(
                [sys.executable, str(REPORT), str(good), str(good), str(missing), str(missing), str(missing), str(body)],
                capture_output=True, text=True,
            )
            assert result.returncode == 0, f"the report exited {result.returncode} on {name}"
            assert "## The opening" in result.stdout, f"the report printed no opening on {name}"

        # The fault: a count that raises. The report is still built, the rest
        # of it printed, and the exit is still zero; only the section goes.
        broken = (
            "import sys\n"
            f"sys.path.insert(0, {str(SCRIPTS)!r})\n"
            "import report\n"
            "def opening(body):\n    raise RuntimeError('the count broke')\n"
            "report.opening = opening\n"
            "sys.exit(report.main())\n"
        )
        result = subprocess.run(
            [sys.executable, "-c", broken, str(good), str(good), str(missing), str(missing), str(missing), str(body)],
            capture_output=True, text=True,
        )
        assert result.returncode == 0, f"a count that raises made the report exit {result.returncode}"
        assert "## Spec health" in result.stdout, "a count that raises took the rest of the report with it"
        assert "## The opening" not in result.stdout, "a count that raised still printed a count"


def release_control() -> None:
    """The unbroken inputs, which must produce a release rather than a refusal."""
    stamped = stamp_ids(TABLE_ADDED, "0.9.0")
    assert "| `check:new-thing` | mechanical | 0.9.0 |" in stamped, "the new row was not stamped"
    assert NEXT not in stamped, "stamping left a row reading next"
    untouched = lambda text: [line for line in text.splitlines() if "check:new-thing" not in line]  # noqa: E731
    assert untouched(stamped) == untouched(TABLE_ADDED), "stamping touched a line it does not own"
    assert stamp_ids(TABLE_BASE, "0.9.0") == TABLE_BASE, "a table with nothing to stamp was changed"
    assert "| 0.9.0 |" in stamp_ids(TABLE_R_REVISED, "0.9.0"), "the release did not stamp a revised cell"
    assert check_ids_section(BODY_IDS_REVISED, TABLE_R_BASE, TABLE_R_REVISED)["meaning"] == ["gate:rule-to-test"], "a declared revision was refused"
    assert check_ids_section(BODY_IDS_REWORDED, TABLE_R_BASE, TABLE_R_REWORDED)["meaning"] == ["gate:rule-to-test"], "a declared rewording was refused"
    assert check_ids_section(BODY_IDS_P_REVISED, TABLE_P_BASE, TABLE_P_REVISED, ["check:pr-body-rules"])["now_next"] == ["check:pr-body-rules"], \
        "a revision driven by what the check reads was refused"
    assert check_ids_section(BODY_IDS_ADDED, TABLE_BASE, TABLE_ADDED)["added"] == ["check:new-thing"]
    assert check_ids_section(BODY_IDS_UNCHANGED, TABLE_BASE, TABLE_BASE)["added"] == []
    assert check_ids_section(BODY_IDS_BULLETS, TABLE_BASE, TABLE_ADDED)["added"] == ["check:new-thing"], "a bullet list is refused"
    ledger = "# Bindings\n\nReconciled against livespec **0.8.0** (`method/`) on **2026-01-01** — the sitting.\n\n| a | b |\n"
    stamped = stamp_ledger(ledger, "0.9.0", "2026-01-02")
    assert "livespec **0.9.0** (`method/`) on **2026-01-02** — the sitting." in stamped, "the stamp was not moved in place"
    assert stamped.replace("0.9.0", "0.8.0").replace("2026-01-02", "2026-01-01") == ledger, "stamping the ledger touched something else"
    rows = ledger + "| id | gate | state | evidence | reconciled |\n|---|---|---|---|---|\n| `gate:x` | x | automated | a \\| b | 0.8.0 |\n| `local:y` | y | automated | c | — |\n"
    assert "| a \\| b | 0.9.0 |" in stamp_ledger(rows, "0.9.0", "2026-01-02") and "| c | — |" in stamp_ledger(rows, "0.9.0", "2026-01-02"), "the release did not reconcile every row, or touched a local one"
    assert moves_audit_surface(["skills/setup/SKILL.md", "README.md", "method/gates.md", "method/requirements.md"]) == [
        "skills/setup/SKILL.md", "method/requirements.md",
    ], "the audit surface is not read from the paths"
    assert select_increment(["bug", "minor"]) == "minor", "the one release label is not read"
    assert extract_entry(GOOD_BODY) == "Body of the entry.", "the entry is not taken verbatim"
    assert next_version("0.8.0", "minor") == "0.9.0", "the increment does not apply"
    assert '"version": "0.9.0"' in bump_manifest('{\n  "version": "0.8.0"\n}', "0.9.0")
    log = prepend_entry("# Changelog\n\nhead\n\n## 0.8.0 — 2026-01-01\n\nold\n", "0.9.0", "2026-01-02", "Body.")
    assert log.index("## 0.9.0") < log.index("## 0.8.0"), "the new entry is not on top"
    assert "Body." in log, "the entry did not survive into the changelog"
    assert entries(log) == [("0.9.0", "2026-01-02"), ("0.8.0", "2026-01-01")], "the entries are not read back newest first"
    assert extract_gherkin(GOOD_BODY) == "Rule: it holds", "the quoted Gherkin is not read"
    assert extract_gherkin(
        "see https://x.test/o/r/blob/" + "a" * 40 + "/specs/features/a.feature"
    ).endswith(".feature"), "a pinned Gherkin link is not accepted"
    assert moves_spec(["specs/workflows/README.md", "specs/features/a.feature"]) == [
        "specs/features/a.feature"
    ], "the spec surface is not what triggers the Gherkin check"
    assert extract_run(BODY_WITH_RUN, "python3 gate.py").splitlines()[0] == "$ python3 gate.py", "the run block is not read"
    assert touches_the_run(["tests/test_x.py", "evals/README.md", "evals/case-rule/prompt.md", "method/gates.md"]) == [
        "tests/test_x.py", "evals/case-rule/prompt.md"
    ], "the run surface is not read from the paths"
    assert verification_command("| **Verification** | `python3 gate.py` |\n") == "python3 gate.py", "the verification command is not read from the bindings"


# (name, gate, mutation, expected outcome, a phrase the message must contain)
def seven_rules() -> str:
    """A feature one rule past the soft limit. Every rule is planned and has an
    example, so the only thing wrong with the file is its size. See specs/changes/0047."""
    rules = "".join(
        f"\n  @rule:seven-{n} @planned\n  Rule: thing {n} is true\n\n"
        f"    Example: it shows thing {n}\n      Given a list\n      When they look\n      Then thing {n} is there\n"
        for n in range(1, 8)
    )
    return "@feature:seven @workflow:read-it\nFeature: Seven of them\n" + rules


def long_feature() -> str:
    """A feature past the line limit: one planned rule under the kind of comment
    the template ships with, repeated until the file is longer than the soft limit."""
    padding = "".join(f"  # line {n} of a file that has grown past the soft limit\n" for n in range(1, 121))
    return (
        "@feature:long @workflow:read-it\nFeature: A long one\n\n" + padding
        + "\n  @rule:long-one @planned\n  Rule: the thing is true\n\n"
        "    Example: it shows the thing\n      Given a list\n      When they look\n      Then the thing is there\n"
    )


FAULTS = [
    ("live rule with no case", TRACE,
     lambda r: drop(r, "evals/case-rule"), "fails", "no eval case claims it"),
    ("case claims a rule that does not exist", TRACE,
     lambda r: edit(r, "evals/case-rule/prompt.md", "rule:one", "rule:nope"), "fails", "does not exist"),
    ("@planned rule that has a case", TRACE,
     lambda r: edit(r, "specs/features/core/core.feature", "@rule:one", "@rule:one @planned"), "fails", "should have come off"),
    ("feature naming no workflow", TRACE,
     lambda r: edit(r, "specs/features/core/core.feature", " @workflow:read-it", ""), "fails", "names no @workflow:"),
    ("feature naming a workflow that does not exist", TRACE,
     lambda r: edit(r, "specs/features/core/core.feature", "@workflow:read-it", "@workflow:nope"), "fails", "does not exist"),
    ("workflow claimed by no feature", TRACE,
     lambda r: drop(r, "specs/features/core/core.feature"), "fails", "claimed by no feature"),
    ("workflow walked by no case", TRACE,
     lambda r: drop(r, "evals/case-walk"), "fails", "walked by no eval case"),
    ("workflow naming a persona that does not exist", TRACE,
     lambda r: edit(r, "specs/workflows/read-it.feature", "@persona:reader", "@persona:nope"), "fails", "does not exist"),
    ("workflow naming no persona", TRACE,
     lambda r: edit(r, "specs/workflows/read-it.feature", " @persona:reader", ""), "fails", "names no live @persona:"),
    ("persona named by no workflow", TRACE,
     lambda r: write(r, "specs/personas/nobody.md", "@persona:nobody\n\n# Nobody\n"), "fails", "named by no workflow"),
    ("persona retired while a workflow still names them", TRACE,
     lambda r: edit(r, "specs/personas/reader.md", "@persona:reader", "@persona:reader @retired"), "fails", "names no live @persona:"),
    ("workflow naming a journey that does not exist", TRACE,
     lambda r: edit(r, "specs/workflows/read-it.feature", "@journey:arc", "@journey:nope"), "fails", "does not exist"),
    ("duplicate rule id", TRACE,
     lambda r: write(r, "specs/features/core/again.feature",
                     "@feature:again @workflow:read-it\nFeature: Again\n\n  @rule:one\n  Rule: also true\n\n"
                     "    Example: shows it\n      Given a\n      When b\n      Then c\n"), "fails", "ids are unique"),
    ("rule with no example", TRACE,
     lambda r: edit(r, "specs/features/core/core.feature",
                    "    Example: it shows the thing\n      Given a list\n      When they look\n      Then the thing is there\n", ""),
     "fails", "no example is an opinion"),
    ("example outside any rule", TRACE,
     lambda r: edit(r, "specs/features/core/core.feature", "Feature: The core of it\n",
                    "Feature: The core of it\n\n  Example: loose\n    Given a\n    When b\n    Then c\n"),
     "fails", "outside any Rule:"),
    ("refusal rule losing the tag that makes its case legitimate", TRACE,
     lambda r: edit(r, "specs/features/core/core.feature", "@rule:two @refusal", "@rule:two"),
     "warns", "promises a behaviour"),
    ("workflow naming no journey", TRACE,
     lambda r: edit(r, "specs/workflows/read-it.feature", " @journey:arc @phase:coming-back", ""), "warns", "names no @journey:"),
    # A phase is the heading of a column in the journey's map; naming one the
    # map does not have is a dangling reference. See specs/changes/0084.
    ("a workflow naming a phase its journey does not have", TRACE,
     lambda r: edit(r, "specs/workflows/read-it.feature", "@phase:coming-back", "@phase:going-back"),
     "fails", "which no journey it names has"),
    # The two soft limits. Warnings on purpose — small files are the point and a
    # hard cap is not — and until these two, the one shape check in trace.py
    # nothing had ever seen speak. See specs/changes/0047.
    ("a feature holding more rules than the soft limit", TRACE,
     lambda r: write(r, "specs/features/core/seven.feature", seven_rules()), "warns", "soft limit"),
    ("a feature longer than the soft limit", TRACE,
     lambda r: write(r, "specs/features/core/long.feature", long_feature()), "warns", "soft limit"),
    # The file every session reads first. Seven ways it fails, none of them
    # about what it says — that is the sitting's and the audit's. See
    # specs/changes/0048.
    ("a context file past its ceiling", TRACE,
     lambda r: write(r, "CLAUDE.md", CONTEXT_FILE + "\nOne more line than the bindings allow.\n"),
     "fails", "against a ceiling of"),
    ("a context file with no ceiling row", TRACE,
     lambda r: edit(r, "specs/setup/README.md", ROW_CEILING + "\n", ""), "fails", "names no context file ceiling"),
    ("a ceiling above the reader's limit", TRACE,
     lambda r: edit(r, "specs/setup/README.md", ROW_CEILING,
                    ROW_CEILING.replace(f"{len(CONTEXT_FILE.splitlines())} lines", "250 lines")),
     "fails", "above the 200"),
    ("no context file at the root", TRACE,
     lambda r: drop(r, "CLAUDE.md"), "fails", "no CLAUDE.md at the root"),
    ("a context file with no numbered list", TRACE,
     lambda r: write(r, "CLAUDE.md", CONTEXT_FILE.replace(
         "1. Step 1 of the loop.\n2. Step 2 of the loop.\n3. Step 3 of the loop.\n", "The loop is described elsewhere.\n")),
     "fails", "no numbered list"),
    ("a loop of nine steps", TRACE,
     lambda r: (write(r, "CLAUDE.md", context_file(9)),
                edit(r, "specs/setup/README.md", ROW_CEILING,
                     ROW_CEILING.replace(f"{len(CONTEXT_FILE.splitlines())} lines", f"{len(context_file(9).splitlines())} lines"))),
     "fails", "at most 8"),
    ("a context file with no fenced block", TRACE,
     lambda r: write(r, "CLAUDE.md", CONTEXT_FILE.replace("```sh\npython3 gate.py\npython3 trees.py new <name>   # a tree for the next change\n```\n", "python3 gate.py\n")),
     "fails", "no fenced block"),
    ("a context file that does not link to the bindings", TRACE,
     lambda r: write(r, "CLAUDE.md", CONTEXT_FILE.replace("(specs/setup/README.md)", "(specs/README.md)")),
     "fails", "does not link to"),
    # The same ceiling for every part that only grows. See specs/changes/0085.
    ("a part past its ceiling", TRACE,
     lambda r: edit(r, "specs/setup/README.md", "`specs/` 1,000 lines", "`specs/` 10 lines"),
     "fails", "against a ceiling of 10"),
    ("no Ceilings row", TRACE,
     lambda r: edit(r, "specs/setup/README.md", ROW_CEILINGS + "\n", ""), "fails", "carries no Ceilings row"),
    # A rule names what it crosses. The green fixture carries no crossing; these
    # two introduce one. `boundary:store` is a row the fixture's bindings carry,
    # so the second warns rather than fails. See specs/changes/0053.
    ("a rule crossing a boundary the bindings have no row for", TRACE,
     lambda r: edit(r, "specs/features/core/core.feature", "@rule:one\n", "@rule:one @crosses:ghost\n"),
     "fails", "no row for"),
    ("a crossing rule with a single example", TRACE,
     lambda r: edit(r, "specs/features/core/core.feature", "@rule:one\n", "@rule:one @crosses:store\n"),
     "warns", "boundary misbehaving"),
    # A feature names what it uses. The fixture holds one feature, `core`; a
    # @uses naming any other id is the reference left behind by a rename, and
    # one on a Rule: is in the wrong place. See specs/changes/0083.
    ("a feature using a feature that does not exist", TRACE,
     lambda r: edit(r, "specs/features/core/core.feature", "@feature:core @workflow:read-it\n",
                    "@feature:core @workflow:read-it\n@uses:card\n"),
     "fails", "names no feature"),
    ("a feature's @uses on a rule rather than the feature", TRACE,
     lambda r: edit(r, "specs/features/core/core.feature", "@rule:one\n", "@rule:one @uses:core\n"),
     "fails", "goes on the Feature: line"),
    ("case graded only by what fired", SUITE,
     lambda r: write(r, "evals/case-rule/graders/outcome.md", "---\ntype: tool_used\ntool: Skill\nmin: 1\n---\n"),
     "fails", "never by what came out"),
    ("case run fewer times than the floor", SUITE,
     lambda r: edit(r, "evals/case-rule/prompt.md", "runs: 3", "runs: 1"), "fails", "the floor is 3"),
    # A claim is a grader that can fail. See specs/changes/0066.
    ("a claimed rule no grader tests", SUITE,
     lambda r: edit(r, "evals/case-rule/graders/outcome.md", "rule: one\n", ""), "fails", "no grader names it"),
    ("a grader naming a rule the case does not claim", SUITE,
     lambda r: edit(r, "evals/case-rule/graders/outcome.md", "rule: one\n", "rule: two\n"), "fails", "does not claim"),
    # A case names the world it runs in. See specs/changes/0054 and #123.
    ("a case that declares no workspace", SUITE,
     lambda r: edit(r, "evals/case-rule/prompt.md", "workspace: empty — the fixture's cases run in no repository\n", ""), "fails", "declares no workspace"),
    ("a case that says empty and not why", SUITE,
     lambda r: edit(r, "evals/case-rule/prompt.md", "workspace: empty — the fixture's cases run in no repository", "workspace: empty"), "fails", "not why"),
    # A case is a sitting, not a turn. See specs/changes/0058 and #133.
    ("a person with nothing on the sheet", SUITE,
     lambda r: write(r, "evals/case-rule/person.md", "---\nreplies: 2\n---\n"), "fails", "nothing on the sheet"),
    ("a shell entry that leaves the machine", SUITE,
     lambda r: write(r, "evals/case-rule/case.yaml", "shell: [python3, gh]\n"), "fails", "leaves the machine"),
    ("the last should-not-fire case removed", SUITE,
     lambda r: drop(r, "evals/case-neg"), "fails", "no should-not-fire case"),
    ("a skill held by no case", SUITE,
     lambda r: write(r, "skills/orphan/SKILL.md", "---\nname: orphan\ndescription: x\n---\n"), "fails", "held by no eval case"),
    ("the documented invocation loses its baseline", SUITE,
     lambda r: edit(r, "evals/README.md", "--ablation with-without ", ""), "fails", "no longer names"),
    ("a scaffold_script that names no file", SUITE,
     lambda r: write(r, "evals/case-rule/case.yaml", "scaffold_script: nope.sh\n"),
     "fails", "does not exist in the case directory"),
    ("a scaffolded case whose documented invocation never lays the fixture down", SUITE,
     lambda r: (write(r, "evals/case-rule/case.yaml", "scaffold_script: scaffold.sh\n"),
                write(r, "evals/case-rule/scaffold.sh", "mkdir -p specs\n")),
     "fails", "does not name '--scaffold'"),
    ("a gated tool a case asks for is never granted", SUITE,
     lambda r: edit(r, "evals/README.md", " --allow-tools Write", ""), "fails", "never grants"),
    ("two cases sharing a number", SUITE,
     lambda r: (shutil.copytree(r / "evals/case-rule", r / "evals/07-one"), shutil.copytree(r / "evals/case-rule", r / "evals/07-two")),
     "fails", "share the number 07"),
    ("a case with no row in the table", SUITE,
     lambda r: edit(r, "evals/README.md", "| `case-walk` | holds the thing | it stops holding it |\n", ""),
     "fails", "no row in 'What each case is for'"),
    ("a row for a case nobody has", SUITE,
     lambda r: edit(r, "evals/README.md", "|---|---|---|\n",
                    "|---|---|---|\n| `case-gone` | holds the thing | it stops holding it |\n"),
     "fails", "which is not a case directory"),
    ("the runner losing its refusal of an unapproved run", SUITE,
     lambda r: write(r, "evals/runner/run.py", "# a runner that just runs, spending whatever it spends\n"),
     "fails", "no longer refuses an unapproved run"),
    ("the runner letting a run below the floor take a measurement's row", SUITE,
     lambda r: write(r, "evals/runner/run.py",
                     "# refuses without --i-approve-the-cost, and writes the board whatever it ran\n"),
     "fails", "caselib.replaces()"),
    # The tier runner is held by the same three guards (0072).
    ("the tier runner losing its refusal of an unapproved run", SUITE,
     lambda r: write(r, "evals/runner/tiers.py", "# a tier runner that just runs; it is only cents\n"),
     "fails", "A call at a time is still"),
    ("the tier runner letting a pilot take a measurement's row", SUITE,
     lambda r: write(r, "evals/runner/tiers.py", "# refuses without --i-approve-the-cost, writes whatever it ran\n"),
     "fails", "tier row measured at the floor"),
    ("the tier runner losing the model the bindings name", SUITE,
     lambda r: write(r, "evals/runner/tiers.py", "# refuses without --i-approve-the-cost, asks replaces( first\n"),
     "fails", "Routing turns and first replies"),
    ("a tier runner the suite's page never documents", SUITE,
     lambda r: write(r, "evals/runner/tiers.py",
                     "# refuses without --i-approve-the-cost, asks replaces( first, default=SESSION_MODEL\n"),
     "fails", "does not document `python3 evals/runner/tiers.py --changed`"),
    # A measurement names its model. See specs/changes/0057 and #130.
    ("the runner losing the model the bindings name", SUITE,
     lambda r: write(r, "evals/runner/run.py",
                     "# refuses without --i-approve-the-cost, asks caselib.replaces( before it writes, "
                     "and runs on whatever model the account defaults to\n"),
     "fails", "defaults --model"),
    ("a measurement whose inputs moved on", BOARD,
     lambda r: edit(r, "evals/case-rule/prompt.md", "Do the thing.", "Do the other thing."), "warns", "changed since"),
    ("a measurement whose rule was reworded", BOARD,
     lambda r: edit(r, "specs/features/core/core.feature", "the thing is there", "the thing is elsewhere"), "warns", "changed since"),
    ("a tier row the board has never measured", BOARD,
     lambda r: drop_board_entry(r, "case-walk", "route"), "warns", "never measured"),
    ("a board entry from fewer runs than the floor", BOARD,
     lambda r: board_runs(r, "case-walk", 1), "warns", "below the floor"),
    ("a tier row measured on another model", BOARD,
     lambda r: board_field(r, "case-walk", "model", "claude-opus-5[1m]", "route"), "warns", "measured on"),
    ("a tier row from another harness", BOARD,
     lambda r: board_field(r, "case-walk", "harness", "0000000000000000", "first"), "warns", "harness that has since changed"),
    # The tiers carry freshness; each is staled by what it can see (0072).
    ("a description edited after routing was measured", BOARD,
     lambda r: edit(r, "skills/refine-spec/SKILL.md", "description: Turns a request into a spec.",
                    "description: Turns any request at all into a spec."), "warns", "a skill's description or the case"),
    ("a skill body edited after its first moves were judged", BOARD,
     lambda r: edit(r, "skills/refine-spec/SKILL.md", "# Refine\n", "# Refine, and ask first\n"),
     "warns", "a skill it holds has changed since"),
    ("a rubric edited after its first moves were judged", BOARD,
     lambda r: edit(r, "evals/case-walk/graders/outcome.md", "The reply does the thing.", "The reply does the thing well."),
     "warns", "a rubric has changed since"),
    ("a tier row from fewer runs than the floor", BOARD,
     lambda r: board_field(r, "case-walk", "runs", 1, "first"), "warns", "first row(s) below the floor"),
    ("a stale canary sitting warns rather than fails", BOARD,
     lambda r: board_field(r, "case-walk", "inputs", "0000000000000000"), "warns", "canary pool"),
    ("an llm grader with an empty rubric", SUITE,
     lambda r: write(r, "evals/case-rule/graders/outcome.md", "---\ntype: llm\nweight: 1\n---\n"),
     "fails", "will pass on anything"),
    ("every case removed", SUITE,
     lambda r: [drop(r, f"evals/{c}") for c in ("case-rule", "case-walk", "case-neg")],
     "fails", "measurement of nothing"),
    # The record of what was injected is itself something a gate holds. Until these
    # four, checks.py was the one gate here that could never be broken on purpose —
    # it took no root — and so the one never known to fire.
    ("a Pi extension that reaches the model", CHECKS,
     lambda r: write(r, "extensions/chatty.ts", 'import x from "fs";\nexport default (pi) => pi.sendMessage("hi");\n'),
     "fails", "which reaches the model"),
    ("the fault injection record losing a row", CHECKS,
     lambda r: edit(r, "specs/setup/README.md", "| live rule with no case | fails | \u2714 |\n", ""),
     "fails", "has no row for"),
    ("the record naming a fault nobody injects", CHECKS,
     lambda r: edit(r, "specs/setup/README.md", "| Injected fault | Expected | Result |\n|---|---|---|\n",
                    "| Injected fault | Expected | Result |\n|---|---|---|\n| a fault nobody injects | fails | \u2714 |\n"),
     "fails", "which inject.py does not hold"),
    ("a recorded fault whose expected result was flipped", CHECKS,
     lambda r: edit(r, "specs/setup/README.md",
                    "| workflow naming no journey | **warns, does not fail** | \u2714 |",
                    "| workflow naming no journey | fails | \u2714 |"),
     "fails", "inject.py expects it to warns"),
    ("the bindings losing a gate verify.py runs", CHECKS,
     lambda r: edit(r, "specs/setup/README.md", "`evalsuite.py`, ", ""),
     "fails", "verify.py runs"),
    # The record an audit in a consuming repository reads by. Every version
    # reaches an entry — the release faults below hold that — but nothing held
    # the shape the reading depends on until these two. See specs/changes/0038.
    ("a changelog heading the reader cannot parse", CHECKS,
     lambda r: edit(r, "CHANGELOG.md", "## 0.0.0 — 2026-01-01", "## 0.0.0"),
     "fails", "is not `## <version> — <date>`"),
    ("a manifest version with no changelog entry", CHECKS,
     lambda r: edit(r, ".claude-plugin/plugin.json", '"version": "0.0.0"', '"version": "0.0.1"'),
     "fails", "has no CHANGELOG.md entry"),
    # The one list an audit is held to. An id whose since names a release nobody
    # shipped would send an audit reading "arrived after your stamp" to a version
    # that does not exist; the same id twice is two rows for one promise. See
    # specs/changes/0041.
    ("an id whose since names a release the changelog does not have", CHECKS,
     lambda r: edit(r, "method/requirements.md", "| `check:stamp-present` | mechanical | 0.0.0 |",
                    "| `check:stamp-present` | mechanical | 0.0.9 |"),
     "fails", "has no CHANGELOG.md entry; an audit would report"),
    ("the same id twice in the id table", CHECKS,
     lambda r: duplicate_row(r, "method/requirements.md", "| `check:stamp-present` |"),
     "fails", "appears twice"),
    # The tool and the table are one list, and the tests are bound to rules.
    # See specs/changes/0041, part two.
    ("a check the tool answers that the id table does not name", CHECKS,
     lambda r: drop_row(r, "method/requirements.md", "| `check:ledger-shape` |"),
     "fails", "the tool performs check:ledger-shape and the id table does not name it"),
    ("an id in the table no function answers", CHECKS,
     lambda r: edit(r, "method/requirements.md", "| `check:stamp-present` |", "| `check:ghost` | mechanical | 0.0.0 | record | — | | nobody answers this |\n| `check:stamp-present` |"),
     "fails", "names check:ghost and no function"),
    # A skill a strict YAML reader refuses is dropped whole, and Pi says nothing
    # when it does; refine-workflows was invisible there for eleven versions
    # while this gate read it line by line and passed it. See specs/changes/0067.
    ("a skill description with ': ' in it, unquoted", CHECKS,
     lambda r: edit(r, "skills/refine-spec/SKILL.md", "description: Turns a request into a spec.",
                    "description: Turns a request into a spec: never the code."),
     "fails", "opens a nested mapping"),
    ("a skill description whose quote never closes", CHECKS,
     lambda r: edit(r, "skills/refine-spec/SKILL.md", "description: Turns a request into a spec.",
                    'description: "Turns a request into a spec.'),
     "fails", "never closes"),
    ("a test claiming a rule that does not exist", TRACE,
     lambda r: edit(r, "tests/test_thing.py", 'rule("two")', 'rule("nope")'),
     "fails", "does not exist"),
    ("a test outside any rule", TESTS,
     lambda r: edit(r, "tests/test_thing.py", '    @rule("two")\n', ""),
     "fails", "names no rule"),
    ("a failing test", TESTS,
     lambda r: edit(r, "tests/test_thing.py", "assertTrue(True)", "assertTrue(False)"),
     "fails", "the tests are red"),
    ("a test naming a rule that is still @planned", TESTS,
     lambda r: edit(r, "specs/features/core/core.feature", "@rule:two @refusal", "@rule:two @refusal @planned"),
     "fails", "the tests are red"),
    # A test that did not run claims nothing. The marker empties the claim in
    # the traceability gate; the count is the runner's gate's. See specs/changes/0051.
    ("a skipped rule-bound test claiming a rule", TRACE,
     lambda r: edit(r, "tests/test_thing.py", '    @rule("two")\n', '    @unittest.skip("not today")\n    @rule("two")\n'),
     "fails", "claims nothing"),
    ("the runner ran fewer rule-bound tests than the tree holds", TESTS,
     lambda r: write(r, "tests/test_more.py",
                     "import sys\nfrom pathlib import Path\n\n"
                     "sys.path.insert(0, str(Path(__file__).resolve().parent))\n"
                     "from rulelib import rule  # noqa: E402\n\n\n"
                     "class More:  # not a TestCase: the runner never collects it\n"
                     "    @rule(\"one\")\n"
                     "    def test_the_thing_is_true(self):\n"
                     "        assert True\n"),
     "fails", "the runner ran"),
]


def duplicate_row(root: Path, relative: str, prefix: str) -> None:
    path = root / relative
    lines = path.read_text().splitlines(keepends=True)
    hit = next((line for line in lines if line.startswith(prefix)), None)
    if hit is None:
        raise SystemExit(f"inject: {relative} has no row starting {prefix!r}")
    path.write_text("".join(line + hit if line == hit else line for line in lines))


def drop_row(root: Path, relative: str, prefix: str) -> None:
    path = root / relative
    lines = path.read_text().splitlines(keepends=True)
    if not any(line.startswith(prefix) for line in lines):
        raise SystemExit(f"inject: {relative} has no row starting {prefix!r}")
    path.write_text("".join(line for line in lines if not line.startswith(prefix)))


# The variables that tell git where a repository is. Git exports GIT_DIR into
# hooks run from a linked worktree, and a child git that inherits it ignores its
# working directory — which is how a fixture once landed as commits on the real
# branch and flipped the real repository to bare (#127). A fixture is a
# repository of its own, wherever the process building it was started from.
GIT_LOCATION_VARS = (
    "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR",
    "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_PREFIX", "GIT_NAMESPACE",
)


def git_env() -> dict[str, str]:
    """The process environment minus everything that relocates a repository."""
    return {key: value for key, value in os.environ.items() if key not in GIT_LOCATION_VARS}


def git_in(root: Path, *args: str) -> None:
    """Run git inside a fixture, and only inside it. The one sanctioned way."""
    subprocess.run(
        ["git", "-c", "user.name=fixture", "-c", "user.email=fixture@example.test", *args],
        cwd=root, capture_output=True, check=True, env=git_env(),
    )


def as_git_repo_with_a_stray_change(root: Path) -> None:
    git_in(root, "init", "-q")
    git_in(root, "add", "-A")
    git_in(root, "commit", "-q", "-m", "fixture")
    (root / "src").mkdir(exist_ok=True)
    (root / "src" / "app.js").write_text("// a fix that strayed into the wiring\n")
    git_in(root, "add", "-A")
    (root / "src" / "app.js").write_text("// changed after being added\n")


def as_git_history(root: Path, steps: list[tuple[str, dict[str, str]]], merge: bool = True,
                   merge_message: str = "Merge pull request #9 from o/change") -> None:
    """A fixture audited once, then one branch of (message, files) commits merged after the audit —
    by a merge commit, or squashed. The record stays untracked, so the audit is not a change."""
    git_in(root, "init", "-q", "-b", "main")
    git_in(root, "add", "-A")
    git_in(root, "commit", "-q", "-m", "fixture")
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=root, capture_output=True, text=True, env=git_env()).stdout.strip()
    git_in(root, "checkout", "-q", "-b", "change")
    for message, files in steps:
        for path, text in files.items():
            write(root, path, text)
        git_in(root, "add", "-A")
        git_in(root, "commit", "-q", "-m", message)
    git_in(root, "checkout", "-q", "main")
    if merge:
        git_in(root, "merge", "-q", "--no-ff", "-m", merge_message, "change")
    else:
        git_in(root, "merge", "-q", "--squash", "change")
        git_in(root, "commit", "-q", "-m", "the change (#9)")
    write(root, "specs/setup/audit.md", f"# Audit record\n\n**Audited 2026-01-01 · livespec 1.0.0 · stamp 1.0.0 · HEAD {head} · audit 1**\n")


def isolation_control() -> None:
    """A fixture is a repository of its own. With GIT_DIR pointing at a decoy
    repository — the environment a linked worktree's hook hands its children —
    building a git fixture lands nothing in the decoy: no commit, no change to
    core.bare. The fixture carries a commit of its own. See #127, 0056."""
    with tempfile.TemporaryDirectory() as workspace:
        decoy = Path(workspace) / "decoy"
        decoy.mkdir()
        git_in(decoy, "init", "-q")
        read = lambda cwd, *args: subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, env=git_env()).stdout.strip()  # noqa: E731
        bare_before = read(decoy, "config", "--get", "core.bare")
        fixture = Path(workspace) / "fixture"
        build(fixture)
        original = dict(os.environ)
        os.environ["GIT_DIR"] = str(decoy / ".git")
        os.environ.pop("GIT_WORK_TREE", None)
        try:
            as_git_repo_with_a_stray_change(fixture)
        finally:
            os.environ.clear()
            os.environ.update(original)
        gained = read(decoy, "rev-list", "--all", "--count")
        assert gained in ("", "0"), f"the decoy repository gained {gained} commit(s); the fixture followed GIT_DIR"
        bare_after = read(decoy, "config", "--get", "core.bare")
        assert bare_after == bare_before, f"the decoy's core.bare moved from {bare_before!r} to {bare_after!r}"
        assert (fixture / ".git").is_dir(), "the fixture has no repository of its own"
        own = read(fixture, "rev-list", "--all", "--count")
        assert own == "1", f"the fixture holds {own!r} commit(s) rather than its one"


STUB_CLAUDE = r'''#!/usr/bin/env python3
"""A stand-in for the claude CLI, so the harness can be proved without spending.

Records every argument list it was called with, then answers as a judge or as
the person when asked for a JSON schema — the envelope `--output-format json`
prints, the answer inside `structured_output`, a price beside it — and
otherwise as a session: the stream-json transcript, whose `init` event names
the model it was given, one assistant turn and one result per user message
read from stdin. The first result asks a question; every later one is
finished. The person says "Go ahead." to the question and done to anything else.
The account's limit: while the file LIVESPEC_STUB_LIMIT_SESSION names exists, a
session whose prompt asks to hit the limit gets the 429 envelope instead and the
file is consumed; LIVESPEC_STUB_LIMIT_JUDGE does the same to one judge call.
"""
import json
import os
import re
import sys

LIMIT = {"type": "result", "subtype": "success", "is_error": True, "api_error_status": 429,
         "result": "You've hit your session limit · resets 1pm (Asia/Yerevan)", "total_cost_usd": 0}


def limited(kind):
    path = os.environ.get("LIVESPEC_STUB_LIMIT_" + kind, "")
    if path and os.path.exists(path):
        os.remove(path)
        return True
    return False


args = sys.argv[1:]
with open(os.environ["LIVESPEC_STUB_LOG"], "a") as log:
    log.write(json.dumps(args) + "\n")
if "--json-schema" in args:
    schema = args[args.index("--json-schema") + 1]
    prompt = sys.stdin.read()
    if '"reply"' in schema:
        answer = {"reply": "Go ahead.", "done": False} if "may I start?" in prompt else {"reply": "", "done": True}
    elif limited("JUDGE"):
        print(json.dumps(LIMIT))
        sys.exit(1)
    elif '"applies"' in schema:
        # a first move's rubrics (0072): every one applies and passes
        wanted = int(re.search(r"Return exactly (\d+) verdicts", prompt).group(1))
        answer = {"verdicts": [{"id": n, "applies": True, "pass": True, "reason": "the stand-in approves"}
                               for n in range(1, wanted + 1)]}
    elif '"weakened"' in schema or '"not-tested"' in schema:
        # a review, or a real session's firing: every rule headed is held
        ids = re.findall(r"^### (\S+)$", prompt, re.M)
        answer = {"rules": [{"id": i, "verdict": "held", "quote": "q", "reason": "the stand-in approves"} for i in ids]}
    elif '"findings"' in schema:
        answer = {"findings": []}
    else:
        answer = {"pass": True, "reason": "the stand-in approves"}
    print(json.dumps({"type": "result", "subtype": "success", "structured_output": answer,
                      "result": json.dumps(answer), "total_cost_usd": 0.04}))
    sys.exit(0)
if "--system-prompt" in args:
    # a first move: one reply, no tools, the envelope --output-format json prints
    sys.stdin.read()
    print(json.dumps({"type": "result", "subtype": "success", "result": "What is the job under this?",
                      "total_cost_usd": 0.01}))
    sys.exit(0)
if "--tools" in args and args[args.index("--tools") + 1] == "Skill":
    # a routing turn: reaches for the skill LIVESPEC_STUB_SKILL names, then hits its one-turn ceiling
    sys.stdin.read()
    skill = os.environ.get("LIVESPEC_STUB_SKILL", "livespec:refine-spec")
    print(json.dumps({"type": "system", "subtype": "init", "model": args[args.index("--model") + 1]}))
    if os.environ.get("LIVESPEC_STUB_ROUTE_ERROR"):
        # a logged-out CLI: an errored result and no turn at all (#264)
        print(json.dumps({"type": "result", "subtype": "success", "is_error": True,
                          "result": "OAuth session expired", "total_cost_usd": 0}))
        sys.exit(1)
    if skill:
        print(json.dumps({"type": "assistant", "message": {"content": [
            {"type": "tool_use", "name": "Skill", "input": {"skill": skill}}]}}))
    print(json.dumps({"type": "result", "subtype": "error_max_turns", "result": "", "total_cost_usd": 0.02}))
    sys.exit(1)
model = args[args.index("--model") + 1] if "--model" in args else "the-account-default"
print(json.dumps({"type": "system", "subtype": "init", "model": model, "tools": []}), flush=True)
turn, cost, hit, wants = 0, 0.0, False, False
for line in sys.stdin:
    if not line.strip():
        continue
    turn += 1
    if turn == 1 and "hit the limit" in line and limited("SESSION"):
        print(json.dumps(LIMIT), flush=True)
        sys.exit(1)
    cost += 0.25
    if turn == 1:
        wants = "ceiling" in line  # a sitting whose prompt asks for the ceiling hits it in its second round
    ceiling = turn == 2 and wants
    text = "Question: may I start?" if turn == 1 else "Finished."
    print(json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": text}]}}), flush=True)
    if ceiling:
        hit = True
        print(json.dumps({"type": "result", "subtype": "error_max_turns", "result": "", "total_cost_usd": cost}), flush=True)
    else:
        print(json.dumps({"type": "result", "subtype": "success", "result": text, "total_cost_usd": cost}), flush=True)
sys.exit(1 if hit else 0)
'''


def runner_control() -> None:
    """A measurement names its model. Against a stand-in `claude` on PATH — the
    only way to prove the harness without spending — the provider passes the
    bindings' model and records the model the session's init event says it ran
    on; the judge's verdict is read from the JSON envelope and its cost
    ledgered; the runner sums the ledger into the case's cost, writes model,
    judge and harness into the row, and its refusal's estimate names the model
    the board's costs were made on. See #130, 0057."""
    import importlib

    runner_dir = REPO / "evals" / "runner"
    llm_grader = next(
        p for p in sorted((REPO / "evals").glob("*/graders/*.md"))
        if "type: llm" in p.read_text() and "focus: last_message" in p.read_text()
    )
    with tempfile.TemporaryDirectory(prefix="livespec-runner-") as workspace:
        ws = Path(workspace)
        stub_dir = ws / "bin"
        stub_dir.mkdir()
        stub = stub_dir / "claude"
        stub.write_text(STUB_CLAUDE)
        stub.chmod(0o755)
        run_dir = ws / "run"
        run_dir.mkdir()
        log = ws / "argv.jsonl"
        original = dict(os.environ)
        os.environ.update({
            "PATH": f"{stub_dir}{os.pathsep}{os.environ.get('PATH', '')}",
            "LIVESPEC_STUB_LOG": str(log),
            "LIVESPEC_ROOT": str(REPO),
            "LIVESPEC_RUN_DIR": str(run_dir),
            "LIVESPEC_SESSION_MODEL": SESSION_MODEL,
            "LIVESPEC_JUDGE_MODEL": "sonnet",
        })
        sys.path.insert(0, str(runner_dir))
        try:
            provider = importlib.import_module("provider")
            asserts = importlib.import_module("asserts")
            runner = importlib.import_module("run")
            response = provider.call_api(
                "Do the thing.", {"config": {"with_plugin": False}},
                {"vars": {"case": "case-rule", "max_turns": "3", "timeout_seconds": "60",
                          "allowed_tools": "", "disallowed_tools": "Bash"}},
            )
            assert "error" not in response, f"the stand-in session errored: {response.get('error')}"
            session_args = json.loads(log.read_text().splitlines()[0])
            assert "--model" in session_args and session_args[session_args.index("--model") + 1] == SESSION_MODEL, (
                f"the provider did not pass --model {SESSION_MODEL}: {session_args}")
            recorded = (response.get("metadata") or {}).get("model")
            assert recorded == SESSION_MODEL, f"the row would record {recorded!r}, not what the init event said"
            verdict = asserts.get_assert("done", {
                "config": {"grader": str(llm_grader.relative_to(REPO))},
                "vars": {"case": "case-rule"},
                "providerResponse": {"metadata": response["metadata"]},
            })
            assert verdict.get("pass") is True and "stand-in" in verdict.get("reason", ""), (
                f"the verdict was not read from structured_output: {verdict}")
            ledger = run_dir / "judge.jsonl"
            assert ledger.exists(), "the judge's cost was not ledgered"
            line = json.loads(ledger.read_text().splitlines()[0])
            assert line["case"] == "case-rule" and line["arm"] == "without" and abs(line["cost"] - 0.04) < 1e-9, (
                f"the ledger line is not the judge's: {line}")
            results = run_dir / "results.json"
            row = {
                "vars": {"case": "case-rule"}, "response": {"cost": 0.25, "metadata": response["metadata"]},
                "gradingResult": {"score": 1.0, "componentResults": [{"pass": True, "score": 1.0, "reason": "ok"}]},
            }
            results.write_text(json.dumps({"results": {"results": [
                dict(row, provider={"label": "with-plugin"}), dict(row, provider={"label": "without-plugin"}),
            ]}}))
            stats, measured, sessions = runner.collect(results)
            assert sessions == 2 and "case-rule" in measured, f"collect() lost the sessions: {stats}"
            whole = stats["case-rule"]["cost"]
            assert abs(whole - (0.25 * 2 + 0.04)) < 1e-9, f"the case's cost is {whole}, not sessions plus the ledger"
            fake_case = {"name": "case-rule", "dir": REPO / "evals" / "06-neg-commit-message",
                         "claims": {"rules": [], "skills": []}}
            entry = runner.entry_for(stats["case-rule"], fake_case, REPO, "0000000", "sonnet")
            assert entry["model"] == SESSION_MODEL and entry["judge"] == "sonnet", f"the row does not name its models: {entry}"
            assert entry["harness"] == harness_fingerprint(REPO), "the row does not carry the harness fingerprint"
            total, models, guessed, priced = runner.estimate(
                [{"name": "a"}, {"name": "b"}], {"cases": {"a": {"cost": 2.0, "model": "claude-opus-5[1m]"}}})
            assert priced and abs(total - 4.0) < 1e-9 and guessed == 1 and models == {"claude-opus-5[1m]"}, (
                f"the estimate is wrong: {total, models, guessed, priced}")

            # A case is a sitting, not a turn (0058). A sheet, two rounds allowed:
            # the stand-in asks once and is answered, then finishes and the person
            # says done. The shell goes in as prefix rules, never as bare Bash.
            sheet = ws / "person.md"
            sheet.write_text("---\nreplies: 2\n---\nI'm Priya. If asked whether to start: go ahead.\n")
            sitting = provider.call_api(
                "Do the thing.", {"config": {"with_plugin": False}},
                {"vars": {"case": "case-rule", "max_turns": "3", "timeout_seconds": "60",
                          "allowed_tools": "Read Bash", "disallowed_tools": "", "person": str(sheet),
                          "replies": "2", "shell": "python3,make"}},
            )
            assert "error" not in sitting, f"the sitting errored: {sitting.get('error')}"
            events = [json.loads(l) for l in Path(sitting["metadata"]["transcript"]).read_text().splitlines() if l.strip()]
            said = [e.get("text") for e in events if e.get("type") == "person" and e.get("text")]
            assert said == ["Go ahead."], f"the person's reply is not in the transcript: {said}"
            assert any(e.get("type") == "person" and e.get("done") for e in events), "the person never said done"
            assert sitting["output"] == "Finished." and sitting["metadata"].get("rounds") == 1, (
                f"the sitting did not run its second round: {sitting['output']!r}, rounds {sitting['metadata'].get('rounds')}")
            assert abs(sitting["cost"] - 0.5) < 1e-9, f"the cost is not the sitting's: {sitting['cost']}"
            calls = [json.loads(l) for l in log.read_text().splitlines()]
            last_session = [c for c in calls if "--input-format" in c][-1]
            allowed_arg = last_session[last_session.index("--allowedTools") + 1]
            assert "Bash(python3:*)" in allowed_arg and "Bash(make:*)" in allowed_arg, f"the shell is not confined: {allowed_arg}"
            assert "Bash" not in allowed_arg.split(","), f"bare Bash was lent: {allowed_arg}"
            person_calls = [c for c in calls if "--json-schema" in c and '"reply"' in c[c.index("--json-schema") + 1]]
            assert len(person_calls) == 2, f"the person was asked {len(person_calls)} time(s), not twice"
            ledgered = [json.loads(l) for l in ledger.read_text().splitlines()]
            assert sum(1 for l in ledgered if l["grader"] == "person") == 2, "the person's calls were not ledgered"
            assert "PERSON: Go ahead." in asserts._digest(sitting["metadata"]["transcript"]), "the judge would not see the person"
            # A round that hits its ceiling is a finished round: the CLI exits 1 with
            # error_max_turns, and what it wrote is graded rather than thrown away.
            capped = provider.call_api(
                "Do the thing; hit the ceiling.", {"config": {"with_plugin": False}},
                {"vars": {"case": "case-rule", "max_turns": "3", "timeout_seconds": "60",
                          "allowed_tools": "Read", "disallowed_tools": "Bash", "person": str(sheet),
                          "replies": "2", "shell": ""}},
            )
            assert "error" not in capped, f"a ceiling was reported as a harness error: {capped.get('error')}"
            assert capped["metadata"].get("ceiling") is True, "the row does not say the round hit its ceiling"
            assert capped["output"] == "Finished.", f"the last message did not stand as the reply: {capped['output']!r}"
            assert "hit its turn ceiling" in asserts._digest(capped["metadata"]["transcript"]), "the judge is not told where it stopped"
            assert runner.missing_requirements([{"name": "y", "requires": ["module:json", "module:no_such_module_livespec"]}]) == [
                ("y", "module:no_such_module_livespec")], "a missing module was not refused"

            # A judge that said nothing is not a verdict, and a missing binary is a refusal.
            score, errored = runner.session_score([
                {"pass": True, "score": 1.0, "reason": "ok", "assertion": {"weight": 1}},
                {"pass": False, "score": 0.0, "reason": "judge error after 3 attempts: boom"},
                {"pass": True, "score": 1.0, "reason": "plugin-fired indicator: fired (1x, min 1)", "assertion": {"weight": 0}},
            ])
            assert score == 1.0 and errored == 1, f"an errored verdict still weighs: {score}, {errored}"
            assert runner.session_score([{"pass": False, "score": 0.0, "reason": "judge error after 3 attempts: x"}]) == (None, 1)
            assert runner.missing_requirements([{"name": "x", "requires": ["python3", "no-such-binary-livespec"]}]) == [
                ("x", "no-such-binary-livespec")], "a missing binary was not refused"

            # A run the limit stops is resumed, not repeated (0059). Two cases,
            # one run each, one worker: the second case's first session meets
            # the stubbed limit, the run stops, what ran is on disk; resumed,
            # the session runs and its judge meets the limit; resumed again,
            # the verdict is judged over the session that exists and the last
            # session runs — every session once, by the stub's own log.
            def flag(kind: str) -> None:
                path = ws / f"limit-{kind.lower()}"
                path.write_text("")
                os.environ[f"LIVESPEC_STUB_LIMIT_{kind}"] = str(path)

            def sessions_started() -> int:
                return sum(1 for l in log.read_text().splitlines() if "--input-format" in json.loads(l))

            def planned(name: str, prompt: str) -> dict:
                return {"case": name, "negative": False, "inputs": "stub",
                        "vars": {"prompt": prompt, "case": name, "scaffold": "", "allowed_tools": "",
                                 "disallowed_tools": "Bash", "max_turns": "3", "timeout_seconds": "60",
                                 "person": "", "replies": "0", "shell": ""},
                        "graders": [{"grader": str(llm_grader.relative_to(REPO)), "weight": 1}]}
            plan = {"format": 1, "model": SESSION_MODEL, "judge": "sonnet", "repeat": 1, "granted": [],
                    "scaffold": False, "cases": [planned("case-a", "Do the thing."),
                                                 planned("case-b", "Do the thing; hit the limit.")]}
            drive_dir = ws / "drive"
            drive_dir.mkdir()
            os.environ["LIVESPEC_RUN_DIR"] = str(drive_dir)
            before = sessions_started()
            flag("SESSION")
            first = runner.drive(drive_dir, plan, 1)
            assert "hit your session limit" in first["limit"], f"the limit was not read from the event: {first}"
            assert first["skipped"] == 1, f"the run went on starting sessions after the limit: {first}"
            assert sessions_started() - before == 3, "sessions were started past the one that met the limit"
            sessions_owed, verdicts_owed = runner.owed(drive_dir, plan)
            assert sessions_owed == [("case-b", "with", 1), ("case-b", "without", 1)] and not verdicts_owed, (
                f"the run does not know what it owes: {sessions_owed}, {verdicts_owed}")
            a_with = runner.job_dir(drive_dir, "case-a", "with", 1)
            assert (a_with / "session.json").exists() and (a_with / "verdicts.json").exists(), (
                "a finished session was not on disk the moment it finished")
            b_with = runner.job_dir(drive_dir, "case-b", "with", 1)
            assert json.loads((b_with / "session.json").read_text()).get("limit") is True, "the limited session is not marked"
            rows = json.loads(runner.assemble(drive_dir, plan).read_text())["results"]["results"]
            assert [r["vars"]["case"] for r in rows] == ["case-a", "case-a"], f"an unfinished session became a row: {rows}"
            flag("JUDGE")
            second = runner.drive(drive_dir, plan, 1)
            assert "hit your session limit" in second["limit"] and second["skipped"] == 1, (
                f"the judge meeting the limit did not stop the run: {second}")
            sessions_owed, verdicts_owed = runner.owed(drive_dir, plan)
            assert sessions_owed == [("case-b", "without", 1)] and verdicts_owed == [("case-b", "with", 1)], (
                f"after the judge's limit the run owes the wrong things: {sessions_owed}, {verdicts_owed}")
            assert (b_with / "previous").is_dir(), "the limited attempt was not kept aside"
            verdicts = json.loads((b_with / "verdicts.json").read_text())
            assert verdicts[0].get("limit") is True and verdicts[0].get("errored") is True, f"the judge's limit is not marked: {verdicts}"
            started = sessions_started()
            third = runner.drive(drive_dir, plan, 1)
            assert not third["limit"] and third["skipped"] == 0, f"the resume did not finish the run: {third}"
            assert runner.owed(drive_dir, plan) == ([], []), "something is still owed after the resume"
            assert sessions_started() - started == 1, "the resume ran the judged session again instead of only its verdict"
            stats, measured, sessions = runner.collect(runner.assemble(drive_dir, plan))
            assert sessions == 4 and set(measured) == {"case-a", "case-b"}, f"the whole run did not measure both cases: {stats}"
            assert all(v.get("pass") for v in json.loads((b_with / "verdicts.json").read_text())), "the re-judged verdict is not the judge's"
        finally:
            sys.path.remove(str(runner_dir))
            os.environ.clear()
            os.environ.update(original)


# (name, the check whose line must move, how to break the fixture, the state it must read)
#
# One fault per check the tool answers from a file. A check no fault flips is
# red here — doctor_control() below holds this list to the tool's own registry
# — because a check that has never been made to fail is not known to be a
# check. See specs/changes/0041, every-mechanical-check-is-proven-to-fire.
DOCTOR_FAULTS = [
    ("a ledger in the shape it had before ids", "check:ledger-shape",
     lambda r: edit(r, "specs/setup/README.md", "| id | gate | state | evidence | reconciled |\n|---|---|---|---|---|", "| Gate | State | Wired by, or why not |\n|---|---|---|"), "open"),
    ("a ledger with no reconciled column", "check:ledger-shape",
     lambda r: edit(r, "specs/setup/README.md", "| id | gate | state | evidence | reconciled |", "| id | gate | state | evidence |"), "open"),
    ("a stamp line that is not its oldest row", "check:stamp-derived",
     lambda r: edit(r, "specs/setup/README.md", "livespec 0.0.0 on", "livespec 9.9.9 on"), "open"),
    ("a ledger with no stamp line", "check:stamp-present",
     lambda r: edit(r, "specs/setup/README.md", "**Reconciled against livespec 0.0.0 on 2026-01-01.**", ""), "open"),
    ("a stamp behind the plugin installed", "check:stamp-range",
     lambda r: (edit(r, ".claude-plugin/plugin.json", '"version": "0.0.0"', '"version": "0.0.1"'),
                edit(r, "CHANGELOG.md", "## 0.0.0 — 2026-01-01", "## 0.0.1 — 2026-01-02\n\nA later release.\n\n## 0.0.0 — 2026-01-01")), "open"),
    ("a stamp ahead of the plugin installed", "check:stamp-ahead",
     lambda r: edit(r, "specs/setup/README.md", "livespec 0.0.0 on", "livespec 9.9.9 on"), "open"),
    ("a stamp that is not at the plugin installed", "check:range-empty-said",
     lambda r: edit(r, "specs/setup/README.md", "livespec 0.0.0 on", "livespec 9.9.9 on"), "n/a"),
    ("a changelog the tool cannot read", "check:changelog-reachable",
     lambda r: edit(r, "CHANGELOG.md", "## 0.0.0 — 2026-01-01", "## 0.0.0"), "open"),
    ("a row in a state of somebody's own", "check:row-state-legal",
     lambda r: edit(r, "specs/setup/README.md", ROW_STRUCTURE, ROW_STRUCTURE.replace("| automated |", "| maybe |")), "open"),
    ("an automated row naming no command", "check:row-evidence",
     lambda r: edit(r, "specs/setup/README.md", ROW_STRUCTURE, ROW_STRUCTURE.replace("`python3 gate.py`", "the gate")), "open"),
    ("a not-applicable reason the tree contradicts", "check:na-vs-tree",
     lambda r: edit(r, "specs/setup/README.md", ROW_COVERAGE, ROW_COVERAGE.replace("no coverage here", "no personas exist")), "open"),
    ("a gate with no row", "check:row-per-gate",
     lambda r: edit(r, "specs/setup/README.md", ROW_STRUCTURE + " 0.0.0 |\n", ""), "open"),
    ("a recording past its age", "check:recorded-age",
     lambda r: edit(r, "specs/setup/README.md", ROW_CLOCK, "| `boundary:clock` | the clock | recorded | 0001 | recordings from 2020-01-01, allowed 30 days |"), "open"),
    ("a mocked row two changes old", "check:mocked-clock",
     lambda r: write(r, "specs/changes/0003-later.md", "# Spec 0003\n"), "open"),
    ("no table for the wiring that must never gate", "check:second-table",
     lambda r: edit(r, "specs/setup/README.md", WIRING_HEADING, "### Two rows that used to be a table"), "open"),
    ("the second table losing the report's row", "check:pr-report-row",
     lambda r: edit(r, "specs/setup/README.md", ROW_PR_REPORT + " 0.0.0 |\n", ""), "open"),
    ("the second table losing the measure's row", "check:rule-bound-row",
     lambda r: edit(r, "specs/setup/README.md", ROW_RULE_BOUND + " 0.0.0 |\n", ""), "open"),
    ("the second table losing the run's row", "check:run-row",
     lambda r: edit(r, "specs/setup/README.md", ROW_RUN + " 0.0.0 |\n", ""), "open"),
    ("the second table losing the walk's row", "check:walk-cost-row",
     lambda r: edit(r, "specs/setup/README.md", ROW_WALK + " 0.0.0 |\n", ""), "open"),
    ("no row saying a sketch is owed", "check:sketch-row",
     lambda r: edit(r, "specs/setup/README.md", ROW_SKETCH + "\n", ""), "open"),
    ("the sketch row and the picture row saying one thing", "check:picture-row",
     lambda r: edit(r, "specs/setup/README.md", ROW_SKETCH, "| **A sketch is owed** | a screenshot of the list, on docs/screenshots/ |"), "open"),
    ("no row saying where trees live", "check:trees-row",
     lambda r: edit(r, "specs/setup/README.md", ROW_TREES + "\n", ""), "open"),
    ("a trees command the context file does not carry", "check:trees-row",
     lambda r: write(r, "CLAUDE.md", CONTEXT_FILE.replace("python3 trees.py new <name>   # a tree for the next change\n", "")), "open"),
    ("no row saying how an issue is claimed", "check:claim-row",
     lambda r: edit(r, "specs/setup/README.md", ROW_CLAIM + "\n", ""), "open"),
    ("a record instructing by a skill this plugin no longer has", "check:skill-names",
     lambda r: write(r, "CLAUDE.md", "# The loop\n\nReport what you found with `/livespec:feedback`.\n"), "open"),
    ("an AGENTS.md beside the CLAUDE.md the gates hold", "check:one-context-file",
     lambda r: write(r, "AGENTS.md", CONTEXT_FILE), "open"),
    ("a row deferred across two changes", "check:deferred-clock",
     lambda r: (edit(r, "specs/setup/README.md", ROW_STRUCTURE, "| `gate:structure` | structure | deferred | since 0001 — later |"),
                write(r, "specs/changes/0003-later.md", "# Spec 0003\n")), "open"),
    ("a local hook given a row", "check:hook-no-row",
     lambda r: edit(r, "specs/setup/README.md", ROW_STRUCTURE, ROW_STRUCTURE + "\n| `local:hook` | the pre-push hook | automated | `.githooks/pre-push` |"), "open"),
    ("a key row the template carries, missing", "check:key-table-shape",
     lambda r: edit(r, "specs/setup/README.md", "| **Before the push** | none |\n", ""), "open"),
    ("a read-back older than the last audit", "check:read-back-age",
     lambda r: write(r, "specs/setup/audit.md", "**Audited 2026-02-01 · livespec 1.0.0 · stamp 1.0.0 · HEAD abc1234 · audit 1**\n"), "open"),
    ("a Pi pin on a branch", "check:host-pin-current",
     lambda r: write(r, ".pi/settings.json", '{"packages": ["git:github.com/sargismarkosyan/livespec@main"]}\n'), "open"),
    ("a host in use that loads no livespec", "check:host-enabled",
     lambda r: write(r, ".pi/settings.json", '{"packages": []}\n'), "open"),
    ("a change merged with no spec and no issue", "check:loop-followed",
     lambda r: as_git_history(r, [("fix the thing", {"src/app.js": "// fixed\n"})]), "open"),
    ("a change outside the record in the working tree", "check:record-only",
     as_git_repo_with_a_stray_change, "open"),
]


def finished_record(root: Path) -> Path:
    """The record the tool prints for the fixture, with every judgment line answered as a mind would."""
    result = subprocess.run(
        [sys.executable, str(DOCTOR), "specs/setup/README.md", "--plugin", str(root)],
        cwd=root, capture_output=True, text=True,
    )
    lines = []
    for line in result.stdout.splitlines():
        if line.startswith("| `check:") and "| unanswered |" in line and "← model" in line:
            cells = line.split("|")
            cells[2] = " clear "
            cells[4] = " run: gh api repos/o/r/rulesets → required: [checks], strict "
            line = "|".join(cells)
        lines.append(line)
    path = root / "finished.md"
    path.write_text("\n".join(lines) + "\n")
    return path


def run_validate(root: Path, finished: Path) -> tuple[int, str]:
    result = subprocess.run(
        [sys.executable, str(DOCTOR), "specs/setup/README.md", "--plugin", str(root), "--validate", str(finished)],
        cwd=root, capture_output=True, text=True,
    )
    return result.returncode, result.stdout + result.stderr


def with_record_line(root: Path, old: str, new: str) -> None:
    path = root / "finished.md"
    text = path.read_text()
    if old not in text:
        raise SystemExit(f"inject: the finished record no longer contains {old!r}")
    path.write_text(text.replace(old, new, 1))


# (name, how to break the finished record, a phrase the refusal must contain)
#
# Pass two of the tool. A record that is refused is an audit that has not
# finished, and each of these is one way to hand back early. See 0041,
# one-line-per-check-or-it-does-not-end and the two rules after it.
VALIDATE_FAULTS = [
    ("a record one line short",
     lambda r: with_record_line(r, "| `check:mocked-clock` |", "| `check:mocked-clocks` |"), "missing: check:mocked-clock"),
    ("a judgment nobody made",
     lambda r: with_record_line(r, "| `check:merge-blocked` | clear |", "| `check:merge-blocked` | unanswered |"), "still unanswered: check:merge-blocked"),
    ("a state of somebody's own",
     lambda r: with_record_line(r, "| `check:merge-blocked` | clear |", "| `check:merge-blocked` | done |"), "unknown state 'done'"),
    ("an open line naming nothing that closes it",
     lambda r: blank_line(r, "check:merge-blocked", "open"), "open with nothing that closes it"),
    ("a not-read line with no reason",
     lambda r: blank_line(r, "check:merge-blocked", "not-read"), "gives no reason"),
    ("a judgment clear with no command beside it",
     lambda r: with_record_line(r, "run: gh api repos/o/r/rulesets → required: [checks], strict", "looked fine"), "no command beside it"),
    ("a fix that strayed into the wiring",
     as_git_repo_with_a_stray_change, "doctor wires nothing"),
]


def blank_line(root: Path, check_id: str, state: str) -> None:
    """One record line rewritten to a state with nothing after it."""
    path = root / "finished.md"
    out = []
    for line in path.read_text().splitlines():
        if line.startswith(f"| `{check_id}` |"):
            cells = line.split("|")
            cells[2], cells[4] = f" {state} ", "  "
            line = "|".join(cells)
        out.append(line)
    path.write_text("\n".join(out) + "\n")


def validate_control(root: Path) -> None:
    """The finished fixture record validates, is written where the bindings say, and the reply is generated."""
    finished = finished_record(root)
    code, output = run_validate(root, finished)
    assert code == 0, f"the finished fixture record was refused:\n{output}"
    record = root / "specs" / "setup" / "audit.md"
    assert record.exists(), "the record was not written where the bindings say"
    assert "| `check:read-back-or-not` | clear |" in record.read_text(), "the generated line was not answered"
    assert output.startswith("# Audit — "), "the reply is not generated from the record"
    assert "## Decided — " in output and "## Open — 0" in output, "the reply's sections are missing"
    assert "/livespec:setup" not in output, "the green fixture was sent to a sitting"


def audit_fixture(root: Path) -> dict[str, str]:
    """The state the tool gives every check, reading the fixture as both repository and plugin."""
    result = subprocess.run(
        [sys.executable, str(DOCTOR), "specs/setup/README.md", "--plugin", str(root)],
        cwd=root, capture_output=True, text=True,
    )
    states: dict[str, str] = {}
    for line in result.stdout.splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) >= 2 and cells[0].startswith("`check:"):
            states[cells[0].strip("`")] = cells[1]
    if not states:
        raise AssertionError(f"the tool printed no record (exit {result.returncode}):\n{result.stdout}{result.stderr}")
    return states


def doctor_control(root: Path) -> None:
    """The green fixture reads green, the tool runs nothing it read, and every mechanical check has a fault."""
    sys.path.insert(0, str(DOCTOR.parent))
    import doctor  # noqa: E402

    states = audit_fixture(root)
    for check_id in doctor.MECHANICAL:
        assert states.get(check_id) in ("clear", "n/a"), f"the green fixture reads {check_id}: {states.get(check_id)}"
    assert set(doctor.MECHANICAL) == {fault[1] for fault in DOCTOR_FAULTS}, (
        "a check the tool answers has no fault that flips it: "
        + ", ".join(sorted(set(doctor.MECHANICAL) ^ {fault[1] for fault in DOCTOR_FAULTS}))
    )
    mark = root / "pwned"
    edit(root, "specs/setup/README.md", "`python3 gate.py trace`", f"`touch {mark}`")
    states = audit_fixture(root)
    assert not mark.exists(), "the tool ran a command it read from the bindings"
    assert "unanswered" == states.get("check:real-not-doubled"), "the planted command was not handed to a mind"



def run(gate: Path, root: Path, extra: list[str] | None = None) -> tuple[int, str]:
    result = subprocess.run(
        [sys.executable, str(gate), str(root), *(extra or [])], capture_output=True, text=True
    )
    return result.returncode, result.stdout + result.stderr


def main() -> int:
    problems: list[str] = []
    with tempfile.TemporaryDirectory(prefix="livespec-inject-") as workspace:
        control = Path(workspace) / "control"
        build(control)
        for gate in (CHECKS, TRACE, TESTS, SUITE):
            code, output = run(gate, control)
            if code != 0:
                problems.append(f"the unbroken fixture fails {gate.name}:\n{output}")
        if problems:
            print("\n".join(problems), file=sys.stderr)
            return 1

        for index, (name, gate, mutate, expected, phrase) in enumerate(FAULTS):
            root = Path(workspace) / f"case{index:02d}"
            build(root)
            mutate(root)
            code, output = run(gate, root)
            if expected == "fails":
                ok = code != 0 and phrase in output
            else:
                ok = code == 0 and "⚠" in output and phrase in output
            print(f"    {'✔' if ok else '✘'} {name:<48} {expected}")
            if not ok:
                problems.append(f"{name}: expected it to {expected} naming {phrase!r}; exit {code}\n{output}")

        baseline = Path(workspace) / "doctor-control"
        build(baseline)
        try:
            doctor_control(baseline)
        except AssertionError as error:
            problems.append(f"the audit tool is not as it claims: {error}")
        for index, (name, check_id, mutate, expected) in enumerate(DOCTOR_FAULTS):
            root = Path(workspace) / f"doctor{index:02d}"
            build(root)
            mutate(root)
            try:
                got = audit_fixture(root).get(check_id, "missing")
            except AssertionError as error:
                got = f"no record ({error})"
            ok = got == expected
            print(f"    {'✔' if ok else '✘'} {name:<48} {check_id} → {expected}")
            if not ok:
                problems.append(f"{name}: expected {check_id} to read {expected}; it reads {got}")

        finished_root = Path(workspace) / "validate-control"
        build(finished_root)
        try:
            validate_control(finished_root)
        except AssertionError as error:
            problems.append(f"pass two is not as it claims: {error}")
        for index, (name, mutate, phrase) in enumerate(VALIDATE_FAULTS):
            root = Path(workspace) / f"validate{index:02d}"
            build(root)
            finished = finished_record(root)
            mutate(root)
            code, output = run_validate(root, finished)
            ok = code == 1 and phrase in output
            print(f"    {'✔' if ok else '✘'} {name:<48} refused")
            if not ok:
                problems.append(f"{name}: expected a refusal naming {phrase!r}; exit {code}\n{output}")

    try:
        report_control()
    except AssertionError as error:
        problems.append(f"the report can fail a build: {error}")

    try:
        release_control()
    except AssertionError as error:
        problems.append(f"the unbroken release inputs do not release: {error}")

    try:
        isolation_control()
    except (AssertionError, subprocess.CalledProcessError) as error:
        problems.append(f"a fixture is not a repository of its own: {error}")

    try:
        runner_control()
    except (AssertionError, StopIteration, OSError) as error:
        problems.append(f"a measurement does not name its model: {error}")

    try:
        # the runner prints its summaries; here they are noise around the faults
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()):
            tiers_control()
    except (AssertionError, StopIteration, OSError, RuntimeError, KeyError, ValueError) as error:
        problems.append(f"the cheap tiers are not wired as they claim: {error}")

    for name, attempt, phrase in RELEASE_FAULTS:
        try:
            attempt()
        except ReleaseInputError as refusal:
            ok = phrase in str(refusal)
            detail = str(refusal)
        else:
            ok, detail = False, "it was accepted"
        print(f"    {'✔' if ok else '✘'} {name:<48} fails")
        if not ok:
            problems.append(f"{name}: expected a refusal naming {phrase!r}; got {detail}")

    if problems:
        print(f"\n{len(problems)} gate(s) did not fire as expected:\n", file=sys.stderr)
        for problem in problems:
            print(f"  ✘ {problem}\n", file=sys.stderr)
        return 1
    total = len(FAULTS) + len(RELEASE_FAULTS) + len(DOCTOR_FAULTS) + len(VALIDATE_FAULTS)
    print(f"✔ gate fault injection: {total}/{total} faults caught")
    return 0


if __name__ == "__main__":
    sys.exit(main())
