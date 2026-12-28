#!/usr/bin/env bash
# DDL: what the scripts beside this file start. It runs ddl_setup.py with the first of python3, python and Windows' own
# `py -3` that starts and is Python 3.11 or later: python.org's installer for Windows gives no python3, and the Microsoft
# Store's stands there before any Python does and only fails. Where all are older the first of them runs: ddl_setup.py
# says what it needs, and takes DDL out under any.
set -euo pipefail
found="" older=""
for python in python3 python "py -3"; do
  # Unquoted: `py -3` is two words. 11 is the answer of one that starts and is too old.
  if $python -I -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 11)' </dev/null >/dev/null 2>&1; then
    found=$python
    break
  elif [ $? -eq 11 ]; then
    older=${older:-$python}
  fi
done
found=${found:-$older}
if [ -z "$found" ]; then
  echo "DDL needs Python 3.11 or later, and this machine has no Python that starts: nothing was changed." >&2
  exit 1
fi
exec $found -I "$(dirname "$0")/ddl_setup.py" "$@"
