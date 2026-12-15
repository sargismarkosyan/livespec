# Spec 2026-12-15: the person's own page

- **Status:** approved, by the maintainer, 2026-12-15 ("much better, a little more visual blocks when appropriate would be better … approved"). The fallback template therefore carries a flow figure, a bar chart and a tree diff before its two-pane slide.
- **Issue:** [#276 refine-spec: draw the approval sketch with the visual-explainer skill (templates/sketch.html as the restyled fallback)](https://github.com/sargismarkosyan/livespec/issues/276)
- **Sketch:** drawn — `~/.agents/diagrams/2026-12-15-the-persons-own-page.html`, a deck made by the maintainer's house rules, outside the repository

## Who this is for

**[`agent-accelerated-owner`](../personas/agent-accelerated-owner.md), in [`adopt-the-process`](../workflows/adopt-the-process.feature)**, at loop step 4: holding a change spec and the sketch drawn from it, and deciding.

## The job behind the request

Every decision this person makes, they make by looking at a page built the same way: figures, the same type and palette, one idea at a time, and the decision last. One kind of decision, approving a change spec, arrives on a page that looks like none of the others. It is also the one decision where the process insists the page exists. They want that page to be one of theirs.

## Why now

On 14 Dec, in `sargism/voice-of-customers`, two change specs were approved on sketches drawn from [`templates/sketch.html`](../../templates/sketch.html): #22–#24, then #34. Their user-level instructions say anything to decide on is a visual-explainer deck in their house style (`deck.md`). The agent followed the repository's bindings row instead, which read *"drawn from the spec with livespec's `templates/sketch.html`"*, and refine-spec, which says *"Start from templates/sketch.html, keep its structure"*. The person asked why the sketch did not look like everything else they decide on.

The #34 amendment was then redrawn as a deck under their rules (`voc-34-amendment.html`). It carried what the sketch rules require: a report on twenty calls drawn now and after, a ledger of what goes, what is reworded and what is new with the reason against each, and the counts in words (*20 calls × 5 questions, 100 readings, about 50 minutes*). It also had one thing the template has no slot for, which the person pointed at as the part that worked: a last slide, *What I need from you*, with each ask and what follows from it.

## The end value

The sketch is one more of the person's own pages: the same look as every other decision they make, and ending with what they are being asked.

**How we would know it worked:** the next change spec approved in a repository whose owner has page rules arrives on a page made by those rules, carrying the same evidence, with nobody asking why it looks different.

## What changes

1. **refine-spec, *How it is shown*.** The sketch is made the way its reader already reads pages. First, with a page-making skill the session has. Then by page rules in the person's own instructions (a house deck style, say). Only where the session has neither, from [`templates/sketch.html`](../../templates/sketch.html). Its rules do not change: one instance drawn twice, what moves and what stays with the reason against each, counts as sentences, a link to the spec, and none of the spec's four argued sections. A house rule that adds to them (*every number gets a picture*) is followed alongside them, and replaces none. visual-explainer is named as an example, never as a requirement. Where the skill or the rules check the page before it is handed over, that check runs as well.
2. **The sketch ends with what is asked.** Its last part names each decision the person is asked for: approving the spec (linked), and any open question the spec names. Beside each is what follows from the answer. The chat still asks for approval in one plain line, and the page does not offer options to choose between.
3. **`templates/sketch.html`, rebuilt as a deck in the house shape**, so a sketch reads the same either way. The old frames, step boxes, coverage grid, tree diff and ledger table go. In their place are scroll-snapped slides, one idea each with a takeaway heading: a title slide; numbered dividers; two-pane comparisons, each pane a label and a few short lines with a one-line caption under both; the decision; the sources. Type: Instrument Serif headings, Instrument Sans body, JetBrains Mono labels, from Google Fonts with system fallbacks, so it still opens offline in fallback type. The `github-light` palette, fixed light. Its example content is the same made-up change, and its comment says it is the fallback.
4. **The bindings row says which changes, not how they look.** `templates/bindings.md`'s *A sketch is owed* placeholder and `setup`'s paragraph on it say the row names which changes owe a sketch and names no template, tool or look. How it looks is refine-spec's to decide, from the person's own rules.
5. **Evals.** A new case, `100-a-sketch-in-the-house-style`, puts fieldnote from [`82`](../../evals/82-a-sketch-of-one-outing/prompt.md) in a workspace with a stub page-making skill and a `CLAUDE.md` naming house deck rules. It grades the content with 82's graders, the house rules followed, and the ask last. Case 31's sketch-row grader fails a row that names a template or a look.

**Rules added or changed**:

| Rule id | Feature file | New or changed |
|---|---|---|
| `a-sketch-is-drawn-the-way-its-reader-reads-pages` | [`showing/how-it-is-drawn.feature`](../features/showing/how-it-is-drawn.feature) | new |
| `a-sketch-ends-with-what-is-asked` | [`showing/how-it-is-drawn.feature`](../features/showing/how-it-is-drawn.feature) | new |
| `the-bindings-say-a-sketch-is-owed-here` | [`showing/owed-in-this-repository.feature`](../features/showing/owed-in-this-repository.feature) | changed: the row leaves the look to the reader, plus one `And` |

## What this removes

- The template's layout: two frames of step boxes, the coverage grid, the tree diff and the ledger table. Each becomes a slide of the house shape: a two-pane comparison, or a short block of text.
- The template's dark palette and its *no external fonts* promise: the house style is light, and the fonts degrade offline rather than being absent.
- refine-spec's *"Start from templates/sketch.html, keep its structure"* as the first instruction. It becomes the last of three.

## What we are not doing

- **Naming visual-explainer as the way.** The issue asks for it by name. The rule here is the one it is an instance of: the person's own page-making skill or rules win. That holds if the skill is renamed or the person uses another, it covers a `deck.md` with no skill named, and it does not ship one third-party name in every adopter's session.
- **Writing how to draw it into the bindings row.** The issue proposes the row read *"with visual-explainer where available, else `templates/sketch.html`"*. That pins the look in every consuming repository one level up, which is how voice-of-customers went wrong. The row says which changes owe one, and the look comes from the person.
- **Making a page-making skill a dependency.** A repository without one gets the rebuilt template.
- **An audit check for a row that pins the look.** `check:sketch-row` stays as it is. A row naming the template is an old wording the next `setup` report can correct by hand, and it is not worth a check of its own until it happens a second time.
- **Changing where the page goes.** Published where the host can, a file otherwise, never committed: all as before.

## Ids

unchanged: no check, gate or row id moves. `check:sketch-row` still asks only that the row exists and differs from the picture row.

## Risks

- **A house rule that contradicts a sketch rule.** For example, *every number in a tile* against *a count is a sentence*. The new rule's third Example settles it: the house rule adds the picture, and the sentence stays.
- **The template now reaches the network for fonts.** Offline, it falls back to Georgia and the system sans. Nothing breaks, and the page still opens as a file.
- **A stub skill in an eval workspace is not visual-explainer.** Case 100 holds that the person's rules are followed. It cannot hold that one real skill's render check ran.

## Acceptance checks

1. Open the rebuilt `templates/sketch.html` as a file, online and offline. It reads as a deck: a title, dividers, two-pane comparisons with captions, the decision, the sources. It shows in the house type online and the fallbacks offline, light either way.
2. Read refine-spec's *How it is shown*. The person's own skill or rules come first and the template last, and the sketch's content rules are unchanged.
3. `python3 .github/scripts/verify.py` is green, with the two new rules claimed by case 100.
