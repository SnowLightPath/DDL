#!/usr/bin/env python3
"""The way out of the host's sandbox for the few calls that need a person's sign-in.

With DDL's sandbox settings, nothing an agent runs can read the person's keys. `gh`, git's exchange with GitHub, a new
work tree and the gate's own calls need what is hidden there. The gate's hook, which the host runs outside the sandbox,
starts this file for one such call (open_call) and replaces the typed command with one that only reads the result
(ANSWER), which stays inside. Nothing stands open between calls: no program is excluded from the sandbox, and nothing
inside can start this file, name another command to it or write to what it reads.

What it runs outside is one operation at a time, chosen from the tables below by its words: an operation or an option
that is not there is refused, in one line that gives the form that passes or says that it stays undone; nobody is asked
to type it. The rest of the typed line, its pipes, loops and redirects, runs in a sandbox of this file's own (box): no
hidden file, no network, and no program but the text tools of TOOLS, so nothing a project holds runs beside a call that
holds the person's sign-in. A project's git hooks are not run outside either, which is said in one line, and a project
whose git settings could start a program is refused (project_settings).

The hook's side: asks, open_call, original, approve. The process's side: serve.
"""
import fcntl
import functools
import json
import os
import re
import secrets
import shlex
import shutil
import signal
import stat
import subprocess
import sys
import threading
import time

HOME = os.path.realpath(os.path.expanduser("~"))
WAIT = 3600  # seconds a started call waits for its command to be let run (a person may be asked first)
PLACES = ("/opt/homebrew/bin", "/usr/local/bin", "/usr/bin", "/bin", "/usr/sbin", "/sbin", HOME + "/.local/bin")

# The files the sandbox settings hide (hosts/claude/ice.json, denyRead): the same list, for what runs beside a sign-in.
HIDDEN = (".ssh", ".aws", ".azure", ".gnupg", ".config/gcloud", ".config/gh/hosts.yml", ".config/git/credentials",
          ".config/ddl/signing/ddl-release-passphrase", ".git-credentials", ".docker/config.json", ".kube/config", ".netrc",
          ".npmrc", ".pypirc", ".claude.json", ".claude/.credentials.json", ".codex/auth.json", "Library/Keychains", ".env",
          ".env.local")
SECRET_NAME = re.compile(r"/\.env(\.local)?$")

# Who reads which of them to sign in; nobody else does, also in the boxes of `gh` and of the gate.
SIGNS_IN = {".ssh": ("/usr/bin/ssh", "ssh"), ".config/gh/hosts.yml": ("gh",), ".netrc": ("git-remote-https", "git-remote-http"),
            ".config/git/credentials": ("git-credential-store",), ".git-credentials": ("git-credential-store",),
            ".config/ddl/signing/ddl-release-passphrase": ("/usr/bin/ssh-keygen",),  # git starts it to sign an update of DDL
            "Library/Keychains": ("git-credential-osxkeychain", "git-credential-manager", "security", "/usr/bin/ssh", "ssh", "gh",
                                  "git-remote-https")}
# Files of a project that a host or an editor starts programs from; a pull request's agents and skills may, too.
STARTS = re.compile(r"(.*/)?(\.claude/(settings(\.local)?\.json|hooks/.*)|\.codex/(config\.toml|hooks\.json|hooks/.*|rules/.*)|"
                    r"\.mcp\.json|\.vscode/.*)")
UNSTARTED = ("/.claude/settings.json", "/.claude/settings.local.json", "/.claude/hooks", "/.codex/config.toml", "/.codex/hooks.json",
             "/.codex/hooks", "/.codex/rules", "/.mcp.json", "/.vscode")
STARTS_LATER = re.compile(r"(.*/)?(\.claude|\.codex|\.agents)/(?!CLAUDE\.md$).*|\.lfsconfig")

# What may run beside a call: tools that read and write text, none of which runs a program of the project.
TOOLS = ("[", "awk", "base64", "basename", "cat", "cmp", "column", "comm", "cp", "cut", "date", "diff",
         "dirname", "echo", "egrep", "env", "envsubst", "expr", "false", "fgrep", "find", "fold", "gettext",
         "grep", "head", "jq", "ls", "mkdir", "mkfifo", "mktemp", "mv", "nl", "od", "paste", "printf", "pwd",
         "readlink", "realpath", "rev", "rg", "rm", "sed", "seq", "shasum", "sleep", "sort", "stat", "tail",
         "tee", "test", "timeout", "touch", "tr", "true", "uname", "uniq", "wc", "which", "xargs")
WORDS = {"!", "{", "}", "[[", "]]", "if", "then", "elif", "else", "fi", "for", "while", "until", "do", "done", "case",
         "esac", "in", "select", "time", ":", ".", "break", "cd", "continue", "exit", "export", "local", "read", "return",
         "set", "shift", "trap", "type", "unset", "wait", "command", "builtin", "pushd", "popd", "kill", "umask"}

# gh: the operations that run, and which of them only read. Everything else is refused: what shows a key or signs in or
# out (auth token, login, refresh, setup-git), what takes a repository away or opens it (repo delete, edit, archive,
# rename), organization, key and secret settings, extensions and aliases, which are programs.
GH_READS = {
    "pr": {"list", "view", "diff", "checks", "status"}, "issue": {"list", "view", "status"},
    "repo": {"view", "list"}, "label": {"list"}, "release": {"list", "view", "download"},
    "run": {"list", "view", "watch", "download"}, "workflow": {"list", "view"}, "cache": {"list"},
    "search": {"code", "commits", "issues", "prs", "repos"}, "auth": {"status"}, "ruleset": {"list", "view", "check"},
    "variable": {"list", "get"}, "secret": {"list"}, "project": {"list", "view", "item-list", "field-list"},
    "gist": {"list", "view"}, "org": {"list"}, "status": {""}, "browse": {""}, "version": {""}, "help": {""}, "api": {""}}
GH_SENDS = {
    "pr": {"create", "edit", "comment", "review", "ready", "merge", "close", "reopen", "update-branch", "checkout"},
    "issue": {"create", "edit", "comment", "close", "reopen", "develop", "pin", "unpin"},
    "label": {"create", "edit", "delete"}, "repo": {"clone", "create", "set-default", "sync"},
    "release": {"create", "edit", "upload"}, "run": {"rerun", "cancel"}, "workflow": {"run"},
    "project": {"item-add", "item-edit"}}
GH_FINDS = {"--jq", "-q", "--template", "-t", "--field", "-f", "-F", "--raw-field", "--header", "-H", "--search", "-S"}
GH_LONG = {"--body", "--title", "--notes", "--subject", "--description"}  # these take the next word, whatever it is
GH_NOT = {"--web": "opens a browser", "--recover": "reads a file of an earlier try",
          "--recurse-submodules": "takes in what this call does not show"}
RELEASE_VALUES = {"--notes", "-n", "--notes-file", "-F", "--notes-start-tag", "--target", "--title", "-t",
                  "--discussion-category", "--repo", "-R"}
GH_TEXT = {"--body", "-b", "--title", "-t", "--notes", "-n", "--comment", "-c", "--message", "-m", "--field", "-f", "-F",
           "--raw-field", "--header", "-H", "--subject", "--description", "-d", "--homepage", "--jq", "-q"}
API_WRITES = re.compile(r"/?repos/[\w.{}-]+/[\w.{}-]+/(issues|pulls)/((comments/)?\d+)(/(comments|labels(/[^/]+)?|assignees|reactions|"
                        r"requested_reviewers|sub_issues|sub_issue|dependencies/\w+|replies|reviews))*(/\d+)?")
API_TAKES_OFF = re.compile(r".*/(labels|assignees|requested_reviewers|sub_issue)(/[^/]+)?|.*/reactions/\d+")  # what DELETE may name
JQ_READS_KEYS = re.compile(r"\$ENV|\$__prog|(?<![\w.])env(?!\w)")  # gh's own jq would print the sign-in from there

# git: for each operation done outside, its options (one that takes a value ends with `=`). A local operation is not
# here and stays inside the sandbox.
FETCHES = ("--all --append -a --atomic --depth= --deepen= --dry-run --filter= --force -f --jobs= -j= --multiple --no-tags "
           "--no-recurse-submodules --prune -p --prune-tags -P --progress --no-progress --quiet -q --refetch --set-upstream "
           "--shallow-since= --tags -t --unshallow --update-head-ok -u --verbose -v")
GIT = {name: set(options.split()) for name, options in {
    "push": "--all --branches --atomic --delete -d --dry-run -n --follow-tags --no-follow-tags --force -f --force-with-lease "
            "--force-if-includes --no-verify --porcelain --progress --no-progress --prune --push-option= -o= --quiet -q "
            "--set-upstream -u --tags --verbose -v",
    "fetch": FETCHES,
    "pull": FETCHES + " --allow-unrelated-histories --autostash --no-autostash --commit --no-commit --edit --no-edit --ff "
                      "--no-ff --ff-only --log --rebase -r --no-rebase --squash --stat --no-stat",
    "ls-remote": "--branches -b --exit-code --heads -h --quiet -q --refs --sort= --symref --tags -t",
    "clone": "--bare --branch= -b= --depth= --filter= --mirror --no-checkout -n --no-single-branch --no-tags --origin= -o= "
             "--progress --quiet -q --shallow-since= --single-branch --sparse --verbose -v",
    "worktree": "--checkout --no-checkout --detach -d --expire= --force -f --guess-remote --no-guess-remote --lock "
                "--orphan --porcelain --quiet -q --reason= --track --no-track --verbose -v -b= -B= -z",
    "remote": "--add --all --delete --dry-run -n --fetch -f -m= --prune -p --push --tags --no-tags -t= --verbose -v",
    "submodule": "--checkout --depth= --force -f --init --jobs= -j= --progress --quiet -q --recursive --remote --name= -b=",
    "init": "--bare --initial-branch= -b= --object-format= --quiet -q",
    "config": "--add --local --unset --unset-all",
    "lfs": "--all -a --dry-run -d --exclude= -X= --include= -I= --json -j --object-id -o --prune -p --recent -r --refetch",
    "branch": "--move -m -M --set-upstream-to= -u= --unset-upstream"}.items()}
# Within an operation, the first words that need nothing hidden: they stay inside.
GIT_INSIDE = {"worktree": {"list"}, "remote": {"", "get-url"}, "submodule": {"", "status", "summary"}}
GIT_SECOND = {"worktree": {"add", "remove", "prune", "move", "lock", "unlock", "repair"},
              "remote": {"add", "set-url", "rename", "remove", "rm", "show", "update", "prune", "set-head", "set-branches"},
              "submodule": {"update", "add", "sync", "init"},
              "lfs": {"fetch", "push", "pull"}}  # any other, as `git lfs status`, needs no sign-in and stays inside
GIT_HOOKS = {"push": ("pre-push",), "pull": ("pre-merge-commit", "post-merge", "pre-rebase", "post-rewrite", "post-checkout"),
             "worktree": ("post-checkout",), "submodule": ("post-checkout",)}
COMMIT_HOOKS = ("pre-commit", "prepare-commit-msg", "commit-msg", "post-commit", "pre-merge-commit", "pre-rebase",
                "post-rewrite", "post-merge", "post-checkout", "pre-applypatch", "applypatch-msg", "post-applypatch")
# Local operations that write the Git folder of the work tree they stand in. Claude's sandbox closes that of every linked
# work tree the conversation did not enter by the host's own tool: a line that holds one there runs on in that sandbox, and
# hands the operation itself to this file (TREE_SHIM, Call.alongside).
TREE_WRITES = {"add", "am", "apply", "bisect", "checkout", "cherry-pick", "commit", "lfs", "merge", "mv", "read-tree",
               "rebase", "reset", "restore", "revert", "rm", "sparse-checkout", "stash", "switch", "symbolic-ref", "update-index",
               "update-ref"}
RUNS_HOOKS = {"am", "checkout", "cherry-pick", "commit", "merge", "rebase", "revert", "switch"}
# The settings a project's own git configuration may hold. A key outside this list can start a program (a filter, a
# helper, core.sshCommand, an alias) or send elsewhere (url.….insteadOf, http.proxy), and nothing then runs outside.
SETTINGS = re.compile(
    r"core\.(repositoryformatversion|filemode|bare|logallrefupdates|ignorecase|precomposeunicode|symlinks|autocrlf|eol|"
    r"safecrlf|quotepath|longpaths|abbrev|untrackedcache|splitindex|sparsecheckout|sparsecheckoutcone|hookspath|"
    r"preloadindex|commitgraph|multipackindex)|"
    r"remote\..+\.(url|pushurl|fetch|push|tagopt|prune|prunetags|gh-resolved|mirror|skipfetchall|promisor|"
    r"partialclonefilter|followremotehead)|remote\.pushdefault|"
    r"branch\..+\.(remote|pushremote|merge|rebase|description|mergeoptions|gh-merge-base|vscode-merge-base|github-pr-.*)|"
    r"branch\.(autosetupmerge|autosetuprebase|sort)|user\.(name|email|signingkey|useconfigonly)|author\..*|committer\..*|"
    r"submodule\..+\.(url|active|branch|ignore)|submodule\.active|extensions\.(worktreeconfig|objectformat|refstorage|"
    r"partialclone|noop)|core\.(worktree|commentchar|whitespace|sharedrepository|excludesfile|attributesfile|protect\w+)|"
    r"credential\.(.+\.)?(username|usehttppath)|blame\..*|diff\.(algorithm|colormoved\w*|context|noprefix|mnemonicprefix|"
    r"renames|renamelimit|submodule|interhunkcontext|indentheuristic)|http\.(postbuffer|version)|receive\..*|gitflow\..*|"
    r"lfs\.(.+\.)?(access|locksverify)|lfs\.fetch(include|exclude)|pull\..*|push\.(default|autosetupremote|followtags|useforceifincludes)|fetch\.(prune|prunetags|"
    r"writecommitgraph|parallel)|rebase\.(auto.*|updaterefs|stat)|merge\.(ff|conflictstyle|log|renames|stat|autostash)|"
    r"commit\.(gpgsign|verbose|cleanup)|tag\.(gpgsign|sort)|gpg\.format|init\.defaultbranch|rerere\..*|gc\..*|maintenance\..*|"
    r"advice\..*|color\..*|index\..*|pack\..*|feature\..*|status\..*|log\.(date|decorate)|lfs\.repositoryformatversion|"
    r"gui\..*|help\.autocorrect|"
    r"core\.(fsmonitor|pager|editor)|alias\..*")  # FIRM and GIT_EDITOR stand over these; git's own words take no alias
SETTINGS_WITH = {("filter.lfs.clean", "git-lfs clean -- %f"), ("filter.lfs.smudge", "git-lfs smudge -- %f"),
                 ("filter.lfs.process", "git-lfs filter-process"), ("filter.lfs.required", "true")}
# What an agent may write there: names, addresses of a branch, and habits.
WRITES = re.compile(r"user\.(name|email)|branch\..+\.(remote|pushremote|merge|rebase|description|gh-merge-base)|"
                    r"pull\.(rebase|ff)|push\.(default|autosetupremote)|fetch\.prune|init\.defaultbranch|core\.(autocrlf|eol|"
                    r"ignorecase|quotepath|filemode)|merge\.conflictstyle|rerere\.enabled|remote\.pushdefault")
FIRM = ("core.hooksPath=/dev/null", "core.fsmonitor=false", "safe.bareRepository=explicit", "protocol.ext.allow=never",
        "fetch.recurseSubmodules=false", "submodule.recurse=false", "push.recurseSubmodules=no", "core.pager=cat",
        "gc.auto=0")

# What may start beside a sign-in, and which of it reaches the network. Nothing a project holds is among them, so a file
# or a setting of the project that names a program names it in vain, also one put there while a call runs.
STARTED = ("git", "gh", "ssh", "sh", "bash", "git-lfs", "git-credential-manager")
REACHES = ("gh", "ssh", "git-remote-https", "git-remote-http", "git-lfs", "git-credential-manager")
LFS_HOOK = re.compile(r'#!/bin/sh\ncommand -v git-lfs [^\n]*\ngit lfs ([a-z-]+) "\$@"\n?')  # as git-lfs writes its own
SSH = " -o ControlMaster=no -o ControlPath=none"  # a shared connection would outlive the call
# The box of what needs no sign-in has no way to the Keychain, to another application or to launchd, which would start a
# program outside it. These are the services an ordinary program asks for a user's name, a log line or a notice.
CLOSED = """(deny mach-lookup)
(allow mach-lookup {})
(deny mach-register)
(deny lsopen)
(deny appleevent-send)
(deny job-creation)""".format(" ".join('(global-name "com.apple.{}")'.format(name) for name in (
    "system.opendirectoryd.libinfo", "system.opendirectoryd.membership", "system.logger", "logd", "bsd.dirhelper",
    "system.notification_center", "diagnosticd", "CoreServices.coreservicesd", "FontObjectsServer", "fonts",
    "PowerManagement.control", "SystemConfiguration.configd")))
# What `open` shows the person: a page on a host they are signed in to or on this machine, or one of these files.
SHOWN = (".html", ".htm", ".pdf", ".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp")
CACHES = {"npm_config_cache": "npm", "UV_CACHE_DIR": "uv", "PIP_CACHE_DIR": "pip"}

# The gate's subcommands. Those that run a project's own checks (keep, validate) stay inside the host's sandbox; from a
# work tree whose record lies outside the conversation's folder they run in this file's (kept), which hides the same
# files and has no network. Those that start a host or a remote machine sign in there with files the rest may not read.
GATE_CHECKS = {"keep", "validate"}
GATE_REACHES = {"remote", "service", "runner", "table", "measure"}
SECRET_VARIABLE = re.compile(r"(?i)key|token|secret|passw|credential")
GIT_GIVEN = re.compile(r"GIT_CONFIG_(COUNT|KEY_\d+|VALUE_\d+)")  # settings a host gives git, in pairs: one without the other stops git


class Refused(Exception):
    """One operation is not done; its line is the text."""


class Inside(Exception):
    """An operation that needs nothing hidden: it runs in the box, as it would in the host's sandbox."""


# --- the hook's side --------------------------------------------------------------------------------------------------

def door_home():
    return os.path.join(os.environ.get("XDG_STATE_HOME") or os.path.join(HOME, ".local", "state"), "ddl-door")


def gate_word(words):
    """The gate's subcommand of `python3 <an installed gate> …`; None for any other command."""
    if len(words) < 3 or not re.fullmatch(r"python(3(\.\d+)?)?", os.path.basename(words[0])):
        return None
    path = re.sub(r"^(\$HOME|\$\{HOME\}|~)(?=/)", lambda _: HOME, words[1])
    if os.path.realpath(path) not in {os.path.realpath(p) for p in gates()}:
        return None
    rest = words[4:] if words[2] == "--cwd" else words[3:] if words[2].startswith("--cwd=") else words[2:]
    return rest[0] if rest else None


def gates():
    return [os.path.join(HOME, host, "hooks", "ddl_gate.py") for host in (".claude", ".codex")]


def asks(words, apart=False):
    """Whether the command `words` is one this file does outside the sandbox. `apart`: the conversation's folder does
    not hold the project's record, so a check of the gate's cannot write it from inside."""
    name = os.path.basename(words[0]) if words else ""
    if name == "gh" or name == "open" and sys.platform == "darwin":
        return True
    if name == "git":
        verb, rest = git_verb(words[1:])
        if verb not in GIT:
            return False
        if verb == "config":
            return not re.search(r"^(--get.*|-l|--list|--show-.*|get|list)$", " ".join(rest[:1])) and \
                len([w for w in rest if not w.startswith("-")]) > 1 or any(w.startswith("--unset") for w in rest)
        if verb == "branch":
            return any(w.partition("=")[0] in ("-m", "-M", "--move", "-u", "--set-upstream-to", "--unset-upstream") for w in rest)
        first = next((w for w in rest if not w.startswith("-")), "")
        return first in GIT_SECOND[verb] if verb == "lfs" else first not in GIT_INSIDE.get(verb, ())
    word = gate_word(words)
    return word is not None and (apart or word not in GATE_CHECKS or bool(kept_call(words)))


def sending(words):
    """Whether the command `words`, as typed, changes something on GitHub or another remote, or may: the shell fills its
    operation in."""
    words = kept_call(words) or words
    name = os.path.basename(words[0]) if words else ""
    if name == "git":
        verb, rest = git_verb(words[1:])
        if verb == "lfs":
            verb = next((w for w in rest if not w.startswith("-")), "help")  # with options alone it tells its version or help
            if verb == "push":  # a word the shell fills in may take the dry run back
                return sends_large(rest) or any("$" in w or "`" in w for w in rest)
        return verb == "push" or not verb or "$" in verb or "`" in verb
    if name != "gh":
        return False
    if len(words) < 2 or any("$" in word or "`" in word for word in words[1:3]):
        return True
    if words[1:2] == ["api"]:
        return any(re.match(r"-[XfF]|--(method|field|raw-field|input)\b", word) for word in words)
    return len(words) > 2 and words[2] in GH_SENDS.get(words[1], set()) - {"checkout", "clone", "set-default"}


GO_TRUE = ("1", "t", "T", "true", "TRUE", "True")  # what git-lfs, a Go program, reads as yes


def sends_large(rest):
    """Whether `git lfs <rest>` sends large files out: a push, but for one that only lists what it would send."""
    dry = [w.partition("=")[1:] for w in rest[:rest.index("--") if "--" in rest else None]
           if w.partition("=")[0] in ("--dry-run", "-d")]
    return next((w for w in rest if not w.startswith("-")), "") == "push" and (not dry or dry[-1] != ("", "") and dry[-1][1] not in GO_TRUE)


def kept_call(words):
    """The command of `keep … -- <command>` when it is one for this file: a check of the gate's gets no sign-in."""
    inner = words[words.index("--") + 1:] if gate_word(words) == "keep" and "--" in words else []
    return inner if inner and gate_word(inner) is None and asks(inner) else None


def git_verb(args):
    """(the operation, its words) of git's arguments; the options before it are read by git_place."""
    i = 0
    while i < len(args) and args[i].startswith("-"):
        i += 2 if args[i] in ("-C", "-c", "--git-dir", "--work-tree", "--namespace", "--exec-path", "--config-env") else 1
    return (args[i], args[i + 1:]) if i < len(args) else ("", [])


def beside(words, apart=False):
    """What the command `words` is to a line that holds a call for this file: None for the call itself, a text tool or
    a shell word; `git <operation>` for a local git operation; else the program's name."""
    name = os.path.basename(words[0])
    if asks(words, apart) or name in TOOLS or name in WORDS:
        return None
    return "git " + git_verb(words[1:])[0] if name == "git" else name


def caches(environ):
    """The variables that lead npm, uv and pip to caches only the sandbox writes: a program inside could otherwise leave
    its own code in the person's, from which `npx` and `uvx` start programs outside. One the person set stays."""
    home = os.path.join(HOME, ".cache", "ddl")
    found = {name: os.path.join(home, folder) for name, folder in CACHES.items() if name not in environ}
    for path in found.values():
        os.makedirs(path, exist_ok=True)
    return found


def open_call(door, command, **facts):
    """Start `door`, the installed copy of this file, for the typed line `command`; the command that reads its result."""
    home = door_home()
    os.makedirs(home, exist_ok=True)
    sweep(home)
    os.chmod(home, 0o300)  # nobody lists it: a call's folder is known to the command that reads it, and to nothing before
    place, local = os.path.join(home, secrets.token_hex(8)), facts.get("local")
    if local:  # the line can write no pipe in `place`: what it asks lies in the host's temporary folder
        facts["box"] = request_folder(facts["temp"][0])
    os.mkdir(place, 0o700)
    for name in ("alive",) if local else ("alive", "out", "err"):
        os.mkfifo(os.path.join(place, name), 0o600)
    if local:
        os.mkdir(os.path.join(place, "bin"))
        shim = os.path.join(place, "bin", "git")
        with open(shim, "w", encoding="utf-8") as out:
            out.write(TREE_SHIM.replace("@GIT@", shlex.quote(program("git"))).replace("@BOX@", shlex.quote(facts["box"]))
                      .replace("@VERBS@", " ".join(sorted(TREE_WRITES))))
        os.chmod(shim, 0o755)
    with open(os.path.join(place, "answer"), "w", encoding="utf-8") as out:
        out.write(ALONGSIDE.replace("@PLACE@", shlex.quote(place)) if local else ANSWER)
    with open(os.path.join(place, "call.json"), "w", encoding="utf-8") as out:
        json.dump(dict(facts, command=command), out)
    proc = subprocess.Popen([sys.executable, "-I", door, "serve"], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL, cwd="/", start_new_session=True)
    proc.stdin.write(place.encode())
    proc.stdin.close()
    if local:
        return ". {}\n{}".format(shlex.quote(os.path.join(place, "answer")), command)
    return shlex.join(["/bin/sh", os.path.join(place, "answer"), command])


def request_folder(temp):
    """A new folder below `temp` for what one line asks (TREE_SHIM), which no list shows to another conversation's line. Those
    may write `temp` too, so a link in the way is refused: this runs outside the sandbox."""
    boxes = os.path.join(os.path.realpath(temp), "ddl-git")
    try:
        os.mkdir(boxes, 0o300)
    except FileExistsError:
        pass
    if not stat.S_ISDIR(os.lstat(boxes).st_mode):
        raise OSError("{} is no folder".format(boxes))
    os.chmod(boxes, 0o300, follow_symlinks=False)
    box = os.path.join(boxes, secrets.token_hex(8))
    os.mkdir(box, 0o700)
    if os.path.realpath(box) != box:
        os.rmdir(box)
        raise OSError("{} leads elsewhere".format(boxes))
    return box


def serves_trees(path):
    """Whether the installed copy at `path` is one that takes a line's git operations alongside it (Call.alongside)."""
    with open(path, encoding="utf-8") as fh:
        return "\n    def alongside(self" in fh.read()


def sweep(home):
    """Once a day, take away the folders of calls whose process a restart of the machine ended."""
    stamp = home + ".swept"
    try:
        if time.time() - os.stat(stamp).st_mtime < 86400:
            return
    except OSError:
        pass
    open(stamp, "w").close()
    os.chmod(home, 0o700)
    for old in os.listdir(home):
        if time.time() - os.stat(os.path.join(home, old)).st_mtime > 48 * WAIT:
            shutil.rmtree(os.path.join(home, old), ignore_errors=True)


def reading(command):
    """(the call's folder, the line as it was typed) of a command open_call gave; None for any other."""
    if not isinstance(command, str) or "/ddl-door/" not in command:
        return None
    first, _, rest = command.partition("\n")
    try:
        words = ["/bin/sh", shlex.split(first)[1], rest] if first.startswith(". ") else shlex.split(command)
    except (ValueError, IndexError):
        return None
    if len(words) != 3 or words[0] != "/bin/sh" or os.path.basename(words[1]) != "answer":
        return None
    place = os.path.dirname(words[1])
    known = os.path.dirname(place) == door_home() and re.fullmatch(r"[0-9a-f]{16}", os.path.basename(place))
    return (place, words[2]) if known else None


def approve(place):
    """The host asks the person about this call before it runs: what it sends may then be sent."""
    try:
        open(os.path.join(place, "asked"), "x").close()
    except OSError:
        pass


# What the host runs in place of the typed line, inside its sandbox: it opens the pipes to read and gives the exit code.
# `alive` stays open for as long as it runs, so that a call the host stops is stopped outside too. `up` says that this
# file's process runs: without one, the pipes would never open.
ANSWER = """d=${0%/*}
if [ ! -p "$d/alive" ]; then
  echo "DDL: this call is over. Type the command again as you first typed it." >&2
  exit 1
fi
tries=0
while [ ! -e "$d/up" ]; do
  tries=$((tries + 1))
  if [ "$tries" -gt 100 ]; then
    echo "DDL: nothing was run: the program that signs in did not start. Type the command again; if it says this twice, bash bin/doctor.sh in DDL's folder says why." >&2
    exit 1
  fi
  sleep 0.2
done
exec 3<"$d/alive"
cat "$d/err" >&2 &
cat "$d/out"
wait
read -r code <"$d/code"
exit "$code"
"""

# Read by the line's own shell, before the line, where the line stays in the host's sandbox: `git` is then TREE_SHIM. Without
# a door that answers, the line runs as it was typed.
ALONGSIDE = """_ddl=@PLACE@
if [ -p "$_ddl/alive" ]; then
  _ddl_tries=0
  while [ ! -e "$_ddl/up" ] && [ "$_ddl_tries" -lt 50 ]; do _ddl_tries=$((_ddl_tries + 1)); sleep 0.1; done
  if [ -e "$_ddl/up" ]; then exec 9<"$_ddl/alive"; export PATH="$_ddl/bin:$PATH"; fi
fi
unset _ddl _ddl_tries
"""

# `git` of such a line: an operation that writes a Git folder closed to the line goes to the door with the line's own
# variables; any other is git itself.
TREE_SHIM = r"""#!/bin/sh
place= skip= verb= feed= named=
for word do
  if [ -n "$verb" ]; then
    case $word in -|-F-|--stdin|*=-|-p|--patch|-i|--interactive|-e|--edit) feed=1;; -*) ;; *) named=1;; esac
  elif [ -n "$skip" ]; then skip=
  else
    case $word in -C|-c|--git-dir|--work-tree|--namespace|--exec-path|--config-env) skip=1;; -*) ;; *) verb=$word;; esac
  fi
  [ -n "$verb" ] || place=$((place + 1))
done
case " @VERBS@ " in *" $verb "*) ;; *) exec @GIT@ "$@";; esac
case $verb in am|apply) [ -n "$named" ] || feed=1;; esac
folder() {
  all=$# seen=0
  for word do
    [ "$seen" -ge "${place:-0}" ] || set -- "$@" "$word"
    seen=$((seen + 1))
  done
  shift "$all"
  @GIT@ "$@" rev-parse --absolute-git-dir 2>/dev/null
}
closed=$(folder "$@")
if [ -z "$closed" ] || [ -w "$closed" ]; then exec @GIT@ "$@"; fi
ask=@BOX@/$$
mkfifo "$ask.out" "$ask.err" 2>/dev/null || exec @GIT@ "$@"
exec 3<&0
if [ -n "$feed" ]; then mkfifo "$ask.in"; cat <&3 >"$ask.in" & fi
{ printf '%s\0' "$PWD" "$#" "$@"; env -0; } >"$ask.new" && mv "$ask.new" "$ask.ask"
cat "$ask.err" >&2 &
said=$!
cat "$ask.out"
wait "$said"
read -r code <"$ask.code"
[ "$code" = inside ] && exec @GIT@ "$@" <&3
exit "$code"
"""


# --- one call, outside ------------------------------------------------------------------------------------------------

def never_run(*_):
    raise OSError("the host did not run the command")


def serve(place):
    signal.signal(signal.SIGPIPE, signal.SIG_IGN)
    for name in (signal.SIGALRM, signal.SIGTERM):
        signal.signal(name, never_run)
    signal.alarm(WAIT)
    group, begun, call = [], False, {}
    try:
        with open(os.path.join(place, "call.json"), encoding="utf-8") as fh:
            call = json.load(fh)
        open(os.path.join(place, "up"), "x").close()
        alive = os.open(os.path.join(place, "alive"), os.O_WRONLY)  # waits until the command reads
        begun = True
        signal.alarm(0)
        reader = threading.Thread(target=watch, args=(alive, group), daemon=True)
        if call.get("local"):
            reader.start()
            Call(place, call, None, None, group).alongside(reader)
            return
        out, err = (os.open(os.path.join(place, name), os.O_WRONLY) for name in ("out", "err"))
        reader.start()
        try:
            code = Call(place, call, out, err, group).run()
        except Refused as said:
            os.write(err, (str(said) + "\n").encode())
            code = 1
        except Exception as exc:  # said to the person: a silent end would read as an empty answer
            os.write(err, "DDL: this call could not be done ({}: {}).\n".format(type(exc).__name__, exc).encode())
            code = 1
        with open(os.path.join(place, "code"), "w") as fh:
            fh.write("{}\n".format(code if code >= 0 else 128 - code))
        os.close(out)
        os.close(err)
        for _ in range(100):  # until the command has read the code
            os.write(alive, b".")
            time.sleep(0.05)
    except OSError:
        pass
    finally:
        if begun:
            shutil.rmtree(place, ignore_errors=True)
        else:  # a command let run only after the wait still says so itself: its text stays (sweep)
            shutil.rmtree(os.path.join(place, "bin"), ignore_errors=True)
            for name in set(os.listdir(place)) - {"answer"}:
                os.unlink(os.path.join(place, name))
        if call.get("box"):
            shutil.rmtree(call["box"], ignore_errors=True)


def watch(alive, group):
    """End what runs once nobody reads: the host stopped the command, or its time was up."""
    os.set_blocking(alive, False)
    while True:
        time.sleep(0.5)
        try:
            os.write(alive, b".")
        except BlockingIOError:
            pass
        except OSError:
            for proc in list(group):
                try:
                    os.killpg(proc.pid, signal.SIGTERM)
                except OSError:
                    pass
            return


class Call:
    def __init__(self, place, call, out, err, group):
        self.place, self.call, self.out, self.err, self.group = place, call, out, err, group
        self.mac = sys.platform == "darwin"
        self.cwd = os.path.realpath(call["cwd"])
        self.known = {}
        self.temp = [os.path.realpath(path) for path in call["temp"]]
        self.near = os.path.realpath(os.environ.get("TMPDIR") or "/tmp")  # where what runs outside keeps its own files
        self.roots, self.tops, self.commons = self.places()

    def places(self):
        """(folders of the project, top folders of its work trees, its shared git folders). The project is the folder the
        conversation works in, with those Claude's settings add to it (added_folders); the one the call stands in is of it when it lies there or is a work tree of the same repository. The home directory, and what holds it, is
        no project."""
        project = os.path.realpath(self.call["project"])
        near, here = self.repository(project), self.repository(self.cwd)
        inside = (self.cwd + "/").startswith(project + "/")
        same = bool(near and here and near[1] == here[1])
        added = [os.path.realpath(path) for path in self.call.get("added") or ()]
        inside = inside or any((self.cwd + "/").startswith(path + "/") for path in added)
        roots = {project, *added} | ({here[0]} if same and not inside else set())
        found = [one for one in (near, here if inside or same else None, *map(self.repository, added)) if one]
        fits = lambda some: sorted(path for path in some if not (HOME + "/").startswith(path.rstrip("/") + "/"))
        return fits(roots), fits({one[0] for one in found}), fits({one[1] for one in found})

    def repository(self, cwd):
        """(its top folder, its shared git folder) of the repository `cwd` stands in. None for none, and for one whose
        `.git` leads to a repository that does not know this folder: a file written in the project could name any."""
        if cwd in self.known:
            return self.known[cwd]
        if not os.path.isdir(cwd):
            return None
        top, folder, common = (self.git_says(cwd, word) for word in ("--show-toplevel", "--git-dir", "--git-common-dir"))
        own = False
        if top and folder and common and folder != common:
            try:
                with open(os.path.join(folder, "gitdir"), encoding="utf-8") as fh:
                    own = os.path.dirname(folder) == common + "/worktrees" and \
                        os.path.realpath(fh.read().strip()) == os.path.join(top, ".git")
            except OSError:
                pass
        elif top and common:
            above = None if common == os.path.join(top, ".git") else self.repository(os.path.dirname(top))
            own = common == os.path.join(top, ".git") or bool(above) and common.startswith(above[1] + "/modules/")
        self.known[cwd] = (top, common) if own else None
        return self.known[cwd]

    def git_says(self, cwd, *words):
        done = subprocess.run([program("git"), *settings(FIRM), "rev-parse", "--path-format=absolute", *words], cwd=cwd,
                              env=clean_env(), capture_output=True, text=True, stdin=subprocess.DEVNULL)
        return os.path.realpath(done.stdout.strip()) if done.returncode == 0 and done.stdout.strip() else None

    def run(self):
        others = self.call.get("beside") or []
        strange = [name for name in others if not name.startswith("git ")]
        if strange:
            raise Refused("DDL: nothing was run. `{}` cannot run in one line with a call that uses your sign-in. Type the "
                          "`gh`, `git` or gate part as a call of its own.".format("`, `".join(strange[:3])))
        if any(name[4:] in RUNS_HOOKS for name in others) and self.hooks(self.cwd, COMMIT_HOOKS):
            raise Refused("DDL: nothing was run. This project has git hooks, and they cannot run in one line with a call "
                          "that uses your sign-in. Type `{}` as a call of its own.".format(
                              next(name for name in others if name[4:] in RUNS_HOOKS)))
        words = self.call.get("plain")
        if words:
            try:
                return self.carry(self.cwd, os.path.basename(words[0]), words[1:], self.out, self.err).wait()
            except Inside:
                pass
        if not self.mac:
            raise Refused("DDL: nothing was run. On this system `gh`, `git push` and the gate run only as a call of their "
                          "own, without `|`, `>` or another command in the line.")
        return self.boxed()

    # --- the rest of the line ---

    def alongside(self, reader):
        """The git operations of TREE_WRITES that a line running in the host's sandbox hands over (TREE_SHIM), one by one, until
        nothing of the line is left to read."""
        box, seen, rest = self.call["box"], set(), 0.02
        while reader.is_alive():
            new = [name for name in os.listdir(box) if name.endswith(".ask") and name not in seen]
            for name in new:
                seen.add(name)
                threading.Thread(target=self.answer, args=(os.path.join(box, name[:-4]), self.tree_git), daemon=True).start()
            rest = 0.02 if new else min(rest * 1.02, 0.25)
            time.sleep(rest)

    def tree_git(self, words, out, err, fed):
        """One such operation in the box of a check, with the line's own variables: its hooks run as in the host's sandbox,
        and it reads no key and reaches nobody but this machine."""
        count, own = int(words[1]), os.path.join(self.place, "bin")
        args = words[2:2 + count]
        told = dict(pair.split("=", 1) for pair in words[2 + count:] if re.match(r"[A-Za-z_][^=]*=", pair))
        if git_verb(args)[0] not in TREE_WRITES:
            raise Inside()
        told["PATH"] = os.pathsep.join(path for path in told.get("PATH", "").split(os.pathsep) if path and path != own) \
            or os.pathsep.join(PLACES)
        # The variables are set in the box: none of them reaches the system's program that makes it.
        proc = subprocess.Popen(["/usr/bin/sandbox-exec", "-p", self.kept(self.temp), "/usr/bin/env", "-i",
                                 *("{}={}".format(*pair) for pair in told.items()), program("git"), *args], cwd=words[0], env=clean_env(),
                                stdin=subprocess.DEVNULL if fed is None else fed, stdout=out, stderr=err, start_new_session=True)
        self.group.append(proc)
        return proc

    def shell(self):
        return ["/bin/bash", "--noprofile", "--norc", "-c"] if os.path.basename(self.call.get("shell") or "") == "bash" \
            else ["/bin/zsh", "-f", "-c"]

    def boxed(self):
        """The typed line in this file's own sandbox, where `gh`, `git` and `python3` are SHIM: they hand their words to
        this process, which does the operation outside (carry)."""
        shims, box = os.path.join(self.place, "bin"), os.path.join(self.place, "box")
        os.mkdir(shims)
        os.mkdir(box)
        for name in ("gh", "git", "open", "python3", "python"):
            path = os.path.join(shims, name)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(SHIM)
            os.chmod(path, 0o755)
        search = search_program(shims)
        git = os.path.join(self.git_folder(), "git")
        env = dict(clean_env(), DDL_DOOR=box, DDL_GIT=git, DDL_GIT_OUTSIDE=" ".join(GIT), GIT_EDITOR="false", GIT_PAGER="cat",
                   PATH=os.pathsep.join((shims, *PLACES)), TMPDIR=self.temp[0], TMPPREFIX=self.temp[0] + "/zsh")
        proc = subprocess.Popen(["/usr/bin/sandbox-exec", "-p", self.profile(shims, box, search), *self.shell(), self.call["command"]],
                                cwd=self.cwd, env=env, stdin=subprocess.DEVNULL, stdout=self.out, stderr=self.err,
                                start_new_session=True)
        self.group.append(proc)
        seen = set()
        while proc.poll() is None:
            for name in os.listdir(box):
                if name.endswith(".ask") and name not in seen:
                    seen.add(name)
                    threading.Thread(target=self.answer, args=(os.path.join(box, name[:-4]),), daemon=True).start()
            time.sleep(0.01)
        return proc.returncode

    def answer(self, base, start=None):
        """One operation the line asks for, done outside: its output through the pipes of SHIM, then its exit code. `start`
        starts it from its words where they are not SHIM's."""
        with os.fdopen(os.open(base + ".ask", os.O_RDONLY | os.O_NOFOLLOW), "rb") as fh:
            words = [os.fsdecode(w) for w in fh.read().split(b"\0")[:-1]]
        fed = pipe(base + ".in", os.O_RDONLY) if os.path.lexists(base + ".in") else None
        out, err = pipe(base + ".out", os.O_WRONLY), pipe(base + ".err", os.O_WRONLY)
        try:
            chosen = dict(zip(("GH_REPO", "GH_HOST"), words[2:4]))
            code = (start(words, out, err, fed) if start else
                    self.carry(words[0], words[1], words[4:], out, err, fed, chosen)).wait()
        except Inside:
            code = "inside"
        except Refused as said:
            os.write(err, (str(said) + "\n").encode())
            code = 1
        except Exception as exc:
            os.write(err, "DDL: this call could not be done ({}: {}).\n".format(type(exc).__name__, exc).encode())
            code = 1
        with os.fdopen(os.open(base + ".code", os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600), "w") as fh:
            fh.write("{}\n".format(128 - code if isinstance(code, int) and code < 0 else code))
        for fd in (out, err, fed):
            if fd is not None:
                os.close(fd)

    def git_folder(self):
        return os.path.realpath(git_programs())

    def profile(self, shims, box, search):
        tools = {path for name in TOOLS + ("sh", "bash", "zsh", "git-lfs") for folder in PLACES[:4]
                 for path in (os.path.join(folder, name),) if os.path.exists(path)}
        tools |= {os.path.realpath(path) for path in tools | set(search)} | set(search)
        folder = self.git_folder()
        git = {os.path.realpath(os.path.join(folder, "git")), os.path.join(folder, "git")}
        return "\n".join([
            "(version 1)", "(allow default)", "(deny network*)", "(deny signal)", "(allow signal (target same-sandbox))", CLOSED,
            "(deny process-exec*)", "(allow process-exec* {} {})".format(
                paths("literal", sorted(tools | git | set(self.lfs_hooks(self.cwd)))), paths("subpath", [shims, folder])),
            "(deny process-exec* (regex #\"/git-credential[^/]*$\"))", hide(), "(deny file-write*)", "(allow file-write* {} (literal \"/dev/null\") (literal \"/dev/tty\") "
            "(regex #\"^/dev/fd/\"))".format(paths("subpath", [*self.roots, *self.temp, *self.commons, box])),
            self.guarded()])

    def guarded(self):
        """What no line may write in the project or its work trees: git's settings and hooks, what the hosts and an editor
        start, and where a Git folder or a work tree's `.git` file leads and the submodules' own folders: from there the
        next git outside would take settings that start a program. Nor may a line give the project's `.env` another name,
        under which it could be read."""
        kept = [path + tail for path in self.commons for tail in (
            "/config", "/config.lock", "/hooks", "/modules", "/info", "/commondir")]
        kept += [root + tail for root in sorted({*self.roots, *self.tops}) for tail in (
            *UNSTARTED, "/.claude/agents", "/.claude/commands", "/.claude/skills", "/.agents")]
        trees = [path + "/worktrees" for path in self.commons]
        names = [os.path.join(path, name) for path in trees if os.path.isdir(path) for name in os.listdir(path)]
        tops = [top for top in map(top_of, names) if top]
        kept += [name + "/modules" for name in names] + [top + tail for top in tops for tail in UNSTARTED]
        fixed = [*self.commons, *trees, *names, *(name + tail for name in names for tail in ("/commondir", "/gitdir")),
                 *(top + "/.git" for top in sorted({*self.roots, *self.tops, *tops}) if os.path.lexists(top + "/.git"))]
        later = " ".join('(regex #"^{}/[^/]+(/(commondir|gitdir|modules)(\\.lock)?(/|$)|$)")'.format(  # made or moved in
            re.sub(r"([][.*+?^$(){}|\\])", r"\\\1", path).replace('"', ".")) for path in trees)
        return "(deny file-write* {} {} {} (regex #\"/config\\.worktree(\\.lock)?$\"))\n(deny file-write-unlink file-link " \
            "file-clone (require-all (regex #\"/\\.env(\\.local)?$\") (require-not (require-any {}))))".format(
                paths("subpath", kept), paths("literal", fixed), later, paths("subpath", [*self.temp, self.near]))

    def kept(self, temp=None):
        """The box of a check of the project's own, run by the gate: as the host's sandbox, with the project's record
        writable. A `.env` the person opened for this project is read there, and one a test makes in a temporary folder.
        `temp`: the temporary folders, where the person's own is not among them."""
        temp = temp or [*self.temp, self.near]
        own = [os.path.dirname(path) + "/.ddl" for path in self.commons]
        opened = [path for path in self.call.get("opened") or () if any(path.startswith(root + "/") for root in self.roots)]
        return "\n".join([
            "(version 1)", "(allow default)", "(deny network*)", "(allow network-bind network-inbound (local ip \"localhost:*\"))",
            "(allow network-outbound (remote ip \"localhost:*\"))", CLOSED, "(deny signal)",
            "(allow signal (target same-sandbox))", hide(), "(allow file-read* {})".format(paths("literal", opened)) if opened else "",
            "(allow file-read* (require-all (regex #\"/\\.env(\\.local)?$\") (require-any {})))".format(paths("subpath", temp)),
            "(deny file-write*)", "(allow file-write* {} (regex #\"^/dev/\"))".format(paths("subpath", [
                *self.roots, *temp, *self.commons, *own, HOME + "/.cache/ddl"])), self.guarded()])

    # --- one operation, outside ---

    def carry(self, cwd, name, args, out, err, fed=None, chosen=None):
        """The started process of one operation; Refused when it is not one of the tables', Inside when it needs nothing
        hidden."""
        if name == "gh":
            argv, env, wrapped = self.gh(cwd, args, err, {key: value for key, value in (chosen or {}).items() if value})
        else:
            argv, env, wrapped = {"git": self.git, "open": self.open}.get(name, self.gate)(cwd, args, err)
        if self.mac and wrapped:
            argv = ["/usr/bin/sandbox-exec", "-p", wrapped, *argv]
        proc = subprocess.Popen(argv, cwd=cwd, env=env, stdin=subprocess.DEVNULL if fed is None else fed, stdout=out,
                                stderr=err, start_new_session=True)
        self.group.append(proc)
        return proc

    def sends(self, typed):
        """Codex runs what stays in its sandbox without asking, so there an operation that sends waits for the gate's
        yes or the person's. Claude asks about the whole call before it runs."""
        if self.call.get("runtime") == "codex" and not self.call.get("allowed") \
                and not os.path.exists(os.path.join(self.place, "asked")):
            raise Refused("DDL: `{}` sends something out, so the person is asked first. Type the same command again with "
                          "sandbox_permissions `require_escalated`.".format(typed))

    def gh(self, cwd, args, err, chosen):
        """`chosen`: the repository and the host the typed line set as GH_REPO and GH_HOST."""
        if args[:1] == ["--version"]:
            args = ["version"]
        if not args or args[0] == "help" or "--help" in args or "-h" in args and args[0] != "auth":
            told = [word for word in args if re.fullmatch(r"[a-z][a-z-]*", word) and word != "help"][:2]
            return [program("gh"), "help", *told], dict(self.gh_env(), GH_CONFIG_DIR=self.place), "(version 1)\n(allow default)\n(deny network*)\n" \
                "(deny file-write*)\n(allow file-write* (regex #\"^/dev/\"))\n" + hide()
        name = args[0]
        second = args[1] if len(args) > 1 and not args[1].startswith("-") and name not in ("api", "browse") else ""
        typed = "gh " + " ".join(filter(None, (name, second)))
        reads = second in GH_READS.get(name, ())
        if not reads and second not in GH_SENDS.get(name, ()):
            raise undone("gh", args, "`{}` is not one of the operations DDL does for an agent".format(typed))
        self.gh_words(args, name, second)
        self.gh_addresses(args, name, second, chosen)
        given = self.by_value(cwd, name, second, args)
        if (self.api(args[1:], given[1:]) if name == "api" else not reads):
            self.sends(typed)
        after = args.index("--") if "--" in args else len(args)
        if after < len(args) and ((name, second) != ("repo", "clone") or self.options(args, "clone", args[after + 1:], "gh")):
            raise undone("gh", args, "DDL does not know what follows `--` here", without("--") + " " + UNDONE)
        plain = [args[i] for i in plain_words(args[:after], {"-u", "--upstream-remote-name", "-b", "--branch", "-R", "--repo"})][2:]
        if (name, second) in (("repo", "clone"), ("release", "download"), ("run", "download")):
            for path in values_of(args, ("-D", "--dir", "-O", "--output")) + (plain[1:2] if name == "repo" else []):
                self.within(cwd, path)
        for path in values_of(args, ("-s", "--source")) if (name, second) == ("repo", "create") else ():
            self.within(cwd, path)
            self.project_settings(os.path.join(cwd, os.path.expanduser(path)), "gh", args)
        if self.git_says(cwd, "--git-dir"):
            self.project_settings(cwd, "gh", args)
            skipped = self.hooks(cwd, ("post-checkout", "post-merge")) if (name, second) == ("pr", "checkout") else []
            if skipped:
                self.not_run(err, skipped, cwd)
        if (name, second) == ("pr", "checkout"):
            repo = [word for one in values_of(args, ("-R", "--repo"))[-1:] for word in ("-R", one)]
            listed = subprocess.run([program("gh"), "pr", "diff", *plain[:1], *repo, "--name-only"], cwd=cwd, capture_output=True,
                                    env=dict(self.gh_env(), **chosen), text=True, stdin=subprocess.DEVNULL)
            if listed.returncode:
                raise undone("gh", args, "the files this pull request changes could not be listed",
                             "`gh pr diff --name-only` with the same words says why.")
            self.starters("gh", args, listed.stdout.splitlines(), STARTS_LATER)
            self.lfs_addresses(cwd, "gh", args, ())
        return [program("gh"), *given], dict(self.gh_env(), **chosen), self.gh_box(settings_too=second not in ("download", "clone"))

    def gh_words(self, args, name, second):
        """Refused for a word `gh` could read in another way than this file does, and for an option that shows a key, opens
        a program or leads `gh` to a file by itself."""
        for before, word in zip(["", *args], args):
            flag = word.partition("=")[0]
            if before in GH_LONG:
                continue
            if re.match(r"-[A-Za-z].", word) and not re.fullmatch(r"-L\d+", word):
                raise Refused("DDL: nothing was run. Write each short option of `gh` apart, with a space before its value, as "
                              "`-R owner/name` or `-d -F notes.md`; here it is `{}`.".format(word[:40]))
            if flag in GH_NOT or flag == "-w" and name != "run":
                raise undone("gh", args, "`{}` {}".format(flag, GH_NOT.get(flag, GH_NOT["--web"])), without(flag))
            if flag in ("--template", "-T") and second == "create" and name in ("pr", "issue"):
                raise undone("gh", args, "`{}` reads a file DDL does not see".format(flag),
                             "Use `--body-file <file>`.")
            if name == "auth" and word.startswith("-") and flag not in ("--active", "-a", "--hostname", "-h"):
                raise undone("gh", args, "`{}` can show a key".format(flag), without(flag))
        for value in values_of(args, ("--jq", "-q")):
            if JQ_READS_KEYS.search(value):
                raise undone("gh", args, "this `--jq` reads the environment, where the sign-in is",
                             "Type it without `env` and `$ENV`.")

    def by_value(self, cwd, name, second, args):
        """The arguments with each file `gh` is to read or send replaced by this process's own copy of it. `gh` alone may
        read the person's sign-in, so a name it opens itself could lead there; what is copied is looked at once open."""
        given, fields = list(args), name in ("api", "workflow")
        files = ("--body-file", "--notes-file", "--input") + (() if fields else ("-F",))
        pairs = ("--field", "-F") if fields else ()
        for i, word in enumerate(args):
            flag, joined, value = word.partition("=") if word.startswith("--") else ("", "", "")
            if i and args[i - 1] in files + pairs:
                flag, joined, value = args[i - 1], "", word
            lead = flag + joined if joined else ""
            if flag in files and value and value != "-":
                given[i] = lead + self.copied(cwd, value)
            elif flag in pairs:
                key, _, path = value.partition("=")
                if path.startswith("@") and path != "@-":
                    given[i] = lead + key + "=@" + self.copied(cwd, path[1:])
        if name == "release" and second in ("create", "upload"):
            for i in plain_words(args, RELEASE_VALUES)[3:]:
                path, sign, label = args[i].partition("#")
                given[i] = self.copied(cwd, path) + sign + label
        return given

    def copied(self, cwd, path):
        full = os.path.join(cwd, os.path.expanduser(path))
        try:
            fd = os.open(full, os.O_RDONLY | os.O_NONBLOCK)
        except OSError as exc:
            raise Refused("DDL: {} cannot be read ({}).".format(path, exc.strerror)) from None
        with os.fdopen(fd, "rb") as fh:
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                raise Refused("DDL: {} is no ordinary file.".format(path))
            real = os.fsdecode(fcntl.fcntl(fd, fcntl.F_GETPATH, bytes(1024)).split(b"\0")[0]) if self.mac else \
                os.path.realpath("/proc/self/fd/{}".format(fd))
            if hidden(real):
                raise Refused("DDL: {} holds keys, so it is not read for an agent.".format(path))
            folder = os.path.join(self.place, "files", secrets.token_hex(4))
            os.makedirs(folder)
            copy = os.path.join(folder, os.path.basename(path))
            with open(copy, "wb") as out:
                shutil.copyfileobj(fh, out)
        return copy

    def starters(self, name, args, files, also=None):
        """Refused when a change brings files a host or an editor starts programs from."""
        found = [path for path in files if STARTS.fullmatch(path) or also and also.fullmatch(path)]
        if found:
            raise undone(name, args, "it changes `{}`, from which programs start outside the sandbox".format(found[0]))

    def api(self, args, given):
        """Whether a `gh api` call writes; Refused for one that writes elsewhere than on an issue or a pull request. In
        `given` the files it names are this process's copies."""
        flags = {"-X", "--method", "-f", "--raw-field", "-F", "--field", "--input", "-H", "--header", "-q", "--jq", "-t",
                 "--template", "--cache", "-p", "--preview", "--hostname"}
        method, fields, where, i = None, [], None, 0
        while i < len(args):
            flag, joined, value = args[i].partition("=") if args[i].startswith("--") else (args[i], "", "")
            if flag in flags:
                if not joined:
                    i += 1
                    value = args[i] if i < len(args) else ""
                if flag in ("-X", "--method"):
                    method = value.upper()
                elif flag in ("-f", "--raw-field", "-F", "--field", "--input"):
                    fields.append(value)
            elif flag.startswith("-") and flag not in ("-i", "--include", "--paginate", "--slurp", "--silent", "--verbose"):
                raise undone("gh", ["api", *args], "`{}` is not an option DDL knows".format(flag), without(flag))
            elif not flag.startswith("-"):
                where = where or args[i]
            i += 1
        where = (where or "").strip("/")
        if where == "graphql":
            texts = list(fields)
            for word in given:
                if "=@" + self.place in word:
                    with open(word.partition("=@")[2], encoding="utf-8", errors="replace") as fh:
                        texts.append(fh.read())
            if any(re.search(r"\bmutation\b", text) or text.endswith("=@-") for text in texts) or \
                    any(word.startswith("--input") for word in args):
                raise undone("gh", ["api", *args], "this changes something on GitHub",
                             "Use the `gh issue` or `gh pr` operation for it. What has none stays undone: write it and the "
                             "reason on the Card, or in your report without one.")
            return False
        if (method or ("POST" if fields else "GET")) in ("GET", "HEAD"):
            return False
        if method == "DELETE" and not API_TAKES_OFF.fullmatch(where):
            raise undone("gh", ["api", *args], "this deletes something on GitHub")
        if not API_WRITES.fullmatch(where):
            raise undone("gh", ["api", *args], "this changes something on GitHub other than an issue or a pull request")
        return True

    def gh_addresses(self, args, name, second, chosen):
        """Refused for a host the person is not signed in to: `gh` would send there."""
        texts = GH_FINDS if second in GH_READS.get(name, ()) else GH_TEXT
        named = values_of(args, ("-R", "--repo")) + [chosen.get("GH_REPO", "")]
        hosts = values_of(args, ("--hostname",) + (("-h",) if name == "auth" else ())) + [chosen.get("GH_HOST", "")]
        for before, word in zip(args, args[1:]):
            if before not in texts and name != "search":
                value = word.partition("=")[2] if word.startswith("--") else word
                named += [value] if name == "repo" or "://" in word and not word.startswith("-") else []
        for value in named:
            first = value.split("/")[0]
            if "://" in value or "@" in value:
                hosts.append(address_host(value) or value)
            elif value.count("/") == 2 and re.fullmatch(r"[\w-]+(\.[\w-]+)+", first):
                hosts.append(first)
        for host in filter(None, hosts):
            if host.lower() not in signed_hosts() | {"api.github.com"}:
                raise undone("gh", args, "you are not signed in to {}".format(host))

    def gh_env(self):
        env = dict(clean_env(), GH_PROMPT_DISABLED="1", GH_NO_UPDATE_NOTIFIER="1", GH_PAGER="cat", GIT_EDITOR="false",
                   GIT_CONFIG_COUNT=str(len(FIRM)), GIT_SSH_COMMAND=ssh_command())
        for i, row in enumerate(FIRM):
            env["GIT_CONFIG_KEY_{}".format(i)], _, env["GIT_CONFIG_VALUE_{}".format(i)] = row.partition("=")
        return env

    def gh_box(self, settings_too):
        """`gh` reads its own sign-in and no other hidden file, and writes in the project, there never what starts a
        program (git's settings only where the operation is to change them)."""
        writes = [*self.roots, *self.tops, *self.commons, *self.temp, self.near, HOME + "/.cache/gh", HOME + "/.local/state/gh"]
        return "\n".join(["(version 1)", "(allow default)", self.alone(), "(deny file-write*)",
                          "(allow file-write* {} (regex #\"^/dev/\"))".format(paths("subpath", writes)),
                          self.unstarted() if settings_too else self.guarded()])

    def alone(self):
        """Beside a sign-in only the programs of STARTED and those the person's own git settings name start, and only
        those of REACHES have the network."""
        folder = self.git_folder()

        def found(names):
            some = {os.path.join(place, name) for name in names for place in (*PLACES, folder)}
            return {one for path in some if os.path.exists(path) for one in (path, os.path.realpath(path))}

        own = {one for path in own_programs() for one in (path, os.path.realpath(path))}
        hook = os.path.join(self.place, "hooks", "pre-push")  # lfs_sends
        started = found(STARTED + TOOLS + (() if token_in_file() else ("security",))) | own
        started.add(os.path.realpath(os.path.join(folder, "..", "..", "bin", "git")))  # what Apple's /usr/bin/git starts
        return "\n".join([
            hide(sign_in=True), "(deny process-exec*)", "(allow process-exec* {} {})".format(
                paths("literal", sorted(started | {hook, os.path.realpath(hook)})), paths("subpath", [folder])),
            "(deny network*)", "(allow network* {})".format(paths("process-path", sorted(found(REACHES) | own))),
            "(deny lsopen)", "(deny appleevent-send)", "(deny job-creation)"])

    def unstarted(self):
        """What no operation outside writes in the project, its git settings aside: files programs start from."""
        kept = [path + "/hooks" for path in self.commons]
        kept += [root + tail for root in [*self.roots, *self.tops] for tail in UNSTARTED]
        return "(deny file-write* {})".format(paths("subpath", kept))

    def open(self, cwd, args, err):
        """`open` for a page the person is to look at. Any other file could start a program outside the sandbox."""
        shown = []
        for word in args:
            if word == "-g":
                continue
            here = re.match(r"https?://(localhost|127\.0\.0\.1|\[::1\])(:\d+)?(/|$)", word)
            path = os.path.realpath(os.path.join(cwd, os.path.expanduser(re.sub(r"^file://(?=/)", "", word))))
            if here or "://" in word and address_host(word) in signed_hosts():
                shown.append(word)
            elif not word.startswith("-") and os.path.isfile(path) and path.lower().endswith(SHOWN) and \
                    any(path.startswith(root + "/") for root in self.roots + self.tops + self.temp):
                shown.append(path)
            else:
                raise undone("open", args, "`{}` is no page on a host you are signed in to, on this machine or in this "
                                           "project".format(word), "Give its path or address in your reply.")
        return ["/usr/bin/open", *(["-g"] if "-g" in args else []), *shown], clean_env(), None

    def gate(self, cwd, args, err):
        word = gate_word(["python3", *args])
        if word is None:
            raise Refused("DDL: `python3 {}` cannot run in one line with a call that uses your sign-in. Type it as a call of "
                          "its own.".format(" ".join(args[:1])))
        path = re.sub(r"^(\$HOME|\$\{HOME\}|~)(?=/)", lambda _: HOME, args[0])
        inner = kept_call(["python3", *args])
        if inner:
            raise Refused("DDL: nothing was run. `keep` runs a check, and a check gets no sign-in. Type the command as a call "
                          "of its own: {}".format(said(os.path.basename(inner[0]), inner[1:])))
        if word in GATE_CHECKS:
            env = dict(check_env(), TMPPREFIX=self.near + "/zsh", **(self.call.get("names") or {}))  # zsh's here-documents
            return [sys.executable, path, *args[1:]], env, self.kept()
        self.no_hidden(cwd, args[1:])
        if self.git_says(cwd, "--git-dir"):
            self.project_settings(cwd, "python3", args)
        env = {k: v for k, v in os.environ.items() if k.startswith(("CLAUDE", "CODEX", "DDL_", "AI_"))}
        env.update(clean_env(), **(self.call.get("names") or {}))
        if word in GATE_REACHES or word == "turn" and "review" in args:
            return [sys.executable, path, *args[1:]], env, None
        return [sys.executable, path, *args[1:]], env, "(version 1)\n(allow default)\n" + hide(sign_in=True)

    def git(self, cwd, args, err):
        i, extra = 0, []
        while i < len(args) and args[i].startswith("-"):
            if args[i] == "-C" and i + 1 < len(args):
                cwd = os.path.normpath(os.path.join(cwd, os.path.expanduser(args[i + 1])))
                i += 2
            elif args[i] == "-c" and i + 1 < len(args) and (WRITES.fullmatch(args[i + 1].partition("=")[0].lower())
                                                            or args[i + 1] in FIRM):
                extra += ["-c", args[i + 1]]
                i += 2
            elif args[i] in ("--no-pager", "-P"):
                i += 1
            else:
                raise undone("git", args, "`git {}` can start a program or lead elsewhere".format(args[i]), without(args[i]))
        verb, rest = (args[i], args[i + 1:]) if i < len(args) else ("", [])
        if verb not in GIT or not asks(["git", verb, *rest]):
            raise Inside()
        if not os.path.isdir(cwd):
            raise Refused("DDL: there is no folder {}.".format(cwd))
        names = self.options(args, verb, rest)
        self.no_hidden(cwd, rest)
        inside = self.git_says(cwd, "--git-dir")
        if inside:
            self.project_settings(cwd, "git", args)
        elif verb not in ("clone", "init", "ls-remote"):
            raise Inside()  # git's own words for a folder that is no repository
        getattr(self, "git_" + verb.replace("-", "_"))(cwd, args, rest, names)
        skipped = self.hooks(cwd, GIT_HOOKS.get(verb, ())) if inside and "--no-verify" not in rest else []
        if skipped:
            self.not_run(err, skipped, cwd)
        if inside:
            self.lfs_addresses(cwd, "git", args, names)
            if verb == "push" and "--no-verify" not in rest and "pre-push" in self.lfs_hooks(cwd).values():
                extra += ["-c", "core.hooksPath=" + self.lfs_sends()]
        env = dict(clean_env(), GIT_EDITOR="false", GIT_SSH_COMMAND=ssh_command())
        return [program("git"), *settings(FIRM), *extra, "-C", cwd, verb, *rest], env, self.git_box()

    def not_run(self, err, hooks, cwd):
        os.write(err, "DDL: this project's git hook {} was not run: a project's program does not run outside the sandbox, so "
                      "what it checks is unchecked. Read it in {}, run what it checks inside, and say in your report what that "
                      "showed.\n".format(", ".join(hooks), self.hooks_folder(cwd)).encode())

    def git_box(self):
        writes = [*self.roots, *self.tops, *self.commons, *(os.path.dirname(path) for path in self.commons), *self.temp,
                  self.near, HOME + "/.ssh/known_hosts", HOME + "/.ssh/known_hosts.old", HOME + "/Library/Keychains"]
        return "(version 1)\n(allow default)\n{}\n(deny file-write*)\n(allow file-write* {} (regex #\"^/dev/\"))\n{}".format(
            self.alone(), paths("subpath", [path for path in writes if not (HOME + "/").startswith(path.rstrip("/") + "/")]),
            self.unstarted())

    def options(self, args, verb, rest, name="git"):
        """The words of an operation that are no option; Refused for an option outside its table."""
        known, names, i = GIT[verb], [], 0
        while i < len(rest):
            word = rest[i]
            if word == "--":
                return names + rest[i + 1:]
            flag, joined, _ = word.partition("=")
            if not word.startswith("-") or word == "-":
                names.append(word)
            elif flag + "=" in known:
                i += 0 if joined else 1
            elif flag in known:
                pass
            elif re.fullmatch(r"-[a-zA-Z]{2,}", word) and all("-" + letter in known for letter in word[1:]):
                pass
            else:
                raise undone(name, args, "`{}` is not an option DDL knows for `git {}`".format(flag, verb), without(flag))
            i += 1
        return names

    def address(self, args, text):
        """An address git may exchange with: a host the person is signed in to. A path on this machine is Inside's."""
        host = address_host(text)
        if host is None:
            if ":" in text and "/" in text and not text.startswith("/") or not text:
                raise undone("git", args, "`{}` is no address git may exchange with here".format(text), SIGNED_IN)
            raise Inside()
        if host not in signed_hosts() and (text.lower().startswith("https:") or ssh_host(host) not in signed_hosts()):
            raise undone("git", args, "you are not signed in to {}".format(host))

    def remotes(self, cwd, args, names, push=False, every=False):
        """Check the address the operation uses: the remote or the address it names, else the one git takes for the
        branch; with `every`, each remote of the project."""
        have = self.reads(cwd, "remote").split()
        for name in have if every else names[:1] or self.taken(cwd, have, push):
            if name == ".":
                continue
            if name in have:
                for flags in (["--push"],) if push else ([],):
                    for url in self.reads(cwd, "remote", "get-url", "--all", *flags, name).splitlines():
                        self.address(args, url)
            else:
                self.address(args, name)

    def taken(self, cwd, have, push):
        """The remotes git may take when none is named: the branch's own, else origin, else any there is."""
        def says(key):
            return self.reads(cwd, "config", "--get", key).strip()

        branch = "branch.{}.".format(self.reads(cwd, "symbolic-ref", "-q", "--short", "HEAD").strip())
        named = push and (says(branch + "pushRemote") or says("remote.pushDefault")) or says(branch + "remote")
        return [named] if named else ["origin"] if "origin" in have or not have else have

    def reads(self, cwd, *words):
        return subprocess.run([program("git"), *settings(FIRM), "-C", cwd, *words], env=clean_env(), capture_output=True,
                              text=True, stdin=subprocess.DEVNULL).stdout

    def git_push(self, cwd, args, rest, names):
        self.remotes(cwd, args, names, push=True)
        self.sends("git push")

    def git_fetch(self, cwd, args, rest, names):
        every = not names and self.reads(cwd, "config", "--type=bool", "--get", "fetch.all").strip() == "true"
        self.remotes(cwd, args, names, every=every or "--multiple" in rest or "--all" in rest or "-a" in rest)

    def git_pull(self, cwd, args, rest, names):
        """What it brings is fetched and looked at first: a change to a file programs start from is the person's to take."""
        self.git_fetch(cwd, args, rest, names)
        done = subprocess.run(["/usr/bin/sandbox-exec", "-p", self.git_box()][:3 if self.mac else 0] + [
            program("git"), *settings(FIRM), "-C", cwd, "fetch", "-q", *names], capture_output=True, stdin=subprocess.DEVNULL,
            env=dict(clean_env(), GIT_SSH_COMMAND=ssh_command()))
        if done.returncode == 0:
            taken = "FETCH_HEAD" if names[1:] or not self.reads(cwd, "rev-parse", "-q", "--verify", "@{upstream}") else "@{upstream}"
            self.starters("git", args, self.reads(cwd, "diff", "--name-only", "HEAD..." + taken).splitlines())

    def git_ls_remote(self, cwd, args, rest, names):
        self.remotes(cwd, args, names)

    def git_clone(self, cwd, args, rest, names):
        self.address(args, names[0] if names else "")
        self.within(cwd, names[1] if len(names) > 1 else ".")

    def git_init(self, cwd, args, rest, names):
        self.within(cwd, names[0] if names else ".")

    def git_worktree(self, cwd, args, rest, names):
        if not names or names[0] not in GIT_SECOND["worktree"]:
            raise undone("git", args, "DDL does not know this `git worktree`", known("worktree"))
        for path in names[1:2] if names[0] in ("add", "remove") else names[1:] if names[0] in ("move", "repair") else ():
            self.within(cwd, path)

    def git_remote(self, cwd, args, rest, names):
        if not names or names[0] not in GIT_SECOND["remote"]:
            raise undone("git", args, "DDL does not know this `git remote`", known("remote"))
        if names[0] in ("add", "set-url"):
            for url in names[2:3 if names[0] == "add" else None]:
                try:
                    self.address(args, url)
                except Inside:
                    raise undone("git", args, "`{}` is no address on a host you are signed in to".format(url), SIGNED_IN) from None
        elif names[0] in ("show", "update", "prune", "set-head"):
            self.remotes(cwd, args, names[1:], every=names[0] == "update")

    def git_submodule(self, cwd, args, rest, names):
        if not names or names[0] not in GIT_SECOND["submodule"]:
            raise undone("git", args, "DDL does not know this `git submodule`", known("submodule"))
        listed = self.reads(cwd, "config", "--file", ".gitmodules", "--get-regexp", r"\.url$") if names[0] != "add" else ""
        if names[0] == "add" and len(names) > 2:
            self.within(cwd, names[2])
        for url in [line.split(" ", 1)[1] for line in listed.splitlines()] + (names[1:2] if names[0] == "add" else []):
            if not url.startswith(("./", "../")):
                self.address(args, url)
        for common in self.commons:  # a submodule has settings of its own, which the project's do not show
            for folder, _, files in os.walk(common + "/modules"):
                if "config" in files and "HEAD" in files:
                    self.project_settings(cwd, "git", args, os.path.join(folder, "config"))

    def git_lfs(self, cwd, args, rest, names):
        """The large files alone: they go to and from the project's store in the Git folder. A pull also writes them into
        the work tree, which needs no sign-in, so it is typed as its two halves."""
        program("git-lfs")  # without it git would take an alias of the project's for the word
        if rest[0] != names[0]:
            raise undone("git", args, "an option stands before the word after `git lfs`",
                         "Type `git lfs {}`, its options after that.".format(names[0]))
        if names[0] == "pull":
            only, without, i = [], "", 1
            while i < len(rest) and rest[i] != "--":
                flag, joined, value = rest[i].partition("=")
                if flag in ("-I", "--include", "-X", "--exclude"):
                    i += 0 if joined else 1
                    value = value if joined else "".join(rest[i:i + 1])
                    only, without = (value.split(","), without) if flag in ("-I", "--include") else (only, value)
                i += 1
            only = [] if without else [name.strip() for name in only if name.strip()]
            halves = [said("git", [*args[:len(args) - len(rest)], *half]) for half in (["fetch", *rest[1:]], ["checkout", *only])]
            raise Refused("DDL: `git lfs pull` was not run. Type its two halves, one after the other: {} and {}{}".format(
                *halves, " <files>, naming the files you want: a checkout cannot leave files out" if without else ""))
        self.remotes(cwd, args, names[1:2], push=names[0] == "push")
        if sends_large(rest):
            self.sends("git lfs push")

    def git_config(self, cwd, args, rest, names):
        names = names[1:] if names and names[0] in ("set", "unset") else names
        if not names or not WRITES.fullmatch(names[0].lower()):
            raise undone("git", args, "`{}` is a git setting DDL does not change for an agent".format(names[0] if names else ""))

    def git_branch(self, cwd, args, rest, names):
        pass

    def project_settings(self, cwd, name, args, file=None):
        """Refused when the project's own git settings, or those in `file`, hold a key that is not known to be harmless."""
        done = subprocess.run([program("git"), "config", *(["--file", file] if file else []), "--list", "--show-scope", "-z",
                               "--includes"], cwd=cwd, env=clean_env(), capture_output=True, text=True, stdin=subprocess.DEVNULL)
        fields = done.stdout.split("\0")
        if done.returncode:
            raise undone(name, args, "git cannot read this project's settings", "`git config --list` says why.")
        for scope, setting in zip(fields[::2], fields[1::2]):
            key, _, value = setting.partition("\n")
            if (file or scope in ("local", "worktree")) and not SETTINGS.fullmatch(key.lower()) and (key.lower(), value) not in SETTINGS_WITH:
                raise undone(name, args, "this project's git settings hold `{}`, which DDL does not know: such a key can "
                                           "start a program or send elsewhere".format(key))

    def hooks(self, cwd, names):
        """Which of the git hooks `names` the project has, git-lfs's own aside (lfs_hooks)."""
        folder, own = self.hooks_folder(cwd), self.lfs_hooks(cwd).values()
        return [name for name in names if os.access(os.path.join(folder, name), os.X_OK) and name not in own]

    def hooks_folder(self, cwd):
        own = subprocess.run([program("git"), "-C", cwd, "config", "--type=path", "core.hooksPath"], env=clean_env(),
                             capture_output=True, text=True, stdin=subprocess.DEVNULL).stdout.strip()
        return os.path.join(self.git_says(cwd, "--show-toplevel") or cwd, own) if own else \
            os.path.join(self.git_says(cwd, "--git-common-dir") or cwd, "hooks")

    def lfs_hooks(self, cwd):
        """{path: name} of the project's git hooks that hold what git-lfs writes there and nothing else."""
        folder, found = self.hooks_folder(cwd), {}
        for name in ("pre-push", "post-checkout", "post-commit", "post-merge"):
            try:
                with open(os.path.join(folder, name), encoding="utf-8") as fh:
                    held = LFS_HOOK.fullmatch(fh.read(2000))
            except (OSError, ValueError):
                continue
            if held and held[1] == name:
                found[os.path.realpath(os.path.join(folder, name))] = name
        return found

    def lfs_sends(self):
        """A folder of this process's own with git-lfs's hook for a push, which sends the large files first."""
        folder = os.path.join(self.place, "hooks")
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, "pre-push")
        with open(path, "w", encoding="utf-8") as out:
            out.write('#!/bin/sh\nexec "{}" pre-push "$@"\n'.format(program("git-lfs")))
        os.chmod(path, 0o755)
        return folder

    def lfs_addresses(self, cwd, name, args, names):
        """git-lfs also exchanges with an address that a file of the project names (`.lfsconfig`): the same hosts only."""
        top = self.git_says(cwd, "--show-toplevel")
        places = [("--file", os.path.join(top, ".lfsconfig"))] if top else []
        places += [("--blob", one + ":.lfsconfig") for one in ("", "HEAD", "FETCH_HEAD", *names) if not one.startswith("-")]
        for place in places:
            listed = self.reads(cwd, "config", *place, "--includes", "--get-regexp", r"^(lfs\.(push)?url|remote\..*\.lfs(push)?url)$")
            for line in listed.splitlines():
                url = line.partition(" ")[2]
                if address_host(url) not in signed_hosts():
                    raise undone(name, args, "`.lfsconfig` sends large files to `{}`, where you are not signed in".format(url))

    def within(self, cwd, path):
        """Refused for a folder outside the project: what lands there could be run or read as the person's own."""
        full = os.path.realpath(os.path.join(cwd, os.path.expanduser(path)))
        places = self.roots + self.tops + self.temp + [self.near] + [os.path.dirname(path) for path in self.commons]
        places = [path for path in places if not (HOME + "/").startswith(path.rstrip("/") + "/")]
        if re.search(r"/(\.git|\.claude|\.codex|\.vscode)(/|$)", full[max((len(p) for p in places if full.startswith(p + "/")),
                                                                       default=0):]):
            raise Refused("DDL: programs start from {}, so nothing is put there for an agent.".format(path))
        if not any((full + "/").startswith(p + "/") for p in places):
            raise Refused("DDL: {} is outside this project, so nothing is written there. Name a folder inside the "
                          "project.".format(path))

    def no_hidden(self, cwd, args):
        """Refused for a file the sandbox hides, also behind a link: `--body-file`, `-F body=@…` would send it."""
        for word in args:
            for part in {word, word.partition("=")[2], word.rpartition("@")[2]} - {""}:
                if "\n" in part or len(part) > 1024:
                    continue
                full = os.path.realpath(os.path.join(cwd, os.path.expanduser(part)))
                if os.path.exists(full) and hidden(full):
                    raise Refused("DDL: {} holds keys, so it is not read for an agent.".format(part))


# What `gh`, `git` and `python3` are in the box: the words go to this process, the answer comes back through pipes. A
# local git operation runs in the box as git itself.
SHIM = """#!/bin/sh
name=${0##*/}
if [ "$name" = git ]; then
  verb= skip=
  for word do
    if [ -n "$skip" ]; then skip=; continue; fi
    case $word in -C|-c|--git-dir|--work-tree|--namespace|--exec-path) skip=1;; -*) ;; *) verb=$word; break;; esac
  done
  case " $DDL_GIT_OUTSIDE " in *" $verb "*) ;; *) exec "$DDL_GIT" "$@";; esac
fi
for given in $(env | awk -F= '/^(GH|GIT)_[A-Z_]*=/{print $1}'); do
  case $given in
    GH_REPO|GH_HOST|GH_PAGER|GH_PROMPT_DISABLED|GH_NO_UPDATE_NOTIFIER|GH_FORCE_TTY|GH_SPINNER_DISABLED) ;;
    GIT_EDITOR|GIT_PAGER|GIT_TERMINAL_PROMPT|GIT_OPTIONAL_LOCKS|GIT_SEQUENCE_EDITOR|GIT_MERGE_AUTOEDIT) ;;
    *) echo "DDL: \\`$name\\` was not run: $given has no effect here. Type the line without it." >&2; exit 1;;
  esac
done
ask=$DDL_DOOR/$$
mkfifo "$ask.out" "$ask.err" || exit 125
feed=
for word do case $word in -|*=-|*@-|prepare-*|run-start) feed=1;; esac; done
exec 3<&0
if [ -n "$feed" ]; then mkfifo "$ask.in"; cat <&3 >"$ask.in" & fi
printf '%s\\0' "$PWD" "$name" "$GH_REPO" "$GH_HOST" "$@" >"$ask.new" && mv "$ask.new" "$ask.ask"
cat "$ask.err" >&2 &
said=$!
cat "$ask.out"
wait "$said"
read -r code <"$ask.code"
[ "$code" = inside ] && exec "$DDL_GIT" "$@" <&3
exit "$code"
"""


def pipe(path, way):
    """An open pipe of a line's box. The line can write there, so anything else of that name is refused: a link would
    carry an answer into a file of the person's."""
    if not stat.S_ISFIFO(os.lstat(path).st_mode):
        raise OSError("no pipe")
    fd = os.open(path, way | os.O_NOFOLLOW)
    if not stat.S_ISFIFO(os.fstat(fd).st_mode):
        os.close(fd)
        raise OSError("no pipe")
    return fd


def plain_words(args, valued):
    """The places in `args` of the words that are no option and no value of an option of `valued`."""
    found, i = [], 0
    while i < len(args):
        if args[i] in valued:
            i += 1
        elif not args[i].startswith("-") or args[i] == "-":
            found.append(i)
        i += 1
    return found


def values_of(args, flags):
    """The values given to the options `flags`, as the next word or after `=`."""
    return [word for before, word in zip(args, args[1:]) if before in flags] + \
        [word.partition("=")[2] for word in args if word.partition("=")[0] in flags and "=" in word]


@functools.lru_cache(maxsize=None)
def git_programs():
    """The folder of git's own programs."""
    return subprocess.run([program("git"), "--exec-path"], env=clean_env(), capture_output=True, text=True).stdout.strip()


@functools.lru_cache(maxsize=None)
def own_settings():
    """{key: values} of the person's own git settings that name a program: a sign-in helper, ssh."""
    listed = subprocess.run([program("git"), "config", "--global", "--includes", "-z", "--get-regexp",
                             r"^(credential\..*helper|core\.sshcommand)$"], cwd="/", env=clean_env(), capture_output=True, text=True)
    found = {}
    for row in listed.stdout.split("\0"):
        key, _, value = row.partition("\n")
        found.setdefault(key, []).append(value)
    return found


def own_programs():
    """The programs those settings name, as paths."""
    names = {re.sub(r"^!\s*", "", value).split()[0] for values in own_settings().values() for value in values if value.strip("! ")}
    some = {os.path.join(place, os.path.expanduser(name)) for name in names for place in PLACES}
    return {path for path in some if os.path.isfile(path) and os.access(path, os.X_OK)}


def ssh_command():
    return (own_settings().get("core.sshcommand") or ["ssh"])[-1] + SSH


def program(name):
    for folder in PLACES:
        path = os.path.join(folder, name)
        if os.access(path, os.X_OK):
            return path
    raise Refused("DDL: `{}` is not installed on this machine.".format(name))


def clean_env():
    """The environment of what runs outside: nothing the project or the typed line set can name a program in it."""
    keep = ("HOME", "USER", "LOGNAME", "LANG", "TERM", "TMPDIR", "SSH_AUTH_SOCK", "HTTPS_PROXY", "https_proxy", "HTTP_PROXY",
            "http_proxy", "NO_PROXY", "no_proxy", "ALL_PROXY", "all_proxy", "XDG_CONFIG_HOME", "XDG_STATE_HOME")
    env = {key: value for key, value in os.environ.items() if key in keep or key.startswith("LC_")}
    return dict(env, HOME=HOME, PATH=os.pathsep.join(PLACES), GIT_TERMINAL_PROMPT="0")


def top_of(folder):
    """The top of the linked work tree whose Git folder is `folder`; None when it does not say."""
    try:
        with open(os.path.join(folder, "gitdir"), encoding="utf-8") as fh:
            return os.path.realpath(os.path.dirname(fh.read().strip()))
    except OSError:
        return None


def check_env():
    """The environment of what runs as in the host's sandbox: without a key, without the settings of GIT_GIVEN, and
    without the project's folder, which Claude Code names to its hooks alone."""
    env = {key: value for key, value in os.environ.items() if not SECRET_VARIABLE.search(key) and not GIT_GIVEN.fullmatch(key)
           and key != "CLAUDE_PROJECT_DIR"}
    return dict(env, **caches(env))


def search_program(folder):
    """Put `rg` into `folder` as Codex brings it, on a machine that has none of its own, and say so where there is none. The
    programs that then start."""
    codex = next((os.path.realpath(os.path.join(place, "codex")) for place in PLACES
                  if os.access(os.path.join(place, "codex"), os.X_OK)), "")
    brought = [os.path.join(place, "rg") for place in PLACES] + [os.path.join(os.path.dirname(os.path.dirname(codex)), "codex-path", "rg")] \
        + ["/Applications/{}.app/Contents/Resources/rg".format(name) for name in ("ChatGPT", "Codex")]
    found = next((path for path in brought if os.access(path, os.X_OK)), None)
    with open(os.path.join(folder, "rg"), "w", encoding="utf-8") as fh:
        fh.write("#!/bin/sh\nexec {} \"$@\"\n".format(shlex.quote(found)) if found else
                 "#!/bin/sh\necho 'DDL: there is no `rg` beside a call that uses your sign-in. Use `grep`, or type `rg` in a line of "
                 "its own.' >&2\nexit 127\n")
    os.chmod(os.path.join(folder, "rg"), 0o755)
    return [found] if found else []


def settings(rows):
    return [word for row in rows for word in ("-c", row)]


def sign_ins():
    """The text of the file in which `gh` lists its sign-ins."""
    try:
        with open(os.path.join(os.environ.get("XDG_CONFIG_HOME") or HOME + "/.config", "gh", "hosts.yml"),
                  encoding="utf-8") as fh:
            return fh.read()
    except OSError:
        return ""


def signed_hosts():
    """github.com and the hosts `gh` holds a sign-in for."""
    return {"github.com", *re.findall(r"(?m)^([\w.-]+):\s*$", sign_ins())}


def token_in_file():
    """Whether `gh` keeps its sign-in in that file; else it asks the Keychain through `security`."""
    return "oauth_token:" in sign_ins()


@functools.lru_cache(maxsize=None)
def ssh_host(name):
    """The host the person's own ssh settings lead `name` to (`Host work`, `HostName github.com`)."""
    if not re.match(r"\w", name):
        return None
    done = subprocess.run(["/usr/bin/ssh", "-G", name], env=clean_env(), capture_output=True, text=True,
                          stdin=subprocess.DEVNULL)
    host = (re.findall(r"(?m)^hostname (\S+)$", done.stdout) or [""])[0].lower()
    return "github.com" if host == "ssh.github.com" else host


def address_host(text):
    """The host of an https or ssh address; None for what is neither, or is written so that programs read it differently."""
    found = re.fullmatch(r"(?i)(?:https|ssh|git\+ssh)://(?:[^@/\\?#\s]*@)?([\w.-]+)(?::\d+)?(?:/[^\\\s]*)?", text) \
        if "://" in text else re.match(r"(?:[\w.-]+@)([\w.-]+):(?!:)", text)
    host = found[1].lower() if found else None
    return "github.com" if host == "ssh.github.com" else host


def said(name, args):
    line = " ".join(shlex.join([name, *args]).split())
    return line if len(line) <= 200 else line[:200] + " …"


# What an agent does with a refused line that has no form that passes: nobody is asked to type it in its place.
UNDONE = "It stays undone: write it and the reason on the Card, or in your report without one, and ask nobody to type it."


def undone(name, args, reason, step=UNDONE):
    """The refusal of a typed line: what was not run, why, and the `step` the agent takes next."""
    return Refused("DDL: `{}` was not run for an agent: {}. {}".format(said(name, args), reason, step))


SIGNED_IN = "Name an https or ssh address on a host `gh auth status` lists."


def known(verb):
    return "Known are: {}.".format(", ".join(sorted(GIT_SECOND[verb] | GIT_INSIDE.get(verb, set()) - {""})))


def without(flag):
    return "Type it without `{}`.".format(flag)


def quoted(path):
    return '"' + path.replace("\\", "\\\\").replace('"', '\\"') + '"'


def paths(kind, items):
    return " ".join("({} {})".format(kind, quoted(item)) for item in items)


def hidden(path):
    """Whether the resolved `path` is a file the sandbox hides."""
    return bool(SECRET_NAME.search(path)) or any((path + "/").startswith(os.path.join(HOME, one) + "/") for one in HIDDEN)


def hide(sign_in=False):
    """The rules that hide the person's keys. With `sign_in`, the program each key is for reads it, and no other."""
    rows = ["(deny file-read* {} (regex #\"/\\.env(\\.local)?$\"))".format(
        paths("subpath", [os.path.join(HOME, path) for path in HIDDEN]))]
    if sign_in:
        folder = git_programs()
        for key, names in SIGNS_IN.items():
            for name in names:
                for place in (*PLACES, folder):
                    path = name if name.startswith("/") else os.path.join(place, name)
                    if os.path.exists(path):
                        rows += ["(allow file-read* (require-all (subpath {}) (process-path {})))".format(
                            quoted(os.path.join(HOME, key)), quoted(one)) for one in {path, os.path.realpath(path)}]
    return "\n".join(rows)


if __name__ == "__main__":
    if sys.argv[1:] == ["serve"]:
        serve(sys.stdin.read())
    else:
        sys.exit("DDL's hook starts this file; there is nothing to type here.")
