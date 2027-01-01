"""The workflow *Adopt the process*, walked from end to end. Standard library.

What a script can walk: a repository with no process, the files a sitting
leaves behind, the audit reading them, and the next change refused until the
specs and the tests move with it. The conversation in between is a person and a
model, and nothing here stands in for them. See specs/workflows/README.md.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".github" / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import inject  # noqa: E402
from rulelib import workflow  # noqa: E402

NEW_RULE = (
    "\n  @rule:three\n  Rule: the list is counted\n\n"
    "    Example: two things\n      Given two things\n      When they look\n      Then it says two\n"
)
NEW_TEST = '\n    @rule("three")\n    def test_the_list_is_counted(self):\n        self.assertEqual(len("ab"), 2)\n'


class AdoptTheProcess(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="adopting-"))
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        inject.build(self.root)

    def run_it(self, script: Path, *args: str) -> tuple[int, str]:
        result = subprocess.run([sys.executable, str(script), *args], cwd=self.root, capture_output=True, text=True)
        return result.returncode, result.stdout + result.stderr

    def audit(self) -> tuple[int, str]:
        return self.run_it(inject.DOCTOR, "--plugin", str(self.root))

    def gate(self) -> tuple[int, str]:
        return self.run_it(self.root / "gate.py", "--spec")

    @workflow("adopt-the-process")
    def test_from_no_process_to_the_next_change(self):
        bindings = self.root / "specs" / "setup" / "README.md"
        written = bindings.read_text()

        bindings.unlink()
        code, out = self.audit()
        self.assertEqual(code, 3, out)
        self.assertIn("never had the process set up", out)

        bindings.write_text(written)
        shutil.copy(inject.TRACE, self.root / "gate.py")
        code, out = self.run_it(self.root / "gate.py", "--prove")
        self.assertEqual(code, 0, out)
        code, out = self.audit()
        self.assertEqual(code, 0, out)
        self.assertNotIn("| open |", out)
        self.assertEqual(self.gate()[0], 0)

        feature = self.root / "specs" / "features" / "core" / "core.feature"
        feature.write_text(feature.read_text() + NEW_RULE)
        code, out = self.gate()
        self.assertEqual(code, 1, out)
        self.assertIn("@rule:three is live and no test claims it", out)

        test = self.root / "tests" / "test_thing.py"
        test.write_text(test.read_text() + NEW_TEST)
        code, out = self.gate()
        self.assertEqual(code, 0, out)
        self.assertEqual(self.run_it(inject.TESTS, str(self.root))[0], 0)
        self.assertEqual(self.audit()[0], 0)


if __name__ == "__main__":
    unittest.main()
