"""The gate a repository copies in, held to working somewhere that is not this repository. Standard library.

Each test runs tools/gate.py on a folder built here. The faults themselves are
the gate's own, run by inject.py and by every repository's --prove.
See specs/changes/2027-01-01-one-gate.md.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".github" / "scripts"))
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import doctor  # noqa: E402
import gate  # noqa: E402
import inject  # noqa: E402
from rulelib import rule  # noqa: E402

GATE = ROOT / "tools" / "gate.py"
TYPESCRIPT = """import { rule, workflow } from "./specs";

rule("one", () => {
  it("shows the thing", () => {
    expect(1).toBe(1);
  });
});

workflow("read-it", () => {
  it("opens on what was left", () => {});
});

rule("two", () => {
  it("adds nothing", () => {});
});
"""


class Elsewhere(unittest.TestCase):
    """A repository in another language, its gate copied in."""

    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="gate-"))
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        inject.build(self.root)
        shutil.rmtree(self.root / "tests")
        self.test = self.root / "src" / "thing.test.ts"
        self.test.parent.mkdir()
        self.test.write_text(TYPESCRIPT)
        shutil.copy(GATE, self.root / "gate.py")
        self.settings({"tests": ["src/**/*.test.ts"]})

    def settings(self, given: dict) -> None:
        (self.root / "specs" / "setup" / "gate.json").write_text(json.dumps(given))

    def gate(self, *args: str) -> tuple[int, str]:
        result = subprocess.run([sys.executable, "gate.py", *args], cwd=self.root, capture_output=True, text=True)
        return result.returncode, result.stdout + result.stderr

    @rule("one-gate-for-every-repository")
    def test_a_typescript_repository_needs_one_line_of_settings(self):
        bindings = self.root / "specs" / "setup" / "README.md"
        bindings.write_text(bindings.read_text().replace("`tests/` 1,000", "`src/` 1,000"))
        code, out = self.gate("--spec")
        self.assertEqual(code, 0, out)
        self.assertIn("2 live rule(s) traced, 1 workflow(s) mapped", out)
        self.test.write_text(TYPESCRIPT.replace('it("adds nothing"', 'it.skip("adds nothing"'))
        code, out = self.gate("--spec")
        self.assertEqual(code, 1, out)
        self.assertIn("src/thing.test.ts:13: claims @rule:two", out)
        self.assertNotIn("claims @rule:one", out)

    @rule("one-gate-for-every-repository")
    def test_it_runs_the_tests_and_the_coverage_the_settings_name(self):
        run = {"command": "echo 3 passed", "ran": r"(\d+) passed", "test": r"\bit\("}
        for given, said in (
            ({"run": run}, None),
            ({"run": {**run, "command": "echo 2 passed"}}, "holds 3 test(s) and the runner ran 2"),
            ({"run": {**run, "command": "echo fine"}}, "could not read"),
            ({"run": {**run, "command": "echo 3 passed; exit 4"}}, "exited 4"),
            ({"run": run, "coverage": {"command": "exit 1"}}, "coverage: `exit 1` exited 1"),
        ):
            self.settings({"tests": ["src/**/*.test.ts"], **given})
            code, out = self.gate()
            self.assertEqual(code, 1 if said else 0, out)
            self.assertIn(said or "✔ traceability", out)

    @rule("a-gate-is-held-to-the-same-faults")
    def test_every_fault_is_caught_here_too(self):
        code, out = self.gate("--prove")
        self.assertEqual(code, 0, out)
        self.assertIn(f"{len(gate.FAULTS)} faults, none missed", out)

    @rule("a-gate-is-held-to-the-same-faults")
    def test_a_gate_of_their_own_is_told_each_fault_it_lets_through(self):
        code, out = self.gate("--prove", "--with", "true")
        self.assertEqual(code, 1, out)
        self.assertIn("✘ live rule with no test", out)

    @rule("a-gate-is-held-to-the-same-faults")
    def test_a_gate_that_is_red_already_proves_nothing(self):
        code, out = self.gate("--prove", "--with", "false")
        self.assertEqual(code, 2, out)
        self.assertIn("refuses the sample before anything in it is broken", out)
        self.assertIn("• live rule with no test", out)
        self.assertNotIn("missed", out)

    @rule("a-gate-is-held-to-the-same-faults")
    def test_another_reader_gets_one_tag_a_line_and_the_installed_packages(self):
        (self.root / "node_modules").mkdir()
        (self.root / "node_modules" / "there").write_text("")
        # Red on a line with two tags, or without the packages; otherwise green, so the faults are what it misses.
        (self.root / "theirs.sh").write_text("test -e node_modules/there && ! grep -Eq '@[a-z].* @' specs/features/gate-sample.feature\n")
        code, out = self.gate("--prove", "--with", "sh theirs.sh")
        self.assertEqual(code, 1, out)
        self.assertIn("✘ live rule with no test", out)

    @rule("a-setting-that-reads-nothing-is-refused")
    def test_a_pattern_that_misses_its_own_example_is_refused(self):
        for given, said in (
            ({"claim": {"pattern": r"spec\((?P<kind>rule|workflow):(?P<id>\S+)\)", "example": "@{kind}({id})"}}, "claim.pattern"),
            ({"skip": {"pattern": "xit", "example": "it.skip()"}}, "skip.pattern"),
            ({"test": ["src/*"]}, "no such key: test"),
        ):
            self.settings(given)
            code, out = self.gate("--spec")
            self.assertEqual(code, 2, out)
            self.assertIn(said, out)

    @rule("a-copied-gate-is-the-shipped-one")
    def test_the_audit_reads_the_copy_against_the_plugins_own(self):
        bindings = self.root / "specs" / "setup" / "README.md"
        line = lambda: {l["id"]: l for l in doctor.emit(doctor.context(self.root, bindings))}["check:gate-current"]  # noqa: E731
        self.assertEqual(line()["state"], "clear")
        (self.root / "gate.py").write_text(GATE.read_text() + "# a local change\n")
        self.assertEqual(line()["state"], "open")
        self.assertIn("gate.json", line()["evidence"])
        (self.root / "gate.py").write_text("print('their own')\n")
        self.assertEqual(line()["state"], "n/a")


if __name__ == "__main__":
    unittest.main()
