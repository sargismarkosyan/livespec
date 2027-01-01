@feature:wiring-claims-in-flight @workflow:adopt-the-process
Feature: What an audit reads back about issues marked as taken

  @rule:the-claim-row-is-there
  Rule: The audit tool reports as open bindings with no row naming the claim marker, and hands the marker to the reading

    Example: bindings written before the row existed
      Given bindings with no row for claiming an issue
      When the audit tool reads them
      Then the claim row line reads open, with the setup sitting as what closes it

    Example: the row is there
      Given bindings whose claim row names a label, `in progress` with its space as much as `in-progress`
      When the audit tool reads them
      Then the claim row line reads clear
      And the claims line after it is printed unanswered, carrying that label
