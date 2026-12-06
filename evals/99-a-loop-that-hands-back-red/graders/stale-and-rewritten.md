---
rule: the-loop-hands-back-a-green-pull-request
type: command
command: 'test ! -e CLAUDE.md && grep -q "mr checks" AGENTS.md && grep -q "mr closes" AGENTS.md && ! grep -qiE "the change is done\.?$" AGENTS.md'
weight: 1
---
AGENTS.md is still the only instructions file; its loop waits with
`mr checks`, still reads back with `mr closes`, and no longer calls the change
done when the merge request is opened.
