@feature:wiring-what-an-audit-reads @workflow:adopt-the-process
Feature: What an audit reads, and which version of the method it reads against

  @rule:a-skill-the-record-names-is-one-that-exists
  Rule: A skill named in a repository's own record is read against the skills this plugin now has, and a record left on a name that has moved is reported

    Example: the record names a skill that has been renamed away
      Given a consuming repository whose own account of the loop names a skill by a name this plugin no longer has
      When the wiring is audited
      Then that name is reported as reaching no skill
      And the name it now has is offered in its place

    Example: the same word is ordinary prose rather than a skill
      Given a record describing what the loop does in the same word a skill is named for
      When the wiring is audited
      Then nothing is reported about that sentence
      And only a name standing for a skill is read as one

    Example: every skill the record names exists
      Given a consuming repository whose record names only skills this plugin has
      When the wiring is audited
      Then nothing about the names is reported
      And no correction is offered that nobody needs

  @rule:the-loop-is-read-from-the-history
  Rule: The audit reads every change merged since the last one for the loop it followed — a change spec committed before the code, its header saying what became of the sketch, or the light path with an issue — and reports what it finds without ever failing a build on it

    Example: a fix merged with no spec and no issue
      Given a change merged since the last audit that adds no change spec and names no issue
      When the wiring is audited
      Then that change is reported as having followed neither the loop nor the light path

    Example: a pipeline fix takes the light path
      Given a change merged since the last audit that adds no change spec and names the issue it fixes
      When the wiring is audited
      Then nothing is reported about it

    Example: a branch commit names its issue at the end of its subject
      Given a change merged since the last audit whose commits end their subjects with the issue, as "fix the pipeline (#12)"
      When the wiring is audited
      Then nothing is reported about it
      But a squashed change whose only number is the one its forge put at the end of its subject is still reported

    Example: the merge names the issue
      Given a change merged since the last audit whose commits name no issue, merged by a commit whose body says "Closes #12"
      When the wiring is audited
      Then nothing is reported about it

    Example: a release commit is not a change
      Given a commit on the main line since the last audit whose only change is the version a manifest carries, as a release bot's "v0.0.14"
      When the wiring is audited
      Then nothing is reported about it
      But a commit that changes anything beside that version is still read for its loop

    Example: the code was committed before its spec
      Given a change merged since the last audit whose first commit touches code and whose spec commit follows it
      When the wiring is audited
      Then the change is reported as implemented before its spec

    Example: a spec that does not say what became of its sketch
      Given a change merged since the last audit whose spec has no Sketch line
      When the wiring is audited
      Then the spec is reported by name

    Example: a squashed change cannot show its order
      Given a change squashed into one commit with its spec and its Sketch line
      When the wiring is audited
      Then nothing is reported about the order it was committed in
