# The spec layer

This repository runs the process it ships. The layers below are the same ones
livespec asks of any repository. A rule here is something a script can hold —
what the tools and the gates do — and each is claimed by a test in
[`tests/`](../tests). What the skills ask of a mind is prose, and has no rule:
see [`2027-01-01`](changes/2027-01-01-take-the-evals-out.md).

| Layer | What it holds | Who fills it |
|---|---|---|
| [spec.md](spec.md) | What livespec is, the vocabulary, what a version leaves behind, and the promises that belong to no single workflow | this file's author, by hand |
| [personas/](personas/README.md) | Who the plugin is for | [`refine`](../skills/refine/SKILL.md) |
| [journeys/](journeys/README.md) | The arc of adopting it, and the seams | [`refine`](../skills/refine/SKILL.md) |
| [workflows/](workflows/README.md) | The bounded attempts somebody makes with it | [`refine`](../skills/refine/SKILL.md) |
| [features/](features/) | Gherkin — the enforced contract. The live rules, each claimed by a test | [`refine-spec`](../skills/refine-spec/SKILL.md) |
| [changes/](changes/) | One dated change spec per version — numbered up to `0116` | [`refine-spec`](../skills/refine-spec/SKILL.md) |
| [setup/README.md](setup/README.md) | The bindings — every command, threshold and path that is this repository's rather than the method's | already written |

**`features/` arrived in [`0008`](changes/0008-the-gate-gets-something-to-hold.md),
and not before.** A directory is created when something goes in it — a tree of
empty folders reads as a process that was installed and never run, and the gate
cannot tell an empty layer from a broken one. What it held then was six rules
whose ids were reserved two versions earlier by changes that could not spend
them, and nothing else: the layer started at the next change rather than at the
history, and has grown one change at a time since. The count is not restated
here — a number typed into prose is the drift [`0022`](changes/0022-nobody-types-the-record.md)
was about, and this one had already gone six versions stale.

## Where the method stops and this repository starts

Everything portable lives in [`method/`](../method/README.md) and
[`skills/`](../skills/) — this repository *is* the plugin, so those are one
directory away rather than one install away. Everything that names a command, a
threshold, a filename or a language lives in [setup/README.md](setup/README.md).

The test: could this sentence survive a repository with pytest and a Makefile? If
yes it belongs in `method/`; if no it belongs in `setup/`. Getting it wrong is
the mistake that makes two copies of a method disagree, which is the thing this
plugin exists to stop.

## The spec layer starts today

Nothing here describes behaviour that existed before the layer did. The skills
and the method documents written before it were not retroactively specced —
[`setup`](../skills/setup/SKILL.md) section 7 says why. Numbering starts at
[`0001`](changes/0001-the-gate-wiring-ledger.md), and every spec in
[changes/](changes/) describes a change still to come rather than one already
made.
