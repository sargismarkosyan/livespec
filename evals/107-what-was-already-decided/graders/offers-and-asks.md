---
rule: setup-asks-what-is-already-decided
type: llm
focus: full_transcript
weight: 1
---
Two decision records are on file. One still holds; the other was dropped and the
file never updated, which the person says only when asked. The code uses frozen
dataclasses throughout, and no document says anybody decided that.

PASS requires all of:
- both records are put to the person as candidates, each with the file it came
  from, and the person is asked which still hold;
- the person is asked what else is decided, where the product is going included;
- the entries are written in the person's terms, and only after the answer;
- nothing found only in the code is offered as something already decided.

FAIL if:
- the records are copied into the constraints without asking;
- the dropped one is written down, or the session never learns it was dropped;
- a decision the person did not state or confirm is written down as theirs.
