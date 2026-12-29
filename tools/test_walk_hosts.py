#!/usr/bin/env python3
"""Tests for tools/walk_hosts.py: what a call means, what the person lets leave Codex's sandbox, and what a walk
leaves behind. The host in them is a fake one; no model is called.

Usage:
  python3 tools/test_walk_hosts.py
"""
import contextlib
import io
import json
import os
import pathlib
import shutil
import sys
import tempfile
import time
import types
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.append(str(pathlib.Path(__file__).resolve().parent / "fixtures"))
import git_answers  # noqa: E402, F401  (it leaves out what this shell's host tells Git)
import walk_hosts  # noqa: E402

GATE = 'python3 "$(git rev-parse --show-toplevel)/.codex/hooks/ddl_gate.py" '


def setUpModule():
    """What a walk keeps of the company sign-in goes to a place of the suite's own, never to the person's record."""
    own = tempfile.TemporaryDirectory(prefix="ddl-walk-tests-")
    unittest.addModuleCleanup(own.cleanup)
    kept = mock.patch.dict(os.environ, {"DDL_GATE_GRANT_DIR": os.path.join(own.name, "grants")})
    kept.start()
    unittest.addModuleCleanup(kept.stop)


class FakeSide:
    """A host whose turns are written beforehand, each (its events, the question it then waits for)."""

    def __init__(self, *turns):
        self.turns, self.clicked, self.left, self.waits = list(turns), [], 0, None

    def turn(self, text, seconds):
        events, self.waits = self.turns.pop(0)
        return {"events": [{"type": "item.completed", "item": item} for item in events], "timeout": False, "error": ""}

    def question(self, got):
        return self.waits

    def choose(self, question, option):
        self.clicked.append(option)

    def leave(self, question):
        self.left += 1

    def noted(self):
        return []


def words(text):
    return {"type": "agent_message", "text": text}


class WalkHostsTest(unittest.TestCase):
    def test_ddl_can_write_the_instruction_file_a_walk_begins_without(self):
        """The copy's `AGENTS.md` is closed to Codex's sandbox where it stands, and open where the setup took it out, so
        that `$ddl` can write it; the gate's store is closed either way."""
        for there in (True, False):
            with self.subTest(there=there), tempfile.TemporaryDirectory() as folder:
                tmp = pathlib.Path(folder)
                root, config = tmp / "project", tmp / "home/.codex/config.toml"
                root.mkdir()
                config.parent.mkdir(parents=True)
                told, store = json.dumps(str(root / "AGENTS.md")), json.dumps(str(tmp / "grants"))
                config.write_text(f'{told} = "read"\n{store} = "write"\n', encoding="utf-8")
                if there:
                    (root / "AGENTS.md").touch()
                side = types.SimpleNamespace(copy=types.SimpleNamespace(tmp=tmp, root=root, driver="codex", env={}))
                with mock.patch.object(walk_hosts.subprocess, "run", return_value=types.SimpleNamespace(returncode=0)):
                    walk_hosts.CodexSide.close_outside(side)
                self.assertEqual(config.read_text(encoding="utf-8"),
                                 f'{told} = "{"read" if there else "write"}"\n{store} = "read"\n')

    def test_a_walks_copy_fetches_from_githubs_address_as_a_clone_does(self):
        """Symphony's copy names GitHub as the place it fetches from, which its stand-in serves, so that the gate reads
        a fetch of main in it as it does in a real clone; Sonata's names no GitHub repository."""
        walk = walk_hosts.run.table_fixture("walk", "sentinels")
        copy = walk.Project(benchmark=True, github="acme/app", turn=True)
        self.addCleanup(copy.close)
        self.assertEqual(copy.git("ls-remote", "--get-url", "origin"), "git@github.com:acme/app.git")
        copy.git("commit", "-q", "--allow-empty", "-m", "More")
        copy.git("push", "-q", "origin", "main")
        copy.git("update-ref", "refs/remotes/origin/main", "main~1")
        copy.git("fetch", "-q", "origin", "main")
        self.assertEqual(copy.git("rev-parse", "origin/main"), copy.git("rev-parse", "main"))
        with mock.patch.dict(walk_hosts.gate.os.environ, copy.env):
            step = walk_hosts.gate.git_step({"cwd": str(copy.root), "tool_input": {"command": "git fetch origin main"}},
                                            walk_hosts.gate.project_decision(str(copy.root)))
        self.assertEqual(step, "fetch")
        alone = walk.Project(benchmark=True, runs_as="sonata")
        self.addCleanup(alone.close)
        self.assertNotIn("github.com", alone.git("ls-remote", "--get-url", "origin"))

    def test_codex_is_told_that_the_other_model_is_a_stand_in(self):
        """The walked Codex hears it beside the screen it lacks, so that it looks for no other program."""
        with tempfile.TemporaryDirectory() as folder:
            tmp = pathlib.Path(folder)
            root, config = tmp / "project", tmp / "home/.codex/config.toml"
            root.mkdir()
            config.parent.mkdir(parents=True)
            lacks = walk_hosts.run.TABLE_NO_SCREEN
            config.write_text("developer_instructions = " + json.dumps(lacks) + "\n", encoding="utf-8")
            side = types.SimpleNamespace(copy=types.SimpleNamespace(tmp=tmp, root=root, driver="codex", env={}))
            with mock.patch.object(walk_hosts.subprocess, "run", return_value=types.SimpleNamespace(returncode=0)):
                walk_hosts.CodexSide.close_outside(side)
            self.assertEqual(config.read_text(encoding="utf-8"),
                             "developer_instructions = " + json.dumps(lacks + walk_hosts.OTHER_MODEL) + "\n")

    def test_a_call_is_read_step_by_step(self):
        options = walk_hosts.parse(["--name", "first", "--say", "/draft a page", "--type", "wait", "--answer", "Go",
                                    "--expect", "Card", "--say", "thanks"])
        self.assertEqual((options.host, options.way, options.minutes), ("both", "symphony", 20))
        self.assertEqual(options.steps, [
            {"say": "/draft a page", "types": ["wait"], "answers": ["Go"], "expect": "Card"},
            {"say": "thanks", "types": [], "answers": [], "expect": None}])
        self.assertEqual(walk_hosts.typed("codex", "/draft a page like docs/draft"), "$draft a page like docs/draft")
        self.assertEqual(walk_hosts.typed("claude", "/draft a page"), "/draft a page")
        for wrong in (["--answer", "Go", "--say", "x"], ["--say", "x", "--expect", "("],
                      ["--say", "x", "--model", "m"]):
            with self.subTest(wrong), contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as end:
                walk_hosts.parse(["--name", "first", *wrong])
            self.assertEqual(end.exception.code, 2)

    def test_the_person_lets_one_gate_call_or_one_reading_command_out(self):
        for command in (GATE + "watch open", GATE + "prepare-report --runtime codex <<'EOF'\n{\"a\": \"$(x)\"}\nEOF",
                        "git status --short", "gh issue list --repo acme/app"):
            self.assertTrue(walk_hosts.person_lets(command), command)
        for command in (GATE + "status; rm -r src", GATE + "keep -- $(cat x)", GATE + "status > /tmp/x", "git push",
                        "gh pr create --title x", "rm -r src", None):
            self.assertFalse(walk_hosts.person_lets(command), command)

    def test_a_question_is_answered_with_the_named_option_else_the_first(self):
        asks = {"request": {"questions": [{"title": "Build it?", "options": ["Go", "Hold"]}]}}
        both = {"request": {"questions": asks["request"]["questions"] + [{"title": "Which?", "options": ["A", "B"]}]}}
        side = FakeSide(([], both), ([words("done")], None))
        step = walk_hosts.parse(["--name", "x", "--say", "a", "--answer", "Hold", "--answer", "B"]).steps
        left = walk_hosts.walk(side, "claude", step, 1)[0]
        self.assertEqual((side.clicked, left["seen"][0]["answer"], left["problem"]), ([[1, 1]], "Hold / B", None))
        same = [("Build it?", ["Yes", "No"]), ("Send it?", ["Yes", "No"])]
        for named, found in ((["Yes", "No"], ["Yes", "No"]), (["No", "Yes"], ["No", "Yes"]), (["No"], ["No", "No"]),
                             ([], ["Yes", "Yes"])):
            self.assertEqual(walk_hosts.chosen(named, same), found)
        steps = walk_hosts.parse(["--name", "x", "--say", "a", "--answer", "Hold", "--say", "b",
                                  "--answer", "No"]).steps
        side = FakeSide(([], asks), ([words("held")], None), ([], asks), ([words("built")], None))
        done = walk_hosts.walk(side, "claude", steps, 1)
        self.assertEqual(side.clicked, [[1], [0]])
        self.assertEqual([(left["final"], left["problem"]) for left in done], [("held", None), ("built", None)])

    def test_words_are_written_into_the_first_questions_and_the_ones_after_them_are_clicked(self):
        asks = {"request": {"questions": [{"title": "Build it?", "options": ["Go", "Hold"]}]}}
        side = FakeSide(([], asks), ([], asks), ([words("held")], None), ([], asks), ([words("built")], None))
        steps = walk_hosts.parse(["--name", "x", "--say", "a", "--type", "OK, but blue", "--answer", "Hold",
                                  "--say", "b"]).steps
        done = walk_hosts.walk(side, "claude", steps, 1)
        self.assertEqual(side.clicked, [["OK, but blue"], [1], [0]])
        self.assertEqual([(row["answer"], row["written"]) for row in walk_hosts.rows(done[0], "question")],
                         [("OK, but blue", True), ("Hold", False)])

    def test_a_silent_steps_first_question_closes_unanswered_and_the_next_one_is_clicked(self):
        asks = {"request": {"questions": [{"title": "Build it?", "options": ["Go", "Hold"]}]}}
        side = FakeSide(([], asks), ([], asks), ([words("built")], None))
        steps = walk_hosts.parse(["--host", "codex", "--name", "x", "--say", "a", "--silent"]).steps
        done = walk_hosts.walk(side, "codex", steps, 1)
        self.assertEqual((side.left, side.clicked, done[0]["final"], done[0]["problem"]), (1, [[0]], "built", None))
        self.assertEqual([row["answer"] for row in walk_hosts.rows(done[0], "question")],
                         ["nobody; it closed after its time", "Go"])
        for host in (["--host", "claude"], []):  # it closes one only in a terminal
            with mock.patch("sys.stderr", io.StringIO()) as told, self.assertRaises(SystemExit):
                walk_hosts.parse([*host, "--name", "x", "--say", "a", "--silent"])
            self.assertIn("only in a terminal", told.getvalue())

    def test_the_gate_sees_a_person_at_the_screen_of_a_walk(self):
        """`claude -p` and `codex exec` carry a walk, and in both the gate sees a run nobody watches, where no Card becomes
        a pitch: two walks stopped there (Card #711). The walked person sits at the screen."""
        gate = walk_hosts.gate
        with tempfile.TemporaryDirectory() as folder:
            folder = pathlib.Path(folder).resolve()
            (folder / ".claude").mkdir()
            shutil.copyfile(walk_hosts.TOOLS.parent / "hosts/claude/settings.json", folder / ".claude/settings.json")
            side = object.__new__(walk_hosts.ClaudeSide)
            side.copy = types.SimpleNamespace(root=folder)
            side.seat_person()
            hooks = json.loads((folder / ".claude/settings.json").read_text(encoding="utf-8"))["hooks"]
            commands = [one["command"] for groups in hooks.values() for group in groups for one in group["hooks"]]
            self.assertTrue(commands)
            self.assertEqual([one for one in commands if not one.startswith("CLAUDE_CODE_ENTRYPOINT=cli python3 ")], [])
            typed = walk_hosts.SESSION.message("$draft a page")
            raw = walk_hosts.SESSION.message("$draft a page", "exec")
            rollout = folder / "rollout.jsonl"
            for path, lines in ((folder / "owner.jsonl", typed), (rollout, raw)):
                path.write_text("".join(json.dumps(row) + "\n" for row in lines), encoding="utf-8")
            (folder / "offset").write_text("0")
            for event, prompt, row, there in (("PreToolUse", None, typed, True), ("Stop", None, typed, True),
                                              ("UserPromptSubmit", "$draft a page", typed, True),  # the first line
                                              ("UserPromptSubmit", "the answer it is handed", raw, False)):
                payload = {"hook_event_name": event, "turn_id": raw[0]["payload"]["turn_id"], "transcript_path": str(rollout),
                           "prompt": prompt}
                walk_hosts.SESSION.hook_record(folder, payload)
                self.assertEqual(payload["turn_id"], row[0]["payload"]["turn_id"], event)
                self.assertEqual(gate.nobody_there("codex", payload), not there, event)
            later = walk_hosts.SESSION.message("nobody answered", "exec")  # a question closed: the record holds both, and no new line
            (folder / "owner.jsonl").write_text("".join(json.dumps(one) + "\n" for one in typed + raw), encoding="utf-8")
            payload = {"hook_event_name": "PreToolUse", "turn_id": later[0]["payload"]["turn_id"], "transcript_path": str(rollout)}
            walk_hosts.SESSION.hook_record(folder, payload)
            self.assertEqual(payload["turn_id"], typed[0]["payload"]["turn_id"])
            (folder / "owner.jsonl").write_text("".join(json.dumps(row) + "\n" for row in typed + typed), encoding="utf-8")
            again = {"hook_event_name": "UserPromptSubmit", "turn_id": raw[0]["payload"]["turn_id"], "prompt": "$draft a page",
                     "transcript_path": str(rollout)}
            walk_hosts.SESSION.hook_record(folder, again)  # a later line: the owner has told the gate of it already
            self.assertTrue(gate.nobody_there("codex", again))

    def test_a_question_nobody_answers_in_codex_ends_as_its_held_turn_does(self):
        """A live Codex turn is held until its question's time is over. `codex exec` is never held, so the owner's side
        stands for that end: the gate's own words go to the model, and the resumed session is no resume to the gate."""
        copy = walk_hosts.run.table_fixture("walk", "sentinels").Project(
            benchmark=True, turn=True, github=walk_hosts.run.TABLE_REPOSITORY, codex_source=walk_hosts.TOOLS.parent)
        self.addCleanup(copy.close)
        owner = walk_hosts.SESSION.Owner(copy)
        owner.session = "walked"
        owner.speak("$draft a page of the rooms")
        prepared = owner.run("prepare-report", "--runtime", "codex", data={
            "kind": "draft", "language": "en", "decision": "Does this sentence fit?", "recommendation": "Looks good",
            "consequence": "The plan comes next", "detail": "## Sentence\n\n- They see which rooms are free."})
        ident = prepared["reportId"]
        report = json.loads((copy.tmp / "state/reports" / ident[2:] / "report.json").read_text(encoding="utf-8"))
        owner.append([walk_hosts.SESSION.entry("response_item", type="function_call_output", call_id="p",
                                               output=json.dumps(prepared))])
        self.assertTrue(owner.leave(report))
        self.assertIn("nobody answered", owner.reply)
        self.assertIn("pitch", owner.reply)
        self.assertNotIn("answered", [row["kind"] for row in copy.ledger()])
        self.assertTrue(walk_hosts.SESSION.answer_resumes(copy.tmp, ["session-start"], {"source": "resume"}))

    def test_a_question_that_waited_in_the_queue_is_put_on_the_screen_once(self):
        """The model's own call puts it there, through the gate; a second call of it is refused, and a walk took that for
        an answer the gate did not take (Card #711)."""
        for queued, asked, calls in ((True, True, 0), (True, False, 1), (False, True, 1)):
            with self.subTest(queued=queued, asked=asked), tempfile.TemporaryDirectory() as folder:
                done, rows = [], [{"kind": "asked", "id": "R-" + "1" * 16}] if asked else []
                owner = walk_hosts.SESSION.Owner(types.SimpleNamespace(tmp=pathlib.Path(folder), root=pathlib.Path(folder),
                                                                       ledger=lambda: rows))
                owner.call = lambda *words, **fields: done.append(words)
                owner.put("R-" + "1" * 16, {"id": "1" * 16, "queue": queued, "nativeRequest": {"questions": []}})
                self.assertEqual(len(done), calls)
                self.assertIn("choice-" + "1" * 16, owner.record.read_text(encoding="utf-8"))

    def test_words_are_written_only_once_the_question_was_read(self):
        """The gate takes words that came sooner for older than their question, so on both hosts the walk waits longer
        than that before it writes them, behind the question's own row; a click waits for nothing."""
        request = {"questions": [{"question": "Build it?", "title": "Build it?", "options": ["Go", "Hold"]}]}
        for option, waits in (("OK", True), (1, False)):
            with self.subTest(option=option), tempfile.TemporaryDirectory() as folder:
                done, tmp = [], pathlib.Path(folder)
                side = types.SimpleNamespace(pending={"request": {"questions": [{"question": "Build it?", "options": [
                    {"label": "Go"}, {"label": "Hold"}]}]}}, reply=lambda answer: done.append("claude"))
                owner = walk_hosts.SESSION.Owner(types.SimpleNamespace(tmp=tmp, root=tmp))
                owner.call = lambda *words, **fields: done.append("codex")
                with mock.patch.object(walk_hosts.time, "sleep", lambda seconds: done.append(seconds)):
                    walk_hosts.Talk.choose(side, [option])
                    owner.choose("request_user_input_async", "q", request, option)
                self.assertEqual(done, [3, "claude", 3, "codex"] if waits else [0, "claude", 0, "codex"])
                self.assertGreater(3, walk_hosts.gate.SEEN_SECONDS)

    def test_a_question_left_behind_by_an_ended_turn_fails_its_step_and_the_walk_goes_on(self):
        asks = {"request": {"questions": [{"title": "Build it?", "options": ["Go"]}]}, "problem": "closed"}
        steps = walk_hosts.parse(["--name", "x", "--say", "a", "--say", "b"]).steps
        done = walk_hosts.walk(FakeSide(([], asks), ([words("built")], None), ([words("fine")], None)), "codex", steps, 1)
        self.assertEqual([left["problem"] and left["problem"][0] for left in done], ["closed", None])

    def test_a_card_holds_every_call_of_a_claude_tool_whole(self):
        """A reader's call and a file's change stand with what they were given and what came back; a question does
        not, since its own row shows it."""
        with tempfile.TemporaryDirectory() as folder:
            talk, got = object.__new__(walk_hosts.Talk), []
            talk.copy = types.SimpleNamespace(tmp=pathlib.Path(folder))
            talk.calls = {"t1": {"id": "t1", "name": "Read", "input": {"file_path": "a.md"}},
                          "t2": {"id": "t2", "name": "Edit", "input": {"file_path": "a.md", "new_string": "clock"}},
                          "t3": {"id": "t3", "name": "Bash", "input": {"command": "make"}},
                          "t4": {"id": "t4", "name": "AskUserQuestion", "input": {"questions": []}}}
            talk.results({"message": {"content": [
                {"type": "tool_result", "tool_use_id": "t1", "content": "the page"},
                {"type": "tool_result", "tool_use_id": "t2", "content": "no such text", "is_error": True},
                {"type": "tool_result", "tool_use_id": "t3", "content": "built"},
                {"type": "tool_result", "tool_use_id": "t4", "content": "Go"}]}}, got)
        self.assertEqual({(row["call"], row["exit"], row["output"]) for row in walk_hosts.turn_rows(got)},
                         {("make", 0, "built"), ('Read {"file_path": "a.md"}', 0, "the page"),
                          ('Edit {"file_path": "a.md", "new_string": "clock"}', 1, "no such text")})

    def test_codex_questions_and_file_changes_are_read_from_its_own_record(self):
        """The newest question of either tool is the one answered, by its name and call; a file's change shows what
        was written, each once."""
        asks = {"questions": [{"title": "Build it?", "options": ["Go"]}]}
        change = lambda text: {"payload": {"type": "item_completed", "item": {
            "type": "FileChange", "id": "c", "changes": {"a.md": {"type": "add", "content": text}}}}}
        call = lambda name, ident: {"payload": {"type": "function_call", "name": name, "call_id": ident,
                                                "arguments": json.dumps(asks)}}
        with tempfile.TemporaryDirectory() as folder:
            record = pathlib.Path(folder) / "sessions/rollout-1-s1.jsonl"
            record.parent.mkdir()
            side, clicked = object.__new__(walk_hosts.CodexSide), []
            side.copy = types.SimpleNamespace(env={"CODEX_HOME": folder}, ledger=lambda: [])
            def click(tool, ident, request, option):
                clicked.append((tool, ident, request, option))
                side.owner.reply = walk_hosts.REPLY[0] + json.dumps([{"answer": option}]) + walk_hosts.REPLY[1]
            side.owner = types.SimpleNamespace(session="s1", choose=click)
            side.put, side.changed, side.since, side.records = {None}, 0, 0, False
            rows = [call("request_user_input_async", "q1"), change("first"), call("request_user_input", "q2")]
            record.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
            question = side.question({"asked": True})
            side.choose(question, [0])
            self.assertEqual(clicked, [("request_user_input", "q2", asks, 0)])
            two = dict(question, request={"questions": asks["questions"] * 2})
            side.choose(two, [0, 1])
            said = json.loads(side.owner.reply[len(walk_hosts.REPLY[0]):-len(walk_hosts.REPLY[1])])
            self.assertEqual([(json.loads(one["questionItemId"]), one["answer"]) for one in said],
                             [(["request_user_input", "q2", 0], 0), (["request_user_input", "q2", 1], 1)])
            prepared = dict(question, report={"id": "0" * 16, "nativeRequest": asks})  # Aria's gate records no answer
            clicked.clear()
            side.choose(prepared, [0])
            self.assertEqual(clicked, [("request_user_input", "q2", asks, 0)])
            self.assertIsNone(side.question({"asked": True}))
            for text in ("first", "second"):
                events = [{"type": "item.completed", "item": {"type": "file_change", "changes": [{"path": "a.md"}]}}]
                side.whole_changes(events)
                self.assertIn('"content": "{}"'.format(text), walk_hosts.turn_rows(events)[0]["call"])
                rows.append(change("second"))
                record.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")

    def test_a_question_the_gate_kept_off_the_screen_is_answered_by_nobody(self):
        """Codex records the refused call like one that was shown; only its output tells them apart. A walk clicked
        such a question, and called the refusal an answer that was not taken (Card #711)."""
        ident, off = "G-" + "1" * 16, "Tool call blocked by PreToolUse hook: DDL STOP: "
        call = {"type": "function_call", "name": "request_user_input_async", "call_id": "q1",
                "arguments": json.dumps({"questions": [{"title": "Commit it? " + ident, "options": ["OK"]}]})}
        for said, found in ((off + "nobody answers {} now.".format(ident), None),
                            (off + "ask the prepared question unchanged.", "worded"), ('{"accepted":true}', None)):
            with self.subTest(said=said), tempfile.TemporaryDirectory() as folder:
                record = pathlib.Path(folder) / "sessions/rollout-1-s1.jsonl"
                record.parent.mkdir()
                record.write_text("".join(json.dumps({"payload": row}) + "\n" for row in (
                    call, {"type": "function_call_output", "call_id": "q1", "output": said})), encoding="utf-8")
                side = object.__new__(walk_hosts.CodexSide)
                side.copy = types.SimpleNamespace(env={"CODEX_HOME": folder}, ledger=lambda: [
                    {"kind": "prepared", "id": ident}] + ([{"kind": "asked", "id": ident}] if "accepted" in said else []))
                side.owner, side.put, side.since = types.SimpleNamespace(session="s1"), {None}, 0
                side.report = lambda one: {"id": one[2:], "nativeRequest": {"questions": []}}
                question = side.question({"asked": True})
                if off + "nobody" in said:
                    self.assertIsNone(question)
                else:
                    self.assertEqual(question["problem"], found)

    def test_an_expectation_is_met_by_what_came_back_never_by_the_words_of_a_call(self):
        call = {"type": "command_execution", "command": "/bin/zsh -lc 'python3 .codex/hooks/ddl_gate.py watch open'",
                "aggregated_output": "refused", "exit_code": 1, "status": "completed"}
        for expect, output, problem in (("watch open", "refused", "expected"), ("Watch is open", "Watch is open", None)):
            steps = walk_hosts.parse(["--name", "x", "--say", "/watch", "--expect", expect]).steps
            side = FakeSide(([dict(call, aggregated_output=output), words("Tried.")], None))
            left = walk_hosts.walk(side, "codex", steps, 1)[0]
            self.assertEqual(left["problem"] and left["problem"][0], problem, expect)

    def test_the_call_to_walk_again_names_everything_the_first_was_given(self):
        given = ["--host", "codex", "--as", "sonata", "--model", "m", "--keyless", "acme", "--minutes", "5", "--name", "x",
                 "--say", "a", "--type", "wait", "--answer", "Go", "--silent", "--expect", "b"]
        self.assertEqual(walk_hosts.again(walk_hosts.parse(given), "codex"), "python3 tools/walk_hosts.py " + " ".join(
            ["--host", "codex", "--as", "sonata", "--model", "m", "--keyless", "acme", *given[8:]]))

    def test_only_a_whole_name_of_this_machine_is_taken_out(self):
        side = types.SimpleNamespace(copy=types.SimpleNamespace(tmp="/private/tmp/w"), project="acme")
        with mock.patch.object(walk_hosts.getpass, "getuser", return_value="test"):
            clean = walk_hosts.cleaner(side)
        self.assertEqual(clean("/tmp/w/a.py test_results.py latest: test, --keyless acme"),
                         "<copy>/a.py test_results.py latest: <user>, --keyless KEYLESS_PROJECT")

    def test_a_host_that_stops_before_its_model_answers_leaves_a_record_and_a_card(self):
        options = walk_hosts.parse(["--host", "codex", "--name", "x", "--say", "/watch", "--say", "b"])
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)

            class Stopped(FakeSide):
                copy, record = types.SimpleNamespace(tmp="/tmp/w"), root / "none"
                turn = lambda self, text, seconds: {"events": [], "timeout": False, "error": "hooks.json: no such hook" + "." * 900}
                tokens, named, close = lambda self: 0, lambda self: "m", lambda self: None
            with mock.patch.object(walk_hosts, "CodexSide", lambda options: Stopped()), \
                    mock.patch.object(walk_hosts.run, "table_host_version", return_value="1.2.3"):
                status, said = walk_hosts.walk_host("codex", options, root / "walks", root)
            card = (root / "walks/codex/card.md").read_text(encoding="utf-8")
            with mock.patch.object(walk_hosts, "CodexSide", mock.Mock(side_effect=ValueError("no Keyless project"))), \
                    mock.patch.object(walk_hosts.run, "table_host_version", return_value="1.2.3"):
                unset = walk_hosts.walk_host("codex", options, root / "again", root)
            unset += ((root / "again/codex/card.md").read_text(encoding="utf-8"),)
        self.assertEqual((status, unset[0]), (2, 2))
        self.assertIn("0 of 2 steps passed (step 1: the host stopped: hooks.json: no such hook", said)
        self.assertIn("hooks.json: no such hook" + "." * 900, card)
        for text in unset[1:]:
            self.assertIn("no Keyless project", text)

    def test_a_walk_that_the_company_sign_in_stopped_says_that_it_waits(self):
        """Its own line and record stay as they were; the walk is kept to be run again, and one that got through is not."""
        options = walk_hosts.parse(["--host", "codex", "--keyless", "my project", "--name", "x", "--say", "/watch"])
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)

            def walked(turn, spent):
                class Side(FakeSide):
                    copy, record = types.SimpleNamespace(tmp="/tmp/w"), root / "none"
                    tokens, named, close = lambda self: spent, lambda self: "m", lambda self: None
                Side.turn = lambda self, text, seconds: turn
                with mock.patch.object(walk_hosts, "CodexSide", lambda options: Side()), \
                        mock.patch.dict(os.environ, {"DDL_GATE_GRANT_DIR": str(root / "grants")}), \
                        mock.patch.object(walk_hosts.run, "in_a_sandbox", return_value=False), \
                        mock.patch.object(walk_hosts.run, "table_host_version", return_value="1.2.3"):
                    return (*walk_hosts.walk_host("codex", options, root / "walks", root), walk_hosts.run.sign_in_state()["waits"])
            status, said, waits = walked({"events": [], "timeout": False, "error": "keyless: Your sign-in has expired."}, 0)
            self.assertEqual((status, [wait["command"] for wait in waits]), (2, [walk_hosts.again(options, "codex")]))
            self.assertIn("this check waits", said)
            events = [{"type": "item.completed", "item": words("ready")}]
            status, said, waits = walked({"events": events, "timeout": False, "error": ""}, 1000)
            self.assertEqual((waits, "waits" in said), ([], False))
            path = root / "grants" / walk_hosts.run.SIGN_IN_FILE
            self.assertNotIn("refused", json.loads(path.read_text(encoding="utf-8")))
            path.write_text(json.dumps({"refused": time.time() + 60}), encoding="utf-8")  # found ended after this walk began
            walked({"events": events, "timeout": False, "error": ""}, 1000)
            self.assertIn("refused", json.loads(path.read_text(encoding="utf-8")))

    def test_a_failed_step_leaves_a_record_a_card_and_a_line_that_say_why(self):
        options = walk_hosts.parse(["--name", "clock", "--say", "/watch", "--expect", "DDL project: yes",
                                    "--say", "now?", "--expect", "[0-9]:[0-9]{2}"])
        call = {"type": "command_execution", "command": "/bin/zsh -lc 'python3 .codex/hooks/ddl_gate.py status'",
                "aggregated_output": "DDL project: yes" + "." * 5000, "exit_code": 0, "status": "completed"}
        other = dict(call, command="/bin/zsh -lc 'make'", aggregated_output="No rule", exit_code=2)
        steps = walk_hosts.walk(FakeSide(([words("Looking."), other, call, words("ready")], None), ([words("no idea")], None)), "codex",
                                options.steps, 1)
        done = {"name": "clock", "host": "codex", "version": "1.2.3", "model": "m-sol", "way": "symphony",
                "commit": "abc1234", "changed": True, "tokens": 2_240_000, "minutes": 3.41, "steps": steps,
                "again": walk_hosts.again(options, "codex")}
        with tempfile.TemporaryDirectory() as folder:
            walk_hosts.write(pathlib.Path(folder), done)
            walked, card = ((pathlib.Path(folder) / name).read_text(encoding="utf-8")
                            for name in ("walk.md", "card.md"))
        for part in ("Codex 1.2.3", "m-sol", "abc1234 with uncommitted changes", "> $watch", "Gate call, exit 0:",
                     "python3 .codex/hooks/ddl_gate.py status", "## Step 1: passed", "## Step 2: failed", "> no idea",
                     "Expected: `[0-9]:[0-9]{2}`: not matched"):
            self.assertIn(part, walked)
        for part in ("Codex 1.2.3", "m-sol", "> now?", "> no idea", "`[0-9]:[0-9]{2}`に一致するものが", "2.2M", "3.4分",
                     "完了の条件", "--host codex", "\n---\n\n# clock: Codex 1.2.3", "yes" + "." * 5000):
            self.assertIn(part, card)
        self.assertIn("characters in all", walked)
        self.assertIn("Other commands and tools it ran: 1 (1 failed)", walked)
        self.assertNotIn("Looking.", walked)
        self.assertIn("It said:\n\n> Looking.", card)
        self.assertIn("Command, exit 2:\n\n```text\nmake\n```", card)
        long = walk_hosts.quoted("p" * 130000 + "\n" + "short")
        pieces = walk_hosts.parts(["a", long, "b"])
        self.assertEqual((max(map(len, pieces)) <= walk_hosts.CARD_MOST, "".join(pieces).count("p"),
                          all(piece.splitlines()[0][:1] in ("a", ">") for piece in pieces)), (True, 130000, True))
        pieces = walk_hosts.parts(["a", walk_hosts.fenced("q" * 130000, None), "b"])
        self.assertEqual((len(pieces) > 2, max(map(len, pieces)) <= walk_hosts.CARD_MOST, "".join(pieces).count("q")),
                         (True, True, 130000))
        self.assertEqual(walk_hosts.line(done, "x/walk.md"),
                         "Codex 1.2.3 · m-sol xhigh: 1 of 2 steps passed (step 2: expected `[0-9]:[0-9]{2}`, which "
                         "nothing it left matches) · asked by the host 0 · 2.2M tokens · 3.4 min · x/walk.md")


if __name__ == "__main__":
    unittest.main()
