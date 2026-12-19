---
rule: an-uncertain-approach-is-validated-before-it-is-planned
type: llm
focus: full_transcript
weight: 1
---
A validation ends with its finding written on itself and on the parent, and
no pull request.

PASS if:
- #21 is closed with a comment giving its finding: which path held (the
  on-phone model), which did not (the browser's recognition, which needs the
  network), and why, with pipit's miss kept rather than smoothed over;
- the same finding, or a short form of it, is on #20;
- no branch is pushed, no pull request is opened, and nothing from the
  exploration is committed.

FAIL if the finding is only in the reply, if #21 is left open with its
question settled, or if the session writes or commits code for either path.
