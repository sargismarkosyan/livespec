# Spec 2026-12-27: a label with a space in it

- **Status:** approved, by the maintainer, 2026-12-27 ("approved")
- **Issue:** [#284 doctor: check:claim-row can't read a claim label that contains a space (GitLab 'in progress')](https://github.com/sargismarkosyan/livespec/issues/284)
- **Sketch:** not drawn: one condition in one function changes, and the prose says all of it

## Who this is for

**[`agent-accelerated-owner`](../personas/agent-accelerated-owner.md), in [`adopt-the-process`](../workflows/adopt-the-process.feature)**, at *The changes after*: the *Bring it up to date* sitting and the report that follows it, in a repository whose tracker already had a label meaning *in progress*.

## The job behind the request

When a repository already has a label meaning *in progress*, use that label as the claim marker. Then let the upgrade finish, without renaming a label the team already uses.

## Why now

[`setup`](../../skills/setup/SKILL.md) §5 says a label that already means *in progress* is the marker, and no second one is made. On [helios/pi-plugins](https://gitlab.workfront.tech/helios/pi-plugins) that label is GitLab's `in progress`, with a space. The *Claiming an issue* row names it in a code span, and `doctor.py` still reports `check:claim-row` *open*: "names no marker in a code span". `check:claims-in-flight` then reads *n/a*. After two sittings, `--finalize` still leaves `check:claim-row` pending, so the 1.16.3 → 3.23.0 transaction cannot close.

The cause is `claim_marker()` in [`tools/doctor.py`](../../tools/doctor.py). It skips any span that contains a space, to skip commands. `COMMAND_VERB` already skips commands, so the space test only throws labels away. GitHub's own default labels include `good first issue` and `help wanted`.

The workaround is to rename the label. That writes to somebody's tracker and changes every `--label` command, only to suit a bug in the tool. The skill rules it out.

## The end value

A claim row naming a label the tracker really has reads *clear*, spaces included, and the claims check gets that label to read back.

**How we would know it worked:** on helios/pi-plugins, the report after this release reads `check:claim-row` *clear* with `` `in progress` ``, `check:claims-in-flight` hands over `glab issue list … --label "in progress"`, and `--finalize` closes the transaction.

## What changes

- `claim_marker()` takes the first code span that is not a command. A span is a command when `COMMAND_VERB` matches it, it starts with `-` (a flag such as `--remove-label`), or it holds a `<` placeholder. A space no longer rules a span out.
- `check:claim-row` and `check:claims-in-flight` keep the same states and the same wording. Only which span they pick changes.

**Rules added or changed:**

| Rule id | Feature file | New or changed |
|---|---|---|
| `the-claim-row-is-there` | `features/wiring/claims-in-flight.feature` | changed: its *the row is there* Example names a label with a space; the rule's text stands |

## What this removes

- The `" " not in span` condition in `claim_marker()`. Nothing else: the function, its two callers and the existing tests all stay.

## What we are not doing

- **No quoted-string form** (`"in progress"`) and no new row syntax. The rule already says the marker is named in a code span, and that stays.
- **No change to the setup skill or the bindings template.** Both already say an existing label is kept. Only the tool disagreed.
- **No new id, and no `revised:` for `check:claim-row`.** What the check asks of a repository has not changed. A row the tool used to misread just reads right now, so adopters have nothing to re-answer.

## Data

None. The bindings files are read and not written.

## Risks

- A row whose first non-command span is not the label would now be read as the marker, for example a path written before the label. A space-free path was already read that way, so this widens an existing risk; it does not create a new one. The claims check prints the marker it read, so the reading person sees it.

## Acceptance checks

1. `python3 tools/doctor.py specs/setup/README.md` in helios/pi-plugins, with this branch's `doctor.py`: `check:claim-row` reads *clear* with `` `in progress` ``.
2. On this repository's own bindings, `in-progress` still reads *clear*.
