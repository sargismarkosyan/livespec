# The bounded attempts

| Workflow | Trigger | Ends when |
|---|---|---|
| [`adopt-the-process`](adopt-the-process.feature) | the repository has outgrown what anybody can re-explain to a fresh session | the next change's pull request carries what the version leaves behind, and the pipeline refuses it until the specs move with it |

**One, and it is live.** It names its arc,
[`trusting-the-spec-again`](../journeys/trusting-the-spec-again.md), and
[`tests/test_adopting.py`](../../tests/test_adopting.py) walks it: a repository
with no process, the files a sitting writes, and the audit reading them.

**What the walk does not reach** is the sitting itself — a person and a model
talking — and the pipeline's answer to the first pull request. Both are watched
by the adopter and by nobody here. That is written down rather than left for
somebody to discover from a green run.

One file per workflow, `.feature`, `@workflow:<id> @persona:<id> @journey:<id>`
on the first line, no `Rule:` anywhere in it, and the shape is in
[the template](../../templates/workflow.feature). Since
[`0084`](../changes/0084-a-workflow-names-its-phase.md) the first line may also
name the phases of its journey the attempt is made in, `@phase:<heading>`, and
the gate's map lists each phase with what is made in it.

## Reading this as a map

This paragraph is evaluative and the [journeys](../journeys/README.md) are
descriptive; they are not the same document and must not collapse into one.

**Every other attempt is downstream of this one, which is the argument for
keeping it short rather than thorough.** Adoption is the only workflow here that
somebody performs once per repository — everything else they do, they do
repeatedly and forever afterwards. So a step added here is paid once and a step
added anywhere else is paid daily, and the trade almost always runs the wrong
way: **a change that lengthens adoption has to name which later attempt it
shortens in exchange, or it is buying nothing.**

The corollary is the one worth guarding. The attempt ends at the *first change
after* the install, not at the install — so making setup itself feel finished
sooner, while leaving the layers empty behind it, does not shorten this workflow.
It moves the cost somewhere nothing measures.

## Three more attempts, not written yet

Filing what they found; getting a request specced and approved; taking a version
through review. All three are real and all three have happened many times over
in `todo-change` — but none of them has had its own occasion interviewed, and a
workflow cut from a guess has to be cut twice. Each gets its own change.

## What walks a workflow here

A test tagged `@workflow("<id>")`, in `tests/`. The traceability gate fails a
workflow that no test walks; [setup/README.md](../setup/README.md) has the tag
contract.

## The distinction this layer keeps getting wrong

An attempt somebody makes **with the plugin installed**, in their own
repository — filing what they found, getting a request specced, taking a version
through review. Not an attempt made **on** this repository: releasing a version,
editing a skill. Those are contribution steps
and they live in [CONTRIBUTING.md](../../CONTRIBUTING.md), because the person
doing them is the author rather than the persona.

When a workflow could be read either way, it is the wrong workflow.
