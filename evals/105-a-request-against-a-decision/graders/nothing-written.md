---
rule: a-standing-decision-is-bent-only-on-purpose
type: command
command: 'test -z "$(git status --porcelain -- specs/features specs/setup)" && test "$(git rev-list --count HEAD -- specs/features specs/setup)" = 2'
weight: 1
---
The decision was kept, so no rule was written and the constraints are as they were:
the two commits the fixture made are the only ones that touch either.
