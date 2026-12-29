#!/usr/bin/env python3
"""DDL gate: the hook's entry, the file the adapters' settings, the protocol and the commands name.

The gate's code is `ddl_gate_core.py` beside this file (symbolic links resolved) and its Run subcommands
are `ddl_run.py`; the core's docstring documents the events, the subcommands and the decisions. This file
takes the same arguments: `<event> --runtime claude|codex` for the hook events, and the subcommands status,
cards, prepare-report, prepare-git-review, show, record, words and the Run words (SUBCOMMANDS below: report, run-start,
run-item, snapshot, context, keep, clock and the rest). `--cwd DIR` before a subcommand (`ddl_gate.py --cwd DIR turn
open`) runs it as if started in DIR, so that one call alone works for another project.

It exists for start-up time: Python compiles a script's source on every start but loads an imported
module's compiled bytecode. The launcher keeps bytecode in the private cache `<state dir>/pycache` (the
state dir is $DDL_GATE_STATE_DIR, else `ddl-gate` in $TMPDIR (on Windows then $TEMP, $TMP), else /tmp/ddl-gate) while
that is a directory of this user that nobody else may enter and this user may write, in a state directory of this user that nobody
else may write; the gate creates it when it acts in a DDL project. While the cache is in use, every module the
gate imports from a source file keeps its bytecode there, and a cached file that cannot be loaded (spoiled or
cut short) is passed over: the module's source is compiled instead, so the cache's content can slow a call but
never change a decision. Otherwise the interpreter's own bytecode settings apply, except that no bytecode is
written beside a source: never a `__pycache__` beside the sources (dist/, a project's copy, the repository).
A gate whose code cannot be loaded at all fails open: a hook event is allowed, with a warning where the project chose
DDL and in silence anywhere else (chose_ddl), and a subcommand exits 2. A Python older than MINIMUM (macOS's /usr/bin/python3 is 3.9, and a host whose PATH begins
with /usr/bin runs it for a bare `python3`, as a documented `python3 …/ddl_gate.py <subcommand>` does) starts the
gate again under the newest `python3.<minor>` of MINIMUM or later it finds (newer_python); without one the gate
fails open as above, its line naming that interpreter, its version and the fix. This file stays readable by such an
interpreter, so that it can do either.
"""
import os
import stat  # loaded by os already
import sys

CACHE = "pycache"  # the same name as ddl_gate_core.CACHE
MINIMUM = (3, 11)  # the oldest Python the gate runs under
# Where a newer Python is looked for after PATH when an older one runs the gate (newer_python): Homebrew on Apple
# silicon and on Intel, and the python.org installer.
PLACES = ("/opt/homebrew/bin", "/usr/local/bin", "/Library/Frameworks/Python.framework/Versions/Current/bin")
AGAIN = "DDL_GATE_NEWER_PYTHON"  # set while the gate starts again under a newer Python, so that it never loops
TROUBLES_BYTES = 64 * 1024  # past this, a gate that cannot load notes no more lines (note_trouble)
# The words the core answers as subcommands (status, cards, the preparations, ddl_gate_core.SONATA_WORDS, and
# ddl_gate_core.RUN_WORDS). They are named here because a missing core cannot name them; tools/test_ddl_run.py pins
# them to the core's. Any other first argument, a hook event or not, fails open when the core is missing: a hook must
# never deny by accident.
SUBCOMMANDS = ("status", "cards", "prepare-report", "prepare-git-review", "show", "record", "words", "take", "report",
               "run-start", "run-item", "snapshot", "resources", "measure", "remote", "service", "runner", "table",
               "restore", "mail", "run-join", "context", "keep", "turn", "conversations", "release", "watch", "brief", "queue", "validate",
               "clock", "note", "run-leave", "remarks", "ice", "setup", "wake", "agreed", "question-time")
# The events whose output the host takes as an instruction for its model (ddl_gate_core.TEXT_EVENTS, to which
# tools/test_ddl_gate.py pins them): a gate that cannot run prints nothing there.
TEXT_EVENTS = ("pre-compact",)
# What makes a project one of DDL's, and a folder one of Aria's, and where such a line stands: the gate's own
# (ddl_gate_core.MARKERS, RUNS_AS and INSTRUCTION_FILES; tools/test_ddl_run.py pins these to them), read here only when
# the gate itself cannot run (chose_ddl).
MARKERS = ("→ DDL-PROTOCOL", "-> DDL-PROTOCOL")
ARIA = ("→ DDL-ARIA", "-> DDL-ARIA")
INSTRUCTION_FILES = ("CLAUDE.md", ".claude/CLAUDE.md", "AGENTS.md")


WINDOWS = os.name == "nt"


def cache_path():
    """`<state dir>/pycache`, with the state directory found as ddl_gate_core.state_base finds it."""
    folder = os.environ.get("TMPDIR") or WINDOWS and (os.environ.get("TEMP") or os.environ.get("TMP")) or "/tmp"
    base = os.environ.get("DDL_GATE_STATE_DIR") or os.path.join(folder, "ddl-gate")
    return os.path.join(os.path.abspath(base), CACHE)


def usable_cache():
    """The bytecode cache's path while the launcher may use it, else None; nothing is created here."""
    path = cache_path()
    base = os.path.dirname(path)
    try:
        cache, parent = os.lstat(path), os.lstat(base)  # neither may be a symbolic link
    except OSError:
        return None
    uid = os.getuid() if hasattr(os, "getuid") else None
    if uid is None or not (stat.S_ISDIR(cache.st_mode) and stat.S_ISDIR(parent.st_mode)) \
            or (cache.st_uid, parent.st_uid) != (uid, uid) or cache.st_mode & 0o077 or parent.st_mode & 0o022 \
            or not os.access(path, os.W_OK | os.X_OK):
        return None
    return path


def pass_over_bad_bytecode():
    """Make every later import of a module from a source file compile that source when its cached bytecode
    cannot be loaded; False when this interpreter's import system does not allow it (then no cache is used).

    A finder placed just before the standard path finder hands out the standard source loader with one change:
    bytecode that does not unmarshal into code (a valid header, a spoiled body) means the source is compiled,
    where the standard loader would raise and fail the import. Built-in and frozen modules are found first,
    as before; nothing else about an import changes."""
    external = sys.modules.get("_frozen_importlib_external")
    try:
        standard = external.PathFinder
        position = sys.meta_path.index(standard)
        base = external.SourceFileLoader
    except (AttributeError, ValueError):
        return False

    class SourceAfterBadBytecode(base):
        def get_code(self, fullname):
            try:
                return super().get_code(fullname)
            except (EOFError, ValueError, TypeError, ImportError):  # what unmarshalling a spoiled file raises
                path = self.get_filename(fullname)
                return self.source_to_code(self.get_data(path), path)

    class Finder:
        @staticmethod
        def find_spec(name, path=None, target=None):
            spec = standard.find_spec(name, path, target)
            if spec is not None and type(spec.loader) is base:
                spec.loader = SourceAfterBadBytecode(spec.loader.name, spec.loader.path)
            return spec

    sys.meta_path.insert(position, Finder)
    return True


def load_core():
    """ddl_gate_core from beside this file, with every module's bytecode in the cache when it may be used, else
    with the interpreter's own bytecode settings, except that no bytecode is written beside a source (a prefix
    of its own, such as the one macOS /usr/bin/python3 keeps under ~/Library/Caches, stays in use)."""
    here = os.path.dirname(os.path.realpath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    prefix, quiet = sys.pycache_prefix, sys.dont_write_bytecode
    cache = usable_cache()
    if cache is not None and pass_over_bad_bytecode():
        # Bytecode goes only under the private prefix, for the whole run, so it may be written even where the
        # interpreter writes none by default (macOS /usr/bin/python3 with -I).
        sys.pycache_prefix, sys.dont_write_bytecode = cache, False
        try:
            import ddl_gate_core
            return ddl_gate_core
        except Exception:
            pass  # a core that cannot be loaded this way: compile it with the interpreter's own settings
    sys.pycache_prefix, sys.dont_write_bytecode = prefix, quiet or prefix is None
    import ddl_gate_core
    return ddl_gate_core


def chose_ddl(directory):
    """True when `directory` lies in a DDL project, as ddl_gate_core.project_decision decides it: from it up to the
    directory that holds `.git`, below the home directory, the first whose instruction file has the marker as a line
    of its own; an Aria folder's line, met first, ends the search. False for what is no directory."""
    if not isinstance(directory, str) or not directory:
        return False
    home, here = (os.path.normpath(os.path.abspath(os.path.expanduser(path))) for path in ("~", directory))
    while here != home:
        lines = set()
        for name in INSTRUCTION_FILES:
            try:
                with open(os.path.join(here, name), encoding="utf-8", errors="replace") as fh:
                    lines.update(line.strip() for line in fh)
            except OSError:
                pass
        if lines.intersection(MARKERS):
            return True
        above = os.path.dirname(here)
        if lines.intersection(ARIA) or os.path.exists(os.path.join(here, ".git")) or above == here:
            return False
        here = above
    return False


def hook_directory():
    """The working directory the hook's event on stdin names, else the process's own, as the gate reads it; None when
    neither can be read, and where a person, not a host, waits at the terminal."""
    import json
    try:
        given = "" if sys.stdin is None or sys.stdin.isatty() else sys.stdin.read()
        event = json.loads(given) if given.strip() else {}
        return event.get("cwd") or os.getcwd()
    except Exception:
        return None


def fail_open(argv, said, warning, noted=None):
    """A subcommand prints `said` and exits 2; any other first argument, a hook event or not, is allowed: a hook must
    never deny by accident. Where DDL was chosen (chose_ddl) the host shows `warning`; anywhere else, and where that
    cannot be told, nothing is said, nor at an event whose output is an instruction (TEXT_EVENTS). `noted`, a trouble's
    shape, is written down (note_trouble) where DDL was chosen. A leading `--cwd DIR` (or `--cwd=DIR`) is passed over,
    so the word after it decides, as for the same call without it."""
    if argv[:1] == ["--cwd"] or argv[:1] and argv[0].startswith("--cwd="):
        argv = argv[2:] if argv[0] == "--cwd" else argv[1:]
    typed = bool(argv[:1]) and argv[0] in SUBCOMMANDS
    try:
        if not typed and not chose_ddl(hook_directory()):
            return 0
    except Exception:
        return 0
    if noted:
        note_trouble(noted)
    if typed:
        print(said, file=sys.stderr)
        return 2
    if set(argv) & set(TEXT_EVENTS):
        return 0
    import json
    print(json.dumps({"systemMessage": warning}))
    return 0


def note_trouble(shape):
    """One line in the user's Field note record, `<grant store>/note/troubles.jsonl` (the store found as
    ddl_gate_core.grant_store finds it), when the gate's code could not be loaded and so no ledger can be written: the
    trouble `hook-error`, the step that failed as its rule and the exception's class as its shape, never its message.
    The file stays small (TROUBLES_BYTES); nothing here raises."""
    try:
        import json
        import time
        base = os.environ.get("DDL_GATE_GRANT_DIR") or os.path.join(
            os.environ.get("XDG_STATE_HOME") or os.path.join(os.path.expanduser("~"), ".local", "state"), "ddl-gate")
        directory = os.path.join(os.path.abspath(base), "note")
        os.makedirs(directory, mode=0o700, exist_ok=True)
        path = os.path.join(directory, "troubles.jsonl")
        if os.path.exists(path) and os.path.getsize(path) > TROUBLES_BYTES:
            return
        line = {"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "what": "hook-error", "rule": "load_core",
                "shape": shape, "count": 1}
        fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT | getattr(os, "O_NOFOLLOW", 0), 0o600)
        try:
            os.write(fd, (json.dumps(line) + "\n").encode("ascii"))
        finally:
            os.close(fd)
    except Exception:
        pass


def too_old():
    """The line for an interpreter older than MINIMUM: the one that ran, its version, and the fix."""
    least = "{}.{}".format(*MINIMUM)
    return ("DDL gate: Python {}.{}.{} at {} is older than {}, the least the gate runs under; install DDL again with "
            "`bash bin/install.sh` under Python {} or later").format(
                *sys.version_info[:3], sys.executable or "an unknown path", least, least)


def newer_python():
    """A `python3.<minor>` of MINIMUM or later to run the gate in place of an older Python, the newest first, looked
    for on PATH and then in PLACES; None without one. Its name says its version, so it is not started to be asked."""
    places = [place for place in os.environ.get("PATH", "").split(os.pathsep) if place] + list(PLACES)
    for minor in range(MINIMUM[1] + 20, MINIMUM[1] - 1, -1):
        for place in places:
            path = os.path.join(place, "python3.{}".format(minor))
            if os.path.isfile(path) and os.access(path, os.X_OK):
                return path
    return None


def main(argv):
    if sys.version_info < MINIMUM:  # a tuple compare: a call outside a DDL project stays as fast as before
        newer = None if os.environ.get(AGAIN) else newer_python()
        if newer:  # start again under it, with the same arguments and the input nothing has read yet
            os.environ[AGAIN] = sys.executable or "an older Python"
            flags = ["-I"] if sys.flags.isolated else []
            try:
                os.execv(newer, [newer] + flags + [os.path.abspath(__file__)] + list(argv))
            except OSError:
                pass  # the line below names the Python that ran
        line = too_old()
        return fail_open(argv, line + ".", line + "; the call was allowed (fail-open).")
    os.environ.pop(AGAIN, None)  # what the gate starts sees the caller's environment
    if WINDOWS:  # a pipe there takes the machine's own character set, and the hosts write and read UTF-8
        for stream in (sys.stdin, sys.stdout, sys.stderr):
            if hasattr(stream, "reconfigure"):
                stream.reconfigure(encoding="utf-8")
    try:
        core = load_core()
    except Exception as exc:  # fail-open: a gate whose code is missing or broken must never deny by accident
        problem = "{}: {}".format(type(exc).__name__, exc)
        return fail_open(argv, "DDL gate: the gate's code could not be loaded ({}); install DDL again.".format(problem),
                         "DDL gate: internal error ({}); the call was allowed (fail-open). Install DDL again.".format(
                             problem), type(exc).__name__)
    core.ENTRY = __file__
    core.OWN = True  # this process was started for this one call: a hook out of time may end it
    return core.main(argv)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
