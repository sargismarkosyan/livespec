# Spec 2027-01-01: let the work flow

- **Status:** approved, by the maintainer, 2027-01-01 ("I agree with your recommendation")
- **Issue:** [#288 The loop stops at its own steps, not only at the person's decisions](https://github.com/sargismarkosyan/livespec/issues/288), a child of [#286 Keep the person in control, and let the work flow: eight changes to livespec](https://github.com/sargismarkosyan/livespec/issues/286)
- **Sketch:** not drawn: approval given in advance

## Why

For [`agent-accelerated-owner`](../personas/agent-accelerated-owner.md), in [`adopt-the-process`](../workflows/adopt-the-process.feature) at *The changes after*. They want to decide, and to wait for nothing else.

Today the loop stops at its own steps too. A bug that a live rule already describes needs a new spec and a second yes. A child of a bigger request ends the session, so somebody has to start the next one. And nobody but the author reads the change before the person does, so the person is the first to find what a second reader would have found.

**We will know it worked when:** each stop in a session is a question only the person can answer.

## What changes

- **A clear bug needs no new spec.** A live rule says what is right, so the path is an issue, a failing test that names the rule, the fix and a pull request.
- **A session goes on to the next child's brief** after one is handed back. Still one child at a time, each with its own yes.
- **A reader who did not write the change reads it** before the hand-back: a fresh session or subagent with the spec and the change, and not the conversation.

No rule is added: this is asked of a mind. `check:loop-followed` already accepts a change that names an issue and has no spec.

## Decisions

**The person's:**

- Work may continue to the next piece without ending the session, one piece at a time: "I agree with your recommendation".

**The agent's:**

- The reader is not a gate, not even where a harness could make it one. A gate that a model answers fails for reasons nobody can repeat.
- A fix that must choose between two things somebody could notice is not a clear bug, even under a live rule. The person makes that choice.
- Both `check:loop-per-claude-md` and `check:pr-body-rules` are revised, so an upgrade asks every repository to add these lines. Without that, only new repositories would get them.
- Ceilings: `method/` up 42 lines, `skills/` up 10, the context file up 3, for the two new sections and the paths to them.

## What we are not doing

- **No limit on how many children may wait for review.** They are stacked and say so; the person sees the list.
- **No named review tool.** Each harness has its own, and the method names none.

## How it is checked

**Against:** the loop of the previous version, step by step: every stop that is gone is named above.

1. In another repository, report a bug that a live rule covers. The session files it, shows the failing test and opens a pull request without asking for a spec.

**Not checked:** both paths in a real repository, in any harness.
