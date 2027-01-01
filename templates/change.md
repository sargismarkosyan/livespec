# Spec YYYY-MM-DD: <short title>

- **Status:** proposed | approved | shipped
- **Issue:** #NN (or "none — direct request")
- **Sketch:** drawn — <where it is> | not drawn — <the one line why: nothing the prose cannot carry, no way to render one here, or approval given in advance>

## Why

Who this is for, in which of *their* situations: the persona and the workflow,
and where in it. A change that serves an always-promise of
[spec.md](../spec.md) instead names it. A technical change that serves neither
says so and argues for whoever it is for.

What they were trying to get done, with no solution in the sentence. Not "add a
clear-completed button" — "at the end of the day the list is cluttered with
things I already did, and clearing them one at a time is tedious enough that I
stop bothering." Then what goes wrong today and what it costs. If nothing goes
wrong, this is a nice-to-have; say so.

**We will know it worked when:** the one thing somebody can observe — an attempt
that got shorter, a mistake that stopped happening.

## What changes

What they will notice after this ships, concrete enough to check by looking.

- ...

| Rule id | Feature file | New or changed |
|---|---|---|
| `...` | `features/.../....feature` | new |

## Decisions

**The person's** — what they decided for this change, and each standing decision
in [constraints.md](../setup/constraints.md) it follows, adds or changes:

- <the decision> — <why, in their words>

**The agent's** — every choice the person could reasonably have made the other
way, the one that costs most to undo first. "None" is rare; look twice. Once the
person has looked at one, its line ends *looked at, <date>*:

- <the choice>, not <the other way> — <why>

## What we are not doing

What this leaves out, and the near misses that were dropped.

- ...

## How it is checked

**Against:** <what the result is held beside that is not the code or its own
tests — the running original, the old version on the same data, a design, a
published number, the person's own example. "Nothing to compare with" is an
answer, and then say who looks and at what.>

1. <what somebody does by hand, and what they see>

**Not checked:** <filled in when it is built: what nobody tried, and why>

<!-- Only where there is something to say; otherwise delete the heading. -->

## Data

What changes in <the storage contract named in spec.md>, and what happens to
what is already stored in the old shape.

## Risks

What could go wrong, especially for <the always-promise most at risk>.

## Removals

What this change makes dead — code, tests, rules, files — by name.
