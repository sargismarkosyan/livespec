@feature:the-product-page @workflow:adopt-the-process
Feature: One page that says what is built, and why

  @rule:the-page-answers-what-and-why
  Rule: The gate writes one page from the specs and the tests — every rule with the change it came with and the tests that hold it — so what a product does, and why, is read without opening code

    Example: a rule that changed later
      Given a rule one change spec introduced and a later one revised
      When the page is written
      Then the rule is there in its own words, with the first change as where it came from and the later one beside it
      And the test that claims it is named

    Example: a planned rule
      Given a rule tagged as planned
      When the page is written
      Then it reads as not built yet

  @rule:what-nobody-looked-at-is-on-the-page
  Rule: The page lists each decision the agent made that the person has not looked at, and everything a change or the boundaries table says is unchecked

    Example: a decision the person has looked at
      Given a change spec with two of the agent's decisions, one ending in "looked at" and a date
      When the page is written
      Then only the other is listed

    Example: what a change could not check
      Given a change spec saying what was not checked, and a boundary that reads mocked
      When the page is written
      Then both are listed as unchecked

  @rule:the-page-carries-no-login @refusal
  Rule: The page links to the repository by its public address, never with a login a pipeline put into the remote

    Example: a pipeline's remote
      Given a remote whose address holds a token
      When the page is written
      Then its links lead to the repository and the token is nowhere on the page
