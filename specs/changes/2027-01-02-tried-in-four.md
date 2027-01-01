# Spec 2027-01-02: tried in four

- **Status:** proposed; the maintainer asked for the trial ("check if behaviour is the way you intended"), and confirms this by merging
- **Issue:** [#301 Tried in four products: the coverage check misses one-line functions, and two smaller faults](https://github.com/sargismarkosyan/livespec/issues/301)
- **Sketch:** not drawn: nothing here has a screen

## Why

For [`agent-accelerated-owner`](../personas/agent-accelerated-owner.md), in [`adopt-the-process`](../workflows/adopt-the-process.feature). They have several products and upgrade them together.

LiveSpec 3.24.0 was tried in copies of four of them. Each upgrade took one brief and one yes, and three things were wrong: new code could get past the coverage check, the audit kept a line open that nobody could close, and two sessions wrote over each other's notes.

**We will know it worked when:** the next upgrade of these products ends with no line open for its instructions file.

## What changes

- `gate.py --promised` reads functions from the lcov report too. A new function no rule-naming test calls fails, named by the line where it starts.
- `CLAUDE.md` holding only `@AGENTS.md` beside an `AGENTS.md` is one text, and the audit reads it clear. `setup` proposes that form where Claude Code and a harness reading `AGENTS.md` are both in use.
- `setup` keeps its notes in a folder from `mktemp -d`.

| Rule id | Feature file | New or changed |
|---|---|---|
| `new-code-keeps-a-rule` | `features/wiring/what-is-promised.feature` | changed: functions too, one Example more |
| `a-second-instructions-file-is-open` | `features/wiring/the-host.feature` | changed: except the one-line import, one Example more |

## Decisions

**The person's:**

- The trial in four products, with Opus 5.6.

**The agent's:**

- Functions are asked of new code and left out of the product's share. Counted in, they would lower a figure that the gate lets only rise, and no upgrade could go green.
- Only that exact form is allowed. Any second sentence in `CLAUDE.md` is a second copy again.
- It reads clear only where the bindings name `AGENTS.md`, since the gates read the file they name.
- No rule for the folder: it is one line in a skill, and no test here can see where a session writes.

## What we are not doing

- **The brief still waits for the slow check.** `setup` says not to, and all four sessions waited, between 12 and 20 minutes in all. One of them found the main branch red that way, which belonged in the brief. It stays as it is until somebody finds the wait too long.

## How it is checked

**Against:** lcov as Node 26 writes it for a used and an unused one-line function, and the four products' own trees.

1. Add `export const unused = (x) => x + 2` to a product whose rules do not call it, and run `gate.py --promised`. It fails and names the line.

A session that did not write this read it, and found six faults in the first version, all fixed: the falling share, functions told apart by name, a crash on odd text, and words left behind.

**Not checked:** lcov from Istanbul. coverage.py calls a one-line function reached when its `def` runs; with `--branch` its report shows the truth, so `setup` asks for branches.

## Removals

Nothing.
