# livespec

## What it is

A Claude Code plugin: five skills and the method they run, installed into
somebody else's repository so that the specification there cannot quietly stop
being true. Pi is the second named host: it loads the same skills as a package,
and where the two differ, the skills name both. The code stays the source of truth; the spec carries the context the
code cannot — who it is for, what they were trying to do, what was dropped and
why — and the connection between them is a thing that can fail a build.

**What this repository is for is not the same as what the plugin does.** The
plugin is prose that an agent reads. This repository is where that prose is
argued over, held against cases, and released. Optimising it like an application
— more features, more surface — is the wrong instinct: every skill added here is
context that every session of every user pays for, forever.

## The vocabulary

Use these words and no others for these things. A synonym invented in one file is
how two documents start meaning slightly different things.

| Word | What it means here |
|---|---|
| **skill** | One `skills/<name>/SKILL.md`. The only thing a host loads from this repository. |
| **host** | The agent harness a session runs in, which loads the skills: **Claude Code**, as a plugin from the marketplace, or **Pi**, as a package from git. Two are named and no other is promised. Where they differ — the command a person types, where the plugin's files are, the file that enables it, the instructions file read first — a skill names both, and works out which one it is in rather than assuming. |
| **method** | The portable part, in `method/`. Names no command, filename or language, and no threshold that is a repository's own — the one number it carries is the reader's, and a reader is what every repository shares. |
| **binding** | The part that is one repository's own — its commands, thresholds and paths. Lives in that repository's `specs/setup/README.md`, never here. |
| **payload** | `method/`, `templates/`, `tools/`. Ships to every user, loads only when a skill body sends the agent to it. |
| **component** | What a host loads on its own. Here that is `skills/`, under either host, and under Pi one extension, `extensions/livespec-hint.ts`, that shows the person a footer line from `tools/behind.py` and never reaches the model. |
| **always-on cost** | The characters every session pays for a skill's name and description, whether or not it fires. Measured by `checks.py`, budgeted, and the reason a description is the expensive field. |
| **fire** | A skill triggering on a request. **should-not-fire** is the case that holds a description from grabbing too much. |
| **case** | One directory under `evals/` — a prompt, its graders, and the tags saying what it holds. This repository's unit of test. |
| **grader** | One file that scores a case. An **outcome grader** scores what came out; `tool_used` only says something fired. |
| **arm** | One side of an ablation run: with the plugin loaded, or without. **Δ** is the difference, and it is the only number that says anything about livespec. |
| **consuming repository** | Somebody else's repository, with the plugin installed. Where `specs/setup/README.md` and the gates actually live. |
| **version** | A change spec. A version is the state of this repository after one shipped — `0003` up to `0116`, a day and a slug after them. |
| **stamp** | The plugin version a consuming repository's ledger was last reconciled against — *livespec 0.25.0*, a release and never a change number. It follows the wiring: it moves when the wiring is brought level with the method, and a reading that only corrected the record leaves it where it was. What the method changed between it and the plugin installed is read from `CHANGELOG.md`. |
| **sketch** | What the person deciding on a change spec is shown beside it: the evidence that spec argues from, drawn *from* the spec. Never recorded from an app — that is the **picture** a version ships with, and the two are separate objects arriving at separate steps. |
| **boundary** | Something the app talks to that is not its own code — the store, the clock, the network and each service on it, the browser or terminal it is used through, the identity it signs people in with. A consuming repository's bindings carry a row per boundary saying how a test there reaches it: *real*, *fake*, *recorded*, *mocked* or *unreachable*. Not the edge of a promise — the case just inside or just outside it — which is the other thing the word used to mean in the feature template. |
| **stand-in** | Whatever a test uses in place of a boundary — a fake, a stub, a mock, a recording. The word covers all of them so that *mock* can be kept for the one nothing checks against the real thing, and *fake* for the one something does. |
| **tree** | One checkout of a consuming repository that a change is made in — a linked worktree or a second clone. Several are in flight at once, one change each. A **fresh tree** is one just created, before anything has been done to it. |
| **claim** | The mark in a consuming repository's tracker saying an issue is taken: the marker its bindings name, and one comment giving the branch, the tree, the harness and the session id. Read before anything is written about the issue; never released by age. |
| **parent** | An issue for a request bigger than one change. Never built itself: it holds the job, the plan as it stands and a comment each time a child ends, and closes when its job is answered. A **child** is an issue under it, linked the way the repository's tracker links them, one change or one validation each; a **leaf** is a child with none of its own. *Work item*, *sub-issue* and *epic* are what trackers call these; here they are issues. |
| **validation issue** | A child that answers whether or how an approach works, before the children that depend on it are cut. Names the question, the paths to try and what would settle it; opens no pull request, merges nothing, and ends with its **finding** written on itself and on the parent. |
| **check** | One thing an audit of a consuming repository's wiring is held to, with a permanent id in the method — a kind (a script answers it, or a mind does), the version it arrived in, and a severity. The list is one table; nothing an audit checks is enumerated anywhere else. |
| **audit record** | What an audit writes in a consuming repository, at the path its bindings name: one line per check, in a state from a fixed vocabulary, with the date the line last changed. Replaced on every run; refused, and the audit with it, if a line is missing. |
| **decided** | The one word that marks a ledger row as a choice rather than a gap — *not applicable, decided: …*. Listed among the decisions, never among the findings; the tree is not read against it. |
| **standing decision** | Something the person decided that binds every later change in a consuming repository, how it is built or where it is going, kept in its `specs/setup/constraints.md` with why and what would reopen it. It answers a question before the question is asked. Not **decided**, which marks one ledger row, and not an assumption, which is the session's own. |
| **audit surface** | The files a change to the audit lives in — `skills/setup/`, `tools/doctor.py`, `templates/bindings.md`, and `method/requirements.md`, the id table (in `method/gates.md` until [`0088`](changes/0088-the-list-in-its-own-file.md)). A pull request that moves any of them says in its body what the list of ids did, and the gate holds that to the table's diff. |

Two words deliberately **not** used: *documentation*, for anything under
`specs/` — it is a contract, and calling it documentation is how it stops being
checked; and *test*, for anything under `evals/` — they are cases, they cost
money to run, and they are graded by a model rather than asserted.

## What a version leaves behind

There is no build output and no database. What a version writes down, and where:

- **the pull request description** — this repository's deliverable for a version,
  and now also its **source**. There is no app to record, so there is no moving
  picture; what stands in its place is the Gherkin a change moved, quoted in the
  body and checked by the gate. See [setup/README.md](setup/README.md).
- **`.claude-plugin/plugin.json`** — the `version` field, which pins every
  install. A change merged without moving it reaches nobody.
- **`CHANGELOG.md`** — one entry per version. Also what an audit in a consuming
  repository reads, from the entry after its stamp to the one for the plugin
  installed, for where the method moved — as where to look, never as a list of
  tasks.
- **a git tag** `livespec--v<version>`, and the GitHub Release that carries the
  same entry.

**The last three are written by the pipeline, not by hand.** `main` is
production — the marketplace takes no ref, so `/plugin update` reads `version`
off that branch — and merging is therefore releasing. On merge,
`release.yml` derives the number from the pull request's `patch`/`minor`/`major`
label and the entry from its `## Changelog` section, then writes all three.
What a contributor leaves behind is the description; the rest follows from it.

**Nothing records which version of the method built a given commit** in a
consuming repository. Where a change here would read badly against old commits
there, the change says so in its own spec.

What a consuming repository *does* record is **setup-level**: the gate wiring
ledger in its `specs/setup/README.md` carries the plugin version that wiring was
last reconciled against. That is a fact about the process installed there, not
about any commit — no commit gains provenance, and the ledger answers *what is
this wiring level with*, never *which version wrote this line*. The two are
named apart here because a stamp on a repository reads, at a glance, like a stamp
on its history.

## The promises that belong to no single workflow

Standing commitments. A change spec that serves one of these rather than a
workflow names it here.

- **`always-green`** — nothing in this repository can fail a user's build. A
  plugin is available to an agent, not to a build runner, and the method is
  written so it never needs to be. A change that makes a user's CI depend on
  something installed by an agent session breaks this.
- **`context-budget`** — every session pays for the always-on descriptions. The
  budget in `checks.py` is a real ceiling, and widening a description is paid for
  in `evals/` with a should-not-fire case, never on a hunch.
- **`never-implements`** — no skill touches application code. `todo` files,
  `refine-*` specs, `record-clip` records. A change that relaxes this is a change
  to what livespec is and has to be argued as one.
- **`ids-are-permanent`** — a rule, workflow or persona id, once published, is
  never reused or renamed. Renaming one orphans every case pointing at it in
  every consuming repository at once.
- **`gates-are-proven`** — no gate ships without a fault that makes it fire.
  `inject.py` holds this one to account on every run.
