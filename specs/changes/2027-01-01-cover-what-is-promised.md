# Spec 2027-01-01: new code is reached by a rule

- **Status:** approved, by the maintainer, 2027-01-01 ("I agree with your recommendation")
- **Issue:** [#278 The coverage reached by behaviour tests alone is gated at 100%, not only reported](https://github.com/sargismarkosyan/livespec/issues/278), a child of [#286 Keep the person in control, and let the work flow: eight changes to livespec](https://github.com/sargismarkosyan/livespec/issues/286)
- **Sketch:** not drawn: approval given in advance

## Why

For [`agent-accelerated-owner`](../personas/agent-accelerated-owner.md), in [`adopt-the-process`](../workflows/adopt-the-process.feature).

A repository can have 100% coverage while its rules reach only half of the product. Unit tests fill the rest, so the gate stays green. The number that showed it was only reported, and nobody acts on a number that never fails.

**We will know it worked when:** a pull request with code nobody asked for fails, and says which lines.

## What changes

- The gate measures coverage a second time, over the tests that name a rule. A line or branch the change adds that they do not reach fails, by file and line.
- Old code is counted. The share the rules reach has a number in `gate.json` that goes up and never down. 100 asks it of everything from the first day.
- The two ways out are the rule the code keeps, with its test, or deleting the code.
- The reader who did not write the change refuses a rule that only describes code, and `refine-spec` asks the same when the rule is written.
- `wiring:rule-bound-measure` becomes `gate:rule-bound-coverage`.

| Rule id | Feature file | New or changed |
|---|---|---|
| `new-code-keeps-a-rule` | `features/wiring/what-is-promised.feature` | new |
| `the-promised-share-only-goes-up` | same | new |
| `a-measure-of-nothing-is-refused` | same | new |

## Decisions

**The person's:**

- The measure fails the build: "the spec-bound number must be 100% and gated", 2026-12-16.
- New code first, and a project may choose 100% from the first day: "I agree with your recommendation".

**The agent's:**

- It reads lcov only. Most coverage tools write it, and one format is one parser. The cost: a tool that writes only another format needs a converter, or that format is added here later.
- New means new or moved since the commit the branch left from, and files git does not know yet count. So the gate says the same before and after the commit.
- It cannot see the main branch in a shallow checkout. Then it fails and says how to fetch the history, rather than passing.
- A changed file the coverage report leaves out is named and does not fail. An exclusion in the tool's config looks the same from here.
- Workflow walkthroughs count like behaviour tests, as they do today.
- A higher number is offered, not demanded, when the share goes up.
- Ceilings: `tools/` up 134 lines, which is the gate; `specs/features/` up 42, `method/` up 17, `skills/` up 7, `.github/scripts/` up 1.

## What we are not doing

- **No script that judges whether a rule is a real promise.** None can. A reader does.
- **Not wired in this repository.** It measures no coverage, and that stands.

## How it is checked

**Against:** two small repositories, one measured by Node's own coverage and one by Python's `coverage`. In both, a function nobody asked for failed with its lines.

1. In a repository with `promised` in `gate.json`, add a function with only a unit test and run `gate.py`. It names the lines.

**Not checked:** a real product, a monorepo with two languages, a pipeline on GitLab, and how long the second test run takes on a large suite.

## Risks

- Rules written only to get past the gate. The reader is the one thing in the way of that, and it is not a gate.
- The second run costs time. A slow suite feels it on every push.

## Removals

- `wiring:rule-bound-measure`, and the sentence that the measure is never in a threshold.
