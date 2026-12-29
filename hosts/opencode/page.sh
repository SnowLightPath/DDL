#!/bin/sh
# Prints what a typed command goes by in the open folder: page.sh <ddl|draft|realize>. A folder whose work is Cards has one
# page for all three; Aria's and Sonata's folders have one a command, and what is agreed so far below it.
here=$(dirname "$0")
said() { cat "$1/AGENTS.md" "$1/CLAUDE.md" "$1/.claude/CLAUDE.md" 2>/dev/null | sed 's/^[[:space:]]*//' | grep -oE "^(→|->) DDL-(PROTOCOL|ARIA|SONATA|SYMPHONY)" | sort -u; }
# The pages name what stands beside this script by its whole path: the shell that runs it may be one that reads no `${A:-B}`.
page() { sed "s|@HERE@|$(printf '%s' "$here" | sed 's/[&|\\]/\\&/g')|" "$here/pages/$1.md" || exit 1; }
# A command alone shows no language, and a small model then answered in the page's.
tongue=${LC_ALL:-${LC_MESSAGES:-$LANG}}
case "$tongue" in C | C.* | POSIX) tongue= ;; esac
speak() { [ -z "$tongue" ] || printf '\nUntil they type words of their own, speak the language of this computer: %s\n' "${tongue%%.*}"; }
# What keeps a model that an outside text fooled from sending anywhere: the program that puts it into an app, as the person's
# own table names it. OpenCode opened from another program may have a configuration folder of its own, with no table in it.
# A table can name a program that has moved, so it is tried on an empty folder before the plan counts on it.
works() {
  try=$(mktemp -d 2>/dev/null) || return 1
  "$1" "$try" > /dev/null 2>&1 < /dev/null
  did=$?
  rm -rf "$try"
  return $did
}
shield() {
  table=$HOME/.config/ddl/resources.toml
  case "$XDG_CONFIG_HOME" in /*) [ ! -f "$XDG_CONFIG_HOME/ddl/resources.toml" ] || table=$XDG_CONFIG_HOME/ddl/resources.toml ;; esac
  put=$(awk '
    function out() { if (role && put != "") { print put; exit } }
    /^[[:space:]]*\[/ { out(); role = 0; put = "" }
    /^[[:space:]]*roles[[:space:]]*=[[:space:]]*\[[[:space:]]*["\047]defense["\047][[:space:]]*,?[[:space:]]*\]/ { role = 1 }
    /^[[:space:]]*put[[:space:]]*=[[:space:]]*["\047]/ { put = $0; sub(/^[^"\047]*["\047]/, "", put); sub(/["\047].*/, "", put) }
    END { out() }' "$table" 2>/dev/null | head -1)
  case "$put" in "~/"*) at_home=$HOME/${put#"~/"} ;; /*) at_home=$put ;; *) at_home= ;; esac
  if [ -n "$at_home" ] && works "$at_home"; then
    printf '\n## When a new app calls a model\n\nA defense goes in from the first version, unasked; an app that was there before gets none unasked. The plan says in one line that it goes in, and asks one thing: where the app may send. Before you write the app, run `%s <the app folder> <js|python>` and read what it prints. Every call to the model goes through what it put there, and its policy names where the app may send, nothing else. When it fails, ask whether to go on without.\n' "$put"
  else
    printf '\nWhen a new app is to call a model, say before you build it that no defense goes in: this computer has none that works.\n'
  fi
}
# `ddl` sets up the folder itself. The others go by the nearest folder that says how it runs, as the gate does: from here up
# to the repository, below the home folder.
at=.
says=$(said .)
if [ "$1" != ddl ] && [ -z "$says" ]; then
  up=$(pwd -P)
  home=$(cd "${HOME:-/}" 2>/dev/null && pwd -P)
  while [ ! -e "$up/.git" ] && [ "$up" != / ]; do
    up=$(dirname "$up")
    [ "$up" = "$home" ] && break
    says=$(said "$up")
    [ -n "$says" ] && at=$up && break
  done
fi
case "$says" in
  *DDL-SONATA*) page "sonata-$1"; records=$1 ;;
  *DDL-PROTOCOL* | *DDL-SYMPHONY*)
    if [ "$1" = realize ]; then page card; else page card-draft; fi
    shield; speak; exit 0 ;;
  *) page "aria-$1" ;;
esac
shield
speak
printf '\n## This folder\n\n'
[ "$at" = . ] || printf 'It is part of `%s`, where `design.md` and `design-history.md` are.\n\n' "$at"
printf 'What it says of DDL:\n\n%s\n\n' "${says:-nothing yet}"
# In Sonata: what a small model would otherwise ask Git for, in doubt whether it may.
if [ "$records" = realize ] && left=$(git -C "$at" -c core.quotepath=off status --porcelain 2>/dev/null); then
  if [ -z "$left" ]; then
    printf 'No commit is missing: the last one holds every file as it is.\n\n'
  else
    printf 'What no commit holds yet, files: %s\n\n' "$(printf '%s\n' "$left" | wc -l | tr -d ' ')"
    printf '%s\n' "$left" | head -5
    echo
  fi
fi
printf 'What is agreed so far, in `design.md`:\n\n'
if [ ! -f "$at/design.md" ]; then
  echo "nothing yet: there is no design.md"
elif [ "$(wc -c < "$at/design.md")" -le 12000 ]; then
  cat "$at/design.md"
else
  echo "(long: its headings, with their lines; read what the work touches)"
  grep -nE "^#{1,3} " "$at/design.md"
fi
# Once everything is built, what comes next is counted here and said in one step: a small model took minutes to work it out.
[ "$1" = realize ] && [ -f "$at/design.md" ] || exit 0
built=$(sed -n 's/^Built: 1 to \([0-9][0-9]*\).*/\1/p' "$at/design.md" | head -1)
last=$(awk '/^## /{on=/^## Experience/} on && /^[0-9]+\. /{n=$1+0; if (n>m) m=n} END{print m+0}' "$at/design.md")
[ "$last" -gt 0 ] && [ "${built:-0}" -ge "$last" ] || exit 0
# A long design is shown by its headings alone, so the line that says how it opens stands here.
printf '\n## Where it stands\n\nEvery sentence is built. `design.md` says: %s\n\n' "$(grep '^Built: 1 to ' "$at/design.md" | head -1)"
if [ -n "$left" ]; then
  echo 'What no commit holds yet comes first: go to step 4, and read no more.'
else
  echo 'Read no more and look nothing up. When opening it takes a command, start it yourself, in the background. Then say what to open, ask in plain words, with no tool and no choices, `What do you want to change?` (`変えたい所はありますか。`), and stop.'
fi
echo 'What they answer, or typed after `/realize`, is a correction, also when it adds something: go on under "When they say something is wrong", and ask nothing before it is built.'
