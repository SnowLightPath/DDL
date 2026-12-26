"""Answers the tests' calls of the gate without starting a program for each: `run` takes what subprocess.run takes.

On a busy machine what waits is the start of a program, not its work: seconds for one Python, while a process that runs
already copies itself (fork) in milliseconds. So one process, started once for a suite as `python3 -I`, loads the gate's two
modules and does nothing else. For each call it makes a copy of itself, and the copy runs the very script the call names
(patient_gate.py, ddl_gate.py or ddl_run.py) as `__main__`, from its first line to the end of its process, with the
call's words, input, environment and directory. A gate copied into a project, started behind patient_gate.py, has such a
process of its own, until another one is asked or its files change.

What a copy has is what a fresh process has, because the process it is a copy of has never answered anything: no cached
reading, no deadline, no change of environment, directory or path is left from another call, whatever that call did, and
none comes from the test's own process, whatever it has patched. It is a process of its own too: a hook out of time ends it,
and its age counts from the copy. A copy differs from a fresh process in five things, none of which the gate asks for: the
seed of its hashes is one for the suite, its parent is the process it was copied from, `ps` shows that one's command line,
ddl_run is loaded whether the call needs it or not, and no start-up time passed. So a test about the start itself (what is
loaded, the bytecode, the interpreter, the command in the hosts' settings, how long it takes) starts the real program with
subprocess.run, and CopiedGateTest in test_ddl_gate.py asks the same things both ways and compares.

A call `run` cannot answer so (another interpreter, flag or script, another locale, an option it does not know) is run as
subprocess.run runs it, and with DDL_TESTS_FRESH=1 every call is. In a copy as in the test's process readings of Git are
answered by git_answers.py."""
import atexit
import gc
import io
import json
import os
import pathlib
import select
import selectors
import signal
import socket
import subprocess
import sys
import threading
import time

FIXTURES = pathlib.Path(__file__).resolve().parent
if __name__ == "__main__":  # the loaded process: isolated, it finds no module beside this file by itself
    sys.path.insert(0, str(FIXTURES))
import git_answers  # noqa: E402
if __name__ == "__main__":
    del sys.path[0]

TOOLS = FIXTURES.parent
PATIENT, GATE, RUN = str(FIXTURES / "patient_gate.py"), str(TOOLS / "ddl_gate.py"), str(TOOLS / "ddl_run.py")
SCRIPTS = (PATIENT, GATE, RUN)
GATE_FILES = ("ddl_gate.py", "ddl_gate_core.py", "ddl_run.py")
OPTIONS = {"input", "capture_output", "text", "encoding", "errors", "env", "cwd", "timeout", "check"}
AT_START = ("LANG", "LC_ALL", "LC_CTYPE")  # what an isolated interpreter reads of its environment before its first line
_lock = threading.Lock()  # one request at a time goes to the process
_servers = {}  # the files of a gate, as `gate_files` tells them -> (its loaded process, this side's socket to it)


# --- the tests' side ----------------------------------------------------------------------------------

def answers(args, given):
    """True when a copy answers `args` as a fresh process would: `python3 -I <script> …` with one of SCRIPTS (behind
    patient_gate.py a ddl_gate.py with its modules beside it), its output captured, and the locale the loaded process began
    with."""
    words = args if isinstance(args, (list, tuple)) and all(isinstance(word, str) for word in args) else ()
    env = os.environ if given.get("env") is None else given["env"]
    return git_answers.FRESH != "1" and hasattr(os, "fork") and len(words) > 2 \
        and tuple(words[:2]) == (sys.executable, "-I") and words[2] in SCRIPTS and gate_files(words) \
        and set(given) <= OPTIONS and given.get("capture_output") is True \
        and all(env.get(name) == LOCALE[name] for name in AT_START) and os.path.isdir(given.get("cwd") or os.curdir)


def gate_files(words):
    """What tells the gate a call starts, and its present files, from any other: its directory, and the place, size and time
    of each file; None where a file is missing."""
    entry = words[3] if words[2] == PATIENT and len(words) > 3 else GATE
    folder, seen = os.path.dirname(entry), []
    if os.path.basename(entry) != "ddl_gate.py" or not os.path.isabs(entry) or words[2] == PATIENT and len(words) < 4:
        return None
    for name in GATE_FILES:
        try:
            found = os.stat(os.path.join(folder, name))
        except OSError:
            return None
        seen.append((found.st_ino, found.st_size, found.st_mtime_ns, found.st_ctime_ns))
    return folder, tuple(seen)


LOCALE = {name: os.environ.get(name) for name in AT_START}


def run(args, **given):
    """subprocess.run(args, **given), from a copy of the loaded process where `answers` says so."""
    args = list(args) if isinstance(args, tuple) else args
    if not answers(args, given):
        return (git_answers.answered if git_answers.folder else git_answers.start)(args, **given)
    data, timeout = given.get("input"), given.get("timeout")
    text = bool(given.get("text") or given.get("encoding") or given.get("errors"))
    coding = io.TextIOWrapper(io.BytesIO(), encoding=given.get("encoding"), errors=given.get("errors"))
    if text and data is not None:
        data = data.encode(coding.encoding, coding.errors)
    env = os.environ if given.get("env") is None else given["env"]
    request = json.dumps({"argv": args[2:], "cwd": os.path.abspath(given.get("cwd") or os.curdir),
                          "env": {os.fsdecode(name): os.fsdecode(value) for name, value in env.items()}}).encode("ascii")
    code, out, err = ask(request, data, timeout, args)
    if text:
        out, err = (said.decode(coding.encoding, coding.errors).replace("\r\n", "\n").replace("\r", "\n")
                    for said in (out, err))
    done = subprocess.CompletedProcess(args, code, out, err)
    if given.get("check"):
        done.check_returncode()
    return done


def ask(request, data, timeout, args):
    """(exit status, standard output, standard error) of the copy that answers `request` with `data` as its input (None:
    this process's own input). One that takes longer than `timeout` seconds is killed, as subprocess.run does it."""
    ends = None if timeout is None else time.monotonic() + timeout
    (out, its_out), (err, its_err) = os.pipe(), os.pipe()
    its_in, to = os.pipe() if data is not None else (0, None)
    mine, its = socket.socketpair()
    with mine, its:
        try:
            with _lock:
                server, control = loaded(gate_files(args))
                socket.send_fds(control, [b"?"], [its_in, its_out, its_err, its.fileno()])
                mine.sendall(len(request).to_bytes(8, "big") + request)
                told = received(mine, 8)
                if told is None:
                    raise RuntimeError("the loaded gate process ended: " + server.stderr.read().decode("utf-8", "replace"))
        finally:  # the copy holds its own ends by now, so that its end is the end of its output
            for fd in (its_out, its_err) + ((its_in,) if data is not None else ()):
                os.close(fd)
            its.close()
        pid, found = int.from_bytes(told, "big"), {out: [], err: []}
        try:
            with selectors.DefaultSelector() as waits:
                for fd in found:
                    waits.register(fd, selectors.EVENT_READ)
                if data:
                    data = memoryview(data)
                    waits.register(to, selectors.EVENT_WRITE)
                elif to is not None:
                    os.close(to)
                    to = None
                while waits.get_map():
                    for key, _ in waits.select(None if ends is None else max(0, ends - time.monotonic())):
                        if key.fd in found:
                            said = os.read(key.fd, 65536)
                            found[key.fd].append(said)
                            if not said:
                                waits.unregister(key.fd)
                            continue
                        try:
                            data = data[os.write(to, data[:select.PIPE_BUF]):]
                        except BrokenPipeError:  # it ended without reading all of its input
                            data = b""
                        if not data:
                            waits.unregister(to)
                            os.close(to)
                            to = None
                    if ends is not None and time.monotonic() >= ends and waits.get_map():
                        raise TimeoutError
            mine.settimeout(None if ends is None else max(0.001, ends - time.monotonic()))
            status = received(mine, 8)
        except TimeoutError:
            try:
                os.kill(pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            raise subprocess.TimeoutExpired(args, timeout, b"".join(found[out]), b"".join(found[err])) from None
        finally:
            for fd in (out, err) + ((to,) if to is not None else ()):
                os.close(fd)
    return os.waitstatus_to_exitcode(int.from_bytes(status, "big")), b"".join(found[out]), b"".join(found[err])


def loaded(files):
    """(the process that has loaded the gate `files` tells, this side's socket to it), started on its first call. Beside
    this tree's gate, which stays, one other is kept."""
    if files not in _servers:
        for other in [kept for kept in _servers if kept[0] not in (files[0], str(TOOLS)) or kept[0] == files[0]]:
            end(*_servers.pop(other))
        mine, its = socket.socketpair()
        with its:
            process = subprocess.Popen([sys.executable, "-I", str(pathlib.Path(__file__).resolve()), str(its.fileno()),
                                        git_answers.folder or "", files[0]],
                                       stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                       pass_fds=(its.fileno(),), env=dict(os.environ, **{
                                           name: value for name, value in LOCALE.items() if value is not None}))
        _servers[files] = process, mine
    return _servers[files]


@atexit.register
def end_all():
    while _servers:
        end(*_servers.popitem()[1])


def end(process, control):
    """Let the loaded process end: its socket has no other side any more."""
    control.close()
    process.communicate()


def received(connection, size):
    """The next `size` bytes of `connection`, or None when it ends before them."""
    found = b""
    while len(found) < size:
        more = connection.recv(size - len(found))
        if not more:
            return None
        found += more
    return found


# --- the loaded process's side ------------------------------------------------------------------------

def serve(control, folder):
    """Load the gate in `folder`, then answer each request with a copy of this process. In a copy this returns (the script's words, its
    code), ready to run; in the loaded process it returns None once nothing more is asked and every copy has ended."""
    path, quiet = list(sys.path), sys.dont_write_bytecode
    sys.path.insert(0, folder)
    sys.dont_write_bytecode = True
    import ddl_gate_core  # noqa: F401  (loaded here so that a copy finds it loaded)
    import ddl_run  # noqa: F401
    sys.path[:], sys.dont_write_bytecode = path, quiet
    codes = {}
    for script in SCRIPTS:
        with open(script, encoding="utf-8") as source:
            codes[script] = compile(source.read(), script, "exec")
    gc.collect()
    gc.freeze()  # what is loaded stays where it is in memory, so that a copy shares it
    running = {}  # process ID of a copy -> the connection its exit status goes to
    ended, told = socket.socketpair()
    told.setblocking(False)
    before = signal.signal(signal.SIGCHLD, lambda *_: None)
    signal.set_wakeup_fd(told.fileno())
    asked = [control]  # until the suite's process has no more to ask
    while asked or running:
        ready = select.select([*asked, ended], [], [])[0]
        if ended in ready:
            ended.recv(4096)
            while running:
                pid, status = os.waitpid(-1, os.WNOHANG)
                if not pid:
                    break
                with running.pop(pid) as connection:
                    try:
                        connection.sendall(status.to_bytes(8, "big"))
                    except OSError:
                        pass  # its caller stopped waiting
        if control not in ready:
            continue
        word, fds, _, _ = socket.recv_fds(control, 1, 4)
        if not word:
            asked.clear()
            continue
        connection = socket.socket(fileno=fds.pop())
        request = json.loads(received(connection, int.from_bytes(received(connection, 8), "big")))
        pid = os.fork()
        if pid:
            for fd in fds:
                os.close(fd)
            running[pid] = connection
            connection.sendall(pid.to_bytes(8, "big"))
            continue
        signal.set_wakeup_fd(-1)
        signal.signal(signal.SIGCHLD, before)
        for fd, given in enumerate(fds):
            os.dup2(given, fd)
            os.close(given)
        for held in (control, ended, told, connection, *running.values()):
            held.close()
        os.environ.clear()
        os.environ.update(request["env"])
        time.tzset()  # the zone the environment names, which an interpreter reads as it starts
        os.chdir(request["cwd"])
        return request["argv"], codes[request["argv"][0]]


def main():
    if sys.argv[2]:
        git_answers.keep(sys.argv[2])
    own = serve(socket.socket(fileno=int(sys.argv[1])), sys.argv[3])
    if own is None:
        return
    sys.argv[:], code = own
    module = type(sys)("__main__")
    module.__file__, module.__builtins__ = sys.argv[0], __builtins__
    sys.modules["__main__"] = module
    exec(code, module.__dict__)  # it ends as the script ends, with SystemExit


if __name__ == "__main__":
    main()
