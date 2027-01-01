# Bindings

The part of the process that is this repository's own: every command, threshold
and path the method leaves to the repository. Every skill reads this file first.
`setup` writes it from this template and reads it back in its report. **Nothing here is
the method** — a sentence that would survive being moved to another repository
belongs in the plugin, not here, and the audit tool reads only the table
headers and the stamp line below, so keep those as they are.

## The table

| | |
|---|---|
| **Verification** | `<the one command that runs every gate>` |
| **What it returns** | <each exit code and what it means> |
| **What it runs** | <the gates, in order> |
| **Before the push** | <the local hook, if any — opt-in, bypassable, and given no row anywhere> |
| **Language** | <language and version> |
| **Package manager** | <or "none"> |
| **Traceability gate** | `python3 <path>/gate.py` — livespec's own file, copied in and never edited; its settings are `specs/setup/gate.json`. Or *the repository's own*: its command, and the date `gate.py --prove --with` last found nothing it lets through |
| **Coverage gate** | `<command>`, or *none — see What has no gate* |
| **Coverage thresholds** | <lines / branches / functions — the whole of what is in scope, or the figure chosen and why> |
| **What coverage does not reach** | <named in the tool's own config; pointed at from here, never listed here> |
| **Fault injection** | `python3 <path>/gate.py --prove`, run by the verification command; <what was broken by hand, a failing test and an uncovered module, and when> |
| **Required checks** | <the names the platform has, read back from it; and the platform's command that waits on a pull request's checks and says which failed, with the date it was watched> |
| **Tracker** | <the host, and the command that files there — or "there is no tracker"> |
| **Where the app runs** | `<command>`, or *nowhere — there is no app* |
| **Deliverable of a version** | <which changes owe a picture and in what form — a recording, a still — and which owe none and get *nothing to see* in the pull request instead; three answers, per kind of change, never one for the repository> |
| **What a change here must show** | <which changes owe a picture, in what form, and where it goes — *Deliverable of a version* is the same row> |
| **Trees** | <the one directory every tree lives in, ignored; the command that makes, lists and cleans them; and the date a throwaway tree it made last went green — or *unproven*, with why> |
| **What trees share** | <each resource a tree touches, as *own* (and how the command works it out), *shared* (and what starts it once) or *shared and contended, decided* (and why that is acceptable); and the env file's one source, with the lines each tree changes> |
| **Claiming an issue** | <the marker that says an issue is taken, the command that puts it on and takes it off, and the command that lists the issues carrying it — or *not applicable, decided*, when there is no tracker> |
| **Parent and child issues** | <the tracker's command that files an issue under a parent, and the one that lists a parent's children, with the date it was watched — or *none*, where the tracker cannot link them and a child names its parent in its first line> |
| **What a pull request will close** | <the platform's own command that lists the issues a pull request will close when it merges, read from the platform this repository is on, and the date it was watched listing one — or *not applicable, decided*, where a merge here closes nothing: no tracker, or issues on another host than the pull requests> |
| **Several merges at once** | <the platform's merge queue — the setting, the event the required checks run on, and the date a merge was watched through it — or *not available, decided*, with the platform's refusal, the fallback's settings (update a branch from main, merge once green) and the commands that drive it, one pull request at a time> |
| **The main branch's runs** | <the platform's command that lists the pipeline's runs on the main branch, newest first, so the audit can say whether what was released was green — or *not applicable, decided*, where nothing runs there> |
| **Upgrade ledger** | <where the upgrade's transaction is kept — `specs/setup/upgrade.md` unless named here> |
| **A sketch is owed** | <which changes owe one before approval — a repository with no app still has change specs. Never how it looks: no template, tool or style is named here> |
| **Context file** | <the one instructions file the harnesses here read first — `AGENTS.md`, `CLAUDE.md`, or another — named so the gates and the audit read it rather than guess> |
| **Context file ceiling** | <the size the file may not exceed, in a unit the gate reads — written from what the file is when the sitting has finished with it, with the command that reads it and the change that set it; raised only in the change that needs the room, and never above the limit the method names> |
| **Ceilings** | <each part that only grows — the code, the rules, whatever every session loads — with the size it may not exceed, in a unit the gate reads, written from what it is when the sitting has finished; lowered when it shrinks, raised only in the change that needs the room, with the reason here beside the number> |
| **Standing decisions** | <the file holding what is decided for every later change — `specs/setup/constraints.md` — or *none yet*, with the date it was asked> |
| **What proves a rule** | <an ordinary test suite, or graded cases — and why> |
| **How a test claims its rule** | <the helper and its import — where graded cases prove the rules, the row is *How a case names its rule*> |
| **Rule discovery** | <where rules live and what one looks like — with graded cases, *Case discovery*: where cases live> |
| **Spec-bound coverage** | <the rule-bound measure, or *not applicable* and why> |
| **Pull-request report** | <what produces it and where it posts; never a gate> |
| **Audit record** | `specs/setup/audit.md` — written by the audit, one line per check, replaced on every run |
| **Pull request template** | <the template the platform fills a new pull request with, by the path it reads it from — or *none*, decided; and the heading of the section a release copies from a body into a published changelog — or *none*, decided, where nothing is published from a body> |
| **Pull request description rules** | <the file holding how a description is written here — `specs/setup/pull-requests.md` unless named here — written from the plugin's `templates/pull-request.md` for this repository's template, closing line, tracker and commands, and linked from the context file's step that opens a pull request> |
| **What a contributor owes a release** | <label, changelog, picture, Gherkin, and the run under the verification command when the change touches the tests — whatever the pipeline cannot work out for itself> |

## Gate wiring

**Reconciled against livespec <version> on <date>.** One row per gate the
method names — including the ones not wired, which is the half a repository
otherwise forgets. A gate this repository has that the method does not name
gets a row too, with the `local:` prefix: held to the same states, required by
nothing.

A row reads *automated* (and names the command), *unobserved* (wired, and
nothing has yet watched it refuse a change), *not applicable* (with the reason
— a decision, not a gap, and `decided:` marks the ones that were chosen) or
*deferred* (since which change, and why). A row about anything outside the
tree carries how it was read back: the command, and when.

*reconciled* is the release a row was last brought level with, written by the
sitting that wired it (`doctor.py --adopt`), never by the audit; a `local:` row
reads `—`. The stamp line above reads the oldest of them.

| id | gate | state | evidence | reconciled |
|---|---|---|---|---|
| `gate:rule-to-test` | a live rule no test claims | <state> | <command, or why not> | <version> |
| `gate:test-to-rule` | a test claiming a rule that does not exist | | | <version> |
| `gate:planned-unclaimed` | a `@planned` rule or workflow that is claimed | | | <version> |
| `gate:feature-to-workflow` | a feature naming no workflow, or one that does not exist | | | <version> |
| `gate:workflow-to-feature` | a workflow claimed by no feature | | | <version> |
| `gate:workflow-walked` | a workflow walked by no test | | | <version> |
| `gate:workflow-to-persona` | a workflow naming no live persona | | | <version> |
| `gate:persona-to-workflow` | a persona named by no workflow | | | <version> |
| `gate:journey-to-workflow` | a journey naming a workflow that does not exist | | | <version> |
| `gate:workflow-to-journey` | a workflow naming no journey — warns, does not fail | | | <version> |
| `gate:workflow-to-phase` | a workflow naming a phase that no journey it names has | | | <version> |
| `gate:structure` | one feature per file, unique ids, every rule with an example, no example outside a rule | | | <version> |
| `gate:coverage` | lines, branches, functions | | | <version> |
| `gate:boundary-double` | a rule-bound test doubling a boundary declared real | | | <version> |
| `gate:boundary-fake-suite` | a fake row naming no suite against the real thing | | | <version> |
| `gate:boundary-recorded-age` | a recorded row past its age | | | <version> |
| `gate:boundaries-table` | rule-bound tests present and no boundaries table | | | <version> |
| `gate:crossing-names-a-boundary` | a rule tagged `@crosses:` a boundary the bindings have no row for | | | <version> |
| `gate:feature-to-feature` | a feature using a feature that does not exist | | | <version> |
| `gate:workflow-budget` | a count a workflow walk makes past its budget | | | <version> |
| `gate:workflow-regression-answered` | a walk past its allowance the pull request does not answer | | | <version> |
| `gate:context-file-ceiling` | the context file past the ceiling the bindings name, or with no ceiling row | | | <version> |
| `gate:part-past-its-ceiling` | a part larger than the ceiling the bindings name, or no Ceilings row | | | <version> |
| `gate:context-file-shape` | the context file missing, or without its loop, its commands, or its pointer to the bindings | | | <version> |
| `gate:skipped-test-claims-nothing` | a rule-bound test marked skipped, focused or expected to fail claims no rule | | | <version> |
| `gate:fewer-ran-than-exist` | the runner reporting fewer rule-bound tests than the tree holds | | | <version> |
| `gate:verified-to-fire` | every gate broken on purpose and seen to fire | | | <version> |

### The wiring that must never gate

| id | wiring | state | evidence | reconciled |
|---|---|---|---|---|
| `wiring:pr-report` | the pull-request report | <state> | <what produces it — unobserved until one was watched arriving> | <version> |
| `wiring:rule-bound-measure` | the rule-bound measure, reported beside the gated number | <state> | <how, or why not> | <version> |
| `wiring:run-beside-claim` | the run beside the claim — the report printing the pipeline's own run next to the run block the pull request carries | <state> | <what prints it — unobserved until the two were watched disagreeing> | <version> |
| `wiring:workflow-cost` | the cost of each workflow walk, base against branch, on the report | <state> | <the job and the policy file — unobserved until it was watched reporting a move> | <version> |

### The boundaries

One row per thing the app talks to that is not its own code — the store, the
clock, the network and each service on it, the browser or terminal, the
identity. The names are this repository's; the prefix is the contract. A row
reads *real*, *fake*, *recorded*, *mocked* or *unreachable*, and says what it
leaves uncovered in the same breath.

| id | boundary | state | since | evidence |
|---|---|---|---|---|
| `boundary:<name>` | <what it is> | <state> | <change spec> | <what reaches it from here, what keeps it honest, what it leaves uncovered> |

### Workarounds

What this repository does its own way because of a gap owned somewhere else.
Each row names what would end it; the row comes out when the workaround does.

| instead | gap | filed | ends when |
|---|---|---|---|

## The fault injection record

<what `gate.py --prove` cannot break, broken by hand once: a failing test, and a
module well under the coverage thresholds — what the command said, and the date.
Everything the gate itself reads is proven on every run and needs no record>

## Branch protection

<read back from the platform, never inferred from the tree: whether a merge is
blocked, the check's name as the platform has it, who can bypass — with the
command that reads it again and the date, as *read back on YYYY-MM-DD*, which
every audit moves once it has read it again>

## What has no gate, and what that misses

<what this repository deliberately leaves ungated, and what that costs>

## Notes from the sitting

<what is true of one machine rather than of the repository — the local hook,
what was left to the pipeline, the line somebody types to opt in>
