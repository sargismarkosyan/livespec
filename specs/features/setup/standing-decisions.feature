@feature:setup-standing-decisions @workflow:adopt-the-process @uses:refining-a-decision-already-made
Feature: The standing decisions start at setup and grow from there

  @planned @rule:setup-asks-what-is-already-decided
  Rule: Setting the process up asks what is already decided for every later change, offering what the repository's own documents say, and writes down only what the person confirms

    Example: the documents already hold some
      Given a repository whose decision records and context file say how some things are always done
      When the process is being set up in it
      Then those are listed as candidates, each with the file it came from
      And the person is asked which still hold, and what else is decided, where the product is going included
      And the constraints hold the ones confirmed, in their words, and no other

    Example: the code does it one way and nobody wrote why
      Given a pattern the code repeats and no document mentions
      When the candidates are listed
      Then the pattern is not among them

    Example: nothing is decided yet
      Given a person who answers that nothing is
      When the sitting ends
      Then no constraints file is written
      And the bindings say none yet, with the date it was asked

  @planned @rule:the-bindings-name-the-standing-decisions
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

  @planned @rule:a-decision-can-arrive-on-its-own
  Rule: A decision the person gives outside any change is shown back as an entry and lands on their yes, without a change spec

    Example: said in passing
      Given a person who says how something should always be done from now on, and asks for nothing to be built
      When a session takes it down
      Then the entry is shown in full, with why and what would reopen it, before anything is written
      And on a yes it goes in by the light path, with an issue and no change spec

    Example: one like it is already there
      Given a standing decision about the same thing
      When the new one is shown
      Then it is shown as a rewording of that entry, beside how it reads now
      And the constraints do not end up with two entries on one subject
