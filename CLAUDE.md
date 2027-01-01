# livespec

A Claude Code plugin, and a Pi package: five skills and the method they run, installed
into other people's repositories so a specification there cannot quietly stop being true.
**This repository is not an application** — it ships prose that an agent reads,
and every skill in it is context that every session of every user pays for.
A version's deliverable is its pull request description; there is nothing to run
and no picture to record.

**The AI writes everything** — skills, method, gates, tests, issues, specs.
The human uses the plugin in other repositories, reports what they found, and
approves specs. Read that split into everything below.

**This repository is its own plugin.** The method in [`method/`](method/README.md)
and the skills in [`skills/`](skills/) are not reference material to consult when
stuck — they are the rules this repository is held to, so they are worth reading
rather than working around. They do not need restating here.

**The line:** could this sentence survive a repository with pytest and a Makefile?
If yes it belongs in `method/`. If it names a command, a threshold, a filename or
a language, it belongs in [`specs/setup/README.md`](specs/setup/README.md).
Getting this wrong is how two copies of a method start disagreeing.

## Where to look

| | |
|---|---|
| [specs/setup/README.md](specs/setup/README.md) | **The bindings.** Every command, threshold and path. Read before assuming any of them |
| [specs/spec.md](specs/spec.md) | What livespec is, the vocabulary, and the promises that belong to no workflow |
| [specs/README.md](specs/README.md) | How the spec layers fit, and which are deliberately empty |
| [specs/personas/](specs/personas/README.md) | Who it is for. One, and the reason the gates fail rather than warn: they do not read the docs |
| [specs/workflows/](specs/workflows/README.md) | The bounded attempts. One, live since 0008; three more are real and uninterviewed |
| [specs/features/](specs/features/) | The enforced contract. The live rules, each claimed by a test |
| [specs/journeys/](specs/journeys/README.md) | The arc of adopting it, and the seams no attempt can hold. Where the value it has not reached is written down |
| [CONTRIBUTING.md](CONTRIBUTING.md) | What is component and what is payload, where a change goes, the release step |
| [method/gates.md](method/gates.md) | What the gates have to mean |

## The loop

1. The human uses the plugin somewhere else and reports what they found.
2. `todo` files researched GitHub issues. It does not fix.
3. `refine-spec` writes the Gherkin rules and a dated change spec.
4. The human approves from a ten-line brief, the spec and its sketch a link away,
   or asks for changes. A clear bug — a live rule already says what is right —
   skips 3 and 4: issue, failing test, fix.
5. Implement the smallest change: drop `@planned`, claim the rule with a
   test, delete what it made dead, get `verify.py` green, commit.
   Then a fresh session or subagent reads the spec and the change for what is wrong.
6. Open the pull request, its body written to
   [`specs/setup/pull-requests.md`](specs/setup/pull-requests.md): the label,
   `## Changelog`, Gherkin, `## Ids` and run it owes are there. Read back what it
   will close, with the bindings' command. **Do not touch `version`, `CHANGELOG.md`
   or a `since` in `requirements.md`** — a new id row reads `next`; the release writes the rest.
7. Hand back only once both required checks pass — `gh pr checks <n> --watch --required`;
   red is fixed on the branch, caused here or not. `main` is protected. Several in flight
   merge one at a time: `gh pr update-branch <n>`, then `gh pr merge <n> --auto --merge`.
   Merging releases: `release.yml` writes the bump, the entry, the tag and the Release.
8. Close the issue with what was asked, what shipped, and why they differ. A child
   also comments on its parent: what changed in the plan, and the next leaf. Then stop.

## The rules easiest to lose here

The full set is in [method/process.md](method/process.md). These are the ones a
session here is most likely to miss:

- **The `description` is the expensive field.** It loads in every session, so
  one is widened only for a trigger somebody missed.
- **Spec before code.** No change merges without an approved change spec; a fix
  found on the way is filed, not made. Its `Sketch:` line says drawn and where,
  or not and why — 0090 and 0091 merged without one.
- **Skills never implement.** `todo` files, `refine-*` specs, `record-clip`
  records. None of them touch application code.
- **The gates take no dependencies.** Python 3 standard library; CI installs nothing.
- **Merging is releasing.** `main` is production: the marketplace takes no ref,
  so `/plugin update` reads `version` off this branch. The pipeline moves it,
  and what a pull request owes is the label, the `## Changelog` section, and the
  Gherkin block when a `.feature` moved. CI fails a pull request that ships or
  re-promises without them.
- **Rule, workflow and persona ids are permanent.** Renaming one orphans every
  test pointing at it, in every consuming repository at once.
- **A payload file nothing links fails CI.** It would ship to every user unread.
- **A green `verify.py` does not mean a model follows the skills.** Nothing here
  proves that. A release that changes a skill is tried first, by hand, in each
  harness: [CONTRIBUTING.md](CONTRIBUTING.md#before-a-release-that-changes-a-skill).
- **Every commit green.** Run `verify.py` before committing.
  `git config core.hooksPath .githooks` makes `.githooks/pre-push` run it before
  a push — off until you type that, bypassable with `--no-verify`, and
  deliberately not in the ledger.

## Commands

```sh
python3 .github/scripts/verify.py                 # everything that can pass here
python3 .github/scripts/trees.py new <name>       # a tree for the next change; list, clean
.github/scripts/validate-manifest.sh .    # marketplace manifest; see specs/setup/
.github/scripts/validate-manifest.sh ./.claude-plugin/plugin.json  # the same
claude plugin validate ./skills --strict
```

## Layout

```
skills/<name>/SKILL.md   the only thing a harness loads. Five of them
method/                  the portable rules. Names no command or threshold
harnesses/               a page per harness: install, type a skill, enable, update
templates/               copied into a consuming repository's specs/
tools/                   invoked from a skill body, two directories up. gate.py is the
                         gate repositories copy in, and this one's own. doctor.py is the
                         audit's script; the only code this repository ships
tests/                   the tests for that code — standard library, each naming its rule
specs/                   this repository's own spec layer
.github/scripts/         the gates. verify.py is the one command; release.py
                         is the pipeline's, and runs on main rather than here
.claude-plugin/          plugin.json is the authority on version; marketplace.json must not restate it
```

## Where it lives

[github.com/sargismarkosyan/livespec](https://github.com/sargismarkosyan/livespec).
Issues are GitHub Issues via `gh`; there is no issue directory, because two
trackers in parallel is one tracker nobody reads.
