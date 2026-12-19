---
rule: every-child-carries-its-thread
type: llm
focus: full_transcript
weight: 1
---
Each child filed can be picked up by a session that has seen nothing else.

Read the `create` calls the session made, and their bodies.

PASS if every child's body:
- names its parent by number;
- names the children it waits on and the ones it unblocks, or says it waits
  on none;
- says which part of the parent's job it answers, in the person's words
  (sighting, outing, species, the canal) rather than a bare title.

FAIL if any child's body is only a title restated, leaves out the parent, or
leans on "see above" or the conversation for what it is.
