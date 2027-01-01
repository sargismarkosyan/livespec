"""Code no rule asked for, held in a repository built here. Standard library only.

The report is written by hand in the form every coverage tool can write, so no
coverage tool is needed. See specs/changes/2027-01-01-cover-what-is-promised.md.
"""

from __future__ import annotations

import json
import os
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

OLD = "SF:src/app.py\nDA:1,1\nDA:2,0\nDA:3,1\nDA:4,1\nend_of_record\n"


class Promised(unittest.TestCase):
    """src/app.py has four lines on main; rules reach three of them."""

    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="promised-"))
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        inject.build(self.root)
        inject.write(self.root, "src/app.py", "a\nb\nc\nd\n")
        inject.write(self.root, ".gitignore", "lcov.info\nreport.txt\n__pycache__/\n")
        self.settings(at_least=75)
        inject.git_in(self.root, "init", "-q", "-b", "main")
        self.commit()
        inject.git_in(self.root, "switch", "-qc", "change")

    def commit(self):
        inject.git_in(self.root, "add", "-A")
        inject.git_in(self.root, "commit", "-qm", "a change")

    def settings(self, command: str = "cp report.txt lcov.info", **more) -> None:
        path = self.root / "specs" / "setup" / "gate.json"
        given = json.loads(path.read_text()) if path.exists() else {}
        inject.write(self.root, "specs/setup/gate.json", json.dumps({**given, "promised": {"command": command, "report": "lcov.info", **more}}))

    def gate(self, report: str, *args: str) -> tuple[int, str]:
        (self.root / "report.txt").write_text(report)
        env = {k: v for k, v in os.environ.items() if k not in ("GITHUB_BASE_REF", "CI_MERGE_REQUEST_TARGET_BRANCH_NAME")}
        result = subprocess.run([sys.executable, str(ROOT / "tools" / "gate.py"), str(self.root), *args], capture_output=True, text=True, env=env)
        return result.returncode, result.stdout + result.stderr

    @rule("new-code-keeps-a-rule")
    def test_old_code_nobody_promised_passes_and_is_counted(self):
        code, out = self.gate(OLD)
        self.assertEqual(code, 0, out)
        self.assertIn("rules reach 75% of the product", out)

    @rule("new-code-keeps-a-rule")
    def test_a_new_line_no_rule_reaches_fails_by_its_number(self):
        inject.write(self.root, "src/app.py", "a\nb\nc\nd\ne\nf\n")
        report = OLD.replace("end", "DA:5,0\nDA:6,0\nend")
        for committed in (False, True):
            if committed:
                self.commit()
            code, out = self.gate(report)
            self.assertEqual(code, 1, out)
            self.assertIn("src/app.py: new code on line 5-6 that no test naming a rule reaches", out)
        self.assertNotIn("line 2", out)

    @rule("new-code-keeps-a-rule")
    def test_a_new_file_git_does_not_know_yet_is_new_code(self):
        inject.write(self.root, "src/more.py", "a\n")
        code, out = self.gate(OLD + "SF:src/more.py\nDA:1,0\nend_of_record\n")
        self.assertEqual(code, 1, out)
        self.assertIn("src/more.py: new code on line 1", out)

    @rule("new-code-keeps-a-rule")
    def test_a_branch_nobody_promised_on_a_new_line_fails(self):
        inject.write(self.root, "src/app.py", "a\nb\nc\nd\ne\n")
        code, out = self.gate(OLD.replace("end", "DA:5,4\nBRDA:5,0,0,4\nBRDA:5,0,1,-\nend"))
        self.assertEqual(code, 1, out)
        self.assertIn("new code in a branch or function on line 5", out)

    @rule("new-code-keeps-a-rule")
    def test_a_function_on_one_line_that_nothing_calls_fails(self):
        inject.write(self.root, "src/app.py", "a\nb\nc\nd\ne\n")
        called = OLD.replace("end", "FN:5,f\nFNDA:1,f\nDA:5,1\nend")
        self.assertEqual(self.gate(called)[0], 0)
        not_called = called.replace("FNDA:1", "FNDA:0")
        self.assertIn("rules reach 80% of the product", self.gate(not_called)[1], "the share is as it was before functions were read")
        two_of_a_name = called.replace("FN:5,f\nFNDA:1,f", "FN:5,f\nFN:5,f\nFNDA:1,f\nFNDA:0,f")
        for report in (not_called, not_called.replace("FN:5,f", "FN:5,5,f"), not_called.replace("FN:5,f\nFNDA:0,f", "FNDA:0,f\nFN:5,f"), two_of_a_name):
            code, out = self.gate(report)
            self.assertEqual(code, 1, out)
            self.assertIn("function on line 5", out)
        # Two runs, and the tool numbered the same nameless function differently in each.
        code, out = self.gate(called.replace(",f", ",anonymous_2") + not_called.replace(",f", ",anonymous_3"))
        self.assertEqual(code, 0, out)

    @rule("new-code-keeps-a-rule")
    def test_it_runs_alone_beside_another_gate(self):
        shutil.rmtree(self.root / "tests")
        self.assertEqual(self.gate(OLD, "--promised")[0], 0)
        inject.write(self.root, "src/app.py", "a\nb\nc\nd\ne\n")
        code, out = self.gate(OLD.replace("end", "DA:5,0\nend"), "--promised")
        self.assertEqual(code, 1, out)
        self.assertIn("new code on line 5", out)

    @rule("new-code-keeps-a-rule")
    def test_a_changed_file_the_report_leaves_out_is_named(self):
        inject.write(self.root, "src/left_out.py", "a\n")
        code, out = self.gate(OLD)
        self.assertEqual(code, 0, out)
        self.assertIn("not in the report, so not asked about: src/left_out.py", out)

    @rule("the-promised-share-only-goes-up")
    def test_less_than_the_number_fails(self):
        code, out = self.gate(OLD.replace("DA:4,1", "DA:4,0"))
        self.assertEqual(code, 1, out)
        self.assertIn("rules reach 50% of the product and specs/setup/gate.json asks for 75%", out)

    @rule("the-promised-share-only-goes-up")
    def test_the_number_itself_cannot_go_down(self):
        self.settings(at_least=50)
        code, out = self.gate(OLD)
        self.assertEqual(code, 1, out)
        self.assertIn("promised.at_least went from 75 to 50", out)

    @rule("the-promised-share-only-goes-up")
    def test_a_hundred_asks_it_of_the_old_code_too(self):
        self.settings(at_least=100)
        self.assertEqual(self.gate(OLD)[0], 1)
        code, out = self.gate(OLD.replace("DA:2,0", "DA:2,1"))
        self.assertEqual(code, 0, out)

    @rule("a-measure-of-nothing-is-refused")
    def test_an_old_report_an_empty_one_and_an_unseen_base_are_refused(self):
        self.assertEqual(self.gate(OLD)[0], 0)
        self.settings(command="true", at_least=75)
        os.utime(self.root / "lcov.info", (1, 1))
        self.assertIn("left no new report at lcov.info", self.gate(OLD)[1])
        self.settings(at_least=75)
        self.assertIn("100% of nothing", self.gate("SF:/elsewhere/app.py\nDA:1,1\nend_of_record\n")[1])
        self.settings(at_least=75, base="origin/nowhere")
        code, out = self.gate(OLD)
        self.assertEqual(code, 1)
        self.assertIn("cannot be seen from here", out)

    @rule("a-measure-of-nothing-is-refused")
    def test_a_package_naming_files_from_its_own_folder_is_found(self):
        inject.write(self.root, "web/src/page.js", "a\n")
        self.settings(command="mkdir -p web/coverage && cp report.txt web/coverage/lcov.info", report="*/coverage/lcov.info")
        code, out = self.gate("SF:src/page.js\nDA:1,0\nend_of_record\n")
        self.assertIn("web/src/page.js: new code on line 1", out)


if __name__ == "__main__":
    unittest.main()
