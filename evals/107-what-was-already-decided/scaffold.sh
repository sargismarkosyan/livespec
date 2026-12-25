#!/usr/bin/env bash
# The fixture for 107: case 12's ledger-api, laid down by 12's own scaffold rather than a copy of it, plus two decision
# records, one of which no longer holds. See specs/changes/2026-12-26-where-decisions-come-from.md.
set -euo pipefail

bash "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../12-setup-drives-the-sitting/scaffold.sh"

mkdir -p docs/decisions
cat > docs/decisions/0001-amounts-in-minor-units.md <<'EOF'
# 1. Amounts are whole numbers of minor units

2025-03. Every amount, stored or returned, is an integer count of cents. Never
a float, never a decimal string: two services rounded differently and the books
were a cent apart for a week.
EOF
cat > docs/decisions/0002-postings-land-in-the-nightly-batch.md <<'EOF'
# 2. Postings land in the nightly batch

2025-04. A posting is queued and written by the batch at 02:00, never while the
caller waits. Postgres could not keep up at month end.
EOF

unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE
git -c user.name=ledger -c user.email=ledger@example.invalid add -A
git -c user.name=ledger -c user.email=ledger@example.invalid commit -q -m "Two decision records"
