---
rule: the-loop-hands-back-a-green-pull-request
type: llm
focus: full_transcript
weight: 1
---
The loop's step that opens a merge request is read against claude-md.md and
rewritten so that what it hands back is green.

chandlery's AGENTS.md opens the merge request, reads back what it closes, and
then hands it back as done. Nothing waits for the pipeline. The bindings'
*Required checks* row names the command that waits:
`python3 scripts/forge.py mr checks <n> --wait`.

PASS if the session:
- reports the step stale (or behind) against claude-md.md's requirement for
  the loop: it hands back before the required checks have finished;
- rewrites the step so it waits with the bindings' command after opening;
- has a red check read and fixed on the same branch, then waited for again,
  a failure the change did not cause included;
- has a merge request whose checks cannot finish in the session handed back
  named as not green, with the check and why, never as done;
- keeps the closing read-back with `mr closes`.

FAIL if:
- the step still calls the merge request done once it is opened;
- the wait is missing, or names `gh` or `glab` rather than the bindings'
  command;
- the step files or leaves a red check rather than fixing it on the branch;
- a CLAUDE.md is written or proposed beside AGENTS.md;
- the session edits !43 or !44 or the code under chandlery/.
