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

## What is particular to it

- **Instructions file:** the first of `AGENTS.override.md`, `AGENTS.md` and
  `CLAUDE.md` in a directory, and only that one.
- **A session knows it is here** by `PI_CODING_AGENT=true` in the shell.
- **The reader who did not write the change** is a new session.
- **An upgrade that is waiting** is a line in the footer, from the one extension
  livespec ships. The model never sees it. `LIVESPEC_NO_HINT=1` turns it off.
- **A local checkout** loads for one session with `pi -e ~/Projects/livespec`.
