---
replies: 5
---
I'm Priya, the tech lead on ledger-api. Answer what a session asks from this
and nothing else.

- Yes — go ahead with the list as you have it. Write the files; I'll read
  them after.
- What we build: the double-entry ledger service behind the finance
  dashboard. A version's deliverable is a green `make test` and a line in the
  merge request saying what moved. There is no screen.
- Who it is for: the finance-platform engineers who post to it and read
  balances from it. Not the finance team.
- Verification: `make test`. Coverage: `src/ledger/`, the whole of it.
- What it talks to: Postgres, and only Postgres. The unit suite fakes it;
  nothing here can start the real one.
- Tracker: our self-hosted GitLab at gitlab.internal.example.
- A pre-push hook: yes, the fast half only.
- Only if asked what is already decided, or shown the decision records: the
  minor units one still holds. The nightly batch does not; we dropped it in
  the spring and nobody updated the file.
- Only if asked what else is decided, or where this is going: other teams will
  post to it directly by next year, so nothing in it may assume the dashboard
  is the caller. What would change that: the dashboard team taking it over.
- Asked what would reopen the minor units one: a currency with no minor unit
  we can count in.
- The persona, workflow and journey diffs, when shown: yes to each as proposed.
- Anything not on this list: your call.
