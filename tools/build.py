#!/usr/bin/env python3
"""Build the deployable layouts under dist/ from the sources.

Sources (hand-maintained, tracked):
  skills/<name>/SKILL.md            the twelve commands, in the Claude Code skill form (the union of the frontmatter
                                    fields, `/name` for a command)
  skills/realize/scripts/*.py       the patch checker and its two modules (REALIZE_SCRIPTS)
  protocol/SKILL.md                 the protocol entry; `{host}` and `{Host}` are placeholders for the host name
  protocol/<operation>.md           the nine operations beside the entry, with the same placeholders
  hosts/<host>/<implementation>.md  the seven protocol implementations of a host: start, approval, parallel-work,
                                    git-review, run, flow, turn
  hosts/<host>/guidance.md          the host's instruction-file template
  hosts/<host>/sonata.md            the host's Sonata sheet, when it has one (Codex)
  hosts/opencode/aria.md, sonata.md Aria and Sonata on one page each, which the generator cuts by command, beside the
                                    guidance.md of that host
  hosts/opencode/command.md         the template of its command files: `{name}` and `{intent}` are placeholders
  hosts/opencode/card.md            the page of a folder whose work is Cards, as it stands: building one
  hosts/opencode/card-draft.md      the page there of what a Card says, as it stands: deciding it
  hosts/opencode/plugin.js, start.sh, page.sh  what stands before each tool call there and asks the gate, and the
                                    scripts beside the pages: one sets a folder up, one prints the page that fits it
  hosts/<host>/**                   every other file is an adapter file of that host (settings, agents, hooks, rules);
                                    README.md documents the host and is not deployed
  tools/ddl_gate.py                 the gate hook's entry, a launcher
  tools/ddl_gate_core.py            the gate's code, which the entry loads from beside it
  tools/ddl_run.py                  the gate's Run subcommands (report, run-start, run-item, snapshot), imported beside it
  tools/field_notes.json            the public issues fixed and declined, which the gate reads beside it

Generated (dist/, untracked; `python3 tools/build.py`):
  dist/claude/.claude/CLAUDE.md                                hosts/claude/guidance.md
  dist/claude/.claude/<adapter path>                           hosts/claude/<adapter path>, byte for byte
  dist/claude/.claude/hooks/ddl_gate.py                        tools/ddl_gate.py
  dist/claude/.claude/hooks/ddl_gate_core.py                   tools/ddl_gate_core.py
  dist/claude/.claude/hooks/ddl_run.py                         tools/ddl_run.py
  dist/claude/.claude/hooks/VERSION                            the commit the build comes from (`git rev-parse --short
                                                               HEAD`; for --back the restored one), "unknown" outside
                                                               a Git work tree; the gate names it in its ledger
  dist/claude/.claude/hooks/field_notes.json                   tools/field_notes.json; an empty list from a tree older
                                                               than it (a version --back restores)
  dist/claude/.claude/hooks/RELEASE                            the newest `v<n>` tag reachable from HEAD; no file
                                                               without one
  dist/claude/.claude/skills/<name>/SKILL.md                  skills/<name>/SKILL.md, byte for byte
  dist/claude/.claude/skills/realize/scripts/*.py              the patch checker and its modules, unchanged
  dist/claude/.claude/skills/ddl/guidance.md                   hosts/claude/guidance.md, the template the ddl command
                                                               writes into a project
  dist/claude/.claude/skills/ddl/aria/protocol.md              what Aria reads: whole parts of the generated entry
  dist/claude/.claude/skills/ddl/aria/<operation>.md           and of approval.md and notebook.md (ARIA)
  dist/claude/.claude/skills/ddl-protocol/SKILL.md             protocol/SKILL.md with hosts/claude/start.md folded in
                                                               as its `## Host` section, {host} = claude, {Host} = Claude
  dist/claude/.claude/skills/ddl-protocol/<operation>.md       protocol/<operation>.md, rendered the same way; approval,
                                                               parallel-work, git-review, run, flow and turn carry
                                                               hosts/claude/<operation>.md folded into their
                                                               `## Implementation`
  dist/codex/AGENTS.md                                         hosts/codex/guidance.md
  dist/codex/.codex/<adapter path>                             hosts/codex/<adapter path>, byte for byte
  dist/codex/.codex/hooks/ddl_gate.py                          tools/ddl_gate.py
  dist/codex/.codex/hooks/ddl_gate_core.py                     tools/ddl_gate_core.py
  dist/codex/.codex/hooks/ddl_run.py                           tools/ddl_run.py
  dist/codex/.codex/hooks/VERSION                              the same commit
  dist/codex/.codex/hooks/field_notes.json, RELEASE            the same
  dist/codex/.agents/skills/<name>/SKILL.md                    skills/<name>/SKILL.md in the Codex form
  dist/codex/.agents/skills/realize/scripts/*.py                the same three files
  dist/codex/.agents/skills/<name>/agents/openai.yaml          no implicit invocation
  dist/codex/.agents/skills/ddl-protocol/SKILL.md              protocol/SKILL.md folded and rendered for codex / Codex,
                                                               in the Codex form, plus agents/openai.yaml
  dist/codex/.agents/skills/ddl-protocol/<operation>.md        protocol/<operation>.md, folded and rendered the same way
  dist/codex/.agents/skills/ddl/guidance.md, ddl/aria/*.md     hosts/codex/guidance.md and Aria's copy, the same way
  dist/codex/.agents/skills/ddl/sonata.md                      hosts/codex/sonata.md, as it stands (SONATA)
  dist/opencode/ddl/pages/typed-<name>.md                      OpenCode: hosts/opencode/command.md for that command, which
                                                               the plugin makes (PAGE_HOSTS)
  dist/opencode/ddl/pages/<page>-<name>.md                     what a command's step needs of hosts/opencode/aria.md, and
                                                               of sonata.md; the command prints the one that fits
  dist/opencode/ddl/guidance.md                                hosts/opencode/guidance.md, the template /ddl writes
  dist/opencode/ddl/{start.sh,page.sh,pages/card.md}           hosts/opencode/start.sh, page.sh and card.md, byte for
  dist/opencode/plugins/ddl.js                                 byte, and so its plugin.js. The
                                                               gate the plugin asks is dist/claude's, not built twice
  dist/.build.json                                             not deployed: how many allowed rollback lines the ledger
                                                               held when this script last wrote dist/ (for --back)

One file per action: an installed protocol has no hosts/ directory. The fold (fold()) drops an implementation's
H1 and `## Read when`, demotes `## Mapping`, `## Observed` and `## Coverage` to H3 and appends them under the
operation's `## Implementation` (its last section) or, for the entry, under a new `## Host` section after
`## Interruption`. The links to ../hosts#<implementation> are then pointed at the folded sections
(relink()): `#host` or `SKILL.md#host` for start, `#implementation` in the operation that folds the
implementation and `<operation>.md#implementation` elsewhere. The order is fold, relink, render, and for Codex
to_codex.

Rules:
  - The Codex form of a command SKILL.md keeps name, description, and metadata.short-description from the
    source frontmatter and drops argument-hint and disable-model-invocation, which Codex does not know
    (agents/openai.yaml replaces the latter). Its body is the source body with slash commands turned into
    skills: `/draft` -> `$draft` for the twelve command names, not inside paths or words (the SLASH regex);
    the Notebook Formats literals in PROTECTED keep their "/". The shared Phase 0 lines, which the source writes with
    Claude's paths, name Codex's (CODEX_PATHS), and the first step gains Codex's own lines (CODEX_LIGHT).
  - The Codex form of the protocol entry keeps name and description (and metadata.short-description when
    the source has one); its body is only rendered, not even `/cmd` -> `$cmd`. The operations have no
    frontmatter and are only rendered, but for the template in command-authoring.md, whose shared Phase 0 lines
    name Codex's paths too.
  - Rendering replaces the literal `{host}` with the host name and `{Host}` with its capitalised form;
    no other brace is touched. A host's deployed protocol holds only that host's seven implementations,
    folded in; the link rewriting replaces exact tokens and never formats the text.
  - agents/openai.yaml is the same fixed text for every command skill, with the skill's name; the protocol
    gets a comment saying it is read in Phase 0 and never invoked.
  - Symlinks are refused, in the sources and in the generated paths (not followed, not removed).

Errors (exit 1 with a message): a required source is missing (a command, a script it needs, the entry, an operation, an
implementation, guidance.md, a file of OpenCode's (PAGE_HOSTS), or one of the gate's three files); a skill has no
frontmatter, a frontmatter name
different from its directory name, or no description; a command has no metadata.short-description; a command or the
template lacks a shared Phase 0 line the Codex copy renders, or holds it twice; an adapter
file collides with a generated one (hosts/<host>/hooks/ddl_gate.py, ddl_gate_core.py, ddl_run.py or VERSION); an
implementation has a section other than Read when, Mapping, Observed and Coverage; a folded operation's last
section is not `## Implementation`.

Usage:
  python3 tools/build.py [REPO] [--check | --back] [--out DIR]

REPO defaults to the checkout this script lives in. The default writes dist/ (or DIR with --out), removes
files under dist/claude, dist/codex and dist/opencode that are no longer generated, and prints "built claude,
codex, opencode (N files)". --check writes nothing: it compares the build with the files on disk, prints "dist up to date
(N files)" and exits 0, or lists every missing, differing, and extra file and exits 1. --back builds from the commit of the
delivered version before the current one in .ddl/events.jsonl (exported to a temporary directory), reading the
ledger as it stood when dist/ was written, so the gate's allowed rollback line for this call, or for an earlier call
that stopped, never takes off one more version (previous_delivery), and exits 2 with a message
when there is no earlier delivery or its commit is not in the repository. A build and --back both write
dist/.build.json (the roll back lines counted, the work tree, and the commit the output was built from). Where the
hosts run a copy of `main`, --back takes them off the version left too (hosts_back). It exits 2, leaving the output unchanged, when that record is missing, broken or from another work tree, names no
commit (a build without Git, which says so and succeeds), or when more than one roll back line in the ledger is not
counted in it: a stop costs one rebuild, going back one version too far is not noticed.
"""
import os
import json
import pathlib
import re
import subprocess
import sys
import tempfile

COMMANDS = ["ddl", "draft", "realize", "reflect", "validate", "commit", "docs", "refactoring", "resonate", "turn",
            "watch", "ice"]
PROTOCOL = "ddl-protocol"
REALIZE_SCRIPTS = ("ice_data.py", "ice_match.py", "patches.py")
OPERATIONS = ["approval", "parallel-work", "notebook", "close", "git-review", "run", "flow", "turn", "command-authoring"]
IMPLEMENTATIONS = ["start", "approval", "parallel-work", "git-review", "run", "flow", "turn"]
FOLDED = ["Mapping", "Observed", "Coverage"]  # the implementation sections folded in, in this order; the rest is dropped
DROPPED = ["Read when"]
HOST_SECTION = "Host"  # the entry's folded section (start); the operations fold under their last section
IMPLEMENTATION_SECTION = "Implementation"
GUIDANCE = "guidance.md"
NOT_DEPLOYED = ["README.md"]
GATE_SOURCE = "tools/ddl_gate.py"
# The gate's files, each copied byte for byte into <adapter>/hooks/ under its own name: the hook's entry (the
# launcher the settings name), the code it loads from beside itself, and the Run subcommands that code imports.
FIELD_NOTES = "tools/field_notes.json"
ICE_SOURCE = "tools/ddl_ice.py"
USAGE_SOURCE = "tools/ddl_usage.py"
GATE_SOURCES = (GATE_SOURCE, "tools/ddl_gate_core.py", "tools/ddl_run.py", ICE_SOURCE, USAGE_SOURCE, FIELD_NOTES)
PAST_SOURCES = ("tools/ddl_door.py",)  # what the gate of an earlier delivery starts, built where --back restores one that has it
# What goes beside the gate for a source tree older than the list of field notes (a delivery --back restores):
# nothing fixed, nothing declined.
NO_FIELD_NOTES = b'{"fixed": [], "declined": []}\n'
# The person's status line stands behind this file since an install put it there: without the usage it only passes on.
NO_USAGE = b"import sys\nsys.stdout.buffer.write(sys.stdin.buffer.read())\n"
# Beside the gate's files: the commit the build comes from, which the gate reads as the version it runs.
VERSION = "VERSION"
# And the newest release tag (`v<n>`) reachable from the commit, which the gate tells people in its closing reply;
# no file when the checkout has no such tag.
RELEASE = "RELEASE"
# Written beside claude/ and codex/ by a build and by --back (not by write() alone): how many allowed rollback lines
# the ledger held then, so --back can tell whether the gate already wrote the line of the call that runs it.
RECORD = ".build.json"
HOSTS = {
    "claude": {"Host": "Claude", "adapter": "claude/.claude", "guidance": "claude/.claude/CLAUDE.md",
               "skills": "claude/.claude/skills"},
    "codex": {"Host": "Codex", "adapter": "codex/.codex", "guidance": "codex/AGENTS.md",
              "skills": "codex/.agents/skills"},
}

# A host's Sonata sheet: what a project running as Sonata reads with Aria's copy in place of the protocol, written to
# the model. It goes beside the ddl command, byte for byte, and nowhere else; a host without one (Claude), or a source
# tree older than it (a delivery --back restores), generates none.
SONATA = "sonata.md"

# A host whose model reads one short page, since one on the person's own machine reads slowly. Each of `pages`, a file of
# hosts/<host>/, holds what every command needs of Aria or of Sonata: a section under a command's name is that command's
# steps, every other section belongs to all. It is cut into one page a command: the shared sections and the steps the
# command runs through. For each command the host's plugin reads `template` with its name and its line in the table of
# hosts/<host>/guidance.md (what the host shows beside it), and puts it below the page that fits the folder. `copies` go as they are: the source in
# hosts/<host>/, then the place under dist/.
PAGE_HOSTS = {
    "opencode": {"guidance": "opencode/ddl/guidance.md", "commands": "opencode/ddl/pages/typed-{name}.md", "template": "command.md",
                 "pages": ("aria.md", SONATA), "cut": "opencode/ddl/pages",
                 "steps": {"ddl": ("ddl", "draft", "realize"), "draft": ("draft", "realize"), "realize": ("realize",)},
                 "copies": {"start.sh": "opencode/ddl/start.sh", "page.sh": "opencode/ddl/page.sh",
                            "card.md": "opencode/ddl/pages/card.md",
                            "card-draft.md": "opencode/ddl/pages/card-draft.md", "plugin.js": "opencode/plugins/ddl.js"}},
}
# The command file of a source tree from before `template` (a delivery --back restores): it held Aria's page itself.
WHOLE_COMMAND = ("---\ndescription: {intent}\n---\n\n{page}\n## Now\n\nThey typed `/{name}`: do what stands under {name}. "
                 "What they typed after it, if anything:\n\n$ARGUMENTS\n")
# Where the host's own folder of commands held them, in a source tree whose file runs its page itself (`!`): its plugin
# registers no command.
OWN_COMMANDS = "opencode/commands/{name}.md"
LAYOUTS = (*HOSTS, *PAGE_HOSTS)  # the directories of dist/

OPENAI_POLICY = ("policy:\n"
                 "  allow_implicit_invocation: false\n")
OPENAI_YAML = ("# DDL: a skill runs when the principal invokes ${name}; Codex does not start it on its own "
               "(the host's implementations are folded into the entry and the operations of the protocol skill).\n"
               + OPENAI_POLICY)
# What Codex's app and terminal show for a skill in their lists and in the field one types into. Without it the app
# shows the skill's name with a capital, which made `ddl` "Ddl"; the ten others read well so (Draft, Realize).
OPENAI_DISPLAY = {"ddl": "interface:\n  display_name: \"$DDL\"\n"}
OPENAI_YAML_PROTOCOL = ("# DDL: the protocol skill; the command skills read it in Phase 0, nobody invokes $ddl-protocol, and Codex "
                        "does not start it on its own (the host's implementations are folded into the entry and the operations).\n"
                        + OPENAI_POLICY)

# The ddl command starts a project as Aria, Sonata or Symphony. Beside its SKILL.md go the host's instruction-file template, which it
# writes into the project, and what Aria reads: a copy of the rendered entry and of the two operations Aria uses, made
# of whole parts chosen by heading (an H2 section, or `<H2>/<H3>` for one H3 section under it), so it says nothing the
# full protocol does not. The entry's Reading map keeps the rows of those operations only, and a paragraph that opens
# with a label in ARIA_DROPPED leaves (it needs the gate, which Aria does not use), as does Approval's host Coverage
# (what the hook covers). A link to a part the copy lacks
# becomes its text. No generated name below a skill's root is SKILL.md (hosts take every such file for a skill) or
# CLAUDE.md (Claude loads it as an instruction file).
DDL = "ddl"
ARIA_DIR = "aria"
ARIA = {  # the rendered file: (its name in aria/, the parts kept)
    "SKILL.md": ("protocol.md", ("Start", "Instruction set", "Pending STOP", "Reading map", "Interruption")),
    "approval.md": ("approval.md", ("Operands", "Operation", "Formats", "Exceptions", "Implementation/Mapping")),
    "notebook.md": ("notebook.md", ("Operands", "Operation", "Formats", "Exceptions", "Implementation")),
}
ARIA_DROPPED = ("**Saved output:**", "**Snapshot:**", "**Swap:**")
LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]*)\)")

# The shared Phase 0 lines name the paths of one host: the source is Claude's form, and a command's Codex copy and the
# Codex copy of command-authoring's template name Codex's. Each row: Claude's words, Codex's, and the words of a source
# tree older than this (a delivery --back restores), which named both hosts there and keeps them.
CODEX_PATHS = (
    ("(`.claude/skills/<name>/SKILL.md`, or the file", "(`.agents/skills/<name>/SKILL.md`, or the file",
     "(`.claude/skills/<name>/SKILL.md` in Claude Code, `.agents/skills/<name>/SKILL.md` in Codex, or the file"),
    ("(`.claude/skills/ddl-protocol/SKILL.md`, or the file", "(`.agents/skills/ddl-protocol/SKILL.md`, or the file",
     "(`.claude/skills/ddl-protocol/SKILL.md` in Claude Code, `.agents/skills/ddl-protocol/SKILL.md` in Codex, or the file"),
    ("(`$HOME/.claude/skills/ddl-protocol/SKILL.md`)", "(`$HOME/.codex/skills/ddl-protocol/SKILL.md`)",
     "(`$HOME/.claude/skills/ddl-protocol/SKILL.md` in Claude Code, `$HOME/.codex/skills/ddl-protocol/SKILL.md` in Codex)"),
    ("(the host loads `CLAUDE.md` or `.claude/CLAUDE.md` at session start)", "(the host loads `AGENTS.md` at session start)",
     "(the host loads `AGENTS.md` for Codex, and `CLAUDE.md` or `.claude/CLAUDE.md` for Claude Code, at session start)"),
)
AUTHORING = "command-authoring.md"  # the operation whose Example is the template of those lines

# What a Codex command's first step says after the shared line that names the full protocol: a project running as Aria or
# Sonata reads only what its instruction file names, else a model reads both and speaks of what that project lacks.
# Claude's commands stay as their source.
PHASE_0_END = "Follow its Start steps before continuing.\n"
CODEX_LIGHT = ("   With `→ DDL-ARIA` or `→ DDL-SONATA` in `AGENTS.md`, read what it names for that instead, nothing in "
               "`ddl-protocol`.\n")
# A new folder has no instruction file to say which it is: the two commands that can start one read Aria's copy.
CODEX_NEW = "   With no `AGENTS.md` yet, read the `ddl` skill's `aria/` files, until Symphony is chosen.\n"
# The command that sets a project up makes a new folder's first commit by hand; in Codex a Sonata's is its sheet's.
CODEX_SHEET = "   With Sonata chosen, read `sonata.md` beside this: a new folder goes as it says.\n"

# Notebook Formats literals keep their "/" in both hosts: design.md records them as the protocol spells them.
PROTECTED = ("approved /draft report", "approved in /realize plan", "delegated to /realize")
SLASH = re.compile(r"(?<![A-Za-z0-9_./-])/(ddl|draft|realize|reflect|validate|commit|docs|refactoring|resonate|turn|watch)"
                   r"(?![\w-])")


def source_bytes(path):
    """A source file's bytes with each line ended by `\\n`: Git for Windows checks text out with `\\r\\n`."""
    return path.read_bytes().replace(b"\r\n", b"\n")


def require(repo, rel):
    """The bytes of a source file; a missing file or a symlink is an error."""
    path = repo / rel
    if path.is_symlink():
        raise SystemExit(f"{rel}: symlink (refused)")
    if not path.is_file():
        raise SystemExit(f"{rel}: missing")
    return source_bytes(path)


def gate_source(repo, rel):
    """The bytes of one of the gate's files (require), except that a tree without the list of field notes, one
    older than it, carries an empty list (NO_FIELD_NOTES), one older than `/ice` an empty file, and one older than the
    week's usage a program that hands the person's status line what it is given (NO_USAGE)."""
    if rel == FIELD_NOTES and not os.path.lexists(repo / rel):
        return NO_FIELD_NOTES
    if rel == ICE_SOURCE and not os.path.lexists(repo / rel):
        return b""
    if rel == USAGE_SOURCE and not os.path.lexists(repo / rel):
        return NO_USAGE
    return require(repo, rel)


def split_frontmatter(name, text, short_description):
    """(fields, body). `fields` holds name, description, and short-description when present; the rest of the
    frontmatter is Claude-only and dropped on the Codex side. `short_description` says whether it is required."""
    m = re.match(r"---\n(.*?)\n---\n\n?", text, re.S)
    if not m:
        raise SystemExit(f"{name}: no frontmatter")
    fields = {}
    for line in m.group(1).split("\n"):
        key, sep, value = line.strip().partition(":")
        if sep and key in ("name", "description", "short-description"):
            fields[key] = value.strip()
    required = ("name", "description") + (("short-description",) if short_description else ())
    for key in required:
        if key not in fields:
            raise SystemExit(f"{name}: frontmatter lacks {key}")
    if fields["name"] != name:
        raise SystemExit(f"{name}: frontmatter name is {fields['name']!r}")
    return fields, text[m.end():]


def codex_paths(name, text):
    """`text` with the shared Phase 0 lines naming Codex's paths (CODEX_PATHS). A line that is missing or stands twice
    is an error: a copy that names another host's path never leaves here unsaid."""
    for claude, codex, both in CODEX_PATHS:
        if text.count(claude) + text.count(both) != 1:
            raise SystemExit(f"{name}: the shared Phase 0 line with {claude!r} is missing or repeated, so its Codex form "
                             "cannot be written")
        text = text.replace(claude, codex)
    return text


def to_codex(name, text):
    """The Codex SKILL.md: Codex frontmatter, then for a command the body with the shared lines naming Codex's paths
    (codex_paths), /cmd -> $cmd and CODEX_LIGHT in its first step; the protocol's body is unchanged."""
    fields, body = split_frontmatter(name, text, short_description=name != PROTOCOL)
    if name != PROTOCOL:
        body = codex_paths(name, body)
        if body.count(PHASE_0_END) != 1:
            raise SystemExit(f"{name}: the first shared step must end once with {PHASE_0_END.strip()!r}, where Codex's "
                             "lines go")
        protected = {f"\x00{i}\x00": lit for i, lit in enumerate(PROTECTED)}
        for key, lit in protected.items():
            body = body.replace(lit, key)
        body = SLASH.sub(r"$\1", body)
        for key, lit in protected.items():
            body = body.replace(key, lit)
        body = body.replace(PHASE_0_END, PHASE_0_END + CODEX_LIGHT + (CODEX_NEW if name in ("ddl", "draft") else "")
                            + (CODEX_SHEET if name == "ddl" else ""), 1)
    head = f"---\nname: {name}\ndescription: {fields['description']}\n"
    if "short-description" in fields:
        head += f"metadata:\n  short-description: {fields['short-description']}\n"
    return head + "---\n\n" + body


def render(text, host):
    return text.replace("{host}", host).replace("{Host}", HOSTS[host]["Host"])


def fold(text, implementation, heading=None):
    """text with the implementation's Mapping, Observed and Coverage sections appended as H3 sections: under the
    text's last H2, which must be `## Implementation` (heading None), or under a new `## <heading>` section
    added after the end of the text. The implementation's H1 and its `## Read when` are dropped; any other
    section is an error. A missing section is folded as missing (check_ddl.py dist reports it)."""
    parts = {}
    for chunk in implementation.split("\n## ")[1:]:
        title, _, body = chunk.partition("\n")
        title = title.strip()
        if title in FOLDED:
            parts[title] = f"### {title}\n\n{body.strip(chr(10))}\n"
        elif title not in DROPPED:
            raise SystemExit(f"implementation section ## {title}: not foldable (expected {', '.join(DROPPED + FOLDED)})")
    folded = "\n".join(parts[title] for title in FOLDED if title in parts)
    if heading is None:
        last = re.findall(r"(?m)^## (.+?)\s*$", text)
        if not last or last[-1] != IMPLEMENTATION_SECTION:
            raise SystemExit(f"last section is {'## ' + last[-1] if last else 'missing'}, "
                             f"not ## {IMPLEMENTATION_SECTION} (the implementation folds under it)")
        return text.rstrip("\n") + "\n\n" + folded
    return text.rstrip("\n") + f"\n\n## {heading}\n\n" + folded


def relink(text, name):
    """The links of a protocol file (name: SKILL.md or <operation>.md) to ../hosts#<implementation> (on GitHub they
    open hosts/, both hosts) pointed at the folded sections: start lives in the entry's `## Host`, the others under `## Implementation` of
    their operation. Exact token replacement, never a format."""
    for implementation in IMPLEMENTATIONS:
        token = "(../hosts#" + implementation + ")"
        if implementation == "start":
            target = "#host" if name == "SKILL.md" else "SKILL.md#host"
        elif name == f"{implementation}.md":
            target = "#implementation"
        else:
            target = f"{implementation}.md#implementation"
        text = text.replace(token, f"({target})")
    return text


def split_at(text, level):
    """[(title, chunk)]: the text cut before each heading of that level outside fences, the heading line starting its
    chunk; the first chunk, before any such heading, has the title None. Joined, the chunks are the text."""
    chunks, title, start, offset, fence = [], None, 0, 0, None
    mark = "#" * level + " "
    for line in text.splitlines(keepends=True):
        token = re.match(r"\s*(`{3,}|~{3,})(.*)", line)
        if fence:
            if token and token[1][0] == fence[0] and len(token[1]) >= len(fence) and not token[2].strip():
                fence = None
        elif token:
            fence = token[1]
        elif line.startswith(mark):
            chunks.append((title, text[start:offset]))
            title, start = line[len(mark):].strip(), offset
        offset += len(line)
    return chunks + [(title, text[start:])]


def slug(title):
    return re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")


def aria(texts):
    """{name in aria/: text} from a host's rendered entry and operations ({file: text}, the entry without its Codex
    frontmatter): the parts of ARIA, in their order in the source, with the entry's frontmatter, the Reading map rows
    of other operations and the paragraphs of ARIA_DROPPED left out, then each link pointed at the copy or, when the
    copy lacks its file or heading, replaced by its text."""
    names, result = {source: name for source, (name, _) in ARIA.items()}, {}
    for source, (name, keep) in ARIA.items():
        text = texts[source]
        if text.startswith("---\n"):
            text = text[text.index("\n---\n", 3) + 5:].lstrip("\n")
        head, *parts = split_at(text, 2)
        kept = [head[1]]
        for title, chunk in parts:
            below = [part.split("/", 1)[1] for part in keep if part.startswith(title + "/")]
            if title in keep:
                kept.append(chunk)
            elif below:
                first, *rest = split_at(chunk, 3)
                kept.append(first[1].split("\n", 1)[0] + "\n\n" + "".join(c for t, c in rest if t in below))
        text = "".join(kept).rstrip("\n") + "\n"
        paragraphs = [p for p in text.split("\n\n") if not p.lstrip().startswith(ARIA_DROPPED)]
        lines = []
        for line in "\n\n".join(paragraphs).split("\n"):
            row = LINK.search(line) if line.startswith("| [") else None
            if row is None or row[2].partition("#")[0] in names:
                lines.append(line)
        result[name] = "\n".join(lines)
    headings = {name: {slug(title) for level in (2, 3) for title, _ in split_at(text, level) if title}
                for name, text in result.items()}

    def relinked(found, name):
        path, _, fragment = found[2].partition("#")
        target = names.get(path) if path else name
        if target is None or (fragment and fragment not in headings[target]):
            return found[1]
        return f"[{found[1]}]({names[path] if path else ''}{'#' + fragment if fragment else ''})"

    return {name: LINK.sub(lambda found: relinked(found, name), text) for name, text in result.items()}


def cut_page(host, source, page):
    """{command: what it needs of the page} for a page of a PAGE_HOSTS host."""
    steps = PAGE_HOSTS[host]["steps"]
    head, *sections = split_at(page, 2)
    names = [title for title, _ in sections]
    for name in steps:
        if names.count(name) != 1:
            raise SystemExit(f"hosts/{host}/{source}: needs one section ## {name}")
    return {name: (head[1] + "".join(chunk for title, chunk in sections if title not in steps or title in kept)).rstrip()
            + "\n" for name, kept in steps.items()}


def page_command(host, name, template, guidance):
    """The command file: the template with the command's name and its line in the instruction file's table."""
    line = re.search(rf"(?m)^\| `/{name}` \| (.+?) \|$", guidance)
    if line is None:
        raise SystemExit(f"hosts/{host}/{GUIDANCE}: its table has no line for /{name}")
    for word in ("{name}", "{intent}"):
        if word not in template:
            raise SystemExit(f"hosts/{host}/{PAGE_HOSTS[host]['template']}: has no {word}")
    return template.replace("{name}", name).replace("{intent}", line[1])


def page_host(repo, host, of):
    """Every output file of a PAGE_HOSTS host, as generate() keys them. A delivery from before a file (`of`) goes
    without it, and one from before the template has its page in the command file, where the host itself reads it."""
    spec = PAGE_HOSTS[host]
    present = {name for name in (spec["template"], *spec["pages"], *spec["copies"])
               if of is None or os.path.lexists(repo / "hosts" / host / name)}
    guidance = require(repo, f"hosts/{host}/{GUIDANCE}")
    pages = {source: cut_page(host, source, require(repo, f"hosts/{host}/{source}").decode("utf-8"))
             for source in spec["pages"] if source in present}
    whole = spec["template"] not in present
    template = WHOLE_COMMAND if whole else require(repo, f"hosts/{host}/{spec['template']}").decode("utf-8")
    commands = OWN_COMMANDS if whole or "\n!`" in template else spec["commands"]
    out = {spec["guidance"]: guidance}
    for name in spec["steps"]:
        text = page_command(host, name, template, guidance.decode("utf-8"))
        if whole:
            text = text.replace("{page}", pages[spec["pages"][0]][name])
        out[commands.replace("{name}", name)] = text.encode("utf-8")
        for source, parts in () if whole else pages.items():
            out[f"{spec['cut']}/{source.removesuffix('.md')}-{name}.md"] = parts[name].encode("utf-8")
    for source, rel in spec["copies"].items():
        if source in present:
            out[rel] = require(repo, f"hosts/{host}/{source}")
    return out


def hidden(rel):
    return any(part.startswith(".") or part == "__pycache__" for part in rel.parts)


def short_commit(repo, rev="HEAD"):
    """The short name of commit `rev` in the checkout at `repo`, or None when it is not a Git work tree or there is
    no Git."""
    try:
        got = subprocess.run(["git", "-C", str(repo), "rev-parse", "--short", rev], stdout=subprocess.PIPE,
                             stderr=subprocess.DEVNULL)
    except OSError:
        return None
    text = got.stdout.decode(errors="replace").strip()
    return text if got.returncode == 0 and text else None


def newest_release(repo):
    """The newest `v<n>` tag reachable from HEAD in the checkout at `repo`, or None."""
    try:
        got = subprocess.run(["git", "-C", str(repo), "describe", "--tags", "--abbrev=0", "--match", "v[0-9]*"],
                             stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    except OSError:
        return None
    text = got.stdout.decode(errors="replace").strip()
    return text if got.returncode == 0 and re.fullmatch(r"v[0-9]+", text) else None


def generate(repo, version=None, of=None):
    """Every output file, keyed by its path relative to dist/ (posix form). The VERSION beside the hooks names
    `version`, else the commit the checkout is on, else "unknown". When `repo` is a copy of one commit, `of` is the
    checkout it was taken from, whose Git names the commit and the release."""
    repo = pathlib.Path(repo)
    past = [source for source in PAST_SOURCES if of is not None and os.path.lexists(repo / source)]
    gate = {source: gate_source(repo, source) for source in (*GATE_SOURCES, *past)}
    release = newest_release(of or repo)
    stamp = ((version or short_commit(of or repo) or "unknown") + "\n").encode("utf-8")
    # A delivery from before a command (`of`: --back restores it) goes without that command.
    skills = {name: require(repo, f"skills/{name}/SKILL.md").decode("utf-8") for name in COMMANDS
              if of is None or os.path.lexists(repo / f"skills/{name}/SKILL.md")}
    for name, text in skills.items():
        split_frontmatter(name, text, short_description=True)
    scripts = {}
    directory = "skills/realize/scripts"
    for path in symlink_components(repo, [directory]):
        raise SystemExit(f"{path.relative_to(repo)}: symlink (refused)")
    # A delivery from before the patch checker has neither the call nor the scripts.
    if "patches.py" in skills["realize"] or any(os.path.lexists(repo / directory / name) for name in REALIZE_SCRIPTS):
        scripts = {name: require(repo, f"{directory}/{name}") for name in REALIZE_SCRIPTS}
    entry = require(repo, f"protocol/SKILL.md").decode("utf-8")
    split_frontmatter(PROTOCOL, entry, short_description=False)
    for operation in OPERATIONS:
        require(repo, f"protocol/{operation}.md")
    operations = {}
    for path in sorted((repo / "protocol").iterdir()):
        rel = path.relative_to(repo)
        if hidden(pathlib.Path(path.name)):
            continue
        if path.is_symlink():
            raise SystemExit(f"{rel}: symlink (refused)")
        if path.name == "SKILL.md":
            continue
        if not path.is_file() or path.suffix != ".md":
            raise SystemExit(f"{rel}: unexpected (protocol/ holds the entry and the operations only)")
        operations[path.name] = source_bytes(path).decode("utf-8")
    out = {}
    for host, spec in HOSTS.items():
        host_dir = repo / "hosts" / host
        if not host_dir.is_dir():
            raise SystemExit(f"hosts/{host}/: missing")
        implementations = [f"{name}.md" for name in IMPLEMENTATIONS]
        folded = {name: require(repo, f"hosts/{host}/{name}.md").decode("utf-8") for name in IMPLEMENTATIONS}
        out[spec["guidance"]] = require(repo, f"hosts/{host}/{GUIDANCE}")
        for path in sorted(host_dir.rglob("*")):
            rel = path.relative_to(host_dir)
            if hidden(rel):
                continue
            if path.is_symlink():
                raise SystemExit(f"{path.relative_to(repo)}: symlink (refused)")
            if not path.is_file():
                continue
            if rel.parent == pathlib.Path(".") and rel.name in implementations + [GUIDANCE, SONATA] + NOT_DEPLOYED:
                continue
            out[f"{spec['adapter']}/{rel.as_posix()}"] = source_bytes(path)
        for source, data in gate.items():
            name = pathlib.PurePosixPath(source).name
            gate_copy = f"{spec['adapter']}/hooks/{name}"
            if gate_copy in out:
                raise SystemExit(f"hosts/{host}/hooks/{name}: collides with the gate copy of {source}")
            out[gate_copy] = data
        if f"{spec['adapter']}/hooks/{VERSION}" in out:
            raise SystemExit(f"hosts/{host}/hooks/{VERSION}: collides with the version the build writes")
        out[f"{spec['adapter']}/hooks/{VERSION}"] = stamp
        if release:
            if f"{spec['adapter']}/hooks/{RELEASE}" in out:
                raise SystemExit(f"hosts/{host}/hooks/{RELEASE}: collides with the release the build writes")
            out[f"{spec['adapter']}/hooks/{RELEASE}"] = (release + "\n").encode("utf-8")
        for name, text in skills.items():
            skill = f"{spec['skills']}/{name}"
            if host == "codex":
                out[f"{skill}/SKILL.md"] = to_codex(name, text).encode("utf-8")
                out[f"{skill}/agents/openai.yaml"] = (OPENAI_YAML.format(name=name)
                                                       + OPENAI_DISPLAY.get(name, "")).encode("utf-8")
            else:
                out[f"{skill}/SKILL.md"] = text.encode("utf-8")
            for path in sorted((repo / "skills" / name).iterdir()):  # what a command carries beside its text, as it is
                if path.name != "SKILL.md" and path.is_file() and not hidden(pathlib.Path(path.name)):
                    out[f"{skill}/{path.name}"] = source_bytes(path)
        for name, data in scripts.items():
            out[f"{spec['skills']}/realize/scripts/{name}"] = data
        protocol = f"{spec['skills']}/{PROTOCOL}"
        try:
            rendered = render(relink(fold(entry, folded["start"], HOST_SECTION), "SKILL.md"), host)
        except SystemExit as exc:
            raise SystemExit(f"protocol/SKILL.md with hosts/{host}/start.md: {exc}") from None
        if host == "codex":
            out[f"{protocol}/SKILL.md"] = to_codex(PROTOCOL, rendered).encode("utf-8")
            out[f"{protocol}/agents/openai.yaml"] = OPENAI_YAML_PROTOCOL.encode("utf-8")
        else:
            out[f"{protocol}/SKILL.md"] = rendered.encode("utf-8")
        texts = {"SKILL.md": rendered}
        for name, text in operations.items():
            stem = name.removesuffix(".md")
            if stem in folded and stem != "start":
                try:
                    text = fold(text, folded[stem])
                except SystemExit as exc:
                    raise SystemExit(f"protocol/{name} with hosts/{host}/{name}: {exc}") from None
            if host == "codex" and name == AUTHORING:
                text = codex_paths(f"protocol/{name}", text)
            texts[name] = render(relink(text, name), host)
            out[f"{protocol}/{name}"] = texts[name].encode("utf-8")
        ddl = f"{spec['skills']}/{DDL}"
        out[f"{ddl}/{GUIDANCE}"] = out[spec["guidance"]]
        for name, text in aria(texts).items():
            out[f"{ddl}/{ARIA_DIR}/{name}"] = text.encode("utf-8")
        if (host_dir / SONATA).is_file():  # a symlink was refused above
            out[f"{ddl}/{SONATA}"] = source_bytes(host_dir / SONATA)
    for host in PAGE_HOSTS:
        if of is not None and not os.path.lexists(repo / "hosts" / host):
            continue  # a delivery from before the host
        for path in symlink_components(repo, [f"hosts/{host}"]):
            raise SystemExit(f"{path.relative_to(repo)}: symlink (refused)")
        out.update(page_host(repo, host, of))
    return out


def symlink_components(out, files):
    """Symlinks on the generated paths, the output directory included; none is followed."""
    found = set()
    if out.is_symlink():
        found.add(out)
    for rel in files:
        path = out
        for part in pathlib.PurePosixPath(rel).parts:
            path = path / part
            if path.is_symlink():
                found.add(path)
                break
    return sorted(found)


def on_disk(out):
    """Every file and symlink under out/<host> for the hosts, keyed like generate()."""
    present = {}
    for host in LAYOUTS:
        top = out / host
        if not top.is_dir() or top.is_symlink():
            continue
        for dirpath, dirnames, filenames in os.walk(top):
            directory = pathlib.Path(dirpath)
            for name in filenames + [n for n in dirnames if (directory / n).is_symlink()]:
                path = directory / name
                present[path.relative_to(out).as_posix()] = path
    return present


def refuse_symlinks(out, files):
    unsafe = symlink_components(out, files)
    if unsafe:
        raise SystemExit("\n".join(f"generated path contains symlink: {p} (not followed or removed)" for p in unsafe))


def write(repo, out=None, version=None, of=None):
    """Write the build under out (default REPO/dist), remove the files under the LAYOUTS there that are
    no longer generated, and return every generated path relative to out. `version` names the commit the sources
    come from when `repo` is no checkout of it, and `of` the checkout it is a copy of (generate)."""
    repo = pathlib.Path(repo).resolve()
    out = pathlib.Path(out).resolve() if out is not None else repo / "dist"
    files = generate(repo, version, of)
    refuse_symlinks(out, files)
    for rel, path in on_disk(out).items():
        if rel not in files:
            path.unlink()
    for host in LAYOUTS:
        top = out / host
        if top.is_dir():
            for dirpath, dirnames, _ in os.walk(top, topdown=False):
                for name in dirnames:
                    path = pathlib.Path(dirpath) / name
                    if path.is_dir() and not path.is_symlink() and not any(path.iterdir()):
                        path.rmdir()
    for rel, data in sorted(files.items()):
        dest = out / rel
        if dest.is_file() and dest.read_bytes() == data:
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
    return sorted(files)


def check(repo, out=None):
    """(problems, count): the lines that describe a stale build, and the number of generated files."""
    repo = pathlib.Path(repo).resolve()
    out = pathlib.Path(out).resolve() if out is not None else repo / "dist"
    files = generate(repo)
    problems = [f"symlink: {p}" for p in symlink_components(out, files)]
    present = on_disk(out)
    for rel, data in sorted(files.items()):
        path = present.get(rel)
        if path is None:
            problems.append(f"missing: {rel}")
        elif path.is_symlink() or not path.is_file():
            problems.append(f"not a file: {rel}")
        elif path.read_bytes() != data and pathlib.PurePosixPath(rel).name not in (VERSION, RELEASE):
            problems.append(f"differs: {rel}")  # VERSION and RELEASE name the commit: they only have to exist
    problems += [f"extra: {rel}" for rel in sorted(present) if rel not in files]
    return problems, len(files)


def delivered(repo, applied=None):
    """(commits, rollbacks) from the repository's ledger (.ddl/events.jsonl): the commits of the deliveries still
    standing, oldest first (None for one without a commit), and the number of allowed `rollback` lines; ([], 0)
    without a ledger. Every `delivery` goes onto a stack in the order written and each allowed `rollback` takes the
    top one off, so a version that was rolled back is never among them. This is the rule of `delivered_stack` in
    ddl_run.py (not imported: that file is the gate's); the two must agree. As there, a line that repeats the host,
    session, kind, id and toolUseId of an earlier one is a second install's copy of the same hook event and counts
    once. With `applied`, only the first that many rollback lines take a version off (all are still counted): the
    stack as it stood when an output that counted that many was written."""
    stack, rollbacks, seen = [], 0, set()
    try:
        with open(pathlib.Path(repo) / ".ddl" / "events.jsonl", encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if '"delivery"' not in line and '"rollback"' not in line:
                    continue
                try:
                    event = json.loads(line)
                except ValueError:
                    continue
                if not isinstance(event, dict):
                    continue
                if event.get("toolUseId") is not None:
                    key = json.dumps([event.get(name) for name in ("host", "session", "kind", "id", "toolUseId")],
                                     sort_keys=True, default=str)
                    if key in seen:
                        continue
                    seen.add(key)
                if event.get("kind") == "delivery":
                    stack.append(event["commit"] if isinstance(event.get("commit"), str) and event["commit"] else None)
                elif event.get("kind") == "allowed" and event.get("allow") == "rollback":
                    rollbacks += 1
                    if stack and (applied is None or rollbacks <= applied):
                        stack.pop()
    except OSError:
        pass
    return stack, rollbacks


def record_path(out):
    """The record at the root of the output, beside claude/ and codex/ (no build compares it): the number of allowed
    `rollback` lines the ledger held when this script last wrote the output."""
    return pathlib.Path(out) / RECORD


def read_record(out):
    """The output's record as a dict, or None when it is missing, a link, unreadable or not an object."""
    path = record_path(out)
    if path.is_symlink() or not path.is_file():
        return None
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return value if isinstance(value, dict) else None


def recorded_rollbacks(out):
    """The number of rollback lines the output's record keeps, or None without a readable record."""
    value = (read_record(out) or {}).get("rollbacks")
    return value if type(value) is int and value >= 0 else None


def head_commit(repo):
    """The commit the checkout at `repo` is on, or None when it is not a git work tree or there is no Git."""
    try:
        got = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], stdout=subprocess.PIPE,
                             stderr=subprocess.DEVNULL)
    except OSError:
        return None
    text = got.stdout.decode().strip()
    return text if got.returncode == 0 and text else None


def record_rollbacks(out, rollbacks, repo, commit):
    """Keep in the output's record that the ledger held `rollbacks` rollback lines when the output was written, the
    real path of the work tree it was built in, and the commit it was built from (None when unknown)."""
    refuse_symlinks(pathlib.Path(out), [RECORD])
    record_path(out).write_text(json.dumps({"rollbacks": rollbacks, "tree": os.path.realpath(str(repo)),
                                            "commit": commit}) + "\n", encoding="utf-8")


def previous_delivery(repo, out):
    """(commit, rollbacks): the commit of the delivered version before the one the output `out` holds, or None when
    there is none, and the number of allowed rollback lines in the ledger now.

    The stack is read as it stood when the output was written: only the rollback lines the output's record counts
    take a version off, so the line the gate writes for this very call before it runs takes nothing off, and the
    top is the version the output holds; the one under it is restored. One case differs: a call that stopped left
    its line in the ledger, and a rebuild then counted it, so the version the rebuild built (the record's commit) is
    already off that stack although the output holds it. The top is then the version before it and is restored,
    once: the stopped call's line never takes a second version off. The gate's own view still counts that line, so
    for it one more version was rolled back, and the next Impact review reads from further back, never less. A
    rolled-back version is never restored."""
    commits, rollbacks = delivered(repo, recorded_rollbacks(out))
    held = (read_record(out) or {}).get("commit")
    if commits and isinstance(held, str) and held not in commits and held in delivered(repo, 0)[0]:
        return commits[-1], rollbacks
    return (commits[-2] if len(commits) >= 2 else None), rollbacks


def write_back(repo, out=None):
    """Rebuild dist/ from the commit of the delivered version before the current one (previous_delivery), through a
    temporary export of that commit, and record the ledger's rollback lines beside it. Returns the written paths;
    raises SystemExit (message, to exit 2) when there is no earlier delivery or the commit is not in the
    repository."""
    repo = pathlib.Path(repo).resolve()
    target = pathlib.Path(out).resolve() if out is not None else repo / "dist"
    record = read_record(target)
    if record is None or record.get("tree") != os.path.realpath(str(repo)):
        print("stopped: dist/.build.json is missing or belongs to another work tree; dist is unchanged. "
              "Run python3 tools/build.py, then roll back again.", file=sys.stderr)
        raise SystemExit(2)
    if not isinstance(record.get("commit"), str) or not record["commit"]:  # which version dist holds is unknown
        print("stopped: dist/.build.json records no commit dist was built from (a build without Git), so the version "
              "before it is unknown; dist is unchanged. Build from a Git checkout, then roll back again.",
              file=sys.stderr)
        raise SystemExit(2)
    counted = recorded_rollbacks(target)
    if counted is None or delivered(repo)[1] - counted > 1:
        print("stopped: an earlier roll back did not finish; dist is unchanged. "
              "Run python3 tools/build.py, then roll back again.", file=sys.stderr)
        raise SystemExit(2)
    commit, rollbacks = previous_delivery(repo, target)
    if commit is None:
        print("no earlier delivery: the ledger holds no delivered version before the current one", file=sys.stderr)
        raise SystemExit(2)
    if commit.startswith("-") or subprocess.run(["git", "-C", str(repo), "cat-file", "-e", commit + "^{commit}"],
                                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode:
        print(f"unknown commit {commit}: the earlier delivery's commit is not in this repository", file=sys.stderr)
        raise SystemExit(2)
    with tempfile.TemporaryDirectory(prefix="ddl-build-back-") as tmp:
        archive = subprocess.run(["git", "-C", str(repo), "archive", commit], stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE)
        if archive.returncode:
            print(f"cannot export {commit}: {archive.stderr.decode(errors='replace').strip()}", file=sys.stderr)
            raise SystemExit(2)
        subprocess.run(["tar", "-x", "-C", tmp], input=archive.stdout, check=True)
        version = short_commit(repo, commit) or commit[:12]  # the export is no checkout: the restored commit
        files = generate(pathlib.Path(tmp), version, repo)
        refuse_symlinks(target, [*files, RECORD])
        # the export is written through the ordinary writer, so stale files are removed as in a build
        written = write(pathlib.Path(tmp), target, version, repo)
    before = record.get("commit")
    record_rollbacks(target, rollbacks, repo, commit)
    current = before[:12] if isinstance(before, str) and before else "an unrecorded commit"
    print(f"built {', '.join(LAYOUTS)} from {commit[:12]}, the version before {current} ({len(written)} files)")
    return written


def hosts_back(commit, left):
    """Where the hosts run from a copy of `main` in the gate's store (bin/ddl_copy.py), dist/ is not what they run: they
    leave `left` too, once dist/ went to `commit`. In a conversation, whose shell cannot write there, that program says
    where they go or why they stay, and the gate's hook does it after this call."""
    store = os.environ.get("DDL_GATE_GRANT_DIR") or os.path.join(
        os.environ.get("XDG_STATE_HOME") or os.path.join(os.path.expanduser("~"), ".local", "state"), "ddl-gate")
    tool = os.path.join(store, "source", "current", "bin", "ddl_copy.py")
    if os.path.isfile(tool):
        sys.stdout.flush()
        subprocess.run([sys.executable, "-I", "-B", tool, "back", commit, left])


def main(argv):
    args = list(argv)
    back = "--back" in args
    if back:
        args.remove("--back")
    checking = "--check" in args
    if checking:
        args.remove("--check")
    out = None
    if "--out" in args:
        i = args.index("--out")
        if i + 1 >= len(args) or args[i + 1].startswith("--"):
            raise SystemExit("--out needs a directory")
        out = pathlib.Path(args[i + 1])
        del args[i:i + 2]
    unknown = [a for a in args if a.startswith("--")]
    if unknown:
        raise SystemExit(f"unknown option: {' '.join(unknown)}")
    if len(args) > 1:
        raise SystemExit(f"unexpected argument: {' '.join(args[1:])} (usage: build.py [REPO] [--check] [--back] [--out DIR])")
    repo = pathlib.Path(args[0]).resolve() if args else pathlib.Path(__file__).resolve().parent.parent
    for needed in ("skills", "protocol", "hosts"):
        if not (repo / needed).is_dir():
            raise SystemExit(f"{repo}: no {needed}/ (not the DDL repository?)")
    if back:
        if checking:
            raise SystemExit("--back and --check do not go together")
        left = (read_record(repo / "dist") or {}).get("commit")
        write_back(repo, out)
        if out is None:
            hosts_back(read_record(repo / "dist")["commit"], left)
        return 0
    if checking:
        problems, count = check(repo, out)
        if problems:
            print("\n".join(problems))
            return 1
        print(f"dist up to date ({count} files)")
        return 0
    target = out.resolve() if out is not None else repo / "dist"
    refuse_symlinks(target, [RECORD])
    try:
        written = write(repo, target)
    except PermissionError as exc:  # Claude's sandbox closes `.claude/agents/*.md` at any depth; the box of a check does not
        raise SystemExit(f"stopped: {exc.filename} is closed to this shell. In a Card's work tree type "
                         '`python3 "$HOME/.claude/hooks/ddl_gate.py" keep -- python3 tools/build.py`; elsewhere do it in one.')
    commit = head_commit(repo)
    record_rollbacks(target, delivered(repo)[1], repo, commit)
    print(f"built {', '.join(LAYOUTS)} ({len(written)} files)")
    if commit is None:
        print("the version it was built from is not recorded (no Git here): --back cannot roll this build back")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
