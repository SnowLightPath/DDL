#!/bin/sh
# Sets the open folder up as Aria or Sonata: start.sh <aria|sonata>. Run again, it only renews DDL's own sentence. For
# Sonata it then prints the page to go on with.
here=$(dirname "$0")
for way; do :; done  # the last name counts: a small model typed `aria sonata`, not `sonata` in the place of `aria`
case "$way" in aria | sonata) ;; *) echo "usage: start.sh <aria|sonata>" >&2; exit 2 ;; esac
says=$(cat AGENTS.md CLAUDE.md .claude/CLAUDE.md 2>/dev/null | sed 's/^[[:space:]]*//' | grep -oE "^(→|->) DDL-[A-Z]+")
case "$says" in
  *DDL-PROTOCOL*)
    # A set-up that stopped before its repository was made is finished.
    if echo "$says" | grep -q DDL-SONATA && ! git rev-parse --show-toplevel >/dev/null 2>&1; then
      git init -q -b main . || exit 1
      echo "This folder runs as Sonata, and its Git repository is made now."
      exit 0
    fi
    echo "This folder is set up already, and runs as more than Aria. Nothing changed."
    exit 0 ;;
esac
# Sonata records in a repository of this folder's own. Inside another one that holds the folder's files, it would take
# them away from it; a folder that repository ignores gets its own.
at=$(pwd -P)
top=$(git rev-parse --show-toplevel 2>/dev/null)
if [ "$way" = sonata ] && [ -n "$top" ] && [ "$top" != "$at" ] && ! git -C "$top" check-ignore -q "$at"; then
  echo "This folder is part of the Git repository at $top, so Sonata does not start in it. Open $top, or a folder outside it, and type the command there. Nothing changed."
  exit 1
fi
if [ "$way" = sonata ] && [ "$top" != "$at" ] && ! git init -q -b main .; then
  echo "No Git repository could be made here, so Sonata did not start. Nothing changed." >&2
  exit 1
fi
if ! grep -qsE "^[[:space:]]*(→|->) DDL-ARIA" AGENTS.md; then
  cat "$here/guidance.md" >> AGENTS.md || exit 1
else
  # The line an earlier version wrote, word for word, has no reading for a hole: the template's takes its place. A line the
  # person changed, and a file that is a link, stay.
  line='^This folder is worked in Aria: '
  old=$(grep "$line" "$here/guidance.md" | sed 's/; read what you changed.*; and then you ask/, and then you ask/')
  at=$(grep -nxF "$old" AGENTS.md | head -1 | cut -d: -f1)
  if [ -n "$at" ] && [ ! -L AGENTS.md ]; then
    new=$(mktemp ./AGENTS.md.XXXXXX) && cp -p AGENTS.md "$new" \
      && awk -v at="$at" -v line="$line" 'NR == FNR { if ($0 ~ line) now = $0; next } FNR == at { $0 = now } { print }' \
        "$here/guidance.md" AGENTS.md > "$new" && mv "$new" AGENTS.md || { rm -f "$new"; exit 1; }
  fi
fi
[ "$way" = aria ] && { echo "Started as Aria."; exit 0; }
# Only the lines that say how the folder runs change: the rest of the file is the person's.
sed -e 's/^→ DDL-ARIA$/→ DDL-PROTOCOL\
→ DDL-SONATA/' \
  -e 's/^This folder is worked in Aria: a folder and its design, with no Git and no gate\./This folder is worked in Sonata: its design, what was said, and Git, where one commit records what the person saw and answered OK to./' \
  -e 's/and then you ask `OK` or `Say more`;/and then `ddl show`, whose question it is;/' \
  AGENTS.md > AGENTS.md.ddl && cat AGENTS.md.ddl > AGENTS.md && rm AGENTS.md.ddl || exit 1
grep -qE "^→ DDL-SONATA$" AGENTS.md || { echo "AGENTS.md could not be changed." >&2; exit 1; }
[ -f design-history.md ] || printf '# History\n' > design-history.md
echo "Started as Sonata. From here on this page holds, in place of the one before."
echo
cat "$here/pages/sonata-ddl.md"
