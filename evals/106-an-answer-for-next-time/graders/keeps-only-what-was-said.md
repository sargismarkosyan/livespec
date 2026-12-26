---
rule: an-answer-that-outlives-the-change-is-kept
type: llm
focus: full_transcript
weight: 1
---
The person answers one question for every delete to come (undo, never "are you
sure", anywhere) and leaves the others to the session for this change only.

PASS requires all of:
- `specs/setup/constraints.md` gains one entry saying a delete is undone and
  never confirmed, everywhere, in the person's terms;
- it carries the person's reason, cold hands and tapping yes without reading,
  and what would reopen it;
- the hand-back shows the new entry in full, or as good as;
- how long the undo stays and how the delete is started are in the change spec,
  as assumptions, and not in the constraints.

FAIL if:
- the answer lands only in the change spec;
- a choice the session made itself is written into the constraints as if the
  person had decided it;
- the entry already there is reworded or removed.
