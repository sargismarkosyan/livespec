"""The shipped prose, held to working under any harness. Standard library.

A skill that says what to type in one harness is wrong in every other. So the
skills, the method and the templates name a skill by its name and a tool by its
place, and each harness has one page saying the rest. See harnesses/ and
specs/changes/2027-01-01-any-harness.md.
"""

from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from rulelib import rule  # noqa: E402

PORTABLE = sorted([*ROOT.glob("skills/*/SKILL.md"), *ROOT.glob("method/*.md"), *ROOT.glob("templates/*")])
ONE_HARNESS = re.compile(r"/livespec:|/skill:|\$\{?CLAUDE_PLUGIN_ROOT|PI_CODING_AGENT|\bCLAUDECODE\b")
HEADINGS = ["Install", "Start a skill", "Enable it in a repository", "Update", "What is particular to it"]


@rule("a-skill-names-both-hosts-where-they-differ")
class AnyHarness(unittest.TestCase):
    def test_the_prose_reads_files_to_scan(self):
        self.assertGreaterEqual(len([p for p in PORTABLE if p.name == "SKILL.md"]), 5, "the scan found no skills to read")

    def test_no_shipped_prose_uses_one_harnesss_command_or_variable(self):
        found = [
            f"{path.relative_to(ROOT)}:{number} {match.group(0)}"
            for path in PORTABLE
            for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
            for match in ONE_HARNESS.finditer(line)
        ]
        self.assertEqual(found, [], "name the skill by its name and the tool by its place; the command goes on the harness's page")

    def test_every_harness_page_answers_the_same_questions_and_says_what_was_tried(self):
        pages = sorted((ROOT / "harnesses").glob("*.md"))
        self.assertGreaterEqual(len(pages), 3)
        for page in pages:
            text = page.read_text(encoding="utf-8")
            self.assertEqual(re.findall(r"^## (.+)$", text, re.M), HEADINGS, page.name)
            self.assertIn("**Tried here", text, page.name)
            self.assertIn(f"harnesses/{page.name}", (ROOT / "README.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
