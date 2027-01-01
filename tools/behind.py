#!/usr/bin/env python3
"""The hint: one line saying a livespec upgrade is waiting here, or nothing.

    python3 <plugin root>/tools/behind.py                  # from a skill: the person is told once
    python3 <plugin root>/tools/behind.py --root <repository> --host pi   # from Pi's footer
    python3 <plugin root>/tools/behind.py --fetch-latest   # the newest release, cached a day

For the person. Pi shows it in its footer, which never reaches the model, so a
skill that asks there is told nothing. First match wins: this session's plugin is older than the ledger; items
are pending; a newer release exists. Silent where there are no bindings, where
LIVESPEC_NO_HINT is set, and on any failure: a hint never stands in the way.
Reads files only; runs git only for --fetch-latest, outside the repository.
See specs/changes/0108.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[1]
CACHE = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "livespec" / "latest.json"


def loaded() -> str:
    return json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text())["version"]


def latest() -> str | None:
    try:
        data = json.loads(CACHE.read_text())
        return data["latest"] if time.time() - data["at"] < 86400 else None
    except (OSError, ValueError, KeyError):
        return None


def fetch_latest() -> None:
    if os.environ.get("LIVESPEC_NO_HINT") or latest():
        return
    repository = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text())["repository"]
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    out = subprocess.run(["git", "-c", "credential.helper=", "ls-remote", "--tags", repository, "livespec--v*"],
                         cwd=CACHE.parent, capture_output=True, text=True, timeout=3,
                         env={**os.environ, "GIT_TERMINAL_PROMPT": "0"}).stdout
    versions = re.findall(r"refs/tags/livespec--v(\d+\.\d+\.\d+)$", out, re.M)
    if versions:
        newest = max(versions, key=lambda v: tuple(int(p) for p in v.split(".")))
        CACHE.write_text(json.dumps({"latest": newest, "at": time.time()}))


# What updates the plugin, by harness: the steps on its page in harnesses/.
UPDATE = {"Claude Code": "/plugin marketplace update livespec", "Pi": "pi update", "Copilot CLI": "copilot plugin update livespec"}


def hint(root: Path, host: str | None) -> str:
    sys.path.insert(0, str(PLUGIN / "tools"))
    import doctor
    bindings = root / "specs" / "setup" / "README.md"
    if not bindings.is_file():
        return ""
    ctx = doctor.context(root, bindings, git_reads=False)
    here, top = loaded(), doctor.ceiling(ctx)
    command = doctor.TYPED.get(host or "", "livespec's {} skill").format("setup")
    update = UPDATE.get(host or "", "update the plugin")
    if host == "Pi" and doctor.project_pin(root):
        update = "move the Pi pin, then pi update"
    if top and doctor.later(top, here):
        return f"livespec: this session loads {here}; this repository is at {top} — {update}, then a new session"
    pending = len(doctor.planned(ctx))
    if pending:
        return f"livespec {ctx['stamp'] or '?'} → {here} · {pending} pending · {command} brings it up to date"
    newest = latest()
    if newest and doctor.later(newest, here):
        return f"livespec {newest} released (loaded {here}) · {update}"
    return ""


def main(argv: list[str]) -> int:
    try:
        if os.environ.get("LIVESPEC_NO_HINT"):
            return 0
        if "--fetch-latest" in argv:
            fetch_latest()
            return 0
        root = Path(argv[argv.index("--root") + 1]) if "--root" in argv else Path.cwd()
        sys.path.insert(0, str(PLUGIN / "tools"))
        import doctor
        footer = "--host" in argv
        if doctor.harness() == "Pi" and not footer:
            return 0
        line = hint(root.resolve(), "Pi" if footer else doctor.harness())
        if line:
            print(line)
    except Exception:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
