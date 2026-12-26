#!/usr/bin/env bash
# The fixture for 108: case 101's fieldnote and its tracker, laid down by 101's own scaffold rather than a copy of it,
# plus one standing decision. See specs/changes/2026-12-26-where-decisions-come-from.md.
set -euo pipefail

bash "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../101-a-request-bigger-than-one-change/scaffold.sh"

cat > specs/setup/constraints.md <<'EOF'
# Constraints

## Anything he can delete comes back with one undo, offered for ten seconds

- **Why:** with cold hands he taps yes to a question without reading it.
- **Held by:** written only.
- **Reopen if:** somebody other than him starts using it.
EOF
sed -i.bak 's#^| \*\*Change specs\*\* |#| **Standing decisions** | `specs/setup/constraints.md` |\n&#' specs/setup/README.md
rm specs/setup/README.md.bak

git add -A
GIT_AUTHOR_DATE=2026-05-11T09:00:00 GIT_COMMITTER_DATE=2026-05-11T09:00:00 \
  git -c user.email=sam@fieldnote.example -c user.name="Fieldnote" \
  commit -qm "What has been decided"
