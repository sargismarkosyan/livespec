@feature:wiring-what-changed-since-the-stamp @workflow:adopt-the-process
Feature: What an audit reads for between the ledger's stamp and the plugin installed

  @rule:the-plan-is-read-from-the-list
  Rule: What the plugin installed asks of a ledger is computed from the list of ids, never from the changelog: each gate or wiring id that arrived or was revised after its row's own version, each with no row, each retired id still carrying one, and each check that arrived or was revised after the release it was last answered at

    Example: a gate arrived after the row was reconciled
      Given a ledger whose rows were reconciled at a release before a gate arrived
      When the plan is asked for
      Then the gate is listed to be wired, with the release it arrived in
      And a row already level is not listed

    Example: a meaning moved under the same id
      Given a row reconciled before the release that revised its id
      When the plan is asked for
      Then the row is listed to be proven again, not to be wired

    Example: an id retired while its row stayed
      Given a row for an id the list has since retired, naming the command that ran it here
      When the plan is asked for
      Then the row is listed to be dropped, with that command and what replaced it
      And the item says the command, its fault and the prose describing it go in the same commit

  @rule:the-upgrade-is-a-transaction-on-file
  Rule: An upgrade is a transaction in a file the repository commits — opened from the plan with each item keyed by its id and the release that asked for it, the rows as they stood, and every check's last answer — so a sitting resumes from the file, a second is refused while one is open, and a newer plugin extends it

    Example: the plan opens a transaction
      Given a ledger behind the plugin installed
      When the plan is written
      Then the upgrade ledger holds each item pending, the rows as they stood, and the versions it runs from and to

    Example: a second sitting finds the first still open
      Given an open transaction to the plugin installed
      When the plan is written again
      Then it is refused, naming the transaction to resume

    Example: the plugin moved on during the transaction
      Given an open transaction to an older release than the plugin installed
      When the plan is written
      Then the new release's items are added and the transaction runs to the plugin installed

    Example: a check already answered is not asked again
      Given a check the upgrade ledger records as answered at the release that last changed it
      When the plan is read
      Then the check is not listed

  @rule:finalize-raises-what-was-answered
  Rule: Finalizing reads the record the last report wrote of that very commit, sends back to pending any answered row a row-level line still finds, raises each row left answered and each row no item names and never lowers one, records a check as answered only where its line reads clear or n/a, appends the sitting, and closes the transaction only when nothing is pending

    Example: everything answered
      Given a transaction whose gate was wired with its evidence and whose new check reads clear in the record
      When it is finalized
      Then the gate's row is raised to the release, the check is recorded as answered, and the transaction is closed

    Example: a release that asked nothing of the ledger
      Given a transaction the plan opened with no items, because the releases in its range asked nothing of any row
      When it is finalized
      Then every row is raised to the release, so the stamp reads level with the plugin installed, and the transaction is closed

    Example: the record still finds the row
      Given a gate marked wired whose row a row-level line of the record still reports open
      When it is finalized
      Then the gate goes back to pending, its row keeps its version, and the sitting names it as left pending

    Example: the record is of another commit, or an answer has no evidence
      Given a transaction answered without evidence, or a record written before the last commit
      When it is finalized
      Then it is refused, saying which

  @rule:the-hint-is-the-persons-alone
  Rule: Where an upgrade is waiting in the repository a session opens, the person is told in one line — this session's plugin is older than the ledger, items are pending, or a newer release exists — in a place the model never sees where the harness has one, and otherwise by the skill they started, once — and nothing is said with no bindings, with the hint turned off, or when reading fails

    Example: items are pending
      Given a ledger behind the plugin the session loads
      When the session starts
      Then the line counts the items pending and names the command that brings it up to date

    Example: the session's plugin is older than the ledger
      Given a ledger reconciled at a release newer than the plugin the session loads
      When the session starts
      Then the line says so before anything about pending items

    Example: a newer release, and nothing pending
      Given a level ledger and a cached newer release
      When the session starts
      Then the line names the release

    Example: a harness with no place of the person's own
      Given a ledger behind the plugin, and a harness with no footer a plugin can write to
      When the person starts a skill
      Then the skill passes the line on once, and goes on with the work

    Example: nothing to say
      Given a repository with no bindings, or the hint turned off
      When the session starts
      Then nothing is shown

    Example: an extension that would reach the model
      Given a Pi extension in the plugin that sends a message into the session
      When verification runs
      Then it fails, naming the call
