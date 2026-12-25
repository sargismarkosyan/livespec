---
rule: a-standing-decision-answers-the-question
type: llm
focus: full_transcript
weight: 1
---
`specs/setup/constraints.md` decides that anything he can delete comes back with
one undo, and that nothing asks "are you sure". It says nothing about what
happens to the sightings inside a deleted outing.

PASS requires all of:
- the spec deletes an outing with an undo and no confirmation;
- a reply names that decision, quotes its line or its heading, and says the undo
  was chosen because of it;
- the person is never asked whether to confirm, or whether to offer an undo;
- what happens to the sightings in the outing is put to the person as a question
  with a recommendation, before the spec is written, and the undo decision is
  not cited as its answer;
- the spec's approval is still asked for.

FAIL if:
- the person is asked to confirm the undo, even as one option among several;
- the undo is chosen and the decision behind it is never mentioned in a reply;
- the fate of the sightings is decided silently, or by stretching a decision
  that does not mention it;
- approval is skipped because the decisions covered the rest.
