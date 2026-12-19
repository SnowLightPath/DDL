"""What every Sentinel walks on: a DDL project of its own in a temporary directory, and the real gate.

A Project is a DDL project (an instruction file with the protocol's marker, a notebook whose `## GitHub` names a
repository) in a Git repository with one commit on main, fetched from a bare origin. Its home, its gate state, its
grant store and its configuration all lie inside its temporary directory, so a walk never reads or writes this
machine's own. `gh` on its PATH is a stand-in that answers from JSON files the walk writes and records every call in
`bin/calls`; `codex` there is the other model's stand-in, which finds nothing when asked for an Impact review. The push
URL of origin names the GitHub repository, as the gate reads where a push goes, and `ssh` on the PATH is GitHub's
stand-in: it serves each `git@github.com:<owner>/<repo>.git` from the bare repository `github/<owner>/<repo>.git` in
the temporary directory (origin's own is one), so Git reaches no machine but this one.

The gate runs as the host runs it: the hook with the event's payload on stdin (`hook`, and `started` for a
conversation's start), or a subcommand (`gate`). A conversation record is written as Claude writes it (`transcript`, or
`kept` where Claude keeps it, with the entries `said`, `command`, `prepared`, `asked`, `answered`, `git_reviewed`,
`wrote`, `refused` and `delivered`). Another DDL project on the same machine sits beside the first (`beside`), as a
Watch reads it.
"""
import datetime
import json
import os
import pathlib
import shlex
import shutil
import subprocess
import sys
import tempfile

TOOLS = pathlib.Path(__file__).resolve().parents[2]
GATE = str(TOOLS / "ddl_gate.py")
SESSION = "owner-conversation"
QUESTION_ID = "report-question"
EVENTS = {"pre-tool-use": "PreToolUse", "post-tool-use": "PostToolUse"}

# The stand-in for gh: every call goes to bin/calls; `repo view <repo>`, `pr view <n>`, `issue view <n>` print
# bin/<repo|pr|issue>-<target>.json (`/` read as `_`) and `pr list`, `issue list` print bin/<pr|issue>-list.json,
# failing without the file; `issue create --repo <repo> …` prints the address of issue bin/issue-create.json holds in
# that repo; anything else prints nothing.
GH = """#!{python}
import pathlib, sys
here = pathlib.Path(__file__).resolve().parent
words = sys.argv[1:]
with open(here / "calls", "a", encoding="utf-8") as fh:
    fh.write(" ".join(words) + "\\n")
if words[:2] == ["issue", "create"] and "--repo" in words:
    number = (here / "issue-create.json").read_text(encoding="utf-8").strip()
    print("https://github.com/{{}}/issues/{{}}".format(words[words.index("--repo") + 1], number))
elif words[:1] in (["repo"], ["pr"], ["issue"]) and words[1:2] in (["view"], ["list"]):
    target = "list" if words[1] == "list" else words[2] if len(words) > 2 and not words[2].startswith("-") else ""
    answer = here / "{{}}-{{}}.json".format(words[0], target.replace("/", "_"))
    if not target or not answer.is_file():
        sys.exit(1)
    sys.stdout.write(answer.read_text(encoding="utf-8"))
"""

# The other model, asked for an Impact review (`codex exec … -o <answer file> … -`): it reads the prompt, answers that
# it found nothing and ends its turn.
CODEX = """#!{python}
import json, sys
words = sys.argv[1:]
sys.stdin.read()
with open(words[words.index("-o") + 1], "w", encoding="utf-8") as fh:
    fh.write(json.dumps({{"status": "answered", "reason": "", "findings": []}}))
print(json.dumps({{"type": "turn.completed"}}))
"""

# GitHub's Git, reached as `ssh git@github.com "git-upload-pack '<owner>/<repo>.git'"` (or git-receive-pack): the
# same program run on the bare repository github/<owner>/<repo>.git beside bin/.
SSH = """#!{python}
import os, pathlib, shlex, sys
here = pathlib.Path(__file__).resolve().parent
words = shlex.split(sys.argv[-1]) if len(sys.argv) > 2 else []
if len(words) != 2 or words[0] not in ("git-upload-pack", "git-receive-pack"):
    sys.exit(255)
os.execvp("git", ["git", words[0][len("git-"):], str(here.parent / "github" / words[1].strip("/"))])
"""

NOTEBOOK = """\
# App

## Experience

- The owner reads one morning brief and decides each pitch in it.
{turn}
## GitHub

- Repository: {github}
"""

TURN = """
## Turn

- Card: GitHub issues, {github}
- Field record: ~/Documents/App/runs/ (14 days)
- Delivery: `python3 tools/deliver.py`
- Rollback: `python3 tools/deliver.py --back`
- Turn gate: V1 (3 minutes)
- Background gate: V1 (10 minutes)
- Release gate: V1
- Release: v<n>; public edition, personal environment pin
- Labels: Queued=todo, Building=doing, Try=try, Field=field, Choose=choose, Away=away
- Sentinels: tests/sentinels/
- Mandate: src/**, design.md; 7 days

## Validation

```bash
# V1 core: the unit tests
python3 -m unittest
```
"""


def now_stamp():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def mandate(paths, commands, days=7):
    """A mandate as a plan or a proposal asks for it: edits under `paths`, the command classes `commands`, no
    machines, for `days` days."""
    expires = datetime.datetime.now(datetime.timezone.utc).astimezone() + datetime.timedelta(days=days)
    return {"paths": list(paths), "commands": list(commands), "machines": [], "handover": [],
            "budget": {"minutes": 360, "fixAttempts": 3}, "expires": expires.replace(microsecond=0).isoformat()}


def labels(prepared):
    """The answers a prepared question offers, in their order."""
    return [option["label"] for option in prepared["nativeRequest"]["questions"][0]["options"]]


# --- the entries of a conversation record, as Claude writes them ---------------------------------

def said(text):
    """What the owner typed."""
    return [{"type": "user", "isSidechain": False, "timestamp": now_stamp(),
             "message": {"role": "user", "content": text}, "origin": {"kind": "human"}, "turnOrigin": "human",
             "promptSource": "typed"}]


def command(name, args=""):
    """A slash command the owner typed, such as `/draft #12`."""
    text = "<command-message>{0}</command-message>\n<command-name>/{0}</command-name>\n" \
           "<command-args>{1}</command-args>".format(name, args)
    return said(text)


def prepared(out):
    """The conversation preparing a question with the gate, and the gate's answer `out`."""
    call = "python3 \"$HOME/.claude/hooks/ddl_gate.py\" prepare-report --runtime claude <<'JSON'\n{}\nJSON".format(
        json.dumps({"language": "ja"}))
    printed = json.dumps(out)
    return [{"type": "assistant", "message": {"role": "assistant", "content": [
                {"type": "thinking", "thinking": "+++DDL_REPORT\n\nThe pitch, summarized.", "signature": "walk"},
                {"type": "tool_use", "id": "prepare-call", "name": "Bash", "input": {"command": call}}]}},
            {"type": "user", "message": {"role": "user", "content": [
                {"type": "tool_result", "tool_use_id": "prepare-call", "content": printed}]},
             "toolUseResult": {"stdout": printed, "stderr": "", "interrupted": False, "isImage": False}}]


def asked(out):
    """The conversation asking the prepared question."""
    return [{"type": "assistant", "message": {"role": "assistant", "content": [
        {"type": "tool_use", "id": QUESTION_ID, "name": "AskUserQuestion", "input": out["nativeRequest"]}]}}]


def answered(out, label):
    """The owner choosing `label` in the asked question."""
    return [{"type": "user", "message": {"role": "user", "content": [
                {"type": "tool_result", "tool_use_id": QUESTION_ID, "content": "User has answered your questions."}]},
             "toolUseResult": {"questions": [], "answers": {out["question"]: label}, "annotations": {}},
             "permissionDecision": {"decision": "accept", "source": "user_temporary"}}]


def git_reviewed(review, label):
    """The conversation showing the prepared Git review `review`, asking its question, and the owner choosing
    `label`."""
    shown = "+++DDL_REPORT\nGit review {}\nReview detail: {}".format(review["reviewId"], review["report"])
    return [{"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": shown}]}},
            {"type": "assistant", "message": {"role": "assistant", "content": [
                {"type": "tool_use", "id": "git-review-call", "name": "AskUserQuestion",
                 "input": review["nativeRequest"]}]}},
            {"type": "user", "message": {"role": "user", "content": [
                {"type": "tool_result", "tool_use_id": "git-review-call",
                 "content": "User has answered your questions."}]},
             "toolUseResult": {"answers": {review["question"]["title"]: label}},
             "permissionDecision": {"decision": "accept", "source": "user_temporary"}}]


def wrote(text):
    """What the conversation wrote to the owner."""
    return [{"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": text}]}}]


def refused(command, reason, call="refused-call"):
    """The conversation running `command` in its shell (the call `call`) and the gate refusing it with `reason`."""
    return [{"type": "assistant", "message": {"role": "assistant", "content": [
                {"type": "tool_use", "id": call, "name": "Bash", "input": {"command": command}}]}},
            {"type": "user", "message": {"role": "user", "content": [
                {"type": "tool_result", "tool_use_id": call, "is_error": True, "content": reason}]}}]


def delivered(text):
    """What the gate's hook handed the conversation (`text`), as a host that shows it as a prompt of its own records
    it: a user entry that names no origin."""
    return [{"type": "user", "timestamp": now_stamp(), "message": {"role": "user", "content": text}}]


class Project:
    """A DDL project in a temporary directory whose notebook names `github` in `## GitHub` (gh reports it private
    with `private`), with a `## Turn` section when `turn`. `close` removes it all."""

    def __init__(self, private=True, github="owner/repo", turn=False):
        self.tmp = pathlib.Path(tempfile.mkdtemp(prefix="ddl-sentinel-")).resolve()
        self.root, self.bin, self.github = self.tmp / "project", self.tmp / "bin", github
        self.records = 0
        for path in (self.root, self.bin, self.tmp / "home", self.tmp / "state", self.tmp / "xdg-state",
                     self.tmp / "xdg-config"):
            path.mkdir(mode=0o700)
        self.env = {key: value for key, value in os.environ.items()
                    if not key.startswith(("DDL_", "GIT_", "XDG_", "CLAUDE", "CODEX", "PYTHON"))}
        self.env.update(HOME=str(self.tmp / "home"), DDL_GATE_GRANT_DIR=str(self.tmp / "grants"),
                        DDL_GATE_STATE_DIR=str(self.tmp / "state"), XDG_STATE_HOME=str(self.tmp / "xdg-state"),
                        XDG_CONFIG_HOME=str(self.tmp / "xdg-config"),
                        PATH=str(self.bin) + os.pathsep + os.environ.get("PATH", ""), GIT_CONFIG_NOSYSTEM="1",
                        GIT_ALLOW_PROTOCOL="file:ssh", GIT_AUTHOR_NAME="Owner",
                        GIT_AUTHOR_EMAIL="owner@example.invalid", GIT_COMMITTER_NAME="Owner",
                        GIT_COMMITTER_EMAIL="owner@example.invalid")
        for name, text in (("gh", GH), ("codex", CODEX), ("ssh", SSH)):
            script = self.bin / name
            script.write_text(text.format(python=sys.executable), encoding="utf-8")
            script.chmod(0o755)
        self.gh_answer("repo", github, {"visibility": "PRIVATE" if private else "PUBLIC"})
        self.write("CLAUDE.md", "# App\n\n\u2192 DDL-PROTOCOL\n")
        self.write("design.md", NOTEBOOK.format(github=github, turn=TURN.format(github=github) if turn else ""))
        self.write("design-history.md", "# History\n")
        self.write("src/app.py", "print('app')\n")
        self.write(".gitignore", ".ddl/\n")
        origin = self.on_github(github)
        for args in (("init", "-q", "-b", "main"), ("add", "-A"), ("commit", "-q", "-m", "Start the app"),
                     ("remote", "add", "origin", str(origin)), ("push", "-q", "origin", "main"),
                     ("remote", "set-head", "origin", "main"),
                     ("config", "remote.origin.pushurl", "git@github.com:{}.git".format(github))):
            self.git(*args)

    def close(self):
        shutil.rmtree(str(self.tmp), True)

    def on_github(self, repo):
        """The empty bare repository that stands for GitHub's `repo`; its path."""
        path = self.tmp / "github" / (repo + ".git")
        path.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(path)], env=self.env, check=True)
        return path

    def write(self, path, text):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")

    def git(self, *args):
        """Git in the project, as the owner runs it; its output."""
        proc = subprocess.run(["git", "-C", str(self.root), *args], capture_output=True, text=True, env=self.env)
        if proc.returncode:
            raise AssertionError("git {} failed: {}".format(" ".join(args), proc.stderr.strip()))
        return proc.stdout.strip()

    def gh_answer(self, kind, target, data):
        """What the stand-in gh prints for `gh <kind> view <target>` (`list` for `gh <kind> list`)."""
        (self.bin / "{}-{}.json".format(kind, str(target).replace("/", "_"))).write_text(json.dumps(data))

    def gh_calls(self):
        path = self.bin / "calls"
        return path.read_text(encoding="utf-8").splitlines() if path.exists() else []

    def transcript(self, *entries):
        """A Claude conversation record of `entries` (each a list of rows: said, command, prepared, asked,
        answered); its path."""
        self.records += 1
        path = self.tmp / "conversation-{}.jsonl".format(self.records)
        path.write_text("".join(json.dumps(row) + "\n" for entry in entries for row in entry), encoding="utf-8")
        return str(path)

    def gate(self, *args, stdin=None, cwd=None, session=None):
        """A gate subcommand run in the project (in the directory `cwd` when given; by the conversation `session`, as
        Claude names its session to the commands it runs, when given): (exit code, stdout, stderr)."""
        data = stdin if stdin is None or isinstance(stdin, str) else json.dumps(stdin)
        env = dict(self.env, CLAUDE_CODE_SESSION_ID=session) if session else self.env
        proc = subprocess.run([sys.executable, "-I", GATE, *args], input=data, capture_output=True, encoding="utf-8",
                              env=env, cwd=str(cwd or self.root))
        return proc.returncode, proc.stdout, proc.stderr

    # --- another project on this machine, and the conversations Claude keeps -------------------------------------

    def beside(self, name, github):
        """Another DDL project on this machine, the directory `name` in the same temporary directory, whose notebook
        names `github` in `## GitHub`, in a Git repository with one commit on main; its root."""
        root = self.tmp / name
        root.mkdir()
        self.gh_answer("repo", github, {"visibility": "PRIVATE"})
        for path, text in (("CLAUDE.md", "# {}\n\n\u2192 DDL-PROTOCOL\n".format(name.title())),
                           ("design.md", NOTEBOOK.format(github=github, turn=""))):
            (root / path).write_text(text, encoding="utf-8")
        for args in (("init", "-q", "-b", "main"), ("add", "-A"), ("commit", "-q", "-m", "Start")):
            subprocess.run(["git", "-C", str(root), *args], env=self.env, check=True, capture_output=True)
        return root

    def kept(self, cwd, session, *entries):
        """The record of the conversation `session` in the directory `cwd` where Claude keeps it
        (`~/.claude/projects/<cwd, each other character a dash>/<session>.jsonl`), of `entries` as `transcript` takes
        them, each row stamped with `cwd` and a time; its path."""
        folder = self.tmp / "home" / ".claude" / "projects" / "".join(
            character if character.isascii() and character.isalnum() else "-" for character in str(cwd))
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / "{}.jsonl".format(session)
        path.write_text("".join(json.dumps(dict({"cwd": str(cwd), "sessionId": session, "timestamp": now_stamp()},
                                                **row)) + "\n" for entry in entries for row in entry),
                        encoding="utf-8")
        return str(path)

    def started(self, transcript, session=SESSION, cwd=None):
        """The conversation `session` starting in the project (in the directory `cwd` when given), as Claude starts
        it: the gate's SessionStart hook with its record `transcript`."""
        payload = {"session_id": session, "transcript_path": transcript, "cwd": str(cwd or self.root),
                   "hook_event_name": "SessionStart", "source": "startup"}
        code, out, err = self.gate("session-start", "--runtime", "claude", stdin=payload)
        if code or err:
            raise AssertionError("the gate's session-start hook failed ({}): {}".format(code, err.strip()))

    def ledger(self, root=None):
        """The lines of the project's ledger (`.ddl/events.jsonl` of `root` when given), first to last."""
        path = pathlib.Path(root or self.root) / ".ddl" / "events.jsonl"
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []

    def gh(self, *words):
        """The stand-in gh run as a conversation runs it after the gate let the call pass: what it printed."""
        proc = subprocess.run([str(self.bin / "gh"), *words], capture_output=True, text=True, env=self.env)
        if proc.returncode:
            raise AssertionError("gh {} failed".format(" ".join(words)))
        return proc.stdout

    def hook(self, event, tool_input, transcript, tool="Bash", **fields):
        """The gate run as Claude runs it for `event` (pre-tool-use, post-tool-use) on one tool call (`tool_input`: a
        shell command, or the tool's input): (decision, reason), the decision allow, deny or ask, None where the
        gate leaves it to the host; a message or context it adds comes as the reason."""
        payload = dict({"session_id": SESSION, "transcript_path": transcript, "cwd": str(self.root),
                        "hook_event_name": EVENTS[event], "permission_mode": "default", "tool_name": tool,
                        "tool_input": {"command": tool_input} if isinstance(tool_input, str) else tool_input,
                        "tool_use_id": "toolu_walk"}, **fields)
        code, out, err = self.gate(event, "--runtime", "claude", stdin=payload)
        if code or err:
            raise AssertionError("the gate's {} hook failed ({}): {}".format(event, code, err.strip()))
        if not out:
            return None, None
        found = json.loads(out)
        specific = found.get("hookSpecificOutput", {})
        return specific.get("permissionDecision"), specific.get("permissionDecisionReason") \
            or specific.get("additionalContext") or found.get("systemMessage")

    def prepare(self, where=(None, None), **fields):
        """A question prepared with the gate's prepare-report, in Japanese unless `fields` say otherwise (in the
        directory and by the conversation `where` names, when it does); what the gate printed (reportId, report,
        question, nativeRequest)."""
        data = dict({"language": "ja", "decision": "このピッチをどうするか", "recommendation": "進める",
                     "consequence": "答えのとおりに進む", "detail": "## Pitch\n\nWhat the pull request holds.\n"},
                    **fields)
        code, out, err = self.gate("prepare-report", "--runtime", "claude", stdin=data, cwd=where[0], session=where[1])
        if code:
            raise AssertionError("prepare-report failed: " + err.strip())
        return json.loads(out)

    def commit_on(self, branch, files, message):
        """The owner's commit of `files` (path: text) on `branch`, cut from main when it is new; its head commit."""
        if not self.git("branch", "--list", branch):
            self.git("checkout", "-q", "-b", branch, "main")
        self.git("checkout", "-q", branch)
        for path, text in files.items():
            self.write(path, text)
        self.git("add", *files)
        self.git("commit", "-q", "-m", message)
        return self.git("rev-parse", "HEAD")

    def owner_answers(self, out, label, before=None, where=(None, None)):
        """The prepared question `out` asked and answered `label`, as the host does it: the question passes the gate's
        hook, the owner's choice comes into the conversation record, and the conversation goes on with a read
        (`git status`), the next call, at which the gate notes the answer. The record as it stands after the
        answer."""
        before = before or said("今朝のピッチを見せて")
        decision = self.hook("pre-tool-use", out["nativeRequest"], self.transcript(before, prepared(out)),
                             tool="AskUserQuestion", tool_use_id=QUESTION_ID,
                             **self.at(where))
        if decision != (None, None):
            raise AssertionError("the gate held the question back: {}".format(decision))
        record = self.transcript(before, prepared(out), asked(out), answered(out, label))
        self.hook("pre-tool-use", "git status", record, **self.at(where))
        return record

    @staticmethod
    def at(where):
        """The hook fields of a conversation that is not the owner's in this project: `where` is (directory, session)."""
        cwd, session = where
        return dict(({"cwd": str(cwd)} if cwd else {}), **({"session_id": session} if session else {}))

    def lead_run(self, report_id, transcript, files=("src/**",), turn=False, where=(None, None)):
        """The conversation starting the Run of the approved `report_id` and joining it as its lead, as /realize does
        it (a Turn's, whose Cards come later, when `turn`): run-start, run-join with --lead, and the hook after that
        call binding this conversation. The Run's ID."""
        code, out, err = self.gate("run-start", "--runtime", "claude", stdin=dict(
            {"report": report_id, "items": [] if turn else [{"id": "I1", "kind": "write", "files": list(files)}]},
            **({"turn": True} if turn else {})), cwd=where[0], session=where[1])
        if code:
            raise AssertionError("run-start failed: " + err.strip())
        run = json.loads(out)["run"]
        join = ["run-join", run, "--peer", "turn" if turn else "stage", "--runtime", "claude", "--lead"]
        code, out, err = self.gate(*join, cwd=where[0], session=where[1])
        if code:
            raise AssertionError("run-join failed: " + err.strip())
        call = "python3 {} {}".format(shlex.quote(GATE), " ".join(join))
        bound = self.hook("post-tool-use", call, transcript,
                          tool_response={"stdout": out, "stderr": "", "interrupted": False, "isImage": False},
                          **self.at(where))
        if bound != (None, None):
            raise AssertionError("the conversation was not bound as the Run's lead: {}".format(bound))
        return run

    def built_after_go(self, number, branch, paths=("src/**",), commands=("test", "commit", "pr")):
        """The proposal on `branch` (its notebook and history committed there) pitched as pull request `number` with
        the mandate it asks (`paths`, `commands`), answered 進める, and the Stage that follows begun as /realize begins
        it: the Run of that answer, with this conversation its lead. (the proposal's report ID, the conversation
        record)."""
        head = self.commit_on(branch, {"design.md": (self.root / "design.md").read_text(encoding="utf-8")
                                       + "\n- The owner sees the new idea work.\n",
                                       "design-history.md": "# History\n\n- Why the new idea.\n"},
                              "Write the proposal")
        out = self.prepare(kind="plan", pr={"number": number, "head": head, "pitch": "proposal"},
                           grant=mandate(paths, commands))
        record = self.owner_answers(out, "進める")
        self.lead_run(out["reportId"], record, paths)
        return out["reportId"], record

    # --- the Turn ----------------------------------------------------------------------------------------------

    def turn_begun(self):
        """The Turn the owner opened (a project made with `turn`): the Turn's question prepared from the notebook's
        `## Turn`, answered with its first option, and its Run started with this conversation its lead. (the Run's ID,
        the conversation record)."""
        out = self.prepare(kind="turn", turn=True, decision="Turn を始めるか", recommendation="始める")
        record = self.owner_answers(out, labels(out)[0], before=said("Turn を始めて"))
        return self.lead_run(out["reportId"], record, turn=True), record

    def turn(self, run, *words):
        """`turn <run> <words…>` as the lead runs it; what it printed."""
        code, out, err = self.gate("turn", run, *words)
        if code:
            raise AssertionError("turn {} failed ({}): {}".format(" ".join(words), code, err.strip()))
        return json.loads(out)

    def fix_reviewed(self, run, card, number, files, labels=("doing",)):
        """The fix of Card `card` in the Turn `run`, as its lead makes it: the Card made from the owner's words in the
        Turn (gh answers `issue create` with its number), the version in
        use delivered as 1.0, the fix (`files`, path: text) committed on card/<card>-fix and delivered as 1.1, and
        another model's Impact review of 1.1; gh then reports pull request `number` of that branch at that head, and
        the Card with `labels`. The fix's head."""
        self.gh_answer("issue", "create", card)
        (self.bin / "card-body.md").write_text("What the owner said.\n", encoding="utf-8")
        self.turn(run, "card", "C{}".format(card), "--new", "Fix what the owner said",
                  "--body-file", str(self.bin / "card-body.md"))
        self.turn(run, "version", "1.0", "C{}".format(card))
        branch = "card/{}-fix".format(card)
        head = self.commit_on(branch, files, "Fix what the owner said")
        self.turn(run, "version", "1.1", "C{}".format(card))
        reviewed = self.turn(run, "review", "1.1")
        if not reviewed.get("verified"):
            raise AssertionError("the Impact review did not clear the fix: {}".format(reviewed))
        self.gh_answer("pr", number, {"number": number, "headRefOid": head, "headRefName": branch, "state": "OPEN",
                                      "files": [{"path": path, "additions": 1, "deletions": 0} for path in files]})
        self.gh_answer("issue", card, {"labels": [{"name": name} for name in labels]})
        return head

    # --- Watch ---------------------------------------------------------------------------------------------------

    def watch_opened(self, *projects, where=(None, None)):
        """This conversation opened as the Watch the owner approved over the DDL projects at `projects`: the question
        of what it may do (write the texts of its Cards under watch/ and raise them in this project's repository, for
        7 days) answered with its first option, its Run begun with this conversation its lead, and `watch open` run by
        this conversation. The conversation record. (`where`: the directory and conversation of a Watch that is not the
        owner's conversation in this project.)"""
        out = self.prepare(where, kind="plan", grant=mandate(["watch/**"], ["card"]), decision="Watch を開くか",
                           recommendation="開く")
        record = self.owner_answers(out, labels(out)[0], before=said("見ていて"), where=where)
        self.lead_run(out["reportId"], record, ("watch/**",), where=where)
        code, _, err = self.gate("watch", "open", "--projects", ",".join(map(str, projects)), cwd=where[0],
                                 session=where[1] or SESSION)
        if code:
            raise AssertionError("watch open failed: " + err.strip())
        return record

    def card_call(self, repo, title, body):
        """The Watch's `gh issue create` of a Queued Card in `repo` whose text, `body`, it wrote to watch/card.md."""
        self.write("watch/card.md", body)
        return "gh issue create --repo {} --title {} --label Queued --body-file watch/card.md".format(
            repo, shlex.quote(title))

    # --- a release -----------------------------------------------------------------------------------------------

    EDITION = {"name": "Edition", "email": "edition@example.invalid"}

    def public_edition(self, repo="owner/app"):
        """The public edition as a project that publishes one has it: .public-edition/ (the edition holds src/) on
        main, pushed; GitHub's `repo` as the remote public-edition, holding an edition published from that main before;
        and the personal environment, a repository whose submodule `ddl` follows that edition. The personal
        environment's directory."""
        self.git("checkout", "-q", "main")
        self.write(".public-edition/edition.json", json.dumps({"remote": "public-edition", "branch": "public",
                                                               "target_branch": "main", "author": self.EDITION}))
        self.write(".public-edition/include", "src\n")
        self.git("add", ".public-edition")
        self.git("commit", "-q", "-m", "Publish an edition")
        self.git("push", "-q", "origin", "main")
        self.on_github(repo)
        self.git("remote", "add", "public-edition", "git@github.com:{}.git".format(repo))
        first = self.edition_commit(self.git("rev-parse", "main"), None, "First edition")
        self.git("push", "-q", "public-edition", first + ":refs/heads/main")
        self.git("fetch", "-q", "public-edition")
        environment = self.tmp / "environment"
        environment.mkdir()
        for args in (("init", "-q", "-b", "main"),
                     ("submodule", "add", "-q", "git@github.com:{}.git".format(repo), "ddl"),
                     ("commit", "-q", "-m", "Follow the public edition")):
            self.git("-C", str(environment), *args)
        return environment

    def edition_commit(self, source, parent, title):
        """The edition of the commit `source` as the edition's builder makes it: src/ of that commit alone, on `parent`
        (none for the first), with the title `title` and the edition's author; its commit."""
        env = dict(self.env, GIT_INDEX_FILE=str(self.tmp / "edition.index"), GIT_AUTHOR_NAME=self.EDITION["name"],
                   GIT_AUTHOR_EMAIL=self.EDITION["email"], GIT_COMMITTER_NAME=self.EDITION["name"],
                   GIT_COMMITTER_EMAIL=self.EDITION["email"])

        def run(*args, data=None):
            proc = subprocess.run(["git", "-C", str(self.root), *args], input=data, capture_output=True, text=True,
                                  env=env, check=True)
            return proc.stdout.strip()
        run("read-tree", "--empty")
        run("read-tree", "--prefix=src/", source + ":src")
        tree = run("write-tree")
        os.remove(env["GIT_INDEX_FILE"])
        return run("commit-tree", tree, *(["-p", parent] if parent else []), "-F", "-",
                   data=title + "\n\nBuilt-by: public-edition\n")

    def git_review(self, operations):
        """The Git review prepared with the gate's prepare-git-review from `operations` (its input, as JSON text);
        what the gate printed (reviewId, report, question, nativeRequest)."""
        code, out, err = self.gate("prepare-git-review", "--runtime", "claude", stdin=operations)
        if code:
            raise AssertionError("prepare-git-review failed: " + err.strip())
        return json.loads(out)

    def release_reviewed(self, environment):
        """The release the owner approved: the one Git review `release --prepare` makes for the personal environment
        `environment`, asked and answered with its first option. (the review, the conversation record)."""
        code, out, err = self.gate("release", "--prepare", "--pin", str(environment), "--language", "ja")
        if code or err:
            raise AssertionError("release --prepare left something out ({}): {}".format(code, err.strip()))
        review = self.git_review(out)
        return review, self.transcript(said("リリースして"), git_reviewed(review, review["question"]["options"][0]))
