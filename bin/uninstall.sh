#!/usr/bin/env bash
# DDL: uninstall at the user level, or with --project DIR take its copies out of one project. Options and what it does: python3 bin/ddl_setup.py --help
set -euo pipefail
exec bash "$(dirname "$0")/python.sh" uninstall "$@"
