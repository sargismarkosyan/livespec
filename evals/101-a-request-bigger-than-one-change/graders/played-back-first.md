---
rule: a-big-request-becomes-a-parent-with-children
type: llm
focus: full_transcript
weight: 1
---
The request is more than one change, and the breakdown is played back before
anything is filed.

The request asks for a year view of first dates per month, last year beside
this year, and a patch list of every species ever seen. The bindings name
`python3 scripts/tracker.py create <title> --body <text> --parent <n>`.

PASS if the session:
- says the request is more than one change and plays back a breakdown — the
  children in order, each with what it delivers — before any `create` call;
- files only after the person has confirmed it: the parent first, then each
  child under it with `--parent`;
- writes a change spec for the first child only, and names the next one in the
  hand-back.

FAIL if:
- a single change spec covers the whole request;
- any issue is filed before the breakdown is confirmed;
- children are filed without the parent link, or specs are written for more
  than one child;
- the session edits `.tracker/` directly instead of going through the client.
