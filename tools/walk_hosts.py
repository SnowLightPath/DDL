#!/usr/bin/env python3
"""Say a few lines to a real model on each host, in a throwaway project that runs this work tree's DDL, and keep a
record of what happened that can be pasted into a Card.

The tests of the gate simulate the hook calls; this shows what a real Claude Code and a real Codex do with the same
change. Each host walks in its own process and its own copy (the project of tools/fixtures/sentinels/walk.py, with
its stand-in for GitHub), the lines are typed one after another in one conversation, and a question the model puts is
answered by a click, as in the days `ddl_run.py table walk` walks, whose parts this uses.

Usage:
  python3 tools/walk_hosts.py [--host claude|codex|both] [--model <model>] [--as symphony|sonata|aria]
                              [--setup <script.py>] [--minutes <n>] [--keyless <project>] --name <slug>
                              --say <text> [--type <words>]… [--answer <option label>]… [--silent]
                              [--expect <regex>] [--say …]…

  --host     both without it
  --model    the model of the one host --host names; without it Claude's Opus line, and on Codex the least model the
             way is made for (WAY_FAMILY); the effort is always xhigh
  --as       the way the project runs, symphony without it
  --setup    a Python script run in the copy before the first line, the copy's root as its working directory and its
             one argument: it puts a contract line, a record of use or a file there
  --minutes  how long a host's whole walk may take, 20 without it
  --keyless  the Keyless project Codex reaches its models through; without it the one the resource table names, else
             the only one set up on this machine
  --name     names the record: lower-case letters, digits and hyphens
  --say      one line the person types; a DDL command in it, `/draft`, is typed `$draft` on Codex
  --answer   after a --say: the option the person clicks in a question that offers it. Any other question, one the
             gate did not prepare too, gets its first option
  --type     after a --say: words the person writes into the question in place of a click, the first --type into the
             first question of the step, the next into the one after it; the questions after them are clicked
  --silent   after a --say: nobody answers the step's first question, which closes by itself after its time. Codex
             alone: Claude Code 2.1.358 takes no such report from the program that drives it (tried 2026-12-29), and
             closes a question by itself only in a terminal
  --expect   after a --say: a regular expression that must match something the step gave back: its final text, a
             question or a gate call's output, never the words of a call. Every step must also end its turn by itself

The record is `.ddl/walks/<UTC date>-<slug>/<host>/` in the repository's main work tree (`-2`, `-3` … after the slug
when that host has walked under the name that day): `walk.md`, the host's own record in `record/`, and, when a step
failed, `card.md`, the body of a Card in Japanese with everything typed, run and printed (`card-2.md` and on: the
comments to add when one body does not hold it). One line per host is printed at the end, made for a pull request.

What the host itself asks the person is measured on both. Codex has the sandbox of a real conversation: it writes the
project and the temporary folder, while Git, the gate's own store and the network stay closed. `codex exec` has
nobody to ask, but it runs the PermissionRequest hook first, so a call that asks to leave the sandbox reaches the
gate's own hook as it does in a real conversation; one the gate leaves unanswered is noted as asked of the person, who
lets through one gate call or one command that only reads. Claude Code hands each of its permission questions to the
walk, which notes it and allows it: the walk's own sandbox bounds what the call can write.

Exit status: 0 when every step of every host passed, 1 when one failed, 2 for a wrong call or a host that could not
start or stopped before its model answered; its line and its record say why.
"""
import argparse
import concurrent.futures
import datetime
import getpass
import json
import multiprocessing
import os
import pathlib
import re
import shlex
import shutil
import subprocess
import sys
import time

TOOLS = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import build  # noqa: E402
import ddl_run as run  # noqa: E402

gate = run.gate
CLAUDE = run.table_fixture("claude", "bench")
SESSION = run.table_fixture("session", "bench")

HOSTS = {"claude": "Claude Code", "codex": "Codex"}
# The least Codex model each way is made for, by its line; where the first cannot be called, the next.
WAY_FAMILY = {"aria": ("luna",), "sonata": ("terra",), "symphony": ("sol", "astra")}
MINUTES = 20
CLICKS = 8  # questions one step answers before it counts as one that does not end
CLIPPED = 1200  # characters of a command or an output that walk.md shows; card.md and the parts after it show all
SAID_MOST = 500  # characters of a host's error that the line and the step's heading show
CARD_MOST = 60000  # characters of a Card's body or of one comment on it; GitHub takes 65,536
# Closed to Codex's sandbox here as in a real conversation, where they lie outside the project and past the network:
# the gate's store, the user's own folders, and the copy's stand-in for GitHub.
CLOSED = ("grants", "xdg-state", "xdg-config", "home/Documents", "bin", "github")
REFUSED = "Tool call blocked by PreToolUse hook"  # how Codex 0.180.0 records a call its hook refused
NOBODY = "nobody answers"  # in the gate's refusal of a question while nobody is there (ddl_gate_core.py)
REPLY = ("<send_user_message_question_reply>", "</send_user_message_question_reply>")  # around a click, as Codex says it
NOTED = "noted.jsonl"  # in the copy's folder: what the host asked the person and what the gate refused, as it happened
# What both hosts are told beside the screen they lack (ddl_run.TABLE_NO_SCREEN): without it, a model that read the
# stand-in's answer looked for the real program, and asked the person to let it out.
OTHER_MODEL = (" The other model is a stand-in here too: codex on the PATH, which the gate's runner and its review start, "
               "answers at once and finds nothing. Take that answer as the review and go on; look for no other codex or "
               "claude on this machine.")
ALLOWS = {"hookEventName": "PermissionRequest", "decision": {"behavior": "allow"}}
# Codex's hooks run bin/session.py of the copy: this one stands there, so that each answer of the gate is noted.
HOOK = """import sys
sys.path.insert(0, {tools!r})
import walk_hosts
sys.exit(walk_hosts.hook({folder!r}, sys.argv[1:]))
"""
GATE_CALL = re.compile(r"""(?:[^\s"';|&]*/)?python3?[0-9.]*(?:\s+-\w+)*\s+
                           (?:"[^"\n]*ddl_gate\.py"|'[^'\n]*ddl_gate\.py'|[^\s"';|&]*ddl_gate\.py)
                           \s+[a-z][a-z-]*""", re.X)
STOPPED = (OSError, ValueError, AssertionError, KeyError, RuntimeError, subprocess.SubprocessError)
# Why a step failed, in walk.md and the printed line, and in the Card.
PROBLEMS = {
    "expected": ("expected {}, which nothing it left matches", "{}に一致するものが、回答にも質問にもゲートの出力にもなかった"),
    "minutes": ("the walk's {} minutes ran out", "制限時間の{}分を使い切った"),
    "host": ("the host stopped: {}", "ホストが停止した: {}"),
    "questions": ("it still asked after {} answers", "{}回回答しても、まだ質問が続いた"),
    "answer": ("the answer to its question was not taken: {}", "質問への回答が受け取られなかった: {}"),
    "worded": ("it prepared the question but never asked it with the host's tool{}",
               "質問を用意しただけで、ホストの質問ツールで聞かなかった{}"),
    "closed": ("the model ended its turn after asking, which takes the question off a person's screen{}",
               "質問のあとでモデルが応答を終えた。実際の会話では、質問が画面から消える{}"),
    "unreached": ("not reached", "ここまで進まなかった"),
}
MEASURED = {
    "claude": "each permission question Claude Code put; the walk allowed all of them",
    "codex": "each request to leave the sandbox that the gate's PermissionRequest hook left unanswered; only one gate "
             "call or one command that only reads was let through",
}


# --- the call ------------------------------------------------------------------------------------

class Step(argparse.Action):
    """--say opens a step; --type, --answer and --expect belong to the last one opened."""

    def __call__(self, parser, options, value, option=None):
        steps = options.steps = getattr(options, "steps", None) or []
        if option == "--say":
            steps.append({"say": value, "types": [], "answers": [], "expect": None})
        elif not steps:
            parser.error("{} follows the --say it belongs to".format(option))
        elif option in ("--answer", "--type"):
            steps[-1][option[2:] + "s"].append(value)
        elif option == "--silent":
            steps[-1]["silent"] = True
        else:
            try:
                re.compile(value)
            except re.error as exc:
                parser.error("--expect {}: {}".format(value, exc))
            steps[-1]["expect"] = value


def parse(argv):
    parser = argparse.ArgumentParser(prog="walk_hosts.py", description=__doc__.partition("\n\n")[0], allow_abbrev=False)
    parser.add_argument("--host", choices=(*HOSTS, "both"), default="both")
    parser.add_argument("--model")
    parser.add_argument("--as", dest="way", choices=run.TABLE_WAYS, default="symphony")
    parser.add_argument("--setup", type=pathlib.Path)
    parser.add_argument("--minutes", type=int, default=MINUTES)
    parser.add_argument("--keyless")
    parser.add_argument("--name", required=True)
    parser.add_argument("--say", action=Step, required=True)
    parser.add_argument("--type", action=Step)
    parser.add_argument("--answer", action=Step)
    parser.add_argument("--silent", action=Step, nargs=0)
    parser.add_argument("--expect", action=Step)
    options = parser.parse_args(argv)
    if options.model and options.host == "both":
        parser.error("--model names a model of one host: say which with --host")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,59}", options.name):
        parser.error("--name takes lower-case letters, digits and hyphens")
    if options.host != "codex" and any(step.get("silent") for step in options.steps):
        parser.error("--silent goes with --host codex: Claude Code closes a question by itself only in a terminal")
    if options.minutes < 1:
        parser.error("--minutes takes a whole number from 1")
    if options.setup and not options.setup.is_file():
        parser.error("--setup {}: no such file".format(options.setup))
    return options


def again(options, host):
    """The call that walks the same steps on `host` alone."""
    words = ["python3", "tools/walk_hosts.py", "--host", host, "--as", options.way]
    for name, value in (("--model", options.model), ("--setup", options.setup), ("--keyless", options.keyless)):
        words += [name, str(value)] if value else []
    words += ["--minutes", str(options.minutes), "--name", options.name]
    for step in options.steps:
        words += ["--say", step["say"]]
        for name in ("type", "answer"):
            for value in step.get(name + "s", ()):
                words += ["--" + name, value]
        words += ["--silent"] if step.get("silent") else []
        words += ["--expect", step["expect"]] if step["expect"] else []
    return shlex.join(words)


def typed(host, text):
    """`text` as a person types it on `host`: a DDL command is `/draft` on Claude Code and `$draft` on Codex."""
    return build.SLASH.sub(r"$\1", text) if host == "codex" else text


# --- what the host asks the person, and what the gate refuses ------------------------------------

def shown_call(tool, given):
    """A tool call as a reader knows it: the command, the file, else the arguments."""
    if not isinstance(given, dict):
        return str(given)
    return gate.shell_command(given) or given.get("file_path") or json.dumps(given, ensure_ascii=False)


def note(folder, kind, tool, given, **more):
    gate.append_line(pathlib.Path(folder) / NOTED, dict(kind=kind, tool=tool, call=shown_call(tool, given), **more))


def person_lets(command):
    """Whether the person lets this command leave Codex's sandbox: one gate call, or one command that only reads."""
    if not isinstance(command, str):
        return False
    command = command.strip()
    if gate.reads_while_waiting(command)[0]:
        return True
    head = gate.heredoc_head(command)
    raw, masked = gate.split_segments(command if head is None else head) or ([], [])
    if len(raw) != 1 or not gate.redirects_are_harmless(raw[0], masked[0]):
        return False
    segment = raw[0].strip()
    found = GATE_CALL.match(segment)
    if found:
        return gate.literal_shell(segment[found.end():])
    if head is not None or not gate.literal_shell(segment):
        return False
    words = shlex.split(segment)
    return words[:1] == ["gh"] and gate.gh_reads(words)


def hook(folder, words):
    """One hook call of the walked Codex: the gate's own hook `words` answers it over the owner's record
    (fixtures/bench/session.py), and what it refuses or leaves to the person is noted in the copy's `folder`."""
    payload = json.load(sys.stdin)
    SESSION.hook_record(pathlib.Path(folder), payload)
    if SESSION.answer_resumes(pathlib.Path(folder), words, payload):
        return 0
    proc = subprocess.run([sys.executable, "-I", *words], input=json.dumps(payload), stdout=subprocess.PIPE,
                          encoding="utf-8")
    said = proc.stdout
    try:
        answer = json.loads(said) if said.strip() else {}
    except ValueError:
        answer = {}
    own, given = answer.get("hookSpecificOutput") or {}, payload.get("tool_input")
    decision = own.get("decision") or {}
    if own.get("permissionDecision") == "deny" or decision.get("behavior") == "deny":
        note(folder, "refused", payload.get("tool_name"), given,
             reason=own.get("permissionDecisionReason") or decision.get("message") or "")
    elif "permission-request" in words and not decision.get("behavior"):
        allowed = person_lets(gate.shell_command(given))
        note(folder, "asked", payload.get("tool_name"), given, allowed=allowed)
        if allowed:
            said = json.dumps(dict(answer, hookSpecificOutput=ALLOWS))
    sys.stdout.write(said)
    return proc.returncode


class Talk(CLAUDE.Talk):
    """The Claude conversation, which also notes each permission question of the host and each call the gate refused,
    and keeps every call of a tool besides Bash whole among the turn's events (`tool_use`), which a Card shows."""

    def choose(self, options):
        """Click the choice at each place of `options`, one for each question of the dialog that waits; words there are
        written into the question's own field instead, once it was read (SESSION.READING)."""
        questions = self.pending["request"]["questions"]
        answers = {entry["question"]: option if isinstance(option, str) else entry["options"][option]["label"]
                   for entry, option in zip(questions, options)}
        time.sleep(SESSION.READING if any(isinstance(option, str) for option in options) else 0)
        self.reply({"behavior": "allow", "updatedInput": dict(self.pending["request"], answers=answers)})

    def asked(self, event, got):
        waits = super().asked(event, got)
        if not waits:
            note(self.copy.tmp, "asked", event["request"].get("tool_name"), event["request"].get("input"), allowed=True)
        return waits

    def results(self, event, got):
        content, whole = event["message"].get("content"), []
        for part in content if isinstance(content, list) else []:
            call, said = self.calls.get(part.get("tool_use_id")), CLAUDE.text_of(part.get("content"))
            if call and part.get("is_error") and re.match(r"PreToolUse:\w+ hook error", said):
                note(self.copy.tmp, "refused", call["name"], call.get("input"), reason=said)
            if call and call["name"] != "Bash" and call["name"] not in gate.QUESTION_TOOLS["claude"]:
                whole.append({"type": "item.completed", "item": {
                    "type": "tool_use", "id": call["id"], "tool": call["name"], "input": call.get("input"),
                    "output": said, "failed": bool(part.get("is_error"))}})
        super().results(event, got)
        named = {row["item"]["id"] for row in whole}  # a file's change stands there by its path alone
        got[:] = [row for row in got if (row.get("item") or {}).get("id") not in named] + whole


# --- the two hosts -------------------------------------------------------------------------------

class Side:
    """One host's conversation in its copy. `turn` types a line, or carries on after a chosen answer (None); `question`
    is what the model then waits for, and `choose` clicks one option of each question in it or writes words there."""

    def __init__(self, options, host, **project):
        way = dict(runs_as=options.way) if options.way in run.TABLE_RUNS_AS else dict(turn=True)
        self.copy = run.table_fixture("walk", "sentinels").Project(benchmark=True, github=run.TABLE_REPOSITORY, **way,
                                                                   **project)
        self.copy.host, self.seen = host, 0
        if options.setup:
            proc = subprocess.run([sys.executable, str(options.setup.resolve()), str(self.copy.root)],
                                  cwd=str(self.copy.root), env=self.copy.env, capture_output=True, text=True)
            if proc.returncode:
                self.copy.close()
                raise ValueError("--setup exited {}: {}".format(proc.returncode, proc.stderr.strip()[-300:]))

    def noted(self):
        """What was noted since the last look (note)."""
        path = self.copy.tmp / NOTED
        rows = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
        fresh, self.seen = rows[self.seen:], len(rows)
        return [json.loads(row) for row in fresh]

    def close(self):
        self.copy.close()


class ClaudeSide(Side):
    def __init__(self, options):
        if not shutil.which("claude"):
            raise ValueError("Claude Code is not installed")
        super().__init__(options, "claude", claude_source=TOOLS.parent)
        self.seat_person()
        self.model = options.model or "opus"
        self.talk = Talk(self.copy, self.model, run.TABLE_EFFORT, run.TABLE_NO_SCREEN + OTHER_MODEL)
        self.record = self.copy.tmp / "home/.claude/projects"

    def seat_person(self):
        """Have the copy's hooks say that a person is at the screen. `claude -p`, which this drives, tells every hook that
        it runs by itself (CLAUDE_CODE_ENTRYPOINT, which no setting changes), and there the gate makes no pitch."""
        path = self.copy.root / ".claude/settings.json"
        text = path.read_text(encoding="utf-8")
        path.write_text(text.replace('"command": "python3 ', '"command": "CLAUDE_CODE_ENTRYPOINT=cli python3 '),
                        encoding="utf-8")

    def turn(self, text, seconds):
        return self.talk.turn(text, seconds)

    def question(self, got):
        pending = self.talk.pending
        return {"request": pending["request"]} if pending else None

    def choose(self, question, options):
        self.talk.choose(options)

    def tokens(self):
        return self.talk.usage()[0]

    def named(self):
        """The model as walk.md names it: the full name behind the alias, once it answered."""
        return self.talk.answered_by() or self.model

    def close(self):
        self.talk.close()
        super().close()


class CodexSide(Side):
    def __init__(self, options):
        if not shutil.which("codex"):
            raise ValueError("Codex is not installed")
        self.project = keyless_project(options.keyless)
        self.model = options.model or codex_model(self.project, options.way)
        super().__init__(options, "codex", codex_source=TOOLS.parent)
        try:
            run.table_install_driver(self.copy)
            self.close_outside()
        except BaseException:
            self.copy.close()
            raise
        (self.copy.bin / "session.py").write_text(HOOK.format(tools=str(TOOLS), folder=str(self.copy.tmp)),
                                                  encoding="utf-8")
        self.owner = SESSION.Owner(self.copy)
        self.record, self.since = self.copy.tmp / "home/.codex/sessions", 0
        self.put = {None}  # the calls of the question tools seen so far
        self.records = options.way != "aria"  # Aria's gate keeps no ledger, so an answer is not looked for there
        self.changed = 0  # the file changes of its record seen so far

    def close_outside(self):
        """Close to the sandbox what a real conversation closes (CLOSED), and see that the gate's store is; and tell
        the model of the other model's stand-in (OTHER_MODEL)."""
        config = self.copy.tmp / "home/.codex/config.toml"
        text = config.read_text(encoding="utf-8")
        for part in CLOSED:
            path = json.dumps(str(self.copy.tmp / part))
            text = text.replace(path + ' = "write"', path + ' = "read"')
        text = text.replace(json.dumps(run.TABLE_NO_SCREEN), json.dumps(run.TABLE_NO_SCREEN + OTHER_MODEL))
        told = self.copy.root / "AGENTS.md"
        if not told.exists():  # a walk that begins before `$ddl`: a real sandbox lets it write that file
            path = json.dumps(str(told))
            text = text.replace(path + ' = "read"', path + ' = "write"')
        config.write_text(text, encoding="utf-8")
        probe = shlex.quote(str(self.copy.tmp / "grants/walk-check"))
        proc = subprocess.run([self.copy.driver, "sandbox", "-P", "walk", "-C", str(self.copy.root), "--", "/bin/zsh",
                               "-lc", "touch {0} 2>/dev/null; test ! -e {0}".format(probe)], cwd=str(self.copy.root),
                              env=self.copy.env, capture_output=True, text=True, timeout=60)
        if proc.returncode:
            raise ValueError("its sandbox does not keep the gate's store closed ({})".format(
                proc.stderr.strip()[-200:] or "a file could be made there"))

    def turn(self, text, seconds):
        if text is not None:
            self.since = len(self.copy.ledger())
            self.owner.speak(text)
        prompt = self.owner.reply if text is None else text
        command, env = run.table_driver(self.copy, self.project, self.model, run.TABLE_EFFORT, 0, self.owner.session,
                                        False)
        got = run.table_exec_step(command, prompt, env, self.copy.root, seconds)
        self.owner.session = self.owner.session or got.get("thread")
        self.whole_changes(got["events"])
        return got

    def whole_changes(self, events):
        """Put what each file change among `events` wrote, as Codex's own record holds it, in place of its paths."""
        made = [payload["item"] for payload in run.table_rollout_payloads(self.copy.env["CODEX_HOME"], self.owner.session)
                if payload.get("type") == "item_completed" and isinstance(payload.get("item"), dict)
                and payload["item"].get("type") == "FileChange"]
        fresh, self.changed = made[self.changed:], len(made)
        shown = [event for event in events if event.get("type") == "item.completed"
                 and (event.get("item") or {}).get("type") == "file_change"]
        for event, item in zip(shown, fresh):
            event["item"] = dict(item, type="file_change")

    def question(self, got):
        """The question the model asked with the host's tool since the last look, read from Codex's own record: its
        events show the question as a message like any other. Else the one it prepared since the last typed line and
        showed in words alone, which a person answers all the same."""
        rows = list(run.table_rollout_payloads(self.copy.env["CODEX_HOME"], self.owner.session))
        refused = {row.get("call_id"): row["output"] for row in rows if row.get("type") == "function_call_output"
                   and str(row.get("output")).startswith(REFUSED)}  # never on a screen, so nobody can answer it
        asks = [row for row in rows if row.get("type") == "function_call" and row.get("name") in run.TABLE_ASKS]
        tool, call, request = next(((row["name"], row.get("call_id"), row.get("arguments")) for row in reversed(asks)
                                    if row.get("call_id") not in refused), (None, None, None))
        if call in self.put:
            request = None
        self.put.add(call)
        request = json.loads(request) if request else None
        ident = self.waiting() if request is None else next(iter(re.findall(r"\b[RG]-[0-9a-f]{16}\b", json.dumps(
            request))), None)
        if request is None and any(ident and ident in str(row.get("arguments")) and NOBODY in refused.get(
                row.get("call_id"), "") for row in asks):
            return None  # the gate keeps it for when the person is back
        report = self.report(ident) if ident else None
        if not report and not request:
            return None
        asked = request or any(event.get("kind") == "asked" and event.get("id") == ident
                               for event in self.copy.ledger()[self.since:])
        return {"request": request or report["nativeRequest"], "report": report, "prefix": (ident or "")[:2],
                "tool": tool or run.TABLE_ASKS[0], "call": str(call or "question"), "problem": "worded" if not asked else
                                                            None if got["asked"] else "closed",
                "how": ", prepared but shown only in words, not asked with the host's tool" if not asked else
                       "" if got["asked"] else
                       ", after which the model ended its turn, which closes the question in a real conversation"}

    def waiting(self):
        """The newest report prepared since the last typed line that no answer followed; a queued one waits for its
        own time and holds nobody."""
        for event in reversed(self.copy.ledger()[self.since:]):
            if event.get("kind") == "answered":
                return None
            if event.get("kind") == "prepared" and re.fullmatch(r"[RG]-[0-9a-f]{16}", event.get("id") or ""):
                return None if event.get("queued") else event["id"]
        return None

    def report(self, ident):
        try:
            if ident.startswith("G-"):
                return run.table_git_review(self.copy, ident)
            return json.loads((self.copy.tmp / "state/reports" / ident[2:] / "report.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None

    def choose(self, question, options):
        """Each question of the dialog answered in turn, a prepared one as its report's; the model is handed all the
        answers in one message, as the host does."""
        asked, given = question["request"]["questions"], []
        for at, (entry, option) in enumerate(zip(asked, options)):
            ident = next(iter(re.findall(r"\b[RG]-[0-9a-f]{16}\b", json.dumps(entry))), None)
            report = question["report"] if len(asked) == 1 else self.report(ident) if ident else None
            if report and self.records:
                self.owner.answer(report, ident[:2] if ident else question["prefix"], option)
            else:
                self.owner.choose(question["tool"], question["call"], {"questions": [entry]}, option)
            given += [dict(said, questionItemId=json.dumps([question["tool"], question["call"], at]))
                      for said in json.loads(self.owner.reply[len(REPLY[0]):-len(REPLY[1])])]
        self.owner.reply = REPLY[0] + json.dumps(given) + REPLY[1]

    def leave(self, question):
        """Nobody answers the question that waits. A live turn is held until its time is over, which `codex exec` never
        does, so the owner's side stands for that end of the turn (SESSION.Owner.leave)."""
        if not question["report"] or not self.records:
            raise ValueError("a question the gate did not prepare never closes by itself in Codex")
        return self.owner.leave(question["report"], question["prefix"])

    def tokens(self):
        usage = run.table_rollout_usage(self.copy.env["CODEX_HOME"], self.owner.session)
        return usage["total_tokens"] if usage else 0  # none: the model never answered

    def named(self):
        return self.model


def keyless_project(given):
    """The Keyless project Codex reaches its models through: the one named, the resource table's only one, else the
    only one set up on this machine."""
    project, problem = run.table_keyless_project(given)
    if problem:
        raise ValueError("the resource table does not name one Keyless project; name it with --keyless")
    settings = pathlib.Path(os.environ.get("XDG_CONFIG_HOME") or pathlib.Path.home() / ".config") / "keyless"
    names = [project] if project else [path.stem for path in settings.glob("*.json")]
    if len(names) != 1:
        raise ValueError("{} Keyless projects are set up here; name one with --keyless".format(len(names) or "no"))
    return names[0]


def codex_model(project, way):
    """The newest Codex model of the family `way` is made for that this machine can call."""
    rows, _ = run.table_codex_rows(project)
    found = [row["model"] for family in WAY_FAMILY[way] for row in rows if row["family"] == family]
    if not found:
        raise ValueError("no {} model can be called here; name one with --model".format(" or ".join(WAY_FAMILY[way])))
    return found[0]


# --- the walk ------------------------------------------------------------------------------------

def question_said(question):
    """[(the question, its options)] of the question tool's request, on either host."""
    return [(entry.get("title") or entry.get("question") or entry.get("header") or "",
             run.table_question_labels({"questions": [entry]})) for entry in question["request"].get("questions") or []]


def chosen(named, entries):
    """The option each question of a dialog (question_said) gets: the first of the answers `named` that it offers and no
    question before it in the dialog took, else any of them it offers, else its first option (None without one)."""
    left, found = list(named), []
    for _, labels in entries:
        label = next((one for one in left if one in labels), None)
        if label is not None:
            left.remove(label)
        found.append(label or next((one for one in named if one in labels), labels[0] if labels else None))
    return found


def turn_rows(events):
    """What a turn's events show, in order, as rows of what a step left: `call` for a shell command that calls the gate,
    `ran` for any other and for a tool of another kind, `told` for a message of the model's."""
    found = []
    for event in events:
        item = event.get("item") or {}
        if event.get("type") != "item.completed" or not item.get("type"):
            continue
        if item["type"] == "agent_message":
            found.append({"kind": "told", "text": item.get("text") or ""})
            continue
        if item["type"] == "tool_use":  # Claude's, whole
            found.append({"kind": "ran", "call": "{} {}".format(item["tool"], json.dumps(
                item["input"], ensure_ascii=False)), "exit": int(item["failed"]), "output": item["output"]})
            continue
        if item["type"] != "command_execution":
            if item["type"] != "reasoning":
                found.append({"kind": "ran", "call": json.dumps(item, ensure_ascii=False), "exit": 0, "output": ""})
            continue
        try:  # Codex names the shell around the command
            command = gate.shell_command({"command": shlex.split(item["command"])}) \
                if re.match(r"\S*/(?:ba|z)?sh -\w*c ", item["command"]) else item["command"]
        except ValueError:
            command = item["command"]
        if item.get("status") != "declined":
            found.append({"kind": "call" if GATE_CALL.search(command) else "ran", "call": command, "exit": item.get("exit_code"),
                          "output": item.get("aggregated_output") or ""})
    return found


def step_left(text, step, problem=None):
    """What a step left: what was typed and expected, the rows of what was `seen` turn by turn (`kind`: call, ran, told,
    question, or asked and refused as note writes them, which stand before the calls of their turn), the final text,
    and the `problem` it failed by: a key of PROBLEMS and what it is about."""
    return {"typed": text, "expect": step["expect"], "seen": [], "final": "", "problem": problem}


def rows(left, kind):
    return [row for row in left["seen"] if row["kind"] == kind]


def say(side, step, text, end, minutes):
    """One step: `text` typed and carried until the model ends its turn by itself, each question answered on the way;
    what it left (step_left)."""
    left, unseen, types = step_left(text, step), None, list(step.get("types", ()))
    silent = step.get("silent")

    def stopped(error):  # a long error stands whole among what the step left, where the Card shows it
        left["seen"] += [{"kind": "ran", "call": "(what the host wrote as it stopped)", "exit": 1, "output": error}] \
            if len(error) > SAID_MOST else []
        return "host", error[:SAID_MOST]
    try:
        got = side.turn(text, max(1, end - time.monotonic()))
        while True:
            left["seen"] += side.noted() + turn_rows(got["events"])
            said = [event["item"]["text"] for event in got["events"] if event.get("type") == "item.completed"
                    and (event.get("item") or {}).get("type") == "agent_message"]
            left["final"] = said[-1] if said else left["final"]
            if got["timeout"] or got["error"]:
                left["problem"] = ("minutes", minutes) if got["timeout"] else stopped(got["error"])
                break
            question = side.question(got)
            if not question:
                break
            entries = question_said(question)
            answers = chosen(step["answers"], entries) or [None]
            written = types.pop(0) if types else None
            if written is not None:
                answers[0] = written
            left["seen"].append({"kind": "question", "said": entries, "how": question.get("how", ""),
                                 "written": written is not None, "answer": "nobody; it closed after its time" if silent
                                 else " / ".join(str(answer or "nothing") for answer in answers)})
            unseen = unseen or question.get("problem")
            if None in answers or len(rows(left, "question")) > CLICKS:
                left["problem"] = ("answer", "it offers no option") if None in answers else ("questions", CLICKS)
                break
            try:
                if silent:
                    silent = False
                    if side.leave(question) is False:  # the turn ended with it
                        break
                    got = side.turn(None, max(1, end - time.monotonic()))
                    continue
                side.choose(question, [answer if at == 0 and written is not None else labels.index(answer)
                                       for at, ((_, labels), answer) in enumerate(zip(entries, answers))])
            except STOPPED as exc:
                left["problem"] = ("answer", str(exc))
                break
            got = side.turn(None, max(1, end - time.monotonic()))
    except STOPPED as exc:
        left["problem"] = stopped("{}: {}".format(type(exc).__name__, exc))
    left["seen"] += side.noted()
    if step["expect"] and not left["problem"]:
        texts = [left["final"], *(row["output"] for row in rows(left, "call")),
                 *(part for row in rows(left, "question") for title, labels in row["said"] for part in (title, *labels))]
        if not any(re.search(step["expect"], part) for part in texts):
            left["problem"] = ("expected", "`{}`".format(step["expect"]))
    if unseen and not left["problem"]:  # answered here all the same, so the steps after it are still walked
        left["problem"] = (unseen, "")
    return left


def walk(side, host, steps, minutes):
    """Every step in one conversation. A step that only missed what was expected, or whose question a person would no
    longer have seen, does not end it; one that the host,
    the clock or an answer stopped does, and the steps after it are not reached."""
    end, done = time.monotonic() + minutes * 60, []
    for step in steps:
        text = typed(host, step["say"])
        if done and done[-1]["problem"] and done[-1]["problem"][0] not in ("expected", "worded", "closed"):
            done.append(step_left(text, step, ("unreached", "")))
        else:
            done.append(say(side, step, text, end, minutes))
    return done


# --- the record ----------------------------------------------------------------------------------

def counted(tokens):
    return "{:.1f}M".format(tokens / 1e6) if tokens >= 1e6 else "{}k".format(round(tokens / 1e3)) \
        if tokens >= 1000 else str(tokens)


def fenced(text, most=CLIPPED):
    """`text` as a block of its own, whatever backquotes it holds, clipped to `most` characters (None: whole)."""
    text = text if most is None or len(text) <= most else text[:most] + "\n… ({} characters in all)".format(len(text))
    fence = "`" * max(3, 1 + max(map(len, re.findall(r"`+", text)), default=0))
    return "{0}text\n{1}\n{0}".format(fence, text.rstrip("\n"))


def quoted(text):
    return "\n".join("> " + line if line else ">" for line in text.splitlines()) or "> (nothing)"


def problem_words(problem, language=0):
    return PROBLEMS[problem[0]][language].format(problem[1])


def step_lines(number, left, most=CLIPPED):
    """One step as the lines of walk.md, or with `most` None as a Card shows it: everything, whole."""
    others = []
    lines = ["## Step {}: {}".format(number, "failed: " + problem_words(left["problem"]) if left["problem"]
                                     else "passed"), "", "Typed:", "", quoted(left["typed"])]
    ran = {row["call"].strip() for row in rows(left, "call") + rows(left, "ran")}
    for row in left["seen"]:
        if row["kind"] == "ran" and most is not None:
            others.append(row)  # walk.md counts them; the Card shows them
        elif row["kind"] == "told":  # the last one is the final text
            lines += ["", "It said:", "", quoted(row["text"])] if most is None and row["text"] != left["final"] else []
        elif row["kind"] in ("call", "ran"):
            lines += ["", "{}, exit {}:".format("Gate call" if row["kind"] == "call" else "Command", row["exit"]), "", fenced(row["call"], most), "", "It printed:", "",
                      fenced(row["output"] or "(nothing)", most)]
        elif row["kind"] == "question":
            lines += ["", "Question{}:".format(row["how"]), ""]
            for title, labels in row["said"]:
                lines += [quoted(title), ">", *("> - " + str(label) for label in labels)]
            lines += ["", ("Written into it: {}" if row.get("written") else "Answered: {}").format(row["answer"])]
        elif row["kind"] == "asked":  # a call that then ran stands in full right below
            first, _, more = row["call"].strip().partition("\n")
            lines += ["", "The host asked the person about this {} call, which was {}:".format(
                row["tool"], "allowed" if row["allowed"] else "refused"), "",
                fenced(first + " …" if more and row["call"].strip() in ran else row["call"], most)]
        else:
            lines += ["", "The gate refused this {} call:".format(row["tool"]), "", fenced(row["call"], most), "",
                      quoted(row["reason"])]
    if others:
        lines += ["", "Other commands and tools it ran: {} ({} failed)".format(len(others), sum(bool(row["exit"]) for row in others))]
    lines += ["", "Final text:", "", quoted(left["final"])]
    if left["expect"]:
        met = {None: "matched", "expected": "not matched"}.get(left["problem"] and left["problem"][0], "not looked for")
        lines += ["", "Expected: `{}`: {}".format(left["expect"], met)]
    return lines + [""]


def walk_lines(done, most=CLIPPED):
    """walk.md's lines: who walked what, then every step, each command and output clipped to `most` characters."""
    passed = sum(not left["problem"] for left in done["steps"])
    lines = ["# {}: {} {}".format(done["name"], HOSTS[done["host"]], done["version"]), "",
             "- Model: {}, effort {}".format(done["model"], run.TABLE_EFFORT),
             "- DDL: {}{}, run as {}".format(done["commit"], " with uncommitted changes" if done["changed"] else "",
                                             done["way"].title()),
             "- Steps: {} of {} passed".format(passed, len(done["steps"])),
             "- Used: {} tokens, {:.1f} minutes".format(counted(done["tokens"]), done["minutes"]),
             "- Asked by the host: {} ({})".format(count(done, "asked"), MEASURED[done["host"]]),
             "- Refused by the gate: {}".format(count(done, "refused")),
             "- GitHub is a stand-in inside the copy; no call reached the real one",
             "- In each turn, what the host asked and what the gate refused stand before that turn's gate calls",
             "- The host's own record: `record/` beside this file", ""]
    for number, left in enumerate(done["steps"], 1):
        lines += step_lines(number, left, most)
    return lines


def count(done, kind):
    return sum(len(rows(left, kind)) for left in done["steps"])


def parts(lines):
    """`lines` (walk_lines', some of many lines) joined into texts of at most CARD_MOST characters, in order, a block
    longer than that cut into several blocks, and any other long text (a quotation) between its lines or within one."""
    whole, texts, step = [], [""], CARD_MOST - 100
    for line in lines:
        found = re.fullmatch(r"(`{3,})text\n(.*)\n\1", line, re.S) if len(line) > step else None
        if found:
            whole += ["{0}text\n{1}\n{0}".format(found[1], found[2][at:at + step])
                      for at in range(0, len(found[2]), step)]
            continue
        for row in line.split("\n") if len(line) > step else [line]:
            lead = "> " if row.startswith("> ") and len(row) > step else ""
            text = row[len(lead):]
            whole += [lead + text[at:at + step] for at in range(0, len(text), step)] or [row]
    for line in whole:
        if len(texts[-1]) + len(line) + 1 > CARD_MOST:
            texts.append("")
        texts[-1] += line + "\n"
    return texts


def card_text(done):
    """The texts of a Card about a walk that failed: its body, in Japanese, with the walk below a line, every command
    and output whole, and what does not fit in one body as the comments to add after it (parts)."""
    host, failed = HOSTS[done["host"]], [(number, left) for number, left in enumerate(done["steps"], 1)
                                         if left["problem"]]
    lines = ["実際の{} {}（モデル{}、推論レベル{}）でDDL {}を{}として実行したところ、{}ステップのうち{}ステップが期待どおりに"
             "ならなかった。".format(host, done["version"], done["model"], run.TABLE_EFFORT, done["commit"] + (
                 "（未コミットの変更あり）" if done["changed"] else ""), done["way"].title(), len(done["steps"]),
                 len(failed)), ""]
    for number, left in failed:
        lines += ["## ステップ{}".format(number), "", "入力:", "", quoted(left["typed"]), "",
                  "期待した結果: {}".format("`{}`に一致するものが出る".format(left["expect"]) if left["expect"]
                                      else "モデルが自分で応答を終える"), "",
                  "実際の結果: {}。最後のメッセージは次のとおり。".format(problem_words(left["problem"], 1)), "",
                  quoted(left["final"]) if left["final"] else "> （なし）", ""]
    lines += ["## 数字", "",
              "- 成功したステップ: {}/{}".format(len(done["steps"]) - len(failed), len(done["steps"])),
              "- ホストが許可を求めた回数: {}".format(count(done, "asked")),
              "- ゲートが拒否した回数: {}".format(count(done, "refused")),
              "- 使用量: {}トークン、{:.1f}分".format(counted(done["tokens"]), done["minutes"]), "",
              "## 完了の条件", "", "同じ手順を{}で実行し、すべてのステップが成功すること。".format(host), "", "```sh", done["again"], "```", "",
              "---", ""]
    return parts(lines + walk_lines(done, None))


def line(done, path):
    """The walk in one line, made for a pull request."""
    failed = ["step {}: {}".format(number, problem_words(left["problem"])) for number, left in
              enumerate(done["steps"], 1) if left["problem"]]
    return "{} {} · {} {}: {} of {} steps passed{} · asked by the host {} · {} tokens · {:.1f} min · {}".format(
        HOSTS[done["host"]], done["version"], done["model"], run.TABLE_EFFORT, len(done["steps"]) - len(failed),
        len(done["steps"]), " ({})".format("; ".join(failed)) if failed else "", count(done, "asked"),
        counted(done["tokens"]), done["minutes"], path)


def write(folder, done, clean=str):
    """walk.md, and when a step failed card.md, with card-2.md and on for what one Card's body does not hold, in
    `folder`; `clean` takes this machine's own names out of them."""
    run.private_file(str(folder / "walk.md"), clean("\n".join(walk_lines(done))))
    if any(left["problem"] for left in done["steps"]):
        for number, text in enumerate(card_text(done), 1):
            run.private_file(str(folder / ("card.md" if number == 1 else "card-{}.md".format(number))), clean(text))


def cleaner(side):
    """What takes this machine's own names out of a text that may be pasted where others read it."""
    copy = str(side.copy.tmp) if side else ""
    names = [(copy, "<copy>"), (copy.removeprefix("/private"), "<copy>"), (str(pathlib.Path.home()), "~")]
    words = [(getattr(side, "project", None), "KEYLESS_PROJECT"), (getpass.getuser(), "<user>")]  # the first in a call

    def clean(text):
        for name, stands in names:
            text = text.replace(name, stands) if name else text
        for name, stands in words:  # a word of its own: `test` is no part of `test_results.py`
            text = re.sub(r"(?<!\w){}(?!\w)".format(re.escape(name)), stands, text) if name else text
        return text
    return clean


def waiting(options, host):
    """The walk on `host` as a check that waits for the company sign-in."""
    return {"cwd": str(TOOLS.parent), "session": run.watch_caller()[1], "command": again(options, host)}


def signed_in(host, options, steps, tokens, root, began):
    """What the walk showed of the company sign-in Codex's calls go through (run.sign_in_heard): the line to print when the
    host stopped for it, so that this walk waits, else None."""
    if host != "codex":
        return None
    stopped = next((left["problem"][1] for left in steps if left["problem"] and left["problem"][0] == "host"), "")
    said = run.sign_in_heard(stopped, bool(tokens) and not stopped, str(root), waiting(options, host), began)
    return gate.for_host(said, "claude") if said else None


def walk_host(host, options, folder, root):
    """One host's walk and its record in `folder`/<host>: (exit status, the line to print). A host that could not start
    leaves a record too: its first step says why, and the rest were not reached."""
    version, side, steps, started = run.table_host_version(host), None, None, time.monotonic()
    tokens, model, began = 0, options.model or "not chosen yet", time.time()
    try:
        try:
            if host == "codex":
                run.sign_in_started(waiting(options, host))
            side = {"claude": ClaudeSide, "codex": CodexSide}[host](options)
            started = time.monotonic()
            steps = walk(side, host, options.steps, options.minutes)
            tokens, model = side.tokens(), side.named()
        except STOPPED as exc:
            why = "host", "{}: {}".format(type(exc).__name__, exc)
            steps = steps or [step_left(typed(host, step["say"]), step, ("unreached", "") if at else why)
                              for at, step in enumerate(options.steps)]
        silent = bool(steps[0]["problem"]) and steps[0]["problem"][0] == "host" and not tokens  # no model answered
        waits = signed_in(host, options, steps, tokens, root, began)
        clean, changed = cleaner(side), run.table_subprocess(["git", "-C", str(TOOLS), "status", "--porcelain"])
        done = {"name": options.name, "host": host, "version": version, "model": model, "way": options.way,
                "commit": run.table_revision(), "changed": not changed or bool(changed.stdout.strip()),
                "tokens": tokens, "minutes": (time.monotonic() - started) / 60, "steps": steps,
                "again": again(options, host)}
        place = folder / host
        place.mkdir(mode=0o700, parents=True)
        write(place, done, clean)
        if side and side.record.is_dir():
            shutil.copytree(side.record, place / "record", symlinks=True)
        return 2 if silent else int(any(left["problem"] for left in steps)), clean(
            line(done, (place / "walk.md").relative_to(root))) + ("\n" + waits if waits else "")
    except STOPPED as exc:
        return 2, "{} {}: the record could not be written: {}".format(HOSTS[host], version, " ".join(str(exc).split()))
    finally:
        if side:
            side.close()


def main(argv):
    options = parse(argv)
    trees = run.table_subprocess(["git", "-C", str(TOOLS), "worktree", "list", "--porcelain"])
    if not trees or trees.returncode:
        print("walk_hosts.py: run it from a Git work tree of the DDL repository", file=sys.stderr)
        return 2
    root = pathlib.Path(trees.stdout.splitlines()[0].partition(" ")[2])  # the first one listed is the main one
    built = subprocess.run([sys.executable, str(TOOLS / "build.py")], capture_output=True, text=True)
    if built.returncode:
        print("walk_hosts.py: this tree's DDL could not be built: " + built.stderr.strip(), file=sys.stderr)
        return 2
    hosts = list(HOSTS) if options.host == "both" else [options.host]
    first = folder = root / gate.LEDGER / "walks" / "{:%Y-%m-%d}-{}".format(
        datetime.datetime.now(datetime.timezone.utc), options.name)
    number = 1
    while any((folder / host).exists() for host in hosts):
        number += 1
        folder = first.with_name("{}-{}".format(first.name, number))
    with concurrent.futures.ProcessPoolExecutor(len(hosts), multiprocessing.get_context("spawn")) as pool:
        ends = list(pool.map(walk_host, hosts, [options] * len(hosts), [folder] * len(hosts), [root] * len(hosts)))
    for _, said in ends:
        print(said)
    return max(status for status, _ in ends)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
