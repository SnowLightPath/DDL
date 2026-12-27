#!/usr/bin/env bash
# DDL: take in the newest signed version and install it. Options and what it does: python3 bin/ddl_setup.py --help
set -euo pipefail
exec python3 -I "$(dirname "$0")/ddl_setup.py" update "$@"
