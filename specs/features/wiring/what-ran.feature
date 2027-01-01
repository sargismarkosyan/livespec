@feature:wiring-what-ran @workflow:adopt-the-process
Feature: What the build refuses about a test that did not run

  @rule:a-test-that-did-not-run-claims-nothing
  Rule: A rule-bound test marked skipped, focused or expected to fail claims no rule, and verification fails naming the marker and the rule it leaves untested

    Example: a skip on a rule-bound test
      Given a consuming repository whose rule-bound test carries the runner's skip marker
      When verification runs
      Then it fails, naming the test, the marker and the rule it claims
      And the rule reads as untested, whatever the runner's summary line says

    Example: an expected failure is the same
      Given a rule-bound test marked as expected to fail
      When verification runs
      Then it fails the same way
      And the marker is named as what makes the claim empty

    Example: a skipped unit test is not the gate's business
      Given a test outside the rule-bound tests that carries a skip marker and claims no rule
      When verification runs
      Then nothing is reported for it

  @rule:fewer-ran-than-exist-is-a-failure
  Rule: When the runner reports fewer rule-bound tests than the tree holds, verification fails with both numbers, whatever the summary line says

    Example: a test the runner never discovers
      Given a rule-bound test in a class or file the runner's discovery does not reach
      When verification runs
      Then it fails, naming how many the tree holds and how many ran
      And a green summary line from the runner does not stand in for the count

    Example: a run that stopped early
      Given a runner that exited before the last file
      When verification runs
      Then it fails with the two numbers

    Example: more ran than the tree holds is not a failure
      Given a runner that reports more tests than the tree's count, because tests are inherited or generated
      When verification runs
      Then the count is not what fails it
