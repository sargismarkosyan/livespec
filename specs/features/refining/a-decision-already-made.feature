@feature:refining-a-decision-already-made @workflow:adopt-the-process
Feature: A decision the person already made guides the spec, and is not asked for again

  @planned @rule:a-standing-decision-answers-the-question
  Rule: Where a standing decision settles a choice, the spec takes it and the person is told which one, not asked

    Example: the decision covers it
      Given a repository whose constraints say every action can be called without the screen it is shown on
      And a request for a button whose spec turns on where its action lives
      When the request is refined into a spec
      Then the spec puts the action where the decision says
      And the reply names the decision, quotes the line that settled it and says what was chosen because of it
      And where the action lives is not among the questions asked

    Example: a decision about something near it
      Given a standing decision about how long a key press may take
      And a request that turns on what happens to a note when its outing is deleted
      When the request is refined into a spec
      Then the person is asked, with a recommendation
      And the decision is not cited as the answer

    Example: two decisions point different ways
      Given two standing decisions that settle the same choice differently
      When the request is refined into a spec
      Then the person is asked which one holds, with both quoted

    Example: everything was covered
      Given a request whose every open choice a standing decision settles
      When the spec is handed back
      Then no question was asked on the way to it
      And its approval is still asked for

  @planned @rule:a-standing-decision-is-bent-only-on-purpose
  Rule: A request that cannot be met without going against a standing decision stops for the person before the spec is written

    Example: the easy way goes against it
      Given a standing decision that nothing a person waits on blocks the screen
      And a request whose simplest version reads a large file while the screen waits
      When the request is refined into a spec
      Then a version that keeps the decision is specced, where one serves the request
      And the simpler version is named under What we are not doing, with the decision as the reason

    Example: no version keeps it
      Given a request that contradicts a standing decision however it is built
      When the request is refined into a spec
      Then the reply quotes the decision, says what bending it would cost, and stops
      And no spec is written until the person keeps it, changes it or drops it

  @planned @rule:an-answer-that-outlives-the-change-is-kept
  Rule: An answer the person gives that would settle the same choice in a later change is written down as a standing decision, in the spec that asked

    Example: the answer is about more than this change
      Given a question no standing decision covered
      And an answer that says how it should always be done
      When the spec is written
      Then the decision is added to the constraints in the person's own terms, with why and what would reopen it
      And the hand-back shows it in full

    Example: the answer is about this change only
      Given an answer that settles this request and says nothing about the next one
      When the spec is written
      Then no standing decision is added

    Example: the session chose it
      Given a choice the session made itself and recorded as an assumption
      When the spec is written
      Then it stays an assumption in the spec
      And it is not written down as a decision the person made
