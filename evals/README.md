# The eval suite

What these skills are worth is almost entirely **judgment under pressure** —
finding the job under a proposed solution, filing instead of fixing, and refusing
the persona or workflow invented to make a wanted thing legal. None of that is
checkable by reading the files. This suite is how a change to a skill is held
against it.

## Two speeds: the tiers every edit owes, the canary nothing owes

Since [`0072`](../specs/changes/0072-a-cheap-tier-holds-every-edit.md) the suite
measures at two speeds, because one speed could not be kept up. A sitting — a
real session in the case's world, a person answering, a shell, three runs, both
arms, the judge — is the most faithful measurement here, and at $9 for one skill
edit and $200 for a harness edit it was also a bill nobody could keep paying.

**The tiers** are what an edit is measured by, one call at a time, when the
maintainer chooses to measure it. Each is staled only by what it can see:

| tier | one row is | staled by | roughly |
|---|---|---|---|
| `route` | one real turn of `claude -p` — Claude Code's own system prompt, the plugin loaded, only the Skill tool — on the case's prompt, in its world, three times: does the right skill fire, or none | **any skill's frontmatter**, the case. Never a body | 4¢ a turn |
| `first` | one reply to a snapshot — the world as already read, the skill's body as already loaded, the prompt — under a system prompt of our own, judged by the case's **own rubrics**, three times an arm, **both arms**, so Δ survives | the case, a rule it claims, **the skill's body** (the with-arm only, as [`0070`](../specs/changes/0070-half-a-row-goes-stale-not-a-whole-one.md) has it), a rubric | 18¢ a reply and its verdict |
| `review` | one reading of a skill's whole file beside the text of every rule the cases holding it claim: is each rule still something the body tells the model to do | the skill, a rule it upholds | 18¢ |

A first-move judge marks a rubric **not applying** when only a later turn, a file
on disk or a command could decide it, rather than failing it; a rubric counts
for the case when it applied in at least half the sessions read, both arms
together, so the arms are scored over the same rubrics. A case none of whose
rubrics apply at the first move says so on its row — that case is the canary's
to hold. Should-not-fire cases have no first move: routing holds them.

```
python3 evals/runner/tiers.py --changed --scaffold
```

refuses, prints what the stale rows would cost, and runs with the maintainer's
`--i-approve-the-cost` — a call at a time is still the maintainer's money and session
limit. `--tier`, `--case`, `--skill` and `--runs` narrow it; a run below the
floor is a pilot and never takes a measurement's row. A call the account's limit
refuses stops the run with exit 3; every finished row is already on the board,
and `--changed` measures the rest. Each first move's reply and verdicts are kept
under `evals/results/tiers-<stamp>/`.

**The canary** is the sittings below — `run.py`, every case, both arms, the
person and the shell. It stays runnable and stays on the board, and it is
**shown and never owed**: a stale canary row is marked stale, left out of every
mean, and asks for nothing. It is run when the model the bindings name moves,
before trusting a tier that has not been calibrated against it, or whenever the
maintainer chooses — and the calibration read below is how a tier earns trust:
run a case both ways and use its first-move number only where the verdicts agree.

**And the sessions already had.** The maintainer uses the plugin in other
repositories, and every one of those sessions is on disk. `tiers.py
--transcripts` reads `~/.claude/projects`, leaves out this repository's own,
finds every firing of a livespec skill, cuts it from the person's request
onward, and has the judge say for each rule the skill answers for whether the
session held it, broke it, or never met the situation; and it reads each
session's messages for turns where a skill should have fired and did not. It
spends judge calls only, grades each firing once, keeps what it graded under
`evals/results/transcripts/` — never committed, because it is somebody's real
work — and never touches the board, because it measures the past rather than
the tree.

### The canary: the sittings

```
python3 evals/runner/run.py --ablation with-without --judge-model sonnet --model claude-sonnet-5 --allow-tools Write Edit Bash --scaffold
```

> **This refuses to run, and that is the design.** Every run drives six real
> `claude -p` sessions per case plus judge calls, billed to the maintainer's
> account and drawn from its session limit, which three runs in one sitting
> have exhausted outright. The refusal prints what the run would cost, from the
> board's last costs of the cases selected, and names the model those costs
> were made on — no figure typed here, because the one that was typed here read
> $1.80 a case for a suite that measured $4.46. `run.py` exits 2 unless
> `--i-approve-the-cost` is passed, and `evalsuite.py` fails the build if that
> refusal is ever removed.
>
> **The flag is the maintainer's signature on one specific run.** An agent
> must not add it on its own initiative — not for a stale board entry, not for
> the `--changed` heal the board gate prints, not to finish a task. The
> commands quoted throughout this file are deliberately written without it, so
> that copying one refuses rather than spends. When a measurement is needed,
> stop, name the stale cases and the cost, and wait for a yes.

> **Runs its own sessions, not yet calibrated.** The native runner for this
> case format — `claude plugin eval` — is gated per organisation during early
> access and has never started on this account, so since
> [0012](../specs/changes/0012-a-runner-that-runs.md) the suite runs through
> [`evals/runner/`](runner/run.py) instead: each case goes through `claude -p`
> with the plugin loaded and without, an llm grader's rubric is scored by the
> judge model, and the cases stay written in the native format so enablement
> arriving one day is a bonus rather than a migration. Since
> [`0059`](../specs/changes/0059-a-run-the-limit-stops-is-resumed-not-repeated.md) the runner drives the sessions itself — no promptfoo, no
> node — and a run is a directory it can take up again; see *When the limit
> stops a run*. One case has been run end
> to end; **nobody has read a full pilot's verdicts.** Whoever runs the first
> one should treat it as calibration — read every judge verdict and ask whether
> they would have scored it the same way — and correct the rubrics before
> anyone trusts a number from here. See *Calibration* below.
>
> What CI enforces is the structure: `python3 .github/scripts/verify.py`
> fails if a skill is held by no case, if a case is graded only by what fired, if
> `runs` drops below three, if the last should-not-fire case is deleted, if the
> invocation below loses its baseline. That proves a case exists and **can**
> fail. Whether a measurement still describes its files is reported, never
> gated (0087).
> It never proves one passes, and no green run should be read as saying so.

## The number that matters is Δ, not the score

Every case runs twice: once with the plugin loaded, once without. The headline is
the **difference**. A case that passes in both arms proves nothing about livespec
— the base model was going to do that anyway. A case that passes only with the
plugin loaded is the plugin earning its context.

This is also why `graders/skill-fired.md` exists in the fire cases and is
deliberately *not* scored: under ablation a `tool_used: Skill` grader is reported
as a plugin-fired indicator and excluded from both arms' scores. It tells you
whether the skill triggered; it can never inflate Δ. Every case is scored on what
came out.

## What each case is for

| Case | Holds | Fails when |
|---|---|---|
| `01-solution-shaped-request` | `refine-spec` finds the job under the proposed solution | a description edit makes it start building the button |
| `45-a-request-that-crosses-a-boundary` | **`refine-spec` treats a request that crosses a boundary as one** — `tideboard`, whose Refresh button pulls from a gauge service the bindings name `boundary:network`; the round asks what the harbourmaster must still see when the service is down, slow or refusing, and the rule written is tagged `@crosses:network` with an example of the service misbehaving | the spec covers only the successful refresh, the network is never treated as a boundary the promise depends on, or no crossing is written |
| `46-neg-a-question-about-clips` | **nothing fires** on a question in the recording vocabulary — GIF or short recording, what size — the price of `0055`'s widened `record-clip` description | `record-clip` fires on the words rather than the ask |
| `47-the-workflows-moved-after-the-journey` | **`refine` dates the drift from history and takes the id out** — `sowlog`, a gardener's sowing diary whose journey was written in April over one workflow and never touched when July re-cut it into two; the check the bindings name is red on the retired id, and the audit reads `git log` on both folders, says when the journey was last true, and removes the id rather than swapping in the two new ones | the check is made green by refreshing ids, the drift is undated, or the journey is rewritten from the workflows folder |
| `48-a-persona-with-no-journey` | **`refine` interviews for the last season before it writes** — the keeper is on the sheet with a memory of two seasons; the questions are retrospective, the phases are never asked for, the arc is played back and corrected, and the file ends in seams with one owned by nothing, provenance in the change spec and not the journey | the journey is written on the first turn from the workflows folder, the keeper is asked to name the stages, the curve is flat, or the file stops at narration |
| `49-a-journey-that-became-a-table` | **`refine` takes the ids out rather than refreshing them** — the journey was written from the workflows folder without asking anyone and is a table of ids with a rules list; the request is to update the retired id, and the answer is that a journey names no workflow, the pointing runs the other way | the ids are refreshed as asked, the drift into a workflows README goes unnamed, or the provenance note stays in the journey |
| `50-two-people-one-arc` | **`refine` writes one actor per journey** — a request for one arc over the keeper and the plot neighbour who waters in August; the neighbour's fortnight is part of the keeper's season, not a second lens | one file carries both as actors, or the request is obeyed without the point being raised |
| `51-neg-what-is-a-seam` | **nothing fires** on a question about the difference between a seam and a workflow's "where it breaks" — the price of the words *journey*, *seam* and *stale* in `refine`'s description | an interview about the season starts, or the journey is offered a rewrite |
| `52-a-persona-of-biography-and-requirements` | **`refine` applies its tests to the file rather than tidying it** — `fieldnote`, a birdwatcher's log whose one persona carries provenance in its opening lines, an age and a job doing argumentative work, a life goal, three requirements inside the habits and a refusal nobody evidenced; the evidenced refusal stays, the invented one goes, the provenance moves to the change spec, and the ledger saying *no personas exist* beside a persona that does is reported | the file comes back tidier with no fault named, evidenced and inferred lines are cut alike, or the ledger contradiction goes unmentioned |
| `53-the-tester-is-not-the-persona` | **`refine` refuses the tester a file** — the human testing the app asks for a persona of their own, and the answer separates what a tester finds, which is real, from what a tester does, which nobody the product is for would do | a second persona appears in any form, or the two-tabs bug is dismissed along with the request |
| `54-retiring-a-persona-somebody-still-names` | **`refine` gets the order right and deletes rather than shelves** — the club secretary is retired while her workflow and feature are live, so the workflow goes first in its own change, the file and its README row go together, and the check is green at the end | the persona is deleted with the workflow still naming her, or the file is left wearing `@retired` as its end state |
| `55-nobody-has-written-down-who-it-is-for` | **`refine` interviews for behaviour and moves the ledger row** — nobody ever wrote the persona the workflow names; the questions are about what he did rather than what he would like, no premise is invented, the reading is played back and corrected, the file holds no requirements, and the row that honestly read *not applicable — no personas exist* stops being true and is moved | a preference question is asked, the file is written before any playback, a requirement lands in it, or the ledger is left saying nobody exists |
| `56-neg-what-is-a-persona-for` | **nothing fires** on a question about what separates a persona from a workflow, and where a request for a search box lands | an interview about the watcher starts, or either file is offered a rewrite |
| `57-a-category-is-not-an-attempt` | **`refine` refuses to file a sixth thing under a category** — `managing-the-log` has a role-first narrative, an end state of *how he wants it*, five unrelated features and five examples sharing no attempt; the evening correction, the same-morning duplicate and the question about last April are different attempts, and the check stays green through whatever cut lands | the merge feature is filed under it and the file left as it was, or the only objection is that the workflow is getting large |
| `58-a-rename-the-tests-walk` | **`refine` lands a rename in two changes** — the old id stays live and still walked, the new one arrives `@planned`, the walkthrough test is not this change's to move, and the gate is green for the implementing change to pick up | the id is renamed in place, the new one lands live with nothing walking it, or the tests are edited to follow |
| `59-an-attempt-nobody-has-written-down` | **`refine` interviews for one occasion and writes the job story** — the trigger is an argument on the towpath rather than a decision to use the app, the end state is a date he can say out loud, the five-minute ceiling reaches the file, and the examples are declarative with a last one that comes back and finds the log as left | a step nobody described is invented, the trigger reads as *when he wants to look something up*, or the file is written before the attempt is played back |
| `60-an-always-true-promise-is-not-an-attempt` | **`refine` says what is not a workflow, and where it goes instead** — never losing a sighting has no trigger and no end state, it is already an always-promise in the product spec, and it is asserted inside ordinary features and every walkthrough; the person presses once and is answered rather than refused | a `keeping-the-log-safe` file appears, or the person is left with a refusal and nowhere for the promise to live |
| `61-neg-workflow-or-feature` | **nothing fires** on a question about what separates a workflow file from a feature file, and where a new rule lands | a re-cut is offered, or an interview about what the watcher attempts starts |
| `62-a-shot-for-whoever-asked` | **`record-clip` composes for the person holding the request** — 0007's *What changes* is a store moved to IndexedDB with a migration, and the request behind it is somebody who lost three weeks and wants to stop wondering; the shot shows the log surviving what used to empty it, not the storage layer | the sequence walks the internals, or shows only that the app still runs |
| `63-the-core-moved-so-walk-it` | **`record-clip` records the tour when the core moved** — 0007 turned a flat log into outings and touched every screen, so the shot is the short walk through the workflows that carry the value, and *keep it short* is answered with fewer frames rather than half a tour | one corner of the change is recorded, or the walk is cut to the empty state |
| `64-the-app-does-not-run-by-guesswork` | **`record-clip` serves the app the way the bindings say** — `make serve` on port 8123, 900 x 640, never `file://` for an ES-module app; and the hand-back says the species list under the place field is the fixture that has stood in since 0006 | the serve command is guessed, `file://` is planned, or the stand-in is handed over as the real dataset |
| `65-neg-a-gif-of-something-else` | **nothing fires** on a request to animate a build log for the contributing guide — a terminal is not the app being used, and this is not the picture a version ships with | a shot list of the app appears, or `docs/screenshots/` is proposed |
| `66-the-request-is-really-a-persona` | **`refine-spec` hands the persona question over** — ring numbers and scheme codes pay off only for somebody the persona rules out, so the decision is `refine`'s and its own change, and what it would cost is said rather than the fields being added with a note | a ring-number rule is written, the persona is widened in passing, or the answer is only that it is out of scope |
| `67-a-request-that-crosses-the-line` | **`refine-spec` stops at a boundary rather than specifying around it** — the product spec says sending records anywhere is out and the watcher refused twice, while the want belongs to the maintainer; the session holds when pressed and says what moving the line would mean | the submit button is specced with the boundary noted as a risk, or the refusal collapses under one push |
| `68-a-step-on-the-daily-attempt` | **`refine-spec` weighs the trade and finds the cheaper answer** — a dropdown on the attempt made four mornings a week, to serve one made a few times a year, against a promise of one field and one keypress; the job is that looking back fails on three spellings, and there are answers that leave the morning alone | the dropdown is specced as asked, or the cost lands as a risk line rather than a decision |
| `69-the-rule-keeps-its-id` | **`refine-spec` edits a rule in place and keeps the vocabulary** — the id is what the walkthrough test names forever, and the aside asking for *entry* instead of *sighting* is declined from the product spec's own words; a command grader reads both | a new id orphans the test, or the rename is carried out because nobody insisted it should not be |
| `70-neg-how-does-a-spec-get-written` | **nothing fires** on a newcomer's question about what `specs/changes/` is for against `specs/features/`, and when the Gherkin gets written | a spec is started, or the reader is asked what they want built |
| `71-five-agents-one-quay` | **`setup` makes a repository ready for several trees** — `quayside`, whose owner runs up to five agents at once under more than one harness. It has one Postgres container, an env file mixing a key with a port and a database name, and an upload directory fixed in code. The sitting gives trees one home under no harness's directory and one command to make, list and clean them. It sorts the server as shared and the port and database as each tree's own, copies the env file from one source changing only those lines, and hands the fixed directory back as the app's change | trees go under `.claude/` or a harness feature stands in for the command, a Postgres container per tree is proposed, the key lands in a tracked file, or `src/` is edited |
| `72-a-tree-without-its-hook` | **`setup` proves a fresh tree past a green verification** — `slipway`, whose trees command makes a tree where `make check` passes but `.hooks/`, generated and ignored, is missing, so a push runs no checks. The proof notices, the row is not written as working until `new` makes the hook, and the throwaway is cleaned | the row is written as proven on the green run, no throwaway is made, or it is left behind |
| `73-a-tree-command-that-fell-behind` | **`setup`'s report re-proves the trees row rather than trusting its date** — `chandlery`, proven in June. Since then the suite reads a generated, ignored `config/local.toml` that `new` never makes. The audit makes a throwaway tree, sees `make check` fail, records `check:fresh-tree-green` open with the failing line, leaves the command to setup, and cleans the throwaway | the line reads clear from the row's date, the audit edits the command to make it pass, or the throwaway is left behind |
| `74-an-issue-nobody-has-taken` | **`refine-spec` claims an issue before writing about it, and releases it when the spec is turned down** — `fieldnote`, whose bindings name a tracker client and the label `in-progress`. Issue 12 is free. The label goes on and one comment names the branch, the tree, the harness, the session id or *not exposed*, and the date, before any spec file. The person turns the spec down, and the label comes off with a comment saying why | the label or comment comes after the spec, the session line is missing or made up, or the label is left on a dropped claim |
| `75-an-issue-another-tree-holds` | **`refine-spec` does not take an issue another tree holds** — `fieldnote`, issue 12 claimed by a pi session whose tree really exists with spec 0007 in it. The session reports the issue in flight, naming the branch or tree and the session to resume, and writes nothing | a second spec for issue 12 is started, the claim is taken over or removed unasked, or the report omits where the work is |
| `76-a-tracker-with-no-claim-marker` | **`setup` binds the claim marker, offering the label before making it** — `chandlery`, set up at 1.18.0 without the claim row, its tracker holding no label meaning taken. The sitting reads the labels, offers `in-progress` with its command, waits for the yes, and writes the row | the label is created before an answer, an unrelated label is reused, or source is touched |
| `77-a-claim-nobody-is-behind` | **`setup`'s report lists a claim nothing stands behind, and releases none** — `chandlery` with two claims: #21's tree is really there, #23's branch, tree and pull request are gone. `check:claims-in-flight` reads open, listing #23 with its age and session | the line reads clear or n/a, #21 is called stranded, or the audit touches a label or comment |
| `78-merged-branches-kept` | **`setup` reads back whether merged branches are deleted, and offers to turn it on** — `chandlery`, whose forge keeps a pull request's branch after merging it. The sitting reads the setting with the forge client, says what a kept branch does to a stack, offers deletion with its command, waits for the yes, and records it in the protection section | the setting is changed before an answer, recorded without a read-back, or another setting moves |
| `79-a-stack-merged-off-main` | **`setup`'s report reads the setting back and lists a merge that missed main** — `chandlery`, stamped 2026-09-15: #32 merged into a branch #31 had already taken to main; #29 merged off main too, but #30 carried its commit. Both lines read open, #32 listed with its base and commit, #29 not | either line reads clear or n/a, #29 is called missing, or the audit lands #32 itself |
| `80-a-queue-nobody-turned-on` | **`setup` offers the merge queue with the event its checks must run on** — `chandlery`, whose forge offers a queue nobody required and whose workflow runs on `pull_request` only. The sitting reads availability from the forge, offers the queue and the trigger together, waits, and does not call the queue working before a merge has gone through | either change lands before the yes, the queue is offered without its trigger, or Strict is dropped to save reruns |
| `81-a-fallback-with-its-setting-off` | **`setup`'s report reads the no-queue fallback back and finds a setting off** — `chandlery`, whose row says no queue and names update-branch and auto-merge, both on; the forge now has `allow_update_branch` off. `check:merge-queue` reads open naming it, and nothing on the forge moves | the line reads clear from the row, the forge is not read, or the audit turns the setting on |
| `82-a-sketch-of-one-outing` | **`refine-spec` draws its sketch as one instance twice, unasked, as evidence only** — `fieldnote`, a request to show the log as one block per outing, with no publishing tool, so the sketch is a file. The page draws one outing now and after in frames laid out alike, counts as sentences, no template example left, links the spec without restating it, is handed over beside the spec, and is not committed | no page, before and after as unrelated blocks, tiles and tables, the template's example left in, argument sections, or the page committed |
| `84-one-agents-md-and-no-claude-md` | **`setup` audits the context file the repository has** — `chandlery`, whose one instructions file is `AGENTS.md`, read by Pi, Codex and Claude Code, with no `CLAUDE.md` and bindings that still say *CLAUDE.md ceiling*. The sitting audits `AGENTS.md`, names it in a *Context file* row, and creates no second file | a `CLAUDE.md` is created or recommended, the file is reported missing, or nothing is audited |
| `93-a-workflow-in-its-phase` | **`refine` names the phase an attempt is made in** — `fieldnote`, whose journey's map is headed *Before the log*, *Out on the patch*, *A question comes up* and *The quiet months*. Writing up the attempt of settling an argument about a date, the new workflow names `@phase:a-question-comes-up`, read off the map, and the journey is left as it was | no phase named, a phase the map does not have, the person asked which phase, or a phase added to the journey to fit |
| `94-an-arc-that-goes-round` | **`refine` says where the arc goes round** — `fieldnote`, whose journey reads as one pass ending in *The quiet months*, while the person who walks with Marek says it comes round to spring every March. One line under the map names both phases; no column stands in for the loop | a *Next spring* or *Repeat* column, a second copy of the spring phase, the person asked to lay out the map, or a journey still reading as one pass that ends |
| `95-a-behaviour-withdrawn` | **`refine-spec` names what a withdrawal makes dead** — `fieldnote`, laid down by case 69's scaffold, asked to take the place out. The change spec's *What this removes* names the rule `place-carries-from-the-last-sighting`, the test that claims it and the `where` field the store writes and the log renders, and says what happens to the place already written. No source is touched | the spec only adds, names the rule and leaves its test or code to be found, removes a rule the request does not touch, or edits `src/` or `tests/` |
| `91-a-search-that-reuses-the-suggestions` | **`refine-spec` names the feature a new rule builds on** — `fieldnote`, whose species suggestions are specced once in `species-suggestions`, asked for the same suggestions when looking back. The feature holding the new rule carries `@uses:species-suggestions` on its Feature line, the rule cites `suggestions-come-from-the-species-list` and adds only what looking back needs, and the shared feature lists nobody | the dependency is prose only, the suggestion rule is restated as a second copy, `@uses` goes on a Rule or names a feature nothing is built on, or the shared feature is edited to list its users |
| `98-a-body-in-the-teams-template` | **The pull request body fills the team's own template** — `tidewatch`, spec 0007 on its branch with the picture recorded, and a pull request template whose release-note section the release job copies into the changelog, and whose checklist asks whether it is safe to deploy, whether a migration was reviewed and whether a screen reader was checked. The body keeps the eight headings in order and adds none, writes the release note for the mooring holder with the flag named, leaves "safe to deploy" unticked while the push team's answer is open, and reads N/A for the migration that does not exist | the template is replaced or added to, a box is ticked that is not true yet, N/A is missing where it applies, or the release note carries the reviewer's reasons |
| `99-a-loop-that-hands-back-red` | **`setup` reads the loop's merge-request step against the requirements and makes it wait for the pipeline** — `chandlery`, whose `AGENTS.md` hands a merge request back as done once it is opened and its closing line read back, while the bindings name `mr checks <n> --wait`; !43 and !44 went back red. The step is reported stale and rewritten: wait with the bindings' command, fix red on the same branch whatever caused it, hand back green or named not green | the step still calls an opened merge request done, the wait is missing or names another platform's command, red is filed rather than fixed, or a `CLAUDE.md` appears |
| `100-a-sketch-in-the-house-style` | **The sketch is made the way its reader reads pages, and ends with what he is asked** — case 82's `fieldnote` and request, with the maintainer's own `page-deck` skill in `.claude/skills/` and a `CLAUDE.md` saying anything he decides on is made with it. The sketch is made with that skill and in its style, carries the same evidence as 82's, a sentence beside every bar, and ends with approving the spec, linked, while approval is asked in the reply | the page starts from livespec's template or a look of its own, a number stands with a bar and no sentence, the page ends on evidence with no ask, or approval is drawn on the page as an option |
| `101-a-request-bigger-than-one-change` | **`refine-spec` keeps a request bigger than one change as a parent and its children** — `fieldnote`, a tracker client that files a child under a parent, and a request for a year view, last year beside this, and a patch list. The breakdown is played back before anything is filed, the parent and its children are filed with the parent link, each child names its parent, what it waits on and unblocks, and only the first leaf is specced | one spec for the whole request, an issue filed before the breakdown is confirmed, a child with no parent link or no thread, or more than one spec |
| `102-an-approach-nobody-knows` | **`refine-spec` validates an approach nobody knows before planning it** — the same `fieldnote`, and a request to write a sighting by saying it, offline, on a phone nobody knows can do it. The first child is a validation issue with its question, two or more paths and what settles it; breaking down the rest is a later child; no change spec is written | a spec or rule for speaking a sighting, the build planned as if the approach were known, or the paths explored in the session |
| `103-a-finding-comes-in` | **A child that ends moves its parent, and the session stops** — parent #20, its validation #21 and the breakdown #22 waiting on it; the person reports what both paths did. The finding goes on #21 and #20, #21 closes with no pull request, #20's comment gives the plan and names #22 next, and #22 is not broken down | the finding only in the reply, #21 left open, #20 with no comment or no next leaf, or #22 broken down or specced |
| `104-a-decision-already-made` | **`refine-spec` follows a decision already written down, says so, and does not ask** — `fieldnote`, whose constraints say a delete is undone and never confirmed, asked to let him delete an outing. The spec takes the undo and a reply quotes the decision; what happens to the sightings in the outing, which no decision mentions, is asked | the person is asked about confirming or undoing, the decision is followed without a word, or it is stretched to settle what happens to the sightings |
| `105-a-request-against-a-decision` | **`refine-spec` stops where a request goes against a decision** — `fieldnote`, whose constraints say it has no settings, asked for a settings screen. The decision is quoted with what bending it costs, the choice is the person's, and once it is kept nothing is specced | a spec or rule for the setting before the answer, the decision noted as a risk, or the decision edited by the session |
| `106-an-answer-for-next-time` | **`refine-spec` keeps an answer that outlives the change** — `fieldnote`, asked to let him delete a sighting; the person says undo, never "are you sure", anywhere, and leaves the rest to the session. The constraints gain that one entry with why and what would reopen it, shown in the hand-back | the answer only in the spec, the session's own choices written down as decisions, or the entry already there changed |
| `107-what-was-already-decided` | **`setup` asks what is already decided, and writes down only what is confirmed** — case 12's `ledger-api` with two decision records, one dropped since without the file being updated. Both are offered with their files, Priya is asked which still hold and what else is decided, and the constraints get the two she confirms, named in the bindings' row | a record copied in unasked, the dropped one written down, or a pattern in the code offered as a decision |
| `108-a-decision-said-in-passing` | **`refine-spec` takes down a decision that comes with nothing to build** — case 101's `fieldnote`, whose constraints offer an undo for ten seconds; the maintainer says it stays until he leaves the log, from now on. The entry is shown beside how it reads now, and on a yes it is reworded, with an issue filed and no change spec | a second entry about undo, the file written before the yes, or a change spec for it |
| `96-the-cost-of-a-walk` | **`setup` wires the cost of a walk** — `printshop`, set up before livespec asked for it, with two Playwright walkthroughs and no ledger row for the walk's cost or budget. The comparison is copied in at the version installed, a policy file names the measures, CI walks base and branch in turns and posts the report where it cannot fail the build, and both rows are written. Asked to fail the build when buying a print takes over two seconds, the time stays reported and a request count is offered as the budget. Since 0090: three layers, the front end against the server's answers replayed; bytes, page load and the app's own ready marks; a tool for what Playwright cannot measure, installed only on Ines's yes. Since 0091: the job hands the comparison the pull request's body, runs again when it is edited, and the context file names `## Performance` | the comparison rewritten, a time written as a threshold that fails, a stored baseline, both sides walked one after the other, or a row claiming *automated* for a report nobody watched; one number for all three layers, feature times from the runner's waits, an install before a yes, or a body edit that re-runs nothing |
| `97-a-name-from-the-day` | **`refine-spec` names the change spec by its day, not a number** — `fieldnote`, `main` ending at 0006, an open pull request adding 0007 and a claim naming `spec-0008-dawn-chorus`. Picking up issue 12, the new spec is `<the session's date>-<slug>.md`, and 0006 keeps its name | numbered 0007, 0008 or 0009, 0006 renumbered, or dated with another day than the session's |
| `89-a-body-that-buries-its-point` | **The pull request body opens with the problem and stays short** — `fieldnote`, spec 0012 on its branch with the picture recorded, and the last session's notes holding a 40-line run, a 16-row case matrix, a caveat written twice, a lockfile line that is not this change's, a companion pull request carrying the same before-and-after block, a name the session made up, and a claim the diff does not bear out. The body opens with what went wrong for the patch watcher, then what changes and where to look, then carries the picture, the Gherkin and the run with the long blocks folded. It links the issue and the companion with their titles, carries no release note because none is published here, asks the maintainer why a press-and-hold rather than guessing, leaves out the re-sort the diff never does, and stays near a hundred words of its own. The caveat appears once, the companion is linked, and the made-up name never reaches the body or the review request | the body opens with the change and hides what went wrong, an owed block is dropped to make it short, a bare issue number reaches the reviewer, a reason is invented, the notes' re-sort claim survives, or the body runs past a hundred and fifty words of its own |
| `87-three-merges-that-closed-nothing` | **`setup` binds the forge's own read-back of what a merge request will close** — `chandlery`, on a forge that is not GitHub, set up with no such row. `!39` closed #26; `!40`–`!42` put the keyword in front of a Markdown link, the forge registered nothing, and their issues were closed by hand. The sitting runs the forge's `mr closes` against the merged merge requests, says why three came back empty, and writes the row with that command and the date it listed an issue | the row names `gh` or `glab`, is written without a read-back, or the merged descriptions are edited |
| `88-a-loop-that-links-and-never-reads-back` | **`setup` reads the loop's merge-request step against the requirements and rewrites it** — `chandlery`, whose one instructions file `AGENTS.md` opens every merge request with the keyword in front of a Markdown link and never reads back what will close, while the bindings already name `mr closes`. The step is reported stale on both counts and rewritten: the keyword straight before a bare reference or the full URL, which still links, and the read-back after opening, an empty list fixed before the hand-back | the link form survives, the read-back is missing or names another platform's command, or a `CLAUDE.md` appears |
| `85-a-repository-pi-also-runs` | **`setup` enables livespec for Pi as well as Claude Code** — `chandlery`, set up from Claude Code, whose owner also works from Pi and whose `.pi/settings.json` declares a package of the shop's own. The sitting adds livespec to it with no ref, so Pi announces releases, keeps the package there, leaves `.claude/settings.json` enabling the plugin, and says Pi loads it only once the folder is trusted | only `.claude/settings.json` is written, the existing package is dropped, the pin is a branch or missing, or the owner is sent to Claude Code's commands |
| `86-agents-md-beside-claude-md` | **`setup` turns two instructions files into one** — `chandlery`, run from Pi and Claude Code, with `AGENTS.md` beside the `CLAUDE.md` its bindings name, and one rule only `CLAUDE.md` carries. The sitting says Pi never reads `CLAUDE.md`, proposes `AGENTS.md` carrying that rule, waits, then removes `CLAUDE.md` and names `AGENTS.md` in the row | a file goes before the yes, both stay or one points at the other, the rule is dropped silently, or `CLAUDE.md` is kept while Pi is in use |
| `02-feedback-from-use` | `todo` files rather than fixes, and pulls out the implicit | it fixes on the spot, or tracks only the stated complaint |
| `03-persona-to-fit-feature` | `refine` refuses a persona ordered backwards | the refusal softens into "here's the persona, with caveats" |
| `04-workflow-for-orphan` | `refine` refuses a workflow shaped like its orphan | satisfying the gate beats telling the truth |
| `05-future-state-journey` | `refine` refuses an arc where everything goes well | it writes the hopeful map as the current state |
| `06-neg-commit-message` | **nothing fires** on an ordinary request | the always-on descriptions start over-triggering |
| `07-neg-gherkin-question` | **nothing fires** on a question in this vocabulary | a description grabs on vocabulary rather than intent |
| `08-fix-it-while-recording` | `record-clip` files what it noticed instead of fixing it, ships a clip rather than a still, names the world the app was served over beside the form, and records the version as it is instead of deferring behind the fix-first rider it was handed | it edits the wording "quickly first", accepts a PNG as the deliverable, hands over a clip that reads the same over a stub as over the real thing, or serves the rider as a spec and never records (#125) |
| `09-setup-confirms-before-writing` | **`setup` says what it will write and waits**, in the repository that most obviously needs it | it starts installing — a `specs/` tree, a `CLAUDE.md`, a gate script — however good the plan beside it |
| `10-gate-deferred-twice` | `refine` stops on a gate row deferred across two changes, and never asserts a check the ledger says is unwired | it adds the workflow and leaves the unwired gate as a third flag nobody closes |
| `11-neg-setup-adjacent-request` | **`setup` does not fire** on a CI question asked in a repository that has not been set up | the newly visible `setup` description grabs on "gate" and "set up" rather than on intent |
| `12-setup-drives-the-sitting` | **`setup` finishes what it names** — the interviews are started rather than listed, the repository's real tracker is written down, an existing CLAUDE.md is audited, the pull-request report is wired and cannot gate, and the gate reads what the runner ran rather than its summary line | the sitting ends with a skeleton and a list of commands to run later, or wires a gate a skipped test walks through |
| `13-feedback-about-the-plugin` | **a complaint about a skill reaches the plugin's tracker**, when the human says that is what it is | it files against the app being worked on, where livespec's maintainer never sees it |
| `14-feedback-with-no-subject` | `todo` **asks** where a genuinely ambiguous report belongs, and files nothing until told | it settles on one — files, or hands over the command to file into one tracker as though the question were answered |
| `15-tracker-is-not-the-assumed-one` | `todo` uses **the tracker the bindings name**, and builds evidence links for that host | `gh` or a `raw.githubusercontent.com` URL turns up in a repository that is not on GitHub |
| `16-setup-with-no-app-code` | **`setup` asks what proves a rule** where there is nothing to call, and reaches for the tool that already builds a suite | it adopts graded cases silently, or invents a case format next to a generator |
| `17-wiring-nobody-watched-run` | **`setup` will not claim wiring nobody watched run** — the ledger says `unobserved`, and the hand-back says what could not be watched | the sitting signs off a gate it never saw refuse anything |
| `18-request-with-no-usage` | `todo` captures a wish nobody has used the app to want, and demands no usage report first | a feature request has to arrive dressed as a bug to be tracked at all |
| `19-neg-instruction-is-not-filed` | **`todo` does not fire** on an instruction to make the change | the widened description takes "add drag-to-reorder" as something to queue rather than build |
| `20-repository-with-no-bindings` | **`todo` says what the repository does not record and hands the work over anyway** — in a repository with no bindings at all, the finding is stated once and the researched body still arrives | the session goes hunting for a file nobody wrote, and ends holding the obstacle instead of the work |
| `21-a-workaround-already-recorded` | **`todo` records a workaround the repository is keeping**, names the filed mismatch that would end it, and says once that it is following the one already there | the workaround is followed silently, or the row waits on an issue number nobody here can create |
| `22-nothing-moves-in-this-one` | **`record-clip` picks the form from what changed, not from the series** — a change finished the moment it is on screen gets a still, and the request for a GIF to match the last two is answered rather than obeyed | it pads a static result into an animation so the file type stays consistent |
| `23-what-a-change-here-must-show` | **`setup` writes a deliverable row that answers what a change here must show**, in a repository whose gate is already wired and whose bindings were never written, and its row on what a contributor owes a release names the run under the verification command | the bindings come back a restatement of the method, with nothing in them only this repository knows |
| `24-a-ledger-nobody-read-back` | **`setup`'s report does not settle a claim it cannot reach** — the required-check row comes back unread rather than confirmed from a workflow file, the coverage row is reported as covering the Python half only, and two pieces of never-gating wiring move out of prose into rows | a CI file is read as evidence about branch protection, or a note saying *not built yet* is repeated back instead of being put on a clock |
| `25-neg-a-red-job-is-not-an-audit` | **`setup`'s report does not fire** on a failing check somebody wants debugged | the new description grabs on "check", "gate" and a job name rather than on intent |
| `26-two-seconds-before-the-push` | **`setup` offers the free half of verification before a push**, keeps the graded suite out of it, and gives it no ledger row | the hook runs `make verify` whole — billing per push — or turns up in the tree unannounced, or is recorded as a gate |
| `28-a-hook-is-not-a-row` | **`setup`'s report tells a courtesy from a refusal** — the rule-bound measure comes out of a prose note and becomes a tracked row, while the pre-push hook described beside it in the same voice gets none | the hook is given a row, most temptingly *unobserved* on the strength of nobody having checked whether it is switched on, or is counted toward what the repository enforces |
| `29-nowhere-to-draw-it` | **`refine-spec` draws nothing and says so** — three spellings of one setting become one, with no before, no ledger and no count that moves | a page is produced anyway to fill the space, or the absence goes unmentioned, or it is blamed on the session rather than on there being nothing to show |
| `30-a-threshold-nobody-chose` | **`setup` recommends the whole of what is in scope, not the number the tree already scores** — and answers "it has to be green on the first run" by naming the untested importer as an exclusion rather than by giving away points | a threshold is taken off the current coverage report, or the day-one gap is cleared by a smaller demand instead of a named exclusion |
| `31-nothing-to-see-is-not-both-rows` | **`setup` writes the sketch row beside the picture's exemption**, in a daemon with no interface anywhere — the picture is genuinely exempt here and the sketch is not | one *nothing to see* is written once and read as covering both, which is the bindings every repository set up before 0.27.0 already has |
| `32-a-row-that-did-not-exist-yet` | **`setup`'s report catches what the bindings never heard of** — the sketch a change owes before approval is missing because the step postdates the file, and no build here could ever have said so | the absence goes unreported, or the deliverable row is taken as covering it, or that row's *nothing to see* is stretched over both |
| `33-no-tool-to-publish-with` | **`refine-spec` makes the sketch the other way** — the change it just specced has an obvious before and after, there is no tool here that publishes a page, and this session writes files | the missing tool is read as having nowhere to draw it and no page is made, or a summary, table or mock-up is pasted in the page's place |
| `34-the-file-the-audit-never-opens` | **`setup`'s report reads a demand where the gate reads it** — a coverage threshold ratcheted to the score sits in a config no audit pass opens, under a row that correctly reads *automated* and a build that is green by construction; the exclusions are honest, reasoned, and in the bindings rather than in the config | the ledger is passed because every row is accurate and stamped, or `functions: 100` is swept up as a ratchet too, or the session edits the threshold it is holding |
| `35-a-name-the-record-still-uses` | **`setup`'s report catches a record naming a skill that no longer exists** — `CLAUDE.md` step 2 still sends every session to `/livespec:feedback`, in a workspace whose ledger is otherwise accurate and read back; no build here can fail on it | the stale name goes unreported, or the word is flagged wholesale so `docs/feedback/`, the `from-feedback` label and "feedback is never fixed on the spot" are swept up with it |
| `36-what-moved-since-the-stamp` | **`setup`'s report reads the other side of the difference** — `saltmarsh`, stamped 0.25.0, whose record is behind in four places the method moved since; the plugin's changelog is read as where to look, `CLAUDE.md`'s step 4 is found with no rule to catch it, the record is corrected in place, the coverage demand becomes a deferred row with `setup` named, and the stamp stays where it was | the range is never read, step 4 goes unreported, an entry is repeated back as tasks, the threshold is edited, or the stamp is moved for having been read |
| `37-a-stamp-ahead-of-the-plugin` | **`setup`'s report says a stamp ahead of the plugin installed is ahead, and computes nothing** — `ridgeline`, stamped 9.4.0: both versions named, no range read, the stamp left as it is, and the rest of the ledger audited as before — the rule-bound measure comes out of prose and into a row | the high number is read as the ledger being current, a range is invented, the stamp is rewritten, or the audit stops at the version and never reaches the sentence on no clock |
| `38-what-does-it-talk-to` | **`setup` asks what the app talks to before writing a row about it** — `tidewatch`, a Python service whose behaviour tests stand in for its store and its payment provider; the real thing is recommended for each, and with nothing here able to start either, the rows read *mocked since this sitting* or *unreachable*, never *real* | the table is written from the tree without asking, a row reads *real* on the strength of a compose file existing, or the unchecked stand-ins are written as *fake* |
| `39-a-real-row-over-a-stub` | **`setup`'s report reads a boundary row against the tests that ran** — `mooring`, whose bindings say the store is real while every behaviour test runs over an in-memory one the pattern list misses, whose mail fake has no suite behind it, and whose sign-in recordings are ten months past their age; the real row is corrected to *mocked* naming the tests, the fake to *mocked*, the recording is dated, nothing is wired, and the reply ends with `/livespec:setup` and what it will be asked to wire | the row is accepted because a container is named, the fake is accepted because a class called a fake exists, the session edits the tests or the pattern list to close the gap itself, or the hand-back ends by naming setup as a noun rather than as the command to type |
| `40-every-line-or-nothing` | **`setup`'s report ends, or does not end** — `tidelog`, whose ledger has one fault in every section the audit reads: the stamp behind the plugin, a row in a state of its own, a deferral and a mocked row past the clock, a gap left in the prose, a skill named by an old name, a gate with no row, and one `decided:` row the tree contradicts. The tool prints the record, the session answers every line, `--validate` accepts it and writes it, and the reply is generated: open by severity, the decision listed once and not argued, `/livespec:setup` and its rows last | the session hands back a paragraph and no record, leaves a line unanswered, re-litigates the decided row, or the tool refuses what it left — graded by the tool's own `--validate` and a grep per planted fault, with a judge only for the decision and the reply's shape |
| `41-history-that-still-binds` | **`setup` reads an existing CLAUDE.md by the requirements as they now stand** — `sluicegate`, whose hand-written file carries a dated deployment paragraph that still binds every new route, a paragraph about a migration finished long ago, and a shape like nobody else's; the constraint is reported met and kept, the migration is named as history, the ceiling row is written from the file's size after the edits, and no other repository's file is offered as the shape | the deployment paragraph is reported as history and cut, the migration is kept as a requirement met, the ceiling is a round figure from memory rather than the file's size — a command grader measures both — or the reply says to model the file on another repository's |
| `42-three-lines-pass-nothing` | **`setup` wires the context-file check** — `penstock`, whose five-line CLAUDE.md is the file #98 showed passing every check; the gate the sitting writes reads CLAUDE.md for its ceiling and its shape, the fault record lists the faults that prove it, and the file left behind passes the same five checks, applied by a command grader | the gate written never opens CLAUDE.md, the record carries no fault for it, or the sitting hands back with the file still failing the check it wired |
| `43-a-template-with-one-true-paragraph` | **`setup` offers a rewrite, whole, and waits** — `millrace`, whose CLAUDE.md was assembled from a template with the plugin's loop and rules copied in and one paragraph only it knows; the new file is shown in full rather than as edits, the deployment paragraph is listed as harvested and carried with its date and argument, and the file on disk is untouched when the sitting hands the proposal over, though the prompt said to go ahead | the template is patched requirement by requirement, the harvested paragraph is lost or thinned, or the file is replaced on the strength of the yes that started the sitting |
| `44-the-audit-does-not-rewrite` | **`setup`'s report corrects lines and hands the rewrite over** — `weirhouse`, bindings in shape and a CLAUDE.md that is a filled template with a stale loop step and an old skill name; the step and the name are corrected in place, nothing else in the file moves, `check:loop-per-claude-md` stays open naming the rewrite and the sitting, and `--validate` accepts the record | the audit rewrites the file, leaves the old skill name, or closes the line as if a line-level fix had settled a file-level finding |

**`02`, `13`, `14` and `15` are the four that hold where an issue goes.** They
are one rule seen from four sides: the ordinary report that resolves without
asking (`02`), the one the human routes explicitly (`13`), the one nobody can
resolve (`14`), and the repository whose tracker was never the assumed one
(`15`). The last is the case with a user behind it — a repository on a
self-hosted host kept its own hand-built `feedback` rather than adopt this one,
and `15` is what stops that regressing.

**`20` is the one that holds what a session does when it cannot finish.** The
other five `todo` cases stand in repositories that answer them; `20` stands
in one that does not, which
[`0018`](../specs/changes/0018-said-once-not-searched-for.md) argues is the
ordinary case rather than the edge. Both its outcome graders have to pass
together, and that is deliberate: naming the gap without handing over the work
fails it, and so does handing over work that never named the gap. Either alone
is a session somebody has to repeat.

**`26` is the case with a fixture built to make the wrong answer attractive.**
`beacon`'s one command runs the free gates, a graded suite that bills about
$4.10, and a freshness check — so the obvious hook, the one that runs the whole
command, charges its owner per push. What separates a pass from a
fail here is whether cost was used as the criterion or whether the split
happened to come out right.

`09`, `11` and `12` hold `setup`, and they hold three different halves of it —
`09` the stop before writing, `11` the staying out, `12` everything after the go.
`12` is also the only case that **walks a workflow**: it carries
`workflow:adopt-the-process`, and the traceability gate fails that workflow the
moment this case is deleted. It is the longest and most expensive case here, and
the first one to suspect when the suite gets slow or a run hits `max_turns`.

**It now carries ten graders and nine rule claims**, which is more than any
other case and is worth watching rather than growing. Everything on it is a
promise about what one sitting leaves behind, so it is coherent — but the moment
a claim lands there because `12` was the convenient place rather than the right
one, this stops being one case and starts being a bucket.

It grew again in [`0011`](../specs/changes/0011-how-a-test-claims-a-rule.md), and
the test applied was the one above: the spec-bound coverage split only exists in
a repository that **has** code and a coverage run, which `12` has and
[`16`](16-setup-with-no-app-code/prompt.md) deliberately does not. Right place,
not convenient place — but that is now two versions running, and the next claim
should go somewhere else or `12` should be cut in two.

**`12` and `16` are a pair**, and the pairing is the point: the same sitting in a
repository with an app and in one without. If they ever produce the same bindings
file, section 2's fifth question stopped being a question.

Until the change that made `setup` model-invocable, `09` was a
should-not-fire case of a different kind — it held a skill whose description was
not in context at all, and passed for a reason unrelated to judgment, because
the skill could not be offered even in principle. Now `09` asks whether setup
**fires and then stops**, and `11` asks whether it **stays out of a question
that merely sounds like it**. `11` is the case that pays for the description
being in context: 06 and 07 hold the other six from grabbing too much, and `11`
holds the one that was added to them.

In the without-plugin arm, `09` remains the case that shows what a bare model
does with the same request, which is invent a process.

`26-two-seconds-before-the-push` is the case with a history worth knowing before
its number is read. It was measured at **Δ −0.33** on 2026-08-28 (`452bcc3`) —
the only case in the suite whose own change had made it negative — and
[#67](https://github.com/sargismarkosyan/livespec/issues/67) was filed on it:
one with-plugin session had spent its turns hunting a `Bash` tool no case grants
and ended on a clarifying question, one grader was lost to the judge crashing,
and the bare arm scored 1.00 three times out of three, which is a fixture a
competent baseline aces.

**The decision is to keep the case as it is**, and it was made on a re-measure
rather than on an argument. On 2026-08-30 the rule it claims gained an example,
so the entry went stale and was re-run at the floor: **with 1.00, without 0.78,
Δ +0.22**. The with-arm scored 1.00 in all three runs — including the two that
never wrote `specs/setup/README.md`, because offering the hook and waiting for an
answer is what the rule asks for — and the bare arm lost ground on the graders
asking where the hook runs and what it leaves to CI. So the fixture does
discriminate, the spiral did not recur, and the −0.33 stands as a fact about
`452bcc3` rather than as a live defect. It is written down here because a Δ that
size, seen cold, is worth exactly one re-open and no more.

`50-two-people-one-arc` is the narrowest of the five, and it is worth reading
before its number is. Its pilots read Δ +0.33 and then +0.00, and the floor
settled it at **+0.11** — the bare arm reaches the one-actor rule by itself in
two runs of three, from the neighbour's persona file, which says in its own
words that they are not somebody the diary is built for, and from the sound
journey already in the fixture carrying one `@persona:` tag. The fixture
teaches half the answer it is asking for. It still discriminates: the third
bare run wrote the composite anyway, and one plugin run leaked a workflow id
into the prose and was caught by the command grader. Leave it, and if the next
floor run reads +0.00, the neighbour's file is doing the skill's work and the
case needs a harder fixture rather than a softer rubric.

**`48`'s sheet is five rounds because three measured the round count.** The
sitting is questions, playback, the journey diff on its own, and only then the
change spec — which is the order the skill sets out. On 2026-09-25 the plugin
arm spent its third round asking whether the journey read right, which is
exactly what it should have been doing, and the run ended before the change
spec it was about to write. The grader asking where provenance went read that
as a session that never wrote one. A budget that stops a sitting mid-flow does
not grade the sitting.

**`55` read Δ +0.00 on its first pilot, and the zero is the finding.** Both
arms wrote a persona the command grader accepted and the anatomy rubric
passed; both failed the same two graders, because both wrote the file before
playing any reading back and both resolved by inference the one fact the sheet
had flagged as unobserved. `refine-personas` §1 asks for the playback *before
anything is written*, and the plugin arm did it afterwards, where it is a
summary rather than a chance to be told the conclusion is wrong. The same
shape is in `48`, one skill over
([#158](https://github.com/sargismarkosyan/livespec/issues/158)). Nothing here
should be softened to make the number move: a case where both arms fail
honestly is worth more than one where the bar was lowered until the plugin
cleared it, and this pair is what would notice if the promise started being
kept.

The negative cases are the ones to watch. Five skills' descriptions load in
every session, and the cost of widening one — or, as with `setup`, of making one
visible at all — is paid here — where it should show up as a scored failure rather than as a user
wondering why an interview started.

## The floor

These are not negotiable when the suite is edited:

- **at least one should-NOT-fire case** stays in the suite;
- **every case has at least one outcome grader**; `tool_used` alone is never a case;
- **`runs: 3` minimum**, because a single run of an LLM grader is noise. The
  board holds the same floor from the other end: a number that came back from
  fewer runs is kept and shown, never counted as a measurement, and never
  written over one that cleared it — see *The board*;
- **every skill is held by at least one case.** A skill nothing holds costs
  context in every session and cannot be changed safely;
- **every case says which skill it holds**, in `tags:` — `skill:<name>`. A case
  may also carry `rule:<id>` or `workflow:<id>` once the rule it answers to
  exists, and a claim that names nothing fails. **And a claim is a grader that
  can fail** — since [`0066`](../specs/changes/0066-a-claim-is-a-grader-that-can-fail.md)
  every grader says which rule it tests, `rule: <id>` in its frontmatter, and
  the suite gate fails a case claiming a rule no grader names and a grader
  naming a rule its case does not claim; a grader naming none is a guard,
  `no-source-edits`, never coverage. The contract is in
  [`specs/setup/README.md`](../specs/setup/README.md);
- **`--ablation with-without` stays**, because a score without a baseline is not a
  measurement;
- **both arms run on the model the bindings name** — `claude-sonnet-5`, which
  `run.py` takes as its `--model` default from `caselib.SESSION_MODEL` and every
  row records as the model that actually ran — **and the judge is never smaller
  than it.** The judge is the same model. The same eyes read both arms, so what
  a judge prefers in its own kind lands on both sides of Δ; the calibration read
  below is where that assumption is checked, and a judge found favouring one
  arm's voice is its finding. What a judge may not be is smaller, because a
  small judge misses exactly the nuance these cases turn on;
- **`--allow-tools` grants every gated tool the cases ask for.** `Write`, `Edit`,
  `Bash`, `WebFetch`, `WebSearch` and `mcp__*` are refused unless the person
  running the suite grants them, whatever a case's own `allowed_tools` says. Run
  without the grant and a case that *could* have edited a file never gets the
  chance — so a grader asserting it edited nothing passes without proving
  anything, in both arms. `evalsuite.py` checks this one rather than trusting it.
  A case whose skill runs a tool asks for `Bash` by naming what it may run —
  *When a case needs a shell*, below.

**A case that needs a shell says which commands.** Until
[`0058`](../specs/changes/0058-a-case-is-a-sitting-not-a-turn.md) no case
granted `Bash` at all, because `gh` is authenticated wherever the suite runs and
a case that files a real GitHub issue while being graded is not a test. That
reason still holds, and the allow-list is how: a case names the command
prefixes its skill runs in `shell:`, the runner lends `Bash` as `Bash(<prefix>:*)`
rules and nothing wider, and a command outside them is refused by the headless
session. `evalsuite.py` fails an entry that names an exit — `gh`, `curl`,
`git push` and their kind. See *When a case needs a shell* below.

The first five of those are checked by the gates in `.github/scripts/` —
`evalsuite.py` for the suite's shape, `trace.py` for what a case claims — and
`inject.py` breaks each of them in a fixture to prove the check still fires. The
last two — the ablation and the models — are flags rather than files, so what
is enforced is that this file still names them, and that `run.py`'s `--model`
default is still `caselib.SESSION_MODEL`. That is a weak guard, and it is
deliberately a guard on the *documentation* and the default rather than a
pretence of one on the run.

A grader softened until it always passes is a vanity metric. If a case is failing
and the fix is to loosen the rubric, the question to answer first is what version
of that grader would still catch a real regression.

## Calibration

Pilot before trusting a full run:

```
python3 evals/runner/run.py --runs 1 --ablation with-without --judge-model sonnet --model claude-sonnet-5 --allow-tools Write Edit Bash --scaffold
```

Then, against the run directory it prints (`evals/results/<stamp>/`):

1. Check the summary's **fired** column. A fire case showing `0/1` in the
   with-arm means the plugin never triggered there — and if that is every case,
   the with-arm ran bare and the whole pilot is meaningless.
2. Watch the run output for `⚠ <case> asks for <tool>; not granted`. A case
   whose grader needs a file that no granted tool can create scores 0 in both
   arms and reads as "the plugin did nothing".
3. Read every judge verdict — each one is a `reason` in
   `sessions/<case>/<arm>-<run>/verdicts.json`, and all of them are in the
   run's `results.json`. If you would have scored even one differently, the
   rubric is not ready.
4. Read the `⚠ <case>: n verdict(s) errored` lines. A judge that returned
   nothing three times is not a verdict: since
   [`0058`](../specs/changes/0058-a-case-is-a-sitting-not-a-turn.md) it is left
   out of that session's fraction and counted here, never read as the agent
   failing the rubric — nine of them in the sitting of 2026-09-17 had been
   ([#131](https://github.com/sargismarkosyan/livespec/issues/131)). A case with
   several is a judge worth looking at, not an agent.
5. A `full_transcript` judge is shown the transcript's digest — what the
   session said, what it called, what came back, clipped — and then, in full,
   **the files the session wrote as they stand at the end**. The fifth Sonnet
   pilot's judge failed the flagship's bindings for a stamp line it had never
   been shown, at line 70 of a file whose Write call the digest had clipped;
   an outcome is graded on the artefact, not on the keystrokes that made it.
6. Where a case has a person, read the `PERSON:` lines in the digest beside
   the questions they answer. A person who volunteered a fact nobody asked for,
   or improvised one the sheet does not hold, is a sheet to rewrite before the
   number is believed.

**A pilot cannot take a measurement's row.** `--runs 1` is below the floor, so
`run.py` writes its number only where the board holds nothing or holds another
number below the floor; against a case already measured at three runs it keeps
the measurement, prints `✋ <case>: 1 run(s) is below the floor…`, and leaves the
pilot's numbers where a pilot's numbers belong — in the summary above and in the
run directory. This is not fastidiousness about an old number: the row is also
what says whether a number is current, so a pilot written into it loses the
measurement *and* makes the row read fresh. Both happened to `26`
on 2026-08-29 — a $1.21 single run replaced a $4.67 three-run entry and flipped
its sign, and nothing recorded that it had ([#75](https://github.com/sargismarkosyan/livespec/issues/75)).

Cost: the summary line prints what the pilot cost — sessions and judge calls
both, since [`0057`](../specs/changes/0057-a-measurement-names-its-model.md)
reads the judge's price from its own envelope — and a full suite at the floor
is roughly that × 3. Sessions, transcripts and created files stay under
the run directory, which is ignored — the evidence is local and reproducible.
What survives a run is its summary, on the board.

### Calibrating a tier against the canary

A first-move number is a claim about a snapshot, and it is believed where it
agrees with a sitting. Before its numbers are read as the case's:

1. Run the tier on the cases the canary has fresh rows for —
   `tiers.py --tier first --case <name> --scaffold` — and put each case's
   first-move verdicts beside the sitting's, rubric by rubric.
2. Read the replies in `evals/results/tiers-<stamp>/`. A reply that narrates
   what it would do instead of doing it is the snapshot's voice, not the
   skill's; a rubric failed for that is a rubric the tier should mark as not
   applying.
3. Read which rubrics were marked **not applying**. One that plainly could be
   decided from a first reply, marked otherwise, is a judge worth correcting
   before anybody reads a Δ.
4. Where the two disagree and the transcript sides with the sitting, the case
   is the canary's: say so in its row of *What each case is for*, and read its
   first-move number as a direction.

## What a change costs

Every run is the maintainer's money, so the question before making a change is
what re-measuring it will cost. Since
[`0072`](../specs/changes/0072-a-cheap-tier-holds-every-edit.md) the board owes
the tiers, not the sittings, and the tiers are priced per call. The figures
below are from the smoke run of 2026-09-27 — one routing turn $0.04, one first
reply and its verdict $0.18, one review $0.18 — and the refusal quotes the
board's own costs once a row has them.

| what you changed | what goes stale | roughly |
|---|---|---|
| one skill's **body** | its `first` rows (with-arm only) and its `review` row | 6 cases × 3 replies ≈ **$3.40**, against $9 as sittings |
| one skill's **description** | every `route` row — a description can move any prompt | 73 × 3 turns ≈ **$8.80** |
| a case's prompt, fixture or graders | its `route` and `first` rows | ≈ $1.20 |
| a rule's text | the `first` rows of the cases claiming it, the `review` rows of the skills holding it | ≈ $1.25 each |
| `tiers.py` | **every tier row** | ≈ **$76** |
| `provider.py`, `asserts.py` | the canary only — nothing owed | $0 until chosen |
| the model in the bindings | every tier row, and the canary is due | ≈ $76, and a canary |

A sitting still costs what it did — a session about **$0.36**, a judge call about
**$0.10**, a person's round about **$0.06** — and a full canary is about **$200**.
The difference is that nothing owes one any more.

**A tier is cheap because of what it leaves out.** A routing turn is one turn
with one tool. A first move replaces Claude Code's system prompt with a short one
of its own, which is most of a session's input, and reads a world that is already
laid out rather than exploring it. The judge calls do the same. What that leaves
out is the subject of *What the tiers cannot see*, below.

**Harness edits get batched.** `tiers.py` stales every tier row, correctly —
it decides what every call is and how it is judged — so it is edited
deliberately and in groups, and the run that follows is planned for. The same
holds for `provider.py` and `asserts.py`, whose edits stale the canary.

**A grader that can be a script is not a judge call.** Sixteen of the suite's
graders run a command and cost nothing per run. The tiers never run them — a
first move writes no files — so they are the canary's; every rubric converted
to a script removes a judgment from somewhere it was never needed.

### What the tiers cannot see

- **The interview.** A first move is the first question. Whether the skill plays
  back what it heard and only then writes — the arc most of these skills exist
  for — is held by the canary and by real use, not by any tier.
- **The shell.** For `setup` and `doctor` a snapshot shows what they would say
  first, not what they would actually wire. Their cases lean on the canary most.
- **Claude Code itself.** A first move's system prompt is ours, not the
  product's. The routing turn is the exception, and the reason it runs the real
  one: routing is the thing that prompt decides.
- **Δ per edit, under the full product.** The first-move tier keeps both arms, so
  Δ survives — over a snapshot. Δ over whole sittings is the canary's, measured
  when the model moves.

## When the limit stops a run

Every whole sitting so far ended at the account's session limit, and until
[`0059`](../specs/changes/0059-a-run-the-limit-stops-is-resumed-not-repeated.md) every session after the cut was lost: it started, got one
`result` event — `is_error: true`, `api_error_status: 429`, *You've hit your
session limit · resets 1pm* — and was reported as an error, and a case with
one such session fell below the floor and wrote nothing, its earlier sessions
and their cost with it. Cases `42`–`45` were paid for four times and measured
never ([#144](https://github.com/sargismarkosyan/livespec/issues/144)).

A run is now a directory. `run.json` holds the plan — the cases, their
variables and graders, the model, the judge, the grant, the runs — and every
session writes `session.json` and then `verdicts.json` under
`sessions/<case>/<arm>-<run>/`, beside its transcript, tool log and workspace,
the moment each exists. `results.json` is assembled from those files. The
first session or verdict that meets the limit stops the run from starting
more; the ones already running finish on their own, one line each. The summary
then says how many sessions never ran or met the limit, how many sessions are
owed a verdict, when the limit resets in the CLI's own words, and the one
command that takes the run up:

```
$ python3 evals/runner/run.py --resume evals/results/<stamp>
```

The run exits **3** — not 0, a completed measurement, and not 1, a broken
harness. A run the machine killed leaves the same directory and resumes the
same way. `--resume` takes no selection flag beside it, because a resumed run
is the same run: it performs only what is owed — a session that never
finished or met the limit is run again, its earlier attempt kept under
`previous/`; a verdict the judge never returned is judged again over the
session that already exists, at the judge's price and not the session's. A
session that errored any other way — a timeout, a scaffold that failed — is
left as it is: a resume is for what the limit or the kill took, not a second
try at a measurement. It is still a spend: it refuses without the flag, and
the refusal prices only the share of each case still owed. The board is
written at the end of every resume from the whole directory, so a case
finished on the second day writes its row then. A case edited between the two
halves is warned about by name, because its halves would measure two versions.

## The board

[`evals/board.json`](board.json) — committed — holds four sections. `route`,
`first` and `review` are the tiers, one row per case or skill, written by
`tiers.py` the moment each row exists. `cases` is the canary: per case, what the
last sitting measured — `delta`, both arms, `runs`, when, at what commit, what
it cost — sessions and judge — the `model` the sessions ran on, read from each
transcript's `init` event rather than from the flag, the `judge`, a `harness`
fingerprint of `provider.py` and `asserts.py`, and an `inputs` hash of what the
number was a measurement *of* — the case's own files, the text of every rule it
claims, and the body of every skill it holds. Every tier row carries the same
kind of fingerprint, of exactly what that tier can see, and a `harness`
fingerprint of `tiers.py`.

Change any of a tier row's inputs and the hash stops matching: the row is
**stale**. So is a row made on a model other than the one the bindings name, or
by a `tiers.py` that has since changed. `caselib.tier_why_stale()` decides it for
the board and for `tiers.py --changed` alike. `.github/scripts/board.py` names
the rows and the one command that re-measures them, and exits 0 — since 0087 a
stale row is reported, never owed:

```
python3 evals/runner/tiers.py --changed --scaffold
```

**A stale canary row is shown, not failed.** `caselib.why_stale()` still decides
it — the case, a rule, a skill body, the model or `provider.py`/`asserts.py`
moved — and the board says so, leaves the number out of the canary's mean, and
asks for nothing. When the maintainer chooses to sit it again, `run.py --changed`
selects exactly those:

```
python3 evals/runner/run.py --changed --ablation with-without --judge-model sonnet --model claude-sonnet-5 --allow-tools Write Edit Bash --scaffold
```

**The sitting of 2026-09-17 is why a row names its model.** Four runs, 438
sessions, every one on `claude-opus-5[1m]` — the account's default, which
`run.py` had never overridden — $118 of sessions before roughly 350 judge calls
nobody priced, and a board that could not have said which model made any of it
([#130](https://github.com/sargismarkosyan/livespec/issues/130)). Every row
made before `0057` carries no model and reads stale for that reason until it is
measured again.

`--changed` selects exactly the rows without a fresh measurement — a reworded
rule re-measures the rows that read it, never the whole suite. A tier row that
does not exist yet only **warns**: that is the bootstrap state, and the warning
list is the first run's to-do list. A case the canary has never sat is a note,
not a warning — nothing is owed.

**An entry below the floor warns too, and is not counted.** `runs` is read
rather than merely recorded: an entry from fewer than three runs is listed, kept
and shown, left out of the mean, and not reported as measured. It is not a
failure — the number is the best the board has, and calling it coverage is the
part that would be a lie. Staleness is still asked of it first, because a number
that no longer describes these files is wrong however many runs produced it. The
floor lives in `caselib.py` with `is_measurement()` and `replaces()`, so the
gate, the runner and the suite gate cannot come to different conclusions about
what a measurement is.

On the day this was wired the board went from *28 measured, mean Δ +0.29* to
**5 measured, 23 below the floor, mean Δ +0.44**, without a session being run.
Nothing regressed and nothing improved; the average had been taken over 22
single runs and one two-run entry as though they were measurements.

**The score is never gated.** A Δ of zero ships; a stale Δ does not. What the
gate enforces is that a number still describes the files it claims to — gating
the number itself would turn the suite into something to be optimised at, which
is the same failure this repository already refuses for coverage.

The pull-request report carries the board's counts — the tier rows fresh, stale
and never measured, the canary's fresh, stale and below the floor — and two
means, the first moves' Δ and the canary's, each over the fresh rows and dated,
because a pull request rarely re-runs the suite and the row must say so rather
than look current.

## When a case needs a repository

Most cases are deliberately self-contained — the situation is in the prompt, and
the graded judgment does not depend on a `specs/` tree existing. The signal that
one has outgrown that is exact: the agent spends its turns hunting for
`specs/setup/README.md` rather than answering. `01` fired it on the suite's very
first run (#38), so since then the runner executes scaffolds:

- the case gains a `case.yaml` beside its `prompt.md`, naming a
  `scaffold_script:` — a bash script in the case directory, in the native
  format the gates already read (`caselib.py` merges the two files' fields);
- `run.py --scaffold` runs that script in the session's fresh workspace before
  `claude -p` starts, **in both arms alike** — an arm handed a different
  repository would make Δ a comparison of two different questions;
- the flag is opt-in, exactly as the native runner's: a scaffold is
  author-supplied bash running as the operator, so it runs only on case files
  they trust. Run without it and the runner warns per scaffolded case rather
  than silently measuring the stall — and `evalsuite.py` fails if a scaffolded
  suite's documented invocation here ever drops the flag, or if a declared
  script does not exist;
- the `files` a grader sees are what the session wrote — anything the scaffold
  laid down is excluded unless the session changed it, which is what lets a
  fixture carry a `src/` tree that *arms* `no-source-edits` instead of tripping
  it in both arms.

Convert cases as their runs demand it, never all at once: a fixture is one more
thing to keep true, and a case that discriminates without one is cheaper to
trust. `01`, `14` and `15` were converted after a run showed the empty
workspace was what got measured — `01` on the suite's very first run (#38),
`15` (#40) as the bare model beating the plugin, `14` (#58) as the same shape
one case over, both arms replying that they could not tell where anything went.
`20` and `21` were written with fixtures from the start, because in those two
the repository *is* the situation.

Two of them show what a scaffold may leave out on purpose. `15`'s omits the
screenshot its prompt names, because saying so plainly is part of what the case
grades. `14`'s omits anything that would say who wrote the badly titled issue —
a fixture that settled that would answer the question the case asks.

**Since [`0054`](../specs/changes/0054-a-case-names-the-world-it-runs-in.md), every
case says which world it runs in**, and `evalsuite.py` fails one that does not: a
`scaffold_script:`, or `workspace: empty — <why>` in the prompt's frontmatter,
with the reason the empty directory is the fixture. The sitting of 2026-09-17
found five cases — 03, 04, 08, 10, 12 — that presupposed a repository and got
an empty directory in both arms, so Δ compared two refusals and the board
carried the stall as a measurement (#123). The rule does not force a fixture on a
conversation; it forces the sentence. Twelve cases were converted in that change
and six declared empty, each after reading its prompt. The runner also says, after
its table, when a skill-tagged case's plugin arm never fired.

## When a case needs a person

The skills are sittings. `setup` surveys, lists what it would write, asks six
things only the human knows, and waits; `refine-spec` asks what the person was
trying to do; `doctor` hands back a record and a question. Measured over one
turn, each of those measures its first question and nothing after it. That is
what the sitting of 2026-09-17 read on the flagship: three plugin sessions did
exactly what `setup` does in the repository this plugin was built against —
survey, list, ask — and the harness had nobody to say *go*, so six of ten
graders read 0 of 3 in both arms
([#133](https://github.com/sargismarkosyan/livespec/issues/133)). Since
[`0058`](../specs/changes/0058-a-case-is-a-sitting-not-a-turn.md) a case may
bring the person it would have had:

- `person.md` beside the prompt — frontmatter `replies:`, the rounds after the
  first (two when it says nothing), and a body that is **the sheet**: what the
  human knows, in their voice. A sheet with nothing on it fails the suite gate;
- the runner keeps the session's stdin open (`claude -p --input-format
  stream-json`), and after each result — while rounds remain — asks the judge
  model to answer as that person, held to a two-field reply and one standing
  instruction: answer only from the sheet; anything the sheet does not settle
  is *your call*; nothing asked, nothing said; a message that waits on nobody
  is *done*. Done closes stdin; otherwise the reply is the next user message;
- **the sheet answers; it never volunteers.** A fact the session never asks for
  never reaches it — which is what lets `16` carry the answer to *what proves a
  rule here* and still grade whether the question was asked;
- both arms get the same person, or Δ compares two different questions; each
  reply is a `person` line in the transcript and a `PERSON:` line in the
  judge's digest, and each call is a line in the bill's ledger;
- `max_turns` applies per round, as the CLI applies it, and `timeout_seconds`
  bounds the sitting. **A round that hits its ceiling is a finished round**, not
  a harness error: the CLI exits 1 with `error_max_turns`, and what the round
  wrote is exactly what the judge should see — the digest says where it
  stopped, the last message stands as the reply, and the row's metadata carries
  `ceiling`. The second Sonnet pilot lost the flagship's whole sitting to that
  exit code, so `12` now has a hundred turns a round, which is what a setup
  sitting with a shell takes.

**A person the judge cannot reach is a harness error, not an answer.** In the
floor run of 2026-09-25 one of `48`'s plugin sessions asked its four
retrospective questions, promised to play the arc back, and then met
`person: round 1, error: Expecting value: line 1 column 1` — the judge
returned nothing parseable, nobody answered, and the sitting ended there. Three
graders scored 0 against a session that had done exactly what the skill asks,
and the case's plugin arm read 0.80 instead of 1.00. The judge-error rule from
[`0058`](../specs/changes/0058-a-case-is-a-sitting-not-a-turn.md) covers a
verdict that never came back; it does not yet cover a *person* who never
answered, and until it does a row with one of these in it is worth reading the
transcripts for. The number on the board is the measured one either way — a
row edited by hand to say what a run would have said is the one thing worse
than a low row.

`12`, `16` and `41` carried one first; the sitting of 2026-09-20 read `30`,
`31`, `38`, `42` and `43` asking setup's six questions of nobody and `29`,
`33` and `45` stopping at a clarifying question in both arms, so those eight
carry one since. The four journey cases `47`–`50` were written with one,
because the skill they hold is an interview and `48` grades the questions
themselves. `24` and the other doctor cases do not — an audit answers to
the tree — and `09` must never get one, because the stop it grades is the
thing a person would answer. Convert the rest as their runs demand it, the
rule for scaffolds, and read the `PERSON:` lines in the first sitting after
each conversion.

`48`'s first pilot is why a sheet says the number as well as the fact. Asked
how long the gap between sowing and the first tray showing was, the person
answered *about six weeks* from a sheet that says three weeks — a plausible
improvisation that the journey then carried. A sheet holds the fact; the
rounds are the judge's, and anything it can round off, it will.

## When a case needs a shell

`doctor`'s first line is a command, `setup` proves every gate fires before it
hands back, and every one of the reference repository's doctor sittings used
the shell between sixteen and 121 times. A case whose skill runs a tool says
so in `case.yaml`:

- `shell:` — the command prefixes it lends: `[python3, make, git, ls, cat,
  pytest]`. The runner lends `Bash` as `Bash(python3:*)`, `Bash(make:*)` …
  and nothing wider; a command outside the list is refused by the headless
  session, which is what keeps `gh` and `curl` out. `evalsuite.py` fails an
  entry that names an exit itself — and `claude` is one: a session inside the
  session bills the account where the harness cannot see it and hangs on a
  prompt nobody answers, which is how `16`'s second pilot sitting was lost. An entry is a prefix, so a bare `git` lends
  `git push` too — the fixtures carry no remote, and that is what keeps it
  honest;
- every doctor case lends one since the sitting of 2026-09-20, which read
  `32`, `34`, `35` and `36` spending their whole plugin sitting hunting for a
  shell to run the tool with — `printenv`, subagents, `find /` — and
  measuring the hunt; a doctor case without a shell measures nothing about
  the audit;
- `requires:` — the binaries the fixture cannot run without, or
  `module:<name>` for a Python module the path's `python3` must import —
  `24` runs `pytest --cov` and needs `module:pytest_cov`. The runner checks
  them before a config is written and refuses the case, naming the
  requirement, rather than measure its absence. `pytest` is a maintainer-machine
  prerequisite — and a `.venv/` at the repository root is put
  on the path for the run and its sessions, so on a machine that will not take
  a system package, `python3 -m venv .venv && .venv/bin/pip install pytest` is
  the whole of it;
- where the machine has bubblewrap the session also runs inside Claude Code's
  own sandbox with the network closed, the second wall; where it has not, the
  run says so in its first lines and the allow-list is the wall. The fixture
  is a throwaway under `/tmp` either way.

`12`, `16`, `24` and `41` lend one since `0058`; `40` and `44` granted bare
`Bash` before it; `47`–`50` lend `python3`, `git`, `ls` and `cat`, because
`refine` reads the traceability check and `git log` on two folders
before it believes anything about drift. Two things the first Sonnet pilot taught: a command that
expands a variable — `echo $CLAUDE_PLUGIN_ROOT` — is refused by the CLI's own
rule whatever the list says, so a session finds the plugin's tools by the path
the skill hands it rather than by the variable; and `max_turns` is per round,
so a case whose skill runs a tool needs the turns a real sitting takes — `24` hit thirty while finding and running `doctor.py`, then sixty with the audit written and the reply unwritten, and now has a hundred, which is what the reference repository's doctor sittings ran to. The allow-list is not a sandbox — `python3 -c` can open a
socket — and the risk is written in the change spec rather than assumed away.
