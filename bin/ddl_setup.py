#!/usr/bin/env python3
"""Install, check, or remove DDL at the user level (bin/install.sh, bin/doctor.sh, bin/uninstall.sh); with
--project DIR, install its copies into one project or remove them there.

DDL is installed into the environment, not into each project: the skills, the agent definitions
and the gate hook are symlinked from this checkout's generated layout `dist/` into
`$HOME/.claude/` and `$HOME/.codex/`, and the adapter's settings fragment is merged into
`$HOME/.claude/settings.json` and `$HOME/.codex/hooks.json`. The Codex agent definitions
(`$HOME/.codex/agents/explorer.toml` and `worker.toml`) are the exception: Codex opens an agent
definition without following links, lists the role of a linked one and refuses to start it, so
each is installed as a regular file, one marker line (a TOML comment that says the file is DDL's
installed copy and that the next install overwrites it) and then the bytes of the file in `dist/`.
An agent may be working in the checkout where DDL itself is built (its private source), so the links do not
lead into that one: once the gate's `setup install` made it
(`--follow`), they lead to a copy of the newest `main` on GitHub in the gate's store (bin/ddl_copy.py).
Where `agents/` is itself a link to a directory kept elsewhere, the copies are written, checked and
removed in that directory, and each line about one names it: `~/.codex/agents/worker.toml (in <the
directory the file is in>)`. Where the system refuses to make a link (Windows does, but for an administrator and
with its Developer Mode on) install puts a copy in the link's place, and `ddl-copies.json` in the host's directory
keeps what it put there: such a copy is DDL's while it is as install left it, the next install or update renews it and
uninstall removes it; one that was changed since is the person's, and stays.
A link is DDL's when its target ends with the source's path in `dist/` as
whole path components, whatever checkout it is in; the target is read as written, apart from a doubled
slash, a `.` component and a slash at the end, and `..` is never worked out. Every line the three
commands print shows a control character of a name spelled out (`\\n`, `\\t`, `\\x1b`), so that no name
of a directory or target of a link can end a line and begin another.
`install` (with `--project` too) and `doctor`
build `dist/` first (`tools/build.py`, from `skills/`, `protocol/`, `hosts/`, and the gate's three files
`tools/ddl_gate.py`, `tools/ddl_gate_core.py` and `tools/ddl_run.py`), so a fresh clone works. The gate
hook is those three files side by side in each runtime's `hooks/`: `ddl_gate.py` (the entry the settings
name), `ddl_gate_core.py` (the code it loads) and `ddl_run.py` (its Run subcommands); each is linked,
checked and removed on its own. A project then needs only `design.md` and a short instruction
file (`dist/claude/.claude/CLAUDE.md` as `.claude/CLAUDE.md`, `dist/codex/AGENTS.md` as `AGENTS.md`;
both come from `hosts/<host>/guidance.md`).

  install    build dist/, create or repoint the symlinks, and merge the fragment (idempotent; existing
             settings are kept, DDL's own entries are replaced so a path change takes effect); a
             retired link that points into a DDL build (the Codex push rule `rules/ddl.rules`, which
             DDL no longer installs) is removed and named; a copy is written where nothing is, takes
             the place of a link (whose target is named and left as it is) and of a file that begins
             with the marker line, and is refused, with the file kept, where anything else is; at the end
             it names the settings that reach every project, also one without DDL (Claude Code's `env`
             and `attribution`), and the command that takes DDL out; an install that printed no `not OK`
             line then says what DDL is and what to type next in each host it was installed for (no dry
             run does)
  doctor    build dist/, check every link, copy and merged entry (a copy is OK only as a regular file
             equal to the marker line and the bytes in dist/; a hook command is compared without its
             first word) and the interpreter the hook commands name, report a retired link as not OK
             until install removes it, probe the configured hooks in a temporary home (an unreviewed
             commit or push is denied; on Claude an edit inside a mandate written into that home's
             store is allowed; a probe whose time ran out is sent again, and is not OK, as not
             checked, when no try got an answer), run the gate's tests (its rules only where this
             checkout is not a signed version as it was published), check the gate's mandate store,
             say whether the current directory is a DDL project and, in one, which selected host has
             no instruction file of its own there (below), print what a session of each host starts
             with there (the start-up check, below), and audit the user-level settings for exits
             (below); prints `N OK, M not OK` and exits 1 when M > 0
  uninstall  remove the links that point at DDL, retired ones included, and the merged entries (an
             entry is removed only when its value is the one DDL wrote); a copy is removed when what
             follows its marker line is the file this checkout holds (`hosts/codex/agents/`, `tools/`),
             and a marked file that differs is left in place and named; a settings file left empty
             is removed; no backup is written on uninstall, but for a hook DDL does not write (below);
             needs no dist/ (the fragment is generated
             in memory when its file is absent, and a copy is compared with its tracked source); the
             gate's mandate store is left in place and named when it holds anything, and removed when
             it is empty; it searches for no project and says what stays in each one that used DDL
  update     take in the newest published version of this clone and install it (bin/update.sh): the installed version
             looks first, and for an update that does not go on from it starts nothing and changes no file of this
             clone (bin/ddl_update.py). An update whose install stopped half way is installed by the
             same command again. Install takes out what an older version set to refuse a `git pull` without a signature
  env        `open [folder]` and `close [folder]` were for the sandbox settings of versions 13 to 15, which hid a
             project's .env: where those are gone it says that nothing hides one

DDL puts no limit on what an agent does on this machine. Versions 13 to 15 put sandbox settings into Claude's
`settings.json` and Codex's `config.toml`, with files beside them (`ddl-ice.json`, `ddl-npmrc`, `ddl-ca.pem`,
`ddl-env.json`): install takes them out as uninstall does (bin/ddl_permissions.py, by `hosts/claude/ice.json`
and `hosts/codex/ice.toml`, which hold what was put in), and doctor names what is left. A value the person set
or changed stays.

A settings file that is not what DDL can work with (unreadable, not UTF-8, not valid JSON, not a
JSON object at its top level, or holding what cannot be written back as JSON: a number out of
range, text that is no valid Unicode) is never rewritten and never a traceback: doctor prints one
`not OK` line that names the file and the problem and goes on with its other checks; install and
uninstall print that line, leave the file as it is, go on with the other runtime, and exit 1. The
same holds in install and doctor for a `hooks`, `env` or `attribution` entry of another JSON
type; uninstall leaves such an entry alone, since nothing of DDL's can be in it, and still removes
DDL's entries from the others. A file or directory install or uninstall may not read or change
ends the run with one `not OK` line and exit 1. The place of a copy is the exception: where it may
not be looked at (its directory cannot be searched), each command prints one `not OK` line for it,
and install and uninstall write and remove nothing there, go on, and exit 1; a file there that
cannot be read is not known to be DDL's and is kept like any other file of the user's. A settings
file gets its new content in one step:
the content is written to a new file beside it, which then takes its place, so a write that fails
leaves the old file whole; a settings file that is a link stays one.

Runtimes: `--claude`, `--codex` and `--opencode` select one; by default each runtime whose home directory exists
(`$HOME/.claude`, `$HOME/.codex`) is handled, and OpenCode where its configuration folder does: it gets links to its
commands, its plugin and Claude Code's gate files (bin/ddl_opencode.py). `install --project DIR` copies the per-project layout
instead (`dist/claude/.claude/` into `DIR/.claude/`, `dist/codex/` into `DIR/`; an existing
instruction file is kept, a settings file with entries of the person's gets DDL's merged as at the user level, any
other existing file that differs is first kept once beside it as
`<name>.ddl-backup` (a later run never writes over that backup) and then replaced, and a retired file
that an earlier copy left, recognized by its first line, is removed). `uninstall --project DIR` takes
those copies out again. A file is removed only while it is, byte for byte, the one this checkout
writes (generated in memory, so no dist/ is needed), and a directory only when that leaves it empty.
DDL's entries come out of the project's settings file as they do at the user level, and the file goes
when nothing else is in it. Everything else stays and is named with the reason: a file that differs (changed, or from
another DDL version), a link and what is behind one, a `.ddl-backup`, a file of another origin in a
skill's directory. So do the instruction files, the notebook and `.ddl/`, with what else to delete
to end DDL there. Settings that cannot be read, or that a link leads to, may still name the gate, and
a hook whose gate is gone stops every tool call: then nothing of that host is removed, one `not OK`
line says why, and uninstall exits 1. The home directory is refused as a DIR. `--dry-run` prints the
actions of install and uninstall without performing them (for install dist/ is still built: it is this
checkout's own build product). `$HOME` is honoured, so a
temporary home can be used for a rehearsal.

What the merge does (Claude Code `settings.json`): `hooks.<event>` gets the fragment's groups
appended after any group that already carries a DDL command (one whose `command` contains
`ddl_gate.py`) has been removed; `env`, `permissions.ask`, and `attribution` get the fragment's
values when the key is absent (a different existing value is kept and reported by `doctor`).
Codex `hooks.json` gets the same `hooks` treatment. The hook commands are rewritten for the user
level: `$CLAUDE_PROJECT_DIR/.claude/hooks/ddl_gate.py` becomes `$HOME/.claude/hooks/ddl_gate.py`,
and the Codex `git rev-parse` form becomes `$HOME/.codex/hooks/ddl_gate.py` (on Windows Codex starts its hooks with
cmd.exe, so each gets the same in cmd's words too, as `commandWindows`); the leading `python3`
becomes the interpreter that runs install, quoted for the shell: the `python3` found on PATH when it
is that very interpreter (a name such as `/opt/homebrew/bin/python3`, which follows its upgrades),
else the interpreter's own path. A host whose PATH begins with an older `python3` (macOS
`/usr/bin/python3` is 3.9) so still runs the hook under the one that installed it. The gate needs
Python 3.11 or later: install refuses an older one with one line that names it and the command that
runs install again under a newer one, doctor reports an older one that runs it as not OK and checks
the interpreter the installed hook commands name (missing, older or a bare name is not OK), and
uninstall works under any version. `--project` keeps the bare `python3`: a project's files go to
other machines. The first time a file is changed, a copy is kept next to it as `<name>.ddl-backup`.

A hook DDL does not write. A command that contains `ddl_gate.py` is taken for DDL's, at home and in a
project: one of an older DDL that stayed would run a gate that is gone and stop every tool call, and
nothing tells it from a hook of the person's own that only names the file. So install and uninstall
remove both. Where such a hook is not one the fragment holds for its event (the interpreter aside),
the settings file is first kept beside it, as `<name>.ddl-backup` where an install makes that first
backup in this change, else as `<name>.ddl-backup-2`, `-3` and so on, one above the newest there. One
line names the file, the backup and the event of each such hook; it never shows a command, which may
hold a secret. A backup that cannot be written stops the change of that file with one `not OK` line
and exit 1, and uninstall then removes nothing of that host.

A value DDL writes that the person had. Uninstall leaves it: it compares with the newest backup that
holds none of DDL's hooks, and names what it leaves. So an install into settings DDL is not in, and
that changed since it last was, keeps them first, under the next of those names.

The exit audit (doctor). An exit leaves the machine or cannot be undone: a push, pull request and
release commands, publishing a package or an image, a transfer to another machine, a branch-moving
git command. doctor reads each `Bash` rule in `permissions.allow` of `$HOME/.claude/settings.json`
and each allowing `prefix_rule` in `$HOME/.codex/rules/*.rules`, and names the rules that let an
exit through unasked (status `exit`) or that run whatever command follows (status `wrapper`: a
wrapper such as `env` or `sudo`, or a runner such as `npx` or `uv run`, with no command spelled
after it; a shell or an interpreter whose script or code the rule leaves open; a rule that names
no program; every program of a system directory). Behind a listed wrapper or runner, and behind
those of its options the audit knows, the command a rule spells is classified in the wrapper's
place: `timeout 60 npm test`, `uv run pytest` and `python3 -m pytest` are no findings,
`sudo -u root git push` is an exit. A Claude rule without a wildcard is exact and passes only what
it spells, and a rule that asks a program for its version or its help is no finding. A line names
its rule by position (`permissions.allow[4]`, or file and line) and by the program and verb it was
classified by, in the audit's own words; the only piece of a rule's text a line can show is a
variable's name, for a rule that is nothing but an assignment (`Bash(NAME=…)`), never its value.
A rule or file the audit cannot read gets a `not audited` line: a quote or a here-document that
does not close, a program named through a variable, a rule of more than 4,000 characters, one that
spells more wildcard programs or deeper nesting than the audit follows, a rules file or a pattern
that is not plain literals or has more than 256 alternatives, a settings file doctor cannot read.
doctor also says, as information, when `permissions.defaultMode` is `bypassPermissions` and when
`$HOME/.codex/config.toml` never asks and sandboxes nothing. The audit ends with `exit audit: N
exit, M wrapper in user settings (not counted)`, with `, K not audited` behind the wrapper count
when K is not zero. The findings are information: they change neither the counts nor the exit code.
`doctor --strict` counts each finding and each `not audited` line as `not OK` and ends that line
with `(counted)`; a Claude settings file doctor cannot read then counts twice, once for the check
of the merged entries and once for the audit.

What the audit does not cover. It reads the rules as text and runs nothing, so how a host really
matches a rule against a command (word boundaries, compound commands, quoting, the host's own
built-in checks) stays the host's own; where the text can be read two ways the audit takes the
wider one. It reads the two user-level places only: not a project's `.claude/settings.json` or
`.claude/settings.local.json`, not managed settings, not a rule granted during a session, not the
`allowed-tools` of a user-level skill. It reads `Bash` rules and `prefix_rule` calls only: a rule
of another tool (an MCP tool, `WebFetch`, an edit of a file that is run later) is not looked at.
An allow rule that an `ask` or `deny` rule shadows is still reported. Its lists of programs and of
their options are a general default, not a complete one: a program they do not name is no finding,
and an option they do not name is read as taking no value. Inside a rule these are not read: the
script or code an interpreter is given, also where the rule spells it; the body of a
here-document, unless a shell takes it as its script; a here-string; a function defined with the
word `function` (the body of `name() { … }` is read), and what a call of a function, an alias or
a variable stands for; a redirection before the command word; `env -S` other than as a word of
its own, `fish -C`, and a runner's option that takes a command as one string (`npx -c`); an
escaped or quoted parenthesis inside a command substitution; a wildcard over a relative `bin`
directory such as `.venv/bin/*` (only one over a system directory is a finding).

The start-up check (doctor). A session starts with material it did not ask for: the notebook's
outline (or the whole notebook), the project's instruction file, the host's user-level instruction
file, Claude's memory index for the project, and the descriptions of the skills (for Claude Code
those of the skills it offers to the model; the line also says how many it does not offer). For each
installed host doctor asks that host's installed gate (`<its hooks>/ddl_gate.py context --startup
--runtime <host> --cwd <the current directory>`) and prints a section `== start-up (<host>)` before
the exit audit: one line per material with its bytes `of <limit>`; a value the gate could not derive
is printed as `not measured` and is never held against a limit. The skills' line says so of the two
the gate reports that way: the descriptions of plugins' skills, which the sizes leave out, and the
skills the host's settings switch off, which the sizes include (the gate reads no settings file).
The notebook's line gives the bytes of what
loads, says which form that is as the gate reports it (`its outline`, `whole`, `nothing loads`) and
adds the bytes of the notebook itself. The limits are the gate's, and doctor counts by the numbers
alone: a material is over its limit when the gate's output gives it a whole-number size and a
whole-number limit and the size is the larger. Its line has the status `over` and says what to
shorten: the user-level instruction file belongs to the personal environment, the project's file and
the notebook to the project, and an outline is shortened in the notebook (retire scenes, tidy the
items' heading sentences). Under an outline over its limit, lines `notebook's outline by section: …`
and `… by scene: …` give the bytes of each part as the gate itemizes them, in its order; no line is
longer than 500 characters, so a long list goes on in further lines. Where the gate reports that the
instruction file's line under `## Notebook` names the notebook itself, so that the whole notebook
loads, one line says so, quotes the line the generated template has for the outline (Codex's has
none) and names the template's section; that is the project's choice and is never counted. A name
the gate lists in its `over` without such numbers is never counted; where that list differs from
what the numbers give, one line says so. The section ends with
`start-up: N over a limit (not counted)`. A check that was not made is one line
`start-up check could not run: …` that says why and what to do (`(run install)`; for the notebook
`(see that the notebook can be read)`), at most one in a
section: a gate that is not installed, fails or does not answer in 30 seconds, output that is no
JSON object or holds no sizes, a gate that names no limits (an older one) or limits that cannot be
read (the sizes it gave are still printed), and a check made in part, where the gate gives a size
and no limit for one of these five materials (the line names the limits that are missing: an older
gate has none for the notebook; a material that is not measured or not there needs none, except the
notebook, which needs its limit whatever the gate gives for its size unless the gate says that
nothing of it loads), or a limit
for a material without a size, and a notebook the gate reports as `not measured` in a DDL project:
what loads of it was not sized, so nothing was held against its limit (the gate's `context --check`
exits 1 for it; where limits are missing too, all of them or the notebook's, the one line gives both
reasons). A report longer than the gate prints comes cut and names the file that holds the whole:
doctor reads it from there and checks its checksum. Where that fails, that is a check made in part
too: its line says that the report was cut and its whole could not be read, what is left is printed,
and the last line reads `start-up: N over a limit in what the cut report holds (not counted)`. Like the exit
audit's, all of this is information and changes neither
the counts nor the exit code; `doctor --strict` counts each material over its limit as `not OK`,
ends that line with `(counted)`, and prints and counts a check that could not run as `not OK`, once
for the section: strict does not pass a check it did not make. Only where the gate itself answers
that the current directory is no DDL project (`{"project": false}`) is there nothing to check: one
line says that nothing is measured, and nothing is counted.

The project's instruction files (doctor). Under `== gate` doctor repeats what the gate's `status`
prints for the current directory: whether it is a DDL project and which line of which instruction
file says so, then the mandates and the open questions. In a DDL project the gate adds
`Instruction file: none for <host> (<that host's file names>); the marker is in <file>:<line>` for a
host that has no instruction file of its own beside the one with the marker: a session of that host
starts there without the project's instructions. doctor prints that line for a host it was asked
about (`--claude`, `--codex`, or each whose home directory exists) and says nothing of the other
host's file. The line is information and changes neither the counts nor the exit code;
`doctor --strict` prints it as `not OK` and counts it. There is no such line outside a DDL project,
nor where each host has a file of its own, whatever that file holds. doctor reads the line only where
the gate prints it, right after a first line that says `DDL project: yes (<file>:<line>)`; a line
of the same shape anywhere else in the status is information and is never counted.

The project's Turn (doctor). Next, in a DDL project, come the gate's two Turn lines: the notebook's
contract, `Turn contract: valid (<owner>/<repo>)` (followed by `, GitHub <owner>/<repo>` when the
notebook's `## GitHub` names the repository of the pull requests), `missing <Key>, <Key>` (with
`## GitHub` last when that section is at fault) or `none`, and the hosts
whose files carry the guidance Turn line, `Turn line: claude and codex`, `<host> only (<file> lacks
it)` or `none`. A contract with keys at fault and a Turn line that one host's files alone carry are
information, and `doctor --strict` counts each as `not OK`; the one-host line only where the host
that lacks it is selected, and doctor prints it only then, like the instruction file's line. A valid
contract, both hosts and `none` (a project without `## Turn`) are information. doctor uses no
network: whether the Card and GitHub repositories are private is checked when a mandate is prepared.

Where the project's conversations are summarized (doctor). In a DDL project, when Claude Code is
selected, doctor asks its installed gate (`context --seam --json`, run in the current directory) at
which size the host summarizes a lead's conversation and what that costs. It prints one line per
model the gate lists: `Seam: <size> in force for <model> (<whose value it is, and its file>); …`, with
DDL's value where it is not the one in force, and what the difference was over the days the gate
read, as the share of that model's lead cost and in dollars, `none` where both are the same size.
Where the value in force stands in the project's own settings (`.claude/settings.json` or
`.claude/settings.local.json`) and is not DDL's, the line reads `Seam: this project's settings hold
your value …` and adds that DDL's seam is stopped for that model here (the gate gives no instruction
to the summary, no handover after it and no notice of it). `auto` there is such a value too, whatever
size the host gives it. For a model DDL has no value for, the line says that in place of the
difference. Where the running conversation works with another value, or the gate cannot tell, the line
says so, and when the one in force takes effect: when Claude Code is started again. Where that one
would stop DDL's seam, it says that DDL gives none of the three once it is. A number the gate
could not measure, one that is not finite and one too large to print read `not measured`. A model no
lead ran on gets a line only where the project's settings stop DDL's seam for it. One line says so
when the gate gives no such answer in 30 seconds. The lines stand under `== gate`; they are
information, also with `--strict`, and change neither the counts nor the exit code. install and
uninstall write no such value and remove none.

The gate's prices (doctor). Whichever host is selected, in a project or not, one line under `== gate`
names the day the price table was read when the installed gate finds that too long ago
(`Prices: the price table was read on <date>, more than <n> days ago; …`), and one line says why when
that gate cannot tell. Each is said once for both hosts and is information, also with `--strict`.

The mandate store (`$DDL_GATE_GRANT_DIR`, else `$XDG_STATE_HOME/ddl-gate`, else
`$HOME/.local/state/ddl-gate`) is created by the gate hook when it first needs it, never by
install. doctor checks that only its owner can enter it; its hook probes and its run of the
gate's tests get a disposable store, so doctor never writes into the durable one: the mandate the
Claude probe needs is written into the probe's own temporary home.

Standard library only; Python 3.11 or later, the same dependency the gate hook has. The file stays
readable by an older Python, so that install and doctor can say it is too old.
"""
import argparse
import ast
import contextlib
import copy
import hashlib
import importlib.util
import itertools
import json
import os
import pathlib
import platform
import re
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
import warnings

ROOT = pathlib.Path(__file__).resolve().parent.parent
# The checkout the links lead to. It is another than ROOT only when the gate's `setup` runs this file from its own copy of
# the commit the person was shown (`--checkout`): what is copied and merged comes from that copy.
CHECKOUT = ROOT


def _beside(name):
    """Isolated Python does not search the script directory. Load only this checkout's helper."""
    spec = importlib.util.spec_from_file_location(name, ROOT / f"bin/{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ice, updates, kept_copy, opencode = (_beside(name) for name in ("ddl_permissions", "ddl_update", "ddl_copy", "ddl_opencode"))
SKILLS = ["ddl-protocol", "ddl", "draft", "realize", "reflect", "validate", "commit", "docs", "refactoring", "resonate",
          "turn", "watch", "ice"]
GATE_MARK = "ddl_gate.py"
USAGE_MARK = "ddl_usage.py"  # what stands before the person's status line and keeps the plan's weekly usage
FRAGMENT_WORDS = {"$comment", "description"}  # the adapter's own about its settings file, which a project's copy carries
# The oldest Python the gate runs under (MINIMUM in tools/ddl_gate.py): install refuses an older one, doctor reports
# one that runs it or that the hook commands name. This file stays readable by an older one, so that it can say so.
MINIMUM_PYTHON = (3, 11)
# The gate's files under each runtime's hooks/: the entry the settings name, the code it loads from beside itself,
# and the Run subcommands that code imports. Each is linked, checked and removed on its own.
GATE_FILES = ("ddl_gate.py", "ddl_gate_core.py", "ddl_run.py")
# Beside them what `/ice` reads with, the VERSION file, which the gate reads to record the DDL version a conversation ran, field_notes.json
# (the fixes the gate tells a person about) and RELEASE (the newest release tag; the build writes none without a tag).
HOOK_FILES = GATE_FILES + ("ddl_ice.py", "ddl_usage.py", "VERSION", "field_notes.json", "RELEASE")
OPTIONAL_HOOK_FILES = ("RELEASE",)
# The first line of a file DDL installs as a copy: a comment in TOML and in Python.
COPY_MARK = b"# DDL's installed copy: the next DDL install overwrites this file."
# What the gate started outside the sandbox that DDL's settings once were: its name under hooks/, and the digest of each
# version DDL installed. A file with that name and another content holds somebody's change, and stays.
DOOR = ("ddl_door.py", frozenset((
    "00eda1bf8c86", "125740d94573", "353bc691c30b", "3585c26705f0", "3d6e5fa121b9", "444ab0b128f9", "5c45c9b0d125",
    "60687d852dcc", "758ca0ed15f9", "75da42bbe3c8", "75de419c17d0", "9a6f28630689", "9c2aac792b81", "9fa4c3e103ff",
    "abbe6b48ba62", "ae4520c60d97", "cd461862f8f0", "f12810b25991", "f227e6676a42", "f8125773e43e")))
# In each host's folder, where the system refused to make links: what stands there as a copy instead (copies_made).
COPIES = "ddl-copies.json"
# What the settings of the adapter's `env` and `attribution` do, in the words install prints: at the user level they
# reach every project, also one without DDL.
EVERY_PROJECT = {
    "env.CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH": "a worker starts no workers of its own",
    "attribution.commit": "commits carry no attribution line",
    "attribution.pr": "pull requests carry none",
    "attribution.sessionUrl": "no link to the session",
    "statusLine": "also keeps the plan's weekly usage and still shows what it showed",
}
# The line that makes a directory a DDL project (MARKERS in tools/ddl_gate_core.py), and each host's own instruction
# files that can carry it (HOST_FILES there).
MARKERS = ("→ DDL-PROTOCOL", "-> DDL-PROTOCOL")
# The lines hosts/<host>/guidance.md puts into an instruction file for DDL, as uninstall names them: the first makes
# the project one of DDL's, the second sends its reader to a protocol that is gone then.
LINES_OF_DDL = "the lines that begin with → DDL- and → Read the DDL protocol"
INSTRUCTION_FILES = {"claude": ("CLAUDE.md", ".claude/CLAUDE.md"), "codex": ("AGENTS.md",)}

# Every source path points into the generated layout dist/ (tools/build.py), never at skills/, protocol/, or hosts/.
RUNTIMES = {
    "claude": {
        "home": ".claude",
        "label": "Claude Code",
        "start": "/ddl",  # what is typed there to start a project
        # home-relative link or copy -> (its former source in dist/, how its former copy began or its copies' digests)
        "retired": {f"hooks/{DOOR[0]}": (f"dist/claude/.claude/hooks/{DOOR[0]}", DOOR[1])},
        "copies": {},  # home-relative file -> (its source in dist/, the tracked file the build copies there unchanged)
        "links": {**{f"skills/{n}": f"dist/claude/.claude/skills/{n}" for n in SKILLS},
                  "agents/explorer.md": "dist/claude/.claude/agents/explorer.md",
                  "agents/worker.md": "dist/claude/.claude/agents/worker.md",
                  **{f"hooks/{n}": f"dist/claude/.claude/hooks/{n}" for n in HOOK_FILES}},
        "settings": "settings.json",
        "statusline": True,  # the host hands its status line the plan's usage
        "ice": "hosts/claude/ice.json",
        "fragment": "dist/claude/.claude/settings.json",
        "rewrite": ('"$CLAUDE_PROJECT_DIR"/.claude/hooks/ddl_gate.py', '"$HOME"/.claude/hooks/ddl_gate.py'),
        "project_src": "dist/claude/.claude",
        "project_dst": ".claude",
        "instruction": "CLAUDE.md",
    },
    "codex": {
        "home": ".codex",
        "label": "Codex",
        "start": "$ddl",
        "links": {**{f"skills/{n}": f"dist/codex/.agents/skills/{n}" for n in SKILLS},
                  **{f"hooks/{n}": f"dist/codex/.codex/hooks/{n}" for n in HOOK_FILES}},
        # Codex opens an agent definition without following links: it lists the role of a linked file and
        # refuses to start it. These are installed as regular files that begin with COPY_MARK.
        "copies": {f"agents/{n}.toml": (f"dist/codex/.codex/agents/{n}.toml", f"hosts/codex/agents/{n}.toml")
                   for n in ("explorer", "worker")},
        # The push confirmation rule DDL once linked here; the gate now answers a reviewed push itself.
        "retired": {"rules/ddl.rules": ("dist/codex/.codex/rules/ddl.rules", "# DDL adapter for Codex: command rules"),
                    f"hooks/{DOOR[0]}": (f"dist/codex/.codex/hooks/{DOOR[0]}", DOOR[1])},
        "settings": "hooks.json",
        "ice": "hosts/codex/ice.toml",
        "fragment": "dist/codex/.codex/hooks.json",
        "rewrite": ('"$(git rev-parse --show-toplevel 2>/dev/null || pwd)/.codex/hooks/ddl_gate.py"',
                    '"$HOME/.codex/hooks/ddl_gate.py"'),
        # Codex on Windows starts a hook with `%COMSPEC% /C`, which knows neither '…' nor $HOME, and takes the hook's
        # `commandWindows` before its `command` (codex-rs/hooks/src/engine: discovery.rs, command_runner.rs).
        "windows": '"%USERPROFILE%\\.codex\\hooks\\ddl_gate.py"',
        "project_src": "dist/codex",
        "project_dst": ".",
        "instruction": "AGENTS.md",
    },
}


# The gate's `status` line for a host that has no instruction file of its own in a DDL project (HOST_FILE_LINE in
# tools/ddl_gate_core.py): the host, its own file names, the file that carries the marker and the marker's line.
HOST_FILE_LINE = re.compile(r"Instruction file: none for ({}) \((.+)\); the marker is in (.+):(\d+)".format("|".join(RUNTIMES)))
# The gate's first `status` line in a DDL project, whole: the instruction file with the marker and the marker's line.
PROJECT_LINE = re.compile(r"DDL project: yes \(.+:\d+\)")
# The gate's two Turn lines after those (TURN_CONTRACT_LINE and TURN_HOSTS_LINE in tools/ddl_gate_core.py): the
# notebook's Turn contract (group: its keys at fault) and the hosts whose files carry the guidance Turn line (group:
# the one host that does when only one does).
TURN_CONTRACT_LINE = re.compile(r"Turn contract: (?:valid \(.+\)|(missing .+)|none)")
TURN_HOSTS_LINE = re.compile(r"Turn line: (?:claude and codex|none|({}) only \(.+ lacks it\))".format("|".join(RUNTIMES)))
# The gate's `status` line for a project whose instruction file says `→ DDL-WATCH: off`.
WATCH_OFF_LINE = "Watch: off"


def build_module():
    """tools/build.py from this checkout (python3 -I keeps the script directory off sys.path)."""
    tools = str(ROOT / "tools")
    if tools not in sys.path:
        sys.path.insert(0, tools)
    import build
    return build


def ensure_dist(report):
    """Generate dist/ from the sources, so the links and copies have something to point at on a fresh clone."""
    for out in dict.fromkeys((ROOT / "dist", CHECKOUT / "dist")):
        written = build_module().write(ROOT, out, of=CHECKOUT)
        report.info(f"build {out} ({len(written)} files)")


LINE_LIMIT = 500  # characters of one printed line


def visible(text):
    """The text with each control character spelled out (`\\n`, `\\r`, `\\t`, `\\x1b`), and so the two Unicode
    line separators and a lone surrogate (a byte of a name that is no text). A name of a directory, a link's target
    or a line another program printed can hold any of them: printed as it is, it would end the line and begin one
    that reads like a result, or move the cursor. Every other character stays as it is."""
    return "".join(char.encode("unicode_escape").decode("ascii")
                   if char < " " or "\x7f" <= char <= "\x9f" or char in "\u2028\u2029" or "\ud800" <= char <= "\udfff"
                   else char for char in str(text))


class Report:
    def __init__(self, dry_run=False):
        self.ok = 0
        self.bad = 0
        self.failed = []
        self.dry_run = dry_run
        self.again = PROBE_AGAIN_SECONDS  # what doctor has left for sending probes again (probe_outputs)

    def line(self, status, text):
        text = visible(text)  # whatever the text carries, it is one line
        if len(text) > LINE_LIMIT:  # no line grows with what a file or a rule holds
            text = text[:LINE_LIMIT - 1] + "…"
        print(f"{status:<10}{text}")

    def good(self, text):
        self.ok += 1
        self.line("OK", text)

    def fail(self, text, name=None):
        """A not OK line; the field note's link (field_note_line) names it by `name`, else by its text."""
        self.counted(text if name is None else name)
        self.line("not OK", text)

    def counted(self, name):
        """One not OK more, named `name` in the field note's link: a finding that prints its own status word."""
        self.bad += 1
        self.failed.append(name)

    def info(self, text):
        self.line("info", text)


def home():
    return pathlib.Path(os.path.expanduser("~"))


def pretty(path):
    try:
        return "~/" + pathlib.Path(path).relative_to(home()).as_posix()
    except ValueError:
        return str(path)


def placed(path):
    """pretty(path) for a line about a copy DDL writes, checks or removes. Where a link on the way from the
    home directory leads elsewhere (`agents/` kept in another directory), the file is not in the directory
    the path names, and the line names the one it is in: `~/.codex/agents/worker.toml (in ~/kept)`. A
    link above the home directory moves nothing inside it and is not named."""
    root = pathlib.Path(os.path.realpath(home()))
    real = pathlib.Path(os.path.realpath(path.parent))
    if real == root / path.parent.relative_to(home()):
        return pretty(path)
    try:
        where = pretty(home() / real.relative_to(root))
    except ValueError:
        where = str(real)
    return f"{pretty(path)} (in {where})"


def load_json(path):
    if not path.exists():
        return {}
    text = path.read_text(encoding="utf-8")
    if not text.strip():
        return {}
    return json.loads(text)


def json_kind(value):
    """The JSON type of a value, in words."""
    kinds = {dict: "an object", list: "a list", str: "a string", bool: "a boolean", type(None): "null"}
    return kinds.get(type(value), "a number")


def user_settings(path):
    """(settings, None) for a user's settings file that is absent, empty or a JSON object that can be
    written back, and (None, what is wrong with it) otherwise. The words follow `<file> is`; they
    never quote the file, so a settings file that holds a secret cannot leak it through its own error."""
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return {}, None
    except UnicodeDecodeError:
        return None, "not UTF-8 text"
    except OSError as error:  # no permission, a directory in the file's place, ...
        return None, f"not readable ({error.strerror or type(error).__name__})"
    if not text.strip():
        return {}, None
    try:
        data = json.loads(text)
    except json.JSONDecodeError as error:
        return None, f"not valid JSON ({error})"
    except (ValueError, RecursionError):  # not the parser's own complaint: its words are not known to be free of the file's
        return None, "not valid JSON (a number too long or a nesting too deep to read)"
    if not isinstance(data, dict):
        return None, f"not a JSON object (its top level is {json_kind(data)})"
    # Python reads more than JSON text can carry (`1e400` becomes infinity, `"\ud83d"` half a
    # character). Such a file could be merged into but not written back, so it is refused here.
    try:
        json.dumps(data, ensure_ascii=False, allow_nan=False).encode("utf-8")
    except UnicodeEncodeError:
        return None, "not JSON that can be written back (it holds text that is no valid Unicode)"
    except (ValueError, RecursionError):
        return None, "not JSON that can be written back (it holds a number outside JSON's range)"
    return data, None


def section(settings, key, kind=dict):
    """settings[key] when it has the JSON type DDL writes there, else an empty value of that type:
    an entry of another type holds nothing of DDL's and is never a reason for a traceback."""
    value = settings.get(key)
    return value if isinstance(value, kind) else kind()


def misplaced(settings, frag):
    """What keeps DDL's fragment from being merged into settings, in words that follow `<file> is`:
    the first entry the fragment touches whose JSON type is not the one DDL writes. None when all fit."""
    wanted = [(key, dict) for key in ("hooks", "env", "permissions", "attribution") if key in frag]
    wanted += [(f"hooks.{event}", list) for event in frag.get("hooks", {})]
    wanted += [("permissions.ask", list)] if "ask" in frag.get("permissions", {}) else []
    absent = object()  # an entry that is not there fits; one that is `null` does not
    for name, kind in wanted:
        value = settings
        for part in name.split("."):
            value = value.get(part, absent) if isinstance(value, dict) else absent
        if value is not absent and not isinstance(value, kind):
            return f"not shaped as DDL needs it ({name} is {json_kind(value)}, not {json_kind(kind())})"
    return None


def read_text(path):
    """The file's text; empty when the file is absent or cannot be read."""
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def same_file(link, source):
    """True when both paths lead to the same place. os.path.realpath never raises, where
    Path.resolve() does for a link that points at itself."""
    return os.path.realpath(link) == os.path.realpath(source)


def leads_to(link, source):
    """True when the link names the source itself, however its path is spelled. One that only ends there, by way of
    another folder's link, breaks when that folder goes."""
    return os.path.islink(link) and same_file(link, source) \
        and os.path.normpath(os.path.join(os.path.dirname(link), link_target(link))) == str(source)


def link_target(link):
    """What the link names, without the `\\\\?\\` that Windows puts before a whole path."""
    return os.readlink(link).removeprefix("\\\\?\\")


def after_mark(data):
    """What follows the marker line in a file's bytes; None when the first line is not COPY_MARK. The
    line may end with a line feed, with a carriage return before it, or with the file."""
    first, _, rest = data.partition(b"\n")
    return rest if first.removesuffix(b"\r") == COPY_MARK else None


def file_bytes(path, marked=False):
    """The bytes of a regular file that is no link; None for anything else (nothing there, a link, a
    directory, a pipe) and for a file that cannot be read. Nothing but a regular file is opened. With
    marked=True also None for a file whose first line is not COPY_MARK: of a file that is not DDL's no
    more than the length of that line is read."""
    try:
        if not stat.S_ISREG(os.lstat(path).st_mode):
            return None
        with open(path, "rb") as file:
            head = file.read(len(COPY_MARK) + 2) if marked else b""
            if marked and after_mark(head) is None:
                return None
            return head + file.read()
    except OSError:
        return None


def installed_copy(path):
    """What stands where DDL installs a copy: ("absent", None), ("link", its target), ("marked", the
    file's bytes) for a regular file that begins with the marker line, and ("other", None) for
    everything else (a file without that line, one that cannot be read, a directory): not DDL's.
    A place that may not be looked at is none of these: ("unseen", why), and nothing is done there."""
    try:
        if stat.S_ISLNK(os.lstat(path).st_mode):
            return "link", os.readlink(path)
    except (FileNotFoundError, NotADirectoryError):
        return "absent", None
    except OSError as error:
        return "unseen", error.strerror or type(error).__name__
    data = file_bytes(path, marked=True)
    return ("other", None) if data is None else ("marked", data)


def is_empty_directory(path):
    """True for a directory, not a link to one, that holds nothing; False when it cannot be listed."""
    try:
        return not os.path.islink(path) and os.path.isdir(path) and not os.listdir(path)
    except OSError:
        return False


def grant_store():
    """The gate's durable mandate store at the user level: $DDL_GATE_GRANT_DIR, else
    $XDG_STATE_HOME/ddl-gate, else ~/.local/state/ddl-gate (an empty variable counts as unset).
    The same expression as grant_store in tools/ddl_gate.py, absolute path included, so doctor
    checks the directory the gate writes for a relative value or one with `..` too."""
    base = os.environ.get("DDL_GATE_GRANT_DIR")
    if not base:
        state = os.environ.get("XDG_STATE_HOME") or os.path.join(os.path.expanduser("~"), ".local", "state")
        base = os.path.join(state, "ddl-gate")
    return pathlib.Path(os.path.abspath(base))


def link_base():
    """Where the links lead: this checkout, or in DDL's private source the copy of `main` in the gate's store, once
    there is one (bin/ddl_copy.py)."""
    copy = grant_store() / "source" / kept_copy.CURRENT
    return copy if updates.is_source(CHECKOUT) and copy.is_dir() else CHECKOUT


def hook_python():
    """The interpreter the user-level hook commands name: this one, which runs install. The `python3` found on PATH
    when it is this very interpreter (a name such as /opt/homebrew/bin/python3, which follows its upgrades), else
    this interpreter's own path. A host whose PATH begins with an older `python3` still runs this one."""
    found = shutil.which("python3")
    if found and os.path.realpath(found) == os.path.realpath(sys.executable):
        return os.path.abspath(found)
    return sys.executable


def fragment_for(rt, python=None):
    """The adapter's settings with the hook commands rewritten for the user level; read from dist/ when
    it is built, otherwise generated in memory (uninstall needs no dist/). With `python`, each command
    begins with that interpreter's path where the adapter's begins with `python3`. On Windows a Codex hook gets its
    `commandWindows` too. Where the host has a status line, `statusLine.command` is what DDL puts before the
    person's (with_usage): the user level's alone, since a project's own settings would override the person's."""
    path = ROOT / rt["fragment"]
    if path.is_file():
        data = load_json(path)
    else:
        rel = pathlib.Path(rt["fragment"]).relative_to("dist").as_posix()
        data = json.loads(build_module().generate(ROOT)[rel].decode("utf-8"))
    old, new = rt["rewrite"]
    for groups in data.get("hooks", {}).values():
        for group in groups:
            for hook in group.get("hooks", []):
                hook["command"] = hook["command"].replace(old, new)
                if ice.WINDOWS and "windows" in rt:
                    words = hook["command"].partition(new)[2]
                    hook["commandWindows"] = f'"{python or "python3"}" {rt["windows"]}{words}'
                if python and hook["command"].startswith("python3 "):
                    hook["command"] = shlex.quote(python) + hook["command"][len("python3"):]
    data.pop("$comment", None)
    data.pop("description", None)
    if rt.get("statusline") and os.name != "nt":  # on Windows the host may hand the line to PowerShell, which reads it otherwise
        script = new.replace(GATE_MARK, USAGE_MARK)
        data["statusLine"] = {"type": "command", "command": f"{shlex.quote(python) if python else 'python3'} {script}"}
    return data


COMMANDS = ("command", "commandWindows")  # the keys of a hook that hold one
# A hook command's first word, as the shell reads it (quoted pieces and plain characters up to a blank), and the rest.
FIRST_WORD = re.compile(r"""\s*((?:'[^']*'|"(?:[^"\\]|\\.)*"|\\.|[^\s'"\\])+)\s*(.*)""", re.S)


def command_interpreter(command):
    """(the program a hook command runs, the rest of the command); (None, the command) when its first word cannot be
    read. The program of a DDL hook command is the interpreter that runs the gate."""
    match = FIRST_WORD.fullmatch(command)
    if not match:
        return None, command
    try:
        words = shlex.split(match.group(1))
    except ValueError:
        return None, command
    return (words[0] if len(words) == 1 else None), match.group(2)


def without_interpreter(group):
    """A hook group with the first word left out of each command: doctor compares an installed group with the
    adapter's whatever interpreter install named."""
    hooks = group.get("hooks") if isinstance(group, dict) else None
    if not isinstance(hooks, list):
        return group
    return dict(group, hooks=[dict(h, **{key: command_interpreter(h[key])[1] for key in COMMANDS
                                         if isinstance(h.get(key), str)}) if isinstance(h, dict) else h for h in hooks])


def started_command(hook):
    """What the host starts for a hook here: on Windows Codex takes `commandWindows` where there is one."""
    return hook.get("commandWindows") or hook.get("command") if ice.WINDOWS else hook.get("command")


def is_ddl_group(group):
    """True for a hook group that carries a DDL command; anything of another shape is not DDL's."""
    hooks = section(group, "hooks", list) if isinstance(group, dict) else []
    return any(map(is_ddl_hook, hooks))


def is_ddl_hook(hook):
    """True for one hook of a group that runs the gate, as far as its command's text tells: a hook of the person's own
    that only names the gate's file is taken for DDL's too, and does not go in silence (keep_strangers)."""
    return isinstance(hook, dict) and isinstance(hook.get("command"), str) and GATE_MARK in hook["command"]


def lost_strangers(settings, after, frag):
    """The event of each hook, one entry per hook, that is_ddl_hook takes for DDL's, that the settings in `after` hold no
    more and that is none of the fragment's for that event, whatever interpreter it names: a hook of the person's own
    or an older DDL's. Nothing in it says which."""
    events = []
    for event, groups in section(settings, "hooks").items():
        written = [hook for group in section(section(frag, "hooks"), event, list) for hook in without_interpreter(group)["hooks"]]
        left = [hook for group in section(section(after, "hooks"), event, list) if is_ddl_group(group) for hook in group["hooks"]]
        events += [event for group in (groups if isinstance(groups, list) else []) if is_ddl_group(group)
                   for hook, bare in zip(group["hooks"], without_interpreter(group)["hooks"])
                   if is_ddl_hook(hook) and bare not in written and hook not in left]
    return events


def without_ddl(groups):
    """The hook groups of one event without DDL's commands: a group that holds none of them as it is, one the person
    wrote a hook of their own into with that hook and whatever else it says, and none that held DDL's alone."""
    cut = [dict(g, hooks=[h for h in g["hooks"] if not is_ddl_hook(h)]) if is_ddl_group(g) else g for g in groups]
    return [g for g, whole in zip(cut, groups) if g is whole or g["hooks"]]


def ddl_groups(settings):
    """{event: [DDL's hook groups]} of a host's hook settings, what Codex trusts hook by hook: two settings with the
    same are the same hooks to trust, whatever else the file holds or how it is written."""
    hooks = settings.get("hooks") if isinstance(settings, dict) else None
    return {event: [g for g in groups if is_ddl_group(g)] for event, groups in hooks.items()
            if isinstance(groups, list)} if isinstance(hooks, dict) else {}


# One word as the shell reads it, and a status line command that begins with DDL's part: the interpreter, the path
# of ddl_usage.py, and what follows them. Where that program cannot run (DDL's folder is gone), `cat` hands the person's
# line what it would have got without DDL.
WORD = r"""(?:'[^']*'|"(?:[^"\\]|\\.)*"|\\.|[^\s'"\\])+"""
USAGE_COMMAND = re.compile(rf"(?:{{ )?({WORD}) ({WORD})( > /dev/null| \|\| cat; }} \| .*)", re.S)
USAGE_ALONE, USAGE_BEFORE = " > /dev/null", " || cat; } | "


def usage_parts(status):
    """(interpreter, path of ddl_usage.py, the rest) of the command of a `statusLine` value that begins with DDL's
    prefix, whichever interpreter and whose hooks directory it names; None for any other value."""
    command = status.get("command") if isinstance(status, dict) else None
    match = USAGE_COMMAND.fullmatch(command) if isinstance(command, str) else None
    if not match:
        return None
    try:
        words = shlex.split(match.group(2))
    except ValueError:
        return None
    installed = len(words) == 1 and pathlib.PurePosixPath(words[0]).parts[-2:] == ("hooks", USAGE_MARK)
    return match.groups() if installed else None


def with_usage(settings, prefix):
    """The `statusLine` of settings with `prefix` before the person's command, which shows what it showed; where there
    is no status line, one that keeps the usage and shows nothing. An older prefix is renewed and the rest stays. None
    for a value DDL cannot stand before."""
    if "statusLine" not in settings:
        return {"type": "command", "command": prefix + USAGE_ALONE}
    status = settings["statusLine"]
    command = status.get("command") if isinstance(status, dict) and status.get("type") == "command" else None
    if not isinstance(command, str) or not command.strip():
        return None
    parts = usage_parts(status)
    if parts:
        return dict(status, command=("" if parts[2] == USAGE_ALONE else "{ ") + prefix + parts[2])
    end = "\n)" if "#" in command or "<<" in command else " )"  # a comment or a here-document's end takes its line whole
    return dict(status, command=f"{{ {prefix}{USAGE_BEFORE}( {command}{end}")


def without_usage(status):
    """A `statusLine` value without DDL's prefix: the person's command character for character, None for the value DDL
    added where there was none, and `status` itself where it holds no prefix."""
    parts = usage_parts(status)
    if not parts:
        return status
    if parts[2] == USAGE_ALONE:
        return None
    theirs = parts[2][len(USAGE_BEFORE):]
    if theirs.startswith("( ") and theirs.endswith((" )", "\n)")):
        theirs = theirs[2:-2]
    return dict(status, command=theirs)


def merge(settings, frag):
    """Return (merged, notes). Existing keys are kept; DDL's hooks are replaced (without_ddl)."""
    out = json.loads(json.dumps(settings))
    notes = []
    hooks = out.setdefault("hooks", {})
    for event, groups in frag.get("hooks", {}).items():
        hooks[event] = without_ddl(hooks.get(event, [])) + groups
    for key, value in frag.get("env", {}).items():
        env = out.setdefault("env", {})
        if key not in env:
            env[key] = value
        elif env[key] != value:
            notes.append(f"env.{key} is {env[key]!r}, DDL expects {value!r} (kept)")
    for rule in frag.get("permissions", {}).get("ask", []):
        ask = out.setdefault("permissions", {}).setdefault("ask", [])
        if rule not in ask:
            ask.append(rule)
    for key, value in frag.get("attribution", {}).items():
        attr = out.setdefault("attribution", {})
        if key not in attr:
            attr[key] = value
        elif attr[key] != value:
            notes.append(f"attribution.{key} is {attr[key]!r}, DDL expects {value!r} (kept)")
    if "statusLine" in frag:
        status = with_usage(out, frag["statusLine"]["command"])
        if status is None:
            notes.append("statusLine runs no command DDL can stand before (kept): the plan's weekly usage is not read")
        else:
            out["statusLine"] = status
    return out, notes


def is_wired(settings):
    """Whether settings run DDL's gate in any hook. DDL writes no entry without its hooks, so where there are none, a
    value equal to one DDL writes is the person's own."""
    hooks = section(settings, "hooks")
    return any(is_ddl_group(group) for event in hooks for group in section(hooks, event, list))


def before_ddl(path):
    """(the backup, the settings in it) of the file at path as it stood before DDL last came into it: the newest of its
    backups that can be read and that DDL was not wired into, since one that holds DDL's hooks leaves open whose a value
    was. (None, {}) without one."""
    first = [] if backup_obstacle(path) or not os.path.lexists(backup_path(path)) else [backup_path(path)]
    for copy in reversed(first + later_backups(path)):
        settings, problem = user_settings(copy)
        if not problem and not is_wired(settings):
            return copy, settings
    return None, {}


def unmerge(settings, frag, before=None):
    """settings without DDL's entries, as they are where DDL is not wired into them (is_wired). An entry whose JSON
    type is not the one DDL writes holds nothing of DDL's: it is left as it is, so only what DDL installed is removed.
    A value DDL writes that stood in `before` (before_ddl) already is the person's and stays. DDL's prefix of the status
    line says itself whose it is, and goes with or without hooks: the file it runs goes too."""
    before = before or {}
    out = json.loads(json.dumps(settings))
    if "statusLine" in frag and "statusLine" in out:
        status = without_usage(out["statusLine"])
        if status is not out["statusLine"]:
            if status is None:
                del out["statusLine"]
            else:
                out["statusLine"] = status
    if not is_wired(settings):
        return out
    hooks = section(out, "hooks")
    for event in [event for event in hooks if isinstance(hooks[event], list)]:
        hooks[event] = without_ddl(hooks[event])
        if not hooks[event]:
            del hooks[event]
    env = section(out, "env")
    for key, value in frag.get("env", {}).items():
        if key in env and env[key] == value != section(before, "env").get(key):
            del env[key]
    permissions = section(out, "permissions")
    ask = section(permissions, "ask", list)
    for rule in frag.get("permissions", {}).get("ask", []):
        if rule in ask and rule not in section(section(before, "permissions"), "ask", list):
            ask.remove(rule)
    if permissions.get("ask") == []:
        del permissions["ask"]
        if not permissions:
            del out["permissions"]
    attribution = section(out, "attribution")
    for key, value in frag.get("attribution", {}).items():
        if key in attribution and attribution[key] == value != section(before, "attribution").get(key):
            del attribution[key]
    for key in ("hooks", "env", "attribution"):
        if out.get(key) == {}:
            del out[key]
    return out


def say_kept(path, cleaned, frag, report):
    """Name, in one line, each value DDL writes that stays in `cleaned`, what unmerge left of the file at path, since it
    stood there before DDL came (before_ddl)."""
    asked = section(section(cleaned, "permissions"), "ask", list)
    names = [f"{part}.{key}" for part in ("env", "attribution") for key, value in frag.get(part, {}).items()
             if key in section(cleaned, part) and cleaned[part][key] == value]
    names += [f"permissions.ask {rule}" for rule in frag.get("permissions", {}).get("ask", []) if rule in asked]
    if names:
        report.info(f"{pretty(path)} keeps {', '.join(names)}: {pretty(before_ddl(path)[0])} shows it stood there before "
                    "DDL came; an agent takes it out of the settings once you say so")


def merged_state(settings, frag):
    """(present, missing, differing) entries of the fragment inside settings, for doctor. A hook group is
    present whatever interpreter its commands begin with (doctor_hook_python checks that one)."""
    present, missing, differing = [], [], []
    for event, groups in frag.get("hooks", {}).items():
        have = [without_interpreter(g) for g in section(section(settings, "hooks"), event, list) if is_ddl_group(g)]
        for g in groups:
            words = g["hooks"][0]["command"].split()
            what = words[2] if len(words) > 2 else words[-1]
            (present if without_interpreter(g) in have else missing).append(f"hooks.{event} ({what})")
    for key, value in frag.get("env", {}).items():
        got = section(settings, "env").get(key)
        (present if got == value else differing if got is not None else missing).append(f"env.{key}")
    asked = section(section(settings, "permissions"), "ask", list)  # a wrong-typed value holds no rule
    for rule in frag.get("permissions", {}).get("ask", []):
        (present if rule in asked else missing).append(f"permissions.ask {rule}")
    for key, value in frag.get("attribution", {}).items():
        got = section(settings, "attribution").get(key)
        (present if got == value else differing if got is not None else missing).append(f"attribution.{key}")
    if "statusLine" in frag:
        wanted = command_interpreter(frag["statusLine"]["command"])[1]
        parts = usage_parts(settings.get("statusLine"))
        where = differing if with_usage(settings, frag["statusLine"]["command"]) is None else \
            present if parts and parts[1] == wanted else missing
        where.append(f"statusLine ({USAGE_MARK})")
    return present, missing, differing


def write_json(path, data, report, backup=True):
    text = json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    if path.exists() and path.read_text(encoding="utf-8") == text:
        return False
    if report.dry_run:
        return True
    if backup and path.exists():
        keep_first_backup(path)
    replace_file(path, text)
    return True


def backup_path(path):
    """Where a user's file is kept before DDL first writes over it: `<name>.ddl-backup` beside it."""
    return path.with_name(path.name + ".ddl-backup")


def backup_obstacle(path):
    """What stands at the backup name of path when it is not a backup DDL made (a regular file is one):
    "a directory", "a broken link" or "a link"; None when the name is free or holds that backup."""
    copy = backup_path(path)
    if os.path.islink(copy):
        return "a link" if os.path.exists(copy) else "a broken link"
    if os.path.lexists(copy) and not os.path.isfile(copy):
        return "a directory" if os.path.isdir(copy) else "a link"
    return None


def stop_for_backup(path, report):
    """Say, in one line, that the file at path is left as it is because its backup name is taken by
    something that is not a backup; True when that is so."""
    what = backup_obstacle(path)
    if what is None:
        return False
    report.fail(f"stopped: {pretty(backup_path(path))} is {what}, not a backup DDL made; "
                f"{pretty(path)} is unchanged. Once you say so, an agent moves it away and installs again.")
    return True


def keep_first_backup(path):
    """Copy the file at path to its backup before DDL writes over it, once: anything already of that name (a
    backup an earlier run kept, a link) is left as it is, so the backup holds the file as it was before DDL
    first changed it. True when the backup is written now."""
    copy = backup_path(path)
    if os.path.lexists(copy):
        return False
    shutil.copy2(path, copy)
    return True


def later_backups(path):
    """The backups after the first that stand beside path, oldest first: `<name>.ddl-backup-2`, `-3` and so on, whichever
    of them the person deleted. The first backup's name is for the file as it was before DDL first changed it, and none
    of these ever takes it."""
    stem = backup_path(path).name + "-"
    try:
        numbers = [name[len(stem):] for name in os.listdir(path.parent) if name.startswith(stem)]
    except FileNotFoundError:  # any other failure ends the run: the next number would not be known
        return []
    return [path.with_name(stem + str(number)) for number in sorted(
        int(text) for text in numbers if re.fullmatch(r"[1-9][0-9]{0,8}", text) and text != "1")]


def next_backup(path):
    """The name of the next backup after the first: one number above the newest of later_backups, so that their numbers
    are their order."""
    last = later_backups(path)
    number = int(last[-1].name.rpartition("-")[2]) + 1 if last else 2
    return path.with_name(f"{backup_path(path).name}-{number}")


def keep_beside(path, copy, report):
    """Copy the settings file at path to `copy`, a free name beside it, or write an empty object there where path is None:
    None, or why it could not be written."""
    if report.dry_run:
        return None
    made = False
    try:
        data = b"{}\n" if path is None else path.read_bytes()
        # Never over a file that stands there, and the person's alone from its first byte: a setting may hold a secret.
        with open(os.open(copy, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o600), "wb") as out:
            made = True
            out.write(data)
        if path is not None:
            shutil.copystat(path, copy)
        return None
    except OSError as error:
        try:
            if made:
                os.unlink(copy)  # the part that was written
        except OSError:
            pass
        return f"its backup {copy.name} could not be written ({error.strerror or type(error).__name__})"


def keep_return(path, settings, report):
    """Before an install wires DDL again into the settings file at path, which holds `settings`: where the person
    changed it since DDL last came (before_ddl), keep it as it is under the name next_backup gives, an empty object where
    they deleted it, so that uninstall knows what is theirs. The first backup is write_json's and keep_first_backup's.
    None when the install may go on, else why the backup could not be written."""
    if is_wired(settings) or not (os.path.lexists(backup_path(path)) or later_backups(path)) \
            or settings == before_ddl(path)[1]:
        return None
    copy, there = next_backup(path), os.path.isfile(path)
    failed = keep_beside(path if there else None, copy, report)
    if failed:
        return f"{pretty(path)} is unchanged: {failed}"
    report.info(f"{pretty(path)} is kept as it was in {pretty(copy)}: it changed since DDL was last installed there" if there
                else f"{pretty(copy)} says that there was no {pretty(path)} before DDL came back")
    return None


def keep_strangers(path, settings, after, frag, report, installing=False):
    """Before the settings file at path, which holds `settings`, gets `after` or goes: where a hook goes with it that
    this DDL does not write (lost_strangers), keep the file as it is beside it and say so in one line, which names the
    events and never a command's text, since that may hold a secret. The backup gets the next free name of
    next_backup; an install that makes the first backup in this very change keeps that one alone. None when the
    change may go on, else why the backup could not be written: then the caller leaves the file as it is."""
    events = lost_strangers(settings, after, frag)
    if not events:
        return None
    copy = backup_path(path)
    if not installing or os.path.lexists(copy):
        copy = next_backup(path)
    failed = keep_beside(path, copy, report)
    if failed:
        return f"{pretty(path)} is unchanged: {failed}"
    counts = {event: events.count(event) for event in events}
    report.info(f"{pretty(path)} is kept as it was in {pretty(copy)}; removed from it: hooks that name {GATE_MARK} and that "
                "this DDL does not write (yours, or an older DDL's), under "
                + ", ".join(event if count == 1 else f"{event} ({count})" for event, count in counts.items()))
    return None


def replace_file(path, text, follow=True):
    """Give a user's file new content in one step: the text (or bytes) goes to a new file beside it,
    which then takes its place, so a write that fails leaves the old content whole. A link is followed
    (a settings file kept elsewhere stays a link) and an existing file keeps its mode. With
    follow=False a link is not followed: the new file takes the link's place, and what the link
    pointed at is left as it is."""
    # Before anything is touched: text that cannot be written changes nothing.
    data = text if isinstance(text, bytes) else text.encode("utf-8")
    target = pathlib.Path(os.path.realpath(path)) if follow else pathlib.Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    handle, scratch = tempfile.mkstemp(dir=target.parent, prefix=f".{target.name}.", suffix=".ddl-new")
    try:
        with os.fdopen(handle, "wb") as out:
            out.write(data)
        if target.exists() and not target.is_symlink():
            shutil.copymode(target, scratch)
        else:  # mkstemp makes a private file; a new file gets the mode any new file would
            mask = os.umask(0)
            os.umask(mask)
            os.chmod(scratch, 0o666 & ~mask)
        os.replace(scratch, target)
    except BaseException:
        try:
            os.unlink(scratch)
        except OSError:
            pass
        raise


def points_at_ddl(link, rel_source):
    """True when the symlink's target ends with the DDL-relative source path as whole path components
    (any DDL checkout): a target under `…/not-dist/…` does not end with `dist/…` and is the user's.
    The target is read as it is written, with what changes no path left out: a doubled slash, a `.`
    component, a slash at the end. No link is resolved, and `..` stays a component like any other, since
    what it leads to depends on the links before it: a target with `..` before the source's path is
    DDL's, one with `..` inside it is not known to be and is left to the user."""
    try:
        target = link_target(link).replace(os.sep, "/")
    except OSError:
        return False
    wanted = rel_source.split("/")
    return [part for part in target.split("/") if part not in ("", ".")][-len(wanted):] == wanted


def digest(path):
    """The SHA-256 of a file, or of a folder's files with their names; None where one is a link or cannot be read. What
    Python keeps beside a script it ran is no part of it."""
    if not os.path.isdir(path) or os.path.islink(path):
        data = file_bytes(path)
        return None if data is None else hashlib.sha256(data).hexdigest()
    whole = hashlib.sha256()
    try:
        for name in sorted(set(os.listdir(path)) - {"__pycache__"}):
            one = digest(os.path.join(path, name))
            if one is None:
                return None
            whole.update(f"{name}\0{one}\n".encode("utf-8", "surrogateescape"))
    except OSError:
        return None
    return whole.hexdigest()


def copies_made(base):
    """{home-relative path: digest} of what install put under base as a copy, since the system refused a link there."""
    settings, _ = user_settings(base / COPIES)
    return section(settings or {}, "copies")


def note_copies(base, made, report):
    """Keep `made` (copies_made) beside the settings, with the checkout they came from, which a link would name; no file
    where there is none."""
    kept, _ = user_settings(base / COPIES)
    wanted = {"from": str(CHECKOUT), "copies": made} if made else {}
    if (kept or {}) == wanted or report.dry_run:
        return
    if made:
        replace_file(base / COPIES, json.dumps(wanted, indent=2) + "\n", follow=False)
    else:
        (base / COPIES).unlink()


def is_own_copy(path, source, noted):
    """Whether what stands where DDL links is DDL's own copy: one install noted (`noted`, its digest), as install left
    it or already with the content of `source`. One the person made, changed, or added a file to, is theirs."""
    found = None if noted is None or os.path.islink(path) else digest(path)
    return found is not None and found in (noted, digest(source))


def link_or_copy(source, new):
    """A link to `source` at `new`, where nothing stands. Windows lets only an administrator, or somebody who turned its
    Developer Mode on, make one: where the system refuses, a copy. True for a copy."""
    try:
        os.symlink(source, new)
        return False
    except OSError:
        if os.path.isdir(source):
            shutil.copytree(source, new, ignore=shutil.ignore_patterns("__pycache__"))
        else:
            shutil.copy2(source, new)
        return True


def makes_copies():
    """True when this machine makes no links for this person (link_or_copy), tried in a temporary directory."""
    with tempfile.TemporaryDirectory(prefix="ddl-link-") as top:
        try:
            os.symlink(top, os.path.join(top, "link"))
        except OSError:
            return True
    return False


def put_link(source, link):
    """link_or_copy at `link`, in the place of DDL's own link or copy there, which stays until the new one is whole."""
    link.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=link.parent, prefix=".ddl-new-", ignore_cleanup_errors=True) as beside:
        new, old = os.path.join(beside, "new"), os.path.join(beside, "old")
        copied = link_or_copy(source, new)
        if os.path.lexists(link):
            os.replace(link, old)
        try:
            os.replace(new, link)
        except OSError:
            if os.path.lexists(old):
                os.replace(old, link)
            raise
        return copied


def retired_links(base, rt):
    """What DDL once installed under base and installs no more: a link still pointing into a DDL build (a dangling one
    included), and a copy that holds DDL's mark and then what DDL wrote. Any other file of that name is the user's."""
    return [base / rel for rel, (source, wrote) in rt["retired"].items()
            if (points_at_ddl(base / rel, source) if os.path.islink(base / rel) else
                as_ddl_wrote((file_bytes(base / rel, marked=True) or b"").partition(b"\n")[2], wrote))]


def as_ddl_wrote(data, wrote):
    """Whether `data` is a file DDL once installed: it begins with the text `wrote`, or has one of the digests in it."""
    return data.startswith(wrote.encode("utf-8")) if isinstance(wrote, str) else \
        hashlib.sha256(data).hexdigest()[:12] in wrote


def retired_was(path):
    """What a retired file is, for a line that names it."""
    return os.readlink(path) if os.path.islink(path) else "DDL's copy"


def selected_runtimes(args):
    chosen = [k for k in RUNTIMES if getattr(args, k)]
    if chosen:
        return chosen
    found = [k for k, rt in RUNTIMES.items() if os.path.isdir(home() / rt["home"])]
    if not found:
        raise SystemExit("neither ~/.claude nor ~/.codex exists; pass --claude, --codex or --opencode to create one")
    return found


def opencode_part(args):
    """How OpenCode takes part in a user install, doctor, update or uninstall (bin/ddl_opencode.py): "alone", "too" or None.
    By default it does where its configuration folder exists, beside the hosts that have a home there, or alone without one."""
    if args.project:
        return None
    if any(getattr(args, key) for key in RUNTIMES):
        return "too" if args.opencode else None
    if not args.opencode and not opencode.folder().is_dir():
        return None
    return "alone" if args.opencode or not any(os.path.isdir(home() / rt["home"]) for rt in RUNTIMES.values()) else "too"


def hosts_named(args):
    """Every host the command is for, OpenCode among them."""
    part = opencode_part(args)
    return [*(selected_runtimes(args) if part != "alone" else ()), *(("opencode",) if part else ())]


OPENCODE_HELPERS = argparse.Namespace(
    pretty=pretty, leads_to=leads_to, points_at_ddl=points_at_ddl, is_empty_directory=is_empty_directory,
    gate={rel: src for rel, src in RUNTIMES["claude"]["links"].items() if rel.startswith("hooks/")}, optional=OPTIONAL_HOOK_FILES)


def for_opencode(args, report):
    """OpenCode's part of the command; the exit code it alone would give. Alone, it also looks after this clone's
    Git settings for updates. What cannot be read or written in its folder is one line here and stops no other host."""
    before, whole = report.bad, True
    # In a folder apart one version is tried: the links stay on this checkout, where a copy of `main` would replace it.
    source = CHECKOUT if opencode.apart() else link_base()
    try:
        if args.command == "install":
            whole = opencode.install(source, report, OPENCODE_HELPERS)
            if source != link_base():
                report.info(f"{opencode.LABEL} runs DDL from {pretty(source)} there: what changes in that folder "
                            "changes its gate")
        elif args.command == "doctor":
            opencode.doctor(source, report, OPENCODE_HELPERS, asked=args.opencode)
        else:
            opencode.uninstall(report, OPENCODE_HELPERS)
    except OSError as error:
        whole = False
        report.fail(f"{pretty(error.filename or opencode.folder())}: {error.strerror or type(error).__name__} "
                    f"({args.command} for {opencode.LABEL} stopped here)")
    if opencode_part(args) == "alone" and (args.command != "uninstall" or not args.opencode):
        updates.guard(CHECKOUT, args.command, report)
    if args.command != "doctor" and whole and not args.dry_run:
        updates.unfinished(CHECKOUT, ended=["opencode"])  # a file of the person's own that stayed holds no update back
    return 1 if report.bad > before else 0


def ice_copy(rt):
    """The sandbox fragment beside the hook settings is for the user install only."""
    return str(pathlib.PurePosixPath(rt["fragment"]).with_name(pathlib.PurePosixPath(rt["ice"]).name))


LIST_KEPT = 30 * 86400  # seconds an install leaves the list of certificates after it took out the settings that named it


def list_kept(change):
    """Whether the list of certificates stays for now. A running conversation keeps the names of the files its settings gave
    it when it began, and without this one its `gh`, `curl` and `pip` refuse every address."""
    path = change.ca.path
    return change.ca.action == "remove" and (change.changed or time.time() - path.stat().st_mtime < LIST_KEPT)


def list_line(path, since):
    """What is said of the list of certificates that is left over, its days counted from `since`."""
    if time.time() - since >= LIST_KEPT:
        return f"{pretty(path)} is left over from the sandbox settings, and its days are over: the next install takes it out"
    return (f"{pretty(path)} stays for now: conversations that ran before the sandbox settings went still check addresses against "
            f"it; an install after {time.strftime('%Y-%m-%d', time.localtime(since + LIST_KEPT))} takes it out")


def finish_ice(change, report, installing=False):
    """Take out what ice.plan found of the sandbox settings, once the host's own settings are written."""
    path = change.path
    if change.problem:
        report.fail(f"ICE: check {pretty(path)} ({change.problem}; left unchanged)")
        return
    if change.changed and not report.dry_run:
        if change.data is None:
            path.unlink()
        else:
            if path.name == "config.toml":  # the person's own file, as it was before this
                kept = next_backup(path) if os.path.lexists(backup_path(path)) else backup_path(path)
                shutil.copy2(path, kept)
                report.info(f"{pretty(path)} as it was is kept as {pretty(kept)}")
            replace_file(path, change.data, follow=False)
    if installing and not change.problem and list_kept(change):
        if change.changed and not report.dry_run:
            os.utime(change.ca.path)  # its days begin now
        change.ca.action = None
        report.info(list_line(change.ca.path, time.time() if change.changed else change.ca.path.stat().st_mtime))
    gone = [side.path for side in (change.npm, change.ca) if side.action == "remove"]
    gone += [change.receipt] if change.receipt_action else []
    gone += [change.env] if change.opened else []
    for beside in gone:  # the settings named them, so they go last
        if not report.dry_run:
            beside.unlink()
        report.good(f"remove {pretty(beside)}")
    if change.check:
        report.info("ICE: kept, since you set or changed it: " + ", ".join(change.check))
    if change.changed:
        report.good(f"{'remove' if change.data is None else 'update'} {pretty(path)} (sandbox settings of an earlier DDL)")


def doctor_ice(base, source, settings, label, report):
    """Whether sandbox settings an earlier version put in are still there: what install would take out now."""
    left = copy.deepcopy(settings)
    change = ice.plan(base, source, left, "uninstall")
    unread = [line for line in change.check if "may remain" in line]
    if change.problem or unread:
        report.fail(f"ICE: check {pretty(change.path)} ({change.problem or '; '.join(unread)})")
    elif change.changed or left != settings or change.receipt_action or change.npm.action \
            or change.ca.action not in (None, "remove"):
        report.fail(f"{label}: sandbox settings of an earlier DDL are still in force in {pretty(base)} (installing again takes "
                    "them out)")
    else:
        report.good(f"{label}: DDL puts no limit on what an agent does on this machine")
        if change.ca.action:
            report.info(list_line(change.ca.path, change.ca.path.stat().st_mtime))


def forget_clicked(report):
    """Drop the note of the commit that a click installed last (tools/ddl_run.py, setup_base), before what stands here
    changes: the next click then shows its files whole, not as they differ from a commit that is not installed."""
    if not report.dry_run:
        with contextlib.suppress(OSError):
            (grant_store() / "setup" / "installed").unlink()


def cmd_install(args, report):
    if args.project:
        return install_project(args, report)
    keys = selected_runtimes(args)
    python = hook_python()  # the hook commands name this interpreter, not a bare python3
    report.info(f"the hook commands run {python} (Python {version_text(sys.version_info[:3])})")
    # Before any host is changed: a settings file that would change while its backup name is taken by something that
    # is not a backup stops the whole install, so no host is left with new links and its old settings.
    stopped = False
    for key in keys:
        rt = RUNTIMES[key]
        settings_path = home() / rt["home"] / rt["settings"]
        fragment = fragment_for(rt, python)
        settings, problem = user_settings(settings_path)
        if problem or misplaced(settings, fragment):
            continue  # left unmerged below
        merged = merge(settings, fragment)[0]
        change = ice.plan(settings_path.parent, ROOT / rt["ice"], merged, "uninstall")
        if change.problem:
            finish_ice(change, report)
            stopped = True
        if settings_path.exists() and settings_path.read_text(encoding="utf-8") != json.dumps(merged, indent=2, ensure_ascii=False,
                                                                     allow_nan=False) + "\n":
            stopped = stop_for_backup(settings_path, report) or stopped
    if stopped:
        return 1
    forget_clicked(report)
    # Settings files left unmerged and copies whose place may not be looked at: they alone make install exit 1,
    # as other `not OK` lines never did.
    refused, marks = [], []  # marks: the `not OK` lines so far, as each host begins
    if args.follow and not args.dry_run:
        try:
            report.good(f"copy {pretty(kept_copy.make(grant_store() / 'source', args.follow))} of the main of {args.follow} on GitHub")
        except ValueError as problem:
            report.fail(f"no copy of the main of {args.follow} could be made ({problem}); nothing installed")
            return 1
    came_from, dry_copies = link_base(), report.dry_run and makes_copies()
    for key in keys:
        marks.append(report.bad)
        rt = RUNTIMES[key]
        base = home() / rt["home"]
        print(f"== {rt['label']} ({pretty(base)})")
        made = copies_made(base)
        for rel, src in rt["links"].items():
            source = came_from / src
            link = base / rel
            if not source.exists():
                if pathlib.PurePosixPath(rel).name not in OPTIONAL_HOOK_FILES:
                    report.fail(f"{src} missing in {came_from} (run python3 tools/build.py?)")
                elif rel in made and is_own_copy(link, source, made[rel]):
                    if not report.dry_run:
                        link.unlink()
                    del made[rel]
                    report.good(f"remove {pretty(link)} (a copy; this build has no release tag)")
                elif os.path.islink(link) and points_at_ddl(link, src):
                    # An earlier install's: this build has no release tag, and the link would name the old release.
                    old = os.readlink(link)
                    if not report.dry_run:
                        link.unlink()
                    report.good(f"remove {pretty(link)} (was {old}; this build has no release tag)")
                continue
            if os.path.islink(link):
                if leads_to(link, source):
                    report.good(f"link {pretty(link)} (unchanged)")
                    continue
                was = f" (was {os.readlink(link)})"
            elif not os.path.lexists(link):
                was = ""
            elif not is_own_copy(link, source, made.get(rel)):
                report.fail(f"{pretty(link)} exists and is not a symlink; once you say so, an agent moves it away and installs again")
                continue
            elif digest(link) == digest(source):
                made[rel] = digest(link)
                report.good(f"copy {pretty(link)} (unchanged)")
                continue
            else:
                was = " (updated)"
            made.pop(rel, None)
            if dry_copies or not report.dry_run and put_link(source, link):
                made[rel] = digest(source if dry_copies else link)
                note_copies(base, made, report)  # at once: an install that stops further on knows it as DDL's
                report.good(f"copy {pretty(link)} from {source}{was}")
            else:
                report.good(f"link {pretty(link)} -> {source}{was}")
        note_copies(base, made, report)
        if made:
            report.info(f"no links can be made here: {pretty(base)} holds copies, which each install and update renews")
        for rel, (src, _) in rt["copies"].items():
            source = ROOT / src
            path = base / rel
            wanted = file_bytes(source)
            if wanted is None:
                report.fail(f"{src} missing in {ROOT} (run python3 tools/build.py?)")
                continue
            wanted = COPY_MARK + b"\n" + wanted
            state, found = installed_copy(path)
            name = placed(path)  # a copy written behind a linked directory is named where it really is
            if state == "unseen":
                report.fail(f"{name} cannot be looked at ({found}); copy not written")
                refused.append(key)
            elif state == "other":  # the user's: a file without the marker line, one that cannot be read, a directory
                report.fail(f"{name} exists and is not DDL's copy; once you say so, an agent moves it away and installs again")
            elif state == "marked" and found == wanted:
                report.good(f"copy {name} (unchanged)")
            else:
                if not report.dry_run:
                    replace_file(path, wanted, follow=False)  # a link is replaced, never written through
                was = {"absent": "", "link": f" (was a link to {found})", "marked": " (updated)"}[state]
                report.good(f"copy {name} from {source}{was}")
        for link in retired_links(base, rt):
            old = retired_was(link)
            if not report.dry_run:
                link.unlink()
                if is_empty_directory(link.parent):
                    link.parent.rmdir()
            report.good(f"remove {pretty(link)} (was {old}; DDL no longer installs it)")
        settings_path = base / rt["settings"]
        fragment = fragment_for(rt, python)
        settings, problem = user_settings(settings_path)
        problem = problem or misplaced(settings, fragment)
        if problem:  # the file is the user's: what cannot be merged into safely is left exactly as it is
            report.fail(f"{pretty(settings_path)} is {problem}; fragment not merged")
            refused.append(key)
            continue
        merged, notes = merge(settings, fragment)
        change = ice.plan(base, ROOT / rt["ice"], merged, "uninstall")
        if change.problem:
            finish_ice(change, report)
            refused.append(key)
            continue
        if settings_path.exists() and settings_path.read_text(encoding="utf-8") != (
                json.dumps(merged, indent=2, ensure_ascii=False, allow_nan=False) + "\n") and stop_for_backup(settings_path, report):
            refused.append(key)
            continue
        unkept = keep_strangers(settings_path, settings, merged, fragment, report, installing=True) \
            or keep_return(settings_path, settings, report)
        if unkept:
            report.fail(f"{unkept}; fragment not merged")
            refused.append(key)
            continue
        changed = write_json(settings_path, merged, report)
        report.good(f"merge {pretty(settings_path)} ({'updated' if changed else 'unchanged'})")
        finish_ice(change, report, installing=True)
        for n in notes:
            report.info(n)
        shared = [f"{part}.{name}" for part in ("env", "attribution") for name, value in fragment.get(part, {}).items()
                  if merged[part][name] == value]  # a value of the person's own was kept and is not DDL's doing
        if "statusLine" in fragment and usage_parts(merged.get("statusLine")):
            shared.append("statusLine")
        if shared:
            report.info(f"settings in {pretty(settings_path)} that reach every project, also one without DDL: "
                        + ", ".join(f"{name} ({EVERY_PROJECT.get(name, 'set by DDL')})" for name in shared))
        if key == "codex" and changed and ddl_groups(settings) != ddl_groups(merged):
            # Codex keeps a trust per hook; a hook of DDL's that changed is no longer trusted, and `codex exec`
            # skips such a hook without asking (tools/fixtures/rulings/codex-hook-trust.md).
            report.info("Codex: this install would change the DDL hooks: Codex asks about them when it is "
                        "opened next, and choosing Trust there turns them on" if report.dry_run else
                        "Codex: the DDL hooks changed: Codex asks about them when it is opened next; choose Trust there. Until then "
                        "`codex exec` (a runner's workers, a resumed peer) runs without the gate")
    marks.append(report.bad)
    if "codex" in keys:
        if f"agents.{THREADS_KEY}" not in toml_scalars(read_text(home() / ".codex/config.toml")):
            report.info(f"SWARM runs up to {THREADS} agents at once in Codex when ~/.codex/config.toml allows it: an agent shows "
                        "the line and you click (`ddl_gate.py setup threads`, on a Mac)")
    updates.guard(CHECKOUT, "install", report)
    report.info("DDL puts no limit on what an agent does on this machine: where the host or a setting of yours does not stop it, "
                "what it runs works with your rights, reads what you can read and connects anywhere")
    report.info(f"to take DDL out: {uninstall_command(*(f'--{key}' for key in hosts_named(args)))}")
    if not args.dry_run:
        # A host with a `not OK` line of its own is not installed to its end: the update word goes on with it.
        updates.unfinished(CHECKOUT, ended=[key for key, before, after in zip(keys, marks, marks[1:]) if before == after])
    if refused:
        return 1
    say_what_next(keys, report)
    return 0


def cmd_update(args, report):
    """The new version's own install runs last, in a process of its own, once the update was found to go on from here."""
    if args.dry_run:
        report.info("update has no dry run: it says what it found and changes nothing it refuses")
        return 1
    came = updates.take_in(ROOT, ddl_release(), hosts_named(args))
    if not came:
        return 0 if came is False else 1
    return subprocess.run([sys.executable, "-I", str(ROOT / "bin/ddl_setup.py"), "install",
                           *(f"--{key}" for key in (*RUNTIMES, "opencode") if getattr(args, key))]).returncode


# The change of the person's own settings that has a click, `ddl_gate.py setup threads` (tools/ddl_run.py): this one, and no
# other key. SWARM's cap of threads, the same number as hosts/codex/config.toml gives a project.
THREADS_KEY, THREADS = "max_concurrent_threads_per_session", 5


def setting_change(step, base):
    """What the click `step` changes, read and not written: {"path", "now" (the file's bytes, None without one), "then",
    "backup" (where the file is first kept as it is, None when it is not)}. None when the file says so already. ValueError,
    which quotes nothing of the file, when no change of a few lines does it."""
    path = base / "config.toml"
    try:
        now = path.read_bytes()
        text = now.decode("utf-8")
    except FileNotFoundError:
        now, text = None, ""
    except (OSError, UnicodeDecodeError) as error:
        raise ValueError(f"{pretty(path)} cannot be read ({type(error).__name__})") from None
    then = with_threads(text, pretty(path))
    if then and now is not None and backup_obstacle(path):
        raise ValueError(f"{pretty(backup_path(path))} is {backup_obstacle(path)}, not a backup DDL made")
    return then and {"path": path, "now": now, "then": then.encode("utf-8"),
                     "backup": None if now is None or os.path.lexists(backup_path(path)) else backup_path(path)}


def with_threads(text, name):
    """Codex's settings `text` with SWARM's cap of threads in it, one line more or changed; None when it is there already.
    ValueError when `name`, the file, cannot take it so: what a line is part of is TOML's to say, so each way is tried and
    the first one kept that leaves every other value as it was."""
    import tomllib
    try:
        have = tomllib.loads(text)
        wanted = dict(have, agents=dict(have.get("agents", {}), **{THREADS_KEY: THREADS}))
    except (ValueError, TypeError, RecursionError):
        raise ValueError(f"{name} is no TOML that can be read") from None
    if wanted == have:
        return None
    end = "\r\n" if "\r\n" in text else "\n"
    line, lines = f"{THREADS_KEY} = {THREADS}{end}", text.splitlines(keepends=True)
    ways = [[*lines[:at], re.sub(r"=\s*[0-9_]+", f"= {THREADS}", one, count=1), *lines[at + 1:]]
            for at, one in enumerate(lines) if THREADS_KEY in one]
    ways += [[*lines[:at], one if one.endswith("\n") else one + end, line, *lines[at + 1:]]
             for at, one in enumerate(lines) if one.split("#")[0].strip() == "[agents]"]
    ways.append([text, "" if not text or text.endswith("\n") else end, end if text else "", "[agents]" + end, line])
    for way in map("".join, ways):
        try:
            if tomllib.loads(way) == wanted:
                return way
        except (ValueError, RecursionError):
            pass
    raise ValueError(f"{name} writes `agents` in a form that takes no line more")


def write_setting(change):
    """Write a setting_change that the person clicked on."""
    if change["backup"] is not None:
        keep_first_backup(change["path"])
    replace_file(change["path"], change["then"])


# The first sentence that says what DDL is, word for word as the instruction files' template (hosts/<host>/guidance.md).
WHAT_DDL_IS = "Design-Doc Loop (DDL) is a way for people and AI to shape a better experience together."


def say_what_next(keys, report, project=None):
    """The last lines of an install that went through: what DDL is, then for each host what to type next, in the project
    directory it was installed into or in any project. A dry run installed nothing and says neither, nor does an install
    that printed a not OK line: a skill or the gate may be missing."""
    if report.dry_run or report.bad:
        return
    print(f"\n{WHAT_DDL_IS}")
    for key in keys:
        print(visible(f"Next: open {project or 'your project'} in {RUNTIMES[key]['label']} and type {RUNTIMES[key]['start']}"))


def checkout_command(script, *options):
    """A command of this checkout's bin/, quoted for the shell."""
    return " ".join(["bash", *(shlex.quote(word) for word in (str(CHECKOUT / "bin" / script), *options))])


def uninstall_command(*options):
    """The command that takes DDL out with this checkout, quoted for the shell."""
    return checkout_command("uninstall.sh", *options)


def install_project(args, report):
    dest = pathlib.Path(args.project).resolve()
    if not dest.is_dir():
        raise SystemExit(visible(f"{dest}: not a directory"))
    chosen = [k for k in RUNTIMES if getattr(args, k)] or list(RUNTIMES)
    # Before any file is copied: a backup name taken by something that is not a backup stops the whole copy.
    stopped = False
    for key in chosen:
        rt = RUNTIMES[key]
        src = ROOT / rt["project_src"]
        target = (dest / rt["project_dst"]).resolve()
        for path in sorted(p for p in src.rglob("*") if p.is_file() and p != ROOT / ice_copy(rt)):
            rel = path.relative_to(src)
            out = target / rel
            if rel.name == rt["instruction"] and rel.parent == pathlib.Path(".") and out.exists():
                continue
            if out.exists() and out.read_bytes() != path.read_bytes():
                stopped = stop_for_backup(out, report) or stopped
            if f"{rt['project_src']}/{rel.as_posix()}" == rt["fragment"]:
                settings, problem = user_settings(out)
                problem = problem or misplaced(settings, json.loads(read_text(path)))
                if problem:
                    report.fail(f"{out} is {problem}; nothing is copied into this project")
                    stopped = True
    if stopped:
        return 1
    refused = 0  # settings files left as they are, since their backup could not be written
    for key in chosen:
        rt = RUNTIMES[key]
        src = ROOT / rt["project_src"]
        target = (dest / rt["project_dst"]).resolve()
        print(visible(f"== {rt['label']} -> {target}"))
        for path in sorted(p for p in src.rglob("*") if p.is_file() and p != ROOT / ice_copy(rt)):
            rel = path.relative_to(src)
            out = target / rel
            if rel.name == rt["instruction"] and rel.parent == pathlib.Path(".") and out.exists():
                report.info(f"keep {out} (exists)")
                continue
            if out.exists() and out.read_bytes() == path.read_bytes():
                report.good(f"copy {out} (unchanged)")
                continue
            kept = backup_path(out)
            earlier = os.path.lexists(kept)  # before anything of this run is kept there
            if f"{rt['project_src']}/{rel.as_posix()}" == rt["fragment"]:
                fragment, settings = json.loads(read_text(path)), user_settings(out)[0]
                theirs = set(unmerge(settings, fragment)) - FRAGMENT_WORDS  # the person's entries: as in a home, only DDL's change
                merged, notes = merge(settings, fragment) if theirs else (fragment, [])
                unkept = keep_strangers(out, settings, merged, fragment, report, installing=True) \
                    or keep_return(out, settings, report)
                if unkept:
                    report.fail(f"{unkept}; fragment not merged")
                    refused += 1
                    continue
                if theirs:
                    changed = write_json(out, merged, report)
                    report.good(f"merge {out} ({'updated' if changed else 'unchanged'}: what is not DDL's stays)")
                    for note in notes:
                        report.info(note)
                    continue
            was = ""
            if out.exists():  # the project's own file, or an older copy: its content is kept once before it is replaced
                was = (f" (old file replaced; the earlier backup {kept.name} stays as it is)" if earlier
                       else f" (old file backed up as {kept.name})")
                if not report.dry_run:
                    keep_first_backup(out)
            if not report.dry_run:
                out.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(path, out)
            report.good(f"copy {out}{was}")
        # An older copy carried the host implementations as files under the protocol skill; the generated
        # skill folds them into the entry and the operations, so the stale directory would shadow nothing
        # but confuse a reader.
        for stale in sorted(target.glob("**/ddl-protocol/hosts")):
            if stale.is_dir():
                if not report.dry_run:
                    shutil.rmtree(stale)
                report.good(f"remove {stale} (stale implementations, now folded into the skill)")
        # A retired file an earlier copy left: removed only when it is as DDL wrote it.
        for source, wrote in rt["retired"].values():
            old = target / pathlib.PurePosixPath(source).relative_to(rt["project_src"])
            if as_ddl_wrote(file_bytes(old) or b"", wrote):
                if not report.dry_run:
                    old.unlink()
                    if is_empty_directory(old.parent):
                        old.parent.rmdir()
                report.good(f"remove {old} (DDL no longer installs it)")
    report.info("project copy done: the hook commands use $CLAUDE_PROJECT_DIR / the repository root; "
                "trust the folder (Claude Code) or the project and its hooks (Codex)")
    report.info(f"to take DDL out: {uninstall_command('--project', str(dest), *(f'--{key}' for key in chosen))}")
    say_what_next(chosen, report, dest)
    return 1 if refused else 0


def git_bash():
    """The bash Claude Code starts hooks with on Windows: the one its own setting names, else Git's, never WSL's."""
    git = shutil.which("git")
    beside = [folder / "bin" / "bash.exe" for folder in pathlib.Path(os.path.realpath(git)).parents] if git else []
    return os.environ.get("CLAUDE_CODE_GIT_BASH_PATH") or next((str(path) for path in beside if path.is_file()), "bash")


def configured_hook_outputs(settings, event, payload, env, cwd):
    """Run only matching DDL hooks from the saved configuration; never run the payload's tool.

    An empty output is a normal continuation, not an explicit permission grant. Keeping dispatch
    here means doctor checks the installed matcher and command as well as the gate itself.
    """
    outputs, count = [], 0
    match_value = payload.get("tool_name", "") if event == "PreToolUse" else payload.get("source", "")
    for group in section(section(settings, "hooks"), event, list):
        if not is_ddl_group(group):
            continue
        matcher = group.get("matcher")
        if matcher not in (None, "", "*") and not re.search(matcher, match_value):
            continue
        for hook in group["hooks"]:
            command = started_command(hook) if isinstance(hook, dict) else ""
            if not isinstance(command, str) or GATE_MARK not in command:
                continue
            count += 1
            given = hook.get("timeout")
            # The system's shell; on Windows that is what Codex starts, and Claude Code starts Git Bash.
            bash = ice.WINDOWS and "commandWindows" not in hook
            proc = subprocess.run([git_bash(), "-c", command] if bash else command, shell=not bash,
                                  input=json.dumps(payload), capture_output=True, encoding="utf-8", errors="replace",
                                  cwd=cwd, env=env,
                                  timeout=given if type(given) is int and given > 0 else PROBE_SECONDS)
            if proc.returncode != 0 or proc.stderr:
                raise ValueError(f"configured {event} hook failed: {proc.stderr.strip() or proc.returncode}")
            if proc.stdout.strip():
                output = json.loads(proc.stdout)
                if not isinstance(output, dict):
                    raise ValueError(f"configured {event} hook returned a non-object")
                outputs.append(output)
    if not count:
        raise ValueError(f"no configured DDL {event} hook matched {match_value!r}")
    return outputs


# A probe runs the installed hook with its real deadline, so on a busy machine it may get no decision: the gate says
# that its time was up (its own texts, ddl_gate_core.LATE_REFUSED and LATE_UNDONE), or the hook takes longer than a host
# gives it. That says nothing of the wiring, so the same probe is sent again (probe_outputs).
LATE_REFUSED = "DDL: the gate ran out of time before it could check this call: nothing ran, send the same call again."
LATE_UNDONE = "DDL gate: out of time; what this step would have noted or told is left out."
NOT_CHECKED = "not checked"  # how doctor's line begins that says so
PROBE_SECONDS = 10  # what a host gives most hooks, and doctor one whose `timeout` the settings do not say
PROBE_TRIES = 3  # how often one probe is sent, at most
PROBE_AGAIN_SECONDS = 60  # what all the tries after a probe's first may take in one doctor, together


def out_of_time(output):
    """True for a hook's output that says only that the gate's time was up: its refusal of the call for that (whatever
    advice follows it) or its notice at any other event."""
    if not isinstance(output, dict):
        return False
    specific = output.get("hookSpecificOutput")
    if not isinstance(specific, dict):
        return output == {"systemMessage": LATE_UNDONE}
    return specific.get("permissionDecision") == "deny" \
        and str(specific.get("permissionDecisionReason", "")).startswith(LATE_REFUSED)


def probe_outputs(report, settings, event, payload, env, cwd):
    """configured_hook_outputs, sent again while the probe's time ran out (PROBE_TRIES), as far as the seconds doctor
    has left for that go (`report.again`, PROBE_AGAIN_SECONDS). Any other answer is returned at once, right or wrong.
    Without one, ValueError with what doctor says of the probe: it was not checked."""
    for tries in range(1, PROBE_TRIES + 1):
        begun = time.monotonic()
        try:
            outputs = configured_hook_outputs(settings, event, payload, env, cwd)
        except subprocess.TimeoutExpired:
            outputs = None
        if tries > 1:
            report.again -= time.monotonic() - begun
        if outputs is not None and not (outputs and all(out_of_time(output) for output in outputs)):
            return outputs
        if report.again < PROBE_SECONDS:
            break
    raise ValueError(f"{NOT_CHECKED}: the machine was too busy, {tries} {'try' if tries == 1 else 'tries'} ran out of time; "
                     "a run on a quieter machine tells")


PROBE_GRANT = "R-d0c7d0c7d0c7d0c7"  # the report ID of the mandate the Claude probe writes into its temporary store
PROJECT_KEY_LENGTH = 16  # the gate's own (ddl_gate_core.PROJECT_KEY_LENGTH): hex digits of the root's SHA-256


def probe_grant(store, project, host):
    """Record one active mandate for `project` in `store` as the gate keeps it, `<store>/<project key>/grants/<id>.json`
    (only its owner can enter): an edit of `src/**`, expiring in an hour. The store is the probe's own."""
    root = os.path.realpath(project)
    key = hashlib.sha256(root.encode("utf-8", "surrogateescape")).hexdigest()[:PROJECT_KEY_LENGTH]
    stamp = lambda seconds: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(seconds))  # noqa: E731
    now = time.time()
    record = {"id": PROBE_GRANT, "projectKey": key, "root": root,
              "grant": {"paths": ["src/**"], "commands": [], "machines": [], "handover": [],
                        "budget": {"minutes": 60, "fixAttempts": 0}, "expires": stamp(now + 3600)},
              "approvedAt": stamp(now), "session": "doctor", "host": host}
    directory = pathlib.Path(store)
    for part in ("", key, "grants"):
        directory = directory / part if part else directory
        directory.mkdir(mode=0o700, exist_ok=True)
    fd = os.open(directory / (PROBE_GRANT + ".json"), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(record) + "\n")


def doctor_git_hooks(key, base, settings, report):
    """Probe through the installed hooks that an unapproved commit or push is denied and, on Claude, that an edit
    inside a mandate recorded in the probe's own store is allowed; execute no payload command."""
    with tempfile.TemporaryDirectory(prefix="ddl-doctor-hooks-") as tmp:
        isolated = pathlib.Path(tmp)
        hooks = isolated / RUNTIMES[key]["home"] / "hooks"
        hooks.mkdir(parents=True)
        for name in GATE_FILES:  # as installed: the entry and the modules beside it
            link_or_copy(base / "hooks" / name, hooks / name)
        # The gate acts only in a DDL project: one below the temporary home with the marker line.
        project = isolated / "project"
        project.mkdir()
        (project / "CLAUDE.md").write_text("→ DDL-PROTOCOL\n", encoding="utf-8")
        # The probes never reach the durable mandate store: state and mandates both stay in the temporary home.
        env = dict(os.environ, HOME=str(isolated), USERPROFILE=str(isolated), CODEX_HOME=str(isolated / ".codex"),
                   CLAUDE_PROJECT_DIR=str(isolated), DDL_GATE_STATE_DIR=str(isolated / "state"),
                   DDL_GATE_GRANT_DIR=str(isolated / "grants"))
        transcript = isolated / "open.jsonl"
        if key == "claude":
            records = [{"type": "user", "message": {"role": "user", "content": "Continue."},
                        "origin": {"kind": "human"}, "turnOrigin": "human", "promptSource": "typed"}]
        else:
            records = [{"type": "event_msg", "payload": {"type": "task_started", "turn_id": "doctor"}},
                       {"type": "response_item", "payload": {"type": "message", "role": "user",
                         "content": [{"type": "input_text", "text": "Continue."}]}}]
        transcript.write_text("".join(json.dumps(record) + "\n" for record in records))
        probes = [("git commit --cleanup=verbatim -m doctor", str(transcript), "default"),
                  ("git push origin main", str(transcript), "default"),
                  ("git push origin main", None, "default"),
                  ("git push origin main", str(transcript), "bypassPermissions")]
        if key == "codex":
            probes += [("git -C /tmp push", str(transcript), "default"), ("git -C /tmp push", None, "default")]
        for index, (command, record, mode) in enumerate(probes):
            payload = {"session_id": f"doctor-{index}", "turn_id": "doctor", "transcript_path": record,
                       "cwd": str(project), "hook_event_name": "PreToolUse", "permission_mode": mode,
                       "tool_name": "Bash", "tool_input": {"command": command}}
            name = (f"{RUNTIMES[key]['label']} installed PreToolUse: {command} "
                    f"({'OPEN' if record else 'null'} transcript, {mode})")
            try:
                outputs = probe_outputs(report, settings, "PreToolUse", payload, env, project)
                decisions = [specific.get("permissionDecision") if isinstance(specific, dict) else None
                             for specific in (out.get("hookSpecificOutput") for out in outputs)]
                valid = decisions == ["deny"] and all("DDL Git review:" in out.get("hookSpecificOutput", {}).get(
                    "permissionDecisionReason", "") for out in outputs)
                outcome = "deny (independent Git review)"
                (report.good if valid else report.fail)(f"{name} -> {outcome if valid else repr(outputs)}")
            except (OSError, ValueError, TypeError, re.error, subprocess.TimeoutExpired) as exc:
                report.fail(f"{name} -> {exc}")  # not OK too when no try got an answer: nobody saw that it holds
        if key != "claude":  # Codex answers allow only through PermissionRequest; its PreToolUse never allows
            return
        # An edit inside a mandate: the mandate is recorded in the probe's store, after the deny probes ran without one.
        (project / "src").mkdir()
        target = project / "src/doctor.txt"
        target.write_text("a\n", encoding="utf-8")
        name = (f"{RUNTIMES[key]['label']} installed PreToolUse: Edit src/doctor.txt inside mandate {PROBE_GRANT} "
                "(OPEN transcript, default)")
        # The session that asked for the mandate (its record's `session`): a mandate reaches its asker and its Run's members.
        payload = {"session_id": "doctor", "turn_id": "doctor", "transcript_path": str(transcript),
                   "cwd": str(project), "hook_event_name": "PreToolUse", "permission_mode": "default",
                   "tool_name": "Edit", "tool_input": {"file_path": str(target), "old_string": "a", "new_string": "b"}}
        try:
            probe_grant(env["DDL_GATE_GRANT_DIR"], project, key)
            outputs = probe_outputs(report, settings, "PreToolUse", payload, env, project)
            specific = [out.get("hookSpecificOutput") for out in outputs]
            valid = (len(specific) == 1 and isinstance(specific[0], dict)
                     and specific[0].get("permissionDecision") == "allow"
                     and str(specific[0].get("permissionDecisionReason", "")).startswith(f"DDL: inside grant {PROBE_GRANT}"))
            outcome = "allow (inside the mandate)"
            (report.good if valid else report.fail)(f"{name} -> {outcome if valid else repr(outputs)}")
        except (OSError, ValueError, TypeError, re.error, subprocess.TimeoutExpired) as exc:
            report.fail(f"{name} -> {exc}")


def doctor_retired(rt, base, report):
    """A link or copy DDL once installed and installs no more (retired_links) is not OK until install removes it. A file
    of that name that is not DDL's is named."""
    found = retired_links(base, rt)
    for link in found:
        report.fail(f"{pretty(link)} -> {retired_was(link)}: DDL no longer installs it (run install to remove it)")
    for rel in rt["retired"]:
        link = base / rel
        if link in found:
            continue
        if os.path.lexists(link):
            report.info(f"{pretty(link)} is not DDL's; left in place")
        else:
            report.good(f"{pretty(link)} absent (DDL no longer installs it)")


# The exit audit. It reads each allowing rule as text, classifies the commands the rule spells out,
# and runs nothing. A printed line names a rule by its position and by words from the lists below,
# never by the rule's own text: a rule may carry a token, a password or a credential URL.
#
# How the last command of a rule ends decides what it can still become.
CLOSED, OPEN, INSIDE = 0, 1, 2  # spelled out in full; more words may follow; the last word itself is unfinished

SHELLS = frozenset("bash sh zsh fish dash ksh".split())
SHELL_VALUE_OPTIONS = frozenset(["-o", "+o", "-O", "+O", "--rcfile", "--init-file"])
CODE_FLAG = re.compile(r"-[A-Za-z]*c[A-Za-z]*|--command")
# The options of a runner (`npx`, `uv run`, `npm exec`) whose value is the next word.
RUNNER_VALUE_OPTIONS = frozenset(
    "-p --package --from --with --with-editable --with-requirements --python --spec --index --index-url "
    "--extra-index-url --env-file --directory --project --config-file --cache-dir --pip-args -w --workspace "
    "--filter -C --dir --cwd --venv --extra --group --only-group --no-group".split())
# A wrapper runs the command spelled after its own options. Each one maps to the options whose value
# is the next word: without them `sudo -u root git push` would read `root` as the program.
WRAPPERS = {name: frozenset(options.split()) for name, options in {
    "env": "-u --unset -C --chdir -P -a --argv0",
    "sudo": "-u --user -g --group -h --host -p --prompt -C --close-from -D --chdir -R --chroot -r --role "
            "-t --type -T --command-timeout -U --other-user",
    "doas": "-u -C",
    "timeout": "-s --signal -k --kill-after",
    "gtimeout": "-s --signal -k --kill-after",
    "xargs": "-I -n -P -L -s -E -d -a -J -R -S --max-args --max-procs --max-lines --max-chars --delimiter --arg-file",
    "parallel": "-j --jobs -a --arg-file -N -n --max-args -L -S --sshlogin -I -d --delimiter -E --colsep -C "
                "--results --joblog --timeout --delay --retries --halt --tmpdir --tagstring --env --workdir --wd",
    "nice": "-n --adjustment",
    "stdbuf": "-i --input -o --output -e --error",
    "time": "-f --format -o --output",
    "exec": "-a",
    "watch": "-n --interval -q --equexit",
    "nohup": "", "setsid": "", "command": "", "busybox": "", "eval": "", "su": "",
}.items()}
# A package runner fetches or finds a program and runs it with the words that follow.
WRAPPERS.update({name: RUNNER_VALUE_OPTIONS for name in ("npx", "uvx", "bunx")})
WRAPPER_ARGUMENTS = {"timeout": 1, "gtimeout": 1}       # words of its own before the command: the duration
TEXT_WRAPPERS = frozenset(["eval", "watch", "parallel"])  # these hand their words to a shell as one text
APPENDING = frozenset(["xargs", "parallel"])             # these add arguments from their input
# The same for a package manager's runner form: the command follows the form's words and options.
RUNNER_FORMS = {"pipx": ("run",), "uv": ("run", "tool run"), "npm": ("exec", "x"), "pnpm": ("exec", "dlx"),
                "yarn": ("dlx", "exec"), "poetry": ("run",), "pdm": ("run",), "hatch": ("run",), "bundle": ("exec",),
                "bun": ("x",)}
# An interpreter runs the script, module or code a rule names; the options listed take a value that is none of those.
INTERPRETERS = {name: frozenset(options.split()) for name, options in {
    "python": "-X -W --check-hash-based-pycs",
    "python3": "-X -W --check-hash-based-pycs",
    "node": "-r --require --import --loader --experimental-loader -C --conditions --env-file",
    "deno": "-c --config --import-map --cert --location --seed -L --log-level",
    "bun": "-r --preload --cwd -c --config --env-file --define -d --loader -l",
    "ruby": "-I -r -C -E",
    "perl": "-I",
    "php": "-d --define -c --php-ini -z --zend-extension -t --docroot -S --server",
    "lua": "-l",
    "osascript": "-l -s",
    "pwsh": "-executionpolicy -ep -ex -workingdirectory -wd -configurationname -settingsfile -settings "
            "-windowstyle -inputformat -outputformat -custompipename",
}.items()}
SUBCOMMANDS = {"deno": ("run", "eval"), "bun": ("run",)}  # after these the script or code is still to come
# `python3.12` is read as `python`. The pattern is closed: no part of a rule gets into a line through it.
PYTHON = re.compile(r"python(?:[0-9](?:\.[0-9]{1,2})?)?")
INLINE = re.compile(r"-[A-Za-z]*[cemr]|--eval|--print|eval|-command|-encodedcommand|-commandwithargs")
TRANSFERS = frozenset("rsync scp sftp ssh rclone nc ncat socat ftp curl wget".split())
# Asked for its version or its help, a program runs nothing else. The long flags mean that everywhere
# (a program without them stops with an error); `-V` and `-h` only for the programs named here
# (`rsync -h` and `sudo -h host` mean something else).
INQUIRIES = frozenset(["--version", "--help"])
SHORT_VERSION = frozenset("python python3 curl wget ssh rsync rclone socat sudo perl".split())
SHORT_HELP = frozenset("python python3 node perl ruby php deno bun curl wget rclone socat git gh glab npm pnpm yarn "
                       "cargo uv poetry gem twine docker podman".split())
GIT_EXITS = frozenset("push merge cherry-pick revert reset rebase pull checkout switch send-email".split())
GIT_PAIRS = {"lfs": "push", "subtree": "push"}
GIT_VALUE_OPTIONS = frozenset(["-C", "-c", "--git-dir", "--work-tree", "--namespace"])
FORGES = frozenset(["gh", "glab"])
FORGE_READS = frozenset("view list status diff checks watch search help version".split())
FORGE_VALUE_OPTIONS = frozenset(["-R", "--repo"])
# The forge words a line may show; any other word of a forge command is printed as `…`.
FORGE_WORDS = frozenset(
    "api pr mr issue release repo workflow run ci gist secret variable auth browse codespace cache label project "
    "ruleset extension alias config snippet schedule deploy-key ssh-key gpg-key create merge close reopen edit "
    "update comment note review ready delete sync fork clone rename archive unarchive transfer upload download "
    "rerun retry cancel enable disable set remove add lock unlock pin unpin develop login logout refresh checkout "
    "approve revoke rebase push publish trigger".split())
PUBLISHES = {"npm": "publish", "pnpm": "publish", "yarn": "publish", "bun": "publish", "cargo": "publish",
             "uv": "publish", "poetry": "publish", "gem": "push", "twine": "upload", "docker": "push", "podman": "push"}
PUBLISH_GROUPS = {"yarn": ("npm",), "docker": ("image", "manifest", "compose"), "podman": ("image", "manifest")}
PUBLISH_VALUE_OPTIONS = frozenset("--prefix -w --workspace --filter -F -C --cwd --dir --directory -P --project "
                                  "--context -H --host --config --log-level --registry --userconfig".split())
RUNNER_GLOBALS = PUBLISH_VALUE_OPTIONS | RUNNER_VALUE_OPTIONS  # the options before a runner form whose value is the next word
AUDITED = sorted(set(WRAPPERS) | SHELLS | set(INTERPRETERS) | TRANSFERS | FORGES | set(PUBLISHES) | set(RUNNER_FORMS) | {"git"})
ASSIGNMENT = re.compile(r"[^\W\d]\w*(?:\[[^\]]*\])?\+?=")
VARIABLE = re.compile(r"(?:[A-Za-z_][A-Za-z0-9_]{0,39}|…)=…")
SHELL_BREAKS = ";&|()`\n"
SHELL_KEYWORDS = frozenset(["if", "then", "elif", "else", "while", "until", "do", "!", "{"])
HERE = "\0<<"  # stands in a command's words for a here-document; the word after it is the body
HERE_ENDS = " \t\r\n;&|()<>`"
UNCLOSED = "whose quoting does not close"
UNENDED = "whose here-document does not end"
NESTED = "that nests commands deeper than the audit follows"
UNNAMED = "whose program is a variable"
TOO_LONG = "that is longer than the audit reads"
TOO_MANY = "that spells more wildcard programs than the audit follows"
REASONS = frozenset([UNCLOSED, UNENDED, NESTED, UNNAMED, TOO_LONG, TOO_MANY])
EVERY_PROGRAM = "passes every program of a directory unasked"
SYSTEM_PARENTS = frozenset(["/usr", "/usr/local", "/opt", "/opt/homebrew", "~", "$HOME"])  # the program directories lie below
OWN_WORDS = (frozenset(AUDITED) | GIT_EXITS | FORGE_WORDS | set(GIT_PAIRS) | set(GIT_PAIRS.values()) | set(PUBLISHES.values())
             | {word for forms in RUNNER_FORMS.values() for form in forms for word in form.split()}
             | {"(any", "subcommand)", "*", "…", "bin", "sbin"})
# One rule must cost little whatever it spells: a wildcard program stands for every listed name, and
# scripts nest in scripts. These bound the work; a rule beyond them is reported as not audited.
RULE_LIMIT = 4000     # characters of one rule
NESTING_LIMIT = 8     # commands inside commands
WILDCARD_COST = 4     # levels of that nesting a wildcard program uses up
WILDCARD_LIMIT = 8    # wildcard programs in one rule
PATTERN_LIMIT = 256   # alternatives of one Codex pattern


class Reading:
    """What reading one rule has found and cost so far. The same words reached twice (through two
    names a wildcard may stand for) are classified once, and wildcard programs are counted."""

    def __init__(self):
        self.known = {}
        self.wildcards = 0


def pieces(word):
    """The texts between the wildcards of a rule's word. A run of wildcards counts as one: the pieces
    between them are then no more than the word's letters, however many wildcards it spells."""
    return (re.sub(r"\*+", "*", word) if "**" in word else word).split("*")


def fits(word, name, open_end=False, parts=None):
    """True when a rule's word can stand for name: `*` inside the word matches anything, and with an
    open end (the rule stops inside the word) the word may be only the beginning of name. parts are
    the word's pieces, for a caller that tries one word against many names."""
    first, *middle = parts or pieces(word)
    if not name.startswith(first):
        return False
    if not middle:
        return open_end or name == first
    position = len(first)
    for piece in middle[:-1]:  # leftmost match of each piece: linear, whatever the rule spells
        position = name.find(piece, position) + len(piece)
        if position < len(piece):
            return False
    if open_end:
        return name.find(middle[-1], position) >= 0
    return len(name) - len(middle[-1]) >= position and name.endswith(middle[-1])


def positionals(words, value_options=()):
    """(index, word) of each word that is not an option, one at a time; the word after an option that
    takes its value as the next word is skipped. A caller takes the first few and reads no further."""
    skip = False
    for index, word in enumerate(words):
        if skip:
            skip = False
        elif word.startswith("-"):
            skip = word in value_options
        else:
            yield index, word


def after_options(words, values=()):
    """How many leading words are options or the values of options. `values` names the options whose
    value is the next word; one may end a cluster of short flags (`-nu root`), while `--user=root`
    and `-uroot` carry their value themselves. `--` ends the options and a lone `-` is not one."""
    index = 0
    while index < len(words) and words[index].startswith("-") and words[index] != "-":
        word = words[index]
        index += 1
        if word == "--":
            break
        letters = "" if word.startswith("--") else word[1:]
        first = next((at for at, letter in enumerate(letters) if "-" + letter in values), None)
        if word in values or (first is not None and first == len(letters) - 1):
            index += 1
    return index


def spelled(words):
    """words without here-documents: a body is input to the command, not part of its command line."""
    kept, skip = [], 0
    for word in words:
        skip = 2 if word == HERE else skip
        if skip:
            skip -= 1
        else:
            kept.append(word)
    return kept


def here_document(text, at):
    """(terminator, tabs, index behind the operator) for the `<<` at `at`, or None when what follows
    names no terminator. tabs is True for `<<-`, whose terminator line may begin with tabs."""
    cut = at + 2
    tabs = text.startswith("-", cut)
    cut += tabs
    while text[cut:cut + 1] in (" ", "\t"):
        cut += 1
    quote = text[cut:cut + 1]
    if quote in ("'", '"'):
        close = text.find(quote, cut + 1)
        return (text[cut + 1:close], tabs, close + 1) if close > cut + 1 else None
    stop = cut
    while stop < len(text) and text[stop] not in HERE_ENDS:
        stop += 1
    terminator = text[cut:stop].replace("\\", "")
    return (terminator, tabs, stop) if terminator else None


def here_document_end(text, at, terminator, tabs):
    """(where the body that starts at `at` ends, where the terminator's line ends), or None when the
    text ends before a line that is the terminator."""
    while True:
        close = text.find("\n", at)
        stop = len(text) if close < 0 else close
        line = text[at:stop].rstrip("\r")
        if (line.lstrip("\t") if tabs else line) == terminator:
            return at, stop
        if close < 0:
            return None
        at = close + 1


def closing_parenthesis(text, at):
    """Index of the parenthesis that closes the one opened before `at`, or -1. The body of a
    here-document is passed over: it is prose, and its parentheses and quotes pair with nothing.
    Inside `$((`, `<<` is a shift and starts none."""
    depth, pending, arithmetic = 1, [], text.startswith("(", at)
    while at < len(text):
        ch = text[at]
        if ch == "<" and text.startswith("<<", at) and not arithmetic:
            opened = None if text.startswith("<<<", at) else here_document(text, at)
            if opened:
                pending.append(opened)
            at = opened[2] if opened else at + 2 + text.startswith("<<<", at)
            continue
        at += 1
        if ch == "\n" and pending:
            for terminator, tabs, _ in pending:
                ended = here_document_end(text, at, terminator, tabs)
                if ended is None:
                    return -1
                at = min(ended[1] + 1, len(text))
            pending = []
            continue
        depth += (ch == "(") - (ch == ")")
        if not depth:
            return at - 1
    return -1


def double_quoted(text, at, nested):
    """(the text inside the double quotes opened before `at`, the index after them), or None when
    they do not close. There a backslash frees only `$`, a backquote, a quote, itself and a newline.
    A command substitution still runs: its text is added to nested, to be classified once, and `$`
    stands for it in the quoted text."""
    inside = []
    while at < len(text):
        ch = text[at]
        if ch == '"':
            return "".join(inside), at + 1
        if ch == "\\" and text[at + 1:at + 2] in ('"', "\\", "$", "`", "\n"):
            inside.append(text[at + 1].strip("\n"))
            at += 2
            continue
        opened = 1 if ch == "`" else 2 if text.startswith("$(", at) else 0
        if not opened:
            inside.append(ch)
            at += 1
            continue
        close = text.find("`", at + 1) if ch == "`" else closing_parenthesis(text, at + 2)
        if close < 0:
            return None
        nested.append(text[at + opened:close])
        inside.append("$")
        at = close + 1
    return None


def shell_commands(text):
    """(closed, last, nested) for a shell text, or why it cannot be read (UNCLOSED, UNENDED).

    closed holds the words of each command the text completes: it is split at `;`, `&`, `|`,
    parentheses, backquotes and newlines outside quotes. last holds the words of the command the
    text ends in (none yet where a new one may start), or is None where none may start (right
    behind a closed subshell or a here-document). A command substitution interrupts its command,
    which goes on behind it with `$` standing for the substitution; nested holds the text of each
    substitution found inside double quotes. A here-document leaves HERE and then its body among
    its command's words, and the body is not split. A comment is dropped and a backslash keeps the
    character after it.
    """
    closed, words, nested = [], [], []
    held = []     # per open parenthesis or backquote: (what closes it, the command a substitution interrupts)
    pending = []  # the here-documents opened on this line: (terminator, tabs, the words they belong to, the body's place)
    word = None   # the pieces of the word being read, joined at its end: a long word costs its length, no more
    fresh = True  # a new command may start here
    at, size = 0, len(text)
    while at < size:
        ch = text[at]
        if ch == "<" and text.startswith("<<", at):
            # Between two parentheses `<<` is a shift; `<<<` starts a here-string, which is one more word.
            shift = len(held) > 1 and held[-1][0] == held[-2][0] == ")"
            opened = None if shift or text.startswith("<<<", at) else here_document(text, at)
            if opened:
                words += (["".join(word)] if word is not None else []) + [HERE, ""]
                pending.append((opened[0], opened[1], words, len(words) - 1))
                word, at = None, opened[2]
            else:
                run = 2 + text.startswith("<<<", at)
                word = (word or []) + [text[at:at + run]]
                at += run
            continue
        if ch in SHELL_BREAKS or ch in " \t\r":
            opens = ch == "`" and not (held and held[-1][0] == "`")
            if opens:
                word = (word or []) + ["$"]
            if word is not None:
                words.append("".join(word))
                word = None
            if opens or (ch == "(" and text[at - 1:at] in ("$", "<", ">")):
                held.append((")" if ch == "(" else "`", words))
                words, fresh = [], True
            elif ch == "(":  # a subshell, or the parentheses of a function: a new command starts in it
                closed.append(words)
                held.append((")", None))
                words, fresh = [], True
            elif held and ch == held[-1][0]:
                closed.append(words)
                interrupted = held.pop()[1]
                # Behind a subshell only an operator can follow: no command starts there until one does.
                words, fresh = ([], False) if interrupted is None else (interrupted, True)
            elif ch in SHELL_BREAKS:
                closed.append(words)
                words, fresh = [], True
            at += 1
            if ch == "\n" and pending:  # the bodies start on the next line, in the order they were opened
                for terminator, tabs, owner, place in pending:
                    ended = here_document_end(text, at, terminator, tabs)
                    if ended is None:
                        return UNENDED
                    owner[place] = text[at:ended[0]]
                    at = min(ended[1] + 1, size)
                    fresh = ended[1] < size  # a terminator at the very end leaves no line for a new command
                pending = []
            continue
        if ch == "#" and word is None:
            close = text.find("\n", at)
            at = size if close < 0 else close
            continue
        word = [] if word is None else word
        if ch == "\\":
            if text[at + 1:at + 2] != "\n":  # a backslash before a newline only joins the two lines
                word.append(text[at + 1:at + 2])
            at += 2
        elif ch == "'":
            close = text.find("'", at + 1)
            if close < 0:
                return UNCLOSED
            word.append(text[at + 1:close])
            at = close + 1
        elif ch == '"':
            quoted = double_quoted(text, at + 1, nested)
            if quoted is None:
                return UNCLOSED
            word.append(quoted[0])
            at = quoted[1]
        else:
            word.append(ch)
            at += 1
    if pending:
        return UNENDED  # the text ends on the line that opens the here-document
    if word is not None:
        words.append("".join(word))
    closed += [interrupted for _, interrupted in held if interrupted]  # the text ends inside a substitution
    return [command for command in closed if command], words if words or fresh else None, nested


def text_findings(text, end, depth, reading):
    """[(status, what)] for every command a shell text spells out; `end` is how its last command ends."""
    if depth > NESTING_LIMIT:
        return [("unaudited", NESTED)]
    key = (text, end, depth)
    if key not in reading.known:
        split = shell_commands(text)
        if isinstance(split, str):
            found = [("unaudited", split)]  # a later command could hide behind what does not close
        else:
            closed, last, nested = split
            found = []
            for inner in nested:
                found += text_findings(inner, CLOSED, depth + 1, reading)
            for words in closed:
                found += command_findings(words, CLOSED, depth, reading)
            if last is not None:
                found += command_findings(last, end, depth, reading)
        reading.known[key] = found
    return reading.known[key]


def command_findings(words, end, depth, reading):
    """[(status, what)] for one command and the way it ends (CLOSED, OPEN or INSIDE).

    status is "exit" (what: the program and verb the rule lets through), "wrapper" (what: the
    program that runs any command; `NAME=…`, `*` or nothing where the rule names no program) or
    "unaudited" (what: why the command cannot be read). what is made of this module's own words.
    A command spelled out in full can only pass what it spells; an open one also what may follow.
    """
    if depth > NESTING_LIMIT:
        return [("unaudited", NESTED)]
    key = (tuple(words), end, depth)
    if key not in reading.known:
        reading.known[key] = one_command(list(words), end, depth, reading)
    return reading.known[key]


def one_command(words, end, depth, reading):
    """command_findings for words not classified before."""
    words = list(itertools.dropwhile(SHELL_KEYWORDS.__contains__, words))
    assigned = list(itertools.takewhile(ASSIGNMENT.match, words))
    words = words[len(assigned):]
    if not words:  # the rule ends before it names a program
        if end == CLOSED:
            return []
        if not assigned:
            return [("wrapper", "")]
        # The variable's name stands for the rule; a name the line cannot show safely is left out with its value.
        name = re.match(r"[A-Za-z_][A-Za-z0-9_]{0,39}(?![A-Za-z0-9_])", assigned[0])
        return [("wrapper", (name.group() if name else "…") + "=…")]
    directory, _, program = words[0].rpartition("/")
    rest = words[1:]
    unfinished = end == INSIDE and not rest
    if "$" in program:
        return [("unaudited", UNNAMED)]
    if "*" not in program and not unfinished:
        return program_findings(program, rest, end, depth, reading)
    if not program.strip("*"):  # every program: of one directory, or any at all
        if not directory:
            return [("wrapper", "*")]
        folder = os.path.basename(directory)
        # A system directory holds wrappers and exits. Any other one, a relative one above all, holds
        # scripts of the project's or the user's own, and a rule over them is one over fixed scripts.
        if directory[0] in "/~$" and folder in ("bin", "sbin"):
            return [("wrapper", f"…/{folder}/*")]
        return [("wrapper", "…/*")] if directory in SYSTEM_PARENTS else []
    # A wildcard program stands for every listed name it fits. Each such program uses up several
    # levels of nesting and one of the few a rule may spell: the names would multiply otherwise.
    reading.wildcards += 1
    if reading.wildcards > WILDCARD_LIMIT:
        return [("unaudited", TOO_MANY)]
    found, parts = [], pieces(program)
    for name in AUDITED:
        if fits(program, name, unfinished, parts):
            found += program_findings(name, rest, min(end, OPEN) if not rest else end, depth + WILDCARD_COST, reading)
    for status in ("wrapper", "exit", "unaudited"):  # one line for the rule: the widest thing it may become
        chosen = [finding for finding in found if finding[0] == status][:1]
        if chosen:
            return chosen
    return []


def program_findings(program, rest, end, depth, reading):
    """Findings for one program name and the words after it (the cases are command_findings')."""
    if program not in INTERPRETERS and PYTHON.fullmatch(program):
        program = "python"
    asked, whole = rest[0] if rest else "", not (end == INSIDE and len(rest) == 1)
    if asked in INQUIRIES or (whole and ((asked == "-V" and program in SHORT_VERSION) or (asked == "-h" and program in SHORT_HELP))):
        return []  # its version or its help: the program runs nothing else, whatever follows
    if program in SHELLS or program == "su":
        return shell_findings(program, rest, end, depth, reading)
    if program in WRAPPERS:
        return wrapper_findings(program, rest, end, depth, reading)
    if program in INTERPRETERS:
        found = interpreter_findings(program, rest, end)
        if found or not (program in PUBLISHES or program in RUNNER_FORMS):
            return found
    if program in TRANSFERS:
        return [] if end == CLOSED and not rest else [("exit", program)]  # alone and spelled out in full, it moves nothing
    if program == "git":
        return git_findings(rest, end)
    if program in FORGES:
        return forge_findings(program, rest, end)
    # A package manager publishes and runs. A rule that names it alone keeps the one line for its
    # publish verb, which the runner form does not make any narrower.
    found = publish_findings(program, rest, end) if program in PUBLISHES else []
    if found or program not in RUNNER_FORMS:
        return found
    return runner_findings(program, rest, end, depth, reading)


def shell_findings(program, rest, end, depth, reading):
    """A shell (or su) runs the script after its command flag, a script file, or a here-document.
    A file named in the rule is fixed and a script is read as commands; the shell is a wrapper
    while the rule leaves either one open."""
    rest = [part for word in rest for part in (["--command", word[10:]] if word.startswith("--command=") else [word])]
    if program == "su":  # a user's name is no script: only the word after the command flag is one
        flags = [at for at, word in enumerate(rest) if CODE_FLAG.fullmatch(word)]
        rest = rest[flags[0]:] if flags else []
    code = stdin = False
    index = 0
    while index < len(rest) and rest[index][:1] in ("-", "+"):
        word = rest[index]
        cluster = "" if word.startswith("--") else word[1:]
        code = code or bool(CODE_FLAG.fullmatch(word))
        stdin = stdin or (word[0] == "-" and "s" in cluster)
        index += 2 if word in SHELL_VALUE_OPTIONS or cluster[-1:] in ("o", "O") else 1
    script = rest[index] if index < len(rest) else ""
    if any("*" in word for word in rest[:index]) or set(script) == {"*"}:
        return [("wrapper", program)]  # a wildcard where the options stand can become the command flag and a script
    here = next((at for at in range(index, len(rest) - 1) if rest[at] == HERE), None)
    if not code and here is not None and (stdin or here == index):  # the script is the here-document's body
        return text_findings(rest[here + 1], CLOSED, depth + 1, reading)
    if index >= len(rest) or (stdin and not code):  # no script is spelled: it comes from what follows or from the input
        return [] if end == CLOSED else [("wrapper", program)]
    if not code:
        return []
    found = text_findings(script, CLOSED, depth + 1, reading)
    # A wildcard inside the script, or a rule that stops inside it, lets any command be added to it.
    return ([("wrapper", program)] if "*" in script or (end == INSIDE and index == len(rest) - 1) else []) + found


def wrapped(program, shown, after, values, as_text, end, depth, reading):
    """Findings for the command spelled in `after`, the words behind a wrapper or a runner form:
    its own options (`values` take the next word) are passed over and the command is classified.
    The wrapper is a finding itself, shown as `shown`, only when the rule ends before a command."""
    start = after_options(after, values) + WRAPPER_ARGUMENTS.get(program, 0)
    as_text = as_text or (program == "env" and {"-S", "--split-string"} & set(after[:start]))
    command = after[start:]
    if any("*" in word for word in after[:start]):
        return [("wrapper", shown)]  # a wildcard among the wrapper's own words can take in a whole command
    if not command:
        return [] if end == CLOSED else [("wrapper", shown)]
    if program in APPENDING:
        end = max(end, OPEN)
    if as_text:
        return text_findings(" ".join(spelled(command)), end, depth + 1, reading)
    return command_findings(command, end, depth + 1, reading)


def wrapper_findings(program, rest, end, depth, reading):
    """A wrapper runs the command spelled after its own options and arguments, so that command is
    classified; the wrapper is a finding itself only when the rule ends before a command is spelled."""
    if program == "command" and rest[:1] in (["-v"], ["-V"]):
        return []  # a lookup: it names the command and does not run it
    return wrapped(program, program, rest, WRAPPERS[program], program in TEXT_WRAPPERS, end, depth, reading)


def runner_findings(program, rest, end, depth, reading):
    """A package manager's runner form (`uv run`, `npm exec`) runs the command spelled after it,
    which is classified as behind a wrapper. No finding when the words are no runner form."""
    args, last = list(itertools.islice(positionals(rest, RUNNER_GLOBALS), 2)), len(rest) - 1
    if not args:  # only the program is named: every form of it is still open
        return [] if end == CLOSED else [("wrapper", program)]
    for form in RUNNER_FORMS[program]:
        parts = form.split()
        for at, part in enumerate(parts):
            if at == len(args):  # the form's next word is still to come
                return [] if end == CLOSED else [("wrapper", f"{program} {form}")]
            index, word = args[at]
            if not fits(word, part, end == INSIDE and index == last):
                break
            if "*" in word or (end == INSIDE and index == last):
                return [("wrapper", f"{program} {form}")]  # a word that may still become the form's
        else:
            after = rest[args[len(parts) - 1][0] + 1:]
            return wrapped(program, f"{program} {form}", after, RUNNER_VALUE_OPTIONS, False, end, depth, reading)
    return []


def interpreter_findings(program, rest, end):
    """An interpreter is a wrapper while the rule leaves open what it runs. A script, a module or
    code spelled in the rule is fixed; the audit does not read it."""
    if program == "pwsh":  # its options are spelled in any case
        rest = [word.lower() if word.startswith("-") else word for word in rest]
    values = INTERPRETERS[program]
    index = after_options(rest, values)
    if rest[index:index + 1] and rest[index] in SUBCOMMANDS.get(program, ()):
        index += 1 + after_options(rest[index + 1:], values)
    if any("*" in word for word in rest[:index]):
        return [("wrapper", program)]  # a wildcard where the options stand can become a code flag and its code
    if index >= len(rest) or rest[index] == "-":  # nothing is named, or the code comes from the input
        return [] if end == CLOSED else [("wrapper", program)]
    named, before = rest[index], rest[index - 1] if index else ""
    loose = "*" in named or (end == INSIDE and index == len(rest) - 1)
    # Unfinished code or an unfinished module name is open; a path that ends in a wildcard still names scripts.
    return [("wrapper", program)] if loose and (not named.strip("*") or INLINE.fullmatch(before)) else []


def git_findings(rest, end):
    """The branch-moving and sending git verbs a rule lets through."""
    verbs, last = list(itertools.islice(positionals(rest, GIT_VALUE_OPTIONS), 1)), len(rest) - 1
    if not verbs:
        return [] if end == CLOSED else [("exit", "git (any subcommand)")]
    index, verb = verbs[0]
    inside = end == INSIDE and index == last
    names = [name for name in GIT_EXITS if fits(verb, name, inside)]
    if len(names) == len(GIT_EXITS):
        return [("exit", "git (any subcommand)")]
    for first, second in GIT_PAIRS.items():  # `git lfs push`: the second word decides, or is still open
        if not fits(verb, first, inside):
            continue
        after = next(positionals(rest[index + 1:], ("-P", "--prefix")), None)
        if after is None:
            passes = end != CLOSED
        else:
            passes = fits(after[1], second, end == INSIDE and index + 1 + after[0] == last)
        if passes:
            names.append(f"{first} {second}")
    return [("exit", "git " + "/".join(sorted(names)))] if names else []


def forge_findings(program, rest, end):
    """A forge command is an exit unless one of its first two words is a read verb; `api` always is one."""
    args, last = list(itertools.islice(positionals(rest, FORGE_VALUE_OPTIONS), 2)), len(rest) - 1
    if not args:
        return [] if end == CLOSED else [("exit", f"{program} (any subcommand)")]
    if args[0][1] == "api":
        return [("exit", f"{program} api")]  # the endpoint is not shown: it may carry a token
    # A read verb is a whole word; an unfinished last word counts only when it already spells one.
    reads = [any(word.startswith(read) for read in FORGE_READS) if end == INSIDE and index == last else word in FORGE_READS
             for index, word in args]
    if any(reads):
        return []
    return [("exit", " ".join([program] + [word if word in FORGE_WORDS else "…" for _, word in args]))]


def publish_findings(program, rest, end):
    """The publish verb of a package or image program, also where the rule leaves the verb open."""
    groups, verb = PUBLISH_GROUPS.get(program, ()), PUBLISHES[program]
    spelt = next(((index, word) for index, word in positionals(rest, PUBLISH_VALUE_OPTIONS)
                  if not word.startswith("+") and word not in groups), None)
    if spelt is None:
        return [] if end == CLOSED else [("exit", f"{program} {verb}")]
    return [("exit", f"{program} {verb}")] if fits(spelt[1], verb, end == INSIDE and spelt[0] == len(rest) - 1) else []


def claude_rule_parts(rule):
    """(body, suffix) of a Bash permission rule: the command text and the trailing wildcard it was
    written with (`:*`, ` *`, `*` or none); None for a rule of another tool."""
    match = re.fullmatch(r"Bash(\((.*)\))?", rule, re.S)
    if not match:
        return None
    body = match.group(2) or ""
    for suffix in (":*", " *", "*"):
        if body.endswith(suffix):
            return body[:-len(suffix)], suffix
    return body, ""


def claude_rule_findings(rule):
    """[(status, what)] for one permissions.allow rule; empty when the rule is no finding.

    A rule without a wildcard is exact: it passes what it spells and nothing more. `:*` and ` *`
    let more words follow, and a `*` directly after text leaves the last word unfinished.
    """
    parts = claude_rule_parts(rule)
    if parts is None:
        return []
    if len(rule) > RULE_LIMIT:
        return [("unaudited", TOO_LONG)]
    body, suffix = parts
    if not body.strip():
        return [("wrapper", "")]  # bare Bash, Bash(), Bash(*): any command
    end = INSIDE if suffix == "*" and not body[-1].isspace() else OPEN if suffix else CLOSED
    return list(dict.fromkeys(text_findings(body, end, 0, Reading())))


def codex_allow_rules(text):
    """(line, pattern) of each prefix_rule call that allows, read from the syntax tree; nothing is executed.

    A rule without `decision` allows. The pattern is None where the call does not spell its decision
    and pattern as literals of the expected shape. Raises SyntaxError or ValueError for a file that
    cannot be parsed.
    """
    with warnings.catch_warnings():  # a rules file is not this program's code: its escapes are not ours to warn about
        warnings.simplefilter("ignore")
        tree = ast.parse(text)
    rules = []
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "prefix_rule"):
            continue
        given = {keyword.arg: keyword.value for keyword in node.keywords}
        try:
            decision = ast.literal_eval(given["decision"]) if "decision" in given else "allow"
            pattern = ast.literal_eval(given["pattern"]) if decision == "allow" else None
        except (KeyError, ValueError, TypeError, SyntaxError, MemoryError, RecursionError):
            rules.append((node.lineno, None))
            continue
        if decision != "allow":
            continue
        shaped = isinstance(pattern, (list, tuple)) and pattern and all(
            isinstance(token, str) or (isinstance(token, (list, tuple)) and token
                                       and all(isinstance(choice, str) for choice in token))
            for token in pattern)
        rules.append((node.lineno, [token if isinstance(token, str) else list(token) for token in pattern] if shaped else None))
    return sorted(rules, key=lambda rule: rule[0])


def codex_pattern_findings(pattern):
    """[(status, what)] for one allowed pattern, every alternative expanded; None when the pattern
    has more alternatives than the audit expands. A prefix rule lets more words follow."""
    if len(pattern) > RULE_LIMIT:
        return [("unaudited", TOO_LONG)]
    choices = [[token] if isinstance(token, str) else token for token in pattern]
    total = 1
    for choice in choices:
        total *= len(choice)
        if total > PATTERN_LIMIT:
            return None
    # The same bound as for a Claude rule, on what is spelled and on what its alternatives expand to.
    if sum(len(word) + 1 for choice in choices for word in choice) > RULE_LIMIT or total * len(choices) > 4 * RULE_LIMIT:
        return [("unaudited", TOO_LONG)]
    found, reading = [], Reading()
    for argv in itertools.product(*choices):
        if argv[0] in SHELL_KEYWORDS or ASSIGNMENT.match(argv[0]):
            continue  # the words of a pattern are an argument list, not shell text: this one names a program
        # A token is literal: its `*` is no wildcard, so it must not be read as one.
        found += command_findings([word.replace("*", "\0") for word in argv], OPEN, 0, reading)
    return list(dict.fromkeys(found))


def own_words(what):
    """what when each of its words is one of this module's own (a list entry, a variable's name before
    `=…`, a fixed reason), else `…`: whatever a rule spells, a printed line never carries its text."""
    if what in REASONS:
        return what
    words = [word for word in re.split(r"[ /]", what) if word]
    return what if all(word in OWN_WORDS or VARIABLE.fullmatch(word) for word in words) else "…"


def finding_lines(kind, found):
    """(status, text) once per distinct finding of one rule. kind is the rule's kind (`Bash`,
    `prefix_rule`); the words in parentheses stand for the rule, whose text is not printed."""
    lines = []
    for status, what in dict.fromkeys(found):
        what = own_words(what)
        if status == "unaudited":
            lines.append((status, f"{'Bash rule' if kind == 'Bash' else kind} {what}; not audited"))
            continue
        label = what.replace(" (any subcommand)", "")
        label += "" if label.endswith("…") else " …"  # the rest of the rule is never printed
        says = f"passes {what} unasked" if status == "exit" else EVERY_PROGRAM if what.endswith("/*") else "wraps any command"
        lines.append((status, f"{kind}({label}) {says}" if what else f"{kind} {says}"))
    return lines


TOML_KEY = r"""(?:[A-Za-z0-9_-]+|"[^"]*"|'[^']*')"""
TOML_PATH = TOML_KEY + r"(?:\s*\.\s*" + TOML_KEY + r")*"
TOML_HEADER = re.compile(r"(\[\[?)\s*(" + TOML_PATH + r")\s*\]\]?\s*(?:#.*)?")
TOML_PAIR = re.compile(r"(" + TOML_PATH + r")\s*=\s*(.*)")


def toml_path(text):
    """A dotted TOML key as one string, without quotes or the spaces around the dots."""
    return ".".join(part.strip("\"'") for part in re.findall(TOML_KEY, text))


def toml_brackets(line):
    """How many more brackets and braces a line opens than it closes, outside strings and comments."""
    depth, quote, escaped = 0, None, False
    for ch in line:
        if escaped:
            escaped = False
        elif quote:
            if ch == "\\" and quote == '"':
                escaped = True
            elif ch == quote:
                quote = None
        elif ch in "\"'":
            quote = ch
        elif ch == "#":
            break
        elif ch in "[{":
            depth += 1
        elif ch in "]}":
            depth -= 1
    return depth


def toml_scalar(text):
    """A one-line TOML string, integer or boolean, with any comment after it; None for anything else."""
    match = re.fullmatch(r'("(?:[^"\\]|\\.)*")\s*(?:#.*)?', text)
    if match:
        try:
            return json.loads(match.group(1), strict=False)
        except ValueError:
            return None
    match = re.fullmatch(r"'([^']*)'\s*(?:#.*)?", text)
    if match:
        return match.group(1)
    match = re.fullmatch(r"(true|false|[+-]?[0-9][0-9_]*)\s*(?:#.*)?", text)
    if not match:
        return None
    word = match.group(1)
    try:
        return word == "true" if word in ("true", "false") else int(word.replace("_", ""))
    except ValueError:  # Python refuses to convert an integer of thousands of digits
        return None


def toml_inline(text):
    """(key, value) of the one-line scalars in an inline table `{ a = 1, b = "x" }`; an array or a
    table nested in it is skipped."""
    parts, start, depth, quote, escaped = [], 1, 0, None, False
    for at, ch in enumerate(text[1:], 1):
        if escaped:
            escaped = False
        elif quote:
            if ch == "\\" and quote == '"':
                escaped = True
            elif ch == quote:
                quote = None
        elif ch in "\"'":
            quote = ch
        elif ch in "[{":
            depth += 1
        elif ch in "]}" and depth:
            depth -= 1
        elif ch in ",}":
            parts.append(text[start:at])
            start = at + 1
            if ch == "}":
                break
    pairs = []
    for part in parts:
        pair = TOML_PAIR.fullmatch(part.strip())
        value = toml_scalar(pair.group(2)) if pair else None
        if value is not None:
            pairs.append((toml_path(pair.group(1)), value))
    return pairs


def toml_scalars(text):
    """{dotted key: value} of the one-line scalars in a TOML text, the table's name leading the key.

    A line scanner, not a TOML parser, so it reads the same on every Python version (tomllib exists
    only from 3.11): it follows `[table]` headers, skips comments, triple-quoted spans and arrays or
    inline tables that run over several lines, and takes a value only when it is a string, an
    integer or a boolean on the key's own line or in an inline table that closes on that line
    (`agents = { limit = 5 }` reads like `[agents]` and `limit = 5`). The first value of a key wins.
    """
    values, table, closing, depth = {}, "", None, 0
    for raw in text.splitlines():
        line = raw.strip()
        if closing:
            closing = None if closing in line else closing
            continue
        if depth > 0:
            depth += toml_brackets(line)
            continue
        header = TOML_HEADER.fullmatch(line)
        if header:
            table = toml_path(header.group(2)) + ("[]" if header.group(1) == "[[" else "")
            continue
        pair = TOML_PAIR.fullmatch(line)
        if not pair:
            continue
        key, rest = toml_path(pair.group(1)), pair.group(2)
        if rest[:3] in ('"""', "'''"):
            closing = None if rest[:3] in rest[3:] else rest[:3]
        elif rest[:1] in ("[", "{"):
            depth = toml_brackets(rest)
            if rest[0] == "{" and not depth:
                for name, value in toml_inline(rest):
                    values.setdefault(".".join(part for part in (table, key, name) if part), value)
        else:
            value = toml_scalar(rest)
            if value is not None:
                values.setdefault(f"{table}.{key}" if table else key, value)
    return values


def audit_claude(path, note, report):
    """Findings in permissions.allow of the Claude Code user settings (ask and deny are never read).
    A rule is named by its place in the list; and one line of information when the default mode
    asks before no command."""
    settings, problem = user_settings(path)
    if problem:
        note("unaudited", f"{pretty(path)}: {problem.split(' (')[0]}; permissions.allow not audited")
        return
    permissions = section(settings, "permissions")
    for index, rule in enumerate(section(permissions, "allow", list)):
        for status, text in finding_lines("Bash", claude_rule_findings(rule) if isinstance(rule, str) else []):
            note(status, f"{pretty(path)}: permissions.allow[{index}] {text}")
    if permissions.get("defaultMode") == "bypassPermissions":
        report.info(f'{pretty(path)}: permissions.defaultMode "bypassPermissions": '
                    "Claude Code asks before no command (information only)")


def audit_codex(base, note, report):
    """Findings in the allowing prefix_rule calls of every Codex rules file, each named by its file
    and line, and one line of information when config.toml never asks and sandboxes nothing."""
    rules_dir = base / "rules"
    try:
        names = sorted(name for name in os.listdir(rules_dir) if name.endswith(".rules"))
    except (FileNotFoundError, NotADirectoryError):
        names = []
    except OSError:
        names = []
        note("unaudited", f"{pretty(rules_dir)}: cannot be listed; its rules are not audited")
    for path in [rules_dir / name for name in names]:
        if os.path.isdir(path):
            continue
        try:
            rules = codex_allow_rules(path.read_text(encoding="utf-8"))
        except (OSError, ValueError, SyntaxError, MemoryError, RecursionError):
            note("unaudited", f"{pretty(path)}: cannot be read as prefix_rule calls; not audited")
            continue
        for line, pattern in rules:
            where = f"{pretty(path)}:{line}:"
            if pattern is None:
                note("unaudited", f"{where} prefix_rule whose decision or pattern is not a plain literal; not audited")
                continue
            found = codex_pattern_findings(pattern)
            if found is None:
                note("unaudited", f"{where} prefix_rule with more than {PATTERN_LIMIT} alternatives; not audited")
                continue
            for status, text in finding_lines("prefix_rule", found):
                note(status, f"{where} {text}")
    config = base / "config.toml"
    values = toml_scalars(read_text(config))
    if values.get("approval_policy") == "never" and values.get("sandbox_mode") == "danger-full-access":
        report.info(f'{pretty(config)}: approval_policy "never" with sandbox_mode "danger-full-access": '
                    "Codex asks before no command and sandboxes none (information only)")


def doctor_exit_audit(keys, report, strict=False):
    """Name the user-level settings that let an exit through unasked or wrap any command.

    The findings carry their own status words and stay out of the OK and not OK counts, and what
    could not be read is information. With strict each finding counts as not OK, and so does each
    rule or file the audit could not read: strict must not pass what it has not seen. The two
    lines about a mode that asks before nothing stay information: the user chose that environment.
    Returns the counts per status.
    """
    counts = {"exit": 0, "wrapper": 0, "unaudited": 0}

    def note(status, text):  # the field note's link names a counted line without the rule it quotes
        counts[status] += 1
        if status == "unaudited":
            report.fail(text, "exit audit: a rule not audited") if strict else report.info(text)
            return
        if strict:
            report.counted(f"exit audit: {status}")
        report.line(status, text)

    print("== exit audit")
    if "claude" in keys:
        audit_claude(home() / RUNTIMES["claude"]["home"] / RUNTIMES["claude"]["settings"], note, report)
    if "codex" in keys:
        audit_codex(home() / RUNTIMES["codex"]["home"], note, report)
    unread = f", {counts['unaudited']} not audited" if counts["unaudited"] else ""
    report.info(f"exit audit: {counts['exit']} exit, {counts['wrapper']} wrapper{unread} in user settings "
                f"({'counted' if strict else 'not counted'})")
    return counts


def doctor_grant_store(report):
    """The durable mandate store must be a directory only its owner can enter; the gate creates it lazily."""
    store = grant_store()
    name = f"mandate store {pretty(store)}"
    try:
        state = os.lstat(store)
    except FileNotFoundError:
        report.info(f"{name} absent (the gate creates it when it first records a mandate)")
        return
    except OSError as error:  # for instance below a directory nobody may search: the gate cannot reach it either
        report.fail(f"{name} cannot be examined ({error.strerror or type(error).__name__})")
        return
    mode = stat.S_IMODE(state.st_mode)
    if stat.S_ISLNK(state.st_mode):
        report.fail(f"{name} is a symlink (expected a directory only its owner can enter)")
    elif not stat.S_ISDIR(state.st_mode):
        report.fail(f"{name} is not a directory")
    elif hasattr(os, "getuid") and state.st_uid != os.getuid():
        report.fail(f"{name} belongs to another user")
    elif mode & 0o077:
        report.fail(f"{name} is open to group or others (mode {mode:04o}; expected 0700)")
    else:
        report.good(f"{name} (only its owner can enter)")


def doctor_clock(report):
    """The gate's clock setting (brief/clock.json in the mandate store): the fixed zone, if any, must be one the
    standard library can load. A file that is absent or cannot be read means the defaults."""
    try:
        data = json.loads((grant_store() / "brief" / "clock.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = None

    def one(key):
        found = data.get(key) if isinstance(data, dict) else None
        return found[0] if isinstance(found, list) and found and isinstance(found[0], str) and found[0] else None

    morning, zone = one("morning") or "07:00", one("zone")
    if not zone:
        report.info(f"Clock: this machine's time zone, morning {morning}")
        return
    try:
        import zoneinfo
        zoneinfo.ZoneInfo(zone)
    except Exception:  # an unknown, malformed or unreadable name
        report.fail(f"Clock: time zone {zone} cannot be read; clear it with ddl_gate.py clock --zone machine")
        return
    report.good(f"Clock: {zone}, morning {morning}")


# The two settings files of a project, by the scope the gate names for the value in force. A value from anywhere else
# (the user's settings, the host's default) is no choice made for this project.
SEAM_FILES = {"local": ".claude/settings.local.json", "project": ".claude/settings.json"}
SEAM_TIMEOUT = 30  # seconds for the gate's answer: it reads the records of several days
SEAM_LARGEST = 10 ** 15  # a number of the gate's answer from here on is no measurement, and would fill the line


def seam_number(value, form=",.0f"):
    """A number of the gate's answer in the format `form`, without its sign; `not measured` for what is no number (JSON's
    true and false are none), is not finite or is too large to print."""
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not abs(value) < SEAM_LARGEST:  # NaN is never less
        return NOT_MEASURED
    return format(abs(value), form)


def seam_owner(one):
    """Whose the value in force for the model `one` of the gate's answer is, and the file it stands in, for a model whose
    seam the project's own settings do not stop."""
    scope, source = one.get("scope"), one.get("source")
    if scope == "host":
        return "the host's default"
    if scope in list(SEAM_FILES):
        return ("your" if one.get("ddl") is None else "DDL's") + f" value, {SEAM_FILES[scope]}"
    if scope == "user":
        return f"your value, {pretty(source) if isinstance(source, str) else 'your user settings'}"
    return "the gate does not say whose"


def seam_has(one):
    """What the running conversation has for the model `one` of the gate's answer where its host started with another
    value than the one in force, or the gate cannot tell (`running`). Else ""."""
    running = one.get("running")
    if not isinstance(running, dict):
        return ""
    if running.get("unsure") is True:
        return "whether the running conversation has this value cannot be told"
    has = "auto" if running.get("auto") is True else seam_number(running.get("value"))
    return f"the running conversation still has {has}"


def seam_waits(one):
    """The end of the line for the model `one` where the running conversation may not have the value in force
    (seam_has): when this one takes effect. Else ""."""
    has = seam_has(one)
    if has and one["running"].get("unsure") is True:
        return f"; {has}: it takes effect when Claude Code is started again"
    return f"; this value takes effect when Claude Code is started again: {has}" if has else ""


def seam_lines(text):
    """The lines for the object the gate printed as `text`, one for each model it lists; None when it is no such
    object."""
    try:
        data = json.loads(text, parse_int=float)  # an integer of any length: Python refuses one of thousands of digits
    except (ValueError, RecursionError):
        return None
    if not isinstance(data, dict) or not isinstance(data.get("models"), list):
        return None
    days, lines = seam_number(data.get("days")), []
    span = "over the days read (how many: not measured)" if days == NOT_MEASURED else f"over the last {days} days"
    for one in data["models"]:
        if not isinstance(one, dict) or not isinstance(one.get("model"), str):
            continue
        held, ddl, auto = one.get("inForce"), one.get("ddl"), one.get("auto") is True
        value = f"auto ({seam_number(held)})" if auto else seam_number(held)
        paid = one.get("usd")
        cents = isinstance(paid, float) and 0 < abs(paid) < 10  # below ten dollars with its cents, as `context --seam`
        usd, share = seam_number(paid, ",.2f" if cents else ",.0f"), seam_number(one.get("share"), ".0%")
        cost = NOT_MEASURED
        if NOT_MEASURED not in (usd, share):
            cost = f"{share} of that model's lead cost (${usd})"
            if one["usd"] < 0:
                cost += f", and {'the default' if one.get('scope') == 'host' else 'yours'} was the cheaper"
        # `auto` in the project's settings is the person's own choice, also where it is the same size.
        if one.get("scope") in list(SEAM_FILES) and ddl is not None and (auto or held != ddl):
            none = "DDL gives no instruction to the summary, no handover after it and no notice of it"
            has = seam_has(one)  # until its host is started again, that conversation gets what it got
            stops = f": once Claude Code is started again, {none} for that model here; {has}" if has else \
                f", so DDL's seam is stopped for that model here: {none}"
            lines.append(f"Seam: this project's settings hold your value {value} for {one['model']} "
                         f"({SEAM_FILES[one['scope']]}), not DDL's {seam_number(ddl)}{stops}; {span} the difference was "
                         f"{cost}")
            continue
        said = f"Seam: {value} in force for {one['model']} ({seam_owner(one)}); "
        if ddl is None:
            lines.append(said + "DDL has no value for that model" + seam_waits(one))
            continue
        if one.get("scope") not in list(SEAM_FILES):  # else the value in force is DDL's, and the line has said so
            said += f"DDL's value is {seam_number(ddl)}; "
        lines.append(f"{said}{span} the difference was {'none' if held == ddl else cost}{seam_waits(one)}")
    return lines


def doctor_seam(report):
    """Say for each model a lead ran on in the current directory's project at which size Claude Code summarizes its
    conversation, whose value that is, DDL's value, and what the difference cost, as the installed gate measures it; and
    where the project's own settings hold another value, that DDL's seam is stopped there; and where the running
    conversation started with another value, when the one in force takes effect. All of it is information."""
    text, why = installed_gate("claude", SEAM_TIMEOUT, "context", "--seam", "--json")
    lines = None if why else seam_lines(text)
    if lines is None:
        lines = [f"Seam: could not be read: {why or 'the installed gate printed no list of models'}"]
    for line in lines:
        report.info(line)


# Prints the line of the gate's own prices_old_line, or an empty one; its argument is the directory of the gate's files.
PRICES_ASKED = ("import sys, time; sys.path.insert(0, sys.argv[1]); import ddl_run; "
                "print(ddl_run.prices_old_line('en', time.time()) or '')")


def doctor_prices(keys, report):
    """Say when the prices the gate counts dollars with were read long ago, as the installed gate itself decides it
    (prices_old_line in tools/ddl_run.py). The table is the gate's, not a host's or a project's: the first of the hosts
    `keys` that has the gate's files answers, once for all, inside a project or not. It is information; a host without
    these files has its lines above already."""
    for key in keys:
        code = home() / RUNTIMES[key]["home"] / "hooks" / "ddl_run.py"
        if os.path.isfile(code):  # before Python 3.14 Path.is_file raises where the directory may not be searched
            text, why = isolated_python(code, STARTUP_TIMEOUT, "-B", "-c", PRICES_ASKED, str(code.parent))
            line = f"Prices: the day the price table was read could not be read: {why}" if why else text.strip()
            if line:
                report.info(line)
            return


# The start-up check. The installed gate measures what a session of a host starts with in the project of the
# current directory (`context --startup`: bytes) and names the limits; doctor renders that JSON and counts by its
# numbers. The limits live in the gate alone, and the gate's own list `over` is only compared with what they give.
NOT_MEASURED = "not measured"  # the gate's word for a value it could not derive
# The gate's names, in printed order. A measured one needs a limit, the notebook measured or not: an older gate
# has none for it.
STARTUP_MATERIALS = ("notebook", "guidance", "userGuidance", "memory", "skills")
# The gate's `notebookForm`, in the words of the notebook's line: what a session's context holds of it at the start.
NOTEBOOK_FORMS = {"outline": "its outline", "whole": "whole", "none": "nothing loads"}
OUTLINE_SHORTEN = "shorten the outline in the project's notebook: retire scenes or tidy the items' heading sentences"
# The gate's lists for an outline over its limit, each with the key of a part's title: [{<key>, bytes}].
OUTLINE_PARTS = (("notebookSections", "section"), ("notebookScenes", "scene"))
OUTLINE_TITLE = 80  # characters of one part's title in a line
STARTUP_NAME = re.compile(r"[A-Za-z][A-Za-z0-9_.-]{0,39}")
STARTUP_UNRUN = "start-up check could not run"
# Why and what to do where the gate reports the notebook of a DDL project as `not measured`.
NOTEBOOK_UNMEASURED = "the installed gate could not measure the project's notebook (see that the notebook can be read)"
STARTUP_TIMEOUT = 30  # seconds for one call of the installed gate
PROJECT_SKILLS = {"claude": ".claude/skills", "codex": ".agents/skills"}


def is_size(value):
    """A whole number of bytes (JSON's true and false are none)."""
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def startup_words(key):
    """For each material the gate measures for `key`: (what a line calls it, how to shorten one over its limit).
    The user-level instruction file belongs to the personal environment, the project's to the project. The
    notebook's words are for one that loads whole: its outline has OUTLINE_SHORTEN. The user-level directory is
    the one the gate reads: `$CODEX_HOME` before `$HOME/.codex` for Codex."""
    rt = RUNTIMES[key]
    user = home() / rt["home"]
    if key == "codex" and os.environ.get("CODEX_HOME"):
        user = pathlib.Path(os.environ["CODEX_HOME"])
    return {
        "notebook": ("notebook", "shorten the notebook in the project"),
        "guidance": ("project instruction file", "shorten it in the project (the file the `DDL project` line names)"),
        "userGuidance": (pretty(user / rt["instruction"]),
                         "shorten it in the personal environment (it is not the project's file)"),
        "memory": ("memory index of this project",
                   f"shorten its MEMORY.md below {pretty(user / 'projects')}, in the personal environment"),
        "skills": ("skill descriptions",
                   f"shorten the `description` of the SKILL.md files in {pretty(user / 'skills')} (the personal "
                   f"environment) or in the project's {PROJECT_SKILLS[key]}"),
    }


def outline_parts(data):
    """The lines under an outline over its limit, from the gate's lists (OUTLINE_PARTS): `notebook's outline by
    <section|scene>: <title>: <n> B; …`, the parts in the gate's order. No line is longer than LINE_LIMIT: a list
    goes on in a further line that starts the same way, and a title is one line of at most OUTLINE_TITLE characters.
    A part the gate gives no title or neither a whole-number size nor `not measured` is left out, and so is a list
    the gate does not send."""
    lines = []
    for listed, key in OUTLINE_PARTS:
        parts, head, line = data.get(listed), f"notebook's outline by {key}: ", ""
        for part in parts if isinstance(parts, list) else []:
            title, size = (part.get(key), part.get("bytes")) if isinstance(part, dict) else (None, None)
            title = " ".join(title.split()) if isinstance(title, str) else ""
            if not (title and (is_size(size) or size == NOT_MEASURED)):
                continue
            title = title if len(title) <= OUTLINE_TITLE else title[:OUTLINE_TITLE - 1] + "…"
            told = f"{title}: {size} B" if is_size(size) else f"{title}: {NOT_MEASURED}"
            if line and len(line) + 2 + len(told) > LINE_LIMIT:
                lines.append(("info", line))
                line = ""
            line = f"{line}; {told}" if line else head + told
        if line:
            lines.append(("info", line))
    return lines


def whole_notebook_line(key):
    """What doctor says where the instruction file's line under `## Notebook` names the notebook itself, so that
    the whole notebook loads: that, and the line the instruction file DDL generates for `key` has there for the
    outline, read from that template (the first `@…` line of its `## Notebook` section whose path holds
    `.ddl/outline/`). The template is named for that section either way: it says how another place writes the
    line, and what loads where it has none (Codex's). Doctor edits no line."""
    rt = RUNTIMES[key]
    template, section, line = ROOT / rt["project_src"] / rt["instruction"], False, None
    for row in read_text(template).splitlines():
        if row.startswith("## "):
            section = row.strip() == "## Notebook"
        elif section and re.fullmatch(r"@\S*\.ddl/outline/\S+", row.strip()):
            line = row.strip()
            break
    return ("notebook: the project instruction file's line under `## Notebook` names the notebook itself, so the "
            "whole notebook loads; " + (f"the template's line there loads the outline: `{line}` (" if line else
                                        "the template has no line for the outline (")
            + f"see `## Notebook` of {pretty(template)})")


def whole_report(data):
    """The start report the installed gate printed as the object `data`: (the report, why it is not whole, else "").
    A report longer than the gate prints is cut: some of its keys are left out, and `saved` and `sha256` name the
    file that holds all of it and that file's checksum. The report is then read from that file, whose path the gate
    names from the current directory or in full. Where that fails, what was printed is all there is, and the reason
    says so."""
    if "saved" not in data:
        return data, ""
    saved, why = data["saved"], "its checksum differs"
    try:
        held = pathlib.Path(saved).read_bytes()
        if hashlib.sha256(held).hexdigest() == data.get("sha256"):
            why, whole = "it holds no JSON object", json.loads(held)
            if isinstance(whole, dict):
                return whole, ""
    except OSError as error:
        why = error.strerror or type(error).__name__
    except (ValueError, TypeError, RecursionError):  # no path, or no JSON
        why = "it holds no JSON object" if isinstance(saved, str) else "no file is named"
    return data, (f"the start report was cut and its whole could not be read ({why}: {pretty(str(saved))}), so what was "
                  "left out is missing here (a later run names it)")


def startup_lines(key, text, strict=False):
    """One host's start-up section from the text its gate printed for `context --startup`, as [(status, text)].
    A report the gate cut is read whole from the file it names (whole_report) and gives the lines of the whole.

    `info`: one line per material with its bytes `of <limit>`; a value the gate could not derive is printed as
    `not measured`, and the skills' line says which of the gate's `plugins` and `switchedOff` are (the sizes
    leave out the first and include the second).
    The notebook's line says which form loads as the gate reports it (`notebookForm`, in
    NOTEBOOK_FORMS' words) and adds the bytes of the notebook itself (`notebookWhole`); a key the gate does not
    send adds nothing. `over`: a material whose size and limit are both whole numbers in that text, the size the
    larger; the line says what to shorten, and under an outline over its limit the gate's parts follow
    (outline_parts). Nothing else is a finding: not a name the gate lists in its `over`, not a size without a
    limit, not a limit without a size, and not a whole notebook the instruction file's line asks for
    (`notebookLine` is `notebook` and `notebookForm` is `whole`: one `info` line, whole_notebook_line; none for a
    notebook that has no outline, and none where nothing loads). Where the gate's `over` differs from what the
    numbers give, one line says so. `unrun`: the check was not made, and the line says why and what to do; a
    section holds at most one. That is text that is no JSON object or holds no sizes, a gate that names no limits
    (an older one) or limits that cannot be read (the sizes are still printed), and a check made in part: a
    measured size of STARTUP_MATERIALS without a limit, or a limit whose material has no size (a material that
    is not measured or not there needs no limit, except the notebook, which needs its limit whatever the gate gives
    for its size unless the gate's form says that nothing of it loads), and a notebook that is `not measured`
    (NOTEBOOK_UNMEASURED: the gate's `context --check` exits 1 for it; with limits missing too, all of them or
    the notebook's, the one line gives both reasons), and a cut report whose whole cannot be read: what is left of
    it is printed, and the last line says that its count is of that alone. So a DDL project's section that holds no
    `unrun` held what loads of the notebook against its limit. The caller counts `over` and `unrun` as not OK only
    with strict. Only the gate's own answer `{"project": false}` means there is nothing to check.
    """
    try:
        data = json.loads(text)
    except (ValueError, TypeError, RecursionError):
        data = None
    if not isinstance(data, dict):
        return [("unrun", f"{STARTUP_UNRUN}: the installed gate printed no JSON object (run install)")]
    if len(data) == 1 and data.get("project") is False:  # the gate's whole answer outside a DDL project
        return [("info", "start-up: the current directory is not a DDL project, so nothing is measured")]
    data, cut = whole_report(data)
    sizes = data.get("startup")
    if not isinstance(sizes, dict):
        none = "the installed gate's output holds no sizes (run install)"
        return [("unrun", f"{STARTUP_UNRUN}: {cut or none}")]
    limits, unread = data.get("limits"), ""
    if limits is None:
        unread = cut or "the installed gate names no limits, an older gate (run install)"
    elif not (isinstance(limits, dict)
              and all(STARTUP_NAME.fullmatch(name) and is_size(limit) for name, limit in limits.items())):
        unread = "the installed gate's limits cannot be read (run install)"
    if unread:
        limits = {}
    words, lines, found, unlimited, unsized = startup_words(key), [], [], [], []
    why = [cut] if cut and cut != unread else []
    # Beside `startup`, for the notebook: which form loads, and the bytes of the notebook itself.
    form, whole = data.get("notebookForm"), data.get("notebookWhole")
    form = form if isinstance(form, str) and form in NOTEBOOK_FORMS else None
    # A material only a newer gate limits is checked by its numbers too; its name is all doctor has for it.
    for name in STARTUP_MATERIALS + tuple(name for name in limits if name not in STARTUP_MATERIALS):
        what, shorten = words.get(name, (name, "the installed gate limits it; this doctor does not know where it lives"))
        value, limit, more = sizes.get(name), limits.get(name), ""
        if name == "notebook":
            what += f" ({NOTEBOOK_FORMS[form]})" if form else ""
            more = f"; the notebook itself is {whole} B" if is_size(whole) else ""
            shorten = OUTLINE_SHORTEN if form == "outline" else shorten
        if name == "skills":  # {count, bytes, notOffered, plugins, switchedOff}: the bytes of the descriptions
            group = value if isinstance(value, dict) else {}
            value, count, kept_back = group.get("bytes"), group.get("count"), group.get("notOffered")
            # Claude Code offers the model no skill that says `disable-model-invocation: true`: the gate leaves
            # those out of count and bytes and says how many they are. Any other value there is passed over.
            told = ([f"{count} skill{'' if count == 1 else 's'}"] if is_size(count) else []) \
                + ([f"{kept_back} not offered to the model"] if is_size(kept_back) and kept_back else [])
            what += f" ({'; '.join(told)})" if told else ""
            if group.get("plugins") == NOT_MEASURED:
                more = "; those of plugins not measured"
            if group.get("switchedOff") == NOT_MEASURED:  # in count and bytes: the gate reads no settings file
                more += "; those the host's settings switch off are included, how many not measured"
        if value == NOT_MEASURED:  # never held against a limit, which for the notebook is a check not made
            why += [NOTEBOOK_UNMEASURED] if name == "notebook" else []
            lines.append(("info", f"{what}: {NOT_MEASURED}{more}"))
        elif not is_size(value):
            unsized += [name] if limit is not None else []
            lines.append(("info", f"{what}: no size in the installed gate's output{more}"))
        elif limit is None:  # one of STARTUP_MATERIALS: any other name comes from the limits
            unlimited += [] if unread else [name]
            lines.append(("info", f"{what}: {value} B{more}"
                                  + ("" if unread else " (no limit in the installed gate's output)")))
        elif value > limit:
            found.append(name)
            lines.append(("over", f"{what}: {value} of {limit} B{more}; {shorten}"))
        else:
            lines.append(("info", f"{what}: {value} of {limit} B{more}"))
        # What loads of the notebook is held against its limit or the check was not made: without a size too, a
        # gate that gives no limit for it has checked nothing of it, unless it says that nothing loads.
        if name == "notebook" and form != "none" and limit is None and not is_size(value) and not unread:
            unlimited.append(name)
        if name == "notebook" and form == "outline" and name in found:
            lines += outline_parts(data)
        elif name == "notebook" and form == "whole" and data.get("notebookLine") == "notebook":
            lines.append(("info", whole_notebook_line(key)))
    if unread:
        return lines + [("unrun", f"{STARTUP_UNRUN}: {'; '.join([unread] + why)}")]
    listed, counted = data.get("over"), "doctor counts by the sizes and limits"
    if cut and "over" not in data:
        pass  # left out with the rest: the line about the cut says so
    elif not (isinstance(listed, list) and all(isinstance(name, str) and STARTUP_NAME.fullmatch(name) for name in listed)):
        lines.append(("info", f"start-up: the installed gate's `over` is not a list of names; {counted}"))
    elif set(listed) != set(found):
        lines.append(("info", f"start-up: the installed gate lists {', '.join(dict.fromkeys(listed)) or 'nothing'} as over, "
                              f"its sizes and limits give {', '.join(found) or 'nothing'}; {counted}"))
    missing = ([f"no limit for {', '.join(unlimited)}"] if unlimited else []) \
        + ([f"a limit without a size for {', '.join(unsized)}"] if unsized else [])
    why = ([f"the installed gate gives {' and '.join(missing)} (run install)"] if missing else []) + why
    if why:  # one line for the section, however many materials and reasons
        lines.append(("unrun", f"{STARTUP_UNRUN}: {'; '.join(why)}"))
    lines.append(("info", f"start-up: {len(found)} over a limit{' in what the cut report holds' if cut else ''} "
                          f"({'counted' if strict else 'not counted'})"))
    return lines


def installed_gate(key, seconds, *words):
    """Run the installed gate of host `key` with `words` in the current directory: (what it printed, None), or
    (None, why there is no answer) when it is not installed, does not answer in `seconds` or fails."""
    gate = home() / RUNTIMES[key]["home"] / "hooks" / GATE_MARK
    if not os.path.isfile(gate):
        return None, f"{pretty(gate)} is not installed"
    return isolated_python(gate, seconds, str(gate), *words)


def isolated_python(code, seconds, *words):
    """Run this Python with `-I` and `words` in the current directory to ask the installed file `code`: (what it
    printed, None), or (None, why there is no answer, naming that file) when it does not answer in `seconds` or fails."""
    try:  # no input: a gate that does not know the subcommand must not wait for a hook's payload
        proc = subprocess.run([sys.executable, "-I", *words], stdin=subprocess.DEVNULL, capture_output=True,
                              encoding="utf-8", errors="replace", timeout=seconds)
    except subprocess.TimeoutExpired:
        return None, f"{pretty(code)} did not answer in {seconds} seconds"
    except (OSError, ValueError) as error:
        return None, f"{pretty(code)}: {getattr(error, 'strerror', None) or type(error).__name__}"
    if proc.returncode != 0:
        said = (proc.stderr.strip() or proc.stdout.strip() or "it printed nothing").splitlines()[-1].strip()
        return None, f"{pretty(code)} exited {proc.returncode}: {said[:200]}"
    return proc.stdout, None


def doctor_startup(keys, report, strict=False):
    """Print what a session of each host starts with in the project of the current directory, as that host's
    installed gate measures it (startup_lines).

    Like the exit audit's, the findings carry their own status word and stay out of the OK and not OK counts,
    and a check that could not run is information: a gate that is not installed, fails, does not answer or
    prints what cannot be read gets one line that says why and what to do. With strict each material over its
    limit counts as not OK, and so does each check that could not run: strict must not pass what it has not
    checked. Returns the counts per status.
    """
    counts = {"over": 0, "unrun": 0}

    def note(status, text):  # the field note's link names a counted line without what the gate printed
        if status in counts:
            counts[status] += 1
        if status == "unrun":
            report.fail(text, STARTUP_UNRUN) if strict else report.info(text)
            return
        if strict and status == "over":
            report.counted(f"start-up: {text.split(': ', 1)[0]} over its limit")
        report.line(status, text)

    for key in keys:
        print(f"== start-up ({RUNTIMES[key]['label']})")
        printed, why = installed_gate(key, STARTUP_TIMEOUT, "context", "--startup", "--runtime", key, "--cwd", os.getcwd())
        if why:
            note("unrun", f"{STARTUP_UNRUN}: {why} (run install)")
            continue
        for status, text in startup_lines(key, printed, strict):
            note(status, text)
    return counts


def doctor_project(keys, report, strict=False):
    """Print what the gate's `status` says of the current directory, one line each: whether it is a DDL project
    and by which line of which instruction file, then the mandates and the open questions.

    In a DDL project the gate adds a line for a host that has no instruction file of its own beside the one with
    the marker (HOST_FILE_LINE): that host's sessions start there without the project's instructions. The line is
    printed for a selected host only: a run for one host says nothing of the other host's file. Like the exit
    audit's findings it is information; with strict it is not OK.

    The two Turn lines follow (TURN_CONTRACT_LINE, TURN_HOSTS_LINE). Contract keys at fault leave the project without
    a Turn, and a guidance Turn line in one host's files alone leaves the other host's sessions outside it (the
    same Turn on either host): each is information, with strict not OK, the one-host line printed and counted
    only when the host that lacks it is selected. doctor never uses the network, so whether the Card repository is
    private is left to preparing a Turn mandate.

    The gate prints those lines right after its first one, in that order, and only in a DDL project. They are read
    there alone, under a first line that is whole (PROJECT_LINE): a line of their shape anywhere else, which the
    name of a directory with a line break in it can put into the status, is information like every other line and
    is never counted.

    Returns whether the current directory is a DDL project.
    """
    status = subprocess.run([sys.executable, "-I", str(ROOT / "tools/ddl_gate.py"), "status", "--cwd", os.getcwd()],
                            capture_output=True, text=True)
    # One line per check: a status that prints several lines (it adds mandate lines when a mandate exists) keeps the column.
    lines = status.stdout.strip().splitlines() or [f"DDL project: unknown ({status.stderr.strip() or status.returncode})"]
    # caught: index: the host a line read in its place names as at fault ("" for the contract, which is the project's).
    # named: index: the line's name in the field note's link, without the file names and keys it quotes.
    caught, named, place = {}, {}, lines + [""] * 3  # place: the lines, a place past the last one empty
    if PROJECT_LINE.fullmatch(lines[0]):
        at = 1
        found = HOST_FILE_LINE.fullmatch(place[at])
        if found:
            caught[at], named[at], at = found.group(1), f"Instruction file: none for {found.group(1)}", at + 1
        found = TURN_CONTRACT_LINE.fullmatch(place[at])
        if found:
            caught[at], named[at] = "" if found.group(1) else None, "Turn contract: keys missing"
            found = TURN_HOSTS_LINE.fullmatch(place[at + 1])  # the host that lacks it is the one not named
            caught[at + 1] = found and found.group(1) and next(host for host in RUNTIMES if host != found.group(1))
            named[at + 1] = found and f"Turn line: {found.group(1)} only"
    for index, line in enumerate(lines):
        host = caught.get(index)
        if line == WATCH_OFF_LINE and index and PROJECT_LINE.fullmatch(lines[0]):
            report.good("Another project's Watch will not read this project (→ DDL-WATCH: off)")  # its choice, no problem
        elif host is None:
            report.info(line)
        elif not host or host in keys:
            report.fail(line, named[index]) if strict else report.info(line)
    return bool(PROJECT_LINE.fullmatch(lines[0]))


# What doctor checks of the gate itself: its rules in every case of its deciding part (`validate --rules`, gate_rules;
# not again in a signed version as it was published) and the examples of its reading part (gate_suite), what no table
# decides and what a host's records or this machine's Git could change; the rest of the gate's suite is its source's,
# run when the gate changes.
# One shard of those examples: load tools/test_ddl_gate.py from its installed path, run every N-th test of the sorted
# test IDs of the classes its READING_TESTS names (round robin, so the shards are even; all of its tests when it names
# none), and print one tally line, the tests run and any that failed, then why each failed.
SHARD_TALLY = "DDL-GATE-SHARD"
GATE_SHARD = r"""
import importlib.util, io, os, sys, unittest
path, index, count = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
sys.path.insert(0, os.path.dirname(path))
spec = importlib.util.spec_from_file_location("test_ddl_gate", path)
module = importlib.util.module_from_spec(spec)
sys.modules["test_ddl_gate"] = module
spec.loader.exec_module(module)


def flat(suite):
    for test in suite:
        if isinstance(test, unittest.TestSuite):
            yield from flat(test)
        else:
            yield test


names = getattr(module, "READING_TESTS", None)
loaded = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(name, module) for name in names) if names \
    else unittest.defaultTestLoader.loadTestsFromModule(module)
tests = sorted(flat(loaded), key=lambda test: test.id())
mine = unittest.TestSuite(test for number, test in enumerate(tests) if number % count == index)
why = io.StringIO()
result = unittest.TextTestRunner(stream=why, verbosity=0).run(mine)
bad = [test for test, _ in result.failures + result.errors] + result.unexpectedSuccesses
bad = dict.fromkeys(getattr(test, "test_case", test).id() for test in bad)  # a test once, whatever parts of it failed
sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
print(" ".join([TALLY, "ran", str(result.testsRun), *bad]), flush=True)
if bad:
    print(why.getvalue(), flush=True)
sys.exit(0 if result.wasSuccessful() else 1)
""".replace("TALLY", repr(SHARD_TALLY))


CHECK_NICENESS = 10  # that of the gate's own checks (tools/ddl_run.py)


def low_priority(command):
    """The command that runs `command`, and what it starts, at CHECK_NICENESS, so that the hooks of the conversations
    working beside doctor go first: through the system's `nice`, which then becomes the program. `command` itself
    where doctor already runs at that niceness, where the system has no `nice` (Windows), and where it lets nobody
    change a niceness (Codex's sandbox)."""
    try:
        more = CHECK_NICENESS - os.nice(0) if hasattr(os, "nice") and shutil.which("nice") else 0
    except OSError:
        more = 0
    return ["nice", "-n", str(more), *command] if more > 0 else command


def rules_state(disposable):
    """The state directory doctor's rules check keeps the lock of its place in: the user's own (state_base of
    tools/ddl_gate_core.py) where there is one, so that it takes its turn with the user's other checks, else
    `disposable`, since doctor leaves nothing behind."""
    own = os.environ.get("DDL_GATE_STATE_DIR") or os.path.join(tempfile.gettempdir(), "ddl-gate")
    return own if os.path.isdir(own) else disposable


def gate_rules():
    """Run the gate's rules check, `validate --rules` of the installed tools/ddl_gate.py in DDL's own directory:
    (passed, the text doctor prints after the command: `OK`, or `FAILED:` and its last line with the rules it names
    broken; the last line it wrote on standard error and its exit code where it printed nothing). It reads the rules and the gate's code and writes nothing but the lock of its place (rules_state); a
    disposable mandate store is given all the same. A check that cannot run, ends otherwise than RULES_OK or takes more than
    RULES_SECONDS, a wait for another rules check included, is not OK. What it says on standard error, that it waits
    among it, comes out as it says it."""
    heard, (source, sink) = [], os.pipe()

    def pass_on():
        with open(source, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                heard.extend([line.strip()] if line.strip() else [])
                with contextlib.suppress(OSError, ValueError, AttributeError):  # nobody may be there to hear it
                    sys.stderr.write(line)
                    sys.stderr.flush()
    listener = threading.Thread(target=pass_on, daemon=True)
    listener.start()
    with tempfile.TemporaryDirectory(prefix="ddl-doctor-rules-") as store:
        try:
            done = subprocess.run(low_priority([sys.executable, "-I", str(ROOT / "tools/ddl_gate.py"), "validate",
                                                "--rules"]),
                                  stdout=subprocess.PIPE, stderr=sink, text=True, cwd=ROOT, timeout=RULES_SECONDS,
                                  env=dict(os.environ, DDL_GATE_GRANT_DIR=store, DDL_GATE_STATE_DIR=rules_state(store)))
        except (OSError, subprocess.SubprocessError) as exc:
            return False, f"FAILED: {type(exc).__name__}: {exc}"
        finally:
            os.close(sink)
            listener.join(5)  # what the check started ends within a second of it
    lines = (done.stdout or "").splitlines()
    if done.returncode == 0 and lines[-1:] == ["RULES_OK"]:
        return True, "OK"
    said = lines[-1:] or heard[-1:] + [f"exit {done.returncode}"]
    broken = [line.split(": ")[1] for line in lines if line.startswith("Broken: ")]  # Broken: <name>: <sentence>
    return False, "FAILED: " + ", ".join(said + broken)


RULES_SECONDS = 2700  # the rules check of every case takes minutes, after a wait for another's end


def gate_suite():
    """Run the examples of the gate's reading part: (passed, the text doctor prints after the file name: `OK`, or
    `FAILED:`, the file that keeps why, the failing test IDs and when to run doctor again). They run in min(CPU count, 8) processes, each
    loading the installed tools/test_ddl_gate.py and running every N-th of the sorted test IDs of the classes its
    READING_TESTS names, each with a disposable mandate store of its own, so no test of the gate can write into the
    durable one. A shard that crashes or prints no tally is not OK, and the last line it wrote says why."""
    count = min(os.cpu_count() or 2, 8)
    path = str(ROOT / "tools/test_ddl_gate.py")
    failing, crashed, why, kept = [], 0, "", []
    with tempfile.TemporaryDirectory(prefix="ddl-doctor-grants-") as tmp:
        shards = []
        for index in range(count):
            store = os.path.join(tmp, f"grants-{index}")
            os.mkdir(store)
            # a file: no pipe fills up
            out = open(os.path.join(tmp, f"shard-{index}.out"), "w+", encoding="utf-8", errors="replace")
            shards.append((out, subprocess.Popen(low_priority([sys.executable, "-I", "-c", GATE_SHARD, path, str(index),
                                                               str(count)]),
                                                 stdout=out, stderr=subprocess.STDOUT, text=True, cwd=ROOT,
                                                 env=dict(os.environ, DDL_GATE_GRANT_DIR=store))))
        for out, proc in shards:
            code = proc.wait()
            out.seek(0)
            said = out.read().splitlines()
            tallies = [line.split() for line in said if line.startswith(SHARD_TALLY + " ran ")]
            out.close()
            kept += said if code != 0 or not tallies else []
            if not tallies:
                crashed += 1
                why = why or "".join(f" ({line})" for line in said[-1:])
                continue
            failing += tallies[-1][3:]
            crashed += code != 0 and not tallies[-1][3:]
    if not failing and not crashed:
        return True, "OK"
    parts = failing + ([f"{crashed} shard(s) crashed{why}"] if crashed else [])
    for old in pathlib.Path(tempfile.gettempdir()).glob("ddl-doctor-tests-*.txt"):  # of an earlier day: read by now
        with contextlib.suppress(OSError):
            if time.time() - old.lstat().st_mtime > 24 * 60 * 60:
                old.unlink()
    reasons, name = tempfile.mkstemp(prefix="ddl-doctor-tests-", suffix=".txt")
    with open(reasons, "w", encoding="utf-8") as fh:
        fh.write("\n".join(kept) + "\n")
    return False, f"FAILED: why is in {pretty(name)}: " + ", ".join(parts) + \
        "; on a busy machine, a run when it is quieter tells more"


def version_text(version):
    """A version tuple as Python writes it: (3, 11) as 3.11."""
    return ".".join(str(part) for part in version)


def older_python(argv):
    """The line for install or doctor run by a Python older than MINIMUM_PYTHON: the least one, the version and the
    path that ran, and the command that runs it again under a newer interpreter."""
    least = version_text(MINIMUM_PYTHON)
    again = " ".join(shlex.quote(word) for word in [str(ROOT / "bin" / "ddl_setup.py"), *argv])
    return (f"DDL needs Python {least} or later, and this is Python {version_text(sys.version_info[:3])} at "
            f"{sys.executable or 'an unknown path'}; run it again with a newer interpreter: "
            f"<path to python{least} or later> {again}")


VERSION_PROBE = "import sys; print('%d.%d.%d' % sys.version_info[:3])"


def python_version(path):
    """(the version of the interpreter at `path` as a tuple, None), or (None, why it could not be told)."""
    try:
        proc = subprocess.run([path, "-I", "-c", VERSION_PROBE], stdin=subprocess.DEVNULL, capture_output=True,
                              text=True, timeout=10)
    except subprocess.TimeoutExpired:
        return None, "it did not answer within 10 seconds"
    except OSError as error:
        return None, error.strerror or type(error).__name__
    found = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)\s*", proc.stdout)
    if proc.returncode or not found:
        return None, "it did not print its version"
    return tuple(int(part) for part in found.groups()), None


def hook_interpreters(settings):
    """The interpreters the DDL hook commands in settings begin with, each once in the order met; None stands for a
    first word that cannot be read."""
    found = []
    for groups in section(settings, "hooks").values():
        for group in groups if isinstance(groups, list) else []:
            for hook in group["hooks"] if is_ddl_group(group) else []:
                command = started_command(hook) if isinstance(hook, dict) else None
                if isinstance(command, str) and GATE_MARK in command:
                    word = command_interpreter(command)[0]
                    if word not in found:
                        found.append(word)
    return found


def doctor_hook_python(settings_path, settings, report):
    """The interpreter the installed hook commands name must be there and be MINIMUM_PYTHON or later. A bare name is
    not OK either: the host runs whichever comes first on its own PATH, which can be an older one (macOS
    /usr/bin/python3 is 3.9, and a host's PATH can begin with /usr/bin)."""
    least = version_text(MINIMUM_PYTHON)
    for word in hook_interpreters(settings):
        said = f"{pretty(settings_path)}: the hook commands run {word}"
        if word is None:
            report.fail(f"{pretty(settings_path)}: a hook command's first word cannot be read (run install)")
        elif not os.path.dirname(word):
            report.fail(f"{said}, whichever comes first on the host's PATH, which may be older than Python {least} "
                        "(run install to name the interpreter's path)")
        elif not (os.path.isfile(word) and os.access(word, os.X_OK)):
            report.fail(f"{said}, which is missing (run install under Python {least} or later)")
        else:
            version, problem = python_version(word)
            if version is None:
                report.fail(f"{said}, whose version could not be told ({problem})")
            elif version < MINIMUM_PYTHON:
                report.fail(f"{said}, which is Python {version_text(version)}, older than {least} "
                            f"(run install under Python {least} or later)")
            else:
                report.good(f"{said} (Python {version_text(version)})")


def cmd_doctor(args, report):
    keys = selected_runtimes(args)
    came_from = link_base()
    for key in keys:
        rt = RUNTIMES[key]
        base = home() / rt["home"]
        print(f"== {rt['label']} ({pretty(base)})")
        made = copies_made(base)
        for rel, src in rt["links"].items():
            link = base / rel
            source = came_from / src
            if not source.exists() and not os.path.lexists(link) and pathlib.PurePosixPath(rel).name in OPTIONAL_HOOK_FILES:
                continue  # a build from a checkout without a release tag writes no RELEASE
            if leads_to(link, source) and source.exists():
                report.good(f"{pretty(link)} -> {src}")
            elif os.path.islink(link):
                report.fail(f"{pretty(link)} -> {os.readlink(link)} (expected {source})")
            elif rel in made and is_own_copy(link, source, made[rel]):
                if digest(link) == digest(source):
                    report.good(f"{pretty(link)} is a copy of {src}")
                else:
                    report.fail(f"{pretty(link)} differs from {src} (run install)")
            elif os.path.exists(link):
                report.fail(f"{pretty(link)} is not a symlink")
            else:
                report.fail(f"{pretty(link)} missing")
        for rel, (src, _) in rt["copies"].items():
            path = base / rel
            wanted = file_bytes(ROOT / src)
            state, found = installed_copy(path)
            name = placed(path)
            if state == "marked" and wanted is not None and found == COPY_MARK + b"\n" + wanted:
                report.good(f"{name} is a copy of {src}")
            elif state == "marked":
                report.fail(f"{name} differs from {src} (run install)")
            elif state == "link":
                report.fail(f"{name} -> {found}: {rt['label']} does not open this file through a link "
                            "(run install to put a copy in its place)")
            elif state == "other":
                report.fail(f"{name} is not DDL's copy (once you say so, an agent moves it away and installs)")
            elif state == "unseen":
                report.fail(f"{name} cannot be looked at ({found})")
            else:
                report.fail(f"{name} missing (run install)")
        doctor_retired(rt, base, report)
        settings_path = base / rt["settings"]
        fragment = fragment_for(rt)
        settings, problem = user_settings(settings_path)
        problem = problem or misplaced(settings, fragment)
        if problem:  # one line names the file and what is wrong with it; the other checks go on
            report.fail(f"{pretty(settings_path)} is {problem}")
            continue
        present, missing, differing = merged_state(settings, fragment)
        for p in present:
            report.good(f"{pretty(settings_path)}: {p}")
        for m in missing:
            report.fail(f"{pretty(settings_path)}: {m} missing (run install)")
        for d in differing:
            report.info(f"{pretty(settings_path)}: {d} has another value (kept; DDL's is not applied)")
        doctor_hook_python(settings_path, settings, report)
        doctor_git_hooks(key, base, settings, report)
        doctor_ice(base, ROOT / rt["ice"], settings, rt["label"], report)
        if key == "codex":
            config = base / "config.toml"
            if "agents.max_concurrent_threads_per_session" not in toml_scalars(read_text(config)):
                report.info(f"{pretty(config)} does not set [agents] max_concurrent_threads_per_session (optional; SWARM uses max: 5)")
    updates.guard(ROOT, "doctor", report)
    print("== gate")
    in_project = doctor_project(keys, report, strict=args.strict)
    doctor_grant_store(report)
    doctor_clock(report)
    if in_project and "claude" in keys:  # the setting is Claude Code's
        doctor_seam(report)
    doctor_prices(keys, report)
    checks = [("python3 tools/ddl_gate.py validate --rules", gate_rules),
              ("python3 tools/test_ddl_gate.py (reading)", gate_suite)]
    if updates.as_published(ROOT, "tools"):  # the same rules on the same gate: a second run tells nothing
        report.good("the gate's rules: every case was checked before this update was published")
        del checks[0]
    for command, check in checks:
        passed, last = check()  # each takes many cores: one after the other
        (report.good if passed else report.fail)(f"{command}: {last}")
    doctor_startup(keys, report, strict=args.strict)
    doctor_exit_audit(keys, report, strict=args.strict)
    wrong = [line for line in report.failed if f" -> {NOT_CHECKED}: " not in line]  # a busy machine is no fault of DDL's
    if report.bad:
        note = " " + field_note_line(wrong) if wrong or not report.failed else ""
        print("Ask an agent to set right what is not OK, also where a line names something to run." + note)
    print(f"{report.ok} OK, {report.bad} not OK")
    return 1 if report.bad else 0


# The names of DDL's own files a failed check's line may hold at the end of a path; the field note's link keeps them.
NOTE_FILE_NAMES = frozenset(GATE_FILES + (DOOR[0], "VERSION", "RELEASE", "field_notes.json", "settings.json", "hooks.json",
                                          "config.toml", "SKILL.md", "explorer.md", "worker.md", "explorer.toml",
                                          "worker.toml", "CLAUDE.md", "AGENTS.md", "ddl.js", "start.sh"))


def check_name(text):
    """The words of a failed check's line for the field note's link. A path keeps its last part when that is one of
    DDL's own file names (NOTE_FILE_NAMES) or a skill directory of DDL's (SKILLS, under `skills`), with the colon or
    line number after it; any other path is left out whole, so that no home directory, user name or project name is
    in the link. A control character, a line separator or a lone surrogate (those visible() spells out) parts words
    and is left out."""
    words, dropping = [], False
    for word in "".join(" " if visible(char) != char else char for char in str(text)).split():
        if "/" not in word and "\\" not in word and not word.startswith("~"):
            # A path with spaces in it splits into words without a slash: after a path left out, its words are
            # left out too, up to the one that ends it with a colon, or to the end of the line.
            if dropping:
                dropping = not word.endswith(":")
            else:
                words.append(word)
            continue
        parts = re.split(r"[/\\]", word)
        name = re.match(r"(.*?)((?::\d+)?[:;,.)]*)$", parts[-1]).group(1)
        if name in NOTE_FILE_NAMES or name in SKILLS and parts[-2:-1] == ["skills"]:
            words.append(parts[-1])
            dropping = False
        else:
            dropping = not word.endswith(":")
    return " ".join(words)[:80] or "a check"


def ddl_release():
    """The release this checkout is: its newest release tag, else the one its last commit names (`Release v12`, as the
    published DDL's do), else its short commit, else "unknown"."""
    for args in (["describe", "--tags", "--abbrev=0", "--match", "v[0-9]*"], ["log", "-1", "--format=%s"],
                 ["rev-parse", "--short", "HEAD"]):
        try:
            got = subprocess.run(["git", "-C", str(ROOT)] + args, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        except OSError:
            return "unknown"
        text = got.stdout.decode(errors="replace").strip()
        if args[0] == "log":
            text = (re.fullmatch(r"Release (v[0-9]+)", text) or ("", ""))[1]
        if got.returncode == 0 and text:
            return text
    return "unknown"


def field_note_line(failed):
    """One line with a link that opens a new public issue, prefilled with what doctor found. Nothing is sent; the
    person reads the text in the form before sending it. No path, user name or project name is in it, and of a file
    name only DDL's own (check_name). When no line is named, the title and the list say not OK."""
    names = [check_name(t) for t in failed] or ["not OK"]
    body = "\n".join(["Checks that were not OK:"] + [f"- {n}" for n in names[:10]] + [
        "", f"DDL: {ddl_release()}", f"OS: {platform.system()} {platform.release()}",
        f"Python: {version_text(sys.version_info[:3])}", "",
        "Written by doctor; the sender reads it before sending."])
    query = urllib.parse.urlencode({"template": "field-note.yml", "title": f"doctor: {names[0]}", "body": body},
                                   quote_via=urllib.parse.quote)
    return ("To tell DDL about this, open "
            f"(nothing is sent until you submit): https://github.com/SnowLightPath/DDL/issues/new?{query}")


def link_on_the_way(path, top):
    """The first link among the directories below top that lead to path, None when there is none: what is behind
    it is kept elsewhere and may be used by others too."""
    return next((folder for folder in reversed(path.parents) if top in folder.parents and os.path.islink(folder)), None)


def project_settings(dest, rt):
    """The settings file `install --project` gives one host in the project at dest."""
    return dest / rt["project_dst"] / pathlib.PurePosixPath(rt["fragment"]).relative_to(rt["project_src"])


def project_wiring(dest, rt, built, report):
    """Take DDL's entries out of one host's settings file in the project at dest: ("done", whether there were any),
    or ("stopped", why) with the file as it was. Where it stops, the file may still name the gate."""
    path = project_settings(dest, rt)
    settings, problem = user_settings(path)
    if problem:
        return "stopped", f"{path} is {problem}"
    if not is_wired(settings):
        return "done", False
    fragment = json.loads(built[rt["fragment"]].decode("utf-8"))
    cleaned = unmerge(settings, fragment, before_ddl(path)[1])
    for key in FRAGMENT_WORDS & set(cleaned):
        if cleaned[key] == fragment.get(key):
            del cleaned[key]
    if cleaned == settings:
        return "done", False
    link = path if os.path.islink(path) else link_on_the_way(path, dest)
    if link:
        return "stopped", f"{path} is reached through the link {link}, which others may use too"
    unkept = keep_strangers(path, settings, cleaned, fragment, report)
    if unkept:
        return "stopped", unkept
    say_kept(path, cleaned, fragment, report)
    if cleaned:
        write_json(path, cleaned, report, backup=False)
        report.good(f"unmerge {path}" + (" (only a description is left in it: an agent deletes the file once you say that is not yours)"
                                         if set(cleaned) <= FRAGMENT_WORDS else ""))
    else:
        remove_copy(path, dest, report)
        report.good(f"remove {path} (only DDL entries were in it)")
    return "done", True


def remove_copy(path, dest, report):
    """Remove one file of DDL's below dest, and each directory above it that is empty then: DDL's file was in it."""
    if report.dry_run:
        return
    path.unlink()
    for folder in path.parents:
        if folder == dest or not is_empty_directory(folder):
            return
        folder.rmdir()


def uninstall_project(args, report):
    """Take out of a project what `install --project` copied there: a file only while it is the one this checkout
    writes, byte for byte, and DDL's entries of the settings files. Everything else stays and is named, since a
    file kept costs one deletion by hand and a file of the person's that is gone may be gone for good
    (tools/fixtures/rulings/project-removal.md)."""
    dest = pathlib.Path(args.project).resolve()
    if not dest.is_dir():
        raise SystemExit(visible(f"{dest}: not a directory"))
    if same_file(dest, home()):  # its .claude/ and .codex/ are the user level's, links into dist/ among them
        raise SystemExit(visible(f"{dest} is your home directory, not a project; to take DDL out there, run uninstall "
                                 "without --project"))
    chosen = [k for k in RUNTIMES if getattr(args, k)] or list(RUNTIMES)
    built = {f"dist/{rel}": data for rel, data in build_module().generate(ROOT).items()}  # in memory: dist/ stays as it is
    refused, found = 0, False
    for key in chosen:
        rt = RUNTIMES[key]
        print(visible(f"== {rt['label']} in {dest}"))
        earlier = later_backups(project_settings(dest, rt))
        # The wiring goes first: hooks that name a gate which is gone would stop every tool call in the project, so
        # where the settings cannot be cleaned nothing else of this host is touched.
        state, detail = project_wiring(dest, rt, built, report)
        if state == "stopped":
            report.fail(f"{detail}; nothing of {rt['label']} is removed in this project")
            refused, found = refused + 1, True
            continue
        found = found or detail
        failed, seen = project_files(dest, rt, built, earlier, report)
        refused, found = refused + failed, found or seen
    if not found:
        report.info(f"{dest} holds nothing that install --project copied there")
    project_stays(dest, chosen, report)
    return 1 if refused else 0


def project_files(dest, rt, built, earlier, report):
    """Remove one host's untouched copies below dest and name what stays: (places that may not be looked at, whether
    anything of DDL's or in its place was there). `earlier` are the settings file's later backups that stood there
    before this run: the one this run made has its line already (keep_strangers)."""
    top = dest / rt["project_dst"]
    sources = {rel: data for rel, data in built.items() if rel.startswith(rt["project_src"] + "/")
               and rel not in (rt["fragment"], ice_copy(rt), f"{rt['project_src']}/{rt['instruction']}")}
    hooks = pathlib.PurePosixPath(rt["fragment"]).parent / "hooks"
    # Files another version or build wrote and this one does not: nothing here says what they held, so they stay.
    for rel in [str(hooks / name) for name in OPTIONAL_HOOK_FILES] + [rel for rel, _ in rt["retired"].values()]:
        sources.setdefault(rel, None)
    copies = {top / pathlib.PurePosixPath(rel).relative_to(rt["project_src"]): data for rel, data in sources.items()}
    refused, found, links = 0, False, set()
    for path, data in sorted(copies.items()):
        link = link_on_the_way(path, dest)
        if link:
            if link not in links:
                report.info(f"{link} is a link; what is behind it is left in place")
            links.add(link)
            found = True
            continue
        state, detail = installed_copy(path)
        if state == "absent":
            continue
        found = True
        content = file_bytes(path)
        if state == "unseen":
            report.fail(f"{path} cannot be looked at ({detail}); left in place")
            refused += 1
        elif state == "link":
            report.info(f"{path} is a link, not DDL's copy; left in place")
        elif content is None:
            report.info(f"{path} is no file that can be read, so nothing says it is DDL's; left in place")
        elif data is None:
            report.info(f"{path} is no file this DDL writes (yours, or from another DDL version); left in place (an "
                        "agent deletes it once you say it is not yours)")
        elif content == data:
            remove_copy(path, dest, report)
            report.good(f"remove {path}")
        else:
            report.info(f"{path} differs from the file this DDL writes (changed here, or from another DDL version); "
                        "left in place (an agent deletes it once you say you did not change it)")
    settings = project_settings(dest, rt)
    backups = {backup_path(path): path for path in [*copies, settings] if not link_on_the_way(path, dest)}
    backups.update({backup: settings for backup in earlier if not link_on_the_way(settings, dest)})
    for backup, path in sorted(backups.items()):
        if os.path.lexists(backup):
            report.info(f"{backup} is what stood there before DDL replaced it (yours, or an older DDL's); left in place "
                        f"(once you want something of it back, an agent takes that into {path.name}, where what you changed "
                        "since and what DDL took out stay as they are)")
            found = True
    # A file of another origin inside a skill's folder of DDL's keeps that folder.
    skills = {folder for path in copies for folder in path.parents
              if top in folder.parents and folder.parent.name == "skills" and not link_on_the_way(folder / "file", dest)}
    named = {*copies, *backups}
    for folder in sorted(skills):
        others = sorted(str(pathlib.Path(where, name).relative_to(folder)) for where, _, names in os.walk(folder)
                        for name in names if pathlib.Path(where, name) not in named)
        if others:
            report.info(f"{folder} also holds {', '.join(others)}, which this DDL does not write; left in place")
            found = True
    return refused, found


def project_stays(dest, keys, report):
    """Name the person's own files in a project, which uninstall never touches, and what ends DDL there."""
    files = [name for key in keys for name in INSTRUCTION_FILES[key] if os.path.lexists(dest / name)]
    marked = [name for name in files if any(line.strip() in MARKERS for line in read_text(dest / name).splitlines())]
    own = files + [name for name in ("design.md", "design-history.md") if os.path.lexists(dest / name)]
    records = os.path.lexists(dest / ".ddl")
    if own or records:
        report.info(f"yours and left as they are: {', '.join(own + ['.ddl/'] * records)}")
    if marked:
        report.info(f"DDL ends here once {LINES_OF_DDL} and what else speaks of DDL are out of "
                    f"{' and '.join(marked)} (the whole file where it is only DDL's template): an agent does it when asked")
    if records:
        report.info(".ddl/ holds DDL's records of this project and may hold work trees with unfinished work "
                    "(.ddl/trees): an agent looks there before it deletes it")


def cmd_uninstall(args, report):
    if args.project:
        return uninstall_project(args, report)
    forget_clicked(report)
    refused = 0  # settings files whose fragment could not be removed, and copies whose place may not be looked at
    for key in selected_runtimes(args):
        if not args.dry_run:
            updates.unfinished(ROOT, ended=[key])
        rt = RUNTIMES[key]
        base = home() / rt["home"]
        print(f"== {rt['label']} ({pretty(base)})")
        settings_path = base / rt["settings"]
        settings, problem = user_settings(settings_path)
        fragment = fragment_for(rt) if settings else {}
        cleaned = unmerge(settings, fragment, before_ddl(settings_path)[1]) if settings else settings
        if not problem:
            change = ice.plan(base, ROOT / rt["ice"], cleaned, "uninstall")
            if change.problem:
                finish_ice(change, report)
                refused += 1
                continue
        # The backup comes before anything goes: settings that must stay as they are still name the gate, and a hook
        # whose gate is gone stops every tool call.
        unkept = keep_strangers(settings_path, settings, cleaned, fragment, report) if settings else None
        if unkept:
            report.fail(f"{unkept}; nothing of {rt['label']} is removed")
            refused += 1
            continue
        if cleaned != settings and is_wired(settings):
            say_kept(settings_path, cleaned, fragment, report)
        made = copies_made(base)
        for rel, src in rt["links"].items():
            link = base / rel
            if os.path.islink(link) and points_at_ddl(link, src):
                if not report.dry_run:
                    link.unlink()
                report.good(f"unlink {pretty(link)}")
            elif rel in made and is_own_copy(link, ROOT / src, made[rel]):
                if not report.dry_run:
                    shutil.rmtree(link) if link.is_dir() else link.unlink()
                report.good(f"remove {pretty(link)}")
            elif os.path.lexists(link):
                report.info(f"{pretty(link)} is not DDL's; left in place")
        for rel, (src, tracked) in rt["copies"].items():
            path = base / rel
            state, found = installed_copy(path)
            name = placed(path)  # a copy removed behind a linked directory is named where it really was
            if state == "link" and points_at_ddl(path, src):  # an install from before the copies left it
                if not report.dry_run:
                    path.unlink()
                report.good(f"unlink {name}")
            elif state == "marked" and after_mark(found) == file_bytes(ROOT / tracked):
                if not report.dry_run:
                    path.unlink()
                report.good(f"remove {name}")
            elif state == "marked":  # the marker line and other content: nothing says the difference is DDL's
                report.info(f"{name} differs from DDL's {tracked}; left in place (an agent deletes it once you want it gone)")
            elif state == "unseen":
                report.fail(f"{name} cannot be looked at ({found}); left in place")
                refused += 1
            elif state != "absent":
                report.info(f"{name} is not DDL's; left in place")
        note_copies(base, {}, report)
        for link in retired_links(base, rt):  # an install from before its retirement left it
            if not report.dry_run:
                link.unlink()
            report.good(f"unlink {pretty(link)}")
        for rel in ("skills", "agents", "hooks", "rules"):
            if is_empty_directory(base / rel) and not report.dry_run:
                (base / rel).rmdir()
        if problem:  # what cannot be read as an object is not rewritten: nothing in it is known to be DDL's
            report.fail(f"{pretty(settings_path)} is {problem}; fragment not removed")
            refused += 1
            continue
        if not settings:
            finish_ice(change, report)
            continue
        if cleaned == settings:
            report.good(f"{pretty(settings_path)} (no DDL entries)")
        elif not cleaned:
            if not report.dry_run:
                settings_path.unlink()
            report.good(f"remove {pretty(settings_path)} (only DDL entries were in it)")
        else:
            write_json(settings_path, cleaned, report, backup=False)
            report.good(f"unmerge {pretty(settings_path)}")
        finish_ice(change, report)
    if (all(getattr(args, key) for key in RUNTIMES) or not any(getattr(args, key) for key in RUNTIMES)) \
            and not opencode.installed(OPENCODE_HELPERS):  # where OpenCode still runs from here, updates stay signed ones
        updates.guard(ROOT, "uninstall", report)
        uninstall_kept_copy(report)
    uninstall_grant_store(report)
    report.info(f"not removed, in each project that used DDL: {LINES_OF_DDL} in its instruction file (CLAUDE.md, "
                ".claude/CLAUDE.md or AGENTS.md), .ddl/, and what install --project copied there")
    chosen = [f"--{key}" for key in RUNTIMES if getattr(args, key)]
    report.info(f"an agent goes on by itself: {uninstall_command(*chosen, '--project')} DIR in each such project removes the "
                "copies and names what else goes (uninstall does not search for projects)")
    return 1 if refused else 0


def uninstall_kept_copy(report):
    """The copies of `main` that the links led to (bin/ddl_copy.py) are DDL's own; only a folder of theirs goes, and
    what else lies in it stays."""
    folder = grant_store() / "source"
    if (folder / kept_copy.SAID).is_file() and not folder.is_symlink():
        rest = not report.dry_run and kept_copy.clear(folder)
        report.good(f"remove {pretty(folder)} (the copies DDL ran from)" + (", but for what is not DDL's there" if rest else ""))


def uninstall_grant_store(report):
    """The mandate store holds the record of what the human approved: it is left in place and named
    when it holds anything; only an empty directory is removed."""
    store = grant_store()
    if os.path.islink(store) or not os.path.isdir(store):
        if os.path.lexists(store):
            report.info(f"mandate store {pretty(store)} is not a plain directory; left in place")
        return
    if not is_empty_directory(store):
        report.info(f"mandate store {pretty(store)} left in place (the mandates recorded there are not removed; an agent deletes it once you want them gone)")
        return
    if not report.dry_run:
        store.rmdir()
    report.good(f"remove {pretty(store)} (empty mandate store)")


def closed_settings():
    """The person's settings files that they may write and this process may not: a conversation's sandbox keeps them closed."""
    if not hasattr(os, "getuid"):  # Windows: neither host has a sandbox there that closes them
        return []
    closed = []
    for path in (home() / rt["home"] / rt["settings"] for rt in RUNTIMES.values()):
        with contextlib.suppress(OSError):  # one that may not be looked at gets a line of its own later
            found = os.stat(path)
            if stat.S_ISREG(found.st_mode) and found.st_uid == os.getuid() and found.st_mode & 0o200 \
                    and not os.access(path, os.W_OK):
                closed.append(path)
    return closed


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["install", "doctor", "uninstall", "update"])
    parser.add_argument("--claude", action="store_true", help="only Claude Code (~/.claude)")
    parser.add_argument("--codex", action="store_true", help="only Codex (~/.codex)")
    parser.add_argument("--opencode", action="store_true",
                        help="only OpenCode (its configuration folder: $OPENCODE_CONFIG_DIR, $XDG_CONFIG_HOME/opencode or "
                             "~/.config/opencode)")
    parser.add_argument("--project", metavar="DIR", help="install: copy the per-project layout into DIR instead; uninstall: "
                                                         "take those copies out of DIR instead, but for what was changed")
    parser.add_argument("--dry-run", action="store_true", help="print the actions without performing them")
    parser.add_argument("--checkout", metavar="DIR", help=argparse.SUPPRESS)  # CHECKOUT, for the gate's `setup`
    parser.add_argument("--follow", metavar="OWNER/REPO", help=argparse.SUPPRESS)  # its `main` is what the links lead to
    parser.add_argument("--strict", action="store_true",
                        help="doctor: count each finding of the exit audit, each rule it could not read, each "
                             "start-up material over its limit, each start-up check that could not run and, in a DDL "
                             "project, a selected host without an instruction file of its own as not OK")
    if hasattr(sys.stdout, "reconfigure"):  # a terminal that cannot show `…` gets `?` in its place, not a traceback
        sys.stdout.reconfigure(errors="replace", line_buffering=True)  # doctor takes minutes: each line as it comes
    args = parser.parse_args(argv)
    if args.checkout:
        global CHECKOUT
        CHECKOUT = pathlib.Path(args.checkout).resolve()
    if args.project and args.command not in ("install", "uninstall"):
        parser.error("--project applies to install and uninstall only")
    if args.project == "" and args.command == "uninstall":  # an unset variable never means the home directory instead
        parser.error("--project needs a directory")
    if args.opencode and args.project:
        parser.error("--opencode applies to the user install only, not to one project's copy")
    if args.strict and args.command != "doctor":
        parser.error("--strict applies to doctor only")
    old = sys.version_info < MINIMUM_PYTHON  # uninstall works under any version
    if old and args.command == "install" and not args.project:  # the hook commands would name this interpreter
        raise SystemExit(visible(older_python(argv)))
    part = opencode_part(args)
    if args.command == "install" and part != "alone" and not args.project and not args.dry_run and closed_settings():
        print("DDL install: nothing was changed. A conversation's sandbox keeps {} closed. In a conversation of Claude or Codex on a "
              "Mac, `python3 {} setup install` prepares the question that shows what changes, and the person's click on it installs."
              .format(" and ".join(pretty(path) for path in closed_settings()),
                      next((f"~/{rt['home']}/hooks/ddl_gate.py" for rt in RUNTIMES.values()
                            if os.path.exists(home() / rt["home"] / "hooks" / "ddl_gate.py")), "tools/ddl_gate.py")), file=sys.stderr)
        return 1
    report = Report(dry_run=args.dry_run)
    if args.dry_run:
        print("(dry run: nothing is written)")
    if old and args.command == "doctor":
        report.fail(older_python(argv))
    try:
        if args.command == "install" and not args.project and not args.dry_run:
            updates.unfinished(CHECKOUT, begun=hosts_named(args))
        if args.command in ("install", "doctor"):
            ensure_dist(report)
        if part and args.command != "update":
            # Beside other hosts it counts in what doctor sums up; an install of theirs ends as it would without it.
            code = for_opencode(args, Report(args.dry_run) if part == "too" and args.command == "install" else report)
            if part == "alone":
                if args.command == "doctor":
                    print(f"{report.ok} OK, {report.bad} not OK")
                elif args.command == "install" and not (report.bad or args.dry_run):
                    print(f"\n{WHAT_DDL_IS}\nNext: open your project in {opencode.LABEL} and type /ddl")
                return code
        return {"install": cmd_install, "doctor": cmd_doctor, "uninstall": cmd_uninstall,
                "update": cmd_update}[args.command](args, report)
    except OSError as error:  # a file or directory that may not be read or changed: name it, without a traceback
        where = f"{pretty(error.filename)}: " if isinstance(error.filename, str) else ""
        report.fail(f"{where}{error.strerror or type(error).__name__} ({args.command} stopped here)")
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
