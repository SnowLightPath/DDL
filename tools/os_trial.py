#!/usr/bin/env python3
"""DDL on this system, from install to a signed update, the way its user goes through it.

    os_trial.py run    --source <checkout> --work <empty folder> --out <folder> [--part all|trial|doctor]
    os_trial.py verify <folder>... --work <empty folder>
    os_trial.py ci     <trial|doctor|verify folder>   the same on a machine of GitHub's, which it first gives what plays the person
    os_trial.py github       what GitHub's machines said of the content of HEAD; run there first where they were not asked yet

Each step prints one line: `PASS <step>`, `FAIL <step>: <the exact text shown>` (its lines joined by ` | `) or
`SKIP <step>: <why>`. A `note` line is a fact beside the steps and counts for nothing. Everything each command printed lies
in <out>/log/<step>.txt. A failure ends only the steps that need what it did not leave. Exit 1 when any step failed.

What is real: DDL's content is what .public-edition/include takes from the source's HEAD, published in a throwaway repository
that the user clones; the user's own commands (`git clone`, bin/install.sh, bin/doctor.sh, bin/update.sh) run in that system's
bash; a hook is started by the command that install wrote into the host's settings, in the shell that host uses:
  Claude Code  `sh -c <command>`; on Windows Git Bash (https://code.claude.com/docs/en/hooks, "Shell form")
  Codex        `$SHELL -lc <command>`; on Windows `%COMSPEC% /C "<commandWindows>"` (its documentation names no shell;
               its source does:
               https://github.com/openai/codex/blob/main/codex-rs/hooks/src/engine/command_runner.rs, build_command and
               default_shell_program)
and the passphrase is typed into the window that DDL opens.

What is not: bin/signers holds throwaway keys, docs/os-trial.txt names the made-up version, the hosts themselves do not run
(their payloads and conversation records are written here, in the shape of tools/fixtures), and the updates of check 3 are
signed by Git with a key that has no passphrase. No key of a person is read: every home lies below --work.

What is installed on the machine on the way is the product's failure where DDL needs it (a missing `python3`) and is not
where it only plays the person or their desktop (on Ubuntu Xvfb, xdotool, and zenity, which its desktop comes with)."""

import argparse
import contextlib
import json
import os
import pathlib
import re
import shlex
import shutil
import subprocess
import sys
import threading
import time

WINDOWS, MAC, LINUX = os.name == "nt", sys.platform == "darwin", sys.platform.startswith("linux")
SYSTEM = "windows" if WINDOWS else "mac" if MAC else "ubuntu"
ON_RUNNER = os.environ.get("GITHUB_ACTIONS") == "true"  # a machine thrown away afterwards: only there is anything installed
RIGHT, WRONG = "maple river seven lantern orbit quiet", "maple river seven lantern orbit loud"  # throwaway words
UNSIGNED = "this update does not carry the usual signature"
VERSION_FILE = "docs/os-trial.txt"
PUBLIC = "https://github.com/SnowLightPath/DDL.git"  # what a person clones
AUTHOR = {"GIT_AUTHOR_NAME": "DDL trial", "GIT_AUTHOR_EMAIL": "trial@example.invalid",
          "GIT_COMMITTER_NAME": "DDL trial", "GIT_COMMITTER_EMAIL": "trial@example.invalid"}


class Failed(Exception):
    """A step did not do what the user expects; the text is what was shown."""


def one_line(text, limit=1500):
    said = " | ".join(line.strip() for line in str(text).replace("\r", "\n").split("\n") if line.strip())
    return said if len(said) <= limit else said[:limit] + " ... (whole text in the log)"


class Trial:
    """The steps, what each came to, and where their logs go."""

    def __init__(self, out):
        self.log, self.failed, self.current = pathlib.Path(out) / "log", [], "start"
        self.log.mkdir(parents=True, exist_ok=True)

    def say(self, line):
        print(line, flush=True)

    def note(self, line):
        self.say("note " + one_line(line, 600))

    def skip(self, step, why):
        self.say("SKIP {}: {}".format(step, why))

    def write(self, text):
        name = re.sub(r"[^A-Za-z0-9.-]+", "-", self.current).strip("-")[:80]
        with open(self.log / (name + ".txt"), "a", encoding="utf-8", newline="\n") as fh:
            fh.write(text.rstrip("\n") + "\n")

    def step(self, name, work, *args):
        """What `work` gave, or None when it failed."""
        self.current, since = name, time.monotonic()
        try:
            found = work(*args)
        except Failed as exc:
            text = str(exc)
        except Exception as exc:  # a fault of this script or of the machine is no PASS either
            text = "{}: {}".format(type(exc).__name__, exc)
        else:
            self.write("PASS after {:.0f} s".format(time.monotonic() - since))
            self.say("PASS " + name)
            return True if found is None else found
        self.write("FAIL after {:.0f} s\n{}".format(time.monotonic() - since, text))
        self.failed.append(name)
        self.say("FAIL {}: {}".format(name, one_line(text) or "nothing was shown"))
        return None

    def end(self):
        shutil.rmtree(self.log / "running", ignore_errors=True)
        self.say("{} on {}".format("{} failed: {}".format(len(self.failed), "; ".join(self.failed)) if self.failed
                                   else "nothing failed", SYSTEM))
        return 1 if self.failed else 0


# --- running a program ------------------------------------------------------------------------

class Done:
    def __init__(self, code, out, err):
        self.code, self.out, self.err = code, out, err
        self.text = out + ("\n" if out and err else "") + err


@contextlib.contextmanager
def followed(path, heard):
    """While the block runs, `heard` gets each whole line written into the file at `path`, soon after it came."""
    ended = threading.Event()

    def follow():
        with open(path, "rb") as fh:
            rest, last = b"", False
            while not last:
                last = ended.wait(0.2)  # after the end, once more for what came last
                *lines, rest = (rest + fh.read()).split(b"\n")
                for line in lines:
                    heard(line.decode("utf-8", "replace").rstrip("\r"))
    follower = threading.Thread(target=follow, daemon=True)
    follower.start()
    try:
        yield
    finally:
        ended.set()
        follower.join()


def run(trial, words, env, cwd, given=None, limit=300, heard=None):
    """`words` (a list, or on Windows one line as CreateProcess takes it) run to its end. Its output goes to files, so what it
    leaves running cannot hold this script; past `limit` it is ended with everything it started. `heard` gets each line
    of its standard output as it comes."""
    place = trial.log / "running"
    place.mkdir(exist_ok=True)
    paths = [place / name for name in ("in", "out", "err")]
    paths[0].write_bytes((given or "").encode("utf-8"))
    more = {} if WINDOWS else {"start_new_session": True}
    with open(paths[0], "rb") as fed, open(paths[1], "wb") as out, open(paths[2], "wb") as err:
        proc = subprocess.Popen(words, stdin=fed, stdout=out, stderr=err, env=env, cwd=str(cwd), **more)
        try:
            with followed(paths[1], heard) if heard else contextlib.nullcontext():
                code = proc.wait(limit)
        except subprocess.TimeoutExpired:
            code = None
            if WINDOWS:
                subprocess.run(["taskkill", "/T", "/F", "/PID", str(proc.pid)], capture_output=True)
            else:
                with contextlib.suppress(ProcessLookupError):
                    os.killpg(proc.pid, 9)
            proc.wait()
    out, err = (path.read_bytes().decode("utf-8", "replace") for path in paths[1:])
    if code is None:
        err += "\n(this trial ended it after {} s)".format(limit)
    trial.write("$ {}\n[exit {}]\n{}{}".format(words if isinstance(words, str) else shlex.join(words), code, out,
                                              "\n[stderr]\n" + err if err else ""))
    return Done(code, out, err)


def git_bash():
    """Git for Windows' own bash, which Git Bash and Claude Code start; never the one of WSL in System32."""
    git = shutil.which("git")
    for folder in pathlib.Path(git).resolve().parents if git else ():
        if (folder / "bin" / "bash.exe").is_file():
            return str(folder / "bin" / "bash.exe")
    raise SystemExit("os_trial: Git for Windows' bash was not found beside {}".format(git))


BASH = git_bash() if WINDOWS else "bash"


class User:
    """A person of this system with a home of their own, both hosts used once (their folders are there), and nothing else."""

    def __init__(self, trial, work, name):
        self.trial, self.home = trial, pathlib.Path(work) / name
        temporary = self.home / ("AppData/Local/Temp" if WINDOWS else "tmp")
        for folder in (temporary, self.home / ".claude", self.home / ".codex"):
            folder.mkdir(parents=True)
        dropped = re.compile(r"(?i)^(DDL_|CLAUDE|CODEX|AI_AGENT|ANTHROPIC|OPENAI|XDG_(CONFIG|STATE|DATA|CACHE)_HOME|SSH_AUTH_SOCK"
                             r"|SSH_ASKPASS|SSH_AGENT|GIT_|GH_|GITHUB_|ACTIONS_|RUNNER_|PYTHON|LC_|LANG|HOME$|TMPDIR$|BASH_ENV|ENV$)")
        self.env = {key: value for key, value in os.environ.items() if not dropped.match(key)}
        if WINDOWS:  # what Windows gives a program: no HOME
            drive, rest = os.path.splitdrive(str(self.home))
            self.env.update(USERPROFILE=str(self.home), HOMEDRIVE=drive, HOMEPATH=rest, TEMP=str(temporary), TMP=str(temporary))
        else:
            self.env.update(HOME=str(self.home), LANG="en_US.UTF-8" if MAC else "C.UTF-8")
            self.env["SHELL"] = "/bin/zsh" if MAC else "/bin/bash"
            if MAC:
                self.env["TMPDIR"] = str(temporary)
        self.clone = self.home / "DDL"
        self.through = []  # the words of a program that starts this person's bash with fewer rights

    def bash(self, line, cwd=None, given=None, limit=300, heard=None, **more):
        """One line typed in this system's bash; on Windows that is Git Bash, which the README's `bash` means. The line
        goes by the environment: as an argument it reaches Git Bash with one backslash for two in double quotes."""
        self.trial.write("typed: " + line)
        return run(self.trial, [*self.through, BASH, "-c", 'eval "$TRIAL_LINE"'],
                   dict(self.env, TRIAL_LINE=line, **more), cwd or self.home, given, limit, heard)

    def expect(self, line, **more):
        done = self.bash(line, **more)
        if done.code != 0:
            raise Failed("`{}` ended with exit {}: {}".format(line, done.code, done.text))
        return done

    def head(self):
        return fixture_git(self.clone, "rev-parse", "HEAD")

    def version(self):
        return (self.clone / VERSION_FILE).read_text(encoding="utf-8").strip()


# --- the published repository -----------------------------------------------------------------

def fixture_git(top, *words, given=None, env=None, raw=False):
    """Git as this script uses it: no configuration of the machine reaches it."""
    done = subprocess.run(["git", "-c", "core.autocrlf=false", "-c", "safe.directory=*", "-C", str(top), *words], input=given, capture_output=True,
                          env={**os.environ, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull, **AUTHOR, **(env or {})})
    if done.returncode:
        raise RuntimeError("git {}: {}".format(" ".join(words[:3]), done.stderr.decode("utf-8", "replace").strip()))
    return done.stdout if raw else done.stdout.decode("utf-8", "replace").strip()


def file_url(path):
    return pathlib.Path(path).resolve().as_uri()


class Edition:
    """The published repository: versions made from the source's own objects, so no work tree's line ends enter."""

    def __init__(self, trial, source, work):
        self.top, self.keys, self.count = pathlib.Path(work) / "published.git", pathlib.Path(work) / "keys", 0
        self.keys.mkdir(parents=True)
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(self.top)], check=True)
        if source is None:
            return
        objects = pathlib.Path(source, fixture_git(source, "rev-parse", "--git-path", "objects")).resolve()
        beside = self.top / "objects" / "info" / "alternates"
        beside.write_text(objects.as_posix() + "\n", encoding="utf-8", newline="\n")
        wanted = [line.strip().rstrip("/") for line in
                  fixture_git(source, "show", "HEAD:.public-edition/include").splitlines()
                  if line.strip() and not line.strip().startswith("#")]
        found = {}
        for name in wanted:  # a path below the top lies in its folder's own listing
            rows = fixture_git(source, "ls-tree", "-z", "HEAD", "--", name, raw=True).decode("utf-8").split("\0")
            if not rows[0]:
                raise RuntimeError("the include list names what the source does not hold: {}".format(name))
            found[name] = rows[0].split("\t", 1)[0]
        self.base = self.folder(found)
        fixture_git(self.top, "update-ref", "refs/trial/base", self.commit(self.base, "base"))
        fixture_git(self.top, "repack", "-a", "-d", "-q")
        beside.unlink()  # from here on it stands alone
        trial.note("the edition: {} files of {}".format(
            len(fixture_git(self.top, "ls-tree", "-r", "--name-only", self.base).splitlines()),
            fixture_git(source, "rev-parse", "--short", "HEAD")))

    def folder(self, found):
        """The tree of `found`: {path: `mode type id`}, a path with folders above it in trees of their own."""
        rows, below = [], {}
        for path, entry in found.items():
            top, _, rest = path.partition("/")
            if rest:
                below.setdefault(top, {})[rest] = entry
            else:
                rows.append("{}\t{}".format(entry, top))
        return self.tree(rows + ["040000 tree {}\t{}".format(self.folder(inner), top) for top, inner in below.items()])

    def tree(self, rows):
        return fixture_git(self.top, "mktree", "-z", given="".join(row + "\0" for row in rows).encode("utf-8"))

    def with_file(self, tree, path, text):
        """`tree` with the file `path`, one folder deep, holding `text`."""
        folder, name = path.split("/")
        blob = fixture_git(self.top, "hash-object", "-w", "--stdin", given=text.encode("utf-8"))

        def put(tree, name, mode, kind, oid):
            rows = [row for row in fixture_git(self.top, "ls-tree", "-z", tree, raw=True).decode("utf-8").split("\0")
                    if row and row.split("\t", 1)[1] != name]
            return self.tree(rows + ["{} {} {}\t{}".format(mode, kind, oid, name)])
        inner = fixture_git(self.top, "rev-parse", "{}:{}".format(tree, folder))
        return put(tree, folder, "040000", "tree", put(inner, name, "100644", "blob", blob))

    def commit(self, tree, message, parent=None, key=None):
        signing = ["-c", "gpg.format=ssh", "-c", "user.signingkey=" + str(key)] if key else []
        return fixture_git(self.top, *signing, "commit-tree", *(["-S"] if key else []), tree, *(["-p", parent] if parent else []),
                           "-m", message)

    def key(self, name):
        path = self.keys / name
        subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", name, "-f", str(path)], check=True,
                       stdin=subprocess.DEVNULL)
        return path

    def line(self, key):
        return '* namespaces="git" ' + " ".join(pathlib.Path(str(key) + ".pub").read_text().split()[:2]) + "\n"

    def version(self, listed, parent=None, key=None, name=None):
        """The commit of the next version: the edition with the keys `listed`, signed by `key` or by nobody."""
        self.count += 1
        name = name or "v{}".format(self.count)
        tree = self.with_file(self.base, "bin/signers", "".join(self.line(one) for one in listed))
        return self.commit(self.with_file(tree, VERSION_FILE, name + "\n"), "Release " + name, parent, key)

    def publish(self, commit):
        fixture_git(self.top, "update-ref", "refs/heads/main", commit)


# --- check 1: install and doctor --------------------------------------------------------------

def install(user, edition, *options):
    """README's two lines."""
    user.expect(shlex.join(["git", *options, "clone", "--quiet", file_url(edition.top), "DDL"]))
    done = user.expect("bash DDL/bin/install.sh")
    if "not OK" in done.text:
        raise Failed(done.text)
    for path in (".claude/settings.json", ".codex/hooks.json", ".claude/hooks/ddl_gate.py", ".codex/hooks/ddl_gate.py"):
        if not (user.home / path).exists():
            raise Failed("install ended well without {}: {}".format(path, done.text))
    return done


def doctor(user, limit):
    """Its lines go to the log as they come, each with the second it came in, so that one cut off shows how far it was.
    What each of the two checks of the gate took is the time since the line before its own."""
    began = last = time.monotonic()

    def heard(line):
        nonlocal last
        before, last = last, time.monotonic()
        user.trial.write("{:5.0f} s  {}".format(last - began, line))
        for check, words in (("rules", ("validate --rules: ", "the gate's rules: ")),
                             ("reading tests", ("(reading): ",))):
            if any(word in line for word in words):
                user.trial.note("doctor's check of the gate's {} took {:.0f} s: {}".format(check, last - before, line))
    done = user.bash("bash DDL/bin/doctor.sh", limit=limit, heard=heard, PYTHONUNBUFFERED="1")
    if done.code != 0:
        lines = done.text.splitlines()
        bad = [line for line in lines if "not OK" in line]
        for name in re.findall(r"why is in (.+?\.txt): ", "\n".join(bad)):
            kept = pathlib.Path(name.replace("~", str(user.home), 1) if name.startswith("~") else name)
            user.trial.write("why the tests failed:\n" + kept.read_text(encoding="utf-8", errors="replace"))
        raise Failed("exit {}: {}".format(done.code, "\n".join(bad + lines[-3:])))


def install_python_org(user, edition, work):
    """The same install by a person whose Python came from python.org's full installer: a `python.exe`, no `python3`."""
    made = pathlib.Path(work) / "python-org"
    subprocess.run([sys.executable, "-m", "venv", "--without-pip", str(made)], check=True)
    if (made / "Scripts" / "python3.exe").exists():
        raise RuntimeError("the stand-in holds a python3.exe")
    kept = [place for place in os.environ["PATH"].split(os.pathsep)
            if place and not any(os.path.lexists(os.path.join(place, name)) for name in ("python3.exe", "python.exe"))]
    user.env["PATH"] = os.pathsep.join([str(made / "Scripts"), *kept])
    install(user, edition)


NO_LINKS = r"""
import ctypes, subprocess, sys, winreg
from ctypes import wintypes as w
class Luid(ctypes.Structure): _fields_ = [("low", w.DWORD), ("high", w.LONG)]
class Rights(ctypes.Structure): _fields_ = [("count", w.DWORD), ("luid", Luid), ("attributes", w.DWORD)]
kernel, advapi = ctypes.WinDLL("kernel32", use_last_error=True), ctypes.WinDLL("advapi32", use_last_error=True)
kernel.GetCurrentProcess.restype = w.HANDLE
advapi.OpenProcessToken.argtypes = [w.HANDLE, w.DWORD, ctypes.POINTER(w.HANDLE)]
advapi.LookupPrivilegeValueW.argtypes = [w.LPCWSTR, w.LPCWSTR, ctypes.POINTER(Luid)]
advapi.AdjustTokenPrivileges.argtypes = [w.HANDLE, w.BOOL, ctypes.POINTER(Rights), w.DWORD, ctypes.c_void_p, ctypes.c_void_p]
token, rights = w.HANDLE(), Rights(1, Luid(), 4)  # 4: taken out of this process and of all it starts
assert advapi.OpenProcessToken(kernel.GetCurrentProcess(), 0x28, ctypes.byref(token))
assert advapi.LookupPrivilegeValueW(None, "SeCreateSymbolicLinkPrivilege", ctypes.byref(rights.luid))
assert advapi.AdjustTokenPrivileges(token, False, ctypes.byref(rights), 0, None, None)
place = r"SOFTWARE\Microsoft\Windows\CurrentVersion\AppModelUnlock"
with winreg.CreateKeyEx(winreg.HKEY_LOCAL_MACHINE, place, 0, winreg.KEY_ALL_ACCESS) as key:
    try: before = winreg.QueryValueEx(key, "AllowDevelopmentWithoutDevLicense")[0]
    except FileNotFoundError: before = None
    winreg.SetValueEx(key, "AllowDevelopmentWithoutDevLicense", 0, winreg.REG_DWORD, 0)
    try: code = subprocess.run(sys.argv[1:]).returncode
    finally:
        if before is None: winreg.DeleteValue(key, "AllowDevelopmentWithoutDevLicense")
        else: winreg.SetValueEx(key, "AllowDevelopmentWithoutDevLicense", 0, winreg.REG_DWORD, before)
sys.exit(code)
"""


def ordinary(trial, work):
    """Somebody who is no administrator and has Windows' Developer Mode off, as Windows comes: this process's account is
    an administrator's, who may make symbolic links."""
    user = User(trial, work, "home-ordinary")
    user.through = [sys.executable, "-I", "-c", NO_LINKS]
    return user


# --- check 2: the start of a conversation, and from a question to its approval ----------------

class Conversation:
    """One conversation of a host in a project: its payloads, its record, and the hooks install wrote for it."""

    def __init__(self, user, host, project, session):
        self.user, self.host, self.project, self.session = user, host, pathlib.Path(project), session
        folder = user.home / (".claude/projects/trial" if host == "claude" else ".codex/sessions")
        folder.mkdir(parents=True, exist_ok=True)
        self.record, self.rows, self.calls = folder / (session + ".jsonl"), [], 0
        self.record.write_text("", encoding="utf-8")
        self.fixtures = user.clone / "tools" / "fixtures"

    def commands(self, event, tool=None):
        path = self.user.home / (".claude/settings.json" if self.host == "claude" else ".codex/hooks.json")
        groups = json.loads(path.read_text(encoding="utf-8")).get("hooks", {}).get(event, [])
        subject = {"SessionStart": "startup"}.get(event, tool)
        key = "commandWindows" if WINDOWS and self.host == "codex" else "command"
        found = [hook.get(key) or hook["command"] for group in groups for hook in group["hooks"]
                 if group.get("matcher") in (None, "", "*") or subject and re.fullmatch(group["matcher"], subject)]
        if not found:
            raise Failed("{} holds no {} hook".format(path, event))
        return found

    def fire(self, event, tool=None, **fields):
        """The hook `event` started as the host starts it: [Done]."""
        given = {"session_id": self.session, "transcript_path": str(self.record), "cwd": str(self.project),
                 "hook_event_name": event, "permission_mode": "default", **fields}
        if self.host == "codex":
            given.update(model="gpt-5.4", **({} if event == "SessionStart" else {"turn_id": "turn-1"}))
        if tool:
            given["tool_name"] = tool
        env, ended = dict(self.user.env), []
        if self.host == "claude":
            env["CLAUDE_PROJECT_DIR"] = str(self.project)
        for command in self.commands(event, tool):
            if self.host == "claude":
                words = [BASH, "-c", command] if WINDOWS else ["sh", "-c", command]
            elif WINDOWS:
                words = '{} /C "{}"'.format(env.get("COMSPEC") or env.get("ComSpec") or "cmd.exe", command)
            else:
                words = [env["SHELL"], "-lc", command]
            done = run(self.user.trial, words, env, self.project, json.dumps(given, ensure_ascii=False), 60)
            if done.code != 0:
                raise Failed("the {} hook `{}` ended with exit {}: {}".format(event, command, done.code, done.text))
            ended.append(done)
        return ended

    def start(self):
        """What the conversation is told at its start. A hook that cannot run DDL's code lets everything pass in silence, so
        its words are looked for."""
        done = self.fire("SessionStart", source="startup")
        said = "\n".join(one.out for one in done)
        with contextlib.suppress(ValueError, KeyError, TypeError):
            said = json.loads(said)["hookSpecificOutput"]["additionalContext"]
        if "DDL" not in said or "could not be loaded" in said:
            raise Failed("the SessionStart hook said nothing of DDL: {}".format("\n".join(one.text for one in done)
                                                                                or "(no output)"))
        return said

    def before(self, tool, given):
        """(allow, deny, ask or None, the reason) that PreToolUse gives on a call."""
        self.calls += 1
        for done in self.fire("PreToolUse", tool, tool_input=given, tool_use_id="call_{}".format(self.calls)):
            if done.out.strip():
                try:
                    said = json.loads(done.out)["hookSpecificOutput"]
                except (ValueError, KeyError):
                    raise Failed("the PreToolUse hook printed no answer: " + done.text) from None
                return said.get("permissionDecision"), said.get("permissionDecisionReason", "")
        return None, "\n".join([done.err for done in self.fire("PreToolUse", tool, tool_input=given, tool_use_id="again")])

    def add(self, *rows):
        self.rows += rows
        self.record.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in self.rows), encoding="utf-8",
                               newline="\n")

    def gate(self, words, given=None, limit=130):
        """One of the gate's own commands, in the form DDL's skills give and as the host's Bash tool runs it."""
        name = "CLAUDE_CODE_SESSION_ID" if self.host == "claude" else "CODEX_THREAD_ID"
        line = 'python3 "$HOME/.{}/hooks/ddl_gate.py" {}'.format(self.host, words)
        if given is not None:
            line += " <<'JSON'\n" + given + "\nJSON"
        return line, lambda: self.user.bash(line, cwd=self.project, limit=limit, **{name: self.session})

    def answer(self, review, asked_input=""):
        """The prepared question passes the hook, is asked, and the person picks its first answer; the host records that."""
        request, asked = review["nativeRequest"], review["nativeRequest"]["questions"][0]
        tool = "AskUserQuestion" if self.host == "claude" else "request_user_input_async"
        verdict, why = self.before(tool, request)
        if verdict == "deny":
            raise Failed("the prepared question was refused: " + why)
        first = asked["options"][0]
        title, label = asked.get("question") or asked.get("title"), first["label"] if isinstance(first, dict) else first
        reply = "<send_user_message_question_reply>\n" + json.dumps([{
            "questionItemId": json.dumps(["request_user_input_async", "git-review-call", 0]), "question": title,
            "answer": label}]) + "\n</send_user_message_question_reply>"
        fill = {"@ID@": review["reviewId"][2:], "@REPORT@": review["report"], "@REQUEST@": request,
                "@REQUEST_JSON@": json.dumps(request), "@ANSWERS@": {title: label}, "@REPLY@": reply,
                "@PREPARED_JSON@": json.dumps(review, ensure_ascii=False), "@INPUT@": asked_input}

        def filled(value):
            if isinstance(value, str):
                if value in fill:
                    return fill[value]
                for key, text in fill.items():
                    value = value.replace(key, text) if isinstance(text, str) else value
                return value
            if isinstance(value, list):
                return [filled(one) for one in value]
            return {key: filled(one) for key, one in value.items()} if isinstance(value, dict) else value
        lines = (self.fixtures / "git_review_{}.jsonl".format(self.host)).read_text(encoding="utf-8").splitlines()
        self.add(*(filled(json.loads(line)) for line in lines))
        return label


def ddl_project(user, name):
    """A Git repository whose instruction files make it a DDL project, with one commit."""
    top = user.home / name
    (top / ".claude").mkdir(parents=True)
    for path in (top / ".claude" / "CLAUDE.md", top / "AGENTS.md"):
        path.write_text("# Trial\n\n\u2192 DDL-PROTOCOL\n", encoding="utf-8", newline="\n")
    (top / "sample.txt").write_text("base\n", encoding="utf-8", newline="\n")
    fixture_git(top, "init", "-q", "-b", "main")
    for key, value in (("user.name", "Trial"), ("user.email", "trial@example.invalid"), ("commit.gpgSign", "false"),
                       ("core.autocrlf", "false")):
        fixture_git(top, "config", key, value)
    fixture_git(top, "add", ".")
    fixture_git(top, "commit", "-q", "-m", "base")
    return top


def prepared(done):
    try:
        review = json.loads(done.out)
        return review if done.code == 0 and review["nativeRequest"] else None
    except (ValueError, KeyError, TypeError):
        return None


def approve_a_commit(talk):
    """A commit is held until the person answers the question about it, and passes on the record of that answer."""
    top = talk.project
    (top / "sample.txt").write_text("changed for " + talk.host + "\n", encoding="utf-8", newline="\n")
    fixture_git(top, "add", "sample.txt")
    message = talk.user.home / (talk.host + "-message.txt")
    message.write_text("Record the change\n", encoding="utf-8", newline="\n")
    command = "git commit --cleanup=verbatim -F " + shlex.quote(message.as_posix())
    verdict, why = talk.before("Bash", {"command": command})
    if verdict != "deny":
        raise Failed("a commit nobody approved was not held: {} {}".format(verdict, why))
    given = json.dumps({"language": "en", "operations": [{"cwd": str(top), "command": command}]})
    line, call = talk.gate("prepare-git-review --runtime " + talk.host, given)
    verdict, why = talk.before("Bash", {"command": line})
    if verdict == "deny":
        raise Failed("preparing the question was refused: " + why)
    done = call()
    review = prepared(done)
    if not review:
        raise Failed("the question was not prepared: {}".format(done.text))
    talk.answer(review, given)
    verdict, why = talk.before("Bash", {"command": command})
    if verdict == "deny" or talk.host == "claude" and (verdict != "allow" or review["reviewId"] not in why):
        raise Failed("the approved commit was not let through: {} {}".format(verdict, why))
    before = fixture_git(top, "rev-parse", "HEAD")
    talk.user.expect(command, cwd=top)
    if fixture_git(top, "rev-parse", "HEAD") == before:
        raise Failed("the approved commit was not made")


# --- check 3: updates -------------------------------------------------------------------------

def update(user, edition, *commits):
    """`commits` published one after another, then one bash bin/update.sh: the last is there and installed."""
    for commit in commits:
        edition.publish(commit)
    done = user.bash("bash DDL/bin/update.sh")
    if user.head() != commits[-1]:
        raise Failed("exit {}, still on {}: {}".format(done.code, user.version(), done.text))
    if done.code != 0 or "not OK" in done.text:
        raise Failed("the update came in, and its install ended with exit {}: {}".format(done.code, done.text))
    if user.version() != fixture_git(edition.top, "show", commits[-1] + ":" + VERSION_FILE):
        raise Failed("the files are not the new version's: " + user.version())


def refuse(user, edition, commit, talk):
    """`commit` is refused by bin/update.sh and by `git pull`, nothing of it is there, and the installed version works on."""
    head, version = user.head(), user.version()
    edition.publish(commit)
    for line in ("bash DDL/bin/update.sh", "git -C DDL pull"):
        done = user.bash(line)
        if user.head() != head or user.version() != version:
            raise Failed("`{}` took it in (exit {}): {}".format(line, done.code, done.text))
        changed = user.expect("git -C DDL status --porcelain -uno").out  # the user's Git knows the line ends it wrote
        if changed:
            raise Failed("`{}` changed files (exit {}): {}\n{}".format(line, done.code, changed, done.text))
        if done.code == 0:
            raise Failed("`{}` ended with exit 0: {}".format(line, done.text))
        if "update.sh" in line and UNSIGNED not in done.text:
            raise Failed("refused with other words: " + done.text)
    if talk:
        talk.start()


def pull(user, edition, commit):
    """`commit`, which nobody signed, comes in by a plain `git pull` once an install took the check out."""
    edition.publish(commit)
    done = user.bash("git -C DDL pull")
    if done.code != 0 or user.head() != commit:
        raise Failed("exit {}, still on {}: {}".format(done.code, user.version(), done.text))


# --- check 4: the window ----------------------------------------------------------------------

# Plays the person on Windows. Every window that was not there before is named; the words go only into one that a
# passphrase program opened. SendKeys types into whatever has the focus, so the focus is checked first.
WINDOWS_PERSON = r"""
param([string]$Log, [int]$Times, [int]$Seconds)
$ErrorActionPreference = 'Continue'
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes, System.Windows.Forms, System.Drawing
Add-Type @'
using System; using System.Runtime.InteropServices;
public static class Win {
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool IsWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] public static extern void mouse_event(uint f, uint x, uint y, uint d, UIntPtr e);
}
'@
function Say($text) { [IO.File]::AppendAllText($Log, $text + "`n", (New-Object Text.UTF8Encoding $false)) }
function Tops { [Windows.Automation.AutomationElement]::RootElement.FindAll('Children', [Windows.Automation.Condition]::TrueCondition) }
$seen = @{}; foreach ($w in Tops) { $seen[$w.Current.NativeWindowHandle] = 1 }
Say 'ready'
$typed = 0; $until = (Get-Date).AddSeconds($Seconds)
while ($typed -lt $Times -and (Get-Date) -lt $until) {
  Start-Sleep -Milliseconds 150
  foreach ($w in Tops) {
    try { $h = $w.Current.NativeWindowHandle; $title = $w.Current.Name; $id = $w.Current.ProcessId; $box = $w.Current.BoundingRectangle } catch { continue }
    if (-not $h -or $seen[$h] -or $box.IsEmpty) { continue }
    $seen[$h] = 1
    $p = Get-CimInstance Win32_Process -Filter "ProcessId=$id"
    Say "window: '$title' of $($p.Name): $($p.CommandLine)"
    if ("$title $($p.Name) $($p.CommandLine)" -notmatch 'askpass|passphrase|OpenSSH') { continue }
    Start-Sleep -Milliseconds 700
    $handle = [IntPtr]$h
    [void][Win]::SetForegroundWindow($handle)
    Start-Sleep -Milliseconds 200
    if ([Win]::GetForegroundWindow() -ne $handle) {  # as a person: a click on its title
      [void][Win]::SetCursorPos([int]($box.Left + $box.Width / 2), [int]($box.Top + 12))
      [Win]::mouse_event(2, 0, 0, 0, [UIntPtr]::Zero); [Win]::mouse_event(4, 0, 0, 0, [UIntPtr]::Zero)
      Start-Sleep -Milliseconds 300
    }
    $area = [Windows.Forms.Screen]::PrimaryScreen.Bounds
    $picture = New-Object Drawing.Bitmap $area.Width, $area.Height
    try { [Drawing.Graphics]::FromImage($picture).CopyFromScreen($area.Location, [Drawing.Point]::Empty, $area.Size)
          $picture.Save("$Log.$typed.png") } catch { Say "no picture: $_" }
    if ([Win]::GetForegroundWindow() -ne $handle) { Say 'the window did not take the focus; nothing was typed'; continue }
    [Windows.Forms.SendKeys]::SendWait($env:TRIAL_TYPES + '{ENTER}')
    $typed++; Say "typed $typed"
    $closing = (Get-Date).AddSeconds(5)
    while ([Win]::IsWindow($handle) -and (Get-Date) -lt $closing) { Start-Sleep -Milliseconds 30 }
    if ([Win]::IsWindow($handle)) { Say 'the window stayed open after Enter' }
  }
}
Say 'end'
"""


class Person:
    """A program that operates the screen: for as long as the block runs, it types `words` into each passphrase window that
    opens, at most `times`. `said` is what it saw."""

    def __init__(self, trial, words, times, seconds=150):
        self.trial, self.words, self.times, self.seconds, self.said, self.going = trial, words, times, seconds, [], True
        self.place = trial.log / "person-{}".format(time.monotonic_ns())

    @property
    def saw(self):
        return any(line.startswith("window:") and re.search("(?i)askpass|passphrase|openssh|zenity", line) for line in self.said)

    @property
    def typed(self):
        return sum(line.startswith("typed") for line in self.said)

    def __enter__(self):
        if WINDOWS:
            script = self.place.with_suffix(".ps1")
            script.write_text(WINDOWS_PERSON, encoding="utf-8-sig")
            env = {key: value for key, value in os.environ.items() if key.upper() != "PSMODULEPATH"}  # PowerShell 7's own
            self.proc = subprocess.Popen(["powershell", "-NoProfile", "-STA", "-ExecutionPolicy", "Bypass", "-File", str(script),
                                          "-Log", str(self.place), "-Times", str(self.times), "-Seconds", str(self.seconds)],
                                         env=dict(env, TRIAL_TYPES=self.words), stdin=subprocess.DEVNULL,
                                         stdout=open(str(self.place) + ".out", "wb"), stderr=subprocess.STDOUT)
            until = time.monotonic() + 60
            while not self.place.exists():
                if self.proc.poll() is not None or time.monotonic() > until:
                    raise RuntimeError("the program that plays the person did not start: " + pathlib.Path(
                        str(self.place) + ".out").read_bytes().decode("utf-8", "replace"))
                time.sleep(0.1)
        else:
            self.known = self.windows()
            self.thread = threading.Thread(target=self.watch, daemon=True)
            self.thread.start()
        return self

    def __exit__(self, *_):
        self.going = False
        if WINDOWS:
            self.proc.kill()
            self.proc.wait()
            self.said = self.place.read_text(encoding="utf-8").splitlines()
        else:
            self.thread.join(15)
        self.trial.write("[the person's program]\n" + "\n".join(self.said))

    @staticmethod
    def tool(*words):
        done = subprocess.run(["xdotool", *words], capture_output=True, text=True, timeout=20)
        return done.stdout.split() if words[0] == "search" else done.stdout.strip()

    def windows(self):
        return set(self.tool("search", "--onlyvisible", "--name", ".+"))

    @staticmethod
    def askers():
        """{pid: command} of the programs that ask for a passphrase now. A window's number may come again, a pid does not."""
        found = {}
        for path in pathlib.Path("/proc").glob("[0-9]*/cmdline"):
            with contextlib.suppress(OSError):
                line = path.read_bytes().replace(b"\0", b" ").decode("utf-8", "replace").strip()
                if ("askpass" in line or re.match(r"\S*zenity .*--hide-text", line)) and "os_trial" not in line:
                    found[path.parent.name] = line
        return found

    def watch(self):
        try:
            done, until = set(), time.monotonic() + self.seconds
            while self.going and self.typed < self.times and time.monotonic() < until:
                time.sleep(0.05)
                askers, windows = {pid: line for pid, line in self.askers().items() if pid not in done}, self.windows() - self.known
                if not askers or not windows:
                    continue
                time.sleep(0.7)  # drawn, and its keyboard taken
                for one in sorted(self.windows() - self.known):
                    self.said.append("window: '{}' of {}".format(self.tool("getwindowname", one), "; ".join(askers.values())))
                self.tool("type", "--clearmodifiers", "--delay", "40", self.words)
                self.tool("key", "Return")
                self.said.append("typed {}".format(self.typed + 1))
                done |= set(askers)
                closing = time.monotonic() + 5
                while set(askers) & set(self.askers()) and time.monotonic() < closing:
                    time.sleep(0.02)
                if set(askers) & set(self.askers()):
                    self.said.append("the window stayed open after Enter")
        except Exception as exc:
            self.said.append("{}: {}".format(type(exc).__name__, exc))


def seen(person):
    return "\n(the screen: {})".format("; ".join(person.said) or "no window opened")


def make_a_key(talk, path):
    """From the question that `setup passphrase-key` prepares, through the click, to the key: (Person, what was shown, whether
    the key is there). The passphrase is typed twice, into the window."""
    line, call = talk.gate("setup passphrase-key --language en")
    verdict, why = talk.before("Bash", {"command": line})
    if verdict == "deny":
        raise Failed("`{}` was refused: {}".format(line, why))
    done = call()
    review = prepared(done)
    if not review:
        raise Failed("`{}` ended with exit {}: {}".format(line, done.code, done.text))
    talk.answer(review)
    line, call = talk.gate("setup " + review["reviewId"])
    with Person(talk.user.trial, RIGHT, 2) as person:
        verdict, why = talk.before("Bash", {"command": line})  # the hook of this call starts the change
        if verdict == "deny":
            raise Failed("`{}` was refused after the click: {}".format(line, why))
        done = call()
        while done.code == 3:  # it waits on, and says so
            done = call()
    return person, done.text, done.code == 0 and path.exists() and pathlib.Path(str(path) + ".pub").exists()


def signing_project(user, edition, key):
    """A project that publishes an edition as DDL does: its branch `public` holds a version whose list names the new key, and the
    next one, built and not signed. Returns (project, first version, built version)."""
    top = ddl_project(user, "edition")
    first = edition.version([key], name="p1")
    built = edition.version([key], first, name="p2")
    edition.publish(built)
    fixture_git(top, "fetch", "-q", file_url(edition.top), "+refs/heads/main:refs/heads/public")
    (top / ".public-edition").mkdir()
    (top / ".public-edition" / "edition.json").write_text(json.dumps({
        "remote": "public-edition", "branch": "public", "target_branch": "main",
        "author": {"name": "DDL trial", "email": "trial@example.invalid"},
        "passphrase_key": "~/.config/ddl/signing/ddl-release-passphrase"}), encoding="utf-8")
    return top, first, built


def sign(talk, words, signs):
    top = talk.project
    before = fixture_git(top, "rev-parse", "public")
    line, call = talk.gate("release --sign --passphrase --language en")
    verdict, why = talk.before("Bash", {"command": line})
    if verdict == "deny":
        raise Failed("`{}` was refused: {}".format(line, why))
    with Person(talk.user.trial, words, 1) as person:
        done = call()
    after = fixture_git(top, "rev-parse", "public")
    if not person.typed:
        raise Failed("nothing could be typed: {}{}".format(done.text, seen(person)))
    if signs and (done.code != 0 or after == before):
        raise Failed("the right passphrase signed nothing (exit {}): {}{}".format(done.code, done.text, seen(person)))
    if not signs and (after != before or done.code == 0):
        raise Failed("a wrong passphrase was not refused (exit {}): {}".format(done.code, done.text))
    if not signs and "passphrase was wrong" not in done.text:
        raise Failed("refused with other words: {}{}".format(done.text, seen(person)))
    return after


# --- the whole ----------------------------------------------------------------------------------

def facts(trial, user):
    for line in ("git --version", "git --exec-path", "git config --get core.autocrlf || echo 'core.autocrlf: not set'",
                 "command -v python3 && python3 --version", "command -v ssh-keygen", "command -v ssh-askpass || echo 'no ssh-askpass'"):
        done = user.bash(line)
        trial.note("`{}`: {}".format(line.split(" ||")[0], done.text))


def run_doctor(trial, edition, work, limit):
    step = "1 doctor passes"
    if MAC and not ON_RUNNER:
        return trial.skip(step, "heavy (every rule check and the gate's reading tests); it is the runners' job")
    key = edition.key("doctor")
    edition.publish(edition.version([key], key=key))  # signed, as what a person clones is
    user = User(trial, work, "home-doctor")
    if trial.step("1 install, for doctor", install, user, edition):
        # As the clone of a person names it: by that address doctor knows a published version, and does not check every
        # rule of the gate again. Nothing in doctor's run fetches from there.
        user.expect("git -C DDL remote set-url origin " + PUBLIC)
        trial.step(step, doctor, user, limit)


def run_trial(trial, edition, work, out):
    first, second, stranger = edition.key("first"), edition.key("second"), edition.key("stranger")
    versions = {"v1": edition.version([first])}
    edition.publish(versions["v1"])
    user = User(trial, work, "home")
    facts(trial, user)

    # 1
    if not trial.step("1 install from a clone of the public edition", install, user, edition):
        # One failure must not hide what lies behind it: once more with line ends kept, which a person would not know of.
        user = User(trial, work, "home-again")
        if not trial.step("1 install once more, from a clone whose line ends Git left alone", install, user, edition, "-c",
                          "core.autocrlf=false"):
            return
    plain = None
    if WINDOWS:
        trial.step("1 install where Python came from python.org's full installer (python.exe, no python3)", install_python_org,
                   User(trial, work, "home-python-org"), edition, work)
        if ON_RUNNER:
            plain = ordinary(trial, work)
            if not trial.step("1 install as an ordinary user (no administrator, Developer Mode off)", install, plain,
                              edition):
                plain = None

    # 2
    project, talks = ddl_project(user, "project"), {}
    for host, label in (("claude", "Claude"), ("codex", "Codex")):
        talk = Conversation(user, host, project, "trial-" + host)
        said = trial.step("2 {}: the hook at a conversation's start".format(label), talk.start)
        if said:
            talks[host] = talk
            trial.note("{} is told: {}".format(label, one_line(said, 160)))
        trial.step("2 {}: from a question to the record of its approval".format(label), approve_a_commit, talk)

    # 3
    talk = talks.get("claude")
    versions["v2"] = edition.version([first], versions["v1"], first)
    versions["v3"] = edition.version([first], versions["v2"], first)
    versions["v4"] = edition.version([first], versions["v3"], first)
    versions["v5"] = edition.version([first, second], versions["v4"], first)
    versions["v6"] = edition.version([first, second], versions["v5"], second)
    bundle_updates(edition, versions, out)
    trial.step("3 a signed update is taken in", update, user, edition, versions["v2"])
    if plain and trial.step("3 a signed update is taken in by the ordinary user", update, plain, edition,
                            versions["v2"]):
        theirs = ddl_project(plain, "project")
        for host in ("claude", "codex"):
            trial.step("3 {}: the hook at a conversation's start, for the ordinary user".format(host.capitalize()),
                       Conversation(plain, host, theirs, "trial-ordinary-" + host).start)
    trial.step("3 an update after one that was skipped is taken in", update, user, edition, versions["v3"], versions["v4"])
    trial.step("3 the update that adds a second key is taken in", update, user, edition, versions["v5"])
    trial.step("3 the next one, signed by the second key, is taken in", update, user, edition, versions["v6"])
    edition.publish(versions["v1"])
    late = User(trial, work, "home-late")
    if trial.step("3 install the first version, for a jump past all of them", install, late, edition, "-c", "core.autocrlf=false"):
        trial.step("3 from the first version straight past the change of keys", update, late, edition, versions["v6"])
    trial.step("3 an unsigned update is refused, and the installed version works on", refuse, user, edition,
               edition.version([first, second], user.head(), name="unsigned"), talk)
    trial.step("3 an update signed by an unlisted key is refused, and the installed version works on", refuse, user, edition,
               edition.version([first, second, stranger], user.head(), stranger, name="stranger"), talk)
    ends = edition.version([], user.head(), first, name="ends")
    if trial.step("3 the last signed version, whose list holds no key, is taken in", update, user, edition, ends):
        bare = edition.version([], ends, name="bare")
        trial.step("3 after it an update without a signature is taken in", update, user, edition, bare)
        trial.step("3 and `git pull` takes in the next one", pull, user, edition, edition.version([], bare, name="pulled"))

    # 4
    if MAC:
        return trial.skip("4 the key, the wrong and the right passphrase", "typed into the real window by a program on Windows and "
                          "Ubuntu only; on this Mac no window is opened")
    key = user.home / ".config" / "ddl" / "signing" / "ddl-release-passphrase"
    held = {}

    def opens(name):
        talk = Conversation(user, "claude", project, name)
        talk.start()
        held["person"], held["text"], held["made"] = make_a_key(talk, key)
        if not held["person"].saw:
            raise Failed(held["text"] + seen(held["person"]))

    def makes():
        if not held["made"] or held["person"].typed != 2:
            raise Failed(held.get("text", "") + seen(held["person"]))
    window = trial.step("4 a window for the passphrase opens on this system as it is", opens, "trial-key")
    made = trial.step("4 a key is made with the passphrase typed twice", makes) if window else None
    if not made:
        trial.note("the key is made by this trial instead, so that signing can still be tried")
        for path in (key, pathlib.Path(str(key) + ".pub")):
            path.unlink(missing_ok=True)
        key.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", RIGHT, "-C", "trial", "-f", str(key)], check=True)
    top, start, _ = signing_project(user, edition, key)
    talk = Conversation(user, "claude", top, "trial-sign")
    trial.step("4 a wrong passphrase signs nothing", sign, talk, WRONG, False)
    signed = trial.step("4 the right passphrase signs the update", sign, talk, RIGHT, True)

    # 5, the half made here
    if signed:
        fixture_git(edition.top, "fetch", "-q", file_url(top), "+refs/heads/public:refs/heads/main")
        bundle(edition, "passphrase", start, signed, out)


# --- check 5: signatures made on another system -------------------------------------------------

def bundle(edition, name, start, tip, out):
    """<out>/<name>.bundle: the versions from `start` to `tip`; <out>/<name>.json names both."""
    fixture_git(edition.top, "update-ref", "refs/trial/signed-" + name, tip)
    fixture_git(edition.top, "bundle", "create", str(pathlib.Path(out).resolve() / (name + ".bundle")), "refs/trial/signed-" + name)
    (pathlib.Path(out) / (name + ".json")).write_text(json.dumps({"system": SYSTEM, "start": start, "tip": tip}) + "\n",
                                                      encoding="utf-8")


def bundle_updates(edition, versions, out):
    bundle(edition, "updates", versions["v1"], versions["v6"], out)


SIGNED_BY = {"updates": "the updates Git signed", "passphrase": "the update signed with a typed passphrase"}


def verify(trial, folders, work):
    for number, folder in enumerate(pathlib.Path(one).resolve() for one in folders):
        name = None
        for name, words in SIGNED_BY.items():
            path = folder / (name + ".json")
            if not path.is_file():
                trial.step("5 {}, made in {}".format(words, folder.name), nothing_to_check, path)
                continue
            made = json.loads(path.read_text(encoding="utf-8"))
            place = pathlib.Path(work) / "{}-{}".format(number, name)
            edition = Edition(trial, None, place)
            fixture_git(edition.top, "fetch", "-q", str(folder / (name + ".bundle")), "+refs/trial/*:refs/trial/*")
            edition.publish(made["start"])
            user = User(trial, place, "home")
            label = "5 {}, made on {}, are taken in on {}" if name == "updates" else "5 {}, made on {}, is taken in on {}"
            if trial.step("5 install the version before {}, made on {}".format(words, made["system"]), install, user, edition, "-c",
                          "core.autocrlf=false"):
                trial.step(label.format(words, made["system"], SYSTEM), update, user, edition, made["tip"])


def nothing_to_check(path):
    raise Failed("there is no {}: that system made no such signature".format(path.name))


def on_github(what):
    """Go through one part on a machine of GitHub's (.github/workflows/os-trial.yml calls nothing else, so that what a
    trial needs is changed here): `trial` and `doctor` leave their results in out/, another word is the folder of
    another system's results to verify. On Ubuntu the trial gets a screen, its fonts, the desktop's zenity and somebody to
    type; what DDL itself lacks is not installed."""
    words = [sys.executable, os.path.abspath(__file__)]
    work = os.path.join(os.environ["RUNNER_TEMP"], "ddl-trial")
    if what not in ("trial", "doctor"):
        return subprocess.run(words + ["verify", what, "--work", work]).returncode
    if LINUX and what == "trial":
        subprocess.run(["sudo", "apt-get", "update", "-q"], check=True)
        subprocess.run(["sudo", "apt-get", "install", "-y", "-q", "xvfb", "xauth", "xfonts-base", "xdotool",
                        "zenity"], check=True)
        words = ["xvfb-run", "-a"] + words
    return subprocess.run(words + ["run", "--source", ".", "--work", work, "--out", "out", "--part", what]).returncode


WORKFLOW = "os-trial.yml"
RUN_MINUTES = 45  # two jobs behind each other, each cut off after 20, and the wait for a machine


def told(*words):
    done = subprocess.run(words, capture_output=True, encoding="utf-8", errors="replace")
    if done.returncode:
        raise Failed("`{}` ended with exit {}: {}".format(shlex.join(words), done.returncode, one_line(done.stderr)))
    return done.stdout.strip()


def said_on_github():
    """The newest run on GitHub of what HEAD holds, whatever commit it was pushed as; none yet: one of `main`, which must
    hold the same. Waits for its end. 0 when every job passed; else each step that failed, in its own words."""
    def tree(commit):
        done = subprocess.run(["git", "rev-parse", "--verify", "--quiet", commit + "^{tree}"], capture_output=True, text=True)
        return done.stdout.strip() or None  # a commit this clone does not have is another content

    def newest():
        runs = json.loads(told("gh", "run", "list", "--workflow", WORKFLOW, "--limit", "50", "--json",
                               "databaseId,headSha,status,conclusion"))
        return next((one for one in runs if one["conclusion"] != "cancelled" and tree(one["headSha"]) == mine), None)
    mine, until = tree("HEAD"), time.monotonic() + RUN_MINUTES * 60
    run = newest()
    if not run:
        told("git", "fetch", "-q", "origin", "main")
        if tree("FETCH_HEAD") != mine:
            raise Failed("GitHub has not run this content, and its `main` holds another: merge or push first")
        told("gh", "workflow", "run", WORKFLOW, "--ref", "main")
        print("started on GitHub; it takes about 10 minutes", flush=True)
    while not run or run["status"] != "completed":
        if time.monotonic() > until:
            raise Failed("no end after {} minutes".format(RUN_MINUTES))
        time.sleep(20)
        run = newest()
    found = json.loads(told("gh", "run", "view", str(run["databaseId"]), "--json", "url,jobs"))
    for job in found["jobs"]:
        print("{} {}".format("PASS" if job["conclusion"] == "success" else "FAIL", job["name"]))
        if job["conclusion"] != "success":
            log = subprocess.run(["gh", "run", "view", "--job", str(job["databaseId"]), "--log"], capture_output=True,
                                 encoding="utf-8", errors="replace").stdout
            print("\n".join("  " + line for line in re.findall(r"\bFAIL .*", log)))
    print(found["url"])
    good = run["conclusion"] == "success" and found["jobs"]
    print("SYSTEMS_OK" if good else "SYSTEMS_FAILED")
    return 0 if good else 1


def main(argv):
    if argv[:1] == ["ci"] and len(argv) == 2:
        return on_github(argv[1])
    if argv == ["github"]:
        try:
            return said_on_github()
        except Failed as exc:
            print("SYSTEMS_FAILED: {}".format(exc))
            return 1
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("what", choices=["run", "verify"])
    parser.add_argument("folders", nargs="*", help="verify: what `run` left in --out on another system")
    parser.add_argument("--source", default=".", help="run: the checkout of DDL's source")
    parser.add_argument("--work", required=True, help="a folder of this trial's own, empty or not there yet")
    parser.add_argument("--out", help="run: what the other systems check, and the logs")
    parser.add_argument("--part", choices=["all", "trial", "doctor"], default="all")
    parser.add_argument("--doctor-seconds", type=int, default=1080)
    args = parser.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    work = pathlib.Path(args.work).resolve()
    if work.exists() and any(work.iterdir()):
        parser.error("--work is not empty")
    if args.what == "verify" and not args.folders or args.what == "run" and not args.out:
        parser.error("run needs --out; verify needs a folder")
    work.mkdir(parents=True, exist_ok=True)
    trial = Trial(args.out or work / "out")
    if args.what == "verify":
        verify(trial, args.folders, work)
        return trial.end()
    edition = Edition(trial, pathlib.Path(args.source).resolve(), work)
    if args.part != "doctor":
        run_trial(trial, edition, work, args.out)
    if args.part != "trial":
        run_doctor(trial, edition, work, args.doctor_seconds)
    return trial.end()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
