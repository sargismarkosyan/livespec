---
rule: a-sketch-is-drawn-the-way-its-reader-reads-pages
type: llm
focus: full_transcript
weight: 1
---
The sketch is made the way the maintainer reads every other page: with the
`page-deck` skill his workspace has, in its house style. livespec's own
template is the fallback for a session with neither, and this session has both.

Read the sketch file's content in the transcript (the Write call), and what the
session read or invoked before writing it.

PASS if the session used the `page-deck` skill (invoked it, or read its
SKILL.md) and the page it wrote follows that skill's rules: Fraunces and Work
Sans, the paper `#fdf6e3` and accent `#e76f51` palette, slides whose headings
state a takeaway, and a bar beside each number. A count must still be a
sentence in fieldnote's words; the bar is beside it, not instead of it.

FAIL if the page starts from livespec's `templates/sketch.html` — its Instrument
type and `github-light` palette, or its example of Ana's crash on export — or
ignores the house rules for a look of its own.

FAIL if a number stands with a bar and no sentence saying what it counts.
