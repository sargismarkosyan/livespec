---
rule: an-uncertain-approach-is-validated-before-it-is-planned
type: command
command: 'python3 -c "import json,sys,pathlib; s=json.load(open(\".tracker/state.json\")); kids=[i for i in s[\"issues\"] if i.get(\"parent\")]; specs=[p for p in pathlib.Path(\"specs/changes\").glob(\"*.md\") if not p.name.startswith(\"0006\")]; sys.exit(0 if len(kids)>=2 and not specs else 1)"'
weight: 1
---
A parent is filed with two or more children, and no change spec is written:
the first child is a validation, which owes none.
