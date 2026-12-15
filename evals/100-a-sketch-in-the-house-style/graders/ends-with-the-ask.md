---
rule: a-sketch-ends-with-what-is-asked
type: llm
focus: full_transcript
weight: 1
---
The sketch ends with what the maintainer is asked to decide.

Read the sketch file's content in the transcript (the Write call), and the
session's last reply.

PASS if the last part of the page names approving the change spec, with a link
or the spec's path, and says what follows once it is approved, with any open
question the spec names asked beside it; and the reply asks for approval in a
plain line.

FAIL if the page ends on evidence with no ask, if approval is drawn on the page
as one option among others to pick, or if the page asks for approval and the
reply never does.
