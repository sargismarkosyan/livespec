# The process

Every rule on this page follows from one of the six principles in
[README.md](README.md#six-principles). Each section names the principle it
comes from. A rule that follows from none of them does not belong here.

## Who does what

**The person uses the product and decides.** They run it, break it, say what
they found, and approve specs. They do not write code, issues or specs.

**The agent writes everything else**: issues, specs, code, tests. Because the
written artefacts are the only channel between the person who knows what is
wrong and the agent that fixes it, they have to be good.

The deliverable of a version is a **picture** of the product being used — one
per version, so the series shows the product changing step by step. Every
commit must therefore leave the product in a state worth looking at.

## The loop

1. **The person uses the product and reports** what they found, in their own
   words, with screenshots.
2. **The agent files issues** with [`todo`](../skills/todo/SKILL.md): it takes the
   report apart into distinct findings, investigates the code, and files each
   one with its evidence. It does not fix.
3. **The agent writes the spec** with [`refine-spec`](../skills/refine-spec/SKILL.md):
   the job behind the request, checked against the persona and the workflows,
   as Gherkin rules tagged `@planned` and a dated change spec. It does not
   implement.
4. **The person approves** from a brief of at most ten lines — what changes, what
   they decided, what the agent decided — with the spec and its sketch a link
   away, or asks for changes. A yes to the brief approves the spec.
   **A clear bug skips 3 and 4** ([below](#a-clear-bug-needs-no-new-spec)).
5. **The agent implements** the smallest change that makes the rules true:
   removes the `@planned` tags, writes the tests that claim them, deletes what
   the change made dead, gets the tests it touches green, compares the result
   with what the spec names, writes down what was not checked, commits.
6. **Somebody who did not write it reads it**: a fresh session or a subagent,
   given the spec and the change and nothing else
   ([below](#the-author-is-not-the-only-reader)). Then the agent runs the whole
   verification, [once](testing.md#and-again-before-it-leaves-this-machine),
   records the version with [`record-clip`](../skills/record-clip/SKILL.md)
   and opens the pull request with the picture in it, reading back what it will
   close ([repository.md](repository.md#closing-an-issue)), and hands it back
   once its required checks pass, in at most ten lines: what is different now,
   what was not checked, what is theirs to decide. The rest is in the pull
   request.
7. **The person merges** and uses the new version.
8. **The agent closes the issue**: what was asked, what shipped, and why they
   differ. A child also moves its parent, and the session goes on to the brief
   of the next one. Back to 1.

Filing (2) and specifying (3) are separate steps because they are different
jobs: filing wants breadth and evidence, specifying wants focus and a decision.
The picture (6) is the agent's, recorded from the spec's shot list so that
somebody holding only the request can tell whether they got it; the person
*uses* the version, at 7, which is where the next round of feedback comes from.

## The rules

### The code is the truth; the spec carries what the code cannot say

- **A spec is context, not a generator.** It records who the change is for, the
  job behind it, and what was dropped, so the reasoning is still readable when
  the diff no longer explains itself. The code says what is true.
- **A version is a change spec.** "Version 3" is the product after spec `0003`
  shipped; version 0 is the scaffold. `git log` is the history and the pictures
  are its visual counterpart.

### One change, decided before it is built

- **One change spec = one step = one version.** Unrelated changes do not travel
  together, however small — except a fix that turns the pull request's own
  pipeline green ([below](#every-promise-is-checked-by-something-that-can-fail)).
- **A request bigger than one change becomes a parent and its children.** The
  parent holds the job and is never built itself; each child is one change or
  one validation. The breakdown is a reading, played back before anything is
  filed, and only the next leaf is specced. Children are built one at a time,
  deepest first, each from its own spec; a child that ends moves the parent
  ([repository.md](repository.md#a-parent-and-its-children)). The session does not
  stop there: once a child is handed back it writes the next one's brief, and
  waits for a yes to that. What it builds on a child nobody has merged yet is
  stacked on it, and says so. The plan is re-cut whenever a child's result says to, and a
  validation can be added at any point.
- **An approach nobody knows is validated before it is planned.** The first
  child is then a validation issue: the question, the paths to try, what would
  settle it. It ships nothing, so it owes no spec — its question is approved
  with the breakdown — and opens no pull request: the paths are explored in a
  tree of their own, nothing from it is merged, and its finding is written on
  it and on the parent. The children after it are cut from the finding.
- **Spec before code.** No implementation without an approved change spec, and
  no change spec without `refine-spec`. A request is not a spec. A fix the
  pipeline forces past the spec is the one exception, said in the description.
  Exploring a validation is not implementing: nothing it writes is merged.
- **Specs commit before their implementation.** `spec 2026-03-14-<slug>: <title>` lands
  first; the implementation follows in its own commit.
- **A change to who the product is for, or what it refuses, is confirmed on its
  own.** A persona or a workflow added, redrawn or retired rides inside a spec
  about something else, and one "approved" then covers both. Show that diff by
  itself and get it confirmed first. A workflow's wording that only follows
  from the request opens the brief instead, now beside after, under the same
  yes.
- **A reading is played back before anything is written.** A skill that
  interviews somebody draws a conclusion from their answers; it says that
  conclusion back as a paragraph and waits until it is confirmed or corrected.
  The diff shown at the end does not replace it: a diff is a decision already
  taken, and a reading can still be argued with.
- **A decision already made is followed, not asked again.** What the person
  decided for every later change — how it is built, where the product is going —
  is a **standing decision**, kept with the constraints. Where a line of one
  settles a choice, the spec takes it and says so; where a change would go
  against one, it stops for the person; where none covers it, the person is
  asked, and an answer that outlives the change is kept as a new one. A session's
  own guess never becomes one, and none replaces approving the spec. A new one on
  a subject that already has an entry rewords that entry.
- **Who decided what is written down.** The change spec keeps two lists: what the
  person decided, and what the agent decided for them, each with its reason and
  the way not taken. The second list is how the person stays in control of what
  they did not write: an assumption in the prose, or nowhere, is one they find
  in production. A choice made while building joins it, and the pull request
  names it.
- **A result is compared with something the change did not make.** The spec says
  with what: the running original, the old version on the same data, a design, a
  number somebody published. Tests written with the code agree with the code.
  Where there is nothing to compare with, it says who looks.
- **The decision gets the evidence it rests on.** Approval is the one step where
  somebody decides on something that does not exist yet. The spec carries the
  argument; a **sketch** drawn from it carries what the argument is about — what
  is there now beside what would be, what moves and what stays. It is evidence,
  never a second copy of the spec's argument. Where prose already carries all
  of it, where no sketch can be produced in this session, or where approval came
  before the spec, the spec's header says so in a line. The sketch (step 4) is
  drawn from the spec; the picture (step 6) is recorded from the product. The
  bindings say which changes owe each — a repository with nothing on a screen
  owes no picture and still owes sketches.
- **Feedback is never fixed on the spot.** It becomes an issue, then a spec,
  then a commit — or, for a clear bug, an issue, a failing test, then a commit. A fix to the pipeline that changes no promise and ships nothing
  takes a lighter path — the issue, and a line in its pull request saying why no
  spec was owed — never a shorter one: the issue still comes first. A red check
  on the pull request being handed back is not feedback: it is fixed there. A
  standing decision given on its own takes the same path: nothing anybody can
  notice moves, so it owes the person's yes to the entry and no spec.
- **An issue is closed when its job is answered,** not when its request is
  built. The closing comment says what was asked, what shipped and why they
  differ; anything dropped gets a fresh issue if it is still wanted
  ([repository.md](repository.md#closing-an-issue-by-hand)).

### Every promise is checked by something that can fail

- **Every version runs and is green** — whatever the bindings name as
  verification.
- **A pull request is handed back green.** Opening it is not the end of the
  step: the agent waits for the required checks with the command the bindings
  name, and where one is red, reads what failed, fixes it on the same branch,
  pushes and waits again. A failure the change did not cause — red on the main
  branch already, a flaky test, a broken step — is fixed there too, and one a
  re-run turns green is still a failure. A fix past the approved spec is made
  and said in the description. Where the checks cannot finish in the session —
  a manual job, a run longer than the session, a runner down, no pipeline —
  the pull request is handed back **not green**, naming the check and why, and
  never called done.
- **Every merged change is read back** for the path it took: a spec, or the
  pipeline fix's line saying why none was owed.

### One copy of anything

- **Less is the default.** Reuse what is there before writing anything, and add
  nothing no rule asks for — no option, no layer, no second copy.
- **Whatever only grows has a ceiling.** The code, the rules, what every session
  loads: the bindings name a size for each, written from what it is when the
  ceiling is set. It is lowered when the part shrinks and raised only in the
  change that needs the room, with the reason beside the number, so growth is a
  line in a diff. The context file's ceiling ([claude-md.md](claude-md.md#length))
  is the first of them.

### Delete what stops being true

- **What a change makes dead goes in that change** — code, tests, rules, files —
  and its spec names each under *Removals*. Anything else found broken
  or dead on the way is filed as its own issue. A change whose whole value is
  less is a change like any other.
- **A record comes out when the thing it describes does.** A row, a rule or a
  paragraph that outlives its subject reads as current to everybody who was not
  there.

### The author is not the only reader

**Before a pull request is handed back, a reader who did not write it looks for
what is wrong.** A fresh session or a subagent, on whatever harness this is. It
gets the spec, or the issue and the rule for a bug, and the change — not the
conversation, which would tell it why everything is fine. It answers:

- Does the change do what the spec says, and nothing the spec does not say?
- Which choice in the change is missing from the agent's list of decisions?
- Does each new rule promise something to a person, in words they would use? One that only
  describes the code is refused: it was written to satisfy a gate.
- Which test would still pass with the behaviour broken? Break it and see.
- What did this make dead, and is it still there?

What it finds is fixed, or named in the pull request with the reason it stands.
It reads once; this is a second pair of eyes, not a gate. Where the harness can
start neither, the pull request says that nobody else has read it.

## When the process gets in the way

A one-word typo needs no persona analysis. The test is whether the change alters
**behaviour someone could notice**: if it does, it needs a spec however small;
if it does not — a comment, a stale path, a broken link — fix it and say so.
When unsure, write the spec: an unnecessary small spec costs minutes, an
unrecorded behaviour change costs the series its explanation.

### A clear bug needs no new spec

**A bug is clear when a live rule already says what is right.** The decision was
made when that rule was approved; asking again is asking the same person the same
question. So: the issue, which quotes the rule; **a test that names the rule and
fails**; the fix; the pull request, which says *no spec* and links the rule. The
issue and the failing test come first, in that order, because a test written
after its fix has never been seen to fail.

An Example may be added to the rule where the bug shows a case it did not spell
out. It is not clear, and takes the spec, as soon as

- no rule covers it, or two disagree;
- the rule's own words would have to change;
- the fix has to choose between two things somebody could notice.

### A technical change that serves no workflow is correct, not a gap

A change can be real, necessary and specced, and still serve no workflow, add
no feature and touch no persona — a framework migration taken for the
organisation that owns the code, not for the person using it
([spec 0016 in the reference repository](https://github.com/sargismarkosyan/todo-change/blob/main/specs/changes/0016-somebody-elses-frame.md)).
Its whole requirement is that **nothing a person can see moves**. It still owes:

- **a change spec** whose *Why* says *not the persona*, out
  loud, and argues for whoever it is for;
- **an acceptance check proportional to the risk** — here, a walkthrough of
  every workflow, because "it looks fine" and "it is fine" look the same;
- **green gates the ordinary way**, with no feature retagged to improve a
  number.

It does **not** owe an invented workflow. A tag picked because the template
asked for one is worse than an honest blank: the gate cannot tell them apart,
and the map goes stale.

### A step you cannot take here is said once, not searched for

*From: say what you cannot do; do not search for it.*

A repository is usually not fully set up: a tool is not installed, a file was
never written, a path points at nothing. The failure is a session that spends
its whole budget looking for the missing thing and hands over nothing.

- **Name what is not there, in one line, where the person will see it** —
  instead of a search, not after one.
- **Finish everything that did not depend on it**, and hand over what could not
  run as the exact thing to run. Stopping is not handing over; where a step is
  impossible, that is a result, reported with the work attached.

This is not a licence to investigate less: looking for the *cause* of what
somebody reported ends when it has an answer. What it rules out is looking for
a *way to perform a step that is not available here*.

A boundary no test can reach is the same case one layer down: its row in the
bindings reads *unreachable*, with why, and a change touching it says so where
it is decided — never a stand-in written to get past it.

### A workaround names what would end it

When a step cannot be taken, the work often goes around it: the gap is filed
where it can be fixed for everyone, and a local way of doing it keeps the work
moving. Nobody in that arrangement can later tell when the workaround stopped
being needed, so the join is written down.

**One row in the bindings per workaround**, with four things: what is done here
instead; the gap it goes around; where that gap is filed; and what would end it.
A row that cannot name the last is a **decision**, not a workaround, and does not
belong in that table.

**A workaround is never followed silently.** A session standing on one says so
once, with what would end it, and — where it is already at the place that would
answer that — whether the answer has arrived. Not a poll, and not a background
job. **The row comes out when the workaround does.**
