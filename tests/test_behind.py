"""The hint, tools/behind.py. See specs/changes/0108."""

from __future__ import annotations

import json
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / ".github" / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import behind  # noqa: E402
import doctor  # noqa: E402, F401 — patched by name
import inject  # noqa: E402
from rulelib import rule  # noqa: E402

LOADED = behind.loaded()


def repo(version: str | None) -> Path:
    root = Path(tempfile.mkdtemp(prefix="behind-"))
    if version:
        (root / "specs" / "setup").mkdir(parents=True)
        (root / "specs" / "setup" / "README.md").write_text(inject.green_bindings(version))
    return root


class TheHint(unittest.TestCase):
    def setUp(self):
        self.cache = Path(tempfile.mkdtemp()) / "latest.json"
        patcher = mock.patch.object(behind, "CACHE", self.cache)
        patcher.start()
        self.addCleanup(patcher.stop)
        os.environ.pop("LIVESPEC_NO_HINT", None)

    @rule("the-hint-is-the-persons-alone")
    def test_items_pending_are_counted_with_the_command(self):
        line = behind.hint(repo("0.0.1"), "Pi")
        self.assertRegex(line, r"\d+ pending · /skill:setup brings it up to date")

    @rule("the-hint-is-the-persons-alone")
    def test_an_older_session_is_said_first(self):
        line = behind.hint(repo("999.0.0"), "Claude Code")
        self.assertIn(f"this session loads {LOADED}; this repository is at 999.0.0", line)

    @rule("the-hint-is-the-persons-alone")
    def test_a_newer_release_is_named_when_nothing_is_pending(self):
        self.cache.write_text(json.dumps({"latest": "999.0.0", "at": time.time()}))
        with mock.patch.object(behind.doctor if hasattr(behind, "doctor") else __import__("doctor"), "planned", return_value=[]):
            line = behind.hint(repo(LOADED), "Pi")
        self.assertEqual(line, f"livespec 999.0.0 released (loaded {LOADED}) · pi update")

    @rule("the-hint-is-the-persons-alone")
    def test_a_pinned_repository_is_told_to_move_its_pin(self):
        self.cache.write_text(json.dumps({"latest": "999.0.0", "at": time.time()}))
        root = repo(LOADED)
        (root / ".pi").mkdir()
        (root / ".pi" / "settings.json").write_text('{"packages": ["git:github.com/sargismarkosyan/livespec@livespec--v1.0.0"]}')
        with mock.patch.object(__import__("doctor"), "planned", return_value=[]):
            line = behind.hint(root, "Pi")
        self.assertTrue(line.endswith("move the Pi pin, then pi update"), line)

    @rule("the-hint-is-the-persons-alone")
    def test_a_skill_asking_is_told_once_and_never_under_pi_whose_footer_says_it(self):
        behind_root = str(repo("0.0.1"))
        for harness, said in (("Copilot CLI", "/setup brings"), (None, "livespec's setup skill brings"), ("Pi", None)):
            with mock.patch("doctor.harness", return_value=harness), mock.patch("builtins.print") as printed:
                behind.main(["--root", behind_root])
            if said:
                self.assertIn(said, printed.call_args.args[0])
            else:
                printed.assert_not_called()

    @rule("the-hint-is-the-persons-alone")
    def test_nothing_without_bindings_or_with_the_hint_off(self):
        self.assertEqual(behind.hint(repo(None), "Pi"), "")
        with mock.patch.dict(os.environ, {"LIVESPEC_NO_HINT": "1"}), mock.patch("builtins.print") as printed:
            self.assertEqual(behind.main(["--root", str(repo("0.0.1"))]), 0)
        printed.assert_not_called()


if __name__ == "__main__":
    unittest.main()
