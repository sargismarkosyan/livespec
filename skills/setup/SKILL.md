---
name: setup
description: Set this process up in a repository, report on it, or bring it up to date. Setting up reads what is there, copies the gate in and proves it, writes specs/setup/README.md and the context file, then runs the persona, workflow and journey interviews. Reporting re-audits a repository that already has the process — every claim its bindings make, checked against what owns the answer, branch protection read back from the platform — and corrects only the record. Bringing it up to date plans what the plugin installed asks of its ledger and wires it one approved item at a time. Use when adopting livespec, when asked to check or audit the gates or whether the process still holds, when a ledger row has been deferred too long, or after a plugin update. Never writes application code.
---

# Set the process up, report on it, or bring it up to date

Every other skill reads `specs/setup/README.md` — **the bindings** — before it
assumes a command. This skill writes that file, reads it back later, and brings
it level when the plugin moves.

| The repository | The request | Do |
|---|---|---|
| has no `specs/setup/README.md` | any | [Set it up](#set-it-up), sections 1–8 |
| has one | check, audit, *does this still hold?* | [Report](#report): changes the record, never the wiring |
| has one | update, upgrade, or a report that ended naming wiring | [Bring it up to date](#bring-it-up-to-date) |

**It writes no application code**, and it invents no persona, workflow or journey:
those are [`refine`](../refine/SKILL.md)'s, each with its own interview.

`<plugin root>` below is two directories up from this file. The harness said where
it loaded this file from; never search for it.

# Set it up

## First: say what this will do, and wait

Before anything is written, say in a few lines:

- **what you will write**, by path, and what you will edit rather than create;
- **what already exists and would be overwritten**, by name;
- **that three interviews follow**, so the length is known before it starts.

**Then stop until they answer.** Somebody asking what the CI does has not asked for
this. Typing the skill's command starts the skill, not the writing: they still get
the list, and a shorter stop. A request that already says to write — *go ahead, no
need to check back* — is that answer: say the list in the same message and go on.
It never covers section 2, whose answers only they have, or replacing a file
somebody wrote by hand.

## 1. Read the repository

Find out what is true, and say it back in a short paragraph:

- **Language, test runner, coverage tool, package manager.** What is installed
  wins. Add no dependency for this process.
- **The command that already means "everything passes."** It becomes the
  verification command.
- **CI**: what runs, and what the required check is called.
- **Existing documentation**: pointed at, not rewritten.
- **What is already decided for every later change**, where a document says so, with
  its file. Never a pattern in the code: it shows what was done, not that anybody
  chose it.
- **How issues are filed here**: the tracker and the command that reaches it.
  Nothing later goes looking for this. *There is no convention* is an answer, said
  out loud.
- **Which harnesses run here**: the one this session is in, and any the tree shows
  (`.claude/`, `.pi/`, `.github/copilot/`). Each has a page —
  [Claude Code](../../harnesses/claude-code.md), [Pi](../../harnesses/pi.md),
  [Copilot CLI](../../harnesses/copilot-cli.md). One with no page is ordinary: work
  out the same answers, and say them.
- **Greenfield or occupied?** Section 7 is about the difference.
- **What a second tree would miss, and what two would fight over**: ignored files
  the app needs, ports, databases, containers, queues, and where the existing trees
  are, read from git's own list.

No tests and no CI? Say so. The process still installs, and the bindings admit that
the coverage gate has nothing to stand on yet.

## 2. Ask the seven things you cannot find out

One round, with your recommendation beside each. Everything else you decide and
record.

1. **What is being built, and what does a version deliver?** Something a person can
   look at: a recording by default; a benchmark number or an example that runs
   where there is no screen.
2. **Who is it for, and who is it not for?** A sentence each. This is the seed for
   `refine`, never a persona written from here.
3. **What is the verification command, and what is coverage over?** Ask what is in
   scope, and recommend **100% of what is left** once the exclusions are named. Say
   the figure. A threshold at today's score is a ratchet that never moves. An
   occupied repository names its untested modules as exclusions, each with its
   reason, so nothing fails on day one and the list shrinks in a diff.
4. **Is the main branch protected, and what is the required check called?** Their
   answer is where to start looking; section 5 reads it back from the platform.
5. **What proves a rule is true here, and how does a test say which rule it
   answers?** [`testing.md`](../../method/testing.md#first-what-proves-a-rule-is-true-here)
   has the two answers: an ordinary test suite, or graded cases where the product is
   judgment. **Recommend what the repository already runs.** Graded cases prove a
   weaker thing, so say that, and name the tool in the same breath: `claude plugin
   eval init <name>` writes the suite. Where that tool is not available — it is
   Claude Code's own — the cases are written in the format it reads. Never a case
   format of this repository's own.
6. **What does this talk to, and which of those can a test reach for real from
   here?** The store, the clock, the network and each service, the browser or
   terminal, who signs people in — one row each, per
   [`gates.md`](../../method/gates.md#the-boundaries). Recommend real wherever it
   can be started here. Otherwise *fake* only where a suite checks the fake against
   the real thing, and *unreachable* if not. An occupied repository writes down what
   is true today: a stand-in nothing checks reads *mocked*, dated from this sitting.
7. **What is already decided for every later change?** How it is built, and where
   the product is going. List section 1's candidates with their files, ask which
   still hold and what else there is. *Nothing yet* is a whole answer.

## 3. Put the skeleton in, and nothing more

```
specs/
  spec.md                what it is, the vocabulary, the storage contract
  personas/README.md     the layer's own rules; workflows/ and journeys/ too
  features/  changes/
  setup/README.md        the bindings; gate.json beside it
tests/
  behaviour/  unit/  workflows/
```

**Create a directory when something goes in it.** Empty folders read as a process
installed and never run. The layers' READMEs are worth writing now; everything else
waits for the skill that owns it.

## 4. Wire the gates, and prove them

### The traceability gate ships with this plugin

1. **Copy it in.** `<plugin root>/tools/gate.py` goes where the repository's scripts
   live, unchanged: one file of Python 3.9 or newer with nothing to install. CI runs
   that copy. **Never edit it**: an upgrade replaces it.
2. **Write `specs/setup/gate.json`**, only what differs from the defaults listed at
   the top of the file: usually `tests`, `claim` (how a test names its rule), `skip`
   (what marks a test not to run), `run` (the command that runs the tests and the
   count it prints, so fewer ran than exist fails) and `coverage`.
3. **Prove it.** `gate.py --prove` breaks a sample in a copy once per fault and names
   each nobody caught. It takes about a second, so the verification command runs it
   beside the gate.

**A repository with a gate of its own may keep it**, held to the same faults:
`gate.py --prove --with "<their command>"`. Show what it let through. Keep theirs
where that is nothing, or offer to replace it; never run two over the same rules.
Where that command refuses the sample itself, it prints the faults instead: compare them
with the ones their own fault run breaks, and show what is missing. Where the pipeline has
no Python, say so and do the same.

**Their gate staying does not rule out the file.** `gate.py --page` and `gate.py --promised`
read what it does not, and check no rule twice. Copy it in for those, with a `gate.json`.

**Give tests a way to name their rule**: a helper around the runner's grouping call,
`rule('<id>', …)` and `workflow('<id>', …)`, that throws where the test is written if
the id is missing from `specs/` or still `@planned`.

### Coverage is the language's own tool

- The demand and the exclusions are section 2's, and **the exclusions live in the
  tool's own config**: a list only the bindings know is a second copy.
- Say what the tool cannot measure: lines only, one language of two. Two languages are
  one gate; where they cannot be blended, the row names the part not covered.
- **Take it a second time over the rule-bound tests alone**, so that
  [new code no rule asks for fails](../../method/testing.md#code-that-no-rule-asks-for).
  `promised` in `gate.json` names the command, the lcov report it writes and `at_least`.
  Ask which they want: **100 from the first day**, recommended for a new product, or
  today's figure, which only goes up. CI needs the history of the main branch to see what
  is new. Measure branches too: some tools call a one-line function reached when its file
  loads. Where the tool cannot split the run or write lcov, the row says so. Break it once
  by hand, with a line no rule reaches.

**One command runs every gate, and CI runs that same command.**

### The real thing, reachable

A row reading *real* claims a test here can start the thing. Wire that now — the
container, the sandbox key, the mail catcher — and run one test through it before the
row is written. The suite may gain tooling; the app gains nothing. Where the app would
need code, the row reads *unreachable* and the hand-back says why. Then add a `doubles`
pattern to `gate.json` for each boundary reading *real*, so the gate fails a rule-bound
test that stands something in for it.

### Break by hand what the gate cannot

A failing test, and a module well under the coverage thresholds: run the verification
command on each, read the message, revert, and write both into the bindings with the
date.

### The report, which can never fail the build

[`gates.md`](../../method/gates.md#the-report-is-not-a-gate) says what it carries: what
the change did to the spec layer, from `gate.py --json`, and the pipeline's own run
beside the one the body quotes. Use the platform's words: on GitHub Actions a job with
`continue-on-error: true` that comments; on GitLab one with `allow_failure: true` that
posts a note. **It reads the description from the platform's API**, never a pipeline
variable. Where a pull request cannot carry a comment, the row says so. Wire it before
the questions below: what sits after a question is lost first.

### The page that says what is built, and why

`gate.py --page <file>` writes one HTML page from the specs and the tests: every rule,
the change it came with, the tests that hold it, the agent's decisions nobody has looked
at, and what is known to be unchecked. Have the pipeline write it on every merge to main,
or wherever it already runs where nothing runs on main, and keep it where the person
already opens things: the platform's pages, or a build artifact. It holds what the specs say, so **it is never more public than the repository**;
publishing it anywhere new is theirs to say yes to. It fails nothing.

### The cost of each workflow walk

[`gates.md`](../../method/gates.md#what-a-change-costs-a-workflow) is the rule, and
`<plugin root>/tools/walkcost.py` is the comparison, copied in with `# livespec walkcost
<version installed>` as its first line. Its docstring gives the samples and the policy
file.

- Measure with what the repository already runs; propose a tool only for a layer nothing
  there can measure, and install it only on a yes.
- Recommend five rounds a side. Set no budget until a count is chosen with the person,
  and never one on a time.
- One job walks base and branch in turns on one runner, posts where the report does, and
  runs again when the body is edited. Say what it costs in minutes first.
- Walks that bill or take an hour read *not applicable*, with that reason; no walk yet
  reads *deferred*.

### Two offers, each waiting for an answer

**Running the free checks before a push.** Say what it would be — `.githooks/pre-push`,
turned on with `git config core.hooksPath .githooks` — and wait. Push rather than
commit, because ten commits would learn the same thing ten times. Nothing that bills per
run goes in it, nothing leaves CI because of it, and it
[gets no row](../../method/gates.md#and-what-is-not-wiring-at-all). A no ends it.

**A directory and a command for trees.**
[`repository.md`](../../method/repository.md#several-changes-at-once) says what every
tree must be. Recommend `.worktrees/` at the root, ignored, and one command in the
repository's own language: `new` makes a tree ready to work in, `list` says which are
safe to remove, `clean` removes those and lists the rest with why. Sort section 1's
resources into *own*, *shared* and *contended*. Wait; a no writes the steps into the row
instead. Then prove it: make a throwaway, run verification in it and again in the first
tree, clean it, and date the row — or write *unproven*, with why.

## 5. Write the bindings

Copy [`templates/bindings.md`](../../templates/bindings.md) and fill it. Every
placeholder is filled or says why it is empty. **Keep the table headers and the stamp
line as they are**: the audit reads those. Every fact in it is about this repository; a
sentence that would survive a move to another belongs in the plugin.

The template says what each row holds. What is easy to get wrong:

- **Read platform settings back from the platform**, and write the command that reads
  them again with the date. A check named in a CI file says a job runs, not that a merge
  is blocked when it fails; *there is no token for this* is a claim about the platform
  too. A command is the forge's own — `gh` on GitHub, `glab` on GitLab — and is run once
  here before its row is written, or the row reads *unobserved*, with who can read it.
- **Offer, never make, a change to the platform**, and wait: deleting a merged branch,
  without which a stacked pull request merges into a dead branch; the merge queue, with
  its own event added to the workflow that runs the required checks; or, where no queue
  is offered, updating branches from main and merging once green. If only a write shows
  whether a queue is offered, use a disabled rule on a branch that does not exist, and
  remove it.
- **Claiming an issue**: read the tracker's labels first. One that already means *in
  progress* is the marker; otherwise offer to create `in-progress`.
- **Tracker**: written even when obvious, and *there is no tracker* when there is none.
- **What a change must show** answers, per kind of change: a recording, a still, or
  nothing to see. **A sketch is owed** is a separate answer. The picture is recorded from
  the app, the sketch is drawn from the spec, and a repository with no screen still has
  specs.
- **Standing decisions**: only what the person confirmed, in their words, in
  `specs/setup/constraints.md` from
  [`templates/constraints.md`](../../templates/constraints.md). None: *none yet*, with
  the date.
- **Pull request description rules**: write `specs/setup/pull-requests.md` from
  [`templates/pull-request.md`](../../templates/pull-request.md), every blank filled for
  this repository. Agents that never load this plugin read it too.

**Then the ledger.** With the copied gate, only the rows in the template; with a gate of
their own, a row for every gate, which `doctor.py --reshape` prints.
[`gates.md`](../../method/gates.md#what-is-wired-and-what-is-not) has the four states.
What section 4 wired reads *unobserved* until the pipeline is seen refusing something. A
row says what it does not cover. Write *deferred* only where the layer exists and the
check does not, and *not applicable* only where nothing is missing. A gate the method does
not name is `local:`; never invent a `gate:` id. Once written, run `python3 <plugin
root>/tools/doctor.py --adopt`, which fills in the versions and the stamp.

## 6. Write the context file, or audit the one that is there

**One file.** The instructions file the harnesses here read first, named in the
bindings' **Context file** row. Where there is none, ask which name, recommending
`AGENTS.md` when more than one harness is in use. Where both `AGENTS.md` and `CLAUDE.md`
exist, one harness reads only one of them: propose one text, in `AGENTS.md`, with
`CLAUDE.md` as the one line `@AGENTS.md` where Claude Code is in use, carry over what only
the other knew, name `AGENTS.md` in the row, show it, and wait. A no leaves both, and the audit
keeps reporting it.

[`claude-md.md`](../../method/claude-md.md) lists what must be in it. **It is a list of
requirements, not a file to copy.** Read an existing file against the ten, and say
*met*, *missing* or *stale* for each before touching anything.

- **Only a line is wrong**: fix it, show it, go on.
- **Anything is missing, or something the method rules out is there**: rewrite it. List
  every fact only this file knows, carry each or name it as dropped with the reason,
  **show the whole file, and wait.** The yes that started the sitting did not cover
  replacing a file somebody wrote.

Three things are usually missing: who writes what (#2), the line between the plugin and
this repository (#4), and where issues go (#10). Never hand back without #10. Its step
that opens a pull request links the description rules and waits for the required checks;
its block of commands carries the tree command.

**Last, the ceilings**, measured once the file is finished: **Context file ceiling**,
[never above the method's own](../../method/claude-md.md#length), and **Ceilings** for
the code, the rules and whatever else only grows
([`process.md`](../../method/process.md#the-rules)).

## 7. An existing codebase gets no retroactive specs

- **Write nothing about behaviour that already exists** except where a change is about to
  touch it. The gate cannot tell an accurate backfilled spec from a guess.
- **The spec layer starts today**, with the next change.
- **Existing tests claim no rule** until a rule exists that they answer to. Say so in the
  bindings.
- A promise the codebase already breaks is a bug, and goes through
  [`todo`](../todo/SKILL.md).

## 8. Enable the plugin, then keep going

Declare livespec for every harness section 1 found, in its own committed file, as its
page's *Enable it in a repository* says. Merge into a file that is there. Pin a version
only when asked. A harness nobody here runs gets no file. Say what each needs before it
loads: a trusted folder, a new session.

Then report, short: the verification command and that it is green; what was broken and
that it failed; which rows are not wired, and which boundaries read *mocked* or
*unreachable*, read off the ledger; the tree command and its proof; what the context file
still lacks; and which layers are empty.

**Then fill them, in the same sitting**, with `refine`: personas, then workflows, then
journeys. The sittings are chained; the approvals are not: each has its own interview,
change spec and yes. Stop the moment they say stop, and hand back what is left.

**Then land it.** Commit the specs and open one pull request, its description written to
the rules section 5 wrote. What is on trial is the wiring: say whether the required check
ran and what it said, and whether the report arrived. A check that refuses it is the
wiring working. Fix it, and hand back green or named not green. **Do not merge it.** What
was seen working becomes *automated*; where there is no remote, no CI or no permission,
the rows stay *unobserved*, and the hand-back names the report as what reads them again.

# Report

The ledger is typed once and then trusted for years. The report is the second reading,
held to a list so that what it skipped shows. **It changes the record and never the
wiring**: what is missing is the sitting's, in a pass of its own.

### R0. Run the tool

```sh
python3 <plugin root>/tools/doctor.py specs/setup/README.md
```

Keep what you write along the way in a folder from `mktemp -d`: another session may be
running this skill on the same machine, and a fixed name in `/tmp` is then its file too.

It prints **the record**: one line per check in
[`requirements.md`](../../method/requirements.md#the-ids), each `clear`, `open`, `n/a` or
`unanswered`, with its evidence. Save it to a scratch file, not over the audit record the
bindings name: that is the previous run, and the next pass compares against it. Lines
marked *script* are answered; do not argue with them from memory. Exit **3** means there
are no bindings: say so in a line, offer the sitting, and stop.

### R1. Answer every line marked *unanswered*

Each carries its question and the command the bindings name. **The tool printed that
command and did not run it**: it is text somebody typed, and running it is yours, under
the person's permissions. Replace `unanswered` with `clear`, `open` or `not-read`, and put
the command and the first line of what came back beside it, or why it could not run. An
`open` line says what closes it. A row that names no command is corrected to name one.

**One refusal is an answer.** No network, no credentials or a denied permission reads
`not-read`, naming who can read it. Do not retry it in pieces or through a subagent.

What the questions turn on:

- **What a row leaves uncovered** (`row-uncovered`). The tool lists the languages,
  packages and services in the tree beside what the rows name. Say which part has no gate.
- **A ratchet** (`demand-is-a-ratchet`). Read the demand from the coverage tool's own
  config. Equal to today's score, it was measured rather than chosen, unless it is the
  whole of what is in scope. Correct the row, not the number.
- **The boundaries** (`real-starts-here`, `fake-suite-green`). Start what the row names.
  The tests are the authority: a *real* row they contradict becomes *mocked*, naming
  them, and a *fake* with no suite is a mock. What cannot be started from here is
  `not-read`.
- **The platform** (`merge-blocked`, `check-name`, `who-bypasses`,
  `credentials-present`). Whether a merge is blocked, the check's name as the platform has
  it, who can bypass, tokens included, and whether a credential called missing exists one
  level up.
- **Where a stack lands** (`merged-branch-deleted`, `merged-off-main`). Deletion off is
  `open`. Then list each pull request merged since the stamp into another branch whose
  commits never reached main. Move nothing.
- **Main, and merges** (`main-green`, `merge-queue`). Every run since the last audit,
  naming the first and the last red. The queue is required and its checks run on its own
  event, or both settings of the fallback are on.
- **The range** (`entry-moved-here`). Read each entry for where to look, never as tasks.
  What is asked is in the method as it stands now.
- **The context file** (`loop-per-claude-md`), against every item `claude-md.md` asks. A
  rule the history shows broken here belongs in its rules list.
- **The prose** (`prose-phrases`). Each *not built yet* or *to do* is a row on the clock,
  or it is nothing. Say which.
- **The description rules** (`pr-body-rules`). Each part the line names is there, in this
  repository's terms, and true now.
- **A fresh tree** (`fresh-tree-green`). Make a throwaway, run verification, clean only
  that one, and see the tree list as it was. Red is `open` with the first failing line.

### R2. Correct the record, and only the record

The bindings and the context file, each row shown as it will read, then written.

- A row that claims more than was wired says what was. A *not applicable* row the tree
  contradicts says what the tree says. A row marked `decided:` is a choice, left alone.
- Wiring the method now asks for and this repository lacks becomes *deferred*, since which
  change. Past two changes it is wired or written off, and a *mocked* boundary likewise:
  both are the sitting's.
- In a ledger older than the template, write the matched id into each row and leave the
  columns. `--reshape` is the sitting's.
- Two instructions files, a missing *Standing decisions* row and a context file that needs
  rewriting stay open, for the sitting.
- **Never move the stamp for having read.** It follows the wiring.

### R3. Let the tool decide whether it is finished

```sh
python3 <plugin root>/tools/doctor.py --validate <the scratch file>
```

It refuses a record with a line missing or unanswered, an `open` with nothing that closes
it, a `not-read` with no reason, a judgment with no command beside it, or a working tree
changed beyond the record. Go back to the line it names; there is no other way through.
Accepted, it writes the record where the bindings say and prints **the reply**: what is
open, most dangerous first, what was not read, what was decided, and, where wiring is left,
the command that starts the sitting. Hand that back as printed, and commit the record with
the corrections. `--check <record>` gives the same verdict and writes nothing.

# Bring it up to date

**Diff the ledger, never overwrite it.** An upgrade is a transaction on file, in the upgrade
ledger the bindings name: what was asked, what each item came to, every check's last answer.
Look for an open one first, here and in each tree, and **resume it**.

1. **Report**, as above, and commit it: *livespec audit before A → B*.
2. **Plan.** `python3 <plugin root>/tools/doctor.py --plan` lists what the plugin installed
   asks of this ledger, from the id table and not from the changelog. `--plan --write` opens
   the transaction, or extends an open one; commit it. Wiring the report left open is owed
   the same way.
3. **One brief, one yes.** In one message of at most fifteen lines: what changes for the
   person, then only the questions that are theirs, each with what you recommend and why.
   Theirs is what changes how they work, costs them something, or touches a setting or the
   outside. The rest you decide, and list in the pull request as the agent's; what you ran,
   filed and committed goes there too. **The brief waits for no slow check**: start it, such
   as the fresh tree, in the background, and answer its line before step 5. A yes takes every
   recommendation. **Then go on to a green pull request without stopping**, except for an answer
   that turns out wrong.
4. **Each item.** Wire it, break it on purpose and watch it fire, write the outcome and its
   evidence on the item's line, and commit both, green. Outcomes: *wired*, *reproven*, *built*,
   *deferred*, *decided*, *retired*, *failed*.
   - **Their own copy of the loop comes first**, item or not. The context file and the process
     notes restate the method, and an agent reads them before it: a step that still asks for
     what [the loop](../../method/process.md) no longer does wins every time. Go
     through them sentence by sentence, the rules under the loop included, and look hardest
     where theirs asks for a yes, orders a spec, or ends the session. Correct the copy, or
     replace it with the link. **A skill of theirs that a step names is read too**, and not
     changed: where it waits for a yes of its own, such as before filing an issue, the brief
     asks whether the request may count as that yes.
   - *Retired*: drop the row, with what it named here — its command, its fault, the prose
     about it.
   - **A newer gate** (`gate-current`): replace the copied file whole, and run `--prove`.
   - **A gate that refuses the tree as it stands is not committed**: its row reads *deferred*
     with the findings, and the hand-back offers `todo`. One already past the clock is wired
     or written off.
   - A check needs nothing here, because the report answers it. A missing *Standing decisions*
     row is asked for, as in section 2.
   - **A repository with a gate of its own** is offered the shipped one. With a yes, prove it,
     then drop the rows it answers for.
5. **Report again**, `--validate` it, then `python3 <plugin root>/tools/doctor.py --finalize`:
   it raises what was answered, returns to *pending* what the record still finds, and closes
   the transaction when nothing is. Report once more and commit: *livespec audit after A → B*.
6. **Open one pull request**, *livespec A → B*, naming both audits, each item with its outcome,
   and what is still pending. Merging is the person's.

**Where the repository pins livespec for Pi**, the pin bounds the ledger: no row is raised
above it. [Pi's page](../../harnesses/pi.md) says how a pin is moved or dropped.

**A ledger older than the ids** is matched by the labels in the table's *aliases* column. A row
two ids could claim is the person's to settle, and one no id matches is `local:` or nothing.
`doctor.py --reshape` prints the tables in the template's shape; apply it with the person there.
A row nobody can date says *predates the ledger*.

# What this skill refuses

- **Writing the first file before the list was shown and answered.**
- **Writing application code**, a test for existing code included.
- **Merging what it opened.**
- **Inventing a persona or a workflow, or answering the interviews it starts.**
- **Changing a platform setting or creating a label unasked.**
- **Removing a tree with work in it**, or committing a secret or putting one in a tree any
  way but from its one source.
- **Adding a dependency** to make the process fit.
- **A coverage number nobody chose**: copied from elsewhere, or taken from today's score.
- **Replacing a file somebody wrote** without showing what is lost.

**In the report, also:** wiring anything, a threshold it found wrong included; releasing a
claim or writing to the tracker; cleaning any tree but its own throwaway; starting the sitting;
turning a row somebody watched fire back to *unobserved*; reading a green pipeline as an answer
about the platform; and handing back without the record.
