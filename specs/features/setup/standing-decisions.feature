@feature:setup-standing-decisions @workflow:adopt-the-process
Feature: The standing decisions start at setup and grow from there

  @rule:the-bindings-name-the-standing-decisions
  Rule: The bindings say where the standing decisions are kept, or that there are none yet, and a repository set up before the row existed is asked on its next upgrade

    Example: a repository set up earlier
      Given bindings with no row for the standing decisions
      When the wiring is audited
      Then the missing row is reported open
      And bringing the repository up to date asks the same question setup asks

    Example: constraints somebody already wrote
      Given a repository with a constraints file and no row naming it
      When it is brought up to date
      Then the row names that file
      And the entries in it are left as they are
