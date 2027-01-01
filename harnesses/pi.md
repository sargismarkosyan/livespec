# Pi

**Tried here:** yes, as a package from git and as a local checkout.

## Install

```
pi install git:github.com/sargismarkosyan/livespec
```

[Pi](https://pi.dev) does not load Claude Code plugins. It reads the same
`skills/` folder out of the package.

## Start a skill

`/skill:setup`, `/skill:refine-spec`, `/skill:todo`. Where two packages ship a
skill of the same name, Pi keeps the first and warns at startup.

## Enable it in a repository

Commit this in `.pi/settings.json`, or let `pi install … -l` write it. It counts
once the folder is trusted; a first session that looks ordinary is usually an
untrusted folder.

```json
{ "packages": ["git:github.com/sargismarkosyan/livespec"] }
```

## Update

`pi update`. With no ref, Pi says when a release is out. A team that wants one
version pins a tag, `…@livespec--v<version>`; Pi never checks a pinned ref, so
moving the tag is then by hand.

**A pin bounds the ledger.** No row is raised above the pinned version, and an answer
above it is *held* until the pin moves. In an upgrade, offer once to drop the pin.
Kept, and behind the plugin, the transaction carries a `host:tag@…` item. With a yes:

1. Confirm the tag exists, from outside the repository, by an exact match and not only
   exit 0: `git ls-remote --tags <the plugin's repository>
   refs/tags/livespec--v<version>`.
2. Move the pin in a commit of its own. Never lower it, and never edit a personal Pi
   setting.

Declined or unconfirmed, the rows stay held, the item comes back next sitting, and the
transaction can still close. Wanting a newer release in Pi first is the same edit with no
row touched; after it merges, `pi update <source>` and a restart.

## What is particular to it

- **Instructions file:** the first of `AGENTS.override.md`, `AGENTS.md` and
  `CLAUDE.md` in a directory, and only that one.
- **A session knows it is here** by `PI_CODING_AGENT=true` in the shell.
- **The reader who did not write the change** is a new session.
- **An upgrade that is waiting** is a line in the footer, from the one extension
  livespec ships. The model never sees it. `LIVESPEC_NO_HINT=1` turns it off.
- **A local checkout** loads for one session with `pi -e ~/Projects/livespec`.
