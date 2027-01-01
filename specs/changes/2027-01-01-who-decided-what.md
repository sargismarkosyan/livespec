# Spec 2027-01-01: show who decided what

- **Status:** approved, by the maintainer, 2027-01-01 ("I agree with your recommendation")
- **Issue:** [#287 A change spec does not say which decisions were the person's and which were the agent's](https://github.com/sargismarkosyan/livespec/issues/287), a child of [#286 Keep the person in control, and let the work flow: eight changes to livespec](https://github.com/sargismarkosyan/livespec/issues/286)
- **Sketch:** not drawn: approval given in advance

## Why

For [`agent-accelerated-owner`](../personas/agent-accelerated-owner.md), in [`adopt-the-process`](../workflows/adopt-the-process.feature) at *The changes after*. They do not read the code. They stay in control by knowing what is built, why, and which decisions were made for them.

Today `refine-spec` tells the agent to decide small things itself and to "record the assumption in the spec". The template has no place for that, so an assumption sits in the prose or nowhere. The template also has ten sections, and the spec is long enough to be skimmed.

**We will know it worked when:** the person can answer "what did it decide for me?" from the brief alone, before they say yes.

## What changes

- The change spec has five sections: *Why*, *What changes*, *Decisions*, *What we are not doing*, *How it is checked*. *Data*, *Risks* and *Removals* appear only when there are any.
- *Decisions* is two lists: the person's, and the agent's with the way not taken.
- *How it is checked* names what the result is compared with, and after the build what was not checked.
- `refine-spec` hands over a brief of about ten lines. A yes to it approves the spec.

No rule is added or changed: all of this is asked of a mind, and no script here can hold it.

## Decisions

**The person's:**

- A yes to the brief approves the spec: "I agree with your recommendation".

**The agent's:**

- The separate `Decisions:` line in the header goes; standing decisions are in the person's list. One place, not two.
- Old specs keep their shape. Nothing reads the sections by name, and rewriting history helps nobody.
- The `Sketch:` line stays in the header, because the audit reads it there.
- Ceilings: `skills/` up 4 lines and `method/` up 12, for the brief and the two lists. `templates/` down 9.

## What we are not doing

- **No check that the agent's list is honest.** A script can see that it is there, not that it is complete. The fresh review in [#288 The loop stops at its own steps, not only at the person's decisions](https://github.com/sargismarkosyan/livespec/issues/288) asks that.
- **No merge of spec and pull request.** They have different readers.

## How it is checked

**Against:** the previous template, section by section: everything it asked for is asked for here or named above as gone. Read by the maintainer.

1. In another repository, ask for a small change and read the brief. Your decisions and the agent's are apart.

**Not checked:** a real sitting with the new skill, in any harness.

## Removals

- The sections *Who this is for*, *The job behind the request*, *Why now* and *The end value*, folded into *Why*. *What this removes* and *Acceptance checks*, renamed.
- The rule that the hand-back is a link and never a summary. The brief replaces it.
