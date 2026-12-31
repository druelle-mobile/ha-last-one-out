#!/bin/bash
# Installs Home Assistant with the library versions that its release was built with.
# Usage: install.sh "homeassistant==2026.12.3" [other packages]
#        PIP_PRE=1 install.sh homeassistant          the latest beta, if there is one
set -euo pipefail

pip install --quiet --no-deps "$1"
constraints=$(python -c 'import importlib.util as u; print(u.find_spec("homeassistant").submodule_search_locations[0])')/package_constraints.txt
version=$(python -c 'from homeassistant.const import __version__; print(__version__)')
echo "Home Assistant $version"
unset PIP_PRE # a beta of Home Assistant, but not of its libraries
pip install --quiet "homeassistant==$version" "${@:2}" -c "$constraints"
