# Spec 2026-12-26: where decisions come from

- **Status:** approved, by the maintainer, 2026-12-26 ("appprove")
- **Issue:** none, direct request
- **Sketch:** drawn — `~/.agents/diagrams/direction-for-ai-built-products.html`, outside the repository
- **Decisions:** none apply

## Who this is for

**[`agent-accelerated-owner`](../personas/agent-accelerated-owner.md), in [`adopt-the-process`](../workflows/adopt-the-process.feature)**: at setup, at the next upgrade of a repository already set up, and on any day they decide something that should hold from then on.

## The job behind the request

Have the decisions there from the first change, not after the fifth time a question is asked. And be able to add one whenever it comes to mind.

## Why now

[`2026-12-25-a-decision-already-made`](2026-12-25-a-decision-already-made.md) has `refine-spec` follow the standing decisions. It lets the list start empty and grow only from answers to its own questions. Two things are missing:

- **A repository starts with nothing to follow.** Its decisions are often already written, in decision records or the context file, and nobody carries them over. Repositories set up earlier are never told the file exists.
- **A decision with no change attached has no way in.** *"From now on, always do it this way"* asks for nothing to be built, so there is no spec for it to travel in.

That spec left the setup question out on purpose, so the list would grow from answers already being given. The maintainer has asked for it.

## The end value

The first spec written in a repository already follows what its owner decided, and adding a decision later takes one sentence and a yes.

**How we would know it worked:** a repository leaves setup with its confirmed decisions written down, or with a dated *none yet*. A decision given in passing is in the file the same day.

## What changes

A decision can now reach the list in three ways:

| When | How |
|---|---|
| **At setup, or the next upgrade** | asked once, with what the repository's documents already say as candidates (new) |
| **While a spec is written** | an answer that outlives the change is kept (`2026-12-25`) |
| **Any other day** | the person says it; the entry is shown, and lands on a yes (new) |

1. **[`setup`](../../skills/setup/SKILL.md)**
   - §1 notes decisions already written down: decision records, the context file, a contributing guide. Never a pattern in the code, which shows what was done and not that anybody chose it.
   - §2 asks a seventh thing: which of those still hold, and what else is decided, both how it is built and where it is going.
   - §5 writes the confirmed ones to `specs/setup/constraints.md` from [`templates/constraints.md`](../../templates/constraints.md), and the row. With none, no file is written.
   - §6's *Ceilings* row counts the constraints among what only grows.
2. **[`templates/bindings.md`](../../templates/bindings.md)** gains a row, **Standing decisions**: the file, or *none yet* with the date it was asked. `check:key-table-shape` already reports a missing row, so every repository set up earlier is asked at its next upgrade. The audit tool does not change.
3. **[`process.md`](../../method/process.md)**: a decision given on its own takes the light path, an issue and no change spec, because nothing a person can notice moves. A new decision on a subject that already has an entry rewords that entry.
4. **[`refine-spec`](../../skills/refine-spec/SKILL.md)** says the same where it writes a new decision: reword before adding, and a request that is only a decision ends there.
5. **This repository's bindings** gain the row: *none yet*. Its own standing rules are the promises in [`spec.md`](../spec.md) and the rules in `CLAUDE.md`.
6. **Proof.** A test for the row, and two eval cases: a setup where two decisions are on file and one no longer holds; and a decision given in passing about a subject that already has an entry.
7. **Ceilings** in the bindings are raised by what this adds to `skills/`, `method/` and `templates/`, with the reason beside each. `specs/features/` is raised in this spec's commit.

**Rules added or changed**:

| Rule id | Feature file | New or changed |
|---|---|---|
| `setup-asks-what-is-already-decided` | [`setup/standing-decisions.feature`](../features/setup/standing-decisions.feature) | new |
| `the-bindings-name-the-standing-decisions` | the same | new |
| `a-decision-can-arrive-on-its-own` | the same | new |

## What this removes

Nothing in the tree. It reverses one line of `2026-12-25`'s *What we are not doing*, which kept setup from asking; that spec stays as the record of what it shipped.

## What we are not doing

- **A fourth interview at setup.** It is one more question in the round setup already asks. An hour spent inventing decisions would fill the list with guesses.
- **Finding decisions in the code.** A repeated pattern may be a habit or a mistake, and writing it down would make every later change follow it.
- **A new audit check that rereads each entry.** Worth another look once lists are long. Until then an outdated entry comes up when a change runs into it, and its *Reopen if* says what to look for.
- **Folding this into the change before it.** That one is approved, built and green, and is worth having without this.

## Data

None. A constraints file somebody already wrote is named in the row and left as it is.

## Ids

revised: `check:key-table-shape`: the template's key table gains *Standing decisions*, so a repository set up before it is asked for the row on upgrade.

## Risks

- **A longer setup.** One more question in a sitting that is already long. *Nothing yet* is a complete answer.
- **An old document taken as a live decision.** Each candidate names its file and waits for a yes; one that no longer holds is left out.
- **The list grows past what anybody reads.** Rewording comes before adding, and the ceiling makes growth a line in a diff.

## Acceptance checks

1. Set livespec up in a repository with two decision records, one out of date. Both are offered, and only the one confirmed is in the constraints.
2. Run the report in a repository set up before this. It says the *Standing decisions* row is missing.
3. Say *"from now on, nothing here asks for confirmation"* with no change in mind. The entry is shown, and is written only after a yes.
