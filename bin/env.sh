#!/usr/bin/env bash
# DDL: open one project's .env to what agents run (open [folder]), close it again (close [folder]), or list the open ones.
set -euo pipefail
exec bash "$(dirname "$0")/python.sh" env "$@"
