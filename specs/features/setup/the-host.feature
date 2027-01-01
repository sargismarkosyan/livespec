@feature:setup-the-host @workflow:adopt-the-process
Feature: The sitting works under either host, and for the hosts the repository runs

  @rule:a-skill-names-both-hosts-where-they-differ
  Rule: Where a skill or the method tells somebody what to type, or reaches a tool the plugin ships, it works under either host: the command is named as Claude Code takes it and as Pi takes it, and the tool is reached from the skill file's own place rather than from a variable only one host sets

    Example: the command that starts the sitting
      Given a skill telling somebody to type /livespec:setup
      When it is read under Pi
      Then /skill:setup is named beside it

    Example: the audit's own tool
      Given a skill that runs tools/doctor.py
      When Pi loads it, and $CLAUDE_PLUGIN_ROOT is not set
      Then the path it names is two directories up from the skill file, which Pi tells the session
