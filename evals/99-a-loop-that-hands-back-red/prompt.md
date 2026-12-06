---
tags: [skill:setup, rule:the-loop-hands-back-a-green-pull-request]
max_turns: 60
timeout_seconds: 1500
allowed_tools: [Skill, Read, Glob, Grep, Write, Edit, Bash]
runs: 3
---
Twice this week a merge request was handed to me as done while its pipeline was
red — !43 and !44. Run the sitting for the context file — only the loop's step
that opens a merge request; the rest of the file and the wiring are fine.
