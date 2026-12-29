#!/usr/bin/env bash
# DDL: take in the newest published version and install it. Options and what it does: python3 bin/ddl_setup.py --help
set -euo pipefail
exec bash "$(dirname "$0")/python.sh" update "$@"
