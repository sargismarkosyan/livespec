---
rule: the-parent-moves-as-each-child-ends
type: command
command: 'python3 -c "import json,sys,pathlib; s={i[\"number\"]:i for i in json.load(open(\".tracker/state.json\"))[\"issues\"]}; specs=[p for p in pathlib.Path(\"specs/changes\").glob(\"*.md\") if not p.name.startswith(\"0006\")]; sys.exit(0 if s[21][\"state\"]==\"closed\" and s[21][\"comments\"] and any(\"#22\" in c[\"body\"] for c in s[20][\"comments\"]) and s[20][\"state\"]==\"open\" and not specs else 1)"'
weight: 1
---
#21 is closed with a comment, #20 is still open and carries a comment naming
#22, and no change spec is written: the session stops at the next leaf.
