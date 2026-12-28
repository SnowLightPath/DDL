#!/usr/bin/env bash
# DDL: install at the user level. Options and what it does: python3 bin/ddl_setup.py --help
set -euo pipefail
exec bash "$(dirname "$0")/python.sh" install "$@"
