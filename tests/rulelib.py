"""`rule()` and `workflow()` — how a test here names what it exists for.

    from rulelib import rule

    @rule("the-tool-runs-nothing-it-read")
    def test_a_planted_command_leaves_no_mark(self): ...

This is the repository's own binding for what method/testing.md calls the
`rule()` helper: it looks the id up in specs/features/ and refuses at import
time if the id does not exist or is still tagged `@planned`, listing the ids
that do. trace.py reads the same calls as claims, so a live rule no test claims
fails the traceability gate, and a `@planned` rule a test claims fails it too.

`@workflow("<id>")` says the same of a workflow in specs/workflows/ the test
walks from end to end.

Standard library only. Decorate the test method, or the whole TestCase where
every test in it answers to one rule.
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FEATURES = ROOT / "specs" / "features"
WORKFLOWS = ROOT / "specs" / "workflows"
TAG = r"@{kind}:([a-z0-9]+(?:-[a-z0-9]+)*)"


def declared(kind: str, folder: Path) -> dict[str, bool]:
    """Every id of that kind declared under the folder, and whether it is still @planned."""
    found: dict[str, bool] = {}
    for path in sorted(folder.rglob("*.feature")):
        for line in path.read_text(encoding="utf-8").splitlines():
            match = re.search(TAG.format(kind=kind), line)
            if match:
                found[match.group(1)] = "@planned" in line
    return found


def claim(kind: str, folder: Path, value: str):
    known = declared(kind, folder)
    if value not in known:
        raise LookupError(
            f"no @{kind}:{value} under {folder.relative_to(ROOT)}/. Ids are permanent; this is usually a typo. "
            f"Ids that exist: {', '.join(sorted(known))}"
        )
    if known[value]:
        raise LookupError(
            f"@{kind}:{value} is still @planned. The tag comes off in the change that makes the {kind} true, "
            "which is the change that writes this test."
        )

    def bind(target):
        setattr(target, f"__{kind}__", value)
        return target

    return bind


def rule(rule_id: str):
    return claim("rule", FEATURES, rule_id)


def workflow(workflow_id: str):
    return claim("workflow", WORKFLOWS, workflow_id)
