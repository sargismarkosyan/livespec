@feature:what-is-promised @workflow:adopt-the-process
Feature: Code the specs never asked for

  @rule:new-code-keeps-a-rule
  Rule: A line, branch or function a change adds that no test naming a rule reaches fails the gate, by file and line, whatever the unit tests reach

    Example: a new line only a unit test reaches
      Given a change that adds two lines, and a run of the rule-naming tests that reaches neither
      When the gate runs
      Then it fails naming the file and both lines
      And it says to write the rule the code keeps, or to delete the code

    Example: a function on one line that only a unit test calls
      Given a change that adds it, and a line that runs when its file loads
      When the gate runs
      Then it fails naming the line

    Example: old code nobody promised
      Given code that was there before the change and that no rule reaches
      When the gate runs
      Then it does not fail for it, and prints how much of the product the rules reach

    Example: beside a gate the repository wrote itself
      Given a repository that keeps its own gate
      When only this check is asked for
      Then it runs, and the rules and tests are not read a second time

    Example: a changed file the measure leaves out
      Given a changed source file the coverage report does not mention
      When the gate runs
      Then the file is named as not asked about

  @rule:the-promised-share-only-goes-up
  Rule: The share of the product the rules reach has a number in the gate's settings that a change may raise and never lower, and 100 asks it of every line from the first day

    Example: a rule's test is deleted
      Given settings asking for 75 percent
      When a change leaves the rules reaching 50 percent
      Then the gate fails with both numbers

    Example: the number is lowered to get past it
      Given settings on the main branch asking for 75 percent
      When a change asks for 50
      Then the gate fails, naming both

  @rule:a-measure-of-nothing-is-refused
  Rule: A report that was not written by this run, that measures no file of the repository, or that cannot be compared with the branch the change goes into, fails rather than passes

    Example: a pipeline that fetched no history
      Given a checkout in which the main branch cannot be seen
      When the gate runs
      Then it fails, and says how to fetch it
