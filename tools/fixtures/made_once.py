"""What the tests make once a suite and give to each test: a Git repository takes several programs to make, and a program file
written anew is checked by the system at its first start."""
import atexit
import functools
import hashlib
import os
import pathlib
import shutil
import struct
import sys
import tempfile

import git_answers

_programs = []  # the directory of the programs, once there is one
_places = {}  # name -> the directory several tests are given in turn
_not_run = []  # the IDs of the tests this shell could not run (needs_priority)
_made = {}  # key -> (the directory that keeps what was made, what `taken` says of it, what `make` returned)
PASSING = "maintenance.lock"  # what `git commit` leaves for a moment after it ended, while it looks whether to tidy up
OWN_FOLDER = '"${0%/*}"'  # in a shell program: the directory it lies in, as it was started from PATH
# In a shell program: `prints <file>` for `cat <file>`, without starting a program; the last line gets its end.
PRINTS = 'prints() { while IFS= read -r line || [ -n "$line" ]; do printf "%s\\n" "$line"; done < "$1"; }\n'


def _say_not_run():
    if _not_run:
        print("Warning: not run, since this shell may not change a priority (from a Card's work tree, the installed gate runs "
              "them: `python3 \"$HOME/.claude/hooks/ddl_gate.py\" keep -- python3 <the test file> <Class.test>`): "
              + ", ".join(_not_run), file=sys.stderr, flush=True)


def needs_priority(test):
    """For a test that changes the priority of a process: the sandbox an agent's commands run in lets nobody, so there the
    test is skipped, and the output ends with its name. From a Card's work tree the installed gate's `keep` and
    `validate` run it."""
    @functools.wraps(test)
    def run(self):
        try:
            os.nice(0)
        except OSError:
            if not _not_run:
                atexit.register(_say_not_run)
            _not_run.append(self.id())
            self.skipTest("this shell may not change a priority")
        return test(self)
    return run


def folder():
    """A new directory that is gone with this process."""
    made = tempfile.mkdtemp(prefix="ddl-made-once-")
    atexit.register(shutil.rmtree, made, True)
    return made


def program(path, text, log=None):
    """A program at `path` that holds `text`, in the place of what was there. Programs with the same text are one file with
    several names (hard links), which the system checks at its first start alone; it is not writable, so a test that wants
    another text gives it here. A shell program that needs its own directory says OWN_FOLDER, so that its text is the same in
    every test. `log` says that it reads nothing but its words and the files beside it, changes nothing, and adds its words as
    one line to the file `log` there (to none when it is ""): git_answers.py then starts it once for each question."""
    if not _programs:
        _programs.append(folder())
    kept = os.path.join(_programs[0], hashlib.sha256(text.encode("utf-8")).hexdigest())
    if not os.path.exists(kept):
        with open(kept, "w", encoding="utf-8") as fh:
            fh.write(text)
        os.chmod(kept, 0o555)
        if log is not None and git_answers.folder:
            git_answers.keep_answer(git_answers.plain(kept), log)
    if os.path.lexists(path):
        os.unlink(path)
    os.link(kept, path)


def copied(key, make, to):
    """Fill the directory `to` with what `make(directory)` wrote into an empty directory when `key` was first asked for in
    this process, and return what it returned. A test gets files of its own, with the content, mode and time they were made
    with; a text file that names the directory they were made in (a remote in `.git/config`, a linked work tree's `.git`)
    names `to` instead, and a Git index that knew a file as unchanged knows its copy so."""
    if key not in _made:
        made = folder()
        given = make(pathlib.Path(made))
        _made[key] = made, taken(made, made), given
    made, found, given = _made[key]
    laid(made, found, to)
    return given


def again(key, make, top, names):
    """Have `make()` write the directories `names` below `top`, beside what is there; when `key` was asked for before in this
    process, give them as they were written then, as `copied` does. `key` says all they are made from."""
    if key not in _made:
        make()
        made = folder()
        for name in names:
            shutil.copytree(os.path.join(top, name), os.path.join(made, name), symlinks=True, ignore=passing)
        _made[key] = made, taken(made, str(top)), None
    else:
        laid(*_made[key][:2], top)


def place(name):
    """The directory `name` of the tests that are each given the same one in turn, empty again (`world`)."""
    if name not in _places:
        _places[name] = folder()
    shutil.rmtree(_places[name], True)
    os.mkdir(_places[name], 0o700)
    return _places[name]


def world(key, make, top):
    """What `make()` returns, with all it leaves in the test's directory `top`, which is the same one each time (`place`): made
    when `key` is first asked for in this process, put back as it was from then on. All the test had there before is there
    again too, so `key` says what that was."""
    if key not in _made:
        given = make()
        made = folder()
        shutil.copytree(top, made, symlinks=True, dirs_exist_ok=True, copy_function=copy, ignore=passing)
        _made[key] = made, taken(made, str(top)), given
    else:
        shutil.rmtree(top)
        laid(*_made[key][:2], top)
    return _made[key][2]


def passing(_, names):
    """The names a copy passes over: a file that may be gone before it is read (PASSING)."""
    return [name for name in names if name == PASSING]


def copy(source, to):
    """A copy of a file; a program (`program`) is the same file again."""
    if os.stat(source, follow_symlinks=False).st_nlink > 1:
        os.link(source, to)
    else:
        shutil.copy2(source, to, follow_symlinks=False)


def spellings(path):
    """The bytes files hold for the directory `path`: as it is, and on Windows also as Git writes it, with every `\\` doubled
    (`.git/config`) or as `/` (a linked work tree's `.git`)."""
    return [text.encode() for text in (path, path.replace("\\", "\\\\"), path.replace("\\", "/"))]


def taken(made, was):
    """(`was`, the files below `made` that name the directory `was` they were written in, their Git indexes: the entries of
    each whose files lie in `was`)."""
    named, indexes = [], []
    for at, _, names in os.walk(made):
        for path in (os.path.join(at, name) for name in names if name != PASSING):
            data, name = b"" if os.path.islink(path) else pathlib.Path(path).read_bytes(), os.path.relpath(path, made)
            if any(name_of in data for name_of in spellings(was)):
                named.append(name)
            if os.path.basename(path) == "index" and data.startswith(b"DIRC"):
                indexes.append((name, index_entries(data, os.path.join(was, os.path.dirname(os.path.dirname(name))), was)))
    return was, named, indexes


def laid(made, found, to):
    """Copy what `made` keeps to `to`, as `taken` found it."""
    was, named, indexes = found
    shutil.copytree(made, to, symlinks=True, dirs_exist_ok=True, copy_function=copy, ignore=passing)
    for name in named if was != str(to) else ():
        path = pathlib.Path(to, name)
        data = path.read_bytes()
        for old, new in dict(zip(spellings(was), spellings(str(to)))).items():
            data = data.replace(old, new)
        path.write_bytes(data)
    for name, entries in indexes:
        data = bytearray(pathlib.Path(to, name).read_bytes())
        for at, path in entries:
            seen = index_stat(os.path.join(to, path))
            struct.pack_into(">6I", data, at, *seen[:6])
            struct.pack_into(">3I", data, at + 28, *seen[6:])
        data[-20:] = hashlib.sha1(data[:-20]).digest()
        pathlib.Path(to, name).write_bytes(data)


def index_stat(path):
    """What a Git index keeps of a file, but its mode: its times, its place, its owner and its size, 32 bits of each."""
    seen = os.lstat(path)
    return [value & 0xffffffff for value in (
        seen.st_ctime_ns // 10**9, seen.st_ctime_ns % 10**9, seen.st_mtime_ns // 10**9, seen.st_mtime_ns % 10**9,
        seen.st_dev, seen.st_ino, seen.st_uid, seen.st_gid, seen.st_size)]


def index_entries(data, work_tree, top):
    """[(where its entry begins, its path from `top`)] of each file the Git index `data` knows as unchanged in
    `work_tree`, the directory beside its Git directory; none for an index of another version than 2 or 3."""
    version, count = struct.unpack_from(">2I", data, 4)
    found, at = [], 12
    for _ in range(count if version in (2, 3) else 0):
        flags = struct.unpack_from(">H", data, at + 60)[0]
        begins = at + (64 if flags & 0x4000 else 62)
        path = os.path.join(work_tree, os.fsdecode(data[begins:data.index(b"\0", begins)]))
        if os.path.lexists(path) and index_stat(path) == list(struct.unpack_from(">6I", data, at)) + list(
                struct.unpack_from(">3I", data, at + 28)):
            found.append((at, os.path.relpath(path, top)))
        at += (begins - at + len(os.fsencode(os.path.relpath(path, work_tree))) + 8) // 8 * 8
    return found
