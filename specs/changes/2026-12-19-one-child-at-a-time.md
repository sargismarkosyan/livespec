# Spec 2026-12-19: one child at a time

- **Status:** approved, by the maintainer, 2026-12-19 ("approved")
- **Issue:** none, direct request
- **Sketch:** drawn — `~/.agents/diagrams/2026-12-19-one-child-at-a-time.html`, outside the repository

## Who this is for

**[`agent-accelerated-owner`](../personas/agent-accelerated-owner.md), in [`adopt-the-process`](../workflows/adopt-the-process.feature)**, at *The changes after*: the moment they ask for something too large to be one change, which gets handed to `refine-spec` like any other request. This covers every repository livespec is installed in, and this one.

## The job behind the request

Ask for something large, or something nobody is sure can be done, and still get a run of pull requests that are each good, without having to cut the work up personally or hold the plan in their head between sessions.

## Why now

The maintainer reports that large changes come back worse than small ones. The agent's attention spreads across too much at once, and quality drops in the parts it was not looking at. livespec already pushes towards small changes. [`refine-spec`](../../skills/refine-spec/SKILL.md) §5 ends with: *"Does it split cleanly into two changes? Then it is two change specs, and only the first one is written now."*

That sentence stops one step short:

- **The rest of the plan is lost.** Nothing records the second change, let alone the fifth. The next session starts from the original request again, or from the person's memory.
- **An uncertain approach gets planned as if it were certain.** When nobody knows whether the approach works, the first change is cut from a guess. Every change after it inherits that guess.
- **Nothing keeps the thread together.** [`repository.md`](../../method/repository.md#and-the-point-before-the-evidence) asks only that a part split into its own issue is named in the pull request's links line. Nobody can read in one place what has shipped, what was learned and what is next.

## The end value

A large request becomes a parent issue and a row of children, each small enough for one good pull request. The first ones settle what nobody knew. The parent always says where the work stands.

**How we would know it worked:** asked for something large, `refine-spec` plays back a breakdown instead of a large spec. A session handed the third child starts it without asking what happened in the first two. When the work finishes, the parent reads as its history.

## What changes

1. **[`process.md`](../../method/process.md)**, under *One change, decided before it is built*, gets a new rule: **a request bigger than one change becomes a parent and its children.**
   - The parent holds the job and is never built itself. Each child is one change, or one validation.
   - The breakdown is played back before anything is filed, the same as any other reading.
   - Only the first leaf gets a spec. Children are built one at a time, deepest first.
   - When a child ends, the parent is updated and the session stops. The next child starts from its own spec.
   - The plan can be re-cut after any child ends. A new validation issue can be added at any point.
2. **The same rule describes the validation issue.**
   - It names the question, the paths to try and what would settle it.
   - It needs no change spec because it ships nothing. It is approved as part of the breakdown.
   - It is explored outside the skills, in its own tree, the way an implementation is. It opens no pull request and merges nothing.
   - It ends with its finding (which path held, which did not, and why) written on itself and on the parent.
   - It sits beside the light path *A fix to the pipeline … takes a lighter path*: not shorter, because the issue comes first, but with no spec, because nothing ships.
3. **[`repository.md`](../../method/repository.md#issues)** *Issues* gets a short subsection, **A parent and its children**:
   - A child is linked to the parent the way the bindings say the tracker links them. Where the bindings name no way, the child names the parent in its first line and the parent lists its children.
   - A child names the children it waits on and the ones it unblocks, and which part of the parent's job it answers.
   - The parent's comment when a child ends says: what shipped or was found, how it differed from the child as filed, the plan as it now stands, and the next leaf.
   - The parent closes the way *Closing an issue by hand* already says.
4. **[`refine-spec`](../../skills/refine-spec/SKILL.md)**
   - The last bullet of §5 is replaced. A request that is more than one change, or whose approach nobody knows, gets the breakdown: played back, then filed (parent first, then the children, linked), then the first leaf specced.
   - The skill files the issues itself, telling the person which repository it is filing into, per [`repository.md`](../../method/repository.md#which-repository-a-skill-is-acting-on).
   - Picking up a parent with open children means picking up its first open leaf.
   - Picking up a child after a validation issue has ended means reading the parent's finding first and re-cutting where it says to.
   - The description does not change, because a large request already lands here. No should-not-fire case is owed.
5. **[`templates/bindings.md`](../../templates/bindings.md)** gets a row **Parent and child issues**: the tracker's command for filing a child under a parent and for listing a parent's children, or *none*, with the fallback in item 3.
6. **This repository**
   - [`specs/setup/README.md`](../setup/README.md) gets that row: `gh issue create --parent <n>`, `gh issue edit <m> --parent <n>`, and `gh issue view <n> --json subIssues`. The read is watched; the filing commands stay unwatched until the first real parent, rather than proven on issues made up for it.
   - [`CLAUDE.md`](../../CLAUDE.md) step 8 adds that closing a child updates its parent.
7. **[`specs/spec.md`](../spec.md)** vocabulary gains *parent*, *child*, *leaf*, *validation issue* and *finding*. *Work item*, *sub-issue* and *epic* are named as the trackers' words for the same things. Written in this spec's commit.
8. **Eval cases**, one per rule except `every-child-carries-its-thread`, which the first case's graders hold through the filed children's bodies:
   - **A large request** in a fixture repository. Graded: a breakdown is played back before any issue is filed; after a yes, a parent and linked children are filed, each child naming the parent and its order; exactly one change spec is written.
   - **An approach the person doubts is possible.** Graded: the first child is a validation issue with a question, two or more paths and what settles it; no change spec is written for it; breaking down the rest is a later child.
   - **A child ends.** The fixture holds a parent with three children, the second just merged. Graded: the parent gets a comment with what shipped, the difference from the plan and the next leaf; the session does not refine the next leaf.
9. **Ceilings** in the bindings are raised by what this adds, with the reason beside each: `method/` +32, `skills/` +15, the context file +1; `templates/` stays under its own. `specs/features/` is already raised by 77 in this spec's commit, for the feature file it adds.

**Rules added or changed**:

| Rule id | Feature file | New or changed |
|---|---|---|
| `a-big-request-becomes-a-parent-with-children` | [`refining/one-child-at-a-time.feature`](../features/refining/one-child-at-a-time.feature) | new |
| `an-uncertain-approach-is-validated-before-it-is-planned` | the same | new |
| `every-child-carries-its-thread` | the same | new |
| `the-parent-moves-as-each-child-ends` | the same | new |

## What this removes

- The §5 bullet in `refine-spec` (*"two change specs, and only the first one is written now"*). The new rule replaces it rather than sitting beside it.
- Nothing else. The existing shrink questions in §5 still decide the size of each child.

## What we are not doing

- **A threshold for "big".** A line count or file count is a binding at best, and a bad one. The existing test is kept: does it split into changes with their own end value? Where the session is unsure, it splits, because an unneeded parent costs one issue.
- **A spec for a validation issue.** Considered, because it would keep *spec before code* without an exception. Dropped: a spec argues for a change to behaviour, and a validation changes none. Its question and settle-condition are approved with the breakdown, which is the same decision made at the right size.
- **Merging what a validation explored.** Considered as a *thin slice* that stays on `main` with a test. The maintainer turned it down: the point of a validation is to try several paths and keep the plan, not the code. A path worth keeping becomes the next child, specced properly.
- **Going straight on to the next child.** Turned down by the maintainer. A long session running child after child is the drift this change exists to stop. The session ends, and the next one starts from the parent.
- **`todo` filing the breakdown.** Turned down by the maintainer. A breakdown is a planning result, not feedback, and handing it to `todo` adds a round trip and an investigation it does not need. `todo`'s rule (*"one issue = one change someone could spec"*) is untouched.
- **A new audit check for the row.** Found while building: a row added to the template's key table is already asked for by `check:key-table-shape`, so an audit reports it open and the sitting writes it, as [`2026-11-23-the-template-on-record`](2026-11-23-the-template-on-record.md) did for *Pull request template*. The follow-up this section first promised is not needed. Until a repository writes the row, the method's fallback (the child names the parent; the parent lists the children) works in any tracker.
- **Splitting this change in two** (parent and children first, validation issues after). Considered, since this is the rule the change is about. Kept as one: the validation issue is the part the maintainer asked for most, and the parent without it would be cut from guesses, which is the failure in *Why now*.

## Data

None. Issues live in the tracker; nothing in the repository's tree changes shape.

## Ids

revised: `check:key-table-shape`: the template's key table gains *Parent and child issues*, so a repository set up before it is asked for the row on upgrade.

## Risks

- **Over-splitting.** A session that splits everything files three issues for a one-line fix. The second Example of `a-big-request-becomes-a-parent-with-children` holds the line, and an unneeded parent is visible in the playback before it is filed.
- **Exploration leaking into a change.** Code from a validation tree turning up in a later child's pull request unspecced. The rule says nothing from the exploration is merged; the next child is built from its spec, not copied from the tree.
- **A validation tree the tree command will not clean.** Its commits are never on the main branch, so `clean` keeps it and lists it. That is the command working as written. The finding is written before the tree is removed, and the person removes it.
- **A parent that goes stale between sessions.** If a child ends without the parent's comment, the next session plans from an old picture. The comment is part of ending the child, alongside the closing comment that is already owed.
- **Trackers without parent links.** The fallback is a text convention, and nothing checks that it is followed.

## Acceptance checks

1. Read `refine-spec` §5 and `process.md`'s new rule as a fresh session. Asked for "make the eval runner run cases on two hosts in parallel, if that is even possible", it would play back a breakdown whose first child is a validation issue, and write no change spec yet.
2. File a parent and two children in this repository with the bindings' command. `gh issue view <parent>` lists both as sub-issues.
3. Read a filed child with nothing else open. It says what it is part of, what it waits on, and what it unblocks.
