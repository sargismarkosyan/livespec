@feature:showing-the-point-before-the-evidence @workflow:adopt-the-process
Feature: How a pull request body is read by the person deciding on it

  @rule:the-report-counts-what-comes-before-the-evidence
  Rule: The report on a pull request counts the words its body says before its first heading, code block or folded block, prints the count, and gates on nothing there

    Example: a body that opens with its point
      Given a body whose first lines say what changed and why, above its first heading
      When the report is built
      Then it prints how many words come before that heading

    Example: a body that opens straight into its evidence
      Given a body whose first line opens a code block
      When the report is built
      Then it says nothing is said before the evidence

    Example: a long opening fails nothing
      Given a body with six hundred words before its first heading
      When the report is built
      Then the count is printed and nothing fails, and whether those words are the point is left to the reviewer

    Example: a body the report cannot read
      Given a report handed no body, an empty one or one it cannot decode
      When it is built
      Then it says so, or prints no count, and exits zero
