"""Answers a reading of Git that is asked a second time, while nothing Git could read has changed, with what Git said the first
time: the tests ask the gate about many calls on one repository, and each question starts Git anew.

`keep()` stands before subprocess.run in this process from then on; the answers lie in a directory of the suite's, which the
copies that answer for the hook (gate_forks.py) use too. Only what cannot be told from a start of Git is answered so. The call
only reads (READS, READS_WITH, READS_SETTINGS) and names no moment that passes (PASSING); it is run by a Git of this machine,
or by a script that does nothing but start one (`installed`), not by a stand-in a test put on PATH; no variable moves Git's
index or objects; its words, input, directory and environment are the same; and so is all it can depend on (`depends`):
- "ids": the settings alone, for what is asked of commits, trees and files by their whole IDs, which name their content for
  good. An ID that Git shortens in such an answer would be longer only if two objects of one test began with the same seven
  digits.
- "settings": the settings and HEAD, for where a repository lies and what is set in it.
- "git": every file of the Git directory, of the one a linked work tree shares, and whether the linked work trees are there.
- "files": those and every file of the work tree.
The settings and HEAD are compared by their content and written without the test's own directory, so that two tests with the
same repository share them; every other file by its name, place, kind, size and times, the time of its last change of any sort
included, which no program can set back. What the gate itself writes, its state and the ledger's lines, no reading of Git
depends on: the ledger's directory ignores itself, and only its files' names count here. Where a setting includes a file or an
alternate names a place, Git is asked. An answer is kept only when all of this was the same after Git gave it.

A test's stand-in for gh is answered alike, when it was made as one that reads nothing but its words and the files beside it
and notes the words in one of them or nowhere (made_once.program with `log`): by its text, its words and the content of those
files; and its note is written as it writes it.

DDL_TESTS_FRESH=1 leaves this out, and gate_forks.py with it: every call starts its program. DDL_TESTS_FRESH=compare starts
the program each time as well and fails the call where a kept answer differs. On Windows it is left out unless the variable
says otherwise: there Git writes a path in another way than Python, and no time of a file tells of its last change of any sort."""
import atexit
import glob
import hashlib
import json
import os
import pickle
import re
import shutil
import stat
import subprocess
import tempfile
import threading

# What the host of the conversation that runs a suite tells Git in its shell (Claude's sandbox: its proxy, the folders it
# trusts) is no setting of a test's: the gate would refuse a test's push for it.
for given in [name for name in os.environ if re.fullmatch(r"GIT_CONFIG_(COUNT|PARAMETERS|SYSTEM|KEY_\d+|VALUE_\d+)", name)]:
    del os.environ[given]

FRESH = os.environ.get("DDL_TESTS_FRESH", "1" if os.name == "nt" else "")
READS = {"rev-parse", "cat-file", "diff", "ls-files", "ls-tree", "show", "log", "rev-list", "merge-base", "for-each-ref",
         "check-ref-format", "status", "describe"}
# A word that only reads with one of these after it (None: nothing after it).
READS_WITH = {"remote": (None, "get-url"), "ls-remote": ("--get-url",), "symbolic-ref": ("--quiet", "--short"),
              "worktree": ("list",), "branch": ("--show-current", "--list")}
READS_SETTINGS = {"--get", "--get-all", "--get-regexp", "--list"}  # `git config` with one of these, of no named file
FLAGS = ("--no-pager", "--no-replace-objects", "--no-optional-locks", "--git-dir=", "--work-tree=")  # before the word
PASSING = ("--since", "--until", "--after", "--before", "%cr", "%ar", ":relative", "=relative", "=human", "@{")
# What never looks at the work tree's files: neither for their content nor to tell a name from a revision's.
WITHOUT_FILES = {"cat-file", "ls-tree", "merge-base", "for-each-ref", "worktree", "branch", "symbolic-ref", "check-ref-format"}
# What says only where a repository lies and what is set in it: these words, `rev-parse` with nothing but these flags, and
# `symbolic-ref --quiet HEAD` (a short name depends on what other names there are).
SETTINGS = {"config", "remote", "ls-remote"}
PLACES = {"--is-inside-work-tree", "--is-inside-git-dir", "--show-toplevel", "--absolute-git-dir", "--git-common-dir", "--git-dir",
          "--git-path"}
# The words that say of whole IDs what never changes, each with the flags it says it with.
IDS = {"merge-base": {"--is-ancestor", "--independent"}, "cat-file": {"-e", "-t", "commit", "tree", "blob"},
       "rev-parse": {"--verify", "--quiet"}, "ls-tree": {"-r", "-z", "--full-tree", "--name-only"},
       "rev-list": {"--count", "--parents", "--first-parent", "--reverse", "--no-merges", "--date-order"},
       "diff": {"--no-ext-diff", "--no-textconv", "--no-color", "--no-renames", "--no-relative", "--name-only", "--name-status",
                "--raw", "-z", "--binary", "--no-abbrev", "--stat=200"}}
ID = re.compile(r"([0-9a-f]{40})(?:\^\{(?:commit|tree)\}|\.\.([0-9a-f]{40}))?")
MOVES = {"GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY", "GIT_NAMESPACE",
         "GIT_ALTERNATE_OBJECT_DIRECTORIES"}
# Settings that name another file, or keep HEAD and the branches in another form than files.
ELSEWHERE = (b"include", b"excludesfile", b"attributesfile", b"refstorage")
WORK_TREE = re.compile(rb"^\s*worktree\s*=\s*(.*?)\s*$", re.M | re.I)  # core.worktree in a Git directory's settings
ALONE = re.compile(rb"#!/bin/sh\nexec (/[\w./+@-]+/git) \"\$@\"\n")
SAID_AS = ("text", "encoding", "errors", "check")  # options that change what the caller gets
OPTIONS = {"timeout", "input", "capture_output", "env", "cwd", "stdin", *SAID_AS}
UNREAD = ("DDL_", "CLAUDE", "CODEX_", "FAKE_")  # the beginnings of variables Git does not know
LINKED, TEMPORARY = tempfile.gettempdir(), os.path.realpath(tempfile.gettempdir())
OWN = ("<the test's own directory>", "<its other name>")  # written for the two names of a test's directory (Reading.own)
GIT = shutil.which("git")
start = subprocess.run  # what this module stands before
folder = None  # where the answers lie, once `keep` was called


def keep(at=None):
    """Answer from here on what the directory `at` holds (a new one, gone with this process, when none is named), and keep
    there what the programs say."""
    global folder
    if FRESH != "1":
        folder = at or tempfile.mkdtemp(prefix="ddl-git-answers-")
        if not at:
            atexit.register(shutil.rmtree, folder, True)
        subprocess.run = answered


def answered(args, *more, **given):
    """subprocess.run(args, …), without starting the program where an answer to the very same question is kept."""
    if more or not isinstance(args, list) or not args or not all(isinstance(word, str) for word in args) \
            or set(given) - OPTIONS or not given.get("capture_output"):
        return start(args, *more, **given)
    if args[0] != "git":
        return stand_in(args, given)
    asked = Reading(args, given) if reading(args) else None
    seen = asked and asked.name()
    if not seen:
        return start(args, **given)
    said = kept(seen)
    if said is not None:
        said = [asked.own(value, back=True) for value in said]
        if FRESH != "compare":
            return subprocess.CompletedProcess(args, *said)
    done = start(args, **given)
    found = [done.returncode, done.stdout, done.stderr]
    if asked.name() == seen:
        if said is None and asked.stays(*found):
            keep_answer(seen, [asked.own(value) for value in found])
        elif said is not None and said != found:
            raise SystemExit("a kept answer of Git differs from Git's own: {} {!r} {!r}".format(args, said, found))
    return done


def kept(name):
    """What is kept under `name`, or None."""
    try:
        with open(os.path.join(folder, name), "rb") as fh:
            return pickle.load(fh)
    except FileNotFoundError:
        return None


def keep_answer(name, said):
    """Keep `said` under `name`, whole or not at all."""
    path = os.path.join(folder, name)
    scratch = "{}.{}.{}".format(path, os.getpid(), threading.get_ident())
    with open(scratch, "wb") as fh:
        pickle.dump(said, fh)
    os.replace(scratch, path)


# --- a test's stand-in for a program ------------------------------------------------------------------

def stand_in(args, given):
    """What the program `args[0]` answers; it is started unless it was made as one that only reads its folder (`plain`) and
    has answered the same words beside the same files."""
    path = shutil.which(args[0], path=(os.environ if given.get("env") is None else given["env"]).get("PATH"))
    log = kept(plain(path)) if path else None
    if log is None:
        return start(args, **given)
    note, line = os.path.join(os.path.dirname(path), log or os.curdir), " ".join(args[1:]).encode() + b"\n"
    words = json.dumps([args, [repr(given.get(name)) for name in ("input", *SAID_AS)]])
    seen, before = beside(path, log, words), len(content(note)) if log else 0
    said = kept(seen)
    if said and FRESH != "compare":
        if log:
            with open(note, "ab") as fh:
                fh.write(line)
        return subprocess.CompletedProcess(args, *said)
    done = start(args, **given)
    found = [done.returncode, done.stdout, done.stderr]
    if beside(path, log, words) == seen and (not log or line in content(note)[before:]):  # it changed nothing else
        if said and said != found:
            raise SystemExit("a kept answer of a stand-in differs from its own: {} {!r} {!r}".format(args, said, found))
        keep_answer(seen, found)
    return done


def plain(path):
    """The name under which it is kept that the program at `path` only reads its folder: its one file's place on the disk."""
    seen = os.stat(path)
    return "program-{}-{}".format(seen.st_dev, seen.st_ino)


def beside(path, log, words):
    """The name under which the answer of the stand-in `path` to `words` is kept: a hash of them and of every file beside it,
    itself included, but its `log`."""
    found = hashlib.sha256(words.encode("utf-8", "surrogateescape"))
    with os.scandir(os.path.dirname(path)) as listed:
        for entry in sorted(listed, key=lambda entry: entry.name):
            if entry.name != log:
                found.update(repr((entry.name, None if entry.is_dir() else content(entry.path))).encode())
    return found.hexdigest()


# --- a reading of Git ---------------------------------------------------------------------------------

def words_of(args):
    """The words of a call of Git from its subcommand on; none after a flag that is not of FLAGS, `-C` or `-c`."""
    rest = args[1:]
    while rest and rest[0].startswith("-"):
        if rest[0] not in ("-C", "-c") and not rest[0].startswith(FLAGS):
            return []
        rest = rest[2:] if rest[0] in ("-C", "-c") else rest[1:]
    return rest


def reading(args):
    """True when `args` is a call of Git that only reads, and that says the same whenever it is asked."""
    if any(mark in word for word in args for mark in PASSING):
        return False
    rest = words_of(args)
    word, after = rest[0] if rest else None, rest[1] if len(rest) > 1 else None
    if word == "symbolic-ref" and len(rest) != 3:  # with a second name it would write
        return False
    if any(option.startswith("--output") for option in rest):  # a diff written to a file
        return False
    if word == "config":
        return not READS_SETTINGS.isdisjoint(rest) and not any(option.startswith(("-f", "--file", "--blob")) for option in rest)
    return word in READS or after in READS_WITH.get(word, ())


def depends(rest):
    """What the answer to the words `rest` of a reading can depend on: "settings", "git" or "files" (see above)."""
    word, flags = rest[0], [after for before, after in zip(rest, rest[1:]) if before != "--git-path"]
    if word in SETTINGS or rest == ["symbolic-ref", "--quiet", "HEAD"] or word == "check-ref-format" and "--branch" not in rest \
            or word == "rev-parse" and set(flags) <= PLACES:
        return "settings"
    return "git" if word in WITHOUT_FILES or word == "rev-parse" and "--verify" in rest else "files"


def ids(rest):
    """The whole IDs the words `rest` name when they ask of nothing else and with the flags of IDS alone; else none."""
    asked = [word for word in rest[1:] if word not in IDS.get(rest[0], ())]
    found = [ID.fullmatch(word) for word in asked]
    return [one for match in found for one in match.groups() if one] if rest[0] in IDS and all(found) else []


class Reading:
    """One reading of Git: its words `rest` from the subcommand on, its environment, the directory `where` it is asked in, the
    Git directory `git` and the other places it names itself."""

    def __init__(self, args, given):
        self.env, self.rest = os.environ if given.get("env") is None else given["env"], words_of(args)
        self.on, self.git, self.named = depends(self.rest), None, []
        where = here = os.path.realpath(given.get("cwd") or os.curdir)
        for flag, value in zip(args[1:-len(self.rest)], args[2:]):  # each `-C` counts from the one before it
            where = os.path.realpath(os.path.join(where, value)) if flag == "-C" else where
        self.where = where
        for word in args[1:]:
            if word.startswith("--git-dir="):
                self.git = os.path.realpath(os.path.join(where, word[len("--git-dir="):]))
            elif word.startswith(("/", "--work-tree=")):
                self.named.append(os.path.realpath(os.path.join(where, word.removeprefix("--work-tree="))))
        self.options = [repr(given.get(name)) for name in ("input", *SAID_AS)]
        self.words = [args, here]
        self.flags = [value for flag, value in zip(args[1:-len(self.rest)], args[2:]) if flag == "-c"]
        self.told = given.get("stdin") in (None, subprocess.DEVNULL) and not self.moved() \
            and installed(shutil.which("git", path=self.env.get("PATH"))) and where.startswith(TEMPORARY + os.sep) \
            and os.path.isdir(where)

    def moved(self):
        """The variables that move Git's files; the one that names another index counts only for what may read one."""
        found = {name for name in MOVES if name in self.env}
        reads_index = self.on == "files" and (self.rest[0] == "diff" or not ids(self.rest)) or "--git-path" in self.rest \
            or any(word.startswith(":") for word in self.rest)
        return found if reads_index else found - {"GIT_INDEX_FILE"}

    def own(self, value, back=False):
        """`value` (text, bytes or a number) with the test's own directory written as OWN, or with `back` the other way."""
        name = self.where[len(TEMPORARY):].split(os.sep)[1]
        for real, written in zip((os.path.join(TEMPORARY, name), os.path.join(LINKED, name)), OWN):
            pair = (written, real) if back else (real, written)
            if isinstance(value, bytes):
                value = value.replace(*(os.fsencode(text) for text in pair))
            elif isinstance(value, str):
                value = value.replace(*pair)
        return value

    def stays(self, code, out, err):
        """True for an answer that will be the same: for whole IDs, one that found what was asked."""
        return self.on != "ids" or code == 0 or self.rest[0] == "merge-base" and code == 1 and not err

    def name(self):
        """The name the answer is kept under: a hash of the question and of everything it depends on; None when that cannot
        be told, so that Git is asked."""
        try:
            return self.look() if self.told else None
        except OSError:  # something went while it was looked at
            return None

    def look(self):
        places, way = ({self.git, shared(self.git)}, []) if self.git else repository(self.where)
        places, trees = places - {None}, {*self.named}
        settings = [content(path) for path in outside(self.env)]
        for one in sorted(places):
            for name in ("config", "config.worktree", "info/attributes"):
                settings.append(content(os.path.join(one, name)))
            trees.update(os.path.realpath(os.path.join(one, os.fsdecode(path.strip(b'"'))))
                         for text in settings[-3:] for path in WORK_TREE.findall(text))
        if any(word in text.lower() for text in settings for word in ELSEWHERE):
            return None
        trees |= {at for at, held, _ in way if held}
        self.on = depends(self.rest)
        if ids(self.rest) and way and way[-1][2] and self.lasting(places, trees):
            self.on = "ids"
            env = {name: value for name, value in self.env.items() if name.startswith(("GIT_", "LC_", "LANG", "TZ"))
                   and name not in ("GIT_INDEX_FILE", "GIT_CEILING_DIRECTORIES", "GIT_CONFIG_GLOBAL")}
            return self.hashed([self.rest, os.path.relpath(self.where, way[-1][0]), self.flags, self.options, sorted(env.items())],
                               settings)
        found = [self.words, self.options, sorted((name, value) for name, value in self.env.items()
                                                  if not name.startswith(UNREAD) and name != "GIT_INDEX_FILE")]
        if self.on == "settings":
            for one in sorted(places):
                settings += [one, *(content(os.path.join(one, name)) for name in ("HEAD", "commondir"))]
                for path in sorted(glob.glob(os.path.join(glob.escape(one), "remotes", "*"))
                                   + glob.glob(os.path.join(glob.escape(one), "branches", "*"))):
                    settings += [path, content(path)]
            return self.hashed(found, settings + [repr([(at, held and (held is True or content(os.path.join(at, ".git"))), is_whole)
                                                        for at, held, is_whole in way])])
        if any(os.path.exists(os.path.join(one, "objects", "info", "alternates")) for one in places):
            return None
        found += [way, [stamp(path) for path in outside(self.env)], [  # is each linked work tree there?
            stamp(os.fsdecode(content(linked).strip())) for one in sorted(places)
            for linked in sorted(glob.glob(os.path.join(glob.escape(one), "worktrees", "*", "gitdir")))]]
        places |= trees if self.on == "files" else set()
        if not all(place.startswith(TEMPORARY + os.sep) for place in places):
            return None
        ours = {os.path.realpath(self.env[name]) for name in ("DDL_GATE_STATE_DIR", "DDL_GATE_GRANT_DIR") if self.env.get(name)}
        for place in sorted(places):
            if any(place.startswith(own + os.sep) for own in ours) or not any(  # else looked at with a place it lies in
                    place.startswith(other + os.sep) and ".ddl" not in place[len(other):].split(os.sep) for other in places):
                found.append(list(entries(place, ours, False)))
        return self.hashed(found, [], as_is=True)

    def lasting(self, places, trees):
        """True when every whole ID asked of lies in this repository as a file of its own, and no attribute of a path says how
        it is shown."""
        kept_in = [os.path.join(one, "objects") for one in places]
        return all(any(os.path.isfile(os.path.join(objects, one[:2], one[2:])) for objects in kept_in) for one in ids(self.rest)) \
            and not any(os.path.exists(os.path.join(one, name)) for one in places for name in ("shallow", "info/grafts")) \
            and (self.rest[0] != "diff" or not any(b".gitattributes" in content(os.path.join(one, "index")) for one in places)
                 and not any(".gitattributes" in names for tree in trees for _, _, names in os.walk(tree)))

    def hashed(self, found, settings, as_is=False):
        """The name for the question `found` and the settings it depends on; both without the test's own directory, unless
        `as_is`."""
        said = json.dumps(found)
        told = hashlib.sha256((said if as_is else self.own(said)).encode("utf-8", "surrogateescape"))
        for text in settings:
            text = text if isinstance(text, bytes) else os.fsencode(text)
            told.update(b"%d:" % len(text) + self.own(text))
        return "{}-{}".format(self.on, told.hexdigest())


def installed(git):
    """True when the program `git` is a Git of this machine, or a script whose one line starts such a one with its words."""
    if not git or not os.path.realpath(git).startswith(TEMPORARY + os.sep):
        return bool(git)
    script = ALONE.fullmatch(content(git)) if os.path.getsize(git) < 500 else None
    return bool(script) and installed(os.fsdecode(script[1]))


def repository(where):
    """(the Git directory Git finds from `where` and the one it shares, [(each directory it looked in on the way, what `.git`
    is there, whether that is a whole Git directory)]). One that is no Git directory yet counts too, and the way goes on past
    it as Git's does."""
    places, way, at = set(), [], where
    while at.startswith(TEMPORARY + os.sep):
        git = os.path.join(at, ".git")
        if whole(at):  # a bare repository, or a place inside a Git directory
            return places | {at, shared(at)}, way + [(at, None, True)]
        held = stamp(git) if os.path.isfile(git) else os.path.isdir(git) or None
        if os.path.isfile(git):
            git = os.path.realpath(os.path.join(at, os.fsdecode(content(git).partition(b"gitdir:")[2].strip())))
        way.append((at, held, whole(git)))
        if held:
            places |= {git, shared(git)}
        if way[-1][2]:
            break
        at = os.path.dirname(at)
    return places, way


def whole(git):
    """True for a directory Git takes for a Git directory."""
    main = shared(git) or git
    return os.path.lexists(os.path.join(git, "HEAD")) and all(os.path.isdir(os.path.join(main, name)) for name in ("objects", "refs"))


def shared(git):
    """The Git directory a linked work tree's `git` shares with the main one; None for any other."""
    other = content(os.path.join(git, "commondir")).strip()
    return os.path.realpath(os.path.join(git, os.fsdecode(other))) if other else None


def outside(env):
    """The files with a person's and the machine's settings, wherever `env` puts them."""
    home = env.get("HOME") or os.path.expanduser("~")
    config = env.get("XDG_CONFIG_HOME") or os.path.join(home, ".config")
    return [env.get("GIT_CONFIG_GLOBAL") or os.path.join(home, ".gitconfig"), os.path.join(config, "git", "config"),
            os.path.join(config, "git", "ignore"), os.path.join(config, "git", "attributes"),
            env.get("GIT_CONFIG_SYSTEM") or os.path.join(os.path.dirname(os.path.dirname(GIT)), "etc", "gitconfig")]


def content(path):
    """The bytes of a small file; none for one that is not there."""
    try:
        with open(path, "rb") as fh:
            return fh.read()
    except (FileNotFoundError, NotADirectoryError):
        return b""


def stamp(path):
    """What tells one state of a file from another; None for a file that is not there. A device (/dev/null, which tests name
    as the person's settings) has no states: its times change whenever any program on the machine writes to it."""
    try:
        seen = os.lstat(path)
    except (FileNotFoundError, NotADirectoryError):
        return None
    if stat.S_ISCHR(seen.st_mode):
        return seen.st_mode, seen.st_rdev
    return seen.st_mode, seen.st_size, seen.st_ino, seen.st_mtime_ns, seen.st_ctime_ns


def entries(place, ours, ledger):
    """Each file below `place` with its stamp and each directory with its name, but the gate's own places `ours`; of the
    files right in a ledger's directory, and below it but its work trees, only the names."""
    if not os.path.isdir(place) or os.path.islink(place):
        yield place, stamp(place)
        return
    with os.scandir(place) as listed:
        listed = sorted(listed, key=lambda entry: entry.name)
    for entry in listed:
        if entry.path in ours:
            continue
        if entry.is_dir(follow_symlinks=False):
            yield entry.path
            yield from entries(entry.path, ours, (ledger or entry.name == ".ddl") and entry.name != "trees")
        else:
            yield entry.path, None if ledger and entry.name != ".gitignore" else stamp(entry.path)
