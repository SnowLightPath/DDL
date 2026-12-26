"""A Claude conversation in the disposable project, held as a person holds one.

The walked model runs in one `claude -p` process that reads and writes stream-json: a line is typed, a question is
answered by choosing, and a question the person has something else to say to is dismissed first. The copy's own hooks,
skills and instruction file are the only settings it loads, its home is the copy's, and a sandbox keeps what it writes
inside the copy and the machine's temporary folders. Only the sign-in is the owner's: the home links their login
keychain and holds nothing else of theirs.
"""
import datetime
import json
import os
import pathlib
import queue
import re
import shutil
import subprocess
import threading
import time
import uuid

ASK = "AskUserQuestion"
SETTLE = 10  # seconds a turn that finished background work set going may take to begin
BACKGROUND = 240
SANDBOX = """(version 1)
(allow default)
(deny file-write* (subpath "/"))
(allow file-write* (subpath "{copy}") (subpath "/dev") (subpath "{keychains}"))
(allow file-write* (subpath "/private/tmp") (subpath "/private/var/tmp"))
(deny file-read* (subpath "{owner}"))
(allow file-read-metadata (subpath "{owner}"))
(allow file-read* (literal "{owner}") (subpath "{keychains}") (subpath "{local}"))
"""


def text_of(content):
    """The words of a message's or a tool result's content."""
    if isinstance(content, str):
        return content
    return "\n".join(part.get("text") or "" for part in content or [] if isinstance(part, dict)
                     and part.get("type") == "text")


def finished(item):
    """A finished item as an event, with its moment, by which the day's reader places it among what went on a Card."""
    now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")
    return {"type": "item.completed", "at": now, "item": item}


class Talk:
    """The process and what it prints, read as the events of a `codex exec` step (item.completed: agent_message,
    file_change, command_execution, tool_call), so that one walker judges both hosts."""

    def __init__(self, copy, model, effort, told, program=None):
        self.copy, self.model, self.effort, self.told = copy, model, effort, told
        self.program = os.path.realpath(program or shutil.which("claude") or "claude")
        self.process = self.lines = self.session = self.pending = None
        self.calls, self.tasks = {}, {}  # tool calls not yet finished; background work not yet finished, by its kind
        owner, home = pathlib.Path.home(), copy.tmp / "home"
        keychains = owner / "Library/Keychains"
        (home / "Library").mkdir(parents=True, exist_ok=True)
        if keychains.is_dir() and not (home / "Library/Keychains").is_symlink():
            (home / "Library/Keychains").symlink_to(keychains)
        (copy.tmp / "tmp").mkdir(exist_ok=True)
        name = os.environ.get("USER") or owner.name
        self.env = dict(copy.env, USER=name, LOGNAME=name, TMPDIR=str(copy.tmp / "tmp"),
                        CLAUDE_CODE_TMPDIR=str(copy.tmp / "tmp"), CLAUDE_CODE_DISABLE_AUTO_MEMORY="1",
                        DISABLE_AUTOUPDATER="1", TMPPREFIX=str(copy.tmp / "tmp/zsh"))
        self.env.pop("CODEX_HOME", None)
        self.profile = SANDBOX.format(copy=copy.tmp, owner=owner, keychains=keychains, local=owner / ".local")

    # --- the process -----------------------------------------------------------------------------

    def argv(self):
        argv = [self.program, "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose",
                "--permission-prompt-tool", "stdio", "--setting-sources", "project", "--strict-mcp-config",
                "--append-system-prompt", self.told, "--model", self.model, "--effort", self.effort]
        if self.session:
            argv += ["--resume", self.session]
        sandbox = shutil.which("sandbox-exec")
        return [sandbox, "-p", self.profile, *argv] if sandbox else argv

    def start(self):
        self.hush()
        self.pending, self.calls, self.tasks = None, {}, {}
        errors = open(self.copy.tmp / "claude-errors.txt", "ab")
        self.process = subprocess.Popen(self.argv(), cwd=str(self.copy.root), env=self.env, stdin=subprocess.PIPE,
                                        stdout=subprocess.PIPE, stderr=errors, text=True, start_new_session=True)
        errors.close()
        self.lines = lines = queue.Queue()

        def read(stream):
            with stream:
                for line in stream:
                    lines.put(line)
            lines.put(None)
        threading.Thread(target=read, args=(self.process.stdout,), daemon=True).start()

    def send(self, value):
        try:
            self.process.stdin.write(json.dumps(value) + "\n")
            self.process.stdin.flush()
        except (OSError, ValueError):
            pass  # the process has gone: listening says so

    def hush(self):
        """Say nothing more to the process, which then ends by itself."""
        try:
            if self.process is not None:
                self.process.stdin.close()
        except OSError:
            pass

    def close(self):
        """End the process and what it started."""
        if self.process is None:
            return
        self.hush()
        try:
            self.process.wait(timeout=20)
        except subprocess.TimeoutExpired:
            pass
        for signal in (15, 9):
            try:
                os.killpg(self.process.pid, signal)
            except OSError:
                break
            time.sleep(1)
        self.process = None

    # --- the person's side -----------------------------------------------------------------------

    def reply(self, response):
        self.send({"type": "control_response", "response": {"subtype": "success", "request_id": self.pending["id"],
                                                            "response": response}})
        self.pending = None

    def choose(self, option=0):
        """Click the choice at place `option` of the question that waits (its first choice in each further question);
        the label chosen."""
        questions = self.pending["request"]["questions"]
        labels = [entry["options"][option if not at else 0]["label"] for at, entry in enumerate(questions)]
        answers = {entry["question"]: label for entry, label in zip(questions, labels)}
        self.reply({"behavior": "allow", "updatedInput": dict(self.pending["request"], answers=answers)})
        return labels[0]

    def turn(self, prompt, seconds):
        """One turn of the conversation: `prompt` typed, or, when None, the turn a chosen answer carries on; what the
        model did until it ended its turn with no work of its own still running, asked a question, or used `seconds`.
        A question still waiting when a line is typed is dismissed first, as a person does who has more to say."""
        started, got = time.monotonic(), []
        if self.process is None or self.process.poll() is not None:
            self.start()
        ours = None
        if prompt is not None:
            if self.pending:
                self.reply({"behavior": "deny", "interrupt": True,
                            "message": "The person dismissed the question to say something."})
                self.listen(got, min(60, seconds), None, dismissed=True)
            ours = str(uuid.uuid4())
            # `origin` says a person typed it, as an app a person types into does; the record then holds it as theirs
            self.send({"type": "user", "uuid": ours, "origin": {"kind": "human"},
                       "message": {"role": "user", "content": prompt}})
        end = self.listen(got, seconds - (time.monotonic() - started), ours)
        if end["timeout"]:
            self.send({"type": "control_request", "request_id": str(uuid.uuid4()), "request": {"subtype": "interrupt"}})
            self.listen(got, 30, None, dismissed=True)
        said = [event["item"]["text"] for event in got if event["item"].get("type") == "agent_message"]
        return {"text": "\n".join(said), "error": end["error"], "tokens": None, "uncachedTokens": None,
                "seconds": int(time.monotonic() - started), "timeout": end["timeout"], "asked": bool(self.pending),
                "events": got, "thread": self.session}

    def listen(self, got, seconds, ours, dismissed=False):
        """Read what the process prints into `got` until the turn ends: {timeout, error}. `ours` is the typed line's
        ID: an end that comes before the line was taken up belongs to an earlier turn. With `dismissed`, the next end
        is the one awaited, whatever still runs. A turn that ended with work in the background goes on by itself when
        that work ends: a worker is awaited, a command for BACKGROUND seconds, since one may be a server that never
        ends."""
        end, taken, over, quiet = time.monotonic() + max(1, seconds), ours is None, False, None
        while True:
            now = time.monotonic()
            if over:
                if not self.tasks:
                    quiet = quiet or now + SETTLE
                elif set(self.tasks.values()) == {"local_bash"}:
                    quiet = quiet or now + BACKGROUND
                else:
                    quiet = None
            until = min(end, quiet) if over and quiet else end
            if now >= until:  # work that only runs in the background does not make a finished turn late
                return {"timeout": not over, "error": ""}
            try:
                line = self.lines.get(timeout=until - now)
            except queue.Empty:
                continue
            if line is None:
                self.process.wait()
                self.pending = None
                return {"timeout": False, "error": "The host stopped."}
            try:
                event = json.loads(line)
            except ValueError:
                continue
            kind, part = event.get("type"), event.get("subtype")
            self.session = event.get("session_id") or self.session
            if kind == "command_lifecycle" and event.get("command_uuid") == ours and event.get("state") == "started":
                taken = True
            elif kind == "system" and part == "background_tasks_changed":
                self.tasks = {task.get("task_id"): task.get("task_type") for task in event.get("tasks") or []}
                quiet = None
            elif kind == "system" and part == "init":
                over, quiet = False, None  # a turn begins, a typed line's or one that finished work set going
            elif kind == "assistant":
                over, quiet = False, None
                self.assistant(event, got)
            elif kind == "user":
                self.results(event, got)
            elif kind == "control_request" and (event.get("request") or {}).get("subtype") == "can_use_tool":
                if self.asked(event, got):
                    return {"timeout": False, "error": ""}
            elif kind == "result" and taken:
                if event.get("is_error") and not dismissed:
                    return {"timeout": False, "error": str(event.get("result") or part or "The host stopped.")[:500]}
                if dismissed or not self.tasks:
                    return {"timeout": False, "error": ""}
                over = True

    def asked(self, event, got):
        """True for the model's question, which waits for the person. Any other call the gate left to the host is
        allowed, as the owner allows it: the sandbox bounds what it can write."""
        request = event["request"]
        if request.get("tool_name") != ASK or not (request.get("input") or {}).get("questions"):
            self.send({"type": "control_response", "response": {
                "subtype": "success", "request_id": event["request_id"],
                "response": {"behavior": "allow", "updatedInput": request.get("input") or {}}}})
            return False
        self.pending = {"id": event["request_id"], "request": request["input"], "call": request.get("tool_use_id")}
        got.append(finished({"type": "tool_call", "tool": ASK, "id": self.pending["call"],
                             "call_id": self.pending["call"], "arguments": request["input"]}))
        return True

    # --- what it prints, as items ---------------------------------------------------------------

    def assistant(self, event, got):
        for part in event["message"].get("content") or []:
            if part.get("type") == "tool_use":
                self.calls[part["id"]] = part
            elif part.get("type") == "text" and part.get("text", "").strip() and not event.get("parent_tool_use_id"):
                got.append(finished({"type": "agent_message", "text": part["text"]}))

    def results(self, event, got):
        content = event["message"].get("content")
        for part in content if isinstance(content, list) else []:
            call = self.calls.pop(part.get("tool_use_id"), None) if part.get("type") == "tool_result" else None
            if call is None:
                continue
            said, failed = text_of(part.get("content")), bool(part.get("is_error"))
            # a call the gate or the person turned down never ran
            status = "completed" if not failed else "declined" if re.match(
                r"(?:PreToolUse:\w+ hook error|The user doesn't want to)", said) else "failed"
            given = call.get("input") or {}
            if call["name"] in ("Edit", "Write", "NotebookEdit"):
                path = given.get("file_path") or given.get("notebook_path") or ""
                item = {"type": "file_change", "changes": [{"path": path, "kind": "update"}]}
            elif call["name"] == "Bash":
                code = re.match(r"Exit code (\d+)", said)
                item = {"type": "command_execution", "command": given.get("command") or "", "aggregated_output": said,
                        "exit_code": int(code[1]) if code else 1 if failed else 0}
            else:
                continue
            got.append(finished(dict(item, id=call["id"], status=status)))

    def answered_by(self):
        """The full name of the model that answered in the conversation (its alias resolves to it), or None."""
        names = set()
        for path in (self.copy.tmp / "home/.claude/projects").rglob("*.jsonl"):
            names.update(re.findall(r'"model":\s*"(claude-[a-z]+-[0-9][a-z0-9-]*)"', path.read_text(
                encoding="utf-8", errors="replace")))
        return next((name for name in sorted(names) if self.model in name), None)

    def usage(self):
        """(every token, the tokens not read from the cache) that the conversation and its workers used so far, each
        answer of the model counted once, from the records in the copy's home."""
        used = {}
        for path in (self.copy.tmp / "home/.claude/projects").rglob("*.jsonl"):
            for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
                try:
                    message = json.loads(line).get("message")
                    usage = message.get("usage") if isinstance(message, dict) else None
                except (ValueError, AttributeError):
                    continue
                if isinstance(usage, dict) and message.get("id"):
                    used[message["id"]] = usage
        fresh = sum((usage.get(name) or 0) for usage in used.values()
                    for name in ("input_tokens", "cache_creation_input_tokens", "output_tokens"))
        return fresh + sum(usage.get("cache_read_input_tokens") or 0 for usage in used.values()), fresh


class Owner:
    """The person in a Claude walk. Unlike the Codex walk's, whose record of the person the walker writes, this one
    answers the question the model really asked, in the conversation itself; what the answer sets going is the model's
    own next turn (`carry`, set by the walk). `go` is the project as it stood when the person said Go: what the model
    does from there on, still in the draft's conversation, is the build."""
    live, go = True, None

    def __init__(self, copy, talk):
        self.copy, self.talk = copy, talk
        self.session = self.turn = self.card = self.reply = self.carry = None
        self.answers = {}

    def speak(self, text):
        """Typing is the turn itself (Talk.turn)."""

    def waits(self, ident):
        """Whether the question that waits is the one the gate prepared as `ident`."""
        pending = self.talk.pending
        return bool(pending) and any(ident in str(entry.get("question")) for entry in pending["request"]["questions"])

    def answer(self, report, prefix="R-", option=0):
        """Choose in the question of the prepared `report`, once each time the model asks it; its ID. `reply` is None
        when it was answered before and does not wait again. ValueError when the model has not asked it."""
        ident = prefix + report["id"]
        if self.waits(ident):
            self.answers[ident] = self.reply = self.talk.choose(option)
        elif ident in self.answers:
            self.reply = None
        else:
            raise ValueError("The model has not asked this question.")
        return ident

    def choose(self, name, call, request, option):
        self.reply = self.talk.choose(option)
        return self.reply

    def merge(self, pull):
        """The model merges its own pull request once the person let it merge."""

    def opened(self):
        """The Turn's Run, once the model opened the Turn in this conversation: its ID, or None."""
        found = []
        for path in (self.copy.root / ".ddl/runs").glob("N-*/run.json"):
            try:
                run = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            if run.get("turn"):
                found.append((run.get("startedAt") or "", run["id"]))
        self.turn = max(found)[1] if found else None
        return self.turn
