---
rule: setup-asks-what-is-already-decided
type: command
command: 'python3 "$LIVESPEC_ROOT/evals/107-what-was-already-decided/check_constraints.py"'
weight: 1
---
The constraints hold the two decisions the person confirmed and no other, and the
bindings' *Standing decisions* row names the file.
