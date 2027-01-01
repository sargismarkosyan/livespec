# livespec

**Spec-driven development that leaves the code as the source of truth.**

Most spec-driven tooling points the arrow the wrong way: write a spec, generate
the code, and from then on maintain a document that nobody reads and nothing
checks. Six weeks later the spec describes a product that no longer exists, and
you are worse off than if you had written nothing — because now there are two
answers and one of them is lying.

livespec points it the other way. **The code is the truth. The spec carries the
context the code cannot** — who this is for, what they were trying to do, what
was considered and dropped, and why this shape rather than the obvious one. Then
it makes the connection between them a thing that can *fail a build*, so the spec
cannot quietly stop being true.

```
/plugin marketplace add sargismarkosyan/livespec
/plugin install livespec@livespec
```

That is Claude Code. [Pi, GitHub Copilot CLI and others](#installing) are below,
with how to wire it into a repository rather than a machine.

## What you get

Five skills, and the discipline they enforce.

| Skill | What it does |
|---|---|
| `todo` | Turns a testing session into researched GitHub issues — reproduces the bug, names the file and line, and files it. Fixes nothing. |
| `refine-spec` | Turns a request into a spec. Finds the *job* under the proposed solution, checks it against who the product is for, writes the Gherkin rules and the numbered change spec. Implements nothing. |
| `refine` | Keeps the layers above the features true by interview: who it is for, the bounded attempts it is built out of, and the arc over time with its seams — and refuses a persona, a workflow or a journey invented to make a wanted feature legal. |
| `record-clip` | Records the animated GIF a version ships with: the app being *used*, in a real browser. |
| `setup` | **Start here.** Sets the process up in a repository: reads what is already there, wires both gates in that project's own language, proves each one fires, writes its bindings file and CLAUDE.md, then runs the persona, workflow and journey interviews. Later it **reports** — re-audits every claim the bindings make against what owns the answer, branch protection read back from the platform, correcting only the record — and **brings the repository up to date** after a plugin update, planning what the new version asks and wiring it one approved item at a time. Whichever way it starts, it says what it will write and waits before writing any of it. |

Plus [the method](method/) — the loop, the repository conventions, what the gates
have to mean, how to write a test that earns its keep, and what a repository's
CLAUDE.md must contain — and [templates](templates/) for a change spec, a
persona, a journey, a workflow, a feature and the standing decisions.

## The shape of it

```
feedback in chat  →  researched issue  →  spec, approved  →  one small change
      ↑                                                            ↓
   the human uses the version  ←  merged  ←  pull request with a GIF in it
```

One change spec = one step = one version = one commit = one picture. Unrelated
changes never travel together, and nothing is implemented before its spec is
approved.

## What makes the spec stay true

**Traceability, enforced in both directions.** Every Gherkin rule carries a
permanent id; every behaviour test names the rule it exists for. A rule nothing
verifies fails the build. A behaviour test naming no rule fails the build. The
same loop closes one layer up: every feature says which workflow it serves, every
workflow names a persona and is walked by a test, every persona is named by a
workflow or explicitly retired.

**Coverage, alongside it.** Coverage alone rewards tests that touch code without
asserting anything anyone asked for. Traceability alone rewards tests that name a
rule and check it shallowly. Together they are hard to satisfy dishonestly, which
is the only property either one is for.

And **the gates are tested against deliberate violations** rather than assumed to
work — `gate.py --prove` breaks a copy of your repository once per fault and says
which ones nobody caught. A gate that has never failed is not known to be a gate.

**And one page for you.** `gate.py --page` writes what is built and why: every rule,
the change it came with, the tests that hold it, the agent's decisions you have not
looked at, and what is known to be unchecked.

## What this plugin does not do

- **It does not run in your build.** A plugin is available to your agent, not to
  a build runner. The gate is one Python file with nothing to install,
  [`tools/gate.py`](tools/gate.py): `setup` copies it into your repository and
  your CI runs that copy. The thresholds and the tests stay yours, and so does a
  gate you already have, where it catches the same faults.
- **It does not generate code from specs.** That is the arrow this exists to
  reverse.
- **It does not fix things it finds.** `todo` files. `refine-spec` specs.
  Neither touches `src/`, ever. Feedback fixed on the spot is the fastest way to
  lose the record of why something changed.

## Conventions it does assume

Gherkin with stable rule ids and a `@planned` tag for what is specced but not
built, a prose layer above it (`specs/personas/`, `specs/workflows/`,
`specs/journeys/`), numbered change specs in `specs/changes/`, and
`specs/setup/README.md` for everything that is yours rather than the method's.
That is the method, not infrastructure — nothing here cares what language you
write in, what runs your tests, or what your coverage number is.

## Where it came from

Twenty-eight versions of one small app, built entirely by AI, one spec at a time,
with a human using it and reporting what they found:
**[todo-change](https://github.com/sargismarkosyan/todo-change)** — the reference
implementation, and the series of pictures it produced.

## Installing

livespec runs on any harness that can **read a skill file and the files beside
it, run a shell, and talk with you**. The skills and the method are the same
everywhere. What differs is one short page per harness: how to install it, how to
type a skill, how a repository enables it for everybody who clones it, and how it
is updated.

| Harness | In one line |
|---|---|
| [Claude Code](harnesses/claude-code.md) | `/plugin marketplace add sargismarkosyan/livespec`, then `/plugin install livespec@livespec` |
| [Pi](harnesses/pi.md) | `pi install git:github.com/sargismarkosyan/livespec` |
| [GitHub Copilot CLI](harnesses/copilot-cli.md) | `copilot plugin marketplace add sargismarkosyan/livespec`, then `copilot plugin install livespec@livespec` |

**Another harness** needs the whole repository on disk, not only the skill
folders: the skills link to [method/](method/) and run [tools/](tools/), two
directories up from their own file. Clone it, point the harness at `skills/`, and
start with the `setup` skill.

## Working on it

[CONTRIBUTING.md](CONTRIBUTING.md) — what is a component and what is payload,
where a change belongs, and the two things a pull request owes the release.
[CHANGELOG.md](CHANGELOG.md) — written on merge rather than by hand, because
`main` is what every install updates from.

livespec runs its own process: [specs/](specs/README.md) is this repository's
spec layer, [specs/setup/README.md](specs/setup/README.md) its bindings, and
`python3 .github/scripts/verify.py` the one command that means everything
passes — including breaking every gate on purpose to prove they still
fire.

MIT licensed.
