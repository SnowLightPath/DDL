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
import uuid


def entry(kind, **payload):
    return {"type": kind, "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(), "payload": payload}


def message(text, trigger="composer"):
    turn = str(uuid.uuid4())
    return [entry("event_msg", type="task_started", turn_id=turn, turn_attribution={"turn_trigger": trigger}),
            entry("event_msg", type="item_completed", turn_id=turn,
                  item={"type": "UserMessage", "id": turn, "content": [{"type": "text", "text": text}]})]


def hook_record(directory, payload):
    """Keep the original messages in their order, including the host's own turn IDs."""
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
    if rollout:
        (directory / "rollout").write_text(str(rollout))


def hook():
    directory = pathlib.Path(__file__).resolve().parent.parent
    payload = json.load(sys.stdin)
    hook_record(directory, payload)
    result = subprocess.run([sys.executable, "-I", *sys.argv[1:]], input=json.dumps(payload), text=True)
    sys.exit(result.returncode)


class Owner:
    def __init__(self, project):
        self.copy = project
        self.record = project.tmp / "session.jsonl"
        self.gate = project.root / ".codex/hooks/ddl_gate.py"
        self.session = None
        self.turn = None

    def append(self, rows):
        with self.record.open("a", encoding="utf-8") as stream:
            for row in rows:
                stream.write(json.dumps(row) + "\n")

    def speak(self, text):
        rows = message(text)
        self.append(rows)
        if self.session:
            self.call("user-prompt-submit", "UserPromptSubmit", prompt=text, turn_id=rows[0]["payload"]["turn_id"])
        folder = self.copy.tmp
        path = folder / "rollout"
        offset = pathlib.Path(path.read_text()).stat().st_size if path.exists() else 0
        (folder / "offset").write_text(str(offset))
        (folder / "owner.jsonl").write_bytes(self.record.read_bytes())

    def run(self, *words, data=None):
        proc = subprocess.run([sys.executable, "-I", str(self.gate), *words], cwd=self.copy.root,
                              env=dict(self.copy.env, CODEX_THREAD_ID=self.session), text=True,
                              input=json.dumps(data), capture_output=True, timeout=30)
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

    def answer(self, report, prefix="R-"):
        """Choose the first answer of a prepared report's question (`prefix` "G-": a Git review's) as the owner does."""
        ident = prefix + report["id"]
        request = report["nativeRequest"]
        question = request["questions"][0]
        label = question["options"][0]
        name, call = "request_user_input_async", "choice-" + report["id"]
        self.call("pre-tool-use", "PreToolUse", tool_name=name, tool_input=request, tool_use_id=call)
        self.append([entry("response_item", type="function_call", name=name, call_id=call,
                           arguments=json.dumps(request))])
        reply = json.dumps([{"questionItemId": json.dumps([name, call, 0]),
                             "question": question["title"], "answer": label}])
        text = "<send_user_message_question_reply>" + reply + "</send_user_message_question_reply>"
        rows = message(text, "send_user_message_async_question")
        self.append(rows)
        self.call("user-prompt-submit", "UserPromptSubmit", prompt=text, turn_id=rows[0]["payload"]["turn_id"])
        self.call("pre-tool-use", "PreToolUse", tool_name="exec_command", tool_input={"cmd": "git status"})
        if not any(e.get("kind") == "answered" and e.get("id") == ident and e.get("choice") == 0
                   for e in self.copy.ledger()):
            raise ValueError("The gate did not record the answer.")
        return ident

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

    def commit(self, review):
        """The one commit an answered Git review holds, run as the lead runs it once the owner says OK: only when the
        gate allows exactly that call."""
        words = ["git", "commit", "--cleanup=verbatim", "-m", review["operations"][0]["message"]]
        call = dict(tool_name="exec_command", tool_input={"cmd": shlex.join(words)},
                    tool_use_id="commit-" + review["id"])
        self.call("pre-tool-use", "PreToolUse", **call)
        permission = self.call("permission-request", "PermissionRequest", **call)
        if permission.get("decision", {}).get("behavior") != "allow":
            raise ValueError("The gate did not allow this commit.")
        self.copy.git(*words[1:])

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
