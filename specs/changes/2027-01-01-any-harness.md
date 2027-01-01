# Spec 2027-01-01: any harness

- **Status:** approved, by the maintainer, 2027-01-01 ("I agree with your recommendation")
- **Issue:** [#290 livespec promises two harnesses and no other; GitHub Copilot is missing](https://github.com/sargismarkosyan/livespec/issues/290), a child of [#286 Keep the person in control, and let the work flow: eight changes to livespec](https://github.com/sargismarkosyan/livespec/issues/286). Also answers [#191 Nothing tells the person a livespec upgrade is pending: no hint until somebody happens to run doctor](https://github.com/sargismarkosyan/livespec/issues/191)
- **Sketch:** not drawn: approval given in advance

## Why

For [`agent-accelerated-owner`](../personas/agent-accelerated-owner.md), in [`adopt-the-process`](../workflows/adopt-the-process.feature). They use the harness their work gives them, which is not always Claude Code or Pi.

[`spec.md`](../spec.md) named two harnesses and promised no other. The skills are plain markdown that most harnesses read, but they told people what to type in two of them. And outside Pi, nothing said that an upgrade was waiting until somebody ran the audit.

**We will know it worked when:** a change goes from request to pull request in Copilot CLI with the same skills.

## What changes

- A harness is defined by what it can do: read a skill file and the files beside it, run a shell, talk with the person.
- Skills, method and templates name no harness's command or variable. Each harness has one page in `harnesses/`: install, start a skill, enable, update, and what was tried. The README's install section becomes a table of three links.
- GitHub Copilot CLI has a page. It installs the same plugin from the same marketplace, and reads Claude Code's settings file.
- `doctor.py` knows Copilot CLI. Under a harness with no page it names the skill in words and guesses no command.
- The other four skills run `tools/behind.py` as they start and pass its one line on. Under Pi the footer already says it.

| Rule id | Feature file | New or changed |
|---|---|---|
| `a-skill-names-both-hosts-where-they-differ` | `features/setup/the-host.feature` | changed: from "names both" to "names none" |
| `the-sitting-is-named-as-the-host-types-it` | `features/wiring/the-host.feature` | changed: Copilot CLI, and a harness with no page |
| `every-host-in-use-loads-it` | `features/wiring/the-host.feature` | one Example more |
| `the-hint-is-the-persons-alone` | `features/wiring/what-changed-since-the-stamp.feature` | changed: where the harness has no place of the person's own, a skill says it |

## Decisions

**The person's:**

- Copilot CLI first: "I agree with your recommendation".
- It must work in "whatever harness the user use".

**The agent's:**

- No hook for Claude Code, which #191 asked for. One line in a skill works everywhere and is one thing to keep. It costs the model one line of reading, which #191 wanted to avoid.
- Copilot CLI is recognised by where it installs plugins. No documented variable says it, so a plugin loaded live from a local folder is not recognised, and the reply names the skill in words.
- The pages sit in their own folder and not in `method/`, which names no command.
- Rule ids keep their old words, `both-hosts` included, because ids are permanent.
- Ceilings: `tools/` up 23 lines, `skills/` up 4, the context file up 1, and `harnesses/` is new.

## What we are not doing

- **No page for a harness nobody asked for.** The README says what any other one needs.
- **No page for Copilot in an editor or on GitHub.** They load plugins too, by their documentation; nobody here has tried.

## How it is checked

**Against:** Copilot CLI 1.0.126 itself, in settings folders made for this, and GitHub's documentation read the same day. The plugin installs from the published marketplace, five skills are listed, and `method/` and `tools/` are on disk beside them.

1. In Copilot CLI, type `/setup` in a repository and read what it says it will write.

**Not checked:** any session with a model in Copilot CLI, so no skill has been followed there yet. It would have used the maintainer's quota.

## Removals

- The README's *Under Pi* and *Adding the marketplace* sections, moved to the pages.
- `under_pi()` in `doctor.py`, which could only answer yes or no.
