@feature:wiring-ledger-claims @workflow:adopt-the-process
Feature: What a gate wiring ledger is allowed to claim

  @rule:a-read-back-ages-from-the-last-audit
  Rule: A date the bindings say something outside the tree was read back on is no older than the last audit, which reads it again and moves the date

    Example: a read-back no audit read again
      Given bindings saying branch protection was read back months before the last audit
      When the wiring is audited
      Then the read-back is reported open, with its line and its date

    Example: every read-back moved by the last audit
      Given bindings whose read-back dates are the day of the last audit
      When the wiring is audited
      Then nothing about their age is reported

  @rule:the-key-table-is-held-to-the-template
  Rule: Every row of the template's key table is in the bindings, by its own name or, where graded cases prove the rules, by the graded-case form the template names beside it

    Example: a row the template carries is missing
      Given bindings without a row the template's key table carries
      When the wiring is audited
      Then the row is reported open by name, for the sitting

    Example: a repository set up before the template asked about its pull request bodies
      Given bindings that do not say where the pull request template is or which section the release publishes
      When the wiring is audited
      Then *Pull request template* is reported open, for the sitting to write

    Example: a graded-case repository names its rows for cases
      Given bindings naming how a case names its rule and where cases live instead of the test-shaped rows
      When the wiring is audited
      Then those rows are read as present

  @rule:a-gap-is-a-row-not-a-sentence
  Rule: Wiring named as missing becomes a row on the clock, including wiring that may never gate

    Example: something that must never gate is left described in prose
      Given bindings whose prose says the rule-bound measure is not built yet
      When the wiring is audited
      Then it is reported as a row rather than a sentence
      And the change it has been deferred since is named

    Example: a layer's README names attempts not written yet
      Given a workflows README with a heading saying more attempts are not written yet
      When the wiring is audited
      Then the line is listed for a mind to say whether it is a row on the clock

    Example: the report was configured and nobody watched it arrive
      Given a consuming repository whose pull request report is wired and has posted nothing
      When the wiring is audited
      Then the row for the report reads unobserved
      And it is on the same clock as a gate
