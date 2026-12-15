@feature:showing-how-it-is-drawn @workflow:adopt-the-process
Feature: How a sketch shows what changes

  @rule:a-sketch-draws-one-instance-twice
  Rule: A sketch shows the change on one real thing the spec names, drawn as it is now and as it would be in two frames of the same layout, with each count as a sentence under its frame, and draws the evidence in the form it has before reaching for a tile or a bare table

    Example: a change to how something is done
      Given a change spec that replaces the three steps a request goes through with one
      When the sketch is drawn
      Then one request the spec names is shown going through both, now and after, in frames laid out alike
      And the only thing that differs between the two frames is what the change changes

    Example: a count that moved
      Given a change spec in which the files kept in step by hand go from three to one
      When the sketch is drawn
      Then the count is a sentence under each frame, in the reader's own units
      And it is not a number standing alone in a tile

    Example: which thing covers which
      Given a change spec about which checks hold which steps
      When the sketch is drawn
      Then it is a grid of checks against steps, with a legend saying what each mark means

    Example: files or steps added and removed
      Given a change spec that adds one file and retires two
      When the sketch is drawn
      Then the tree is drawn before and after, with what is added marked and what is removed struck through, one note per line

    Example: a line to start from
      Given a sketch about to be drawn
      When it is given a headline
      Then it is one sentence taken from the spec's account of what changes
      And none of the end value, the job or the reasons is restated above the evidence

  @rule:a-sketch-is-drawn-the-way-its-reader-reads-pages @planned
  Rule: A sketch is made the way the person deciding already reads pages — with a page-making skill the session has, or by page rules their own instructions set — carrying the same evidence, and from the plugin's template only where the session has neither

    Example: the session has a skill for making pages
      Given a session that can use a skill whose job is making decks and pages
      When the sketch is drawn
      Then it is made with that skill, as a deck or a page
      And it carries one instance drawn twice, what moves and what stays with the reason against each, the counts as sentences and a link to the change spec

    Example: the person's instructions set their own rules for a page
      Given instructions saying that anything to decide on is a deck, with a palette and the type it uses
      When the sketch is drawn
      Then it follows those rules as any other deck that person reads would
      And the plugin's template has not been preferred to them

    Example: a house rule meets one of the sketch's own
      Given page rules asking that every number gets a picture
      When a count that moved is drawn
      Then the picture is there beside it
      And the count is still a sentence in the reader's own units

    Example: the session has neither
      Given a session with no skill for making pages and no page rules in its instructions
      When the sketch is drawn
      Then it starts from the plugin's template

  @rule:a-sketch-ends-with-what-is-asked @planned
  Rule: A sketch ends with what the person looking at it is asked to decide, each ask with what follows from the answer, and nothing after it

    Example: the spec is ready for approval
      Given a sketch drawn for a change spec about to be decided on
      When the person reaches its end
      Then the last thing on it is the ask to approve that spec, linked
      And what happens once it is approved

    Example: a second decision rides with it
      Given a change spec whose approval waits on an open question the spec names
      When the sketch is drawn
      Then the question is asked there too, beside the approval
      And neither is asked as a choice between options written into the page
