@feature:wiring-a-second-tree @workflow:adopt-the-process
Feature: What an audit reads back about a second tree

  @rule:the-trees-row-is-there
  Rule: The audit tool reports as open bindings with no row saying where trees live and what makes them, or a context file whose commands do not carry that command, and hands the command to the reading

    Example: bindings written before the row existed
      Given bindings with no row for trees
      When the audit tool reads them
      Then the trees row line reads open, with the setup sitting as what closes it

    Example: the row is there
      Given bindings whose trees row names a directory and a command
      And a context file whose block of commands carries it
      When the audit tool reads them
      Then the trees row line reads clear
      And the fresh-tree line after it is printed unanswered, carrying that command

    Example: the context file never learned the command
      Given bindings whose trees row names a command
      And a context file whose block of commands does not carry it
      When the audit tool reads them
      Then the trees row line reads open, naming the context file as what to correct
