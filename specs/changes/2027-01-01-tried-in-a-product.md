# Spec 2027-01-01: tried in a product

- **Status:** approved, by the maintainer, 2027-01-01 ("run some tests on that repo check how it behaves and adjust you implementation continue in loops")
- **Issue:** [#299 Tried in a product: an upgrade asks once, and the repository's own copy of the loop follows](https://github.com/sargismarkosyan/livespec/issues/299), a child of [#286 Keep the person in control, and let the work flow: eight changes to livespec](https://github.com/sargismarkosyan/livespec/issues/286)
- **Sketch:** not drawn: approval given in advance

## Why

For [`agent-accelerated-owner`](../personas/agent-accelerated-owner.md), in [`adopt-the-process`](../workflows/adopt-the-process.feature).

The eight changes before this one were tried in a copy of a real product. A new skill text changed little there: the product's own `AGENTS.md` restates the loop, and an agent follows the file it reads first. So a clear bug still got a spec and waited for approval. The upgrade asked its questions one by one, and full verification ran up to five times for one change.

**We will know it worked when:** an upgrade takes one yes, and the next clear bug in that repository is fixed without one.

## What changes

- **An upgrade is one brief and one yes**, then a green pull request. The brief waits for no slow check.
- **It corrects the repository's own copy of the loop first**, sentence by sentence. Where a skill of theirs waits for its own yes, it asks whether that stays.
- **The whole verification runs once, last**, after the reader. Before that, only the tests the change touches and the checks that take seconds.
- **A workflow's new wording opens the brief**, under the same yes. Only a change to who the product is for, or what it refuses, is still asked alone.
- **Briefs and hand-backs are at most ten lines.** The context file's steps say to read their skill first.
- **Beside a gate of their own:** `gate.py --promised` runs the new-code check alone. `--prove --with` lists the faults to compare where that gate refuses the sample. `--page` shows a rule under every workflow it serves, and leaves templates out.

| Rule id | Feature file | New or changed |
|---|---|---|
| `new-code-keeps-a-rule` | `features/wiring/what-is-promised.feature` | changed: one Example, beside a gate of their own |
| `a-gate-is-held-to-the-same-faults` | `features/wiring/the-shipped-gate.feature` | changed: what the proof says when it cannot judge |

## Decisions

**The person's:**

- Try it in a product and adjust until it is smooth: "continue in loops untill you got smooth experience", 2027-01-01.

**The agent's:**

- A workflow's wording that follows from the request no longer gets its own yes. In the trial it made three stops out of one small request. The cost: a person who skims the brief can miss it, so it stands first there.
- A skill the product wrote is not changed by an upgrade, only asked about. It may wait on purpose.
- The whole verification still runs before every push. Only the runs in between are gone. The cost: a break far from the change shows later.
- A changed file the coverage does not measure is still only named, not failed. In the product tried, 67 scripts are in that state, and failing them would block every edit to them.
- Ceilings: `tools/` up 21 lines, which is the gate beside another one; `method/` up 16, `skills/` up 7, `specs/features/` up 5.

## What we are not doing

- **No shorter audit.** An upgrade still asks every question of the record, which takes minutes.

## How it is checked

**Against:** the same product and model before the change, on the same bug.

| | Before | After |
|---|---|---|
| A clear bug | A full spec, a sketch, and a wait for approval after 10 minutes | No question. The failing test and the fix in 3 minutes |
| An upgrade | Five questions, stopped after 28 minutes | One brief, one yes, then a finished merge request. 47 minutes from 3.23, 27 minutes for a small step |
| A loose request with no issue | Three stops for a yes | Two: the brief, and the product's own rule about filing issues |
| Full verification for one change | Up to five runs | One or two: a second where the push was refused, or the first found something |

1. In a repository set up by an older version, run `/setup`. It sends one message with its questions, and after a yes it ends in a green pull request.
2. Ask there for a bug a live rule covers. No spec is written and nothing is asked.
3. Ask for something in one loose sentence. In the trial a new list in a view came back as one brief, and after a yes as a finished merge request in 44 minutes, half of them full verification.

**Not checked:** a pipeline and a real push, which the rehearsal only recorded. Any harness but Pi and any model but Opus 5.5. A product where nobody has set LiveSpec up before.

## Risks

- Ten lines may hide a decision. The rest is in the spec, and the brief says how many more it holds.

## Removals

- "Show the change and wait for a yes" for each item of an upgrade.
- The separate yes for every edit to a workflow.
