#!/bin/bash
# Tests the weekly update without publishing anything, as if an old version were in use.
# Changes files of the working copy.
set -euo pipefail
cd "$(dirname "$0")/.."
fail() { echo "::error::$*"; exit 1; }

echo "homeassistant==2024.10.0" > tests/requirements.txt
echo "3.12" > tests/.python-version
out=$(DRY_RUN=1 .github/weekly/update.sh)
echo "$out"
new=$(sed -n 's/^homeassistant==//p' tests/requirements.txt)
[ "$new" != 2024.10.0 ] || fail "the version was not updated"
[ "$(cat tests/.python-version)" != 3.12 ] || fail "the Python version was not updated"
grep -qx "Title: test: use Home Assistant $new" <<< "$out" || fail "the title is wrong"

again=$(DRY_RUN=1 .github/weekly/update.sh)
grep -q "is still the latest version" <<< "$again" || fail "a second run finds something to do"
echo "The weekly update works."
