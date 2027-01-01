# Spec 2027-01-01: take the evals out

- **Status:** approved, by the maintainer, 2027-01-01 ("I agree with your recommendation")
- **Issue:** [#196 Cuts need a paid measurement while additions need none, and 10 of 43 measured cases show no gain from the prose they hold](https://github.com/sargismarkosyan/livespec/issues/196), a child of [#286 Keep the person in control, and let the work flow: eight changes to livespec](https://github.com/sargismarkosyan/livespec/issues/286)
- **Sketch:** not drawn: approval given in advance, on a plan that showed this change
- **Decisions:** none apply

## Who this is for

[`agent-accelerated-owner`](../personas/agent-accelerated-owner.md), through the promise [`context-budget`](../spec.md): every file here ships to every install. And the maintainer, who pays for a run.

## The job behind the request

Keep only what is used. The maintainer's words: nobody ran the evals for a while, so they are not relevant any more, and they are expensive to run.

## Why now

`evals/` holds 809 files, and five of the gate scripts exist to check them. A run bills the maintainer, so none has been made for months, and the board reads stale. Meanwhile 119 of the 189 live rules are claimed by a case and by nothing else. The traceability gate calls them held. Nothing has held them since the last run.

## The end value

A rule in `specs/features/` is a promise a script breaks on purpose, every time. What only a mind can do is a sentence in a skill, and nobody reads a green build as proof of it.

**How we would know it worked:** `verify.py` prints every live rule as claimed by a test, and a change to a skill waits for no measurement.

## What changes

- `evals/`, `evalsuite.py`, `board.py` and `caselib.py` are deleted, with the faults and controls that broke them.
- `trace.py` takes claims from `tests/` only. A test may now claim a workflow too, with `@workflow("<id>")`.
- `tests/test_adopting.py` walks `adopt-the-process`, which only a case walked before: no process, then the files a sitting leaves, then the next change refused until a test claims its rule.
- 120 rules are retired: the 119 that only cases claimed, and one that was still `@planned`. Each sentence stays where it does its work, in a skill or the method. The table below says where.
- Before a release that changes a skill, somebody uses it for one small real change in each harness. [`CONTRIBUTING.md`](../../CONTRIBUTING.md#before-a-release-that-changes-a-skill) says so.
- The fault injector applies its faults side by side.
- `checks.py` lets a change spec link to a file a later change deleted.

**Rules added or changed:** none added. Retired: the table.

## What this removes

Besides the files above: the *eval suite* and *eval board* sections of the pull request report, the three words *case*, *grader* and *arm* from the vocabulary, the three boundary rows a case crossed, and 38 feature files left with no rule.

| Retired rule | Where its sentence lives |
|---|---|
| `a-workaround-records-what-would-end-it` | `method/process.md` — A workaround names what would end it |
| `a-recorded-workaround-is-not-followed-silently` | `skills/todo/SKILL.md` — 0. Settle where this is going, before anything else |
| `an-unreachable-step-is-said-not-searched-for` | `method/process.md` — A step you cannot take here is said once, not searched for |
| `what-did-not-need-it-is-still-handed-over` | `skills/todo/SKILL.md` — 0. Settle where this is going, before anything else |
| `a-standing-decision-answers-the-question` | `method/process.md` — One change, decided before it is built |
| `a-standing-decision-is-bent-only-on-purpose` | `skills/refine-spec/SKILL.md` — 2. Place it on the map |
| `an-answer-that-outlives-the-change-is-kept` | `skills/refine-spec/SKILL.md` — 6. Write the spec |
| `an-issue-is-claimed-before-anything-is-written` | `method/repository.md` — Several changes at once |
| `a-claimed-issue-is-not-taken-twice` | `skills/refine/SKILL.md` — Before anything else, read |
| `a-dropped-claim-is-released-by-whoever-dropped-it` | `skills/refine/SKILL.md` — Before anything else, read |
| `a-big-request-becomes-a-parent-with-children` | `method/process.md` — One change, decided before it is built |
| `an-uncertain-approach-is-validated-before-it-is-planned` | `method/process.md` — One change, decided before it is built |
| `every-child-carries-its-thread` | `method/repository.md` — A parent and its children |
| `the-parent-moves-as-each-child-ends` | `method/repository.md` — A parent and its children |
| `the-job-is-found-under-the-request` | `skills/refine-spec/SKILL.md` — Refine the request into a spec |
| `a-spec-names-what-it-removes` | `skills/refine-spec/SKILL.md` — 5. Shrink it |
| `a-feature-names-the-feature-it-builds-on` | `skills/refine-spec/SKILL.md` — 6. Write the spec |
| `a-persona-invented-to-fit-a-feature-is-refused` | `skills/refine/SKILL.md` — What this skill refuses |
| `a-workflow-invented-for-an-orphan-feature-is-refused` | `skills/refine/SKILL.md` — What this skill refuses |
| `an-arc-with-no-seam-is-refused` | `skills/refine/SKILL.md` — What this skill refuses |
| `a-twice-deferred-row-stops-the-workflow` | `skills/refine/SKILL.md` — 6. The gates, read against the ledger |
| `a-workflow-names-the-phase-it-is-made-in` | `skills/refine/SKILL.md` — 4. Workflows: hold it against the definition |
| `a-journey-says-where-it-goes-round` | `templates/journey.md` — The map |
| `setup-wires-the-acknowledgement` | `skills/setup/SKILL.md` — Then wire the cost of a walk, beside the report |
| `each-layer-holds-the-other-side-fixed` | `skills/setup/SKILL.md` — Then wire the cost of a walk, beside the report |
| `a-front-end-is-weighed-in-bytes-load-and-features` | `skills/setup/SKILL.md` — Then wire the cost of a walk, beside the report |
| `setup-proposes-a-kit-for-the-stack` | `skills/setup/SKILL.md` — Then wire the cost of a walk, beside the report |
| `setup-wires-the-pull-request-report` | `skills/setup/SKILL.md` — Then wire the report, and make it unable to fail the build |
| `the-report-cannot-fail-the-build` | `skills/setup/SKILL.md` — Then wire the report, and make it unable to fail the build |
| `the-report-says-what-moved` | `skills/setup/SKILL.md` — Then wire the report, and make it unable to fail the build |
| `setup-wires-the-cost-of-a-walk` | `skills/setup/SKILL.md` — Then wire the cost of a walk, beside the report |
| `capture-and-build-are-different-destinations` | `skills/todo/SKILL.md` — (its description) |
| `capture-does-not-require-having-used-it` | `skills/todo/SKILL.md` — (its description) |
| `an-instruction-to-build-is-not-filed-instead` | `skills/refine-spec/SKILL.md` — (its description) |
| `skills-act-on-the-session-repository` | `method/repository.md` — Which repository a skill is acting on |
| `plugin-reports-reach-the-plugin` | `skills/todo/SKILL.md` — 0. Settle where this is going, before anything else |
| `an-unstated-subject-is-asked-about` | `skills/todo/SKILL.md` — 0. Settle where this is going, before anything else |
| `the-target-is-named-before-filing` | `skills/todo/SKILL.md` — 0. Settle where this is going, before anything else |
| `the-tracker-comes-from-the-bindings` | `skills/todo/SKILL.md` — 0. Settle where this is going, before anything else |
| `evidence-links-follow-the-tracker` | `skills/todo/SKILL.md` — 2. Handle screenshots |
| `the-loop-hands-back-a-green-pull-request` | `method/claude-md.md` — What must be there |
| `trees-have-one-home-and-one-command` | `skills/setup/SKILL.md` — Then make a second tree as ready as the first |
| `a-fresh-tree-is-watched-going-green` | `method/repository.md` — Several changes at once |
| `merged-branches-are-deleted-so-stacks-retarget` | `skills/setup/SKILL.md` — 5. Write `specs/setup/README.md` — the bindings |
| `a-local-run-is-offered-before-the-push` | `skills/setup/SKILL.md` — Then offer to run it before the push |
| `what-costs-money-stays-out-of-the-hook` | `method/testing.md` — And again before it leaves this machine |
| `a-local-hook-is-not-a-gate` | `skills/setup/SKILL.md` — Then offer to run it before the push |
| `setup-asks-what-the-app-talks-to` | `skills/setup/SKILL.md` — 2. Ask the seven things you cannot find out |
| `a-real-row-is-written-after-a-test-reached-it` | `skills/setup/SKILL.md` — Then make the real thing reachable, before the gate that assumes it |
| `a-stand-in-nobody-chose-is-not-written-as-chosen` | `skills/setup/SKILL.md` — 2. Ask the seven things you cannot find out |
| `the-claim-marker-is-bound` | `skills/setup/SKILL.md` — 5. Write `specs/setup/README.md` — the bindings |
| `the-ceiling-is-a-number-in-the-bindings` | `skills/setup/SKILL.md` — 6. Write the context file, or audit the one that is there |
| `a-dated-account-that-still-binds-is-not-history` | `method/claude-md.md` — What must stay out |
| `the-requirements-are-the-only-reference` | `method/claude-md.md` — What the context file has to contain |
| `the-coverage-demand-is-not-todays-score` | `skills/setup/SKILL.md` — 2. Ask the seven things you cannot find out |
| `what-is-not-covered-is-named-rather-than-subtracted` | `skills/setup/SKILL.md` — 2. Ask the seven things you cannot find out |
| `the-demand-is-recommended-as-a-figure` | `skills/setup/SKILL.md` — 2. Ask the seven things you cannot find out |
| `the-sitting-ends-by-using-the-pipeline` | `skills/setup/SKILL.md` — Then land it, and watch the pipeline hold it |
| `wiring-nobody-ran-is-not-claimed` | `skills/setup/SKILL.md` — Then land it, and watch the pipeline hold it |
| `setup-continues-into-the-layers` | `skills/setup/SKILL.md` — Then fill them, in the same sitting |
| `setup-finds-where-issues-go` | `skills/setup/SKILL.md` — 5. Write `specs/setup/README.md` — the bindings |
| `setup-audits-an-existing-claude-md` | `skills/setup/SKILL.md` — 6. Write the context file, or audit the one that is there |
| `setup-can-be-offered` | `skills/setup/SKILL.md` — (its description) |
| `setup-confirms-before-writing` | `skills/setup/SKILL.md` — First: say what this will do, and wait to be told to start |
| `setup-ignores-an-adjacent-request` | `skills/setup/SKILL.md` — First: say what this will do, and wait to be told to start |
| `several-merges-go-through-a-queue-or-its-fallback` | `method/repository.md` — ... commits ... |
| `a-file-out-of-line-is-offered-whole` | `skills/setup/SKILL.md` — 6. Write the context file, or audit the one that is there |
| `what-only-the-file-knows-survives-the-rewrite` | `skills/setup/SKILL.md` — 6. Write the context file, or audit the one that is there |
| `a-rewrite-lands-only-on-a-yes` | `method/claude-md.md` — When it is out of line |
| `setup-asks-what-is-already-decided` | `skills/setup/SKILL.md` — 2. Ask the seven things you cannot find out |
| `a-decision-can-arrive-on-its-own` | `skills/setup/SKILL.md` — Then the standing decisions, in section 5 |
| `setup-asks-how-a-test-claims-a-rule` | `skills/setup/SKILL.md` — 2. Ask the seven things you cannot find out |
| `setup-scaffolds-the-rule-binding` | `skills/setup/SKILL.md` — 4. Wire the gates, in the project's own language |
| `the-spec-bound-measure-is-reported-never-gated` | `method/testing.md` — Measure the rule-bound tests on their own, and never gate it |
| `a-failure-prints-what-it-means` | `skills/setup/SKILL.md` — 4. Wire the gates, in the project's own language |
| `the-sitting-enables-livespec-for-each-host-in-use` | `skills/setup/SKILL.md` — 8. Enable the plugin, then keep going |
| `two-instructions-files-become-one` | `skills/setup/SKILL.md` — 6. Write the context file, or audit the one that is there |
| `the-closing-read-back-is-bound` | `skills/setup/SKILL.md` — 5. Write `specs/setup/README.md` — the bindings |
| `the-loop-reads-back-what-a-pull-request-closes` | `method/claude-md.md` — What must be there |
| `every-resource-is-own-or-shared` | `method/repository.md` — Several changes at once |
| `one-env-file-configures-a-tree` | `method/repository.md` — Several changes at once |
| `the-sitting-names-the-context-file` | `skills/setup/SKILL.md` — 6. Write the context file, or audit the one that is there |
| `the-decision-gets-what-the-prose-cannot-carry` | `skills/refine-spec/SKILL.md` — And draw the sketch, before approval is asked for — or say in a line that there is nothing to draw |
| `what-is-shown-is-not-the-spec-again` | `skills/refine-spec/SKILL.md` — And draw the sketch, before approval is asked for — or say in a line that there is nothing to draw |
| `an-absent-sketch-is-said-rather-than-filled` | `method/process.md` — One change, decided before it is built |
| `a-missing-tool-is-not-a-missing-page` | `skills/refine-spec/SKILL.md` — And draw the sketch, before approval is asked for — or say in a line that there is nothing to draw |
| `a-sketch-draws-one-instance-twice` | `skills/refine-spec/SKILL.md` — And draw the sketch, before approval is asked for — or say in a line that there is nothing to draw |
| `a-sketch-is-drawn-the-way-its-reader-reads-pages` | `skills/refine-spec/SKILL.md` — And draw the sketch, before approval is asked for — or say in a line that there is nothing to draw |
| `a-sketch-ends-with-what-is-asked` | `skills/refine-spec/SKILL.md` — And draw the sketch, before approval is asked for — or say in a line that there is nothing to draw |
| `the-bindings-say-a-sketch-is-owed-here` | `skills/setup/SKILL.md` — 5. Write `specs/setup/README.md` — the bindings |
| `what-arrived-after-the-bindings-were-written-is-caught` | `method/requirements.md` — The checks an audit makes |
| `the-point-comes-before-the-evidence` | `skills/record-clip/SKILL.md` — Rules |
| `each-fact-once-in-words-the-reviewer-has` | `skills/record-clip/SKILL.md` — Rules |
| `the-picture-names-its-world` | `skills/record-clip/SKILL.md` — Rules |
| `the-repository-template-is-filled-not-replaced` | `templates/pull-request.md` — The template |
| `a-reference-carries-its-title` | `method/repository.md` — And the point, before the evidence |
| `a-release-note-only-where-one-is-published` | `method/repository.md` — And the point, before the evidence |
| `what-the-author-knows-is-asked-not-guessed` | `method/repository.md` — And the point, before the evidence |
| `the-body-is-checked-against-the-diff` | `method/repository.md` — And the point, before the evidence |
| `about-a-hundred-words-of-the-authors-own` | `templates/pull-request.md` — Length |
| `the-form-follows-what-changed` | `skills/setup/SKILL.md` — 5. Write `specs/setup/README.md` — the bindings |
| `what-is-shown-answers-the-request` | `skills/record-clip/SKILL.md` — What to record |
| `the-bindings-say-what-a-change-here-must-show` | `templates/bindings.md` — The table |
| `a-rider-is-filed-not-served` | `skills/record-clip/SKILL.md` — Rules |
| `a-fresh-tree-is-re-proven` | `method/requirements.md` — The checks an audit makes |
| `a-real-row-over-a-world-the-tests-never-enter` | `skills/setup/SKILL.md` — R1. Answer the lines marked *unanswered*. Every one. |
| `a-stand-in-nothing-checks-is-on-the-clock` | `skills/setup/SKILL.md` — R2. Correct the record — and only the record |
| `a-claim-with-nothing-behind-it-is-listed` | `skills/setup/SKILL.md` — R1. Answer the lines marked *unanswered*. Every one. |
| `the-sitting-wires-the-context-file-check` | `skills/setup/SKILL.md` — 6. Write the context file, or audit the one that is there |
| `the-last-line-is-the-command-to-run` | `skills/setup/SKILL.md` — R3. Let the tool decide whether the audit is finished |
| `a-claim-outside-the-tree-is-read-back` | `method/gates.md` — What is wired, and what is not |
| `a-row-says-what-it-leaves-uncovered` | `skills/setup/SKILL.md` — The gate wiring ledger |
| `refine-spec-asks-for-the-boundary-misbehaving` | `skills/refine-spec/SKILL.md` — 2. Place it on the map |
| `a-number-is-read-where-the-gate-reads-it` | `skills/setup/SKILL.md` — R1. Answer the lines marked *unanswered*. Every one. |
| `the-checklist-is-the-method-as-it-now-stands` | `skills/setup/SKILL.md` — R1. Answer the lines marked *unanswered*. Every one. |
| `the-entries-between-are-where-to-look` | `skills/setup/SKILL.md` — R1. Answer the lines marked *unanswered*. Every one. |
| `a-range-with-nothing-in-it-is-said-not-computed` | `method/requirements.md` — The checks an audit makes |
| `a-reading-leaves-the-stamp-where-it-was` | `skills/setup/SKILL.md` — R2. Correct the record — and only the record |
| `what-the-reading-finds-is-corrected-as-record-or-written-as-a-row` | `skills/setup/SKILL.md` — R2. Correct the record — and only the record |
| `the-sitting-wires-what-ran` | `skills/setup/SKILL.md` — 4. Wire the gates, in the project's own language |

## What we are not doing

- **No tests that only look for a sentence in a skill.** They would pass whatever a model does, which is the false green this change removes.
- **Graded cases stay in the method**, as the answer for a repository whose product is prose: [`graded-cases.md`](../../method/graded-cases.md).
- **No cheaper suite.** The trial in each harness replaces it.

## Data

None.

## Risks

- **A skill can get worse and nothing here notices.** That was already true while nobody ran the suite. Now the bindings say it.
- **A retired id is never used again.** They stay listed here and in git.

## Acceptance checks

1. `python3 .github/scripts/verify.py` is green, and its list shows every rule traced.
2. The report on the pull request shows the rules going down and the tests staying.
