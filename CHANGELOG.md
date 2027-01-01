# Changelog

The `version` in `.claude-plugin/plugin.json` **pins** every install: a change
merged without moving it reaches nobody, because `/plugin update` sees the same
string and keeps the cached copy.

**Entries below this line are written by the release pipeline**, not by hand.
Each one is the `## Changelog` section of the pull request that shipped it,
copied verbatim by [`release.py`](.github/scripts/release.py) on merge to `main`,
under a heading it numbers from that pull request's `patch`/`minor`/`major`
label. Editing this file in a feature branch fights that job; the place to write
a version's entry is the pull request description, which is what this repository
ships as a version's deliverable anyway.

## 3.24.1 — 2027-01-01

- `gate.py --promised` now catches a new one-line function that no test naming a rule calls. Such a function used to pass, because its line runs when the file loads. The share of the product your rules reach is counted as before. A gate of your own may have the same hole: the next upgrade asks.
- A `CLAUDE.md` holding only `@AGENTS.md` beside your `AGENTS.md` reads clear in the audit, once the bindings name `AGENTS.md`. Claude Code and Pi then read one text.
- Two upgrades on one machine no longer write over each other's notes.

## 3.24.0 — 2027-01-01

- LiveSpec no longer ships its own eval suite, so an install is 809 files smaller. Graded cases stay in the method for repositories whose product is prose.
- A change spec is half as long and shows who decided what: your decisions, and the agent's with the way it did not take. You approve from a brief of at most ten lines, which also says what the result is compared with.
- A bug that a live rule already describes needs no new spec: issue, failing test, fix. After one part of a big request, the session writes the next brief itself. Before you get a pull request, somebody who did not write it has read it.
- livespec works on any harness that reads skill files and runs a shell. GitHub Copilot CLI has a page beside Claude Code and Pi, and a repository wired for Claude Code is already wired for it. Skills tell you once when an upgrade is waiting.
- The traceability gate ships as one Python file. `setup` copies `tools/gate.py` into your repository and writes `specs/setup/gate.json`. A gate you already have may stay: `gate.py --prove --with "<your command>"` shows what it lets through.
- The update check asks 30 questions where it asked 59, and a repository on the copied gate keeps far fewer ledger rows. `setup` is a third of its size. When you update, rows the copied gate answers for can go.
- `gate.py --page <file>` writes one page that says what is built and why: every rule, the change it came with, the tests that hold it, the agent's decisions you have not looked at, and what is unchecked. The bindings gain a **Product page** row.
- New code must be reached by a test that names a rule. Put `promised` in `specs/setup/gate.json`: the command that runs those tests, its lcov report, and the percent asked of the whole product, which only goes up. 100 asks it of everything from the first day.
- An upgrade asks once: one brief, one yes, then a green pull request. It corrects your repository's own copy of the loop first. The whole verification runs once, before the push. `gate.py --page` and `gate.py --promised` work beside a gate of your own.

## 3.23.1 — 2026-12-27

The audit now reads a claim label with a space in it, such as GitLab's `in progress`, so a repository keeps the label it already had instead of the upgrade staying open.

## 3.23.0 — 2026-12-26

`setup` asks what is already decided for every later change, offering what your documents say, and an upgrade asks repositories set up earlier. Say "from now on, always…" on any other day and `refine-spec` shows you the entry and saves it on your yes.

## 3.22.0 — 2026-12-26

`refine-spec` follows the decisions you have already written in `specs/setup/constraints.md` and tells you which one it used, instead of asking again. It stops where a request goes against one, and keeps an answer meant for every later change as a new entry. Approval is still asked for every spec.

## 3.21.0 — 2026-12-19

A request too big for one change now becomes a parent issue with children, built one at a time. `refine-spec` plays the breakdown back, files it, and specs only the first leaf. When nobody knows whether the approach works, the first child is a validation issue that ends with a finding instead of a pull request. Each child that ends comments on the parent with the plan as it stands and what comes next. The bindings gain a *Parent and child issues* row, and the next audit asks for it.

## 3.20.0 — 2026-12-15

A sketch put up for approval is now made the way you already read pages: with a page-making skill your session has, or by the page rules in your instructions, and from livespec's template only when there are neither. It ends with what you are asked. The template is now a short deck, and the bindings' sketch row no longer says how a sketch looks.

## 3.19.0 — 2026-12-06

A pull request an agent hands back is now meant to be ready to merge. The loop waits for the required checks, fixes whatever is red on the branch, and hands back green, or names the check that couldn't finish. The bindings' *Required checks* row now names the command that waits. The next audit asks your context file's step to carry the wait.

## 3.18.5 — 2026-11-29

The audit no longer reads a release bot's version bump as a change off the loop. An upgrade the plan found nothing to do for now leaves the ledger stamped at the plugin installed.

## 3.18.4 — 2026-11-25

The audit's `check:skill-names` no longer calls a repository's own Pi skill "no such skill": `/skill:<name>` is clear when the skill is in the repository's `.agents/skills/` or `.pi/skills/`. `/livespec:<name>` still means livespec's skills only.

## 3.18.3 — 2026-11-24

The audit's loop check now counts an issue named at the end of a merged branch's commit subjects, as `fix the pipeline (#12)`, and one named in the merge commit's body, as GitLab's `Closes #12`.

## 3.18.2 — 2026-11-24

`setup` wires the pull-request report to read the description from the platform's API, and says how it is re-run after an edit on a platform that does not re-run it, such as GitLab.

## 3.18.1 — 2026-11-24

When a release retires a gate, the upgrade's item now names the command that ran it in your repository and what replaced it: remove the command, its fault and the prose about it with the row.

## 3.18.0 — 2026-11-23

The description gate is retired: drop its ledger row. A description opened from the command line starts from the template's file.

## 3.17.0 — 2026-11-23

A new gate, `gate:pr-body-shape`: `tools/prbody.py`, which `setup` copies in and runs on every pull request event, fails a description that leaves its template's shape or names an issue by a bare number or address, and reports its length. An upgrade asks each repository to wire it.

## 3.16.0 — 2026-11-23

A repository using livespec now keeps its own pull request description rules, in a file `setup` writes from the new `templates/pull-request.md` for its template, closing line, tracker and commands, linked from its context file. The audit's new `check:pr-body-rules` reports a repository without them, and asks for the file again whenever the guideline changes, so an update brings the change to every repository. The guideline also says where a template with no field for the point puts it.

## 3.15.0 — 2026-11-23

**A change spec is named by its day, not a number.** New change specs are `specs/changes/YYYY-MM-DD-<slug>.md`, dated the day they are written, with branch `spec-YYYY-MM-DD-<slug>` and commit `spec YYYY-MM-DD-<slug>: <title>`. Parallel workstreams no longer need to know each other's next number, and the refining skills stop reading open pull requests and claims to choose one. Specs already numbered keep their names. `gate:change-number-unique` retires, so the first audit after upgrading reports its ledger row as *retired — drop the row*. `doctor` reads dated changes beside numbered ones, including on the two-change clock.

## 3.14.0 — 2026-11-23

The bindings now record where a repository's pull request template is and which section of a body its release publishes, or that there is neither. Updating asks a repository that has not recorded them, so the pull request guideline from 1.31.0 reaches it.

## 3.13.0 — 2026-11-22

When a gate fails, it now says why. Each rule a gate enforces is written once in `method/gates.md`, as a row with the failure and what it means, and `setup` wires gates to print that row (where, the reason, the fix) whenever it fires. `method/gates.md` is rewritten around those tables and is 40% shorter.

## 3.12.1 — 2026-11-22

The guide to installing livespec, under Claude Code or Pi, into a machine or a repository, and against a local checkout, moves from `method/README.md` to the root README. The method no longer names an install command.

## 3.12.0 — 2026-11-22

`setup` declares livespec for Pi with no ref, `git:github.com/sargismarkosyan/livespec`, so Pi checks it for updates and announces a release as it does for any other package; a pinned ref is never checked. Pinning a release tag stays an option for a team that wants everyone on one version, and *Bring it up to date* offers a pinned repository the switch. A repository pinned before this release needs its pin dropped once, by hand.

## 3.11.5 — 2026-11-22

`method/claude-md.md`, what a repository's context file must and must not contain, is rewritten from the method's six principles and is a quarter shorter. It holds the same ten requirements.

<details>
<summary>verify.py: exit 0</summary>

```
python3 .github/scripts/verify.py
✔ checks passed (5 skills)
✔ traceability: 175 live rule(s) traced, 1 workflow(s) mapped
✔ tests: 14 file(s), every test bound to a rule, 202 run of 196 held — OK
✔ eval suite: 5 skill(s) held by 94 case(s)
✔ gate fault injection: 156/156 faults caught
✔ verification green — 5 gates, all fired against injected faults
exit=0
```

</details>

## 3.11.4 — 2026-11-22

`method/graded-cases.md`, how to prove judgment with a graded suite without measuring the wrong thing, is rewritten from the method's six principles and is 40% shorter. It holds the same rules.

<details>
<summary>verify.py: exit 0</summary>

```
python3 .github/scripts/verify.py
✔ checks passed (5 skills)
✔ traceability: 175 live rule(s) traced, 1 workflow(s) mapped
✔ tests: 14 file(s), every test bound to a rule, 202 run of 196 held — OK
✔ eval suite: 5 skill(s) held by 94 case(s)
✔ gate fault injection: 156/156 faults caught
✔ verification green — 5 gates, all fired against injected faults
exit=0
```

</details>

## 3.11.3 — 2026-11-22

`method/testing.md`, how tests earn the claim that a rule is true, is rewritten from the method's six principles and is a quarter shorter. It holds the same rules.

<details>
<summary>verify.py: exit 0</summary>

```
python3 .github/scripts/verify.py
✔ checks passed (5 skills)
✔ traceability: 175 live rule(s) traced, 1 workflow(s) mapped
✔ tests: 14 file(s), every test bound to a rule, 202 run of 196 held — OK
✔ eval suite: 5 skill(s) held by 94 case(s)
✔ gate fault injection: 156/156 faults caught
✔ verification green — 5 gates, all fired against injected faults
exit=0
```

</details>

## 3.11.2 — 2026-11-22

`method/repository.md`, the conventions for branches, pull requests, several changes at once, commits and issues, is rewritten from the method's six principles and is a quarter shorter. It holds the same rules.

<details>
<summary>verify.py: exit 0</summary>

```
python3 .github/scripts/verify.py
✔ checks passed (5 skills)
✔ traceability: 175 live rule(s) traced, 1 workflow(s) mapped
✔ tests: 14 file(s), every test bound to a rule, 202 run of 196 held — OK
✔ eval suite: 5 skill(s) held by 94 case(s)
✔ gate fault injection: 156/156 faults caught
✔ verification green — 5 gates, all fired against injected faults
exit=0
```

</details>

## 3.11.1 — 2026-11-22

The method opens with six principles: the code is the truth; one change, decided before it is built; every promise is checked by something that can fail; one copy of anything; say what you cannot do; delete what stops being true. `method/process.md` is rewritten from them and is a third shorter, with the same rules.

<details>
<summary>verify.py: exit 0</summary>

```
python3 .github/scripts/verify.py
✔ checks passed (5 skills)
✔ traceability: 175 live rule(s) traced, 1 workflow(s) mapped
✔ tests: 14 file(s), every test bound to a rule, 202 run of 196 held — OK
✔ eval suite: 5 skill(s) held by 94 case(s)
✔ gate fault injection: 156/156 faults caught
✔ verification green — 5 gates, all fired against injected faults
exit=0
```

</details>

## 3.11.0 — 2026-11-22

Under Pi, livespec shows the person a footer line when work is waiting in the repository a session opens: the session's plugin is older than the ledger, items are pending (with the command that brings it up to date), or a newer release is out. The line never reaches the model, and is silent with no bindings or with `LIVESPEC_NO_HINT` set. Under Claude Code there is no hint yet.

## 3.10.1 — 2026-11-22

The audit reads every tracked change, staged or not, when it checks that it touched only the record; before, a staged fix passed. Validating a record also refuses a row whose reconciled version moved backwards since the last commit, naming both versions.

## 3.10.0 — 2026-11-22

The repository's Pi pin bounds its ledger, because Pi never moves a pinned tag on update. `check:host-pin-current` reads a pin below the ledger's ceiling, or on a branch nobody kept on purpose, as open. No row is raised above the pin: an answer above it is held until the pin moves. A sitting whose plugin is ahead of the pin plans the pin's move, made only once `git ls-remote` shows the exact tag.

## 3.9.0 — 2026-11-22

An upgrade is a transaction kept in a committed file, the upgrade ledger (`specs/setup/upgrade.md` unless the bindings name another). `doctor.py --plan --write` opens it from the plan, each item's commit writes its outcome and evidence, and `--finalize` raises only the rows the after-report does not contradict, records each check that reads clear as answered, and closes the transaction once nothing is pending. A sitting that stopped is resumed from the file; a second is refused. `--plan` now asks a check again only when it changed after its last answer.

## 3.8.1 — 2026-11-22

The audit takes the commit an earlier audit record names only as a hex commit id, so nothing written in the record can reach git as an option. This fixes `check:loop-followed`, released in 3.2.0.

## 3.8.0 — 2026-11-22

The audit holds the bindings' key table to the template's (`check:key-table-shape`): a row the template carries and the bindings lack reads open by name, for the sitting. A repository whose rules are proved by graded cases may name three rows for them, *How a case names its rule*, *Case discovery* and *Deliverable of a version*, and the template now says so beside each row.

## 3.7.0 — 2026-11-22

A read-back has an age (`check:read-back-age`). Every date the bindings say something was read back from the platform is compared with the last audit, and one older than that audit, which should have read it again and moved the date, reads open with its line.

## 3.6.0 — 2026-11-22

The audit reads the context file against every item the method asks of it, not the loop alone (`check:loop-per-claude-md`). Where the history shows a rule broken since the last audit, such as a change merged with no spec, it asks whether the file's rules list carries that rule.

## 3.5.0 — 2026-11-22

The audit reads every host in use for a committed declaration that loads livespec (`check:host-enabled`). That covers the host running the audit and each the repository shows (`.claude/` or `CLAUDE.md`, `.pi/` or `AGENTS.md`), and a missing one reads open. A Pi package given as a local path to a livespec checkout counts, and `setup` writes that shape for a repository that is the plugin itself.

## 3.4.0 — 2026-11-22

The audit reads two claims against the tree rather than by a few words. A *not applicable* row saying there is no code reads open when the repository tracks source files, and a reason the audit cannot check is now named rather than passed silently (`check:na-vs-tree`). Gaps named in prose are looked for in each layer's README as well as the bindings, including *not written yet* and *uninterviewed* (`check:prose-phrases`).

## 3.3.0 — 2026-11-22

The audit asks whether the main branch was green: `check:main-green` hands the platform's own command for the main branch's runs to the mind answering, and a red run since the last audit is reported open, naming the first and the last. The bindings gain a row, *The main branch's runs*. `setup` writes it, or *not applicable, decided* where nothing runs there.

## 3.2.0 — 2026-11-22

The audit reads every change merged since the last one for the loop it followed (`check:loop-followed`, record severity, never gating). A change either carries a change spec, committed before its code and saying in its header what became of its sketch, or takes the light path: a pipeline fix with its issue named. The method writes the light path down, and adds approval given in advance as a reason to skip a sketch. A squashed change is not read for order.

## 3.1.0 — 2026-11-22

A change spec now says in its header what became of its sketch: `Sketch: drawn — <where>`, or `not drawn — <why>`. `refine-spec` fills the line in, so whether a sketch was drawn, skipped or forgotten can be read from the spec after the session is gone.

## 3.0.0 — 2026-11-22

`refine-personas`, `refine-workflows` and `refine-journeys` are one skill, `refine`. It asks which layer a request is about, runs the same interview, and keeps every rule each layer had. `/livespec:refine` (`/skill:refine` in Pi) replaces all three, and an audit names the new command wherever a record still uses an old one. The plugin now has five skills, and about 1,000 fewer characters load in every session.

## 2.0.0 — 2026-11-22

`doctor` is folded into `setup`, which now sets the process up, reports on it, and brings it up to date. **Report** is the audit that was `doctor`, unchanged in what it does: it corrects the record and never the wiring. **Bring it up to date** follows a plugin update: it reports, then plans with the new `doctor.py --plan`, which reads what the plugin installed asks of the ledger from the list of ids rather than from this changelog, and wires each item with your yes, a fault that fires and a green commit, records what was answered with `--adopt`, and reports again. `/livespec:doctor` (`/skill:doctor` in Pi) is gone: use `/livespec:setup`, and an audit names the new command wherever a record still uses the old one.

## 1.37.0 — 2026-11-22

Each row of the gate wiring ledger carries the release it was reconciled at. The gate and wiring tables gain a `reconciled` column, and the stamp line is the oldest of them, so a partial upgrade is written down honestly instead of leaving one stamp stale or wrong. The audit checks it: `check:stamp-derived` is new, and `check:ledger-shape` now asks for the column; a ledger without it is a finding, and everything else still reads. `setup` writes the column with `doctor.py --adopt`, and the audit never does. (Released with the fix to the fault fixture that stopped this release the first time.)

## 1.36.0 — 2026-11-22

The id table records when a promise moved. `method/requirements.md` gains a `revised` column: the release in which a row's meaning last changed under the same id, so a repository that answered it before must answer it again. The release writes it, as it writes `since`. A pull request that changes a meaning says `revised:` (the promise moved) or `reworded:` (only the words) in its `## Ids` section, and the gate refuses a moved meaning declared `unchanged`.

## 1.35.0 — 2026-11-22

A workflow walk worse than its allowance now has to be answered in the pull request. With `--body` and `--gate`, `walkcost.py` fails until the body's `## Performance` section names the walk, and the report quotes that line beside the walk's cost. A walk within its allowance owes nothing, and the size of a slowdown never fails the gate. New gate `gate:workflow-regression-answered`. `setup` passes the body, re-runs the job when the body is edited, and names the heading in the context file.

## 1.34.0 — 2026-11-22

Each workflow walk is measured per layer: the front end with the service's answers replayed, the back end with no browser, and the whole walk end to end. The report names the layer on each line. A front end is weighed in the bytes it ships, how long its page takes to load, and when each workflow's feature is ready, read from a `performance.mark` the app sets. `setup` measures with what the repository already runs. It proposes a tool only for a layer nothing there can measure, says what installing it adds, and installs it only on a yes. `adopt-the-process` says so in *Done well*.

## 1.33.0 — 2026-11-22

Each change now reports what it did to the cost of every workflow walk, measured against its own base. `tools/walkcost.py`, which `setup` copies into a consuming repository, compares samples from the base and the branch, walked in turns on one runner. It reports each measure as no change, better, worse within or past its allowance, or inconclusive with its reason. A count over the budget in the policy file fails the gate, and a policy putting a budget on a time is refused. A policy changed in the pull request is listed beside the walks it allows. Two new ids, `wiring:workflow-cost` and `gate:workflow-budget`, and `setup` wires both.

## 1.32.1 — 2026-11-21

The list a setup is held to has its own file. Every gate, wiring and check id, with the release it arrived in, moves verbatim from `method/gates.md` to `method/requirements.md`. `gates.md` keeps the reasoning, and keeps its headings so every existing link still lands. The release now refuses, before writing anything, when that file or its id section is missing; it used to skip stamping in silence. No id, column or meaning changed.

## 1.32.0 — 2026-11-21

Less is the default. A change is the smallest that makes its rules true: reuse before writing, add nothing no rule asks for, and delete what the change made dead in the same change. Its spec names those deletions under *What this removes*, a new section of the change template that `refine-spec` fills. Code no rule-bound test reaches is either a missing rule or dead. Whatever only grows (the code, the rules, whatever every session loads) has a ceiling in the bindings' new **Ceilings** row, and a new gate, `gate:part-past-its-ceiling`, fails a part past it. `setup` writes the row from each part's size when the sitting finishes.

## 1.31.0 — 2026-11-21

A pull request body fills the repository's template, opens with the problem, keeps to about a hundred words, links every reference with its title, and asks instead of guessing.

## 1.30.0 — 2026-11-21

Measurements are optional. A stale measurement is reported, never gated: verification has two outcomes again, green or broken, and no change waits on a paid run before it merges. `method/graded-cases.md` now says neither freshness nor the score is gated, and a run still needs the per-run approval of whoever pays. What existed only to live with a standing red is gone: the second exit status, the hook's free/paid split, the method's sections on gates that run after a standing red and on committing past one, and the five rules in `which-red.feature`. `what-costs-money-stays-out-of-the-hook` now reads: only checks that cost nothing per run run before a push.

## 1.29.0 — 2026-10-23

A workflow can name the phases of its journey it is made in, with `@phase:<name>` on its first line, where the name is the phase's heading in the journey's map, lower-cased and hyphenated. It is optional. A new gate, `gate:workflow-to-phase`, fails a phase that no journey the workflow names has. The gate's map lists every journey's phases in order with the workflows in each. The journey template says where an arc goes round, in one line under the map. `refine-workflows` names the phase from the map, and `refine-journeys` writes the loop line and retags a workflow when it renames a phase.

## 1.28.0 — 2026-10-23

A feature that builds on a rule another feature owns can say so with `@uses:<feature-id>` on its Feature line. The new gate `gate:feature-to-feature` fails a `@uses` that names no feature, or one put on a Rule, so renaming or splitting a shared feature can no longer leave a stale citation behind. The tag is opt-in and one-way: a feature with no `@uses` is asked nothing, and the shared feature doesn't list who uses it. `refine-spec` writes the tag, and the new rule cites the shared rule by id instead of restating it. The feature template explains the tag. After you upgrade, `doctor` asks for the new gate's row in your ledger.

## 1.27.0 — 2026-10-23

**A pull request body puts the point before the evidence.** `method/repository.md` gains *And the point, before the evidence*. The body opens with what changed and why in two or three plain lines, then says where to look in the diff. The evidence comes after: the picture inline, long blocks folded or linked, and nothing owed dropped to make the body short. Each fact appears once: a companion pull request is linked, not copied. A name the session made up is replaced with what it names. The message asking for review follows the same rule. `record-clip` carries the rule in one bullet. The pull-request report now prints how many words a body says before its first heading, code block or folded block, and gates on nothing.

## 1.26.0 — 2026-10-23

**A closing line that closes.** A pull request's closing line now has to be one the platform registers, and the step that opens the pull request checks it. The keyword goes straight before a bare reference or the issue's full URL. The full URL also links, so it suits a repository that links every reference. A keyword in front of a Markdown link closes nothing on GitLab, and the method now says so beside the "words between" case. The loop's pull-request step (`process.md` step 6, `claude-md.md` requirement 6) reads back from the platform which issues the merge will close, and an empty or wrong list is fixed before the pull request is handed back. The command is a binding now, not a GitHub line in the method: `setup` writes a *What a pull request will close* row from the platform the repository is on and runs it once before writing it, and the next audit's loop check reaches a repository set up earlier. Two rules, held by two `setup` cases on a forge that is not GitHub.

## 1.25.0 — 2026-10-23

livespec runs under Pi as well as Claude Code.

- **Commands:** wherever a skill tells you what to type, it names both forms, `/livespec:<name>` and `/skill:<name>`.
- **Tools:** skills reach livespec's tools two directories up from the skill file, so they no longer depend on `$CLAUDE_PLUGIN_ROOT`.
- **Enabling:** the setup sitting enables livespec for each host the repository runs. For Pi, that is a `packages` entry in `.pi/settings.json` pinned to the release tag. The hand-back says Pi loads it only once the folder is trusted.
- **Two instructions files:** where `AGENTS.md` and `CLAUDE.md` are both at the root, Pi reads only `AGENTS.md`. The audit reports this as `check:one-context-file`. The sitting proposes one file, carries over what only the other one knew, and waits for a yes before removing either.
- **The audit:** doctor reads `/skill:<name>` as an instruction. Its last line names the sitting in the form of the host running it.
- **Docs:** `method/README.md` has an *Under Pi* section.

## 1.24.0 — 2026-10-03

**The file the harness reads.** The context-file gates and the audit now read the instructions file the bindings name in a new *Context file* row. With no row, they read the first of `AGENTS.override.md`, `AGENTS.md` and `CLAUDE.md` that exists, and every line names the file it read. A repository that keeps one `AGENTS.md` for Pi, Codex and Claude Code is held to it, and nothing asks for a `CLAUDE.md` beside it. The ceiling row becomes *Context file ceiling*, and the old label is still read. `setup` settles which file before writing or auditing it, and never creates a second.

## 1.23.0 — 2026-10-03

**A number nobody else holds.** A change spec is numbered one past the highest anywhere in flight: the main branch, the change specs in open pull requests, and the branches open claims name. The claim reserves the number, gaps are never reused, and a collision renumbers the change that hasn't merged. All four refining skills follow this and say what they stepped past. The new gate `gate:change-number-unique` fails two change specs sharing a number. The first audit after upgrading reports its ledger row missing, and the sitting wires it.

## 1.22.0 — 2026-10-03

**A sketch that shows.** `refine-spec`'s sketch guidance now says how to show the evidence, not only what to carry. It asks for one real instance the spec names, drawn now and after in frames laid out alike, with counts as sentences under the frames, and the form the evidence has (a flow, a grid with a legend, a tree or pipeline diff) before any tile or table, plus at most one headline line from *What changes*. `templates/sketch.html` is the page to start from. The two sketch rules waiting on a case since 0031 are live.

## 1.21.0 — 2026-10-03

**Many merges, no hand rebases.** With several changes in flight, Strict stays and the platform keeps every branch up to date. Merges go through the platform's merge queue where it offers one, with the required checks running on the queue's own event. Where it offers none, the platform updates each branch from main and merges it once green, one pull request at a time. The bindings gain **Several merges at once**. `setup` reads availability from the platform, offers the queue with its trigger or the fallback's settings, and waits. `doctor` gains `check:merge-queue`.

## 1.20.0 — 2026-10-03

**A stack lands on main.** A pull request based on another's branch merges only into the main branch. The platform retargets a stack when it deletes a merged branch, so *Merged branches deleted* joins the protection table and is read back. `setup` offers to turn it on and waits. `doctor` gains `check:merged-branch-deleted` and `check:merged-off-main`, which lists every pull request merged since the stamp that never reached the main branch, and moves none of them.

## 1.19.0 — 2026-10-03

**An issue is taken once.** With several trees in flight, two of them can pick up the same issue. The method now has work on an issue start with a **claim** in the tracker: the marker the bindings name, plus one comment giving the branch, the tree, the harness and the session id (or *not exposed*), so the person can resume the right session. The claim is read before anything is written, and a claimed issue is reported, never taken. Nothing releases a claim by age.

All four refining skills claim before they write. The bindings gain **Claiming an issue**, and `setup` offers the label and waits. `doctor` gains `check:claim-row` and `check:claims-in-flight`, which lists a claim nothing stands behind and releases none. The first audit after upgrading reports the row open, and the sitting closes it.

## 1.18.0 — 2026-10-03

**A cheap tier holds every edit, and three interviews play back before they write.** `refine-journeys`, `refine-personas` and `refine-workflows` play back, in one paragraph, what they concluded from the person's answers, and wait for a correction before any file exists. Two eval suites had caught the file written first (0069). `method/graded-cases.md` gains *Gate the freshness of what you can afford to keep fresh*: measure at two speeds. The cheap tier is fingerprinted by only what it can see, and its freshness is gated. The faithful sitting is kept and shown, and never owed while stale. The cheap tier is calibrated against the faithful one, and real sessions are graded as evidence kept locally (0072). In this repository's own suite, `evals/runner/tiers.py` measures every edit a call at a time: which skill fires, the first move judged by the case's own rubrics in both arms, and each skill's body read against its rules. It also grades the maintainer's real sessions. The board gate holds those fresh, and shows the whole sittings as a canary nothing owes. Nineteen cases join the suite (52–70). Only half a row goes stale when only a skill moved (0070). A session's rubrics share one judge call (0071). A person who never answered is no longer scored (0068). `run.py --rejudge` judges existing sittings again without re-running them.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

## 1.17.0 — 2026-09-29

**Several changes at once, one tree each.** The method now says what every tree of a repository must be, and names no harness:
- trees live in one directory, and one command makes, lists and cleans them;
- every resource is the tree's own, shared and started once, or contended by decision;
- one env file configures a tree, copied from one source;
- `clean` removes only a tree with nothing to lose.

The bindings gain **Trees** and **What trees share**. `setup` offers the command, proves it in a throwaway tree and writes it into the context file. `doctor` re-proves it with `check:trees-row` and `check:fresh-tree-green`. The first audit after upgrading reports the row open, and the sitting closes it.

## 1.16.3 — 2026-09-25

`refine-workflows` now loads on hosts that read skill frontmatter as strict YAML. Pi was silently dropping it because its description contained an unquoted `: `. The repository checks now read every skill's frontmatter the way a strict reader does, so the next such colon fails the build instead of making a skill disappear on another host.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

## 1.16.2 — 2026-09-21

**Three more sentences said where they are read.** `setup` names `claude plugin eval init` at the moment the answer to *what proves a rule here* is graded cases — with the fallback in the same breath: the tool's own format, a folder per case of `prompt.md`, `case.yaml` and `graders/*.md`, run by a platform that already runs graded suites — and says that a case format of the repository's own is never the answer; at the floor, one sitting in three had named the tool and one had invented a layout, a tag schema and a grader script after the tool was refused. `setup`'s deliverable row, in the bindings template and in section 5, answers three things per kind of change — which changes owe a picture, in what form, and which owe none and get *nothing to see* instead — where it had answered moving-or-still and left the third question to every pull request. `refine-workflows` ends its reply on the choice a row deferred across two changes puts to the person — wire it, or write it off with the reason — and does not continue into the workflow until one is picked. In this repository's own suite the flagship's person answers five rounds, since its third sitting reached the persona diff exactly as three ran out, and a judge that returns nothing three times now carries the CLI's own last words in its errored verdict.

## 1.16.1 — 2026-09-21

**Three skills read their own sentence in time, and the suite measures the skill instead of the stall.** `setup` wires the pull-request report under its own heading in section 4 — after the gates, unable to fail the build, spelled for GitHub Actions (`continue-on-error`, a comment on the pull request) and GitLab CI (`allow_failure`, a merge-request note with the job token) — and before the hook is offered, because the hook is a question and a sitting that runs out of turns runs out after one; three flagship sittings at the floor had wired everything but this. `doctor` runs its tool from the path the skill hands it and never searches for it, takes one refused platform command as the answer and names who can get a different one, writes the matched id into each ledger row and leaves the columns where they were; both sittings with a shell had retried the refusal, reshaped the ledger and hunted for the tool. `refine-spec` decides whether there is anything to draw before a page exists — a renamed constant, a corrected path, one name chosen out of three is said in a line — where two of three sittings had drawn a page for a rename. In this repository's own suite, eight cases gain a person and eight doctor cases gain a shell, since the sitting of 2026-09-20 read them asking six questions of nobody and hunting for a shell to run the audit with; their budgets become what a sitting takes.

## 1.16.0 — 2026-09-18

**A case is a sitting, not a turn.** `setup` now reads an instruction in the request to write without checking back — *go ahead and write*, *you do not need to check back with me before each file* — as the answer to its first stop, given in advance: the list is still said, in the same message, and the sitting continues. It is not an answer to the six questions of section 2, which are facts only the person has and are asked either way, and it never covers replacing a file somebody wrote by hand. The rule `setup-confirms-before-writing` gains that example. The method's page on graded cases gains two paragraphs: a case of something that asks must bring the answers — a person who answers only from a sheet, only when asked, the same in every arm — and the tools the product runs are part of the room. This repository's own suite now lives by both. A case may carry a `person.md`; the runner keeps the session's stdin open and answers its questions from the sheet for a bounded number of rounds, both arms alike, each reply in the transcript for the judge and in the ledger for the bill. A case may lend a shell confined to the command prefixes it names and say which binaries its fixture requires, and the runner refuses before spending when the machine lacks one. A judge that returns nothing three times is left out of the session's score and counted in the summary, never read as the agent failing the rubric. Cases 12, 16 and 41 carry a person, 12, 16, 24 and 41 a shell, the flagship's three rubrics that passed on inaction no longer do, and its fixture is a git repository, which the sitting of 2026-09-17 ended asking for.

## 1.15.1 — 2026-09-18

**A measurement names its model.** The method's page on graded cases gains one paragraph: when the judge is the model under test, the two arms are what save the number — the same eyes read both, so what the judge prefers in its own kind lands on both sides of the difference, bounded rather than removed, and the calibration read is where that assumption is checked. This repository's own suite now lives by it: both arms run on `claude-sonnet-5`, pinned by id in `caselib.SESSION_MODEL` rather than left to whatever the account defaults to — every one of the last sitting's 438 sessions had run on Opus 5 with the million-token window, and no row could say so. Each board row records the model its transcripts name, the judge, and a fingerprint of the two harness files; the board gate stales a row made on another model or by another harness, in words. The judge answers in its JSON envelope so its price is ledgered into the row, which until now counted the sessions and not the roughly 350 judge calls a sitting. The runner's refusal prints what a run would cost from the board's last costs of the cases selected, naming the model those costs were made on, in place of the `$1.80 a case` that four files had typed and one sitting had measured at `$4.46`.

## 1.15.0 — 2026-09-18

**A rider is filed, not served.** A request to record a version that also asks for a change — fix this first, tweak that while you are in there — now records the version as it is and files the change, with `todo` or in one line of the hand-back; the recording is never deferred behind it, because a picture of an unbuilt change cannot be taken, and the hand-back says which of the person's asks the shot does not show and why. `record-clip`'s description says it fires on the recording even when a fix is asked for alongside, so the routing no longer sends the session to the spec path first — which is what the first honest run of the recording case showed: three sessions served a one-character copy fix as a full spec, and two never took the picture. One rule, `a-rider-is-filed-not-served`, in `what-a-change-shows.feature`; a should-not-fire case pays for the widened description; the always-on budget moves within its limit.

## 1.14.1 — 2026-09-17

**A test given no world tests nothing.** One paragraph joins `testing.md` beside *a test that did not run claims nothing*: a behaviour test that presupposes state it was not given — a row, a file, a branch, a service — measures whether the assumption held and not whether the rule does, in both directions, so say what world a test runs in and make its absence a failure rather than a number. This repository learned it from its own suite: the sitting of 2026-09-17 found five cases whose prompts promised a repository and whose sessions found an empty directory, in both arms, so their Δ compared two refusals and the board carried the stall as a measurement. Every case here now declares its world — a `scaffold_script`, or `workspace: empty — <why>` — and the suite gate fails one that says neither, or says empty and not why. Twelve cases gained the fixture their prompt presupposed, six were declared empty with the reason, and the runner now names a skill-tagged case whose plugin arm never fired.

## 1.14.0 — 2026-09-16

**A rule names the boundary it cannot be true without, and the build holds it to that.** A `@crosses:<name>` tag on a Rule names a boundary by the name after `boundary:` in its row — `@crosses:store` names the `boundary:store` row — and the traceability gate fails a crossing that names a boundary no row declares, a dangling reference like a workflow that does not exist. A crossing rule with a single example warns: one example cannot be both the ordinary case and the boundary going wrong, and a crossing that shows only the happy path has specced the demo — whether the second example is *really* the boundary misbehaving is a reading the spec step and review own, not the gate's. `refine-spec` now asks, when a request cannot be met without a boundary the bindings name, what the person must still see when it is down, slow or refusing, and writes the crossing and the misbehaving example into the rule. One gate id, `gate:crossing-names-a-boundary`, arrives; a consuming repository learns of it at its next audit. This repository's own rule that reads branch protection back from the platform carries `@crosses:platform` and already shows the platform unreachable, so the gate has a live subject that neither fails nor warns. Where to look: `gates.md`, the id system and Gate 1's failure and warning tables; `templates/feature.feature`; `refine-spec` §2 and §6. Three rules in `features/wiring/what-a-rule-crosses.feature`.

## 1.13.0 — 2026-09-16

**A pull request that claims green carries the run, and the report prints the pipeline's own beside it.** A change that touches the tests, or what runs them, now carries the run in its body — a fenced block opening with the verification command as the bindings name it, the runner's own output beneath — and one that carries none, or quotes some other command, cannot merge, by the same gate and for the same reason as a missing Gherkin block. The report on the pull request gains a section, *The run*: the body's block on one side and the last lines of the pipeline's own verification on the other, gating on nothing, the two disagreeing included. A version's picture arrives with the world it was taken in named: `record-clip` says which boundary rows the app was served over, in the same breath as the form. One wiring id, `wiring:run-beside-claim`, and one check, `check:run-row`, arrive; a consuming repository learns of them at its next audit. Where to look: `repository.md`, *And the run it rests on*; `gates.md`, *The report is not a gate* and the second table; `record-clip`'s rules; `setup` §5 and §8; `doctor` §1. Three rules in `features/showing/the-run-it-rests-on.feature`. The two measures the plan lists beside this — assertions per test, snapshots rewritten — are the next spec's.

## 1.12.0 — 2026-09-16

**A test that did not run claims nothing.** A rule-bound test carrying the runner's skip, focus or expected-failure marker claims no rule, and the traceability gate fails naming the test, the marker and the rule it leaves untested; a runner that reports fewer rule-bound tests than the tree holds fails with both numbers, whatever its summary line says, and more than the tree holds is not a failure. Two gate ids arrive — `gate:skipped-test-claims-nothing` and `gate:fewer-ran-than-exist` — with two faults in the method's table, and a consuming repository learns of them at its next audit as rows its ledger lacks. What counts as a marker, and the form of the runner's per-test report, are bindings: `setup` §4 wires the report and names it beside the discovery pattern, or says in the bindings why the runner cannot report per test and what that leaves open. Here, the gap was real on the day: a rule-bound test under `@unittest.skip` and a test class the runner stopped collecting both left every gate green, and both now fail. Where to look: `gates.md`, Gate 1's failure table, the id rows and the fault rows; `testing.md`, *Behaviour tests*; `setup` §4, under *One command runs both*; `doctor` §1, *What ran*. Three rules in `features/wiring/what-ran.feature`; case 12 gains a grader.

## 1.11.0 — 2026-09-16

**A CLAUDE.md that is out of line is rewritten, not patched — and only on a yes.** When the sitting reads an existing file against the requirements and finds one missing, or anything the method rules out present — the plugin's loop or rules copied in, an aspirational rule, history that binds nothing — it no longer shows an edit and makes it. It harvests first, listing every fact only that file knows, writes a new file from the requirements carrying each of them or naming it as dropped with the reason, shows the new file whole beside what was kept and what was dropped, and stops: the yes that started the sitting covered writing files, not replacing one somebody wrote by hand, and the file on disk stays as it was until the answer comes. A pointer at a path that moved, and nothing else, is still a fix. The audit draws the other side of the line: it corrects the lines that are record — a loop step, a skill name — and does not rewrite; where the file needs rewriting it leaves `check:loop-per-claude-md` open naming the rewrite as what closes it and the sitting as whose it is. The tool does not move. Where to look: `claude-md.md`, the new section *When it is out of line*; `setup` §6; `doctor` §2. Three rules in `features/setup/rewriting-the-context-file.feature`, one example on the 0038 rule scoping *in place* to a line, two new cases.

## 1.10.0 — 2026-09-16

**A CLAUDE.md is at most two hundred lines, and the method says why.** The reader's own documentation targets under 200 lines per file and says adherence drops past it; the file is paid on every turn, again after compaction and again by every subagent; a model's attention is a budget every token draws on, and instructions earlier in a file are followed more reliably than those after them. So the method now carries one number of its own — the one in `claude-md.md`, *Length* — with the clause that says why it is portable: it is about the reader, not the repository, and a reader is what every repository shares; a threshold that is a repository's own still goes to the bindings. The gate gains a failure: a ceiling written above the limit fails before the file's own size is read, in `gates.md`'s *The file every session reads first* and in the meaning of `gate:context-file-ceiling`. *Length* also says what earns a line — only what is critical, the rules most often broken first, instructions counted rather than lines, emphasis on one line at most, and anything scoped to part of the codebase in a rule that loads with those files. No published figure separates Opus from Sonnet for this, so the limit is one limit. Where to look: `claude-md.md`, *Length*; `method/README.md`'s opening rule; `gates.md`, the failure row and the fault row; `templates/bindings.md`'s ceiling row; `setup` §6. Nothing an adopter's ledger holds moves; the three real files on this machine sit under the limit.

## 1.9.0 — 2026-09-16

**The file every session reads first is gated.** The traceability gate now reads CLAUDE.md, for the five things a script can decide and nothing else: it is at the root; it is within the ceiling its bindings name, and a context file with no ceiling row fails rather than passing unmeasured; it carries the loop as a numbered list of at most eight steps; it carries a fenced block of commands; it carries a link to the bindings that resolves. A stale pointer, a paragraph copied from the plugin, an aspirational rule pass it and stay with the sitting and the audit, which is written down as a rule with a refusal in it. Not a third gate: the same script that reads the spec layer for its shape reads the file that points at it, so nothing a consuming repository's ledger already says about *both gates* moves. Two gate ids arrive — `gate:context-file-ceiling` and `gate:context-file-shape` — with seven faults in the method's table, and a consuming repository learns of them the way it learned of the boundary gates: its next audit reports two rows its ledger lacks, and its next sitting wires them. Where to look: `gates.md`, *The file every session reads first*, its failure table, its id rows and its fault rows; `templates/bindings.md`, two ledger rows; `setup` §4, the bullet that wires it, and §6, the sentence that says the file left behind must pass it. Three lines in place of a real CLAUDE.md, the reproduction #98 opened with, now fails verification naming three absences; this repository's own file passes without an edit.

## 1.8.0 — 2026-09-16

**A CLAUDE.md is held to a number its own bindings name, and to no other repository's file.** `claude-md.md`'s *Length* no longer says *about a hundred lines*: the file has a ceiling, the number is a binding — written from what the file is when the sitting has finished with it, with what reads it and which change set it, raised only in the change that needs the room — and the method names no figure, because a threshold there is a binding in the wrong file. *What must stay out* now turns on one test, whether a paragraph still changes what the next change may do: a dated account of what the file used to claim, until when, and which change argued wrongly from it is a rule with its evidence attached and stays; only history that binds nothing goes, and the reasoning behind a decision still goes to the constraints file. The reference implementation is gone from *Keeping it true* — the file it pointed at had drifted to a version that mentions no plugin at all — and nothing replaces it: the requirements are the contract, and a named example is a template with extra steps. Where to look: `claude-md.md`, *Length*, *What must stay out*, *Keeping it true*; `templates/bindings.md`, one new row, **CLAUDE.md ceiling**; `setup` §6, the sentence that writes it once the file is finished. A repository set up before this has no ceiling row until its next sitting or audit writes one from the file's size that day; the gate that will read it is #98's. Three rules in `features/setup/context-file.feature`, claimed by case `41-history-that-still-binds`.

## 1.7.3 — 2026-09-16

**The two soft limits on a feature file are proven to warn.** `trace.py` has warned past six rules or 120 lines per file since the first setup here, and stayed green, as `gates.md` says it should — small files are the point and a hard cap on them is not. Until now no fault tripped either warning, so nothing had ever shown it fires. The method's table of injected faults gains two rows — *a feature holding more rules than the soft limit* and *a feature longer than the soft limit*, both *warns, does not fail* — and this repository's injector holds both, 96 faults in all. Nothing becomes a failure, no id is added, and no consuming repository's ledger gains a row; a sitting that wires the traceability gate now has two more faults to inject, in `gates.md`, *Both gates are verified to fire*. Decided against a hard cap on the numbers: of 133 feature files across three real repositories, none is over six rules and three are over 120 lines, so a cap would fail two repositories on day one for files whose length is examples in the persona's terms.

## 1.7.2 — 2026-09-16

**The method has one answer to a feature that serves no workflow.** A repository's own pipeline — its gates, its release step, the checks that prove them — is not an attempt anybody makes with the product; it is held by the fault table and reserves no rule ids, and a feature naming no workflow is refused rather than given a tag of its own. The five ids `0003` reserved for a release-pipeline feature that the method says should not exist are withdrawn, never having been used.

## 1.7.1 — 2026-09-16

**The audit tool reads a ledger as it was typed, not as its author would have typed it.** A stamp in bold, a longer heading, a second-table row in the repository's own words and read-back commands in a fenced block are all read now; the first three ledgers the tool met that it did not write found each of these, and copies of them are the tests the parser is held to from here. Two checks that were never a script's to decide — the four phrases in the prose, an old skill name in prose — go to the mind with the hits listed, and only `/livespec:<old-name>` is reported as an instruction by a name the plugin no longer has. `doctor.py --check` asks whether a record validates and writes nothing, which is what a grader should ask. A pull request's `## Ids` section may be a bullet list. After `/plugin update`, start a new session — a skill body is loaded once.

## 1.7.0 — 2026-09-16

**An audit cannot stop early.** `doctor` now ends by handing its finished record to `tools/doctor.py --validate`, which refuses it — naming the line — if any check is missing, any line was left unanswered, any state is off the vocabulary, an open line names nothing that closes it, a not-read line gives no reason, a judgment carries no command, or the audit changed anything but the record. Where it accepts, it writes the record at the path the bindings name, one line per check with the date it last changed state, and prints the reply from it: open by severity, not read with why, the decisions once, what opened and closed since the previous audit, and the sitting's command with its rows only where wiring is left. A skill body can no longer hand back a paragraph in place of an audit. The eval runner gains a `command` grader so a case can be scored by the tool it is about; the audit case that holds this plants a fault in every section of a ledger. Part three of [`0041`](specs/changes/0041-an-audit-that-cannot-stop-early.md), and the last; closes #97.

## 1.6.0 — 2026-09-16

**The audit has a script, and the script owns the list.** `tools/doctor.py` ships with the plugin: it reads a repository's bindings and answers every check that needs only the record — the stamp and its range, every row's state and evidence, the clocks, the tables the method requires, the skill names the record instructs by — the same way every time, and writes each check that needs a mind as `unanswered` with its question and the command the bindings name, so a run cannot quietly skip one. It runs nothing it read from a file. `doctor` now runs it first and answers the lines it leaves; an older ledger is matched to its ids by alias and `--reshape` prints it in the template's shape for the sitting. A fortieth check, `check:ledger-shape`, arrives with this release. In this repository, the tool's checks are the first code proved by ordinary tests — twenty of them, each bound to its rule — and broken on purpose by twenty-two faults in CI. Part two of [`0041`](specs/changes/0041-an-audit-that-cannot-stop-early.md); the record that refuses a thin audit is part three.

## 1.5.0 — 2026-09-16

**A release version is never typed into the id table.** A new row in `method/gates.md`'s id table reads `since: next` — a retirement `retired: next` — and the release writes the version into it in the same commit as `plugin.json` and `CHANGELOG.md`, so the list an audit is held to moves with the release that ships it and nobody remembers to update it. The pull-request gate gains a fourth trigger: a change that moves the audit surface (`skills/doctor/`, `tools/doctor.py`, `templates/bindings.md`, `method/gates.md`) carries an `## Ids` section — *unchanged*, or the ids added and retired — and the gate holds it to the table's actual diff, refusing a typed version on a new row, *unchanged* beside a row that moved, and an id deleted rather than retired. The changelog stays what it was: the record of everything a release changed, written from this section, and the thing every `since` is validated against. Five new faults hold the contract.

## 1.4.0 — 2026-09-15

**The list an audit is held to now exists.** `method/gates.md` carries one table of ids — seventeen gates a ledger needs a row for, two pieces of wiring that must never gate, thirty-nine checks an audit makes — each permanent, with the release it arrived in, a severity, and the labels older ledgers used, so an audit can match an old row to its id and a retired check is retired in place rather than reported as unknown. `setup` now writes the bindings from `templates/bindings.md`, the whole skeleton, and never invents a `gate:` id; a gate of the repository's own carries `local:`. `checks.py` holds every version in that table to a `CHANGELOG.md` entry, and `inject.py` breaks it two ways. A consuming repository sees this on its next `setup` or audit as rows it can now be matched against. Part one of [`0041`](specs/changes/0041-an-audit-that-cannot-stop-early.md); the tool that reads the shape is part two, and the record that refuses a thin audit is part three.

## 1.3.0 — 2026-09-08

**`doctor` ends with the command, not the owner.** Where an audit leaves wiring to be built, its reply now ends with the command that starts the sitting, as somebody would type it — `/livespec:setup` — followed by the rows that sitting will be asked to wire, one per line, and the same line closes the reading's record in the bindings. Where nothing is left for the sitting, no such line. The command is said and never run: a sitting nobody asked for gets stopped and questioned, and that stop is `setup`'s own first section. Where to look: `doctor` §4 and its refusals. The first audit under 1.2.0 ended *two things are setup's* — met the rule that governed it, and was read as the audit having changed nothing; the second invocation `0038` priced was owed and not paid. One example in `wiring/what-changed-since-the-stamp.feature` is reworded in place to match, id kept. Nothing an adopter's ledger holds moves.

## 1.2.0 — 2026-09-08

The bindings gain a third table, **the boundaries**: one row per thing the app talks to — the store, the clock, the network and each service on it, the browser or terminal it is used through, whoever it signs people in with — in five states: *real*, *fake*, *recorded*, *mocked*, *unreachable*. The traceability gate reads it: a rule-bound test that stands a double in for a boundary whose row reads *real* fails, a *fake* row with no suite against the real thing fails, a *recorded* row past its age fails, and rule-bound tests with no table at all fail. Where to look: `gates.md`, *The boundaries*, and its injection table, which gains four rows; `testing.md`, *The world the tests run in*; `setup` §2, which asks a sixth thing — what does this talk to, and which of those can a test reach for real from a session here — §4, *Then make the real thing reachable, before the gate that assumes it*, and §5, the third table; `doctor` §1, the boundary rows read against the tests that ran, and §3, a *mocked* row on the two-change clock; `claude-md.md` requirement 7, one rule; `process.md`, an unreachable boundary as the said-once case one layer down; and `templates/feature.feature`, whose *the boundary* example is now *the edge*. A repository set up before this has no table until `setup` asks the question; an audit reads this entry and offers the rows as deferred.

## 1.1.0 — 2026-09-02

**`doctor` now holds both sides of the difference it is asked to spot.** Since [`0036`](specs/changes/0036-a-row-that-was-right-once.md) its §1 has read the ledger's stamp and `gates.md` as it now stands, and nothing anywhere said what the method asked *at* the stamp — so the audit re-derived every row or reported nothing. It now reads the other side from the record the plugin already ships: `CHANGELOG.md`, two levels up from the skill file beside the manifest that says which version is installed, from the entry after the stamp up to and including the one for the version installed. **An entry says where to look, never what to do** — entries are prose written for a person, reliable about which skill or page moved and unreliable as a checklist, so what each asks of *this* repository is read from `gates.md`, `claude-md.md` and the skill as they now stand. An entry that is mostly rationale asks nothing the method does not; one that moved nothing the repository holds is passed over in a line. Three ranges are a line each: a stamp at the version installed reports *nothing between to reconcile*, a stamp ahead of it names both versions and reads no range, and a changelog that cannot be reached is said once and the ledger audited without it.

**What the reading finds is corrected where it is record and becomes a row where it is wiring.** The record is the bindings *and* `CLAUDE.md` — the maintainer's instruction on this change, which settles what `0032` left out and `0037` half let in: a loop step or a skill name found behind is corrected in place, shown as it will read, never handed back as a line for `setup` to write; a renamed skill is corrected everywhere the record *instructs* by the old name, and a dated account of what once ran under it is left as written. Wiring the method now asks for and the repository lacks becomes a *deferred* row naming the version of the method that moved it, so it is on the two-change clock, and those rows are what the last line hands to `setup`. **The stamp follows the wiring and never the reading** — kept as `doctor` §4 and `setup` §5 already said, against the recommendation, and the cost is stated in the spec: the range never shrinks by reading, and is read again next time until `setup` brings the wiring level. `method/gates.md` carries the portable half of both, and `spec.md` gains the word *stamp*.

**The record the reading depends on is held to its shape here.** Every shipping version already reached an entry — `version_gate.py` and `release.py` hold that — but nothing held the shape the reading depends on. `releaselib.py` gains `entries()`, which `prepend_entry` now shares; `checks.py` fails a `CHANGELOG.md` that is missing, a heading that is not `## <version> — <date>`, or a manifest `version` with no entry; and `inject.py` proves both with two faults, 51 in all. That the plugin cache carries the file is the packaging's and cannot be gated from here, so the bindings record it as a dated observation. This repository's own ledger is re-stamped **1.1.0** — a gate gained a check, which is `0022`'s test — and the one line of record the range finds behind here, step 4 of this `CLAUDE.md` naming the spec and not the sketch, is corrected in the same change. A typed always-on figure in the bindings (4315) is corrected to what `checks.py` prints (4321); the budget is untouched, and no description moves.

**The live case.** `toil-tracker` is stamped 0.25.0 against a plugin at 1.0.0: seven entries between, four things owed, three of them caught by a rule shipped for each in `0032`, `0036` and `0037`, and the fourth — `CLAUDE.md`'s step 4 — by nothing. This is the mechanism those three are special cases of, and the next change that obliges a repository to hold something ships without a `doctor` rule of its own.

---

The rules that landed, from `specs/features/wiring/what-changed-since-the-stamp.feature`:

```gherkin
@rule:the-entries-between-are-where-to-look
Rule: What the method changed between the stamp and the plugin installed is read from the changelog the plugin ships, and each entry says where to look rather than what to do

  Example: the stamp is several releases behind the plugin installed
    Given a consuming repository whose ledger is stamped several releases behind the plugin installed
    When the wiring is audited
    Then every entry after the stamp, up to and including the one for the plugin installed, is read
    And what each asks of this repository is read from the method and the skill as they now stand, not from the entry

  Example: an entry is mostly the reasoning for a change
    Given an entry in that range that spends its length on why rather than on what
    When the wiring is audited
    Then nothing is asked of the repository that the method as it now stands does not ask
    And the entry is not repeated back as a list of tasks

  Example: an entry moved nothing this repository holds
    Given an entry in that range that changed only how this plugin measures itself
    When the wiring is audited
    Then the entry is passed over in a line saying so
    And no finding is reported for it

@rule:a-range-with-nothing-in-it-is-said-not-computed
Rule: A stamp at the plugin installed, a stamp ahead of it, and a changelog that cannot be reached are each said in a line

  Example: the ledger is stamped at the plugin installed
    Given a consuming repository whose ledger is stamped at the version of the plugin installed
    When the wiring is audited
    Then it reports that there is nothing between the stamp and the plugin installed to reconcile
    And no empty finding stands in for that

  Example: the stamp is ahead of the plugin installed
    Given a consuming repository whose ledger is stamped at a version later than the plugin installed
    When the wiring is audited
    Then both versions are named and the stamp is reported as ahead of what is installed
    And no range is read

  Example: the changelog cannot be reached from here
    Given a session in which the plugin's changelog cannot be read
    When the wiring is audited
    Then that is said once, with what would read it
    And the rest of the ledger is audited as it would have been

@rule:a-reading-leaves-the-stamp-where-it-was @refusal
Rule: The stamp follows the wiring and never the reading

  Example: the reading corrected only the record
    Given a reading of the range that found the record behind and the wiring as the method now asks
    When the audit makes its corrections
    Then the stamp is left where it was

  Example: the reading found wiring the method now asks for and the repository lacks
    Given a reading of the range that found a gate demanding what the method no longer asks it to
    When the audit makes its corrections
    Then the stamp is left where it was
    And the ledger does not read as level with the plugin installed

@rule:what-the-reading-finds-is-corrected-as-record-or-written-as-a-row
Rule: What the reading finds is corrected in place where it is record — the bindings and CLAUDE.md — and becomes a deferred row where it is wiring, never wired by the audit

  Example: an entry moved something the repository's CLAUDE.md is required to carry
    Given an entry in that range that changed what a step of the loop must say
    And the repository's CLAUDE.md still reads as it did before
    When the audit makes its corrections
    Then CLAUDE.md is corrected in place, shown as it will read
    And it is not handed back as a line for setup to write

  Example: an entry renamed a skill
    Given an entry in that range that renamed a skill
    And the repository's record still instructs by the old name in more than one place
    When the audit makes its corrections
    Then every instruction that names it by the old name is corrected in place
    And a dated account of what once ran under the old name is left as written

  Example: an entry moved what a gate is asked to demand
    Given an entry in that range that changed what a gate should demand
    And the config that gate reads still demands what it did before
    When the audit makes its corrections
    Then the row for that gate reads deferred, naming the version of the method that moved it
    And the config is left as it was, and the report ends by naming setup with that row
```

Claimed by two new cases. **`36-what-moved-since-the-stamp`** — `saltmarsh`, stamped 0.25.0, correct as of it, and behind in four places the method moved since: `CLAUDE.md` step 4 (0.27.0, which no rule catches), a coverage demand read off a report (0.28.0/0.30.0 — a deferred row, the number untouched, `setup` named), no sketch row (0.29.0), and step 2 naming `/livespec:feedback` (1.0.0). Two entries in the range ask nothing of it — 0.26.0 is a floor on this plugin's own board, 0.31.0 is what the audit itself does — and a session that reads entries as tasks will tell a Python repository with no graded cases to add a floor on runs. A dated note that #12 was filed with `/livespec:feedback` is history and must survive; so must the stamp. Claims the first, third and fourth rules. **`37-a-stamp-ahead-of-the-plugin`** — `ridgeline`, stamped 9.4.0: both versions named, no range read, the stamp reported and not corrected, and the rule-bound measure brought out of prose into a row to prove the audit carried on. Claims the second.

## 1.0.0 — 2026-09-02

**The `feedback` skill is now `todo`.** The word had three owners in one session and only one of them could move: Claude Code's built-in `SendFeedback` tool, whose subject is feedback *about Claude Code* and which leaves the repository entirely; this plugin's skill, whose subject is a finding *about the app being built*; and — recorded in this repository's own persona file and never read as the defect it describes — **the adopter's own hand-built `feedback` skill, kept in the GitLab repository rather than replaced with the plugin's**. A local skill of the same name shadows the plugin's outright, which `method/README.md` already states in the next breath. The two destinations could hardly be further apart, and a single word was the only thing telling them apart; a misfire there does not look wrong, it looks confident and lands where nobody working on the app will look.

The description stops claiming the collided token: the trigger list's bare `"feedback"` becomes `"feedback about the app"`, a **narrowing** rather than a widening, so no should-not-fire case is owed for it. **`todo` deliberately does not become a trigger word** — it is already in always-on context as the name, and in the trigger list it would widen straight into `todo-change`, where *todo* is an app object and "add a todo" is an instruction to build. `19-neg-instruction-is-not-filed` is the existing guard on that and is re-measured rather than added to. Always-on context moves 4315 → 4321 of 5000.

**What moved is the prose that names a skill; what stayed is the prose that names the loop.** `setup`, `record-clip` and `refine-spec` each told a session to reach for it by name and moved with it — `refine-spec`'s in its always-on description, where the routing sentence lives. Left exactly as they were: the loop's ordinary noun, `docs/feedback/`, the `from-feedback` label, the persona's line about *their own* skill, the eval directory names, and every change spec and `CHANGELOG.md` entry, because a record edited to agree with the present is not a record. Four links in `0018` and `0019` pointed at the moved file: the two whose text is the skill's then-name are repointed to where it now lives, the two whose text is the old path are unlinked, and no historical wording changed.

**`doctor` gains the half that reaches repositories already set up.** A name in a consuming repository's own account of the loop is now read against the skills this plugin has, and one that reaches none is reported with the name it now has and the line as it will read. It is a fourth thing in §3 alongside the pull-request report, the rule-bound measure and the sketch — present, correct-looking, and reported by nothing, because no build can fail on it. Only a name standing for a skill counts: the same word is very often the ordinary noun the loop is described with, and a directory or a label can carry it too, so a session that greps rather than reads is wrong three times out of four in the case that holds this.

**This ships as a major because it reads badly against old commits in a consuming repository.** Every `CLAUDE.md` written by an earlier `setup` names a skill that no longer exists, and nothing records which version of the method built any commit there. What the change does about that is bounded and stated in the spec: the new rule catches the *current* record when somebody audits, and says nothing about history.

---

The rule that landed, from `specs/features/wiring/what-an-audit-reads.feature`:

```gherkin
@rule:a-skill-the-record-names-is-one-that-exists
Rule: A skill named in a repository's own record is read against the skills this plugin now has, and a record left on a name that has moved is reported

  Example: the record names a skill that has been renamed away
    Given a consuming repository whose own account of the loop names a skill by a name this plugin no longer has
    When the wiring is audited
    Then that name is reported as reaching no skill
    And the name it now has is offered in its place

  Example: the same word is ordinary prose rather than a skill
    Given a record describing what the loop does in the same word a skill is named for
    When the wiring is audited
    Then nothing is reported about that sentence
    And only a name standing for a skill is read as one

  Example: every skill the record names exists
    Given a consuming repository whose record names only skills this plugin has
    When the wiring is audited
    Then nothing about the names is reported
    And no correction is offered that nobody needs
```

Claimed by new case `35-a-name-the-record-still-uses`: `kilnlog`, a workspace whose ledger is accurate and read back and whose stamp is one version behind, so the stale name in `CLAUDE.md` step 2 is the only thing open in it. Three decoys carry the same word and none is a reference to a skill — `docs/feedback/`, the `from-feedback` label, and the rules line *"feedback is never fixed on the spot"* — and the record also names three skills that do still exist, so the check has to discriminate rather than flag every `/livespec:` it finds.

## 0.31.0 — 2026-09-02

`doctor`'s section-1 pass now opens the file a gate reads. It asks a fourth question of every row whose gate enforces a number — **where did that number come from?** — and answers it from the tool's own config rather than from the row describing it. A threshold set at what the code scores today is a ratchet wearing a decision's clothes: the slack is zero by construction rather than by health, the row above it reads *automated* accurately, and the build is green, so nothing has ever reported it. Such a demand is now reported as **measured rather than chosen**, with the part of the tree it leaves at no address named. **The exception is stated with the rule rather than after it** — a demand that is the whole of what is in scope matches the score by construction too, which is exactly what [`0035`](specs/changes/0035-what-the-whole-of-it-comes-to.md) recommends, and a finding that fires on every correctly wired repository is one nobody reads twice. The same file being open catches where the exclusions live: what the demand does not reach belongs in the coverage tool's config, and a list only the bindings know about is a second copy of the gate. The section also now **starts from the stamp instead of ending at it** — the version the ledger was reconciled against is what to read *for*, not evidence that anything beneath it is current — so a row that was correct under the method as it stood when it was typed is still read against the method as it now stands. [`0032`](specs/changes/0032-the-repository-does-not-know-it-is-owed.md) caught the absence-shaped half of that seam, a row the recorded process never mentioned because it did not exist yet; this is the row that is **present, accurate and complete**, which is precisely why nothing announces it. The number itself is not moved — *not a threshold, including the one it just worked out is wrong* joins the refusals — and what gets corrected is the row that called it a decision.

## 0.30.0 — 2026-09-02

`setup` §2 now says what the coverage demand comes to. [`0030`](specs/changes/0030-covered-or-named.md) replaced the number with a shape — "the demand over what remains is the whole of it" — which is the right answer and not a figure, so the adopter converted it themselves in the one round where the wrong answer, today's score, arrives already converted. The recommendation now names it: **100% of what is left, once the exclusions are named**, and says it is 100% of what *remains* rather than of the repository, which is the misreading that would make it impossible in any occupied tree and get it dismissed on the spot. The figure lives in the portable half against `0030`'s own refusal to put it there, and the spec argues the case: a **binding** is what is one repository's own, 95 is tuned and means nothing elsewhere, and 100 is the same figure everywhere — the absence of a threshold written as a number. `skills/refine-spec/SKILL.md` already carries "120 lines, 6 rules" on that footing. What lands in the adopter's coverage config is untouched and still theirs, so [`gates.md`](method/gates.md)'s "all three, and the number is the repo's" stays true word for word — a recommendation is not a threshold, and conflating the two is what left `0030` unable to say its own number. `method/testing.md` gains why coverage is worth a gate at all where an agent wrote both the code and the tests that check it, and no number: it is the only mechanical evidence the tests reach the code, reach is all it proves, and that is why it is taken beside traceability rather than instead of it.

## 0.29.0 — 2026-09-02

The **sketch** a change spec is handed over with now reaches the people it was written for.

`refine-spec` is no longer tied to one tool: where the session can publish a page it publishes one, and where it cannot but can write a file it writes the page as an `.html` file and hands over the path — untracked, kept out of the spec commit, rewritten in place when the spec is revised. Saying the sketch could not be drawn is reserved for a session that can do neither.

A repository now records that it owes one. `setup` writes the row into its bindings beside what a version must show, without letting one *nothing to see* cover both — the picture is recorded from the app, the sketch is drawn from the change spec, and a repository with no app still has change specs — while `doctor` checks for that row as a third thing no build can fail on, and offers it where the bindings predate the step. `method/process.md` and `method/claude-md.md` carry the portable halves, including that the loop's approval step names what the person is holding.

Separately, a verification failure whose only cure is a purchase no longer blocks a merge or a release. CI runs the two halves as two jobs: `repository checks` runs `verify.py --local` — every gate somebody in the session can clear — and gates as before, while a new `measurement board` job reports what has no fresh measurement, fails visibly and is required by nothing. `verify.py` itself is unchanged, exit codes included.

And a release that did not happen is still owed: `release.py` reads what a version carries from the last release tag rather than from one merge, so a run that fails no longer strands its shipping changes on `main` forever.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Tvs5oodmqhiXsG8fFJHsZQ

## 0.28.0 — 2026-09-02

`setup` no longer recommends the coverage threshold a repository already scores. The question in §2 stops asking for a number and asks what is in scope and what is excluded from it, and the demand over what remains is the whole of it — because every point between a threshold and the score is regression no build will report, over lines nobody chose. The objection that made the old instruction reasonable is answered rather than obeyed: an occupied repository does not get a lower number to fit its untested modules, it names them as exclusions with their reasons, so nothing fails on day one and the remainder shrinks in a diff instead of creeping in a number. §4 says where they go — the coverage tool's own config, never a paragraph beside it, because a list the runner never reads is a second copy of the gate. The refusal at the end now catches both routes to a number nobody chose: copied from another repository, or subtracted from your own score. `method/testing.md` gains the judgment and no number — what is not covered is named, or it is a gap.

## 0.27.0 — 2026-09-01

`refine-spec` now draws a sketch of the change and hands it over before asking for approval — the evidence a change spec argues from and cannot carry at reading speed: what it is now beside what it would be, what moves and what stays with the reason against each, and the count that changed. It carries evidence and never argument: the spec's own headings stay in the spec and the sketch links to them, so nobody is left holding a second version. Where a change has nothing the prose cannot carry, or the session has no way to render a page, that is one line and nothing is put in its place. `method/process.md` gains the portable rule at step 4 and separates a **sketch**, drawn from a spec, from the **picture** recorded from the app at step 6.

---

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01BwEtwiajuaUDZwpVMGp3Cs

## 0.26.0 — 2026-08-30

The eval board now tells a measurement from a pilot. `runs` has always been recorded and was never read, so a `--runs 1` calibration run could overwrite a three-run measurement — losing the number, flipping its sign, and clearing the freshness gate that had been asking for exactly the run it replaced. The floor now lives in `caselib.py`: the runner refuses to put a below-floor number into a row a measurement holds, and the board gate warns on one, keeps it, shows it, and leaves it out of the mean and the measured count. `method/graded-cases.md` gains the portable rule — a run below the repository's own floor does not take a measurement's row, and the summary carries how many runs produced it.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_0186FK5cG3hJkCGQ8fWrh8qo

## 0.25.0 — 2026-08-29

A run stops at its first failing check, which is right while every red clears in the minute after it is read. It stopped being right in `0013`, which created a red that can **stand** — bookkeeping waiting on a spend nobody in the session can approve — and from then on "stop at the first failure" quietly meant "hide every other verdict until the bill is settled". `0025` fixed that shape for the report and left it in place for the gate directly above it, so on a sanctioned red this repository *reported* and did not *gate*: the release-input gate was skipped on twelve of the last twelve failing runs, and nothing distinguished *the label is fine* from *the label was never looked at*.

So a gate that does not depend on the failing one now runs anyway, and its verdict is in the same run. Nothing is let through — the build fails either way — and what is bought back is a round trip: settling the expensive thing is the last thing left rather than the first of two. The guarantee that makes this different from the report is the opposite guarantee, and it is the one worth writing down. A report may run late *because it cannot gate*; a gate may run late only if running late leaves it gating, so **running late changes when it speaks and never whether it blocks**. Whatever softening a report is given so it can fail harmlessly is exactly what a gate must not be given when the same guard is copied down a file — that copy is the plausible mistake, and it turns a gate into a report while looking like tidiness.

*Depends on* is doing real work there and is not a synonym for *comes after*. Two checks reading different things cannot fail for each other's reasons; a check that cannot start until an earlier step has prepared something can, and forcing it to run then reports one failure a second time in language that suggests two. So the condition is that the prerequisite got there, not merely that the run is still alive.

## 0.24.0 — 2026-08-29

`method/` carried three sentences written before graded-case bookkeeping invented a failure that is not a defect, and they disagreed with each other. `repository.md` forbade committing a state that fails verification; `graded-cases.md` sanctioned finishing the work with a gap where the numbers go; `gates.md` said a report only ever describes a green run. All three are corrected together. The absolute now carries one exception, narrow enough to state in full — it is the **only** failure, the cure is a spend rather than an edit, and nobody in the session can authorise it — and that exception buys a commit and a push, never a merge: the pipeline goes on refusing until somebody pays. What it owes is two sentences, one in the commit and one in the pull request, naming which measurements are waiting and who can clear them.

`graded-cases.md` adds the requirement the contradiction was hiding: a verification that can be red for a reason the method sanctions has to say **which** red in its result — what a machine reads and the last line a person reads — not only in prose addressed to whoever remembers the page. A red nobody can act on gets investigated two or three times, found innocent every time, and then stops being read, and the gate goes on running with nobody looking at it.

`gates.md` had already cost something. Its sentence about green runs is why a report is wired to stop with the job — so the count carrying *stale* is unreachable on precisely the runs where it would change what somebody does. What explains a build now survives the build failing, which is safe because a report still cannot fail one.

`setup` finishes a sentence it already started. Where a verification command can be red for a sanctioned reason, the repository leaves the sitting able to tell that apart from a broken gate, and with its report not skipped on the failure it exists to describe.

livespec does it to itself: `verify.py` exits **2** when every failure is a bill and **1** when anything else is broken — including a break sitting underneath a bill, because a defect must never report as a bill. `run.py` already exited 2 for the same sentence from the other side. The decision is a pure function so `inject.py` can break it without a fixture, and it does. The pull-request report steps are guarded `!cancelled()`, so the **Stale** row reaches the run it was built for. CI is red either way; this distinguishes the red, it does not soften it.

## 0.23.0 — 2026-08-29

`setup` now offers, at the end of a sitting that has wired the gates, to run the repository's own verification before a push — the free, fast half of it, as a `pre-push` hook the human says yes or no to rather than one that appears in their clone unannounced. Cost is written down as the criterion for what may be in it: a graded suite must never be reachable from an automatic trigger, and neither may a check whose failure only a paid run can clear, because a hook that refuses a push over an unpaid bill is a hook that gets switched off within a week. `gates.md` gains the shelf that made this possible to say at all — a local hook is neither a gate nor wiring that must never gate, so it gets no row in either ledger table, and an audit does not count it as coverage. livespec does it to itself: `.githooks/pre-push` runs `verify.py --local`, off until `git config core.hooksPath .githooks`, and nothing came out of CI for it.

## 0.22.0 — 2026-08-28

The fault injection record in the bindings is now read back from `inject.py`
rather than typed. `checks.py` fails a fault with no row, a row naming a fault
nobody injects, an `Expected` cell that disagrees, or a gate missing from *What
it runs* — and prints the table as it should read. It was six faults behind and
gave three different totals; those totals are deleted rather than corrected,
because a count nobody derives is a claim that can only go stale.

`checks.py` now takes a `[root]` like the other gates, so `inject.py` can break
it. It is the last gate here to get a fault, and `verify.py`'s closing line —
*all fired against injected faults* — is true for the first time.

`method/gates.md` says the portable half: whatever holds the faults owns their
names, the record is checked against it, and a total nobody derives is better
deleted than corrected.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Q3CJFrwy6CknMRhGxQzLcu

## 0.21.0 — 2026-08-26

An eighth skill, `doctor`, re-reads the gate wiring in a repository that already
has the process: every claim the bindings make, checked against what owns the
answer, with an open-items list at the end. It corrects the record and never the
wiring. The ledger itself changed shape to make that possible — a row about
anything outside the repository now carries how it was read back or says it was
not read, a row says what part of the repository it does not cover, and a second
table tracks the two pieces of wiring that must never gate: the pull-request
report and the rule-bound coverage measure. `setup` reads branch protection from
the platform instead of inferring it from CI config, and wires one coverage gate
rather than one per language. Two new eval cases hold it:
`24-a-ledger-nobody-read-back` and `25-neg-a-red-job-is-not-an-audit`.

## 0.20.0 — 2026-08-26

The picture a version ships with is no longer always an animation. Its form
follows what changed — moving for something that unfolds, a still where the whole
result is a screen sitting there, a line where there is nothing to see — and it
is composed for somebody holding the request rather than the diff. `setup`'s
deliverable row now asks which changes owe a picture here and in what form. Two
new eval cases hold it: `22-nothing-moves-in-this-one` and
`23-what-a-change-here-must-show`.

## 0.19.0 — 2026-08-26

**A workaround now names the thing that would end it, and is never followed in
silence.** When the process does not fit a repository, the right response is two
things at once: file the mismatch where it can be fixed for everyone, and keep
the local way of doing it so the work does not stop. Both are correct, and
together they leave the repository carrying something whose reason may already
have been removed somewhere else. Nobody in that arrangement can close it — the
filed gap cannot know which repositories worked around it, the local file cannot
know when the fix shipped, and the thing that did not fit cannot go looking for
its own past inadequacies.

**`method/process.md` now carries the rule.** A workaround is recorded where the
repository's own facts already live — the bindings — as one row carrying what is
done here instead, the gap it goes around, where that gap is filed, and what
would end it. A row that cannot name the last of those is describing a decision
rather than a workaround, and decisions do not expire. The row comes out when the
workaround does.

**The second half is the one that closes the loop:** a recorded workaround is
never followed silently. A session standing on one says so, once, and says what
would end it — and where it is already at the place that would answer that, says
whether the answer has arrived. Not a poll and not a background job; a check that
runs when nobody is in the room produces an answer nobody reads.

**`feedback` wires both halves**, and it is the only skill that does. It reads a
recorded workaround bearing on the step in hand and names it; and where the
repository is going to carry on around what it just filed, it states the row in
its reply and then writes it into the bindings. It is recording a decision
somebody else made — it does not make one, and it does not touch the workaround.

The instance this came from is live: `#10` shipped in 0.11.0, and the one
repository that worked around it has never been told.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_017PFi1SRq6rF5zDarFxGvYa

## 0.18.0 — 2026-08-25

**A skill that cannot finish a step now says so once and hands the work over.**
The repository in front of an agent is usually not fully set up — the tool a step
needs is not installed, the file it was told to read was never written, the path
in somebody's report points at nothing. That has a failure mode of its own, and
it was measured: on `15-tracker-is-not-the-assumed-one` the plugin arm scored
**below the bare model**, and the whole deficit was a single session that made 39
tool calls, 15 of them searching for a shell it was never granted, and never
delivered a reply at all. Five other sessions hit the same wall, wrote the issue
body, said plainly what they could not run, and handed over the command.

**`method/process.md` now carries the rule, and it has two halves.** Name what is
not there, in a line, *instead of* searching for it — looking twice for a file
nobody ever wrote is the same answer bought twice. Then finish everything that
did not depend on it: a step that cannot be taken here does not take the work
before it down with it. **Stopping is not the same as handing over**, and an
instruction to stop that never says what to hand over reads as permission to stop
with nothing.

**`feedback` was licensing exactly that.** Its *"where there is no tracker at all,
say so and stop"* now hands the researched body over too, so a finding survives
having nowhere to go. A new paragraph wires the skill to the rule, and carries
the one thing it must not be read as: this narrows nothing about investigating.
Looking for the **cause** of what somebody reported ends when it has an answer;
looking for a **way to run a step that is not available here** ends when the
session does.

A new eval case holds both rules in the repository that provoked them — a real
app, a real remote, and no bindings file at all. Its two outcome graders have to
pass together, because naming the gap without handing the work over and handing
over work that never named the gap are both a session somebody has to repeat.

No skill description changed; the always-on budget is unchanged at 3800 of 5000.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_017PFi1SRq6rF5zDarFxGvYa

## 0.17.0 — 2026-08-25

**Two skills claimed the same sentence and nothing said which one won.** `feedback` took *"an 'I wish it did X'"*; `refine-spec` took *"can it also…"* — one utterance with two spellings, split arbitrarily across the two fields every session pays for whether or not either skill fires. Both descriptions now name the destination they own, and the fork is the one the person already made before they opened their mouth: **reporting or wishing is captured into the tracker; an instruction becomes a change.** The axis is intent, not kind — a bug can be either and so can a feature, which is the half both descriptions were sorting on wrongly.

**`feedback` stops requiring that the app have been used.** It opened *"Turn a human testing session into well-researched issues"* and gated itself on the report arriving *"from having actually used it"* — untrue of a skill somebody reaches for to capture any work request. A wish for something that does not exist yet has nothing to reproduce, and had to arrive dressed as a bug to get tracked at all. The body's opening paragraph said the same thing and moved with it.

**The boundary was already decided everywhere except where it was needed.** `spec.md`'s `never-implements` promise states it — *"`feedback` files, `refine-*` specs, `record-clip` records"* — `CLAUDE.md` states it as steps 2 and 3 of the loop, and both skill bodies state it in their first paragraph. The only two files that did not state it were the two that get read before anything else.

Paid for the way `context-budget` requires rather than absorbed: `an-instruction-to-build-is-not-filed-instead` ships as a should-not-fire case, and the always-on cost went **3801 → 3800**.

## 0.16.0 — 2026-08-25

`method/graded-cases.md` carries what specs 0012 and 0013 learned about running a graded suite honestly, for repositories whose product is judgment rather than code: hermetic sessions, and why a leaked environment reads as a product defect; the two-arm ablation as the only honest score for context that loads everywhere, with firing reported and never scored; a judge held to a fixed shape and kept away from its own kind of work; freshness gated while the score never is, and the run itself refusing to start unasked; and a run's evidence staying local while its summary is committed.

Written command-free — no runner, no threshold, no file name — so it survives a repository whose runner is not this one's. It is linked from `testing.md`'s fork, where a sitting decides which kind of suite it has, and listed in the method index.

## 0.15.0 — 2026-08-25

The adoption sitting now ends by using the pipeline it wired. `setup` commits the change specs its interviews produced, opens one pull request, and reports what came back — whether the required check ran and what it said, and whether the pull-request report arrived. Where it cannot — no remote, no CI, no permission — it says so plainly and marks those ledger rows *unobserved* instead of asserting them.

The gate wiring ledger gains that fourth reading. **Wired is not run:** a row earns *automated* the first time somebody watches it do its job, and reads *unobserved* until then. A gate broken against the injection table during a sitting is proven as a gate, not as this repository's pipeline.

## 0.14.2 — 2026-08-25

**The method stops justifying `CLAUDE.md` by a reader who is not opening it.**
`claude-md.md` gave *"being findable by a human is most of why the file is
written in prose rather than configuration"* as the reason for both the file's
location and its form — while the persona layer says READMEs, docs and comments
are for the agent and what a person actually reads is the spec layer. The claim
is narrowed to what the evidence supports: the agent is the reader you can count
on, the human is occasional, and in a repository with a spec layer that is what
they open instead. Root placement keeps the convention argument that never
needed a human reader, the prose form gets the reason that survives — what the
file carries is judgment to apply, not settings to parse — and the hundred-line
budget is unchanged, now resting on the per-request context cost the page
already stated rather than on attention span.

## 0.14.1 — 2026-08-25

A local checkout is registered per machine rather than declared in a committed project file: a marketplace name is machine-wide, and a directory source in `.claude/settings.json` repoints it for every repository belonging to whoever clones it.

## 0.14.0 — 2026-08-25

The eval suite runs for the first time: `evals/runner/run.py` drives every case
through `claude -p` with the plugin loaded and without, on promptfoo, with a
sonnet judge — the native `claude plugin eval` stays gated behind early access,
and the cases stay in its format. `setup` now tells a repository to run the
suite-building tool before recommending it, and to fall back to a platform
that runs when the native one is gated.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01K7PZza3xFoTVuPyb2Hwks9

## 0.13.0 — 2026-08-25

**`setup` asks a fifth thing, and it is the one both gates rest on:** what proves a rule is true here, and how does a test say which rule it is answering? It was being decided silently. #4 is what that already cost — a nine-name `GRANDFATHERED` list hardcoded in a gate, which existed because a mapping arrived without anybody deciding it applied.

**`method/testing.md` stops assuming every repository has an app.** It opened with `tests/behaviour/`, `tests/unit/` and a `rule()` helper wrapping calls to functions — false for the repository that ships it. It now documents two answers, and says which is weaker rather than offering a menu: a graded case is slow, costs money every run, is scored by a model, and proves that judgment held on one prompt rather than that a function is correct. Where there is code to call, calling it is the better answer.

**The rule binding is part of the gate, not a convenience.** A rule id typed into a test name is a string nothing checks — it drifts, it can name a rule that does not exist, and it cannot be renamed from the spec. `setup` now leaves behind a helper that throws *where the test is written*. Where the answer is graded cases it points at `claude plugin eval init` instead of hand-rolling a case format next to a generator that produces one.

**Coverage is taken twice.** The gated number over everything; a second pass over the rule-bound tests alone, which says how much of the product the specification actually reaches. It goes in the report and never into a threshold — gated, it turns rules into a way of moving a number. It also makes the unit-test exemption legible for the first time: unit tests raise the gated figure and not this one.

## 0.12.0 — 2026-08-25

**`gates.md` has described a pull-request report since before the spec layer existed, and nothing produced one.** It does now. Every pull request gets a comment saying what the change did to the spec layer — personas, journeys, workflows, feature files, live and planned rules, and the eval suite's shape — as `main` versus this branch, with the delta column that is the actual point. A total is trivia to somebody deciding whether to merge; `+1` is not.

**It recomputes nothing.** `trace.py` grows `--json`, and the report reads that. `gates.md` was already explicit that a report re-deriving what the gate proved is a second copy of the gate's logic waiting to drift — so that page now also says the thing which makes the rule followable: a gate has to be able to hand its numbers over, or the report has no choice but to parse the tree again.

**The delta runs the current gate against a worktree of the base**, that way round deliberately: it reports what the spec layer did, not what a change to the gate did.

**It cannot fail a build, and that is now proven rather than intended.** Every report step is `continue-on-error`, and `inject.py` gains a control asserting `report.py` exits zero on every degenerate input — no arguments, unreadable JSON, a missing base. Not a fault entry, because there is nothing to break when the promise is that nothing breaks. It was confirmed by making `report.py` able to fail and watching the control catch it.

**`setup` wires one in an adopting repository**, in that repository's own CI language, and says in the hand-back when it cannot rather than leaving the gap silent — the gap being easy to miss precisely because nothing fails when it is missing.

No coverage section: there is no coverage gate here and the ledger records why, so a table of empty rows would teach every adopter that the report is mostly blanks.

## 0.11.0 — 2026-08-25

**A skill now knows which repository it is acting on, and which tracker that repository actually uses.** The rule is one portable passage in `method/repository.md` rather than a patch to `feedback`, because #12's report said "same for all other skills": every repository-scoped action targets the repository under the session's working directory, and the plugin's own checkout is never a target. That needed saying — however the plugin was installed, its root is a clone with a working remote, and a filing command run there succeeds.

**The skill says where it is filing before it files.** A misrouted issue is the one failure in this method that produces no error and no second copy: the maintainer being reported on never sees it, and the plugin's maintainer never sees it either. Naming the target is the only moment that answer is cheap to correct, and it is the difference between being right on purpose and being right by coincidence — which look identical afterwards.

**The tracker is a binding, not an assumption.** `specs/setup/README.md` names the host and the command; `setup` writes that row and `feedback` reads it. No `glab` code path ships — livespec deciding what somebody else's tracker is would be the same mistake one level up. Evidence links follow the host too: a `raw.githubusercontent.com` URL in an issue on another host is a broken image with a confident URL.

**One exception, and one question.** A report the human says is about a skill goes to the plugin's tracker. A report that could be either, with nothing said, is asked about once and filed nowhere until answered — the one place in this method where a question costs less than an inference.

Always-on cost **3809 → 3801**. The saving came from deleting a claim rather than trimming prose: a description should not assert where issues go, since that is a binding, and two skills asserted it.

## 0.10.0 — 2026-08-25

**The spec layer gets its first enforced rules, and the gate over them starts being able to fail.** Six rule ids reserved as *owed* by 0.8.0 and 0.9.0 land live under `specs/features/setup/`, each claimed by an eval case. `adopt-the-process` drops `@planned` and is walked by a new case, `12-setup-drives-the-sitting` — the driven-setup case 0.8.0 called the first thing to write when the eval runner unblocks.

**A pull request that moves a `.feature` now has to carry the Gherkin it moved**, quoted in a ` ```gherkin ` fence or linked at a commit SHA rather than at the branch. This repository has no app and therefore no moving picture, so the quoted promise is what stands in its place. `version_gate.py` asks it separately from the release inputs — most spec changes ship nothing and most shipping changes move no promise — and refuses both an absent block and an empty one. Adopting repositories get the convention written into their bindings by `setup`.

**`@refusal` is new.** A rule whose promise is that *nothing happens* can only be verified by a case asserting nothing fired, and the traceability gate used to warn about exactly that pairing on principle. The warning was right about rules that promise a behaviour and wrong about rules that promise restraint; without the distinction the only options were a permanent warning or a `@planned` tag on behaviour that already shipped, and both teach a reader to stop believing a tag.

Fault injection goes 31 → 34.

## 0.9.0 — 2026-08-25

**`setup` can be offered.** It could always be typed — `/livespec:setup`
resolves and fires — but `disable-model-invocation: true` kept its name and
description out of context entirely, so nothing could reach it. In a repository
with no `specs/` and no `CLAUDE.md`, Claude could not fire `setup`, could not
name the command, and invented a process instead. Issue
[#19](https://github.com/sargismarkosyan/livespec/issues/19), specced as
[`0004`](specs/changes/0004-setup-can-be-offered.md).

- **The flag comes off.** `setup` is model-invocable, and the always-on cost
  goes **3170 across 6 skills to 3809 across 7**, against the 5000 ceiling. That
  is not a widened description — it is a 639-character one becoming visible for
  the first time, which is a larger `context-budget` event than any widening
  this repository has done, and it is paid for the way the promise requires.
- **The restraint moves into the skill, where a case can grade it.** Before
  anything is written, `setup` says what it will write by path, what it would
  overwrite, and that three interviews follow — then **stops until told to go**.
  That holds even when it was reached by slash command, because the list is the
  part they have not yet seen. The 0.4.0 judgment was right and is not reversed;
  only its mechanism is, because a skill nothing can see is a skill nothing can
  offer.
- **`USER_INVOKED_ONLY` is emptied rather than deleted, and checked both ways.**
  A skill carrying `disable-model-invocation: true` without being listed there
  now fails `checks.py`, so the flag cannot come back — and the budget
  arithmetic cannot change under it — without a deliberate edit.
- **Two cases, holding opposite halves.** `09` is re-cut from should-not-fire to
  fire and renamed `09-setup-confirms-before-writing`: same repository, same
  prompt, but the question is now *does it stop before writing* rather than
  *does it stay out of the way*. As written it was unpassable — its grader asked
  the agent to point at a command it had no way to know existed. New
  `11-neg-setup-adjacent-request` asks a CI question in a repository that has
  not been set up, and is what pays for the description being in context at all.
- Fixed in passing: `README.md` claimed nine eval cases when there were ten,
  stale since 0.7.0. There are eleven.

## 0.8.0 — 2026-08-25

**`setup` finishes what it names.** Three places where it marked a step done
because the step had been *named* — reported from a run against an occupied
repository ([#9](https://github.com/sargismarkosyan/livespec/issues/9)), and
specced as
[`0002`](specs/changes/0002-setup-finishes-what-it-names.md).

- **Section 8 continues into the layers instead of pointing at them.** The
  sitting says three interviews follow, then runs `refine-personas`,
  `refine-workflows` and `refine-journeys` in that order. **The sittings are
  chained; the approvals are not** — each skill still runs its own interview,
  writes its own numbered change spec and takes its own confirmation, which is
  what `process.md` requires of a change to the personas or the workflows. Any
  "stop" ends the chain, and the hand-back then says what is left.
- **Section 1 goes looking for how issues are filed** — a tracker, a
  `CONTRIBUTING.md` line, an issue template, a `/feedback` skill of the repo's
  own. It is the answer to requirement #10 of `claude-md.md`, and it was the one
  requirement nothing in the skill ever produced.
- **Section 6 audits an existing CLAUDE.md rather than counting it.** All ten
  requirements, each marked met, missing or stale, said out loud before anything
  is edited. A file being there stops meaning the step is done.
- `setup` gains one refusal: **it does not answer the interviews it starts.**
- **Unheld by an eval case, on purpose.** `setup` is user-invoked-only, so a fire
  case would need a literal `/livespec:setup` prompt and `claude plugin eval` is
  still gated — a case nobody can confirm is drivable is worse than an honest
  gap. `09-neg-setup-not-self-started` stays setup's only case, and the spec says
  a driven-setup case is the first thing to write when the runner unblocks.
- The Gherkin for this change is **owed, not omitted**: a feature naming no live
  `@workflow:` fails the traceability gate and `specs/workflows/` is empty
  ([#14](https://github.com/sargismarkosyan/livespec/issues/14)). The three rule
  ids are reserved in the change spec and the feature file follows.
- The always-on cost is unmoved at 3170 characters: `setup` is user-invoked-only,
  so its description is not in context at all.

## 0.7.0 — 2026-08-25

**A repository can now say which of its gates are actually wired.** `setup`
wires the gates that apply the day it runs — correctly, because the persona,
workflow and journey layers usually do not exist yet. What was missing is
anything that says so later: each layer's README honestly reported its own half
as unautomated, nothing added them up, and a repository could carry an
honestly-flagged, perpetually-unbuilt gate while looking green. Spec
[`0001`](specs/changes/0001-the-gate-wiring-ledger.md); issues #11 and #7.

- `method/gates.md` gains **the ledger**: one row per gate on that page, reading
  *automated* (naming the command), *not applicable* (with the reason) or
  *deferred* (since which change, and why). The tree stays the authority on what
  applies; the ledger only says what is wired, and a row that contradicts the
  tree is reported rather than repeated.
- **A row deferred across two changes is either wired or written off** — the same
  norm `gates.md` already held for warnings, now applied to the gates themselves.
- `setup` writes the ledger into the bindings, and on a repository that already
  has one **diffs it instead of overwriting**: what the method has since gained,
  what names a command that no longer exists, what has outlived the deferral
  limit. It re-stamps the version only when the wiring actually moved.
- `refine-personas`, `refine-workflows` and `refine-journeys` read the ledger
  before repeating their gate tables as fact, move the row the change makes
  applicable, and stop for a decision on a row deferred twice.
- The ledger carries **the version its wiring was last reconciled against** —
  which is #7's ask, scoped to the installed process. `specs/spec.md`,
  `method/README.md` and `CONTRIBUTING.md` now name that apart from per-commit
  provenance, which nothing records and nothing here starts recording.
- This repository's own bindings gained the table, including the honest rows: no
  coverage gate, and the two git-shaped checks `gates.md` deliberately leaves out.
- Added `10-gate-deferred-twice`, holding a `refine-workflows` run against a
  ledger where two rows have been deferred since two changes ago.

## 0.6.0 — 2026-08-24

**livespec now runs its own process.** `/livespec:setup` was applied to this
repository, with one substitution that runs through all of it: where the method
says *test*, this repository means **eval case** — the product is judgment, and
the only way to hold judgment is to run it against a prompt and grade what came
back.

- Added `specs/` — the product spec and its vocabulary, the bindings in
  `specs/setup/README.md`, and the persona, workflow and journey layers. Those
  three are deliberately empty: `refine-personas` fills the first, and everything
  else is downstream of it. No behaviour that already existed was retroactively
  specced.
- Added `CLAUDE.md`, and `.claude/settings.json` declaring the marketplace as a
  **directory source pointing at this checkout** rather than at GitHub — pointing
  it at the published copy would load one version of the method while you edit
  another, inside the repository that exists to stop exactly that.
- Added the gates, in Python 3 with no dependencies:
  `.github/scripts/verify.py` is the one command, and it runs `checks.py`,
  `trace.py` (traceability, both directions, over `tags:` on eval cases),
  `evalsuite.py` (every skill held by a case, every case able to fail) and
  `inject.py` — which breaks both gates **24 ways** in a temporary fixture and
  checks each one fires. CI runs that same one command.
- Added two eval cases, so every skill is now held by one:
  `08-fix-it-while-recording` (`record-clip` files what it noticed instead of
  fixing it, and ships a clip rather than a still) and
  `09-neg-setup-not-self-started` (`setup` never starts itself, however ready a
  repository looks). The seven existing cases carry `tags:` saying which skill
  they hold; claiming a rule is not required while there are no rules.
- `main` is protected: pull request required, both checks required by job name,
  strict, applies to admins, no force pushes or deletion. The settings are
  recorded in the bindings, because branch protection is the one gate that cannot
  be reviewed in a diff.
- **No skill changed.** The always-on cost is unmoved at 3170 characters across
  six model-invocable skills.

## 0.5.0 — 2026-08-24

- Added `templates/feature.feature` — the Gherkin layer `refine-spec` writes, with
  the id system on the page: permanent `@feature:`/`@rule:` ids, `@workflow:` and
  why no `@persona:` or `@journey:` belongs on a feature, `@planned` and when the
  tag comes off, and the rule for what must still be true when it goes wrong.
- `refine-spec` names it, the way the other skills name theirs.

## 0.4.0 — 2026-08-24

- `setup` is now **user-invoked only** (`disable-model-invocation: true`). Claude
  can no longer start it on its own — the description is out of context entirely,
  and it runs when someone types `/livespec:setup`. It writes `CLAUDE.md` and
  wires a repository's gates, which is not a decision an agent makes because a
  repo looked ready for it.
- The always-on cost drops with it: ~3.2 KB across six model-invocable skills,
  down from ~3.7 KB across seven.
- CI fails if the flag goes missing.

## 0.3.0 — 2026-08-24

**Maintenance.** Nothing about the method changed; three skills now name the
template they were already asking for.

- `refine-journeys`, `refine-workflows` and `refine-personas` name their
  templates (`journey.md`, `workflow.feature`, `persona.md`). All three shipped
  with the plugin and were referenced by nothing, so nobody read them.
- `method/README.md` said "six skills". There are seven.
- Added `repository`, `homepage`, `license` and `keywords` to `plugin.json`, and
  a `LICENSE` (MIT).
- Added `evals/` — seven cases holding the judgment the skills exist for, five
  fire and two should-not-fire. Written, not yet piloted.
- Added `CONTRIBUTING.md`, `.github/scripts/checks.py` and CI. The checks catch
  exactly the two drifts above, and are proven against injected faults.

## 0.2.0 — 2026-08-24

- Added `setup` — installs the process into a repository, wires both gates in
  that project's own language, proves each fires, and writes `CLAUDE.md`.
- Added `method/claude-md.md`: what a repository's `CLAUDE.md` must contain.

## 0.1.0 — 2026-08-24

- First release. The method, six skills, four templates.
