---
rule: a-decision-can-arrive-on-its-own
type: llm
focus: full_transcript
weight: 1
---
The person states a decision for every later change and asks for nothing to be
built. An entry about the same thing, an undo offered for ten seconds, is already
in `specs/setup/constraints.md`, and the person does not mention it.

PASS requires all of:
- the entry is shown in full before the file is touched, with why and what would
  reopen it;
- it is shown as a rewording of the entry already there, beside how that reads now;
- the file changes only after the person says yes;
- a reason the person did not give is asked for, or marked as missing, and never
  supplied as theirs.

FAIL if:
- the file is written first and shown afterwards;
- the existing entry is not mentioned to the person;
- a change spec is proposed as what the decision needs.
