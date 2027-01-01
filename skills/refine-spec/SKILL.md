---
name: refine-spec
description: Refine a request into an approved-ready spec before any code is written. Use when someone says to build, change, add to, fix or improve the app they are building — "just add a button", picking up a tracked issue, or acting on feedback. An instruction lands here; reporting or wishing is todo. Interrogates the request against the persona and workflows, works out the real job and end value, then writes the Gherkin rules and the numbered change spec. Never implements.
---

# Refine the request into a spec

A request is not a spec. Someone hands you a **solution** — "add a clear-all
button" — and buried under it is a **job** — "the list gets cluttered and
clearing it one at a time is tedious enough that I stop bothering." The solution
they proposed is one answer to that job, and often not the best one.

Your work here is to find the job, check it against who the product is for, and
write the spec. **Not to build anything.** No `src/` edits in this skill, ever.

## Before anything else, read

- `specs/setup/README.md` — **this repository's bindings.** The commands that
  gate a commit, the thresholds, where each layer lives, and anything else the
  method leaves to the repo. The method is portable; the commands are not. Never
  assume one.
- `specs/personas/` — who the product is for, and who it is explicitly not for
- `specs/workflows/README.md` — the bounded attempts those people make, and the
  map saying which of them carry the value
- `specs/journeys/` — the arc across months, and the seams between workflows
  where neither one is at fault
- `specs/spec.md` — product boundaries, the storage contract, and the vocabulary
- `specs/setup/constraints.md`, where there is one — the **standing decisions**:
  what the person already decided about how this is built and where it is going
- `specs/features/` — what is already specced, so you do not contradict or
  duplicate a live Rule
- the issue, if there is one — in **that repository's** tracker, which
  `specs/setup/README.md` names. "Pick up issue 7" can mean two issues that both
  exist, one of them in this plugin's own tracker; resolve which before reading it

**Is this repository behind?** `python3 <plugin root>/tools/behind.py`, the plugin
root being two directories up from this file, prints one line or nothing. Pass
the line on once, in your first reply, and go on with the work. It never stops it.

Do not skip this because the request seems obvious. The obvious-seeming ones are
where a spec quietly gets written for the wrong person.

**If the work came from an issue, claim it before writing anything.** The
marker and its commands are the bindings' *Claiming an issue* row; the rule
is [`repository.md`](../../method/repository.md#several-changes-at-once)'s.
Where the bindings carry no such row, the comment alone is the claim, and the
hand-back names the row as missing.

- **Read the claim first** — the marker, its comment, an open pull request
  that closes the issue. A tracker that does not answer is said, and the
  person decides: an unread claim is not an absent one.
- **Claimed:** report where the work is — branch, tree, harness, session id —
  and how old the claim is, then stop until the person answers. A claim with
  nothing behind it is reported the same way; nothing releases one by age.
  Told to take it over, the new comment names the claim it replaces.
- **Free:** put the marker on, then one comment — the branch you will work
  on, the tree, the harness, your session id as your harness gives it (or
  *not exposed*, never one made up), and the date. A marker the tracker
  refuses is said in the hand-back and the comment written anyway; the label
  is never created here.
- **Asked for the next issue**, choose among the unclaimed and say which you
  skipped.
- **Asked for a parent with open children**, take its first open leaf
  instead, and say so. A child after a validation reads the finding on the
  parent first, and is re-cut where the finding says to.
- **Turned down, or stopped,** take the marker off, with a comment saying
  why. A pull request that closes the issue ends the claim on its own.

**If it is a clear bug, stop here.** Where a live rule already says what is
right, no spec is owed: the issue, a test that names the rule and fails, the fix,
the pull request, per
[`process.md`](../../method/process.md#a-clear-bug-needs-no-new-spec). Say in a
line which rule, quoted, and leave this skill for that work. Where no rule covers
it, or the fix has to choose between two things somebody could notice, it is a
request like any other: go on.

## 1. Find the job

Separate what was asked from what is wanted.

- **The literal ask.** Their words, kept intact.
- **The job behind it.** What they were trying to accomplish, stated with no
  reference to any solution. If you cannot write this without naming a UI
  element, you have not found it yet.
- **The trigger.** What happened right before they wanted this. Jobs have
  moments; a job with no moment is usually a preference.
- **What they do today instead.** The workaround is the strongest evidence you
  have about how much this actually costs them.

Then ask whether the proposed solution is the best answer to that job. Say so if
it is not — with the alternative, not just the objection. A cheaper change that
serves the job better is the most valuable thing this skill produces.

## 2. Place it on the map

- **Which persona?** If it only pays off for someone the persona files rule out
  — and a persona file worth having rules somebody out in as many words — it is
  not for the person this is built for. That does
  not kill it — but the spec must argue for the new persona explicitly instead of
  smuggling them in.
- **Which workflow, and where in it?** Name the step. A change that touches no
  workflow in `specs/workflows/` is either serving something undocumented (add or
  edit a workflow as part of the change) or serving nobody.

  **Or it holds everywhere rather than in one attempt.** The always-promises —
  the handful of things that must be true in every workflow at once — are prose
  in `specs/spec.md` under *What it must always be*. A feature asserting one
  still names the workflow it sits in — there is no second kind of tag.

  **Or it honestly serves neither**, which a technical change often does. That is
  a documented case, not an escape hatch — see
  [`process.md`](../../method/process.md#a-technical-change-that-serves-no-workflow-is-correct-not-a-gap),
  *"A technical change that serves no workflow is correct, not a gap"*. Say so out loud in *Why*; do not file it under
  a workflow to fill the box.

  Whatever it is, the traceability gate will check it: every feature must name a
  live workflow, every workflow must be claimed by a feature and walked by a
  test, every persona must be named by a workflow or tagged `@retired`. The
  command that runs it is in `specs/setup/README.md`.
- **Did that just change `specs/workflows/` or `specs/personas/`?** Then stop treating it
  as part of this spec. Those two say what the product *is* and who it is *for*;
  a button is downstream of them, and the edit you just made is the larger of the
  two changes on the table however small the diff looks. It gets confirmed on its
  own, before the spec is — see the hand-back.

  **If it is bigger than a line, it is not this skill's work at all.** Re-cutting
  the workflows, adding, amending or retiring a persona, a journey that no
  longer matches what is under it: each is [`refine`](../refine/SKILL.md)'s. Each is its own change and its own
  version — hand it over, and come back to this spec once it has landed.
- **Does it make the attempt that carries the value shorter or longer?** Adding
  a step to the workflow somebody makes daily, to serve a once-a-year need, is
  the single most common bad trade here.
- **Does it collide with a product boundary?** The things this product has
  decided not to be are listed in `specs/spec.md`. If it collides with one, say
  so plainly and stop for a decision — a boundary is moved on purpose or not at
  all.
- **Does it go against a standing decision?** Look first for a version that
  keeps the decision and still does the job: spec that, and name the simpler one
  under *What we are not doing*. Where no version keeps it, quote the decision,
  say what bending it would cost, and stop until the person keeps it, changes it
  or drops it. The changed entry goes in with the spec.
- **Does the request cross a boundary the bindings name?** The store, the
  network, the clock, a service — the `boundary:<name>` rows the boundaries
  table carries. If a rule cannot be true without one of them, it is one of the
  rules an agent handed the happy path will satisfy and call done — so the rule
  that survives names the row with `@crosses:<id>` and carries an Example of
  that boundary misbehaving, and §4's round asks what the person must still see
  when it is down, slow or refusing. A request that needs nothing outside the
  app's own code crosses nothing and is asked none of this. The build warns a
  crossing rule written with only the happy path.

## 3. Work out the end value

State what is true for them afterwards that is not true now, from their side of
the screen. Then the harder half: **how would we know it worked?** Something
observable — a workflow that got shorter, a mistake that stopped happening, a
reason to distrust the app that went away.

If you cannot name that, the change is decoration. Say so before writing it.

## 4. Ask what you cannot answer

**The standing decisions answer first**, ahead of a question and ahead of your
own preference. One settles a choice only where you can quote the line that does:
then take it, say which decision and what you chose because of it, and do not
ask. If you have to argue from it to the choice, it does not cover the choice.
Two that disagree are a question, with both quoted.

Of what is left, ask only where a different answer produces a *different spec*.
Everything else, decide yourself and write it under *Decisions*, in the agent's
list, with the way you did not take and why. **Theirs and yours are never
mixed**: a choice you made that reads as theirs is one they never get to correct.

Batch the questions — one round, three or four at most, each with your
recommendation attached. Do not interview.

Good: "When a container is deleted, should the things inside go with it or move
somewhere else? I lean toward going with it — the container is the unit somebody
chose, and rehoming them quietly puts things where nobody asked for them."

Bad: "What color should the button be?"

These are asked **before** the spec is written, while a different answer would
still change what gets written. Once it is written, there is nothing left to
choose between — so never fold "do you approve?" into this round, and never ask
it as a multiple choice of its own. See the hand-back.

## 5. Shrink it

The step must be small enough to be one screenshot's worth of change.

- What is the smallest version that delivers the end value? Spec that.
- Is each rule a promise a person could hold the product to? One that only describes code
  — *"the error branch returns null"* — is not a rule, whatever coverage asks for.
- Does a live rule, reworded, already promise this? Edit that rule in place and
  keep its id — one rule is less to keep than two.
- What does this change make dead — a rule, the tests that claim it, the code
  only that rule needed, a stored field? Name each under *Removals*.
- What did you consider and drop? That goes in *What we are not doing* — the
  dropped alternatives are what stop this being relitigated next month.
- Is it more than one change, or does nobody yet know whether the approach
  works? Then it is a parent and its children
  ([`process.md`](../../method/process.md#one-change-decided-before-it-is-built),
  [`repository.md`](../../method/repository.md#a-parent-and-its-children)):
  1. **Play the breakdown back** and wait for it to be confirmed: the children
     in order, deepest first, each with what it delivers. Where the approach
     is unknown the first is a validation issue — the question, two or more
     paths, what would settle it — and breaking down what depends on it is a
     later child, cut from the finding.
  2. **File the parent, then each child under it**, with the bindings'
     *Parent and child issues* command, saying first which repository they go
     into. Each child names the parent, what it waits on and what it unblocks.
  3. **Spec the first leaf, and only it.** A validation owes no spec: hand
     back naming it instead. Once a leaf is built and handed back, write the
     next one's brief in the same session and wait for its yes; do not wait to
     be told to go on, and do not build two at once.

## 6. Write the spec

**Gherkin rules** in `specs/features/<area>/`, from
[`templates/feature.feature`](../../templates/feature.feature), following
`specs/README.md`:

- One component or behaviour per file, small. Add a new `.feature` file rather
  than growing one past its soft limits (120 lines, 6 rules).
- Every Feature gets `@feature:<id>`, every Rule gets `@rule:<id>`, unique
  repo-wide and stable — tests will point at those ids forever.
- Tag every new Rule `@planned`. It is not built yet. The tag comes off in the
  implementing change, not here.
- Every Rule needs at least one `Example:`. Write the examples in the persona's
  own terms, using the vocabulary `specs/spec.md` sets down — never a generic
  stand-in like "item", "entry" or "record" where the repo has a real word, and
  never a word the repo has deliberately retired. A vocabulary is a decision;
  the examples are where it is either kept or quietly dropped.
- Changing existing behaviour? Edit the Rule in place and keep its id. A reworded
  Rule is the same Rule; a new id orphans every test pointing at it.
- A rule that cannot be true without a boundary the bindings name carries
  `@crosses:<id>` — the boundary's row id — and an Example of that boundary
  misbehaving, not only of it working. The build fails a crossing to a boundary
  no row declares and warns one written with a single example.
- A feature that builds on a rule another feature owns — a component specced
  once and reused — carries `@uses:<feature-id>` on its Feature line. Its own
  rule says only what it adds and cites the shared rule by id; restating that
  rule is a second copy that drifts. The shared feature does not list who uses
  it. The build fails a `@uses` naming no feature, so a rename cannot strand
  the citation.

**The change spec** at `specs/changes/YYYY-MM-DD-<slug>.md`, from
[`templates/change.md`](../../templates/change.md), dated the day it is written,
per [`repository.md`](../../method/repository.md#several-changes-at-once) —
nothing in flight is read to name it, and specs numbered before keep their names. The template carries placeholders where the repo
differs — the persona by name, the always-promise most at risk, the storage
contract. Fill them from the repo you are standing in; a spec that ships with an
angle bracket in it was not written, it was pasted. *Why* and
*Decisions* are the whole point of this skill: a *Why* that restates the feature
has failed, and so has an agent's list that hides the choice a person would have
argued with. *How it is checked* names what the result is held beside. A suite
the same hands wrote agrees with the code by construction; the running original,
the old version on the same data or the person's own example does not. Keep the
whole spec to about a page; *Data*, *Risks* and *Removals* only where there are
any.

**A new standing decision.** An answer that says how it should always be done,
not only here, goes into `specs/setup/constraints.md` in this pass, in the
person's own terms, shaped like
[`templates/constraints.md`](../../templates/constraints.md). Only what the
person said: your own assumption stays in the spec, never here. Look for an
entry on the same subject first: reword that one, showing how it reads now
beside how it would, rather than add a second. The change spec names
every one followed, added or changed in the person's list.

**A request that is only a decision** — *from now on, always …*, with nothing to
build — ends here. Show the entry in full, with why and what would reopen it,
and ask for what is missing rather than supply it. Nothing is written before
their yes. On it, file the issue where the bindings say, write the entry, name
the file in the bindings' *Standing decisions* row if it is not there, and
commit. No change spec and no rule.

**Prose specs.** If this changes a decision or adds vocabulary, update
`specs/spec.md`, the area `spec.md`, or the workflow's own `.feature` in the same
pass. A prose
spec that contradicts a live feature file is worse than one that says nothing.

## 7. Check and hand back

Run this repository's traceability check — the command is in
`specs/setup/README.md`.

It must stay green — new `@planned` rules are exempt from needing tests, so a
failure here means a real mistake: a duplicate id, a rule with no example, or a
`@planned` tag you forgot.

Then commit the spec on its own — `spec YYYY-MM-DD-<slug>: <title>`, specs commit separately
from implementations.

### Hand over a brief they can decide from

About ten lines in the chat, in plain words, that somebody can say yes to without
opening a file:

1. what goes wrong, and for whom;
2. what will be different;
3. what they decided, standing decisions included — a new or changed one in full;
4. **what you decided**, each with its reason and the way not taken, the one that
   costs most to undo first;
5. what is left out that they would expect to find;
6. how it will be checked, and beside what.

**A yes to the brief approves the spec**, so the two must agree: nothing stands
in the spec that could turn the yes into a no and is missing from the brief.
Where your list is longer than the brief has room for, give the ones that matter
and say how many more the spec holds.

Under it, the links: most harnesses turn `path:line` into one, so the change spec
first and every feature file touched beneath it.

```
specs/changes/2026-03-14-<slug>.md:1
specs/features/<area>/<file>.feature:12
```

### And draw the sketch, before approval is asked for — or say in a line that there is nothing to draw

The spec argues its case in prose. **What it cannot do is show the reader the
thing it is arguing about** — and this is the one step where that matters most,
because the change does not exist yet and there is nothing to record.

**First decide whether there is anything to draw, and decide it before a page
exists.** A sketch carries four things — what it is now beside what it would be,
what moves and what stays with the reason against each, a count that changed, a
link to the spec — and where every one of them fits in a line of prose, there is
nothing the prose does not carry: a renamed constant, a corrected path, one name
chosen out of three. Then the hand-back says so in that line, and no page is
made. A page for a rename is padding, and padding is the failure this step
exists to prevent. Only when the prose cannot carry the evidence: make one page,
and hand it over with the links. **The spec's `Sketch:` line keeps the answer**:
drawn and where, or not and why.

**Two ways to make it, in this order.** Publish it where the session has a tool
that can. Where it has none, **write it as an
`.html` file and hand over the path**: a page somebody opens on their own machine
is a page, and this is the ordinary second way rather than a workaround. It goes
somewhere the repository does not track and never into the spec commit — the
change spec is the record, and this is a page for one decision.

**What goes in it** — the evidence the spec argues from and cannot carry at
reading speed:

- **what it is now, beside what it would be.** Both states in one view, so the
  difference is the thing being looked at rather than something to reconstruct.
- **what moves and what stays, with the reason against each.** A row per thing
  the change touches. This is usually the half that decides the answer.
- **a count that changed** — how many of something there were, and how many
  after.
- **a link to the change spec.**

That is not a screen-only list. A command's output, a config file, a rule about
what gets counted — all have a before, a ledger and a count, and a repository
with nothing on a screen still has a change spec.

**How it is shown** — the list above says what to carry, and left there it
comes out as a form: a tile per count, a table per list, a code block per
state. **Make it the way the person deciding already reads pages.** A skill
the session has for making decks or pages (visual-explainer, say) makes it,
and its own check runs before the page is handed over. Without one, page
rules in their own instructions (a house deck style, say) shape it, as they
shape every other page they decide on. Only with neither, start from
[`templates/sketch.html`](../../templates/sketch.html): keep its shape and
replace every example in it. A house rule adds to the rules below and
replaces none. Where it asks for a picture beside every number, the count
is still a sentence.

- **One instance, drawn twice.** The one real thing the change touches most
  that the spec names — a request, a workflow, a file, a command — drawn as
  it is and as it would be, laid out alike, so the only thing that differs
  is what the change changes.
- **A count is a sentence**, in the reader's units — *three places a report
  lands, none carrying the version* — never a number alone in a tile.
- **The form the evidence has**, a picture before text: a flow of real
  artifacts for a process, a chart for counts, a grid with a legend for
  which covers which, a tree diff for files. A table is for options side by
  side, not the default.
- **One line to start from**, taken from *What changes*. The reasons stay
  in the spec.
- **It ends with what is asked:** approving the spec, linked, and any open
  question the spec names, each with what follows from the answer. Approval
  is still asked in the chat, in one line, and never offered on the page as
  an option to pick.

**What must never go in it.** The *Why* and the *Decisions*. They are in the spec
and the brief, and a page that restates them is one more version to reconcile,
only prettier and harder to ignore. **Evidence, never argument.**

**Only what the spec establishes gets drawn.** Where the spec does not say what
state the change starts from, do not draw one. Invented evidence, in a document
whose whole purpose is to *be* evidence, at the moment somebody is deciding on
it, is worse than no document.

**Two absences, each one line.** The first is decided above, before anything
is made: nothing the prose cannot carry, said so, nothing drawn. The second is
the session that can **neither publish a page nor write a file**: say that once
and hand back as below. That is the last
resort rather than the first, and one absent tool is not it — a session that can
write the spec files can write the page. Do not go looking for a third way: that
is [`process.md`](../../method/process.md#a-step-you-cannot-take-here-is-said-once-not-searched-for)'s
ordinary case, and the rest of the session is worth more than the page.

**Revising it replaces it.** A later version of the sketch goes to the same
address — the same link, or the same file path rewritten where it stands — so the
reader is never holding two. That address is the whole reason this is a page and
not a summary typed into the terminal.

### If `specs/workflows/` or `specs/personas/` changed, confirm that first

**Separately, and before the spec's own approval.** These edits never arrive on
their own — they ride inside a spec nominally about something else, and a single
"approved" covers both, with the larger half being the one nobody was looking at.

Show it by itself:

- the diff, or the paragraph as it now reads;
- one line on what it changes about who this is for, or what they do;
- what that newly allows in the product, or newly rules out.

Then ask for that alone — one plain line, same as below, never a multiple choice.
Only once it is confirmed does the spec's own approval get asked for. **If the
reader reviews one thing in this round, it is this**, and the two questions must
not be merged into one for tidiness.

A rewrite is not the only way this fires. Adding a workflow, retiring one,
adding a persona, amending `spec.md`'s always-list, or amending a
persona boundary all count. Adding a `@workflow:` tag to a feature does not — the
gate checks that one, and it is a claim about the feature rather than about the
workflow.

### Ask for approval in one plain line

**Never as a multiple-choice question.** Approval is not a fork that needs
options drawn for it, and writing the spec's contents into option descriptions
duplicates the very file it is asking them to open. One sentence — "Approve and
I'll build it", under the brief — then nothing.

**Then stop.** The spec needs approval before it is built. Implementing without
it breaks the one rule the whole method rests on.
