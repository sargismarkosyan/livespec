@feature:wiring-a-second-tree @workflow:adopt-the-process
Feature: What an audit reads back about a second tree

  @rule:the-trees-row-is-there
  Rule: The audit tool reports as open bindings with no row saying where trees live and what makes them, and hands the command of a row that is there to the reading

    Example: bindings written before the row existed
      Given bindings with no row for trees
      When the audit tool reads them
      Then the key table line reads open, naming the trees row, with the setup sitting as what closes it

    Example: the row is there
      Given bindings whose trees row names a directory and a command
      When the audit tool reads them
      Then the key table line reads clear
      And the fresh-tree line after it is printed unanswered, carrying that command
