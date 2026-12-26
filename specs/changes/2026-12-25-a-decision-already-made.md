# Spec 2026-12-25: a decision already made

- **Status:** approved, by the maintainer, 2026-12-26 ("approved")
- **Issue:** [#280](https://github.com/sargismarkosyan/livespec/issues/280)
- **Sketch:** drawn — `~/.agents/diagrams/direction-for-ai-built-products.html`, outside the repository

## Who this is for

**[`agent-accelerated-owner`](../personas/agent-accelerated-owner.md), in [`adopt-the-process`](../workflows/adopt-the-process.feature)**, at *The changes after*: each time they hand over a request and `refine-spec` comes back with questions. What they want is already in their persona file: *"to stop supplying what the repository already says"*.

## The job behind the request

Say once how the product should be built and where it is going, and have every later change follow it. No asking again, and no session quietly choosing something else because it looked better that day.

## Why now

- **Decisions do not reach the next change.** The maintainer reports many ad hoc decisions and few about where the product is going. In one consuming repository a decision made for one feature was undone by a later change 29 days on. Nobody chose to undo it: it had been written as a rule about that feature, so nothing told the later change it applied.
- **The method names a home for them that no skill opens.** [`claude-md.md`](../../method/claude-md.md#what-must-stay-out) sends the reasoning behind a decision to `specs/setup/constraints.md`. There is no template for that file, and [`refine-spec`](../../skills/refine-spec/SKILL.md)'s reading list leaves it out.
- **So the person is the only record.** `refine-spec` §4 asks where a different answer gives a different spec, and decides the rest itself. Neither path looks at what was already decided. The first costs the person a question they have answered before; the second lets the session's taste stand in for theirs.

## The end value

They answer a question about how the product is built once. After that the spec follows the answer and says so in a line they can object to.

**How we would know it worked:** a request that a written decision covers comes back as a spec with no question about it, and the decision is named in the reply. A request that contradicts one stops, where today it would be specced.

## What changes

A **standing decision** is something the person has decided that binds every later change. It lives in the consuming repository's `specs/setup/constraints.md`. A decision about where the product is going is one more entry in the same list. For each choice a request opens, `refine-spec` does one of three things:

| The decisions | `refine-spec` |
|---|---|
| settle the choice | follows them, **tells** the person which one and what it chose, does not ask |
| would have to be bent | takes a version that keeps them if one serves the request; otherwise **stops** and asks |
| do not cover it | **asks**, as today, and keeps the answer if it would settle later changes too |

1. **[`refine-spec`](../../skills/refine-spec/SKILL.md)**
   - The reading list gains `specs/setup/constraints.md`, where the repository has one.
   - §2 gains the stop, beside the product boundary it already has.
   - §4 checks the decisions before asking anything. A decision settles a choice only where a line of it can be quoted that does; where it has to be argued from, it does not cover the choice and the person is asked.
   - §4 also applies to what the session would have decided by itself: a decision comes before its own preference.
   - §6 writes an answer that outlives the change into the constraints, in the spec's commit.
   - The hand-back lists the decisions followed, one line each, and shows any new one in full.
   - The description does not change, so no should-not-fire case is owed.
2. **[`process.md`](../../method/process.md)**, under *One change, decided before it is built*, gains the rule: a decision already made is followed and said, never asked again and never bent quietly.
3. **`templates/constraints.md`**, new and short. One entry is a heading that states the decision, then *Why*, *Held by* (the test or check that enforces it, or *written only*) and *Reopen if*. A decision about where the product is going has the same shape; *Reopen if* is what keeps it from being a wish.
4. **[`templates/change.md`](../../templates/change.md)** gains a header line, **Decisions:** which were followed, added or changed, or *none apply*. Whoever builds the change reads the spec, so this is how the guidance reaches the code.
5. **[`specs/spec.md`](../spec.md)** vocabulary gains *standing decision*. Written in this spec's commit.
6. **Eval cases**, one per rule: a request a decision settles, with a second choice it only sits near; a request that contradicts one; an answer that says how it should always be done.
7. **Ceilings** in the bindings are raised by what this adds to `skills/`, `method/` and `templates/`, with the reason beside each. `specs/features/` is raised in this spec's commit.

**Rules added or changed**:

| Rule id | Feature file | New or changed |
|---|---|---|
| `a-standing-decision-answers-the-question` | [`refining/a-decision-already-made.feature`](../features/refining/a-decision-already-made.feature) | new |
| `a-standing-decision-is-bent-only-on-purpose` | the same | new |
| `an-answer-that-outlives-the-change-is-kept` | the same | new |

## What this removes

Nothing. No rule promised that a question would be asked, and §4's test (a different answer gives a different spec) still decides what is worth asking once the decisions have been read.

## What we are not doing

- **Skipping the approval.** The decisions replace questions, not the yes. A spec that needed no question still waits to be approved: that is where a decision read wrongly gets caught.
- **A separate place for direction**, as bets in `spec.md` or a `specs/direction.md`. Considered in #280. Dropped: two lists would each need reading, and the person would have to know which one a thought belongs in.
- **Future rules in Gherkin**, kept `@planned` for years or under a new tag. `@planned` means *build this next*, and a rule no test will claim looks enforced when it is not.
- **A line in every spec saying what it forecloses.** The session would be grading itself. A decision that is bent stops the change instead.
- **A check in CI that a change follows the decisions.** That needs a model in the pipeline, which the reporter ruled out. Where a decision can be held by a script, its *Held by* names that test, in that repository.
- **`setup` interviewing for decisions, or an audit check for the file.** The list grows from answers already being given. A repository without the file is asked what it is asked today.
- **Reading old specs for decisions.** A session would be guessing which past choices were meant to bind.

## Data

None. A consuming repository that already has a `specs/setup/constraints.md` keeps it as it is; the template is the shape for new entries.

## Risks

- **A decision stretched to cover what it does not.** This is the worst case: the session does what it likes and cites the person for it. The quoted line is the guard, and the second Example of the first rule holds it.
- **Told, and not noticed.** A line is easier to miss than a question. The lines sit in the hand-back, right above the approval.
- **A list too long to read.** Every spec pays for it. *Reopen if* gives an entry a way out, and only the person's own answers get in.
- **A wrong decision followed faithfully.** The person changes it in one place, which is cheaper than finding it in several specs.

## Acceptance checks

1. In a repository with one decision written down, ask for something it settles. The spec follows it, the reply quotes it, and no question is asked about it.
2. Ask for something that contradicts it. The session stops and writes no spec.
3. Ask for something it does not cover, and answer *"always do it this way"*. The hand-back shows the new entry in full, and the same choice in the next request is not asked about.
