@feature:setup-a-green-pull-request @workflow:adopt-the-process
Feature: A pull request handed back with its pipeline green

  @rule:the-loop-hands-back-a-green-pull-request @planned
  Rule: The context file's loop step that opens the pull request waits for its required checks with the command the bindings name, fixes on that branch whatever is red, and hands the pull request back only once they pass, or named as not green with the check and the reason

    Example: a loop that hands back as soon as the pull request is open
      Given a context file whose loop ends the change when the merge request is opened
      When the file is read against the requirements
      Then that step is reported stale
      And the step as rewritten waits for the required checks with the command the bindings name
      And it hands the merge request back only once they pass

    Example: a check the change broke is fixed before the hand-back
      Given a merge request whose required check fails on a test the change broke
      When the step that opened it hands it back
      Then the failure has been read, fixed on the same branch and pushed
      And the checks have been waited for again and pass

    Example: a red the change did not cause is fixed on the same pull request
      Given a merge request whose required check fails on a test that was already failing on the main branch
      When the step that opened it hands it back
      Then that test has been fixed on the same branch
      And the description says what was fixed that the spec did not cover, and why

    Example: a check that cannot finish in the session is named, not passed
      Given a merge request whose pipeline waits on a manual job
      When the step that opened it hands it back
      Then it is handed back as not green, naming the check and what it waits on
      And nothing calls the change done
