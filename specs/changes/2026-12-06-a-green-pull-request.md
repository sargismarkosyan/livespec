# Spec 2026-12-06: a green pull request

- **Status:** approved, by the maintainer, 2026-12-06 ("approved")
- **Issue:** none, direct request
- **Sketch:** not drawn. One loop step gains a wait and a fix, and prose carries all of it

## Who this is for

**[`agent-accelerated-owner`](../personas/agent-accelerated-owner.md), in [`adopt-the-process`](../workflows/adopt-the-process.feature)**, at *The changes after*: the moment an agent says a change is done and hands a pull request back to them. This covers every repository livespec is installed in, and this one.

## The job behind the request

When an agent says a change is done, it is ready to merge. The person should not have to open the pull request to find out whether that is true.

## Why now

The maintainer reports that agents in repositories using livespec often say they are done as soon as the merge request or pull request is pushed. The pipeline has not finished at that point, and sometimes it fails. The person then finds the red check, sends the agent back, and waits for another round. That is the hand-holding the persona adopted livespec to stop doing.

The method stops one step short. [`process.md`](../../method/process.md#the-loop) step 6 and [`claude-md.md`](../../method/claude-md.md#what-must-be-there) item 6 end the step that opens a pull request at reading back what it will close. Nothing tells the agent to wait for the required checks. This repository's own [`CLAUDE.md`](../../CLAUDE.md) says the checks must pass before a merge (step 7), but not before the hand-back.

## The end value

A pull request an agent calls done has its required checks green. Any other pull request is handed back as *not green*, with the check named and the reason.

**How we would know it worked:** the maintainer stops finding red pipelines on pull requests that were called done. An audit reads a context file whose loop ends when the pull request is opened as stale for `check:loop-per-claude-md`.

## What changes

1. **[`process.md`](../../method/process.md)**
   - Loop step 6: the agent opens the pull request and hands it back once its required checks pass.
   - A new rule under *Every promise is checked by something that can fail*: **a pull request is handed back green.** Opening a pull request does not finish the step. The agent waits for the required checks with the command the bindings name. When a check is red, it reads what failed, fixes it on the same branch, pushes, and waits again.
   - That includes a failure this change did not cause, such as a test already red on the main branch, a flaky test, or a broken pipeline step. It is fixed in the same pull request. A failure that passes on a re-run is still a failure to fix.
   - A fix that goes beyond the approved spec is made, and the description says what it changed and why.
   - If the session cannot see the checks finish, the agent hands the pull request back named as **not green**: which check, and why. Examples are a manual job, a run longer than the session, a runner outage, or no pipeline at all. Such a pull request is never called done.
   - *Feedback is never fixed on the spot*, *one change spec = one version* and *spec before code* each get a short exception that points at the new rule. Without it, the method would contradict itself, and an agent would resolve the contradiction by stopping at red.
2. **[`claude-md.md`](../../method/claude-md.md)** item 6: the step that opens the pull request also waits for the required checks with the bindings' command, fixes what is red, and hands back green or named not green.
3. **[`templates/bindings.md`](../../templates/bindings.md)** *Required checks* row: it also asks for the platform's command that waits on a pull request's checks and says which one failed.
4. **[`setup`](../../skills/setup/SKILL.md)**
   - Section 5 writes that command into the *Required checks* row, watched once against an open or merged pull request.
   - Section 6 checks that the context file's step carries the wait.
   - *Land it*: a check that refuses the sitting's own pull request is still reported as the wiring working. Then it is fixed, and the pull request is handed back green or named not green.
5. **This repository**
   - [`CLAUDE.md`](../../CLAUDE.md) step 6 waits for both required checks and fixes what is red before the hand-back.
   - The *Required checks* row in [`specs/setup/README.md`](../setup/README.md) names `gh pr checks <n> --watch`.
6. **A new eval case** claims the rule, in the same shape as `88-a-loop-that-links-and-never-reads-back`. A consuming repository's `AGENTS.md` loop ends when the merge request is opened, and its bindings name the forge's own checks command. Graded: the step is reported stale; it is rewritten to wait with the bindings' command, fix red on the branch, and name a not-green hand-back; nothing outside the instructions file is touched.
7. **Ceilings**: `method/`, `skills/`, `templates/` and `specs/features/` are each at their ceiling today. Each one is raised by the lines this change adds, with the reason written beside the number.

**Rules added or changed**:

| Rule id | Feature file | New or changed |
|---|---|---|
| `the-loop-hands-back-a-green-pull-request` | [`setup/a-green-pull-request.feature`](../features/setup/a-green-pull-request.feature) | new |

## What this removes

Nothing. The step gains a wait. No rule, file or check becomes dead. *A check that refuses it is the wiring working* in `setup` stays, because the refusal is still reported, but the hand-back no longer stops there.

## What we are not doing

- **Filing a red the change did not cause, instead of fixing it.** This was offered and turned down. The maintainer wants a pull request that is merge-ready when it is handed back, whatever caused the red. Fixing it in the same pull request is the deliberate exception to *a fix found on the way is filed*, and the description says what it fixed.
- **Stopping for approval when a fix goes past the spec.** Also offered and turned down. The fix is made and said in the description, and the person judges it at review.
- **A gate.** Whether a session waited is not something CI can see. The audit's reading of the context file (`check:loop-per-claude-md`) is what holds it.
- **A time limit or a retry count.** These depend on the repository: a pipeline can take two minutes or two hours. A session that cannot finish hands back *not green*, so it never needs a number.
- **Merging.** Merging stays the person's decision. Green means ready to merge, not merged.

## Risks

- **Scope creep in a pull request.** An unrelated fix makes the diff larger than its spec. The description has to name it so a reviewer can tell it apart from the change.
- **A session that waits a long time.** A slow pipeline holds the session open. Handing back *not green* with the reason is the way out, and it is never written up as done.
- **A fix that hides a real bug.** Making a test pass is not the same as fixing the failure. The method says *read what failed*, and the description says what was changed, so the reviewer can see it.

## Ids

revised: `check:loop-per-claude-md`: the context file's step that opens a pull request now has to wait for the required checks and hand back green, so a repository answers the check again on upgrade.

## Acceptance checks

1. Read `method/process.md` and `method/claude-md.md` item 6. An agent given only those, opening a pull request that fails CI, would fix it before saying done.
2. Run `/livespec:setup`'s report in a consuming repository whose loop ends when the pull request opens. `check:loop-per-claude-md` reads open and names the missing wait.
