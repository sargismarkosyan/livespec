@feature:the-shipped-gate @workflow:adopt-the-process
Feature: One gate, copied in and proven where it runs

  @rule:one-gate-for-every-repository
  Rule: The gate is one file a repository copies in, which needs nothing installed — where its tests are, how a test names its rule, and the commands that run the tests and measure coverage are settings beside the bindings, and nothing else is written for that repository

    Example: a repository in TypeScript
      Given a repository whose tests call rule("…") in src/
      When the gate is copied in with one line of settings naming where the tests are
      Then a live rule no test claims is refused there, as it is here

    Example: fewer tests ran than the repository holds
      Given settings naming the test command and the count it prints
      When the runner runs two of three tests and exits green
      Then the gate fails with both numbers

  @rule:a-gate-is-held-to-the-same-faults
  Rule: Asked to prove itself, the gate breaks a sample in a copy of the repository once per fault and names each fault nobody caught — and holds any other command to the same faults, so a repository's own gate may stay where it catches them

    Example: a repository that keeps its own gate
      Given a repository with a traceability gate it wrote before
      When that gate's command is given to the proof
      Then each fault it lets through is named, and none is added to it in silence

    Example: a gate that is red before anything is broken
      Given a command that already fails
      When it is given to the proof
      Then the proof says it cannot judge that gate, and lists the faults to hold its own proof to

  @rule:a-setting-that-reads-nothing-is-refused
  Rule: A setting the gate cannot act on is refused by name — a pattern that misses its own example, or a key that does not exist — because a gate that reads nothing passes

    Example: a pattern for another way of writing it
      Given a claim pattern and an example the pattern does not match
      When the gate runs
      Then it stops, and names the setting

  @rule:a-copied-gate-is-the-shipped-one
  Rule: The audit reads the copied gate against the one the plugin ships, and reports a copy that differs, whether older or edited

    Example: somebody edited the copy
      Given a copied gate with a line added to it
      When the repository is audited
      Then it is a finding that says to replace the file and put the difference in its settings
