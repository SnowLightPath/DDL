#!/usr/bin/env bash
# DDL: open one project's .env to what agents run (open [folder]), close it again (close [folder]), or list the open ones.
set -euo pipefail
exec python3 -I "$(dirname "$0")/ddl_setup.py" env "$@"
