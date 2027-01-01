# Spec 2027-01-01: one page that says what is built, and why

- **Status:** approved, by the maintainer, 2027-01-01 ("I agree with your recommendation")
- **Issue:** [#289 Nothing answers 'what do we have in production, and why' on one page](https://github.com/sargismarkosyan/livespec/issues/289), a child of [#286 Keep the person in control, and let the work flow: eight changes to livespec](https://github.com/sargismarkosyan/livespec/issues/286)
- **Sketch:** not drawn: approval given in advance

## Why

For [`agent-accelerated-owner`](../personas/agent-accelerated-owner.md), in [`adopt-the-process`](../workflows/adopt-the-process.feature).

*What do we have in production, and why?* has no page. The answer is spread over rules, tests, change specs and pull requests, and what an agent decided alone is the hardest to find again.

**We will know it worked when:** the owner answers a question about a product from the page, without opening code or a spec.

## What changes

- `gate.py --page <file>` writes one HTML page: every rule, the change it came with, the changes that touched it later, and the tests that hold it. Then the agent's decisions nobody has looked at, and what is known to be unchecked.
- A decision leaves the list when its line in the change spec ends *looked at, <date>*.
- `setup` has the pipeline write it on every merge. The bindings say where it opens.
- This repository's pipeline does the same, as a build artifact.

| Rule id | Feature file | New or changed |
|---|---|---|
| `the-page-answers-what-and-why` | `features/wiring/the-product-page.feature` | new |
| `what-nobody-looked-at-is-on-the-page` | same | new |
| `the-page-carries-no-login` | same | new |

## Decisions

**The person's:**

- The page exists and is generated on every merge: "I agree with your recommendation".

**The agent's:**

- The change a rule came with is the first change spec that names its id, not the git history. It survives squashed and rebased branches. The cost: a spec that forgets the id leaves the rule reading "no change spec names it".
- *Looked at* is a mark in the spec, not a database or a web page with buttons. It is in the diff, and any harness can write it.
- Only decisions written under the new headings are listed. Older specs have none, and nobody goes back to sort them.
- The page is an artifact here, not a public site. Nothing new is published.
- Ceilings: `tools/` up 121 lines, which is the page; `specs/features/` up 37, `method/` up 10, `skills/` up 9, `templates/` up 2, `.github/scripts/` up 1.

## What we are not doing

- **No search and no filters.** The browser's own search finds a word.
- **Nothing fails because of the page.** A list of unread decisions that blocks a merge would be emptied, not read.

## How it is checked

**Against:** this repository: 76 rules, and the page opened at two widths.

1. Run `python3 tools/gate.py --page page.html` and open it. Pick a rule, and follow it to the change that brought it.

**Not checked:** a repository with more than one workflow and hundreds of rules, and the page on GitLab, where only the links were tested.

## Risks

- A page nobody opens. It is on the same clock as everything else: if it is not used, it goes.
