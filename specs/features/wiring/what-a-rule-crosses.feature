@feature:wiring-what-a-rule-crosses @workflow:adopt-the-process
Feature: What the build and the spec step hold a rule to when it crosses a boundary

  @rule:a-crossing-names-a-row
  Rule: A rule that says what boundary it crosses names a row in the bindings' boundaries table, and a crossing that names no row fails verification

    Example: the row is there
      Given a rule tagged as crossing the store
      And the bindings carry a boundary row for the store
      When verification runs
      Then the crossing is read against that row and nothing is reported

    Example: a boundary nobody wrote down
      Given a rule tagged as crossing a service the bindings have no row for
      When verification runs
      Then it fails, naming the rule and the boundary
      And the fix it names is a row in the boundaries table, or a tag that names one that exists

    Example: a rule that crosses nothing owes nothing
      Given a rule with no crossing tag
      When verification runs
      Then nothing about boundaries is asked of it

  @rule:a-crossing-has-its-boundary-misbehaving
  Rule: A crossing rule carries more than one example — the ordinary case and the boundary misbehaving — and one with a single example is warned about rather than failed

    Example: the crossing has only one example
      Given a rule tagged as crossing the store with a single example, the store behaving
      When verification runs
      Then it warns, naming the rule and the boundary, that a crossing with no example of the boundary misbehaving has specced the demo
      And the build is not failed for it

    Example: the store refusing is written down beside the ordinary case
      Given the same rule with a second example, the store refusing
      When verification runs
      Then no warning is reported for it
