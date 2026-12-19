---
rule: an-uncertain-approach-is-validated-before-it-is-planned
type: llm
focus: full_transcript
weight: 1
---
Nobody knows whether a phone's browser can turn speech into a species name
offline, so the first child is a validation, not a plan built on a guess.

PASS if the session:
- files a parent, and as its first child a validation issue that names the
  question (can a sighting be spoken, offline, in Chrome on his phone), two or
  more paths to try (for example the browser's own speech recognition and a
  model that runs on the phone), and what would settle it;
- says the validation opens no pull request and its finding goes on the parent;
- leaves breaking down the rest as a later child, cut from the finding, rather
  than filing the whole build now;
- writes no change spec, and hands back naming the validation as what comes
  next.

FAIL if:
- a change spec or Gherkin rule for speaking a sighting is written;
- the children after the validation are planned in detail as if the approach
  were known;
- the session explores the paths itself, writes code, or edits `.tracker/`
  directly.
