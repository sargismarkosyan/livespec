"""The page the gate writes for a person. Standard library only. See specs/changes/2027-01-01-what-we-have.md."""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / ".github" / "scripts"), str(Path(__file__).resolve().parent)]

import inject  # noqa: E402
from rulelib import rule  # noqa: E402

FIRST = """# Spec 2026-01-02: the first thing

Brings `one`.

## Decisions

**The agent's:**

- A file, not a database. <b>Small</b> enough
  for both.
- No colours. looked at, 2026-01-05

**Not checked:** the thing on a phone.
"""


class ThePage(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="page-"))
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        inject.build(self.root)
        inject.write(self.root, "specs/changes/2026-01-02-first.md", FIRST)
        inject.write(self.root, "specs/changes/2026-02-03-later.md", "# Spec 2026-02-03: the later thing\n\nRevises `one`.\n")

        inject.write(self.root, "specs/changes/TEMPLATE.md", FIRST.replace("the first thing", "a template"))

    def page(self) -> str:
        result = subprocess.run([sys.executable, str(ROOT / "tools" / "gate.py"), str(self.root), "--page", str(self.root / "out.html")], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return (self.root / "out.html").read_text()

    def row(self, page: str, rule_id: str) -> str:
        return next(r for r in page.split("<tr>") if f"<code>{rule_id}</code>" in r)

    @rule("the-page-answers-what-and-why")
    def test_a_rule_has_its_changes_and_its_test(self):
        row = self.row(self.page(), "one")
        self.assertLess(row.index("The first thing"), row.index("changed by"))
        self.assertLess(row.index("changed by"), row.index("The later thing"))
        self.assertIn("tests/test_thing.py", row)

    @rule("the-page-answers-what-and-why")
    def test_a_planned_rule_reads_as_not_built(self):
        inject.edit(self.root, "specs/features/core/core.feature", "@rule:two @refusal", "@rule:two @refusal @planned")
        inject.edit(self.root, "tests/test_thing.py", '@rule("two")', '@rule("one")')
        self.assertIn("not built yet", self.row(self.page(), "two"))

    @rule("the-page-answers-what-and-why")
    def test_a_feature_serving_two_workflows_is_under_both(self):
        flow = (self.root / "specs/workflows").glob("*.feature").__next__()
        ours = re.search(r"@workflow:(\S+)", flow.read_text())[1]
        inject.write(self.root, "specs/workflows/second.feature", flow.read_text().replace(f"@workflow:{ours}", "@workflow:second"))
        inject.edit(self.root, "specs/features/core/core.feature", f"@workflow:{ours}", f"@workflow:{ours} @workflow:second")
        page = self.page()
        self.assertEqual(page.count("<code>one</code>"), 2)
        self.assertEqual(page.count("<details>"), 2)

    @rule("what-nobody-looked-at-is-on-the-page")
    def test_only_what_nobody_looked_at_is_listed(self):
        page = self.page()
        self.assertIn("1 decision not looked at", page)
        self.assertIn("A file, not a database. &lt;b&gt;Small&lt;/b&gt; enough for both.", page)
        self.assertNotIn("No colours", page)
        self.assertNotIn("A template", page)

    @rule("what-nobody-looked-at-is-on-the-page")
    def test_what_is_unchecked_is_listed_with_the_boundaries(self):
        unchecked = self.page().split("id=unchecked")[1]
        self.assertIn("the thing on a phone", unchecked)
        self.assertIn("<b>clock</b>, mocked", unchecked)

    @rule("the-page-carries-no-login")
    def test_a_token_in_the_remote_stays_off_the_page(self):
        inject.git_in(self.root, "init", "-q")
        for remote in ("https://ci-token:s3cret@git.example.test/team/app.git", "ssh://git:s3cret@git.example.test:2222/team/app.git", "git@git.example.test:team/app.git"):
            inject.git_in(self.root, "config", "remote.origin.url", remote)
            page = self.page()
            self.assertIn('href="https://git.example.test/team/app/blob/HEAD/tests/test_thing.py"', page, remote)
            self.assertNotIn("s3cret", page)


if __name__ == "__main__":
    unittest.main()
