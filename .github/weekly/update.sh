#!/bin/bash
# Opens a pull request when a new stable version of Home Assistant is out, so that the CI
# runs the scenarios with it. Nothing is merged on its own.
# Usage: update.sh          DRY_RUN=1 stops before the commit.
set -euo pipefail
cd "$(dirname "$0")/../.."

branch=weekly-update
current=$(sed -n 's/^homeassistant==//p' tests/requirements.txt)
release=$(curl -fsS --retry 3 https://pypi.org/pypi/homeassistant/json)
latest=$(jq -r .info.version <<< "$release")
# ">=3.14.2" becomes "3.14"
python=$(jq -r .info.requires_python <<< "$release" | sed -nE 's/^>=([0-9]+\.[0-9]+).*/\1/p')
[[ $latest =~ ^[0-9]{4}\.[0-9]+\.[0-9]+$ && -n $python ]] \
    || { echo "::error::Unexpected answer from PyPI: version '$latest', Python '$python'."; exit 1; }

if [ "$latest" = "$current" ]; then
    echo "::notice::Home Assistant $current is still the latest version."
    exit 0
fi
echo "homeassistant==$latest" > tests/requirements.txt
echo "$python" > tests/.python-version

title="test: use Home Assistant $latest"
body="Home Assistant $latest is out; the scenarios used $current until now, and need Python $python.

The CI runs the scenarios with it on this branch. If it is red, the blueprint may be broken for people who update.

Release notes: <https://www.home-assistant.io/changelogs/core-$(cut -d. -f1,2 <<< "$latest")/>"
echo "Title: $title"
tee -a "${GITHUB_STEP_SUMMARY:-/dev/null}" <<< "$body"
[ -z "${DRY_RUN:-}" ] || exit 0

git config user.name 'github-actions[bot]'
git config user.email '41898282+github-actions[bot]@users.noreply.github.com'
git switch -C $branch
git commit -qam "$title"
git push --force origin $branch
if [ -n "$(gh pr list --head $branch --state open --json number -q '.[].number')" ]; then
    gh pr edit $branch --title "$title" --body "$body"
else
    gh pr create --base "$BASE" --head $branch --title "$title" --body "$body"
fi
# A pull request opened by a workflow does not start the CI on its own.
gh workflow run ci.yml --ref $branch
