#!/bin/bash
# Installs Home Assistant with the library versions that its release was built with.
# Usage: install.sh "homeassistant==2026.12.3" [other packages]
#        PIP_PRE=1 install.sh homeassistant          the latest beta, if there is one
set -euo pipefail
# Never touch the main Python of a computer: only a virtual environment, or the CI.
[ -n "${CI:-}" ] || export PIP_REQUIRE_VIRTUALENV=1

pip install --quiet --no-deps "$1"
# Its libraries are not there yet, so it cannot be imported: read the installed files.
constraints=$(python -c 'from importlib.metadata import distribution as d; print(d("homeassistant").locate_file("homeassistant/package_constraints.txt"))')
version=$(python -c 'from importlib.metadata import version; print(version("homeassistant"))')
echo "Home Assistant $version"
unset PIP_PRE # a beta of Home Assistant, but not of its libraries
pip install --quiet "homeassistant==$version" "${@:2}" -c "$constraints"
