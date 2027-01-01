@feature:setup-the-host @workflow:adopt-the-process
Feature: The skills work under any harness

  @rule:a-skill-names-both-hosts-where-they-differ
  Rule: No skill, method page or template asks for one harness's own command or variable — a skill is named by its name, a shipped tool by its place — and each harness this plugin names has one page saying how it is installed, typed, enabled and updated there, and what of that was tried

    Example: a skill sending somebody to another skill
      Given a skill that hands over to setup
      When it is read under any harness
      Then it names the setup skill, and the command to type is on that harness's page

    Example: the audit's own tool
      Given a skill that runs tools/doctor.py
      When any harness loads it
      Then the path it names is two directories up from the skill file

    Example: a harness nobody here has run a whole change in
      Given the page of that harness
      When somebody decides whether to rely on it
      Then the page says what was tried and what was not
