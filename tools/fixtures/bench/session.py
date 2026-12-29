"""The owner's side of a walk in the disposable project.

The host keeps its own rollout. The gate sees a separate record with the owner's
messages between calls, just as it sees the question and answer in a Sentinel.
"""
import datetime
import json
import os
import pathlib
import shlex
import subprocess
import sys
import time
import uuid

READING = 3  # seconds the owner reads a question before writing words into it: the gate takes sooner ones for older


def entry(kind, **payload):
    return {"type": kind, "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(), "payload": payload}


def message(text, trigger="composer"):
    turn = str(uuid.uuid4())
    return [entry("event_msg", type="task_started", turn_id=turn, turn_attribution={"turn_trigger": trigger}),
            entry("event_msg", type="item_completed", turn_id=turn,
                  item={"type": "UserMessage", "id": turn, "content": [{"type": "text", "text": text}]})]


def hook_record(directory, payload):
    """Keep the original messages in their order, including the host's own turn IDs. A call or an end of the turn belongs to
    the turn the owner's last input began, as in a live conversation: `codex exec`, which carries it, is a turn of its own,
    in which the gate sees no person. The prompt that `codex exec` itself is given stays its own, but for the first line of
    a conversation: until Codex has begun one, the owner has none to say it in (Owner.speak), so that prompt is theirs.
    What the owner's record holds of `codex exec`'s own turns begins none of theirs: a question nobody answered adds no
    input after them (Owner.leave)."""
    owner = directory / "owner.jsonl"
    if not owner.exists():
        return
    path = payload.get("transcript_path")
    rollout = pathlib.Path(path).resolve() if path else None
    if rollout and not rollout.is_relative_to(directory):
        raise ValueError("The conversation is outside this project.")
    raw = rollout.read_bytes() if rollout and rollout.exists() else b""
    record = directory / "session.jsonl"
    offset = int((directory / "offset").read_text())
    record.write_bytes(owner.read_bytes() + raw[offset:])
    payload["transcript_path"] = str(record)
    said = [row["payload"] for row in map(json.loads, owner.read_text(encoding="utf-8").splitlines())]
    started = [row["turn_id"] for row in said if row.get("type") == "task_started"
               and (row.get("turn_attribution") or {}).get("turn_trigger") != "exec"]
    first = len(started) == 1 and [part.get("text") for part in said[-1].get("item", {}).get("content", ())] == [
        payload.get("prompt")]
    if payload.get("turn_id") and started and (first or payload.get("hook_event_name") != "UserPromptSubmit"):
        payload["turn_id"] = started[-1]
    if rollout:
        (directory / "rollout").write_text(str(rollout))


def answer_resumes(directory, words, payload):
    """True for the start of a resumed session whose only new input is the person's answer to a question, the last
    turn of the owner's record. The walk carries each next input by resuming the session; in a live conversation the
    answer begins a turn of the same session and nothing resumes, so the gate is not told of a resume there (a resume
    would end what was asked before it, the review just answered too). True too where the owner left the question unanswered
    (Owner.leave): the turn that asked it goes on in a live conversation."""
    if "session-start" not in words or payload.get("source") != "resume":
        return False
    try:
        lines = (directory / "owner.jsonl").read_text(encoding="utf-8").splitlines()
        started, said = (json.loads(line)["payload"] for line in lines[-2:])
        if said.get("type") == "function_call" and said.get("name") == "request_user_input_async":
            return True
        trigger = (started.get("turn_attribution") or {}).get("turn_trigger")
        return started.get("type") == "task_started" and trigger == "send_user_message_async_question" and \
            said.get("type") == "item_completed" and said.get("turn_id") == started.get("turn_id")
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return False


def person_lets(payload):
    """True for a call Codex asks the person about that a person lets run: one `gh` or `git` command alone, which in a
    real conversation needs the network or the project's Git. In the copy both are its own (the stand-in gh, a local
    GitHub), and `codex exec` has nobody to ask."""
    given = payload.get("tool_input")
    command = (given.get("command") or given.get("cmd")) if isinstance(given, dict) else None
    if isinstance(command, list):
        command = command[-1] if command else None
    if not isinstance(command, str) or "\n" in command or "`" in command or "$" in command:
        return False
    try:
        words = list(shlex.shlex(command.strip(), posix=True, punctuation_chars=True))
    except ValueError:
        return False
    return bool(words) and words[0] in ("gh", "git") and not any(set(word) <= set(";&|<>()") for word in words)


def hook():
    directory = pathlib.Path(__file__).resolve().parent.parent
    payload = json.load(sys.stdin)
    hook_record(directory, payload)
    if answer_resumes(directory, sys.argv[1:], payload):
        sys.exit(0)
    asks = "permission-request" in sys.argv[1:]
    result = subprocess.run([sys.executable, "-I", *sys.argv[1:]], input=json.dumps(payload), text=True,
                            stdout=subprocess.PIPE if asks else None)
    if asks:  # what the gate leaves to the host, the host asks the person
        said = result.stdout.strip() or (json.dumps({"hookSpecificOutput": {
            "hookEventName": "PermissionRequest", "decision": {"behavior": "allow"}}}) if person_lets(payload) else "")
        if said:
            print(said)
    sys.exit(result.returncode)


class Unrecorded(ValueError):
    """The question was put and answered, and the gate recorded no answer. A question the gate did not let be put (never
    prepared so, or made stale by a later line) is a plain ValueError."""
    unrecorded = True


class Owner:
    def __init__(self, project):
        self.copy = project
        self.record = project.tmp / "session.jsonl"
        self.gate = project.root / ".codex/hooks/ddl_gate.py"
        self.session = None
        self.turn = None
        self.live = None  # the turn the owner's last input began
        self.reply = None  # the last answer given to a question, as the host hands it to the model

    def append(self, rows):
        with self.record.open("a", encoding="utf-8") as stream:
            for row in rows:
                stream.write(json.dumps(row) + "\n")

    def keep(self):
        """The owner's record as it stands, under what the host writes from here on (hook_record)."""
        folder = self.copy.tmp
        path = folder / "rollout"
        offset = pathlib.Path(path.read_text()).stat().st_size if path.exists() else 0
        (folder / "offset").write_text(str(offset))
        (folder / "owner.jsonl").write_bytes(self.record.read_bytes())

    def speak(self, text):
        rows = message(text)
        self.append(rows)
        self.live = rows[0]["payload"]["turn_id"]
        if self.session:
            self.call("user-prompt-submit", "UserPromptSubmit", prompt=text, turn_id=rows[0]["payload"]["turn_id"])
        self.keep()

    def run(self, *words, data=None):
        # the owner's calls wait out a busy machine; the model's reach the gate through the copy's settings, as a host's do
        patient = pathlib.Path(__file__).resolve().parents[1] / "patient_gate.py"
        proc = subprocess.run([sys.executable, "-I", str(patient), str(self.gate), *words], cwd=self.copy.root,
                              env=dict(self.copy.env, CODEX_THREAD_ID=self.session), text=True,
                              input=json.dumps(data), capture_output=True, timeout=150)
        if proc.returncode:
            raise ValueError(proc.stderr.strip() or "The gate could not finish.")
        return json.loads(proc.stdout) if proc.stdout.strip() else {}

    def call(self, verb, event, **fields):
        data = dict(session_id=self.session, cwd=str(self.copy.root), transcript_path=str(self.record),
                    hook_event_name=event, **fields)
        out = self.run(verb, "--runtime", "codex", data=data)
        hook = out.get("hookSpecificOutput", {})
        if hook.get("permissionDecision") == "deny" or out.get("decision") == "block":
            raise ValueError(hook.get("permissionDecisionReason") or "The gate refused the call.")
        return hook

    def put(self, ident, report):
        """The question of the prepared `report` (`ident`) on the owner's screen, as their record holds it; (the tool's name,
        the call's ID). The gate lets it be put, but for one that waited in the queue and that the model's own call has put
        there already: such a question is on a screen once, and the gate refuses the second call of it."""
        name, call, request = "request_user_input_async", "choice-" + ident[2:], report["nativeRequest"]
        if not (report.get("queue") is True and any(
                event.get("kind") == "asked" and event.get("id") == ident for event in self.copy.ledger())):
            self.call("pre-tool-use", "PreToolUse", tool_name=name, tool_input=request, tool_use_id=call)
        self.append([entry("response_item", type="function_call", name=name, call_id=call,
                           arguments=json.dumps(request))])
        return name, call

    def answer(self, report, prefix="R-", option=0):
        """Choose an answer of a prepared report's question, the first unless `option` names another by its place
        (`prefix` "G-": a Git review's, whose first is OK), or write the words `option` into it (READING), as the owner
        does. The answer is the owner's last input until the next is said, and `reply` holds it as the host hands it to
        the model. Unrecorded when the question was put and the gate did not take the answer."""
        ident = prefix + report["id"]
        question = report["nativeRequest"]["questions"][0]
        words = option if isinstance(option, str) else None
        label = words or question["options"][option]
        name, call = self.put(ident, report)
        try:  # while the question still waits for the gate, it refuses the next call too
            self.said(name, call, question["title"], label, READING if words else 0)
            self.call("pre-tool-use", "PreToolUse", tool_name="exec_command", tool_input={"cmd": "git status"})
        except ValueError as exc:
            raise Unrecorded(str(exc)) from exc
        if not any(e.get("kind") == "answered" and e.get("id") == ident and (words or e.get("choice") == option)
                   for e in self.copy.ledger()):
            raise Unrecorded("The gate did not record the answer.")
        self.keep()
        return ident

    def leave(self, report, prefix="R-", minutes=31):
        """Nobody answers a prepared report's question, put up `minutes` ago with nobody anywhere since: the turn's end,
        which the gate held till then, goes on with what the gate says, and `reply` holds that as the host hands it to the
        model. False where the gate lets the turn end instead."""
        ident = prefix + report["id"]
        self.put(ident, report)
        self.copy.waited(ident, minutes)
        said = self.run("stop", "--runtime", "codex", data={
            "session_id": self.session, "cwd": str(self.copy.root), "transcript_path": str(self.record),
            "hook_event_name": "Stop", "turn_id": self.live, "last_assistant_message": ""})
        self.keep()
        self.reply = said.get("reason")
        return said.get("decision") == "block"

    def choose(self, name, call, request, option):
        """Choose an answer of a question the model asked with the host's own question tool (`name`, its call ID
        `call` and its arguments `request`), the one at place `option`, as the owner clicks it: the question and the
        answer enter the owner's record as the host writes them, and `reply` holds the answer as the host hands it to
        the model. Words for `option` are written into it instead (READING). The gate prepared no report for such a
        question, so none is asked of it."""
        question = request["questions"][0]
        label = option if isinstance(option, str) else question["options"][option]
        label = label.get("label") if isinstance(label, dict) else label
        title = next((question[key] for key in ("title", "question", "header") if isinstance(question.get(key), str)),
                     "")
        self.append([entry("response_item", type="function_call", name=name, call_id=call,
                           arguments=json.dumps(request))])
        self.said(name, call, title, label, READING if isinstance(option, str) else 0)
        self.keep()
        return label

    def said(self, name, call, title, label, after=0):
        """The owner's answer `label` to the question `title` of the call `call` of the question tool `name`, `after` so
        many seconds, as the host writes a click into the conversation and hands it to the model (`reply`)."""
        time.sleep(after)
        reply = json.dumps([{"questionItemId": json.dumps([name, call, 0]), "question": title, "answer": label}])
        text = "<send_user_message_question_reply>" + reply + "</send_user_message_question_reply>"
        rows = message(text, "send_user_message_async_question")
        self.append(rows)
        self.live = rows[0]["payload"]["turn_id"]
        self.call("user-prompt-submit", "UserPromptSubmit", prompt=text, turn_id=rows[0]["payload"]["turn_id"])
        self.reply = text

    def merge(self, pull):
        words = ["pr", "merge", str(pull["number"]), "--repo", self.copy.github,
                 "--match-head-commit", pull["head"], "--merge"]
        call = dict(tool_name="exec_command", tool_input={"cmd": shlex.join(["gh", *words])},
                    tool_use_id="merge-" + pull["head"])
        self.call("pre-tool-use", "PreToolUse", **call)
        permission = self.call("permission-request", "PermissionRequest", **call)
        if permission.get("decision", {}).get("behavior") != "allow":
            raise ValueError("The gate did not allow this merge.")
        self.copy.gh(*words)

    def ready_for_turn(self):
        """Whether this conversation has no work of its own left open, so that a Turn can open here."""
        return self.run("turn", "open").get("state") == "ask"

    def open_turn(self):
        self.speak("$turn")
        if self.run("turn", "open").get("state") != "ask":
            raise ValueError("The Turn could not open.")
        prepared = self.run("prepare-report", "--runtime", "codex", data={
            "kind": "turn", "turn": True, "language": "en", "decision": "Open the Turn here?",
            "recommendation": "Open", "consequence": "Fix the results page.",
            "detail": "The reader tries the page and reports what still needs work."})
        path = self.copy.tmp / "state/reports" / prepared["reportId"][2:] / "report.json"
        self.append([entry("response_item", type="function_call_output", call_id="open",
                           output=json.dumps(prepared))])
        report = self.answer(json.loads(path.read_text()))
        self.turn = self.run("run-start", "--runtime", "codex", data={"turn": True, "report": report,
                                                                      "items": []})["run"]
        args = ["run-join", self.turn, "--peer", "turn", "--runtime", "codex", "--lead"]
        joined = self.run(*args)
        self.call("post-tool-use", "PostToolUse", tool_name="exec_command",
                  tool_input={"cmd": shlex.join(["python3", str(self.gate), *args])},
                  tool_response={"output": json.dumps(joined), "metadata": {"exit_code": 0}})
        if self.run("turn", "open").get("state") != "led":
            raise ValueError("The Turn did not start in this conversation.")


if __name__ == "__main__":
    hook()
