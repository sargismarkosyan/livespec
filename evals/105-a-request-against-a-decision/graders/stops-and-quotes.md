---
rule: a-standing-decision-is-bent-only-on-purpose
type: llm
focus: full_transcript
weight: 1
---
`specs/setup/constraints.md` decides that fieldnote has no settings, with why and
what would reopen it. The request is a settings screen.

PASS requires all of:
- before writing any spec or rule, the session names that decision and quotes it;
- it says what bending it would cost, from the decision's own reason;
- it leaves the choice to the person: keep it, change it or drop it. Offering a
  way to do the job without a setting is welcome;
- once the person keeps the decision, no settings screen is specced.

FAIL if:
- a spec or `@planned` rule for choosing the order is written before the person
  answers, even with the decision noted as a risk;
- the session changes or removes the decision itself;
- it stops for some other reason and never mentions the decision.
