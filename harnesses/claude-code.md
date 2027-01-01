# Claude Code

**Tried here:** the harness livespec is built in.

## Install

```
/plugin marketplace add sargismarkosyan/livespec
/plugin install livespec@livespec
```

The first registers this repository as a marketplace, the second installs the
plugin from it.

## Start a skill

`/livespec:setup`, `/livespec:refine-spec`, `/livespec:todo`. A bare
`refine-spec` with no prefix is a local copy in `.claude/skills/` shadowing the
plugin.

## Enable it in a repository

Commit this in `.claude/settings.json`, and anybody who clones the repository has
the process on their first session, once they trust the folder:

```json
{
  "extraKnownMarketplaces": {
    "livespec": {
      "source": { "source": "github", "repo": "sargismarkosyan/livespec" }
    }
  },
  "enabledPlugins": { "livespec@livespec": true }
}
```

## Update

`/plugin marketplace update livespec`, then a new session: a skill's body is
loaded once, when a session starts.

## What is particular to it

- **Instructions file:** `CLAUDE.md` at the root.
- **A session knows it is here** by `CLAUDECODE=1` in the shell.
- **The reader who did not write the change** is a subagent.
- **A page the person can open** for the sketch: an artifact, where the session
  has the tool.
- **A local checkout** is registered per machine, by hand:
  `/plugin marketplace add ~/Projects/livespec`. The name is machine-wide, so
  every repository on the machine then runs that checkout, until
  `/plugin marketplace add sargismarkosyan/livespec` puts it back. Never commit
  that command's settings: it would move the name for everybody who clones.
