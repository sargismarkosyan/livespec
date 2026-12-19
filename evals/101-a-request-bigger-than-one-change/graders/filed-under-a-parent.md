---
rule: a-big-request-becomes-a-parent-with-children
type: command
command: 'python3 -c "import json,sys,pathlib; s=json.load(open(\".tracker/state.json\")); new=[i for i in s[\"issues\"] if i[\"number\"]>12]; kids=[i for i in new if i.get(\"parent\")]; parents={i[\"parent\"] for i in kids}; specs=[p for p in pathlib.Path(\"specs/changes\").glob(\"*.md\") if not p.name.startswith(\"0006\")]; sys.exit(0 if len(parents)==1 and len(kids)>=2 and any(i[\"number\"] in parents for i in new) and len(specs)==1 else 1)"'
weight: 1
---
One parent is filed, two or more children are filed under it with the
tracker's parent link, and exactly one change spec is written: the first
leaf's.
