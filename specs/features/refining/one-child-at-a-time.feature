@feature:refining-one-child-at-a-time @workflow:adopt-the-process
Feature: A request bigger than one change is built one child at a time, under a parent that stays current

  @rule:a-big-request-becomes-a-parent-with-children @planned @crosses:consuming-repository
  Rule: A request that is more than one change is kept as a parent issue and broken into child issues, each one change; the breakdown is played back before anything is filed, and only the first leaf is specced

    Example: the request is three changes
      Given a request that splits into three changes, each with its own end value
      When it is refined
      Then the breakdown is played back as a list of children, in order, before any issue is filed
      And once it is confirmed, the parent and its children are filed in the repository's tracker, each child linked to the parent the way the tracker links them
      And only the first leaf gets a change spec, and the hand-back names the leaf after it

    Example: the tracker has no way to link a child to a parent
      Given bindings whose parent-and-child row reads none
      When the confirmed breakdown is filed
      Then each child names its parent in its first line, and the parent lists its children in order
      And the hand-back says the tracker could not link them

    Example: the request is one change
      Given a request that is one change however it is cut
      When it is refined
      Then no parent is filed, and it is specced as it always was

    Example: the parent is never built on its own
      Given a parent issue with open children
      When a session is asked to pick up the parent
      Then it picks up the first open leaf under it instead, and says so

  @rule:an-uncertain-approach-is-validated-before-it-is-planned @planned
  Rule: Where nobody yet knows whether or how the approach works, the first child is a validation issue — the question, the paths to try and what would settle it — which opens no pull request and ends with its finding written on itself and on the parent; the children after it are cut from the finding, not before

    Example: nobody knows whether it can be done
      Given a request whose approach the person is unsure is even possible
      When it is refined
      Then the first child is a validation issue naming the question, two or more paths to try and what would settle it
      And breaking down the rest is a later child, cut once the finding is in

    Example: the validation is finished
      Given a validation issue whose paths have been explored
      When its question is settled
      Then its finding — which path held, which did not, and why — is written on it and on the parent
      And no pull request was opened for it, and nothing from its exploration is merged

    Example: the finding moves the plan
      Given the finding of a validation issue says the planned approach does not hold
      When the parent's children are next refined
      Then they are re-cut from the finding, and the children it made dead are closed saying so

  @rule:every-child-carries-its-thread @planned @crosses:consuming-repository
  Rule: A child issue can be picked up cold — it names its parent, the children it waits on and the ones waiting on it, and the part of the parent's job it answers, so nobody needs the parent's history to start it

    Example: a fresh session takes the third child
      Given the third child of a parent, picked up by a session that has seen nothing of the first two
      When it reads the child
      Then the child names the parent, the children it waits on and the ones it unblocks, and what of the parent's job it answers
      And what the first two shipped or found is read from the parent, not asked for again

  @rule:the-parent-moves-as-each-child-ends @planned @crosses:consuming-repository
  Rule: When a child ends — merged, settled or dropped — the parent gets a comment saying what shipped or was found, how it differed from the plan, the plan as it now stands, and the next leaf; then the session stops, and the next child starts from its own spec

    Example: a child merges
      Given the second of four children has merged
      When it is closed
      Then the parent's comment says what shipped, how it differed from the child as filed, and which child is next
      And the session hands back naming the next leaf, without refining it

    Example: the plan changed on the way
      Given a child's work showed one planned child is not needed and a new validation issue is
      When the child ends
      Then the parent's comment names the child dropped and the one added, with why
      And the dropped child is closed saying so, and the new one is filed under the parent

    Example: the last child ends
      Given every child of a parent has ended
      When the parent is read
      Then it is closed the way any issue is, saying what was asked, what shipped across its children and why they differ
