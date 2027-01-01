@feature:regression-acknowledged @workflow:adopt-the-process @uses:workflow-cost
Feature: A walk past its allowance is answered in the pull request

  @rule:a-regression-past-its-allowance-is-acknowledged
  Rule: When a walk is worse past its allowance, the gate fails until the pull request's Performance section names that walk, and passes once it does, however large the slowdown

    Example: nobody said why
      Given a branch whose checkout walk is past its allowance
      And a pull request body with no Performance section
      When the comparison runs as the gate
      Then it fails, naming the checkout walk and the section that would answer it

    Example: the slowdown is worth it, and the pull request says so
      Given a branch whose checkout walk is past its allowance
      And a Performance section saying "checkout: the new card form loads its fonts, accepted"
      When the comparison runs as the gate
      Then the gate passes

    Example: within the allowance, nothing is owed
      Given a branch whose checkout walk is worse but within its allowance
      And a pull request body with no Performance section
      When the comparison runs as the gate
      Then the gate passes, and the report still leads with the checkout walk

  @rule:the-acknowledgement-is-quoted-beside-the-walk
  Rule: The report quotes the line that answered a walk beside that walk, so the reviewer reads the cost and the reason together

    Example: an answered slowdown
      Given a Performance section saying "checkout: the new card form loads its fonts, accepted"
      When the report is written
      Then the checkout walk's line carries that sentence
