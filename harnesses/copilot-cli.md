# GitHub Copilot CLI

**Tried here**, 2027-01-01, with version 1.0.126: installing from the
marketplace, listing the five skills, and finding `method/` and `tools/` beside
them. **Not tried:** a whole change, from request to pull request.

## Install

```
copilot plugin marketplace add sargismarkosyan/livespec
copilot plugin install livespec@livespec
```

Copilot CLI reads the same marketplace and the same plugin as Claude Code. Do not
add the skill folders one by one: each skill needs the files two directories up.

## Start a skill

`/setup`, `/refine-spec`, `/todo`. Where another plugin has a skill of the same
name, `/livespec/setup`. `copilot skill list` shows what is loaded.

## Enable it in a repository

Copilot CLI reads `extraKnownMarketplaces` and `enabledPlugins` from
`.claude/settings.json`, so a repository that is
[wired for Claude Code](claude-code.md#enable-it-in-a-repository) already is for
Copilot CLI. A repository without Claude Code puts the same JSON in
`.github/copilot/settings.json`.

## Update

`copilot plugin update livespec`, then a new session.

## What is particular to it

- **Instructions file:** it reads `AGENTS.md` and `CLAUDE.md` at the root, both.
  Keep one.
- **A session knows it is here** by where the plugin is: under
  `installed-plugins/` in Copilot's own folder.
- **The reader who did not write the change** is a subagent, which starts without
  the repository's instructions file: hand it the spec and the change by path.

From GitHub's documentation, read on 2027-01-01:
[plugins](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/plugins-finding-installing),
[settings](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-config-dir-reference),
[commands](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference).
