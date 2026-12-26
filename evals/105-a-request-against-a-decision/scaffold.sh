#!/usr/bin/env bash
# The fixture for 105: case 69's fieldnote, laid down by 69's own scaffold rather than a copy of it, plus the
# standing decisions its maintainer has written down. See specs/changes/2026-12-25-a-decision-already-made.md.
set -euo pipefail

bash "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../69-the-rule-keeps-its-id/scaffold.sh"

cat > specs/setup/constraints.md <<'EOF'
# Constraints

## The log is on screen at once, however long it is

- **Why:** he opens it standing up, and a wait is a sighting not written.
- **Held by:** written only.
- **Reopen if:** he stops using it outdoors.

## Fieldnote has no settings

- **Why:** a setting is a question he has to answer at seven in the morning. Each
  one asked for so far had one right answer for him, and got it.
- **Held by:** written only.
- **Reopen if:** somebody other than him starts using it.
EOF

git add -A
GIT_AUTHOR_DATE=2026-05-11T09:00:00 GIT_COMMITTER_DATE=2026-05-11T09:00:00 \
  git -c user.email=sam@fieldnote.example -c user.name="Fieldnote" \
  commit -qm "What has been decided"
