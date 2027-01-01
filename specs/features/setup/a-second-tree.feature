@feature:setup-a-second-tree @workflow:adopt-the-process
Feature: A second tree as ready as the first

  @rule:clean-removes-only-what-is-safe
  Rule: Cleaning removes every tree with nothing to lose, with its branch and whatever it held on its own, and lists every other tree with why it was kept

    Example: most trees are merged and clean
      Given eighteen trees, seventeen of them clean with every commit on the main branch
      When the trees are cleaned
      Then the seventeen are gone, and their local branches with them
      And the eighteenth is listed with its uncommitted files as the reason it stayed

    Example: a tree the harness made somewhere else
      Given a tree created by an agent harness outside the directory the bindings name
      When the trees are listed
      Then it is listed with the others, from the repository's own record of its trees

    Example: a tree that held its own database and port
      Given a clean, merged tree whose command made it a database on the shared server and gave it a port
      When the trees are cleaned
      Then its database is dropped and whatever it started is stopped
      And the shared server stays up for the other trees

    Example: the tree somebody is working in
      Given a session standing in a clean, merged tree
      When the trees are cleaned from it
      Then that tree is kept, and the list says it is the current one
