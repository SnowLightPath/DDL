"""Runs the gate as Windows would start it, as far as another system can show it: `python3 -I windows_like.py <gate
arguments>`. There is no `fcntl`, no user ID, no O_NOFOLLOW, SIGHUP or process group, a directory cannot be opened, pipes
take a character set of the machine's own, and `msvcrt.locking` locks one byte that no other process may take. Paths stay
this system's: what Windows does with its own (drive letters, `\\`) is not shown here."""
import errno
import os
import pathlib
import signal
import shutil  # noqa: F401  # loaded before `msvcrt` stands here, by which they tell Windows
import subprocess  # noqa: F401
import sys
import types

fixtures = pathlib.Path(__file__).resolve().parent
tools = str(fixtures.parent)
sys.path[:0] = [tools, str(fixtures)]
import patient_gate  # noqa: E402
import ddl_gate  # noqa: E402
import fcntl  # noqa: E402  # only `msvcrt` below still sees it

lockf, really_open = fcntl.lockf, os.open


def locking(fd, mode, count):
    try:
        lockf(fd, fcntl.LOCK_EX | fcntl.LOCK_NB, count, os.lseek(fd, 0, os.SEEK_CUR))
    except OSError:
        raise PermissionError(errno.EACCES, "Permission denied") from None


def opened(path, flags, *rest, **named):
    if os.path.isdir(path):
        raise PermissionError(errno.EACCES, "Permission denied", path)
    return really_open(path, flags, *rest, **named)


opened.supports = really_open
os.open = opened
for name in ("getuid", "geteuid", "getgid", "killpg", "setsid", "fchmod", "pread", "pwrite", "O_NOFOLLOW", "O_DIRECTORY",
             "O_NONBLOCK", "O_CLOEXEC"):
    if hasattr(os, name):
        delattr(os, name)
for name in ("SIGHUP", "SIGKILL"):
    delattr(signal, name)
sys.modules["fcntl"] = None
sys.modules["msvcrt"] = types.SimpleNamespace(LK_NBLCK=2, locking=locking)
for stream in (sys.stdin, sys.stdout, sys.stderr):
    stream.reconfigure(encoding="cp932")
ddl_gate.WINDOWS = True
import ddl_gate_core  # noqa: E402

patient_gate.lengthen(ddl_gate_core).WINDOWS = True
ddl_gate.__file__ = os.path.join(tools, "ddl_gate.py")
sys.exit(ddl_gate.main(sys.argv[1:]))
