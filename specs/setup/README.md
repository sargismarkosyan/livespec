# The bindings

Everything below is true of **this repository** and nothing else. A sentence here
that could survive being moved to another repository belongs in
[`method/`](../../method/README.md) instead, and putting it here is how two
copies of a method start disagreeing.

Every skill reads this file before it assumes a command.

## The table

| | |
|---|---|
| **Verification** | `python3 .github/scripts/verify.py` |
| **What it returns** | 0 green; **1** a gate is broken. Nothing it runs costs money. CI runs the same command as `repository checks` |
| **What it runs** | `checks.py`, `gate.py`, `tests.py`, `inject.py`, side by side, their output printed in that order |
| **Before the push** | `.githooks/pre-push` — one line, `exec verify.py`, the same command CI runs. **Off by default**: `git config core.hooksPath .githooks` turns it on in a clone, `git config --unset core.hooksPath` turns it off, and `git push --no-verify` walks past it. It has no row anywhere — see *The wiring that must never gate* below. Since [`0056`](../changes/0056-a-fixture-is-a-repository-of-its-own.md) the hook unsets `GIT_DIR`, `GIT_WORK_TREE` and `GIT_INDEX_FILE` before it runs: git exports them into hooks run from a linked worktree, and the injector's fixture once followed them onto the real branch (#127) |
| **Language** | Python 3.12, standard library only. **No dependency may be added** — CI installs nothing to run the gates |
| **Package manager** | none |
| **Traceability gate** | `tools/gate.py [root]` — the file this plugin ships, not a copy; its settings are `specs/setup/gate.json` |
| **Fault injection** | `.github/scripts/inject.py` — builds a synthetic fixture and breaks every gate in it one fault at a time, side by side, then breaks the release inputs, which are pure and need no fixture. *The fault injection record* below is generated from its lists and checked against them by `checks.py`, so it cannot fall behind. It also holds three **controls**: that the unbroken release inputs release; that `report.py` exits zero on every degenerate input, which is what `always-green` rests on; and, since [`0056`](../changes/0056-a-fixture-is-a-repository-of-its-own.md), that a fixture is a repository of its own — built with `GIT_DIR` pointing at a decoy, nothing lands in the decoy |
| **Release-input gate** | `.github/scripts/version_gate.py [base]` — CI only, on pull requests. Fails a change to `skills/`, `method/`, `templates/`, `tools/` or `.claude-plugin/` that carries no `patch`/`minor`/`major` label, or two, or no `## Changelog` section in the body. Since [`0042`](../changes/0042-the-release-writes-the-list.md) it also fails a change that ships with no `## Ids` section — on the audit surface only, until [#247](https://github.com/sargismarkosyan/livespec/issues/247) — one that says *unchanged* with no reason or while the id table moved, a new id row with a typed version, or an id deleted rather than retired |
| **Spec-surface check** | the same gate, asked separately. Fails a change to a `.feature` under `specs/features/` or `specs/workflows/` whose body carries no ` ```gherkin ` block and no link to a `.feature` pinned at a 40-character SHA. A layer README is not a `.feature` and does not trigger it |
| **Release** | `.github/workflows/release.yml` on push to `main`, running `.github/scripts/release.py`. Bumps `version`, writes the `CHANGELOG.md` entry, stamps every `next` in `method/requirements.md`'s id table with the version — the third file it owns, since [`0042`](../changes/0042-the-release-writes-the-list.md), in `method/gates.md` until [`0088`](../changes/0088-the-list-in-its-own-file.md), which also made a missing file or section end the release — stamps this ledger's *Reconciled against* line with the version and the date — the fourth, since [`0044`](../changes/0044-the-release-stamps-its-own-ledger.md) — runs `verify.py`, commits all four, pushes, tags with `claude plugin tag --push`, opens the GitHub Release |
| **Release reader** | `.github/scripts/releaselib.py` — the one reader the gate, the release job and the changelog-shape check share, and pure, so `inject.py` can break it |
| **Repository checks** | `.github/scripts/checks.py [root]` — manifests, skill frontmatter — read as a strict YAML reader reads it, since [`0067`](../changes/0067-a-skill-loads-where-its-frontmatter-is-read-strictly.md), because a lenient read passed a skill Pi dropped — always-on budget, link and payload checks, the two enumerations in this file that restate what another script owns, and — since [`0038`](../changes/0038-the-other-side-of-the-difference.md) — that `CHANGELOG.md` keeps the shape an audit in a consuming repository reads by: at the plugin root, every heading `## <version> — <date>`, the manifest's `version` with an entry. It takes a root so `inject.py` can break it |
| **Pull-request report** | `.github/scripts/report.py <head.json> <base.json>`, fed by `gate.py --json` run against this tree and against a worktree of the base. Posted by `.github/workflows/checks.yml` as one comment per pull request, `--edit-last --create-if-none`. **Every report step is `continue-on-error`** — it is not a gate and may never fail the build. Since [`0025`](../changes/0025-which-red-it-is.md) each is guarded `!cancelled()` rather than left to stop with the job, so the report is built and posted **on a red build too** — the run where its *Stale* row is the thing worth reading, and the run it was previously skipped on. No coverage section: there is no coverage gate here, and *What has no gate* says why. Since [`0052`](../changes/0052-the-run-beside-the-claim.md) it also prints *The run*: the body's run block beside the last lines of the `Verify` step's own output, handed over as two files. Since [`0082`](../changes/0082-the-point-before-the-proof.md) it also prints *The opening*: how many words the body says before its first heading, code block or `<details>` block — what a reviewer reads before the evidence. No threshold, and nothing fails on it: a count cannot tell a point from padding, so it is printed and the reading is left to the reviewer |
| **Audit record** | `specs/setup/audit.md` — written by `tools/doctor.py --validate` on every audit, one line per check with the date it last changed state, replaced each run; git history is the archive. First written by the audit that closed [`0041`](../changes/0041-an-audit-that-cannot-stop-early.md) part three |
| **Rule claiming** | `@rule("<id>")` and `@workflow("<id>")` on a test under `tests/`, from `tests/rulelib.py` |
| **Always-on budget** | 5000 chars across model-invocable skills; currently 4465 across 8 — every skill is model-invocable, and `USER_INVOKED_ONLY` in `checks.py` is empty and checked both ways |
| **Standing decisions** | *none yet*, asked 2026-12-26. What binds every change here is already in [`spec.md`](../spec.md)'s promises and [`CLAUDE.md`](../../CLAUDE.md)'s rules; a decision that is neither goes in `specs/setup/constraints.md`. Since [`2026-12-26-where-decisions-come-from`](../changes/2026-12-26-where-decisions-come-from.md) |
| **What proves a rule** | **ordinary tests**: standard-library `unittest` under `tests/`, for `tools/`, for the gates, and for the few facts about the shipped prose a script can read (`tests/test_hosts.py`). What a skill asks of a mind has **no rule here**: it is a sentence in the skill, and nothing in this repository proves that a model follows it — since [`2027-01-01-take-the-evals-out`](../changes/2027-01-01-take-the-evals-out.md), which retired the rules only graded cases held. What stands in for that proof is the trial before a release, in [`CONTRIBUTING.md`](../../CONTRIBUTING.md#before-a-release-that-changes-a-skill) |
| **How a test claims its rule** | `@rule("<id>")` from `tests/rulelib.py`, which refuses an id that does not exist or is still `@planned`; `@workflow("<id>")` for the workflow a test walks. `gate.py` reads both as claims, and `.github/scripts/tests.py` refuses a test bound to neither. Since [`0051`](../changes/0051-a-test-that-did-not-run-claims-nothing.md) a test under `unittest`'s `skip`, `skipIf`, `skipUnless` or `expectedFailure` claims nothing, and `tests.py` fails a run that reports fewer tests than the tree holds |
| **Rule discovery** | `tests/test_*.py`, read by `gate.py` from the syntax |
| **Spec-bound coverage** | **not applicable.** It is a split of a coverage run, and there is no coverage gate here to split |
| **Coverage thresholds** | none — see below |
| **Coverage gate** | none — see *Gate wiring*, `gate:coverage`: not applicable, decided |
| **What coverage does not reach** | not applicable — there is no coverage gate to reach anything |
| **Required checks** | `repository checks` and `plugin validate` — the `name:` of each job in `.github/workflows/checks.yml`. Waited on with `gh pr checks <n> --watch --required`, which exits non-zero naming the check that failed; the loop's step hands nothing back until it has, since [`2026-12-06-a-green-pull-request`](../changes/2026-12-06-a-green-pull-request.md) |
| **Tracker** | GitHub Issues on `sargismarkosyan/livespec`, via `gh`. No `--repo` is passed: `gh` resolves it from the working directory, which is this repository. **This is the degenerate case** — the repository a session works in and the plugin's own repository are the same place here, and a skill must not read that as the normal shape |
| **Where the app runs** | nowhere. There is no app |
| **The main branch's runs** | `gh run list --branch main --workflow checks.yml --limit 20` — the `checks` job on every push to `main`; `release.yml` runs after it and is read the same way |
| **Upgrade ledger** | `specs/setup/upgrade.md`. None yet: this repository's release stamps every row, so nothing has been upgraded here by a sitting |
| **A sketch is owed** | by every change spec, before approval — there is no app here, and the sketch is drawn from the spec, never recorded; *What does not apply here* below says why the two rows are not one |
| **Trees** | `.worktrees/` at the root of the main checkout, ignored. `python3 .github/scripts/trees.py` — `new <name>` makes a tree on a branch of that name from `origin/HEAD`, `list` reads every tree from git's own record with whether it is safe to remove, `clean` removes the ones that are and takes their branch only where `git branch -d` agrees. `new` needs nothing after `git worktree add`: the gates are standard library, and `core.hooksPath` is shared config pointing at the tracked `.githooks`, so a clone that opted in has the hook in every tree. Held by `tests/test_trees.py`. A throwaway tree last went green **2026-09-29**, since [`0073`](../changes/0073-a-second-tree-as-ready-as-the-first.md) |
| **What trees share** | *shared*: the plugin install and the session transcripts under the home directory. Nothing is contended: there is no app, no port and no env file |
| **Claiming an issue** | label `in-progress`, created 2026-10-03 with `gh label create in-progress`. `gh issue edit <n> --add-label in-progress` puts it on and `--remove-label in-progress` takes it off; `gh issue comment <n>` writes the claim comment; `gh issue list --label in-progress` lists the claimed. Since [`0074`](../changes/0074-an-issue-taken-once.md) |
| **Parent and child issues** | GitHub sub-issues, via `gh`: `gh issue create --parent <n>` files a child under parent `<n>`, `gh issue edit <m> --parent <n>` links one already filed, and `gh issue view <n> --json subIssues` lists a parent's children, `--json parent` a child's parent. The read was watched on 2026-12-19 against [#278](https://github.com/sargismarkosyan/livespec/issues/278), which has neither; the filing commands are unwatched until the first parent here is filed, rather than proven on issues made up for it. Since [`2026-12-19-one-child-at-a-time`](../changes/2026-12-19-one-child-at-a-time.md) |
| **What a pull request will close** | `gh pr view <n> --json closingIssuesReferences` — the issues GitHub will close when the pull request merges; an empty list means none will. Run by the loop's step 6 before the pull request is handed back. Watched on 2026-10-23 listing [#164](https://github.com/sargismarkosyan/livespec/issues/164) for [#178](https://github.com/sargismarkosyan/livespec/pull/178). Since [`0081`](../changes/0081-a-closing-line-that-closes.md) |
| **Several merges at once** | **no queue: not available, decided.** GitHub refuses a merge queue on a personal account's repository: a ruleset posted with enforcement *disabled*, aimed at a branch that does not exist, answered `422 Invalid rule 'merge_queue'` on 2026-10-03 and created nothing. The fallback keeps Strict: `gh pr update-branch <n>` updates a branch from `main` on the server, then `gh pr merge <n> --auto --merge` merges it once green — one pull request at a time, in order. Its settings, `allow_update_branch` and `allow_auto_merge`, both **on** since 2026-10-03, read back with `gh api repos/sargismarkosyan/livespec --jq '{allow_update_branch, allow_auto_merge}'`. A rerun of the checks is about 30 seconds and unbilled on a public repository. Since [`0076`](../changes/0076-many-merges-no-hand-rebases.md) |
| **Context file** | `CLAUDE.md` — the one instructions file here; no `AGENTS.md` beside it. Named since [`0079`](../changes/0079-the-file-the-harness-reads.md), so the gates and the audit read this file by the row, not by a guess |
| **Where the plugin is enabled** | Claude Code: [`.claude/settings.json`](../../.claude/settings.json) enables `livespec@livespec`; which copy that names is registered per machine, never committed ([`README.md`](../../README.md#working-on-the-method-itself)). Pi: [`.pi/settings.json`](../../.pi/settings.json) declares `".."`, this checkout, resolved from the settings file, so every tree loads its own skills; read only once the folder is trusted. Since [`0092`](../changes/0092-the-plugin-held-to-itself.md) |
| **Context file ceiling** | **121 lines**, read with `wc -l CLAUDE.md`, the size the file was when [`2027-01-01-take-the-evals-out`](../changes/2027-01-01-take-the-evals-out.md) merged. Raised only in the change that needs the room, with the reason in that change's spec, and never above the two hundred [`claude-md.md`](../../method/claude-md.md#length) allows. Read by `gate.py`: a file past it fails the build, and so does this table without the row. `check:loop-per-claude-md` still hands the prose to a mind |
| **Ceilings** | `skills/` 2,472 lines · `method/` 1,718 lines · `templates/` 799 lines · `tools/` 3,377 lines · `extensions/` 33 lines · `.github/scripts/` 3,396 lines · `harnesses/` 142 lines · `specs/features/` 1,418 lines — each set from the size of the part when [`2027-01-01-take-the-evals-out`](../changes/2027-01-01-take-the-evals-out.md) merged and moved since by the changes that needed it. That change took `.github/scripts/` down from 5,958 lines and `specs/features/` from 3,590. Counted by `gate.py` in the lines of the text files under the part, caches and hidden directories skipped. Lowered when a part shrinks, raised only in the change that needs the room; the reason is in that change's own spec, and the numbers before this one are in this file's history |
| **Deliverable of a version** | the pull request description. No picture in any form — see *What does not apply* |
| **Manifest validation** | `.github/scripts/validate-manifest.sh .` and `… ./.claude-plugin/plugin.json` (`claude plugin validate` minus two named warnings), `claude plugin validate ./skills --strict` — offline, no credentials |
| **Pull request template** | *none*, decided: GitHub fills a new pull request from no template here — `.github/` holds issue templates only, read 2026-11-23. The release copies `## Changelog` from a body verbatim into `CHANGELOG.md` (`releaselib.py`); *What a contributor owes a release* says when it is owed. Since [`2026-11-23-the-template-on-record`](../changes/2026-11-23-the-template-on-record.md) |
| **Pull request description rules** | [`specs/setup/pull-requests.md`](pull-requests.md), written from `templates/pull-request.md`, linked from `CLAUDE.md` step 6. Since [`2026-11-23-the-rules-in-the-repository`](../changes/2026-11-23-the-rules-in-the-repository.md) |
| **What a contributor owes a release** | one `patch`/`minor`/`major` label on the pull request, and a `## Changelog` section in its body — plus the Gherkin block when the change moves a `.feature`, and an `## Ids` section: the ids added, retired or revised, or *unchanged* and why the change asks nothing of a consuming repository's files, held to the id table's diff — owed by everything that ships since [#247](https://github.com/sargismarkosyan/livespec/issues/247), by the audit surface alone before it. Nothing else — `version`, `CHANGELOG.md` and every `since` in `gates.md` are written by the pipeline and must not be typed in a branch; a new id row reads `next`. Since [`0042`](../changes/0042-the-release-writes-the-list.md). And since [`0052`](../changes/0052-the-run-beside-the-claim.md), **the run block** when the change touches `tests/`, `evals/` or `.github/scripts/`: a fenced block opening with `python3 .github/scripts/verify.py` — the *Verification* row above, which is where `version_gate.py` reads it — and the runner's own output beneath |

## The tag contract

| On a test | Means | Enforced by |
|---|---|---|
| `@rule("<id>")` | this test is the answer to that Gherkin rule | `gate.py`, both directions; `tests.py` fails a test bound to nothing |
| `@workflow("<id>")` | this test walks that workflow end to end | `gate.py` — a workflow nothing walks fails, and so does a claim on one that does not exist |

## What has no gate, and what that misses

**There is no coverage gate, decided.** The skills are prose, and lines,
branches and functions mean nothing against them. The code is `tools/`, about
1,470 lines of Python shipped to every user, and the gates under
`.github/scripts/`; both are held by rule-bound tests in `tests/` and by the
fault injection, but no coverage is measured: a coverage tool is a dependency
the gates do not take, and a measure built on the standard library's `trace` is
left for its own change ([`0092`](../changes/0092-the-plugin-held-to-itself.md)).
**What that leaves uncovered** is every line of `tools/` and `.github/scripts/`
no test reaches, and nothing here says how many that is.

**Whether a model does what a skill says has no gate either, decided.** Graded
cases held it until [`2027-01-01-take-the-evals-out`](../changes/2027-01-01-take-the-evals-out.md): nobody had
run them for months, a run billed the maintainer, and a case nobody runs says
nothing. **What that leaves uncovered** is every instruction in `skills/` and
`method/`. A release that changes one is tried by hand first, in each harness
this plugin names, as [`CONTRIBUTING.md`](../../CONTRIBUTING.md#before-a-release-that-changes-a-skill)
says; what a repository finds afterwards comes back as an issue.

## Gate wiring

**Reconciled against livespec 3.23.1 on 2026-12-27.** One row per gate named in
[`gates.md`](../../method/gates.md#what-is-wired-and-what-is-not) — including the
ones that are not wired, which is the half a repository otherwise forgets. This
repository *is* the plugin, so the stamp above is the version in the same commit
as the method it was reconciled against; anywhere else the two move apart, and
that gap is the thing a later `setup` run offers to close.

**What the rows leave uncovered, said once for all of them.** Every *automated*
row runs over the whole of what it names: `gate.py` reads every file under
`specs/` and every test under `tests/`, and `checks.py` every skill, manifest and
markdown file. What no gate here covers: the Python under `tools/` and
`.github/scripts/` has tests but no coverage measure (`gate:coverage` reads *not
applicable*), and nothing proves a model follows the skills.

| id | gate | state | evidence | reconciled |
|---|---|---|---|---|
| `gate:rule-to-test` | rule → test | automated | `gate.py` — a live rule no test claims fails | 3.23.1 |
| `gate:test-to-rule` | test → rule | automated | `gate.py` — a test claiming an id that does not exist fails | 3.23.1 |
| `gate:feature-to-workflow` | feature → workflow | automated | `gate.py` | 3.23.1 |
| `gate:workflow-to-feature` | workflow → feature | automated | `gate.py` | 3.23.1 |
| `gate:workflow-walked` | workflow → test (walked end to end) | automated | `gate.py` — `tests/test_adopting.py` walks the one there is | 3.23.1 |
| `gate:workflow-to-persona` | workflow → persona | automated | `gate.py`, live personas only — a `@retired` one does not count | 3.23.1 |
| `gate:persona-to-workflow` | persona → workflow | automated | `gate.py` | 3.23.1 |
| `gate:journey-to-workflow` | journey → workflow | automated | `gate.py` | 3.23.1 |
| `gate:workflow-to-journey` | workflow → journey | automated | `gate.py`, as a **warning** — where an attempt sits in the arc is a judgment | 3.23.1 |
| `gate:workflow-to-phase` | a workflow naming a phase that no journey it names has | automated | `gate.py`, since [`0084`](../changes/0084-a-workflow-names-its-phase.md) — reads each journey's phases from the header row of the first table under *The map*, a heading lower-cased and hyphenated, and fails a `@phase:` none of the workflow's journeys has, naming the phases they do; naming none passes silently. Broken by *a workflow naming a phase its journey does not have*, held by `tests/test_journey_phases.py` | 3.23.1 |
| `gate:structure` | structure — one feature per file, unique ids, every rule with an example, no example outside a rule | automated | `gate.py` — and the soft limits, six rules and 120 lines per file, **warn and do not fail**, broken by two faults since [`0047`](../changes/0047-a-warning-that-has-never-fired.md), each expected to warn | 3.23.1 |
| `gate:verified-to-fire` | both gates verified to fire | automated | `inject.py` — every gate broken in a fixture and the release inputs broken as pure functions, re-run by every `verify.py`. **`checks.py` is in that set only since [`0022`](../changes/0022-nobody-types-the-record.md)**, which is when it first took a root and could be pointed at a fixture at all; before that it was the one gate here never known to fire | 3.23.1 |
| `local:enumerations-read-back` | the enumerations in this file read back from what owns them | automated | `checks.py`, added by [`0022`](../changes/0022-nobody-types-the-record.md) — *The fault injection record* against `inject.py`, *What it runs* against `verify.py`. Both were typed, and both had drifted | — |
| `local:record-shape` | the record an audit reads by keeps its shape | automated | `checks.py`, added by [`0038`](../changes/0038-the-other-side-of-the-difference.md) — `CHANGELOG.md` at the plugin root, every heading a release and a date, the manifest's `version` with an entry. Read through `releaselib.py`, which is also what writes it, and broken by two faults in `inject.py`. Every version *reaching* an entry was already held by the release faults; this holds the shape the reading depends on | — |
| `gate:coverage` | coverage — lines, branches, functions | **not applicable, decided** | the skills are prose; the code (`tools/`, `.github/scripts/`) is held by rule-bound tests and fault injection, but no coverage is measured — a coverage tool is a dependency the gates do not take, and a stdlib `trace` measure is its own change ([`0092`](../changes/0092-the-plugin-held-to-itself.md)). Leaves uncovered: the lines of that code no test reaches — *What has no gate* above | 3.23.1 |
| `local:journey-freshness` | a journey looked at since the workflows under it moved | **not applicable** | a git question, and CI checks out one commit — it would pass forever while looking enforced | — |
| `local:features-piled-up` | features piled up under a workflow since its file was last edited | **not applicable** | same, and `gates.md` leaves both out for that reason | — |
| `gate:boundary-double` | a rule-bound test doubling a boundary declared real | automated | `gate.py`, with no pattern in `gate.json`: the tests run the tools on folders they build, and double nothing *The boundaries* declares real | 3.23.1 |
| `gate:planned-unclaimed` | a `@planned` rule or workflow that is claimed | automated | `gate.py` — the tag should have come off in the change that made it true; broken by *@planned rule that has a test* | 3.23.1 |
| `gate:boundary-fake-suite` | a fake row naming no suite against the real thing | automated | `gate.py`; no row below reads *fake* | 3.23.1 |
| `gate:boundary-recorded-age` | a recorded row past its age | automated | `gate.py`; no row below reads *recorded* | 3.23.1 |
| `gate:boundaries-table` | rule-bound tests present and no boundaries table | automated | `gate.py` | 3.23.1 |
| `gate:crossing-names-a-boundary` | a rule tagged `@crosses:` a boundary the bindings have no row for | automated | `gate.py`, since [`0053`](../changes/0053-a-rule-names-what-it-crosses.md) — reads each `@crosses:<id>` against the `boundary:<name>` rows in *The boundaries* below, fails one naming a boundary no row declares, and warns a crossing rule with a single example. No live rule here carries one. Broken by *a rule crossing a boundary the bindings have no row for*; the warn by *a crossing rule with a single example* | 3.23.1 |
| `gate:context-file-ceiling` | the context file past the ceiling the bindings name, or with no ceiling row | automated | `gate.py`, since [`0048`](../changes/0048-the-file-every-session-reads-first.md) — reads *CLAUDE.md ceiling* in *The table* above, in lines, and fails a file past it or a table without the row; broken by *a context file past its ceiling* and *a context file with no ceiling row*. Since [`0049`](../changes/0049-the-readers-own-limit.md) it also fails a ceiling above the two hundred the method allows, broken by *a ceiling above the reader's limit* | 3.23.1 |
| `gate:part-past-its-ceiling` | a part larger than the ceiling the bindings name, or no Ceilings row | automated | `gate.py`, since [`0085`](../changes/0085-less-is-the-default.md) — reads *Ceilings* in *The table* above, counts the lines of the text files under each part, skipping caches and hidden directories below it, and fails a part past its number or a table without the row; broken by *a part past its ceiling* and *no Ceilings row*, held by `tests/test_ceilings.py` | 3.23.1 |
| `gate:context-file-shape` | the context file missing, or without its loop, its commands, or its pointer to the bindings | automated | `gate.py`, since [`0048`](../changes/0048-the-file-every-session-reads-first.md) — the root, the longest numbered run outside fenced blocks between one and eight, at least one fenced block, a relative link resolving to this file; broken by five faults. What it leaves unread is the prose, which `check:loop-per-claude-md` hands to a mind | 3.23.1 |
| `gate:skipped-test-claims-nothing` | a rule-bound test marked skipped or expected to fail claims no rule | automated | `gate.py`, since [`0051`](../changes/0051-a-test-that-did-not-run-claims-nothing.md) — reads the tests by their syntax and empties a claim under `unittest`'s `skip`, `skipIf`, `skipUnless` or `expectedFailure`, on the method or on its class, naming the test, the marker and the rule; broken by *a skipped rule-bound test claiming a rule* | 3.23.1 |
| `gate:fewer-ran-than-exist` | the runner reporting fewer rule-bound tests than the tree holds | automated | `tests.py`, since [`0051`](../changes/0051-a-test-that-did-not-run-claims-nothing.md) — counts the `test_*` methods under `tests/` against the *Ran N* `unittest` prints and fails on fewer with both numbers; more is inheritance and passes; broken by *the runner ran fewer rule-bound tests than the tree holds*. | 3.23.1 |
| `gate:feature-to-feature` | a feature using a feature that does not exist | automated | `gate.py`, since [`0083`](../changes/0083-a-feature-names-what-it-uses.md) — reads every `@uses:<id>` on the tag lines above a `Feature:` against the `@feature:` ids in the tree and fails one naming none, naming the file and the id; fails a `@uses` on a `Rule:`. A feature with no `@uses` is asked nothing. Broken by *a feature using a feature that does not exist* and *a feature's `@uses` on a rule rather than the feature*, held by `tests/test_uses.py` | 3.23.1 |
| `gate:workflow-budget` | a count a workflow walk makes past its budget | **not applicable** | the one walk here runs the audit tool in a temporary folder; it has no screen, no queries and nothing a user waits for. Since [`0089`](../changes/0089-a-workflow-walk-reports-its-cost.md) | 3.23.1 |
| `gate:workflow-regression-answered` | a walk past its allowance the pull request does not answer | **not applicable** | no walk is compared here, for `gate:workflow-budget`'s reason, so none is ever past its allowance. Since [`0091`](../changes/0091-a-regression-is-acknowledged.md) | 3.23.1 |

**No row is deferred**, so nothing in this table is on the two-change clock; the
two rows in *The boundaries* below that read *mocked* from 0039 passed it at
0042 and were written off as *unreachable — decided* at the audit of
2026-09-16, so nothing is on the clock now. Every automated row
that carries no change number was wired by the `setup` run in 0.6.0 and
predates this ledger.

**The ids arrived with [`0041`](../changes/0041-an-audit-that-cannot-stop-early.md),
part one**, matched to these rows by the labels they carried. Four rows carry
`local:` because [`gates.md`](../../method/gates.md#the-ids) names no such gate
— they are this repository's own, held to the same states and required by
nothing. Four rows were added for gates this ledger had been missing —
`planned-unclaimed`, and the three boundary gates `0039` named without giving
rows — which is the first thing the id column found, and the reason it exists.
The stamp did not move: the record moved, the wiring did not.

### The wiring that must never gate

The second table [`gates.md`](../../method/gates.md#the-wiring-that-must-never-gate)
asks for, added by [`0021`](../changes/0021-asked-not-assumed.md). Neither line in
it is a gate — that is the point of it being a separate table, and the reason
both were previously tracked by nothing.

| id | wiring | state | evidence | reconciled |
|---|---|---|---|---|
| `wiring:pr-report` | the pull-request report | automated | [`report.py`](../../.github/scripts/report.py), posted by [`checks.yml`](../../.github/workflows/checks.yml). **Watched arriving on [#55](https://github.com/sargismarkosyan/livespec/pull/55)**, read back with `gh pr view 55 --json comments` rather than inferred from the workflow file. It takes its counts from `gate.py --json` and recomputes nothing. **Watched arriving on a *red* build on [#69](https://github.com/sargismarkosyan/livespec/pull/69)**, read back with `gh run view 33245320389 --json jobs`: `Verify` failed with exit 2 and *Build the report* and *Comment it on the pull request* both ran, where run `33140790702` had skipped both. | 3.23.1 |
| `wiring:rule-bound-measure` | the rule-bound measure, beside the gated number | **not applicable** | no coverage is measured here, decided (`gate:coverage`), so there is nothing to split — *What has no gate* above says what stands in its place and what that misses | 3.23.1 |
| `wiring:run-beside-claim` | the run beside the claim | automated | [`report.py`](../../.github/scripts/report.py) prints the last lines of the `Verify` step's `verify.py` beside the run block the body carries, since [`0052`](../changes/0052-the-run-beside-the-claim.md). **Watched disagreeing on [#118](https://github.com/sargismarkosyan/livespec/pull/118)**, 2026-09-16, read back with `gh pr view 118 --json comments`: under *The run*, the body's block ended *waiting on a measurement run: measurement board* and the pipeline's tail ended *local checks green — 5 of 6 gates*, both on the page and nothing gated. Since [`0087`](../changes/0087-a-measurement-is-optional.md) a person and the pipeline run the one command, so the two no longer differ by design | 3.23.1 |
| `wiring:workflow-cost` | the cost of each workflow walk, base against branch, on the report | **not applicable** | the same reason. Since [`0089`](../changes/0089-a-workflow-walk-reports-its-cost.md) | 3.23.1 |

**The pre-push hook is in neither table, and that is the decision rather than an
omission.** It runs the free four fifths of `verify.py` before a push, it is off
until somebody types the `core.hooksPath` line into their own clone, and
`--no-verify` skips it. A row claiming it — in either state, in either table —
would credit this repository with a refusal that nothing enforces, which is the
false green [`gates.md`](../../method/gates.md#and-what-is-not-wiring-at-all)
names as the worse outcome than no record at all. What it runs is in *The table*
above, where the bindings keep what is true of one machine. The report reads it as
prose and does not count it as coverage.

**Nothing came out of CI for it.** `checks.yml` runs the same `verify.py`, and
that is still the required check.

**It has been watched, and watching it changes nothing about where it belongs.**
On 2026-08-29 a `doctor` run pushed this tree to a throwaway local bare
repository: a clean tree went through, a tree with one unclaimed live rule
appended was refused — `✘ verification failed: traceability, gate fault
injection`, and `git push` exited non-zero with the ref never created on the
remote. Then the same broken tree was pushed again with `--no-verify` and landed.
Both halves were the point of the exercise. The hook does what the row above says
it does, on the machine it was run on, and the second half is why it still gets
no row: a check that the person it constrains can decline in four extra
characters is a courtesy, and a courtesy counted as a refusal is the false green
this ledger exists to prevent. The observation belongs here, in prose, and is not
coverage.

The report's row used to be a paragraph explaining why it had none: it is
declared in `gates.md` as *not a gate*, so a row for it in the table above would
have been the first thing there that was not one. That reasoning was sound and
the conclusion was wrong — the thing it argued out of the ledger is exactly the
thing nothing else tracks. It has a table now.

**The stamp moved to 1.1.0**, because
[`0038`](../changes/0038-the-other-side-of-the-difference.md) gave `checks.py` a
check and `inject.py` two faults that prove it — a gate gained a check, which is
[`0022`](../changes/0022-nobody-types-the-record.md)'s test, and the table above
gained a row for it. The number is the one this change ships as under its
`minor` label, written before the release job writes it, the way `0025` and
`0026` did. By the reading `0038` itself introduced, nothing between 0.25.0 and
here asked wiring of this repository that it lacks — there is no coverage gate to
have ratcheted, and the sketch row was already here — and the one line of
*record* the range found behind, step 4 of this repository's own `CLAUDE.md`
naming the spec and not the sketch, is corrected in the same change.

**It had moved to 0.25.0 before that**, because
[`0026`](../changes/0026-what-else-is-wrong.md) changed when four gates run —
which is wiring by the same reading `0025` established below, and by a wider
margin: three of the four had never once executed on a failing run. Nothing was
added, removed or made to cover new ground, so no row above changes state. What
changed is that rows already reading *automated* are now reachable on the runs
where they were skipped, and a row is a claim about what this repository refuses
rather than about what it refuses on a good day.

**It had moved to 0.24.0 before that**, because [`0025`](../changes/0025-which-red-it-is.md)
rewired three things rather than describing them: `inject.py` gained a third list
of faults and a third control, `checks.py` gained the check that reads that list
back, and the report stopped being skipped on a failing build. That last one is a
change to *when* wiring runs, which is wiring — a row that only ever ran on green
was covering less than it read as covering.

**The previous stamp, and why it is the test for moving one.** It sat at
0.9.0 through the change that added the second table — that was new bookkeeping,
with no gate added, removed or rewired, and
[`setup`](../../skills/setup/SKILL.md) says to re-stamp only when the wiring
actually moved. [`0022`](../changes/0022-nobody-types-the-record.md) moved it to 0.22.0: a
gate gained a check and another gate became injectable for the first time.
[`0024`](../changes/0024-before-it-leaves-this-machine.md) then left it alone, and
was right to — a pre-push hook is not a gate and rewired nothing. A ledger
re-stamped for a change that rewired nothing has learned to lie, and one left
unstamped through a change that rewired something has learned it the other way
round.

### The boundaries

The third table [`gates.md`](../../method/gates.md#the-boundaries) asks for,
added by [`0039`](../changes/0039-the-world-a-test-runs-in.md): what the code
here talks to that is not its own.

| id | boundary | state | since | evidence |
|---|---|---|---|---|
| `boundary:consuming-repository` | the repository the audit reads | **unreachable** — decided | 0042 | the tests build one in a temporary folder and the audit reads it from there. Leaves uncovered: a live remote, CI and a real tracker; what the audit hands to a mind about those is read by hand, in a real repository |
| `boundary:platform` | the platform | **real** | 0021 | `gh` against `sargismarkosyan/livespec`, read back 2026-11-23 with the commands under *Branch protection* below. Leaves uncovered: nothing named |

**The stamp stayed at 1.1.0 through 0039**, because a table was added and
nothing was rewired. **Since the audits of 2026-09-16 it follows every
release** — 1.6.0, 1.7.0, 1.7.1 — because in this repository the wiring is
the plugin's own: a release that moves the method moves the gates here in
the same merge, so the ledger is level with the plugin by construction. What
is not level is the *line*: the release commit bumps the version after the
audit, so the moment a release landed the stamp read one behind, and the next
audit moved it by hand — three times in one day, each time finding nothing
else. **Since [`0044`](../changes/0044-the-release-stamps-its-own-ledger.md)
the release writes it**, in the same commit as the version, the entry and the
id table; a fact about this repository, not about the method, because here
the wiring is the plugin's own. The record of each audit is
`specs/setup/audit.md`.

## The fault injection record

Run on **2026-08-29** by `python3 .github/scripts/inject.py`, which is part of
`verify.py` and therefore of every CI run — so this record is re-made rather than
remembered. **Every fault below produced the expected result**, and
`verify.py` prints the count on every run.

**`checks.py` reads this table back from `inject.py`.** A fault with no row, a
row naming a fault nobody injects, or an *Expected* cell that disagrees fails the
build, and the gate prints the table as it should read. Before that check existed
this record was six faults behind the injector and said so in three different
numbers, which is [`0022`](../changes/0022-nobody-types-the-record.md).

| Injected fault | Expected | Result |
|---|---|---|
| live rule with no test | fails | ✔ |
| a test claiming a rule that does not exist | fails | ✔ |
| @planned rule that has a test | fails | ✔ |
| a skipped rule-bound test claiming a rule | fails | ✔ |
| feature naming no workflow | fails | ✔ |
| feature naming a workflow that does not exist | fails | ✔ |
| a feature using a feature that does not exist | fails | ✔ |
| a feature's @uses on a rule rather than the feature | fails | ✔ |
| workflow claimed by no feature | fails | ✔ |
| workflow walked by no test | fails | ✔ |
| a test walking a workflow that does not exist | fails | ✔ |
| @planned workflow that a feature claims | fails | ✔ |
| workflow naming a persona that does not exist | fails | ✔ |
| workflow naming no persona | fails | ✔ |
| persona named by no workflow | fails | ✔ |
| persona retired while a workflow still names them | fails | ✔ |
| workflow naming a journey that does not exist | fails | ✔ |
| workflow naming no journey | **warns, does not fail** | ✔ |
| a workflow naming a phase its journey does not have | fails | ✔ |
| duplicate rule id | fails | ✔ |
| rule with no example | fails | ✔ |
| example outside any rule | fails | ✔ |
| two features in one file | fails | ✔ |
| a feature holding more rules than the soft limit | **warns, does not fail** | ✔ |
| a feature longer than the soft limit | **warns, does not fail** | ✔ |
| a rule crossing a boundary the bindings have no row for | fails | ✔ |
| a crossing rule with a single example | **warns, does not fail** | ✔ |
| a rule-bound test doubling a boundary declared real | fails | ✔ |
| a fake boundary with no suite against the real thing | fails | ✔ |
| a recorded boundary past its age | fails | ✔ |
| rule-bound tests and no boundaries table | fails | ✔ |
| a context file past its ceiling | fails | ✔ |
| a context file with no ceiling row | fails | ✔ |
| a ceiling above the reader's limit | fails | ✔ |
| no context file at the root | fails | ✔ |
| a context file with no numbered list | fails | ✔ |
| a loop of nine steps | fails | ✔ |
| a context file with no fenced block | fails | ✔ |
| a context file that does not link to the bindings | fails | ✔ |
| a part past its ceiling | fails | ✔ |
| no Ceilings row | fails | ✔ |
| a Pi extension that reaches the model | fails | ✔ |
| the fault injection record losing a row | fails | ✔ |
| the record naming a fault nobody injects | fails | ✔ |
| a recorded fault whose expected result was flipped | fails | ✔ |
| the bindings losing a gate verify.py runs | fails | ✔ |
| a changelog heading the reader cannot parse | fails | ✔ |
| a manifest version with no changelog entry | fails | ✔ |
| an id whose since names a release the changelog does not have | fails | ✔ |
| the same id twice in the id table | fails | ✔ |
| a check the tool answers that the id table does not name | fails | ✔ |
| an id in the table no function answers | fails | ✔ |
| a skill description with ': ' in it, unquoted | fails | ✔ |
| a skill description whose quote never closes | fails | ✔ |
| a test outside any rule | fails | ✔ |
| a failing test | fails | ✔ |
| a test naming a rule that is still @planned | fails | ✔ |
| the runner ran fewer rule-bound tests than the tree holds | fails | ✔ |
| shipping change with no release label | fails | ✔ |
| two release labels at once | fails | ✔ |
| pull request body with no changelog section | fails | ✔ |
| changelog section left empty | fails | ✔ |
| a version that already has an entry | fails | ✔ |
| a manifest with no version field | fails | ✔ |
| a version that is not major.minor.patch | fails | ✔ |
| spec-moving change whose body carries no gherkin | fails | ✔ |
| a gherkin block with nothing in it | fails | ✔ |
| a new id row with a typed version | fails | ✔ |
| the audit surface moved with no ## Ids section | fails | ✔ |
| a method change with no ## Ids section | fails | ✔ |
| ## Ids reading unchanged with no reason | fails | ✔ |
| ## Ids reading unchanged while a row was added | fails | ✔ |
| ## Ids naming an id the table does not have | fails | ✔ |
| a row still reading next after the release | fails | ✔ |
| a release with method/requirements.md missing | fails | ✔ |
| a release whose method/requirements.md has no id section | fails | ✔ |
| a ledger whose stamp the release cannot find | fails | ✔ |
| a meaning changed and ## Ids says unchanged | fails | ✔ |
| revised: declared with the revised cell not reading next | fails | ✔ |
| a revised cell set to next and declared reworded | fails | ✔ |
| a revised cell typed as a version | fails | ✔ |
| the description guideline moved and ## Ids does not revise its check | fails | ✔ |
| a bullet list that retires what the table added | fails | ✔ |
| a change to the tests whose body carries no run block | fails | ✔ |
| a run block quoting a different command | fails | ✔ |
| a run block with no output under the command | fails | ✔ |
| a ledger in the shape it had before ids | fails | ✔ |
| a ledger with no reconciled column | fails | ✔ |
| a stamp line that is not its oldest row | fails | ✔ |
| a ledger with no stamp line | fails | ✔ |
| a stamp behind the plugin installed | fails | ✔ |
| a stamp ahead of the plugin installed | fails | ✔ |
| a stamp that is not at the plugin installed | fails | ✔ |
| a changelog the tool cannot read | fails | ✔ |
| a row in a state of somebody's own | fails | ✔ |
| an automated row naming no command | fails | ✔ |
| a not-applicable reason the tree contradicts | fails | ✔ |
| a gate with no row | fails | ✔ |
| a recording past its age | fails | ✔ |
| a mocked row two changes old | fails | ✔ |
| no table for the wiring that must never gate | fails | ✔ |
| the second table losing the report's row | fails | ✔ |
| the second table losing the measure's row | fails | ✔ |
| the second table losing the run's row | fails | ✔ |
| the second table losing the walk's row | fails | ✔ |
| no row saying a sketch is owed | fails | ✔ |
| the sketch row and the picture row saying one thing | fails | ✔ |
| no row saying where trees live | fails | ✔ |
| a trees command the context file does not carry | fails | ✔ |
| no row saying how an issue is claimed | fails | ✔ |
| a record instructing by a skill this plugin no longer has | fails | ✔ |
| an AGENTS.md beside the CLAUDE.md the gates hold | fails | ✔ |
| a row deferred across two changes | fails | ✔ |
| a local hook given a row | fails | ✔ |
| a key row the template carries, missing | fails | ✔ |
| a read-back older than the last audit | fails | ✔ |
| a Pi pin on a branch | fails | ✔ |
| a copied gate somebody edited | fails | ✔ |
| a host in use that loads no livespec | fails | ✔ |
| a change merged with no spec and no issue | fails | ✔ |
| a change outside the record in the working tree | fails | ✔ |
| a record one line short | fails | ✔ |
| a judgment nobody made | fails | ✔ |
| a state of somebody's own | fails | ✔ |
| an open line naming nothing that closes it | fails | ✔ |
| a not-read line with no reason | fails | ✔ |
| a judgment clear with no command beside it | fails | ✔ |
| a fix that strayed into the wiring | fails | ✔ |

**Three controls sit alongside the table and are not faults.** One checks the unbroken release inputs still release; one checks the report cannot fail a build — there is nothing to break there, because the whole promise is that nothing breaks, so what is asserted is that every degenerate input still exits zero. It was confirmed by making `report.py` able to fail and watching the control report it. The third, from [`0056`](../changes/0056-a-fixture-is-a-repository-of-its-own.md), builds a fixture under a decoy `GIT_DIR` and finds the decoy untouched.

The release faults need no fixture. `releaselib.py` is pure — a label list and a pull
request body in, a decision out — which is the whole reason it is a module rather
than two copies of a regex. The gate it replaced was **not** injectable and
shipped for three versions without ever being known to fire; that was the
`gates-are-proven` debt spec
[`0003`](../changes/0003-main-releases-itself.md) inherited and paid.

The injector was itself checked by making one fault a no-op: it reported the row
as not firing and exited 1. A fault table that cannot fail is worth as little as
a gate that cannot.

## Branch protection, and the one credential that bypasses it

Migrated from classic branch protection to a **repository ruleset** on
**2026-08-25**. This is the one gate that does not live in the repository, so
this table is the only record of a setting somebody could quietly change — and
the only thing keeping it honest is somebody re-running the commands at the end
of this section. **Last read back on 2026-11-23**, by the audit at 3.18.0, with
the five commands below; every value matched what was already written, and
nothing here is a memory of the sitting that set it up.

**Everything below was read from GitHub rather than inferred from
[`checks.yml`](../../.github/workflows/checks.yml)**, which is what
[`repository.md`](../../method/repository.md#branches-and-pull-requests) requires
of this table and what the commands at the end of this section are for. A
workflow file naming a job says a job runs; it says nothing about whether this
repository will let a red one merge.

**Why it moved.** Classic protection with `enforce_admins` on a *personal*
repository has no bypass list at all — its push allowlist is organisation-only —
so nothing could push to `main`, the owner's own token included. That was correct
while releases were typed by hand and fatal once
[`release.yml`](../../.github/workflows/release.yml) had to write the version.
Rulesets support `bypass_actors` on personal repositories; classic protection
does not, and the two stack, so the classic rule had to go rather than be
relaxed. The ruleset was created first and the classic protection deleted second:
`main` was never unprotected.

Ruleset **21391215**, `main is production`, targeting `~DEFAULT_BRANCH`,
enforcement `active`.

| Setting | Value |
|---|---|
| Pull request required | yes |
| Required approvals | **0** — GitHub does not let anyone approve their own pull request, and there is one contributor. Zero still forces every change through a pull request and both checks |
| Required checks | `repository checks`, `plugin validate`, both matched to the GitHub Actions app (`integration_id` 15368) |
| Strict (up to date with `main`) | yes |
| Applies to admins | yes — no role, team or user is on the bypass list, and the API answers `current_user_can_bypass: never` for the owner's own token |
| Force pushes | blocked (`non_fast_forward`) |
| Deletion | blocked |
| Merged branches deleted | **yes**, since 2026-10-03 — `delete_branch_on_merge: true`, read back with `gh api repos/sargismarkosyan/livespec --jq .delete_branch_on_merge`. It was off, and that is how #160–#163 merged into branches already merged and never reached `main` (#170, [`0075`](../changes/0075-a-stack-lands-on-main.md)) |
| Conversation resolution required | yes |
| Dismiss stale reviews | yes |
| **Bypass** | one entry: `actor_type: DeployKey`, `bypass_mode: always` |

**The credential.** One write-enabled deploy key, titled `livespec release`
(id 161238524, ed25519, added 2026-08-25). Its private half is the repository
secret `RELEASE_DEPLOY_KEY`, read only by the release job, which hands it to
`actions/checkout` as `ssh-key`. A deploy key is the narrowest credential that
can do this job: it reaches this repository and nothing else, it is not tied to
anybody's account, and it does not expire — so unlike a token it cannot stop the
pipeline on a date nobody wrote down.

**The caveat worth knowing before adding a second one.** `DeployKey` bypass takes
no `actor_id`: it means *any* write-enabled deploy key on this repository, not
this one. There is exactly one today. **Adding another write deploy key silently
grants it the right to push to `main`** — so a new deploy key is a decision about
branch protection, and read-only is the default to reach for.

**The built-in `GITHUB_TOKEN` cannot bypass**, even though the GitHub Actions app
is what reports the required checks. That is documented behaviour and it is why
this key exists at all; granting the workflow `contents: write` is not a
substitute.

Read it back with:

```sh
gh api repos/sargismarkosyan/livespec/rules/branches/main   # what applies
gh api repos/sargismarkosyan/livespec/rulesets/21391215     # the rules and the bypass
gh api repos/sargismarkosyan/livespec/keys                  # the deploy key
gh api repos/sargismarkosyan/livespec --jq .delete_branch_on_merge  # merged branches deleted
gh pr list --state merged --limit 50 --json number,baseRefName,headRefOid  # what merged, and into what
```

`gh api repos/sargismarkosyan/livespec/branches/main/protection` now returns
**404 Branch not protected**, and that is expected: it reports classic protection
only. `repos/.../branches/main` still reports `protected: true`.

## Release labels

`patch`, `minor` and `major`, created 2026-08-25. Exactly one goes on every pull
request that changes what ships; `version_gate.py` fails on none or on two, and
`release.py` reads the one that is there.

## CI

[`.github/workflows/checks.yml`](../../.github/workflows/checks.yml), two jobs,
on push to `main` and on every pull request:

- **`repository checks`** — Python 3.12, runs `verify.py`, then the
  release-input gate on pull requests only.
- **`plugin validate`** — Node 22, installs `@anthropic-ai/claude-code` from npm
  and runs the three offline schema validations.

**Four steps across the two jobs carry `!cancelled()` and are still gates**,
added by [`0026`](../changes/0026-what-else-is-wrong.md): the release-input gate,
and the three validations. None of them can fail because an earlier gate did —
one reads the pull request where `verify.py` reads the tree, and the three read
three different files — so a job stopping at its first failure was costing a
round trip and hiding nothing that was not already failing. **Neither the guard
nor anything else gives them `continue-on-error`**, which is the line between
these and the three reporting steps below them in the same job. The three
validations are additionally conditioned on `steps.install.outcome == 'success'`:
they do depend on the CLI being installed, and without that clause one missing
install is reported three times as three failures.

**The pull-request trigger names its types**, which a workflow rarely needs to
do: `opened, synchronize, reopened, labeled, unlabeled, edited`. The first three
are the default; the last three are there because the release-input gate reads
the label and the body out of the **event payload**, and a payload is a snapshot
of the moment the event fired. Without them, a label added at creation is not in
the snapshot the check reads, the check fails asking for a label that is visibly
on the pull request, and adding or re-adding one re-runs nothing. Re-running the
job replays the same payload and fails identically — the only route to green was
an unrelated commit. Anything a gate here reads off the pull request rather than
off the tree has to be in this list, or the gate has a failure state nothing can
clear.

[`release.yml`](../../.github/workflows/release.yml) is a **third workflow and
not a required check** — it runs after the merge, on push to `main`, and there is
nothing left to gate by then. It is serialised by a `concurrency: release` group,
because two jobs computing "the next version" from the same base is how two
versions claim the same number. Its own push lands back on `main`; it skips a
commit made under the release identity rather than using `[skip ci]`, which would
also skip `repository checks` and leave the one commit nobody reviewed as the one
commit nothing verified.

The job `name:` is what branch protection matches, not the filename and not the
command. Renaming a job silently un-requires the check.

## What does not apply here

- **[`record-clip`](../../skills/record-clip/SKILL.md)** and
  `docs/screenshots/`. There is no app to record. A version's deliverable is its
  pull request description, and the exemption in
  [`repository.md`](../../method/repository.md#every-pull-request-shows-what-it-did)
  — a change with nothing to see says so in a line — is the standing case here
  rather than the exception. The skill still ships,
  and is simply never used on this repository.

  **That covers the form too, and it is worth saying once.**
  [`0020`](../changes/0020-enough-to-say-yes.md) made the picture's form follow
  what the change was — moving for a thing happening, a still where the whole
  result is a screen sitting there. Neither branch will ever be taken here: there
  is no screen, so the question never arises rather than always resolving to one
  answer. It is the first rule in the method that no version of this repository
  will exercise, and it ships on the strength of the pilots
  rather than on having been lived here.
**The sketch is not covered by that exemption, and does apply here.** It is
drawn *from a change spec*, at step 4, and needs no app — where `record-clip`
needs one and therefore never runs. So a change here owes one whenever its spec
argues from something the prose cannot carry at a glance:
[`0028`](../changes/0028-below-the-floor.md)'s before-and-after of the board is
the worked example, and it was already drawn in prose because the spec could not
be read without it. The two are separated in
[`spec.md`](../spec.md)'s vocabulary for exactly this reason — one word away
from being confused, and this section is where the confusion would have landed.

- **`docs/feedback/`.** Issues here are filed from reading, not from using an
  app, so there are no screenshots to attach or to `git rm` on close.

## Why the manifests are not `--strict`

`CLAUDE.md` is at the repository root, where a project's CLAUDE.md belongs and
where every consuming repository will have it. This root is also a **plugin
root**, and `claude plugin validate` warns about that, for the marketplace
manifest and the plugin manifest alike (the marketplace call started warning
in CLI 2.1.30x):

```
❯ root: CLAUDE.md at the plugin root is not loaded as project context.
```

The warning is right for a consumer — nobody installing livespec gets that file
as context — and wrong here, where it is project context for people working in
this repository.

The same CLI versions append a **plugin directory** section to both calls: no
icon, and a note that a folder holding a marketplace manifest is checked as one
plugin. The CLI says those checks *do not change the result below*; they grade a
submission to Anthropic's plugin catalog, which this plugin is not.

`--strict` turns every warning into an error, so the two manifest calls run
without it, through
[`validate-manifest.sh`](../../.github/scripts/validate-manifest.sh), which does
what `--strict` would minus exactly those two: it reads only the `❯` lines
under the CLI's own *Found N warning(s)* heading, and fails on any that is not
the CLAUDE.md warning, or on the CLI failing. The plugin directory section has
a heading of its own (*Found N plugin directory warning*), and since 2026-11 the
CLI also lists what the plugin **provides** — one `❯` line a skill — neither of
which is a warning. The script once dropped the plugin directory section by its
opening and closing lines and failed on any other `❯`; the *Provides* list then
failed `plugin validate` on every pull request and on `main`. **`./skills` keeps
`--strict`.** The script names what it lets through rather than trusting that
nothing else will ever warn, so the next new warning fails the job and gets
read.

Trading two narrowed flags for a conventionally placed `CLAUDE.md` is the better
side of that deal: this repository should look like the repositories it sets up.

## Running the plugin on itself

`.claude/settings.json` enables the plugin and **names no marketplace**:

```json
{ "enabledPlugins": { "livespec@livespec": true } }
```

Registering the checkout is a per-machine step, run once by hand:

```
/plugin marketplace add .
```

Until it is run, a session here has no `livespec:` skills — which is the intended
failure. The file used to carry `extraKnownMarketplaces` pointing at `"."`, and
that is what [#6](https://github.com/sargismarkosyan/livespec/issues/6) was
about: a marketplace name is machine-wide, so a committed project file naming a
directory source **repoints `livespec` for every repository on the machine of
whoever clones this one**, silently and without their asking. A project file may
enable a plugin; it should not be able to move a global name out from under the
repositories nobody in this checkout is looking at.

Pointing it at `sargismarkosyan/livespec` instead is the other wrong answer: that
loads the *published* skills while you are editing the working tree — two copies
of the method disagreeing inside the repository whose whole purpose is to stop
that.

### What loads here, and how that was established

[#6](https://github.com/sargismarkosyan/livespec/issues/6) was filed because the
paragraph that used to stand here described a behaviour **nobody had ever run**.
It has been run now — 2026-08-25, Claude Code 2.1.245 — and what it found is
below, because a binding that cannot say how it knows is the defect that issue
was about.

**The method.** Put a skill in `skills/` that exists in no published version, so
the working tree is the only copy that can produce it, and ask a session which
skills it can see:

```sh
claude -p "List the exact names of every skill available to you, one per line, no commentary." --model haiku
```

**The copy that loads in this repository is the working tree.** The session
listed every skill then shipping — seven at the time; `doctor` has since made it
eight — *and* the marker. That is the claim this section always made, and it is
now an observation. The count is of the day it was run and is not maintained
here; `ls skills/` is the answer to how many there are now.

**The declaration above is not what makes that true.** Run from a copy of this
repository at a different path — its own `.claude/settings.json`, its own
marker — the same session still returned *this* checkout's marker. Resolution
went through the machine-wide marketplace registry
(`~/.claude/plugins/known_marketplaces.json`), where `livespec` points at
`/home/sargis/Projects/livespec`, and not through the project file at all.

### The three mechanics that follow

- **A marketplace is named by its own `marketplace.json`, and the name is
  machine-wide.** `claude plugin marketplace add <dir>` registers a directory
  under the `name` its manifest declares, whatever the directory is called —
  verified with a throwaway copy whose manifest said `livespec-probe`. Claude
  Code registers one marketplace per name per user, and
  [adding a second under the same name replaces the first](https://code.claude.com/docs/en/plugin-marketplaces).
- **A project's `extraKnownMarketplaces` applies only after the folder is
  trusted**, and never in a `claude -p` session — headless runs registered
  nothing.
- **An `enabledPlugins` id whose marketplace is not registered is skipped in
  silence.** Not a warning, not an error; a `--debug` line, and no skills:

  ```
  [DEBUG] Skipping orphaned enabledPlugins entry livespec@livespec-local: marketplace not registered
  ```

### Why the rename in #6 is not the fix it looked like

That issue chose to rename the project marketplace to `livespec-local` so it
could not collide. Renaming the key in `.claude/settings.json` and enabling
`livespec@livespec-local` **loads no livespec skills at all** — the debug line
above is from exactly that configuration. The name is not the key's to choose:
it comes from `.claude-plugin/marketplace.json`, which says `livespec` because
that is what the published marketplace is called and what every consumer's
`/plugin install livespec@livespec` names. A second manifest under a local
directory cannot stand in for it either — a marketplace may not source a plugin
outside its own root, which `claude plugin validate` refuses:

```
❯ plugins[0].source: Path contains "..": ./../..
```

So the collision is not a naming mistake here. It is the product's model — one
marketplace per name per machine — meeting a repository that is both the
published marketplace and a checkout of it.

### What this costs, and the check that shows it

**Registering this checkout moves `livespec` for every repository on the
machine.** Every other project enabling `livespec@livespec` then gets the working
tree, on whatever half-finished skill edit is sitting in it — the reference
repository too, if it enables the plugin that way. Dropping
`extraKnownMarketplaces` means this repository no longer does that *to whoever
clones it*; it does not stop the person who runs `/plugin marketplace add .` here
from doing it to their own other repositories, because that is a fact about where
marketplace names live rather than something a file here can decide.

`/plugin marketplace list` says which copy is current. One line under `livespec`,
and it is one of these two:

```
  Source: Directory (/home/sargis/Projects/livespec)   the working tree
  Source: GitHub (sargismarkosyan/livespec)            the published plugin
```

`/plugin marketplace add sargismarkosyan/livespec` puts it back to the published
copy for every repository at once, and `/plugin marketplace add .` from this root
takes it again. **Neither is per-project, and the skill names cannot tell you
which one you are on** — they are `livespec:refine-spec` either way. Only the
marker method above, or that list, can.

**A session here with no `livespec:` skills means the marketplace is not
registered on this machine yet** — the ordinary state of a fresh clone, and the
one `/plugin marketplace add .` fixes. Verified on 2026-08-25 with the marker
method: with `extraKnownMarketplaces` gone and the marketplace registered, a
session still listed the skills of that day and the marker, so the enable alone
is what this file has to carry.

### What ships beside the skills, and how that was established

`tools/doctor.py` reads two files from the plugin root — `CHANGELOG.md`, for what the
method changed between a consuming repository's stamp and the version installed,
and `.claude-plugin/plugin.json`, for that version — two levels up from its own
skill file. That the cache carries them is the packaging's, not this
repository's, so it cannot be gated from here; it is recorded instead. Read on
**2026-09-02**: `~/.claude/plugins/cache/livespec/livespec/0.27.0/` holds
`CHANGELOG.md`, `CLAUDE.md`, `CONTRIBUTING.md`, `LICENSE`, `README.md` and every
directory at this root — everything, which is what [CONTRIBUTING.md](../../CONTRIBUTING.md)
says and is now an observation rather than a description. A directory
marketplace is this working tree itself, so the same files are there by
construction. What *is* gated from here is the shape of the file the audit reads
by — see *Repository checks* in the table and the two faults in the record above.
A local `.claude/skills/` copy of a skill has nothing two levels up; the skill
says so once and audits the ledger without it.
