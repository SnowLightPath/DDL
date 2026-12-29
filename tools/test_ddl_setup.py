#!/usr/bin/env python3
"""Installer/configuration integration tests, using disposable homes and projects only.

Run separately from doctor: python3 -I tools/test_ddl_setup.py. Doctor runs the gate suite,
never this suite, so its install/doctor/uninstall rehearsal cannot recurse. Hook dispatch
uses the saved runtime matchers and commands; payload tool commands are never executed.
The installer links and copies the generated dist/ of this checkout, so the suite builds it
from the source (tools/build.py) before the first test.
"""
import argparse
import contextlib
import datetime
import errno
import hashlib
import importlib.util
import io
import itertools
import json
import os
import pathlib
import re
import shlex
import shutil
import subprocess
import sys
import stat
import tempfile
import time
import unittest
import urllib.parse
import warnings
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "bin"), str(ROOT / "tools/fixtures")]
import ddl_setup  # noqa: E402
import made_once  # noqa: E402

SETUP = ROOT / "bin/ddl_setup.py"
BUILD = ROOT / "tools/build.py"


def setUpModule():
    """RUNTIMES point into dist/: generate it from the source before installing from this checkout."""
    if not BUILD.is_file():
        raise unittest.SkipTest("tools/build.py missing: dist/ cannot be built for the installer")
    spec = importlib.util.spec_from_file_location("ddl_build", BUILD)
    build = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(build)
    if not hasattr(build, "write"):
        raise unittest.SkipTest("tools/build.py lacks write() yet: dist/ cannot be built for the installer")
    build.write(ROOT)
FIXTURES = ROOT / "tools/fixtures"
AUDIT = "== exit audit"
STARTUP = "== start-up (Claude Code)"
# doctor's two Turn lines in a DDL project whose notebook has no `## Turn` and whose files lack the guidance Turn line.
NO_TURN = ["info      Turn contract: none", "info      Turn line: none"]
# What a gate prints for `context --startup`, and the two fields a gate with limits adds to it.
SIZES = {"host": "claude", "startup": {"notebook": 31000, "guidance": 9000, "userGuidance": 15210, "memory": "not measured",
                                       "skills": {"count": 20, "bytes": 5972, "plugins": "not measured",
                                                  "switchedOff": "not measured"}},
         "notebookForm": "outline", "notebookWhole": 90000, "notebookLine": "outline",
         "notMeasured": ["startup.memory", "startup.skills.plugins", "startup.skills.switchedOff"]}
# What the skills' line adds for that gate: its sizes leave out the first and include the second.
SKILLS_UNMEASURED = "; those of plugins not measured; those the host's settings switch off are included, how many not measured"
LIMITS = {"notebook": 48000, "guidance": 12000, "userGuidance": 12000, "memory": 6000, "skills": 8000}


def summary(exits, wrappers, counted="not counted", unaudited=0):
    """The exit audit's summary line, the one before doctor's last line."""
    unread = f", {unaudited} not audited" if unaudited else ""
    return f"info      exit audit: {exits} exit, {wrappers} wrapper{unread} in user settings ({counted})"


def gate_module():
    """The gate's code tools/ddl_gate_core.py as a module (read only): the mandate store doctor checks must be the gate's."""
    spec = importlib.util.spec_from_file_location("ddl_gate_for_setup_test", ROOT / "tools/ddl_gate_core.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ROOT_USER = hasattr(os, "geteuid") and os.geteuid() == 0  # file modes do not stop root: those tests are skipped


REPORT = "+++DDL_REPORT\n\n## Realize report\n\nAwaiting approval."
# The gate's files in each runtime's hooks/: the entry the settings name, the code it loads, the Run subcommands.
GATE_FILES = ("ddl_gate.py", "ddl_gate_core.py", "ddl_run.py")
# Beside them: the VERSION, the list of field notes and, when this checkout has a release tag, the newest one (a build
# writes no RELEASE without one).
HOOK_FILES = GATE_FILES + ("ddl_ice.py", "ddl_usage.py", "VERSION", "field_notes.json") + (
    ("RELEASE",) if ddl_setup.build_module().newest_release(ROOT) else ())
# The line doctor prints before its last when it ends not OK: a link to a new public issue with what it found.
FIELD_NOTE_LINK = "issues/new?template=field-note.yml"
# The Codex agent definitions are installed as regular files: this line, then the bytes of the file in dist/.
AGENTS = ("explorer", "worker")
COPY_MARK = b"# DDL's installed copy: the next DDL install overwrites this file.\n"
OPENCODE_FILES = ("ddl/guidance.md", "ddl/start.sh",
                  "ddl/page.sh", "ddl/pages", "plugins/ddl.js")
RUNTIMES = {
    "claude": {"home": ".claude", "settings": "settings.json", "project_settings": ".claude/settings.json",
               "instruction": ".claude/CLAUDE.md", "gate": ".claude/hooks/ddl_gate.py", "dist": "dist/claude/.claude",
               "legacy_matcher": "^(Edit|Write|NotebookEdit|Bash|Agent|SendMessage|TaskCreate|TaskUpdate|mcp__.*)$"},
    "codex": {"home": ".codex", "settings": "hooks.json", "project_settings": ".codex/hooks.json",
              "instruction": "AGENTS.md", "gate": ".codex/hooks/ddl_gate.py", "dist": "dist/codex/.codex",
              "legacy_matcher": "^(apply_patch|Bash|shell|exec_command|local_shell|shell_command|spawn_agent|mcp__.*)$"},
}


class SetupTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="ddl setup test ")
        self.addCleanup(self.tmp.cleanup)
        self.base = pathlib.Path(self.tmp.name)
        self.home = self.base / "home"
        self.home.mkdir()
        self.state = self.base / "state"
        # The durable mandate store is isolated like the state directory: no test reaches the real one.
        self.grants = self.base / "grants"
        self.env = dict(os.environ, HOME=str(self.home), CODEX_HOME=str(self.home / ".codex"),
                        DDL_GATE_STATE_DIR=str(self.state), DDL_GATE_GRANT_DIR=str(self.grants), TMPDIR=str(self.base),
                        XDG_CONFIG_HOME=str(self.home / ".config"), XDG_CACHE_HOME=str(self.home / ".cache"),
                        XDG_STATE_HOME=str(self.home / ".local/state"))
        for name in ("SSL_CERT_FILE", "PIP_CERT", "PIP_USE_DEPRECATED", "REQUESTS_CA_BUNDLE", "OPENCODE_CONFIG_DIR"):
            self.env.pop(name, None)  # DDL's own settings put them into the shell this suite may run in
        # A worker the runner started carries the mark of its item, and a gate that reads it starts without the
        # notebook: the installed gate under test is nobody's worker, whoever runs this suite.
        self.env.pop("DDL_RUNNER_ITEM", None)
        # DDL installs no Codex rule, so nothing runs the Codex executable: a stand-in on PATH logs any call.
        self.fake_bin = self.base / "bin"
        self.fake_bin.mkdir()
        codex = self.fake_bin / "codex"
        codex.write_text(
            "#!/usr/bin/env python3\n"
            "import json, os, pathlib, sys\n"
            "with pathlib.Path(os.environ['DDL_TEST_CODEX_LOG']).open('a') as log:\n"
            "    log.write(json.dumps(sys.argv[1:]) + '\\n')\n"
            "sys.exit(2)\n")
        codex.chmod(0o755)
        self.codex_log = self.base / "codex-calls.jsonl"
        self.env.update(PATH=str(self.fake_bin) + os.pathsep + os.environ.get("PATH", ""),
                        DDL_TEST_CODEX_LOG=str(self.codex_log))

    def cli(self, command, *options, expected=0):
        proc = subprocess.run([sys.executable, "-I", str(SETUP), command, *options],
                              env=self.env, cwd=self.base, capture_output=True, text=True, timeout=900)
        self.assertEqual(proc.returncode, expected, proc.stdout + proc.stderr)
        return proc.stdout

    def settings_path(self, runtime):
        rt = RUNTIMES[runtime]
        return self.home / rt["home"] / rt["settings"]

    def read_settings(self, runtime):
        return json.loads(self.settings_path(runtime).read_text())

    def install(self):
        return self.cli("install", "--claude", "--codex")

    def write_settings(self, runtime, data):
        path = self.settings_path(runtime)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data) + "\n")

    def allow(self, *rules):
        """Set permissions.allow of the Claude Code user settings, keeping every other entry."""
        path = self.settings_path("claude")
        settings = json.loads(path.read_text()) if path.exists() else {}
        settings.setdefault("permissions", {})["allow"] = list(rules)
        self.write_settings("claude", settings)

    def codex_file(self, name, text):
        path = self.home / ".codex" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return path

    def in_home(self, call, *args, **kwargs):
        """Run one installer function in this process against the disposable home: (result, output)."""
        out = io.StringIO()
        with mock.patch.dict(os.environ, self.env, clear=True), contextlib.redirect_stdout(out):
            result = call(*args, **kwargs)
        return result, out.getvalue()

    def audit(self, *runtimes, strict=False):
        """doctor's exit audit alone: (printed lines, the report with its counts)."""
        report = ddl_setup.Report()
        _, out = self.in_home(ddl_setup.doctor_exit_audit, list(runtimes) or list(RUNTIMES), report, strict)
        return out.splitlines(), report

    def doctor(self, *options, cwd=None):
        """The whole doctor in this process, run in `cwd` (the disposable base): (exit code, printed lines).

        Only the gate's own checks are replaced, its rules check and the examples of its reading (they take more
        than a minute, and one command-line test runs them for real); every other check runs as installed.
        """
        there, cwd = cwd or self.base, os.getcwd()
        os.chdir(there)
        try:
            with mock.patch.object(ddl_setup, "gate_suite", return_value=(True, "OK")), \
                    mock.patch.object(ddl_setup, "gate_rules", return_value=(True, "OK")):
                code, out = self.in_home(ddl_setup.main, ["doctor", *options])
        finally:
            os.chdir(cwd)
        return code, out.splitlines()

    def run_main(self, command, *options):
        """install or uninstall in this process: (exit code, printed text)."""
        return self.in_home(ddl_setup.main, [command, *options])

    def dispatch(self, config, event, payload, cwd, project=None):
        """Independent dispatch through the persisted matcher and command, including unknown tools."""
        env = dict(self.env, CLAUDE_PROJECT_DIR=str(project or cwd))
        payload = dict(payload, hook_event_name=event)
        matched, outputs = 0, []
        value = payload.get("tool_name", "") if event == "PreToolUse" else payload.get("source", "")
        for group in config["hooks"].get(event, []):
            matcher = group.get("matcher")
            if matcher not in (None, "", "*") and not re.search(matcher, value):
                continue
            for hook in group["hooks"]:
                if "ddl_gate.py" not in hook.get("command", ""):
                    continue
                matched += 1
                output = self.decided(hook["command"], payload, env, cwd)
                if output is not None:
                    outputs.append(output)
        self.assertEqual(matched, 1, f"{event}: expected exactly one matching DDL hook for {value!r}")
        return outputs

    def decided(self, command, payload, env, cwd, tries=5):
        """What the hook `command` answers (None: nothing), with a host's own time for it. An answer that says only
        that the time was up, or none in that time, tells nothing of the wiring: the call is sent again, and a test
        that got no other answer fails for that."""
        for _ in range(tries):
            try:
                proc = subprocess.run(command, shell=True, input=json.dumps(payload), env=env,
                                      cwd=cwd, capture_output=True, text=True, timeout=10)
            except subprocess.TimeoutExpired:
                continue
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(proc.stderr, "")
            output = json.loads(proc.stdout) if proc.stdout.strip() else None
            if not ddl_setup.out_of_time(output):
                return output
        self.fail(f"the machine was too busy: the hook ran out of time {tries} times")

    def payload(self, runtime, project, transcript, **fields):
        data = {"session_id": "setup-" + runtime, "turn_id": "turn-1", "transcript_path": str(transcript),
                "cwd": str(project), "permission_mode": "default", "tool_name": "FutureMutatingTool", "tool_input": {}}
        data.update(fields)
        return data

    def assert_denied(self, outputs):
        self.assertEqual(len(outputs), 1, outputs)
        self.assertEqual(outputs[0]["hookSpecificOutput"]["permissionDecision"], "deny")

    def lifecycle(self, runtime, config, project, nested):
        transcript = self.base / (runtime + "-transcript.jsonl")
        closed = FIXTURES / (runtime + "_closed_in_turn.jsonl")
        answered = FIXTURES / ("claude_dialog_answer.jsonl" if runtime == "claude" else "codex_question_answer.jsonl")
        shutil.copyfile(closed, transcript)
        data = self.payload(runtime, nested, transcript)
        self.assertEqual(self.dispatch(config, "Stop", dict(data, last_assistant_message=REPORT), nested, project), [])
        self.assert_denied(self.dispatch(config, "PreToolUse", data, nested, project))
        # While the STOP is pending only the prepared question may be asked; a bare question is denied.
        clarification = "AskUserQuestion" if runtime == "claude" else "request_user_input_async"
        outputs = self.dispatch(config, "PreToolUse", dict(data, tool_name=clarification), nested, project)
        self.assert_denied(outputs)
        self.assertEqual(outputs[0]["hookSpecificOutput"]["permissionDecisionReason"],
                         "DDL STOP: prepare the report and ask its question")
        self.assert_denied(self.dispatch(config, "PreToolUse", data, nested, project))
        if runtime == "codex":
            shutil.copyfile(FIXTURES / "codex_question_receipt.jsonl", transcript)
            self.assert_denied(self.dispatch(config, "PreToolUse", data, nested, project))
        # A native human answer is distinct from the receipt. Its configured prompt event clears the marker.
        shutil.copyfile(answered, transcript)
        prompt = dict(data, prompt="native question answer")
        # The prompt brings only the line that tells the time; nothing else, and no decision.
        said = self.dispatch(config, "UserPromptSubmit", prompt, nested, project)
        self.assertEqual([output["hookSpecificOutput"]["additionalContext"][:4] for output in said], ["Now "])
        self.assertFalse((self.state / (data["session_id"] + ".pending")).exists())
        self.assertEqual(self.dispatch(config, "PreToolUse", data, nested, project), [])

    def test_opencode_alone_is_installed_checked_and_taken_out(self):
        """OpenCode gets links to its pages, its plugin, which makes the commands, and the gate Claude Code runs, on a machine without
        Claude Code too, and that gate decides from there; what the person has there stays."""
        folder = self.home / ".config/opencode"
        for again in (False, True):
            code, out = self.run_main("install", "--opencode")
            self.assertEqual(code, 0, out)
            self.assertIn("Next: open your project in OpenCode and type /ddl", out)
            gate = [name for name in HOOK_FILES if (ROOT / "dist/claude/.claude/hooks" / name).exists()]
            count = len(OPENCODE_FILES) + len(gate)
            self.assertEqual(out.count("(unchanged)"), count if again else 0, out)
        for rel in OPENCODE_FILES:
            self.assertEqual(os.readlink(folder / rel), str(ROOT / "dist/opencode" / rel))
            self.assertTrue((folder / rel).exists(), rel)
        self.assertEqual(len(list((folder / "ddl/pages").glob("*.md"))), 11)
        for name in gate:
            self.assertEqual(os.readlink(folder / "ddl/hooks" / name), str(ROOT / "dist/claude/.claude/hooks" / name))
        project = self.base / "project"
        project.mkdir()

        def printed(command="realize", spoken="C"):  # what a typed command goes by there
            return subprocess.run(["sh", str(folder / "ddl/page.sh"), command], cwd=project, env=dict(self.env, LC_ALL=spoken), check=True,
                                  capture_output=True, text=True).stdout
        self.assertRegex(printed(), r"^# Aria in OpenCode\n(?s:.*)\nnothing yet\n(?s:.*)there is no design\.md\n\Z")
        self.assertIn('run this alone, here: `sh "{}/ddl/start.sh" aria`'.format(folder), printed("ddl"))
        # What /ddl runs, found through its link, as a small model typed it: the last name counts.
        started = subprocess.run(["sh", str(folder / "ddl/start.sh"), "aria", "sonata"], cwd=project, env=self.env,
                                 capture_output=True, text=True)
        self.assertEqual((started.returncode, started.stderr), (0, ""), started.stdout)
        says = (project / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("\u2192 DDL-PROTOCOL\n\u2192 DDL-SONATA\n", says)
        self.assertIn("This folder is worked in Sonata", says)
        # Its one question is the gate's: a sentence start.sh no longer finds would leave Aria's own beside it.
        self.assertIn("and then `ddl show`, whose question it is;", says)
        self.assertNotIn("`Say more`", says)
        (project / "design.md").write_text("# Clock\n\n## Experience\n\n1. It rings.\n", encoding="utf-8")
        self.assertRegex(printed(), r"^# Sonata in OpenCode\n(?s:.*)\n1\. It rings\.\n\Z")
        (project / "design.md").write_text("# Clock\n\n## Experience\n\n" + "1. It rings.\n" * 1000, encoding="utf-8")
        self.assertRegex(printed(), r"\n1:# Clock\n3:## Experience\n\Z")
        (project / "AGENTS.md").write_text(says.replace("SONATA", "SYMPHONY"), encoding="utf-8")
        for command in ("realize", "draft"):  # its work is Cards: one page for each command, and no design with it
            page = "card.md" if command == "realize" else "card-draft.md"  # what it says is decided there too
            self.assertTrue(printed(command).startswith((folder / "ddl/pages" / page).read_text(encoding="utf-8") + "\nWhen "))
        # A command alone shows no language: the page says this computer's, on every kind of page.
        speak = "\nUntil they type words of their own, speak the language of this computer: ja_JP\n"
        self.assertEqual(printed("draft", "ja_JP.UTF-8"), printed("draft") + speak)
        (project / "AGENTS.md").write_text(says, encoding="utf-8")
        push = {"session_id": "ses_test", "cwd": str(project), "hook_event_name": "PreToolUse", "tool_name": "Bash",
                "tool_input": {"command": "git push origin main"}}
        told = self.decided(f"'{sys.executable}' '{folder}/ddl/hooks/ddl_gate.py' pre-tool-use --runtime claude", push,
                            self.env, project)
        self.assert_denied([told])
        self.assertFalse(any((self.home / name).exists() for name in (".claude", ".codex")), out)
        code, out = self.run_main("doctor", "--opencode")
        self.assertEqual((code, out.splitlines()[-1]), (0, f"{count} OK, 0 not OK"), out)
        for rel, said in (("ddl/page.sh", "missing (run install)\n"), ("ddl/hooks/ddl_gate.py", "missing (run install)\n"),
                          ("plugins/ddl.js", "missing (run install): without it nothing is refused in OpenCode\n")):
            (folder / rel).unlink()
            code, out = self.run_main("doctor", "--opencode")
            self.assertEqual((code, out.splitlines()[-1]), (1, f"{count - 1} OK, 1 not OK"), out)
            self.assertIn(f"{rel} {said}", out)
            self.run_main("install", "--opencode")
        (folder / "commands").mkdir()
        (folder / "commands/mine.md").write_text("mine")
        code, out = self.run_main("uninstall", "--opencode")
        self.assertEqual(code, 0, out)
        self.assertEqual([path.name for path in folder.rglob("*")], ["commands", "mine.md"])

    def test_opencode_goes_by_the_project_a_folder_is_part_of_and_finishes_a_set_up_that_stopped(self):
        """A folder inside a project gets the page of that project, as the gate counts it, and not Aria's. A set-up that
        found no Git changes nothing, and one that stopped before its repository was made is finished."""
        source, project = ROOT / "hosts/opencode", self.base / "my project"
        inner = project / "app/src"
        inner.mkdir(parents=True)

        def run(name, word, cwd, **env):
            return subprocess.run(["/bin/sh", str(source / name), word], cwd=cwd, env={**self.env, "LC_ALL": "C", **env}, capture_output=True, text=True)
        pages = self.base / "pages"  # the scripts beside pages that only say their name
        shutil.copytree(source, pages)
        (pages / "pages").mkdir()
        for name in ("aria-ddl", "aria-realize", "sonata-ddl", "sonata-draft", "sonata-realize", "card"):
            (pages / "pages" / (name + ".md")).write_text(name + "\n", encoding="utf-8")
        source = pages
        bare = self.base / "no-git"
        bare.mkdir()
        for name in ("cat", "dirname", "grep", "sed", "sort", "rm"):
            (bare / name).symlink_to(shutil.which(name))
        refused = run("start.sh", "sonata", project, PATH=str(bare))
        self.assertEqual((refused.returncode, [path.name for path in project.iterdir()]), (1, ["app"]), refused)
        self.assertIn("Nothing changed", refused.stderr)
        self.assertEqual(run("start.sh", "sonata", project).returncode, 0)
        self.assertEqual(run("page.sh", "realize", inner).stdout.splitlines()[0], "sonata-realize")
        self.assertEqual(run("page.sh", "ddl", inner).stdout.splitlines()[0], "aria-ddl")
        (project / "design.md").write_text("1. It rings.", encoding="utf-8")
        self.assertRegex(run("page.sh", "realize", inner).stdout, r"part of `[^\n]*/my project`(?s:.*)1\. It rings\.\Z")
        # What no commit holds yet is on the page, so that nobody has to ask Git: with it, a day goes on to its record.
        self.assertRegex(run("page.sh", "realize", inner).stdout, r"\nWhat no commit holds yet, files: \d\n\n(?s:.*)\?\? design\.md\n")
        for words in (("add", "-A"), ("-c", "user.name=T", "-c", "user.email=t@example.com", "commit", "-q", "-m", "All")):
            subprocess.run(["git", *words], cwd=project, env=self.env, check=True, capture_output=True)
        self.assertIn("\nNo commit is missing: the last one holds every file as it is.\n", run("page.sh", "realize", inner).stdout)
        self.assertNotIn("commit", run("page.sh", "draft", inner).stdout)
        # Once every sentence is built, the page ends with the one next step; until then the steps above it hold.
        two = "\n## Experience\n\n1. It rings.\n2. It stops.\n\n## Premises\n\n1. A clock.\n2. A room.\n3. A bell.\n"
        for built, whole in (("", False), ("Built: 1 to 1. Open: clock.html\n", False), ("Built: 1 to 2. Open: clock.html\n", True)):
            (project / "design.md").write_text("# Clock\n\n" + built + two, encoding="utf-8")
            told = run("page.sh", "realize", inner).stdout.partition("\n## Where it stands\n\nEvery sentence is built. ")[2]
            self.assertEqual((built, bool(told), "step 4" in told, "in the background" in told), (built, whole, whole, False))
            self.assertEqual(told.startswith("`design.md` says: Built: 1 to 2. Open: clock.html\n\n"), whole, told)
            self.assertNotIn("Where it stands\n", run("page.sh", "draft", inner).stdout)
        subprocess.run(["git", "-c", "user.name=T", "-c", "user.email=t@example.com", "commit", "-qam", "Two"], cwd=project,
                       env=self.env, check=True, capture_output=True)
        told = run("page.sh", "realize", inner).stdout.partition("\n## Where it stands\n\n")[2]
        self.assertEqual(("step 4" in told, "`変えたい所はありますか。`" in told), (False, True))
        shutil.rmtree(project / ".git")
        self.assertIn("its Git repository is made now", run("start.sh", "sonata", project).stdout)
        self.assertTrue((project / ".git").is_dir())
        says = (project / "AGENTS.md").read_text(encoding="utf-8").replace("\u2192 DDL-SONATA\n", "").replace("\u2192 DDL-PROTOCOL", "  \u2192 DDL-PROTOCOL")
        (project / "AGENTS.md").write_text(says, encoding="utf-8")
        self.assertEqual(run("page.sh", "realize", inner).stdout.splitlines()[0], "card")
        self.assertIn("this computer: ja_JP\n\n## This folder\n", run("page.sh", "ddl", inner, LC_ALL="", LC_MESSAGES="", LANG="ja_JP.UTF-8").stdout)
        (inner / "AGENTS.md").write_text("\u2192 DDL-ARIA\n", encoding="utf-8")
        self.assertEqual(run("page.sh", "realize", inner).stdout.splitlines()[0], "aria-realize")
        (inner / "design.md").write_text("Built: 1 to 1. Open: a.html\n\n## Experience\n\n1. It rings.\n", encoding="utf-8")
        self.assertIn("What do you want to change?", run("page.sh", "realize", inner).stdout)

    def test_opencode_ddl_renews_its_own_sentence_in_a_folder_an_earlier_version_set_up(self):
        """An Aria folder set up before a correction was read for a hole gets that sentence at the next /ddl, once, and
        keeps every word of the person's own; one set up now stays as it is."""
        source, folder = ROOT / "hosts/opencode", self.base / "old"
        folder.mkdir()
        now = (source / "guidance.md").read_text(encoding="utf-8")
        before, _, rest = now.partition("; read what you changed for a security hole")
        old = before + ", and then you ask" + rest.partition("; and then you ask")[2]
        self.assertIn("`design.md` first, and then you ask `OK` or `Say more`;", old)
        mine = "# Mine\n\nKeep & this | \\1. Mine too: `design.md` first, and then you ask me.\n\n"
        (folder / "AGENTS.md.ddl").write_text("mine", encoding="utf-8")
        changed = old.replace("before you write.", "before you write, and tell me.")
        self.assertNotEqual(changed, old)
        for held, then in ((old, now), (now, now), (changed, changed)):
            (folder / "AGENTS.md").write_text(mine + held, encoding="utf-8")
            done = subprocess.run(["/bin/sh", str(source / "start.sh"), "aria"], cwd=folder, env=self.env, capture_output=True, text=True)
            self.assertEqual((done.returncode, done.stdout, done.stderr), (0, "Started as Aria.\n", ""))
            self.assertEqual({path.name: path.read_text(encoding="utf-8") for path in folder.iterdir()},
                             {"AGENTS.md": mine + then, "AGENTS.md.ddl": "mine"})

    def test_opencode_says_how_a_defense_goes_into_what_calls_a_model(self):
        """Every page names the program that puts the defense in, from the person's own table; when the table names none, or
        one that does not work here, the plan says that none goes in. A program that opened OpenCode with a configuration
        folder of its own counts by its table when it has one, else by the person's."""
        pages, project, other, seen = (self.base / name for name in ("pages", "app", "opened by another", "seen"))
        shutil.copytree(ROOT / "hosts/opencode", pages)
        for folder in (pages / "pages", project, other / "ddl", self.home / ".config/ddl", self.home / "tools"):
            folder.mkdir(parents=True, exist_ok=True)
        for name in ("aria-ddl", "aria-draft", "aria-realize", "sonata-realize", "card", "card-draft"):
            (pages / "pages" / (name + ".md")).write_text(name + "\n", encoding="utf-8")
        for name, ends in (("shield", "echo said; echo \"$1\" >> '{}'".format(seen)), ("broken", "exit 5"), ("other", "exit 0")):
            program = self.home / "tools" / (name + ".sh")
            program.write_text("#!/bin/sh\n" + ends + "\n", encoding="utf-8")
            program.chmod(0o755)

        def page(word="realize", says="", **env):
            (project / "AGENTS.md").write_text(says, encoding="utf-8")
            return subprocess.run(["/bin/sh", str(pages / "page.sh"), word], cwd=project, env={**self.env, "LC_ALL": "C", **env},
                                  check=True, capture_output=True, text=True).stdout
        none, put = "no defense goes in: this computer has none that works.", "run `{} <the app folder> <js|python>`"
        host = '[here]\nroles = ["host", "compute"]\nhostname = "mac"\n\n'
        shield = '[app-shield]  # a comment\nput = "~/tools/shield.sh"\nroles = [ "defense" ]\nnote = "x"\n\n'
        table = self.home / ".config/ddl/resources.toml"
        for text in (None, "", host, host + '[a]\nroles = ["defense"]\n\n[b]\nput = "~/tools/shield.sh"\n', shield.replace("~/", "tools/"),
                     shield.replace("shield.sh", "moved.sh"), shield.replace("shield.sh", "broken.sh")):
            with self.subTest(text=text):
                if text is not None:
                    table.write_text(text, encoding="utf-8")
                self.assertIn(none, page())
        for text in (shield, host + shield, shield + host, shield.rstrip(), shield.replace('"defense" ]', '"defense", ]'),
                     shield.replace('"', "'")):
            with self.subTest(text=text):
                table.write_text(text, encoding="utf-8")
                for word, says in (("ddl", ""), ("draft", ""), ("realize", ""), ("realize", "\u2192 DDL-SONATA\n"),
                                   ("realize", "\u2192 DDL-PROTOCOL\n"), ("draft", "\u2192 DDL-PROTOCOL\n")):
                    said = page(word, says)
                    self.assertIn(put.format("~/tools/shield.sh"), said)
                    self.assertNotIn(none, said)
                    self.assertNotIn("said\n", said)
        tried = seen.read_text(encoding="utf-8").splitlines()
        self.assertFalse([folder for folder in tried if folder == str(project) or os.path.exists(folder)])
        for own in (str(other), "relative"):
            self.assertIn(put.format("~/tools/shield.sh"), page(XDG_CONFIG_HOME=own))
        (other / "ddl/resources.toml").write_text(host, encoding="utf-8")
        self.assertIn(none, page(XDG_CONFIG_HOME=str(other)))
        (other / "ddl/resources.toml").write_text(shield.replace("shield.sh", "other.sh"), encoding="utf-8")
        self.assertIn(put.format("~/tools/other.sh"), page(XDG_CONFIG_HOME=str(other)))

    def test_opencode_alone_takes_signed_updates_only(self):
        """Without another host the install still keeps this clone to signed updates, notes that it ended, and an update
        reaches OpenCode's own install."""
        with mock.patch.object(ddl_setup.updates, "guard") as guard, mock.patch.object(ddl_setup.updates, "unfinished") as noted:
            self.run_main("install", "--opencode")
            self.run_main("doctor", "--opencode")
            self.run_main("uninstall", "--opencode")  # the other hosts' clone may be this one
        self.assertEqual([call.args[1] for call in guard.call_args_list], ["install", "doctor"])
        self.assertEqual([call.kwargs for call in noted.call_args_list],
                         [{"begun": ["opencode"]}, {"ended": ["opencode"]}, {"ended": ["opencode"]}])
        with mock.patch.object(ddl_setup.updates, "take_in", return_value=True) as taken, \
                mock.patch.object(ddl_setup.subprocess, "run", return_value=mock.Mock(returncode=0)) as ran:
            self.assertEqual(self.run_main("update", "--opencode")[0], 0)
        self.assertEqual((taken.call_args.args[2], ran.call_args.args[0][-2:]), (["opencode"], ["install", "--opencode"]))

    def test_opencode_beside_another_host_neither_stops_it_nor_is_forgotten(self):
        """With Claude Code there too: the command that takes DDL out names both, a file of the person's own and a folder
        that cannot be made are one line each and Claude's install ends as ever, and taking out the others alone leaves the
        clone's signed updates to OpenCode."""
        folder = self.home / ".config/opencode"
        (self.home / ".claude").mkdir()
        (folder / "commands").mkdir(parents=True)
        (folder / "commands/draft.md").write_text("mine")
        for problem in ("commands/draft.md exists and is not DDL's", "install for OpenCode stopped here"):
            with mock.patch.object(ddl_setup.updates, "unfinished") as noted:
                code, out = self.run_main("install")
            self.assertEqual(code, 0, out)
            self.assertIn(problem, out)
            self.assertIn("uninstall.sh --claude --opencode", out)
            self.assertIn("Next: open your project in Claude Code and type /ddl", out)
            self.assertEqual(mock.call(ddl_setup.CHECKOUT, ended=["opencode"]) in noted.call_args_list, "exists" in problem)
            if (folder / "plugins").is_dir():
                shutil.rmtree(folder / "commands")
                shutil.rmtree(folder / "plugins")
                (folder / "plugins").write_text("a file where the folder goes")
        (folder / "plugins").unlink()
        self.run_main("install", "--opencode")
        with mock.patch.object(ddl_setup.updates, "guard") as guard, mock.patch.object(ddl_setup, "uninstall_kept_copy"):
            self.run_main("uninstall", "--claude", "--codex")
            guard.assert_not_called()
            self.run_main("uninstall")
            self.assertIn("uninstall", [call.args[1] for call in guard.call_args_list])

    def test_opencode_keeps_a_command_of_the_persons_own(self):
        """A command file of theirs goes before the plugin's command of that name, so install and doctor name it. An earlier
        install's links there lead nowhere now, which OpenCode passes over; they stay, for the way back to that version."""
        folder = self.home / ".config/opencode"
        own, old = folder / "commands/draft.md", folder / "commands/ddl.md"
        own.parent.mkdir(parents=True)
        own.write_text("mine")
        old.symlink_to(ROOT / "dist/opencode/commands/ddl.md")
        code, out = self.run_main("install", "--opencode")
        self.assertEqual(code, 1, out)
        self.assertIn("commands/draft.md exists and is not DDL's: it runs in place of DDL's /draft", out)
        self.assertTrue(os.path.lexists(old), out)
        self.assertNotIn("commands/ddl.md", out)
        project = self.base / "project"
        (project / ".git").mkdir(parents=True)
        (project / ".opencode/command").mkdir(parents=True)
        (project / ".opencode/command/realize.md").write_text("theirs")
        (project / "opencode.json").write_text('{"commands": {"ddl": {"template": "theirs"}, "mine": {}}}')
        with contextlib.chdir(project):
            code, out = self.run_main("doctor", "--opencode")
        self.assertEqual((code, out.splitlines()[-1].split(", ")[1]), (1, "3 not OK"), out)
        for named in ("commands/draft.md runs in place of DDL's /draft", ".opencode/command/realize.md runs in place of DDL's /realize",
                      "opencode.json: its `commands` has a ddl that runs in place of DDL's /ddl"):
            self.assertIn(named, out)
        self.assertIn("commands/draft.md is not DDL's; left in place", self.run_main("uninstall", "--opencode")[1])
        self.assertFalse(os.path.lexists(old))
        self.assertEqual(own.read_text(), "mine")

    def test_opencode_keeps_a_plugin_and_a_gate_file_of_the_persons_own(self):
        """A file of the person's own where the plugin or a gate file goes is kept and named by each of the three
        commands, and doctor says what a missing plugin means."""
        folder = self.home / ".config/opencode"
        own = ("plugins/ddl.js", "ddl/hooks/ddl_run.py")
        for rel in own:
            (folder / rel).parent.mkdir(parents=True)
            (folder / rel).write_text("mine")
        code, out = self.run_main("install", "--opencode")
        self.assertEqual((code, out.count("exists and is not DDL's")), (1, 2), out)
        self.assertEqual(out.count("without DDL's nothing is refused in OpenCode"), 1, out)
        code, out = self.run_main("doctor", "--opencode")
        self.assertIn("plugins/ddl.js is not a symlink: another file is there: without it nothing is refused in OpenCode", out)
        self.assertIn("ddl/hooks/ddl_run.py is not a symlink: another file is there\n", out)
        self.assertEqual(self.run_main("uninstall", "--opencode")[1].count("is not DDL's; left in place"), 2)
        self.assertEqual({str(path.relative_to(folder)): path.read_text() for path in folder.rglob("*") if path.is_file()},
                         dict.fromkeys(own, "mine"))

    def test_an_opencode_install_from_before_the_plugin_is_renewed(self):
        """The install an update runs (the test above) gives a folder that held the four first links, here of a clone that
        was moved, the plugin and the gate, and takes out the link to a release this build does not name."""
        folder = self.home / ".config/opencode"
        for rel in OPENCODE_FILES[:4]:
            (folder / rel).parent.mkdir(parents=True, exist_ok=True)
            (folder / rel).symlink_to(self.base / "moved/dist/opencode" / rel)
        (folder / "ddl/hooks").mkdir()
        (folder / "ddl/hooks/RELEASE").symlink_to(self.base / "moved/dist/claude/.claude/hooks/RELEASE")
        source = self.base / "clone"
        shutil.copytree(ROOT / "dist", source / "dist")
        (source / "dist/claude/.claude/hooks/RELEASE").unlink(missing_ok=True)
        report = ddl_setup.Report()
        whole, out = self.in_home(ddl_setup.opencode.install, source, report, ddl_setup.OPENCODE_HELPERS)
        self.assertEqual((whole, report.bad), (True, 0), out)
        self.assertFalse(os.path.lexists(folder / "ddl/hooks/RELEASE"), out)
        report = ddl_setup.Report()
        _, out = self.in_home(ddl_setup.opencode.doctor, source, report, ddl_setup.OPENCODE_HELPERS)
        self.assertEqual((report.ok, report.bad), (len(OPENCODE_FILES) + len({*HOOK_FILES} - {"RELEASE"}), 0), out)
        (source / "dist/opencode/plugins/ddl.js").unlink()  # a build without it: the install did not come to its end
        report = ddl_setup.Report()
        whole, out = self.in_home(ddl_setup.opencode.install, source, report, ddl_setup.OPENCODE_HELPERS)
        self.assertEqual((whole, report.bad), (False, 1), out)
        self.assertIn("dist/opencode/plugins/ddl.js missing in", out)

    def test_opencode_in_a_folder_apart_runs_this_clone_and_touches_nothing_of_the_machines(self):
        """One version tried in one project: with either variable naming another folder, install puts the links there, to the
        clone it runs from, also in DDL's private source with a copy of `main` in the gate's store, and changes nothing else
        in the home or the store; uninstall takes exactly those out."""
        clone = self.base / "clone"
        for name in ("bin", "hosts", "protocol", "skills"):
            shutil.copytree(ROOT / name, clone / name, ignore=shutil.ignore_patterns("__pycache__"))
        (clone / "tools").mkdir()
        for name in ("build.py", "field_notes.json", *GATE_FILES, "ddl_ice.py", "ddl_usage.py"):
            shutil.copyfile(ROOT / "tools" / name, clone / "tools" / name)
        (clone / ".public-edition").mkdir()  # what makes it the private source
        for name in (".claude", ".codex", ".config/opencode/commands"):
            (self.home / name).mkdir(parents=True)
            (self.home / name / "mine").write_text("mine")
        for name in (".claude/settings.json", ".codex/hooks.json", ".config/opencode/opencode.json"):
            (self.home / name).write_text("{}")
        copy = self.grants / "source" / ("a" * 40)
        copy.mkdir(parents=True)
        (self.grants / "source/current").symlink_to(copy.name)

        def machine():
            return {str(path): (path.lstat().st_mtime_ns, os.readlink(path) if path.is_symlink() else path.is_file() and
                                path.read_bytes()) for top in (self.home, self.grants) for path in top.rglob("*")}

        def run(command, **named):
            return subprocess.run([sys.executable, "-I", str(clone / "bin/ddl_setup.py"), command, "--opencode"],
                                  cwd=self.base, env=dict(self.env, **named), capture_output=True, text=True, timeout=120)

        before, apart = machine(), self.base / "apart"
        for named, folder in (({"OPENCODE_CONFIG_DIR": str(apart)}, apart),
                              ({"XDG_CONFIG_HOME": str(apart)}, apart / "opencode")):
            with self.subTest(named=named):
                folder.mkdir(parents=True)
                (folder / "opencode.json").write_text("{}")
                for command in ("install", "doctor"):
                    done = run(command, **named)
                    self.assertEqual((done.returncode, done.stderr), (0, ""), done.stdout)
                placed = [path for path in folder.rglob("*") if path.is_symlink()]
                self.assertIn(folder / "ddl/hooks/ddl_gate.py", placed)
                self.assertTrue({folder / rel for rel in OPENCODE_FILES} < set(placed), placed)
                for path in placed:
                    self.assertTrue(path.exists() and os.readlink(path).startswith(str(clone.resolve() / "dist")), path)
                self.assertEqual(machine(), before)
                self.assertEqual(run("uninstall", **named).returncode, 0)
                self.assertEqual([path.name for path in folder.rglob("*")], ["opencode.json"])
                self.assertEqual(machine(), before)
                shutil.rmtree(apart)

    def test_doctor_says_when_opencode_settings_switch_the_plugin_off(self):
        """The person's settings and the open folder's are read as OpenCode applies them, comments and all, a later entry
        over an earlier one; a file that cannot be read is named, and none is changed."""
        folder, project = self.home / ".config/opencode", self.base / "project"
        (project / ".git").mkdir(parents=True)
        (project / "src").mkdir()
        self.run_main("install", "--opencode")
        off, unread = "plugin off (", "cannot be read"
        for files, said in (
                ({folder / "opencode.json": '{"plugins": ["-*"]}'}, off),
                ({folder / "opencode.jsonc": '{"x": "// no, /* comment", // one\n "plugins": ["a", /* b */ "-ddl",],}'}, off),
                ({project / "opencode.json": '{"plugins": ["-ddl"]}'}, off),
                ({project / ".opencode/opencode.jsonc": '{"plugins": ["-ddl"]}', folder / "opencode.json": '{"plugins": ["ddl"]}'},
                 off),
                ({folder / "opencode.json": "{plugins"}, unread),
                ({folder / "opencode.json": '{"plugins": ["-*", "ddl"]}'}, None),
                ({folder / "opencode.json": '{"plugins": ["-other", {"package": "-ddl"}], "note": "-*"}'}, None),
                ({folder / "opencode.json": "[]"}, None)):
            with self.subTest(files=files):
                for path, text in files.items():
                    path.parent.mkdir(exist_ok=True)
                    path.write_text(text)
                there = os.getcwd()
                os.chdir(project / "src")
                try:
                    code, out = self.run_main("doctor", "--opencode")
                finally:
                    os.chdir(there)
                self.assertEqual((code, [word for word in (off, unread) if word in out]), (1, [said]) if said else (0, []), out)
                for path, text in files.items():
                    self.assertEqual(path.read_text(), text)
                    path.unlink()

    def test_opencode_joins_the_others_where_its_folder_exists(self):
        folder = self.home / ".config/opencode"
        def part(command, *options):
            args = argparse.Namespace(command=command, project=None, claude=False, codex=False, opencode=False)
            vars(args).update(dict.fromkeys(options, True))
            return self.in_home(ddl_setup.opencode_part, args)[0]

        self.assertIsNone(part("install"))
        self.assertEqual(part("install", "opencode"), "alone")
        folder.mkdir(parents=True)
        self.assertEqual(part("install"), "alone")
        (self.home / ".claude").mkdir()
        self.assertEqual([part("install"), part("install", "claude"), part("install", "claude", "opencode")],
                         ["too", None, "too"])
        code, out = self.run_main("install")
        self.assertEqual(code, 0, out)
        self.assertTrue((folder / "ddl/guidance.md").is_symlink() and (self.home / ".claude/skills/ddl").is_symlink())
        self.run_main("uninstall", "--opencode")
        report = ddl_setup.Report()
        args = argparse.Namespace(command="doctor", project=None, claude=False, codex=False, opencode=False)
        code, out = self.in_home(ddl_setup.for_opencode, args, report)
        self.assertEqual((code, report.bad), (0, 0), out)
        self.assertIn("DDL is not installed for OpenCode; the next install adds it", out)
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            self.run_main("install", "--opencode", "--project", str(self.base))

    def test_empty_home_install_doctor_uninstall(self):
        self.install()
        for runtime, rt in RUNTIMES.items():
            with self.subTest(runtime=runtime):
                self.assertTrue((self.home / rt["gate"]).is_symlink())
                for name in HOOK_FILES:
                    link = self.home / rt["home"] / "hooks" / name
                    self.assertEqual((link.is_symlink(), os.path.realpath(link)),
                                     (True, str((ROOT / rt["dist"] / "hooks" / name).resolve())))
                for name in ("turn", "watch"):  # the commands that open the Turn and the Watch, linked like the rest
                    link = self.home / rt["home"] / "skills" / name
                    self.assertEqual((link.is_symlink(), (link / "SKILL.md").is_file()), (True, True), link)
                self.assertTrue(self.settings_path(runtime).is_file())
        self.assertFalse(self.grants.exists(), "install must leave the mandate store to the gate hook")
        out = self.cli("doctor", "--claude", "--codex")
        self.assertRegex(out, r"\d+ OK, 0 not OK")
        self.assertEqual(out.splitlines()[-2], summary(0, 0))
        self.assertRegex(out.splitlines()[-1], r"^\d+ OK, 0 not OK$")
        self.assertIn(f"info      mandate store {self.grants} absent", out)
        self.assertIn("OK        ~/.codex/rules/ddl.rules absent (DDL no longer installs it)\n", out)
        self.assertFalse((self.home / ".codex/rules").exists(), "install links no Codex rule")
        self.assertFalse(self.codex_log.exists(), "doctor runs no Codex executable")
        self.assertEqual(out.count("deny (independent Git review)"), 10)
        self.assertEqual(out.count(f"inside mandate {ddl_setup.PROBE_GRANT} (OPEN transcript, default) -> "
                                   "allow (inside the mandate)"), 1)
        for rt in RUNTIMES.values():
            for name in HOOK_FILES:
                self.assertIn(f"OK        ~/{rt['home']}/hooks/{name} -> {rt['dist']}/hooks/{name}\n", out)
        self.cli("uninstall", "--claude", "--codex")
        for runtime, rt in RUNTIMES.items():
            with self.subTest(runtime=runtime):
                self.assertFalse(self.settings_path(runtime).exists())
                self.assertFalse((self.home / rt["gate"]).is_symlink())
                self.assertFalse((self.home / rt["home"] / "hooks").exists())  # every gate file's link is gone
        self.assertFalse(self.state.exists(), "doctor must keep probe state in its disposable directory")
        self.assertFalse(self.grants.exists(), "doctor must keep probe mandates in its disposable directory")

    def test_unrelated_settings_hooks_and_files_survive_reinstall_and_uninstall(self):
        original, installed = {}, {}
        for runtime, rt in RUNTIMES.items():
            original[runtime] = {
                "hooks": {"PreToolUse": [{"matcher": "Read", "hooks": [{"type": "command", "command": "echo unrelated"}]}],
                          "OtherEvent": [{"hooks": [{"type": "command", "command": "echo retained"}]}]},
                "env": {"UNRELATED": "kept"}, "permissions": {"ask": ["Bash(custom *)"]},
                "otherSetting": {"keep": True},
            }
            self.write_settings(runtime, original[runtime])
            custom = self.home / rt["home"] / "skills/custom/SKILL.md"
            custom.parent.mkdir(parents=True)
            custom.write_text("unrelated skill\n")
        self.install()
        for runtime in RUNTIMES:
            installed[runtime] = self.settings_path(runtime).read_bytes()
            config = self.read_settings(runtime)
            self.assertEqual(config["hooks"]["PreToolUse"][0], original[runtime]["hooks"]["PreToolUse"][0])
            self.assertEqual(config["hooks"]["OtherEvent"], original[runtime]["hooks"]["OtherEvent"])
            backup = self.settings_path(runtime).with_name(self.settings_path(runtime).name + ".ddl-backup")
            self.assertEqual(json.loads(backup.read_text()), original[runtime])
        self.install()
        for runtime in RUNTIMES:
            self.assertEqual(self.settings_path(runtime).read_bytes(), installed[runtime])
        self.cli("uninstall", "--claude", "--codex")
        for runtime, rt in RUNTIMES.items():
            self.assertEqual(self.read_settings(runtime), original[runtime])
            self.assertEqual((self.home / rt["home"] / "skills/custom/SKILL.md").read_text(), "unrelated skill\n")

    def usage_prefix(self):
        """What the installed hook commands begin with, naming ddl_usage.py in the gate's place."""
        command = self.read_settings("claude")["hooks"]["Stop"][-1]["hooks"][0]["command"]
        before, gate, _ = command.partition("ddl_gate.py")
        self.assertTrue(gate, command)
        return before + "ddl_usage.py"

    def status_entry(self):
        """Which of merged_state's three lists holds the status line."""
        found = ddl_setup.merged_state(self.read_settings("claude"),
                                       ddl_setup.fragment_for(ddl_setup.RUNTIMES["claude"]))
        return [name for name, entries in zip(("present", "missing", "differing"), found)
                if "statusLine (ddl_usage.py)" in entries]

    def installed_status(self):
        code, out = self.run_main("install", "--claude")
        self.assertEqual(code, 0, out)
        return self.read_settings("claude").get("statusLine")

    def test_ddls_prefix_stands_before_the_persons_status_line_and_goes_byte_for_byte(self):
        theirs = """  ~/bin/line.sh "$(date)" | awk '{print $1 ")"}' ; echo  """
        own = {"type": "command", "command": theirs, "padding": 0}
        self.write_settings("claude", {"statusLine": own})
        status = self.installed_status()
        prefix = self.usage_prefix()
        self.assertEqual(status, dict(own, command=f"{{ {prefix} || cat; }} | ( {theirs} )"))
        self.assertEqual(self.status_entry(), ["present"])
        installed = self.settings_path("claude").read_bytes()
        self.installed_status()
        self.assertEqual(self.settings_path("claude").read_bytes(), installed, "never wrapped twice")
        for older in ('python3 "/old place/hooks/ddl_usage.py"', "'/old python/python3' \"$HOME\"/x/hooks/ddl_usage.py"):
            with self.subTest(older=older):
                settings = self.read_settings("claude")
                settings["statusLine"] = dict(own, command=f"{{ {older} || cat; }} | ( {theirs} )")
                self.write_settings("claude", settings)
                self.assertEqual(self.installed_status(), status)
        settings = self.read_settings("claude")
        settings["statusLine"] = dict(own, command=f'{{ python3 "/old place/hooks/ddl_usage.py" || cat; }} | ( {theirs} )')
        self.write_settings("claude", settings)
        self.assertEqual(self.status_entry(), ["missing"])
        for new in ("echo new", "echo new # mine", "cat <<E\nnew\nE", "python3 tools/ddl_usage.py | ( head )"):
            with self.subTest(new=new):
                settings["statusLine"] = {"type": "command", "command": new}
                self.write_settings("claude", settings)
                self.assertEqual(self.status_entry(), ["missing"])
                wrapped = self.installed_status()["command"]
                self.assertTrue(wrapped.startswith(f"{{ {prefix} || cat; }} | ( {new}"), wrapped)
                self.assertEqual(self.installed_status()["command"], wrapped)
                code, out = self.run_main("uninstall", "--claude")
                self.assertEqual((code, self.read_settings("claude")["statusLine"]), (0, settings["statusLine"]), out)
        self.write_settings("claude", {"statusLine": own})
        self.installed_status()
        self.run_main("uninstall", "--claude")
        self.assertEqual(self.read_settings("claude"), {"statusLine": own})

    def test_a_status_line_ddl_adds_shows_nothing_and_goes_with_ddl(self):
        self.write_settings("claude", {"theme": "dark"})
        code, out = self.run_main("install", "--claude")
        self.assertEqual(code, 0, out)
        self.assertIn("statusLine (also keeps the plan's weekly usage and still shows what it showed)", out)
        self.assertNotIn("…", next(line for line in out.splitlines() if "reach every project" in line))
        added = {"type": "command", "command": f"{self.usage_prefix()} > /dev/null"}
        self.assertEqual(self.read_settings("claude")["statusLine"], added)
        self.assertEqual((self.installed_status(), self.status_entry()), (added, ["present"]))
        settings = self.read_settings("claude")
        settings["statusLine"] = dict(added, command='python3 "/old/hooks/ddl_usage.py" > /dev/null')
        self.write_settings("claude", settings)
        self.assertEqual(self.installed_status(), added)
        self.run_main("uninstall", "--claude")
        self.assertEqual(self.read_settings("claude"), {"theme": "dark"})

    def test_a_status_line_of_another_shape_is_kept_and_named(self):
        for value in ({"type": "other", "command": "echo mine"}, {"type": "command"}, {"type": "command", "command": " "},
                      {"type": "command", "command": ["echo"]}, {"command": "echo mine"}, "echo mine", None):
            with self.subTest(value=value):
                self.write_settings("claude", {"statusLine": value})
                code, out = self.run_main("install", "--claude")
                self.assertEqual(code, 0, out)
                self.assertIn("info      statusLine runs no command DDL can stand before (kept)", out)
                self.assertNotIn("still shows what it showed", out)
                self.assertEqual(self.read_settings("claude")["statusLine"], value)
                self.assertEqual(self.status_entry(), ["differing"])
                self.run_main("uninstall", "--claude")
                self.assertEqual(self.read_settings("claude"), {"statusLine": value})

    def test_uninstall_takes_the_prefix_out_without_hooks_and_nothing_where_ddl_is_not(self):
        mine = {"statusLine": {"type": "command", "command": "( echo mine )"}}
        self.write_settings("claude", mine)
        held = self.settings_path("claude").read_bytes()
        self.run_main("uninstall", "--claude")
        self.assertEqual(self.settings_path("claude").read_bytes(), held)
        self.installed_status()
        settings = self.read_settings("claude")
        del settings["hooks"]
        self.write_settings("claude", settings)
        self.run_main("uninstall", "--claude")
        self.assertEqual(self.read_settings("claude")["statusLine"], mine["statusLine"])

    def test_no_project_copy_and_no_codex_settings_get_a_status_line(self):
        project, _ = self.used_project()
        path = project / RUNTIMES["claude"]["project_settings"]
        for before in (None, {"theme": "dark"}, {"statusLine": {"type": "command", "command": "echo mine"}}):
            with self.subTest(before=before):
                if before:
                    path.write_text(json.dumps(before))
                code, out = self.run_main("install", "--project", str(project))
                self.assertEqual(code, 0, out)
                self.assertEqual(json.loads(path.read_text()).get("statusLine"), (before or {}).get("statusLine"))
                self.assertNotIn("statusLine", (project / RUNTIMES["codex"]["project_settings"]).read_text())
                self.run_main("uninstall", "--project", str(project))
        self.run_main("install", "--codex")
        self.assertNotIn("statusLine", self.read_settings("codex"))

    @unittest.skipUnless(shutil.which("sh"), "needs sh")
    def test_the_wrapped_status_line_shows_what_the_persons_own_showed(self):
        given = json.dumps({"session_id": "one", "cwd": "/a", "rate_limits": {
            "seven_day": {"used_percentage": 12, "resets_at": int(time.time()) + 86400}}}, indent=1) + "\n"

        def shown(command):
            proc = subprocess.run(["sh", "-c", command], input=given, env=self.env, cwd=self.base,
                                  capture_output=True, text=True, timeout=60)
            return proc.returncode, proc.stdout, proc.stderr

        for theirs in ('sed "s/a/b/"; echo x', "cat # as it comes", "printf '%s' \"$HOME\"\n", "cat; exit 3"):
            with self.subTest(theirs=theirs):
                self.write_settings("claude", {"statusLine": {"type": "command", "command": theirs}})
                shutil.rmtree(self.grants, ignore_errors=True)
                command = self.installed_status()["command"]
                self.assertEqual(shown(command), shown(theirs))
                self.assertIn("one", json.loads((self.grants / "usage.json").read_text())["sessions"])
                gone = command.replace("ddl_usage.py", "gone.py")  # DDL's folder was moved or deleted
                self.assertEqual(shown(gone)[:2], shown(theirs)[:2])
        self.write_settings("claude", {})
        self.assertEqual(shown(self.installed_status()["command"]), (0, "", ""))

    def earlier_sandbox(self):
        """The two hosts as an install of versions 13 to 15 left them: its sandbox settings and the files beside them."""
        for host in RUNTIMES:
            rt, base = ddl_setup.RUNTIMES[host], self.home / RUNTIMES[host]["home"]
            settings = self.read_settings("claude") if host == "claude" and self.settings_path("claude").exists() else {}
            change = self.in_home(ddl_setup.ice.plan, base, ROOT / rt["ice"], settings, "install")[0]
            self.assertIsNone(change.problem)
            for side in (change.npm, change.ca):
                if side.action:
                    side.path.write_bytes(side.data)
            change.path.write_text(change.data)
            if change.receipt_action:
                change.receipt.write_bytes(ddl_setup.ice.PROFILE_RECEIPT)
            if host == "claude":
                self.write_settings("claude", settings)

    def of_the_sandbox(self):
        return sorted(str(path.relative_to(self.home)) for rt in RUNTIMES.values()
                      for path in (self.home / rt["home"]).glob("ddl-*") if path.is_file())

    def test_install_takes_out_the_sandbox_settings_of_an_earlier_version_and_leaves_the_persons_own(self):
        import tomllib
        own = 'model = "mine"  # keep this comment\n[features]\nmulti_agent = true\n'
        left = "sandbox settings of an earlier DDL are still in force"
        none = "DDL puts no limit on what an agent does on this machine"
        profile, table = '"pypi.org" = "allow"', "[shell_environment_policy.set]"
        added = {"nothing": ("", "", None),
                 "an address in the profile": (profile, profile + '\n"mine.example.test" = "allow"', "permissions"),
                 "a variable of the shell": (table, table + '\nMY_SETTING = "mine"  # ours', "shell_environment_policy")}
        for edit, (before, after, stays) in added.items():
            for command in ("install", "uninstall"):
                with self.subTest(edit=edit, command=command):
                    self.write_settings("claude", {"theme": "dark"})
                    config = self.codex_file("config.toml", own)
                    self.install()
                    self.assertEqual((self.of_the_sandbox(), config.read_text()), ([], own), "a first install puts none in")
                    self.assertNotIn("sandbox", self.read_settings("claude"))
                    self.assertFalse({"npm_config_globalconfig", *ddl_setup.ice.CA_ENV} & set(self.read_settings("claude")["env"]))
                    self.earlier_sandbox()
                    claude = self.read_settings("claude")
                    self.assertIs(claude["sandbox"]["enabled"], True)
                    self.assertEqual(tomllib.loads(config.read_text())["default_permissions"], "ddl")
                    code, lines = self.doctor("--claude", "--codex")
                    self.assertEqual((code, sum(left in line for line in lines)), (1, 2), lines)
                    if before:
                        config.write_text(config.read_text().replace(before, after))
                        claude["sandbox"]["network"]["allowedDomains"].append("mine.example.test")
                        claude["sandbox"]["filesystem"]["allowRead"] = [str(self.home / "work/.env"), "/opt/mine"]
                        self.write_settings("claude", claude)
                        (self.home / ".claude/ddl-env.json").write_text(json.dumps([str(self.home / "work/.env")]))
                    held, listed = config.read_text(), self.home / ".claude/ddl-ca.pem"
                    # A conversation that runs already goes on checking addresses against the list its settings named,
                    # which only a Mac has.
                    if sys.platform == "darwin":
                        listed.write_bytes(ddl_setup.ice.CA_HEADER + hashlib.sha256(b"one\n").hexdigest().encode() + b"\none\n")
                        os.utime(listed, (0, 0))
                    stay = [".claude/ddl-ca.pem"] if command == "install" and sys.platform == "darwin" else []
                    out = self.cli(command, "--claude", "--codex")
                    self.assertEqual(self.of_the_sandbox(), stay, out)
                    claude = self.read_settings("claude")
                    self.assertEqual((claude["theme"], claude.get("sandbox")), ("dark", {
                        "network": {"allowedDomains": ["mine.example.test"]}, "filesystem": {"allowRead": ["/opt/mine"]}}
                        if before else None))
                    have = tomllib.loads(config.read_text())
                    self.assertEqual((have["model"], have["features"]), ("mine", {"multi_agent": True}))
                    self.assertEqual(have.get("default_permissions"), ":workspace" if stays == "permissions" else None)
                    self.assertEqual({"permissions", "shell_environment_policy"} & set(have), {stays} - {None})
                    if stays == "shell_environment_policy":
                        self.assertEqual(have[stays], {"set": {"MY_SETTING": "mine"}})
                        self.assertIn('MY_SETTING = "mine"  # ours\n', config.read_text())
                    self.assertEqual(tomllib.loads(max(config.parent.glob("config.toml.ddl-backup*"), key=lambda path:
                                     path.stat().st_mtime_ns).read_text()), tomllib.loads(held), "the file as it was is kept")
                    if not before:
                        self.assertEqual(config.read_text(), own)
                    if command == "install":
                        self.assertIn("works with your rights", out)
                        code, lines = self.doctor("--claude", "--codex")
                        self.assertEqual((code, sum(none in line for line in lines)), (0, 2), lines)
                        again = self.settings_path("claude").read_bytes(), config.read_bytes()
                        self.install()
                        self.assertEqual((self.settings_path("claude").read_bytes(), config.read_bytes()), again)
                        if stay:
                            self.assertEqual(self.of_the_sandbox(), stay)
                            for age, line in ((None, "stays for now"), ((0, 0), "the next install takes it out")):
                                if age:
                                    os.utime(listed, age)
                                code, said = self.doctor("--claude", "--codex")
                                self.assertEqual(code, 0, "the list alone holds nothing back")
                                self.assertTrue(any("ddl-ca.pem" in one and line in one for one in said), said)
                            self.install()
                            self.assertEqual(self.of_the_sandbox(), [])
                        self.cli("uninstall", "--claude", "--codex")

    def test_a_sandbox_of_the_persons_own_stays_and_a_file_ddl_may_not_write_is_named(self):
        mine = {"sandbox": {"enabled": True, "network": {"allowedDomains": ["mine.example.test"]}},
                "env": {"npm_config_globalconfig": "/opt/npmrc", "SSL_CERT_FILE": "/opt/mine.pem"}}
        for original in ('default_permissions = "ddl"\n[permissions.ddl]\nextends = ":read-only"  # mine\n',
                         'sandbox_mode = "read-only"  # mine\n', 'default_permissions = "mine"\n[permissions.mine]\nextends = ":workspace"\n',
                         "[features]\nnetwork_proxy = true  # mine\n"):
            with self.subTest(config=original):
                self.write_settings("claude", mine)
                config = self.codex_file("config.toml", original)
                self.install()
                claude = self.read_settings("claude")
                self.assertEqual((claude["sandbox"], {name: claude["env"][name] for name in mine["env"]}), (mine["sandbox"], mine["env"]))
                self.assertEqual(config.read_text(), original)
                self.assertEqual(self.doctor("--claude", "--codex")[0], 0)
                self.cli("uninstall", "--claude", "--codex")
                self.assertEqual((self.read_settings("claude"), config.read_text()), (mine, original))
        self.settings_path("claude").unlink()
        config = self.codex_file("config.toml", 'model = "mine"\n')
        self.earlier_sandbox()
        target = self.base / "personal.toml"
        config.rename(target)
        config.symlink_to(target)
        held = target.read_bytes()
        self.install()
        self.assertEqual((os.readlink(config), target.read_bytes()), (str(target), held))
        code, lines = self.doctor("--codex")
        self.assertEqual(code, 1, lines)
        self.assertTrue(any(line.startswith("not OK") and "restrictions may remain" in line for line in lines), lines)

    def test_legacy_narrow_matchers_are_replaced_once(self):
        for runtime, rt in RUNTIMES.items():
            self.write_settings(runtime, {"hooks": {"PreToolUse": [
                {"matcher": rt["legacy_matcher"], "hooks": [{"type": "command", "command": "python3 /old/ddl_gate.py pre-tool-use"}]}]}})
        self.install()
        for runtime in RUNTIMES:
            groups = self.read_settings(runtime)["hooks"]["PreToolUse"]
            self.assertEqual(len(groups), 1)
            self.assertNotEqual(groups[0].get("matcher"), RUNTIMES[runtime]["legacy_matcher"])
            self.assertNotIn("/old/", groups[0]["hooks"][0]["command"])
        self.install()
        for runtime in RUNTIMES:
            self.assertEqual(len(self.read_settings(runtime)["hooks"]["PreToolUse"]), 1)

    def hook_commands(self, runtime):
        """Every DDL hook command in the runtime's user settings."""
        return [hook["command"] for groups in self.read_settings(runtime)["hooks"].values() for group in groups
                for hook in group["hooks"] if "ddl_gate.py" in hook["command"]]

    def test_install_names_its_own_interpreter_in_the_hook_commands_and_doctor_accepts_it(self):
        out = self.install()
        version = ".".join(map(str, sys.version_info[:3]))
        named = {ddl_setup.command_interpreter(command)[0]
                 for runtime in RUNTIMES for command in self.hook_commands(runtime)}
        self.assertEqual(len(named), 1, named)
        python = named.pop()
        self.assertEqual((os.path.isabs(python), os.path.realpath(python)), (True, os.path.realpath(sys.executable)))
        self.assertIn(f"info      the hook commands run {python} (Python {version})\n", out)
        for runtime, home in (("claude", '"$HOME"/.claude/hooks/'), ("codex", '"$HOME/.codex/hooks/')):
            for command in self.hook_commands(runtime):
                self.assertTrue(command.startswith(shlex.quote(python) + " " + home), command)
        code, lines = self.doctor("--claude", "--codex")
        self.assertEqual(code, 0, lines)
        for rt in RUNTIMES.values():
            line = f"OK        ~/{rt['home']}/{rt['settings']}: the hook commands run {python} (Python {version})"
            self.assertIn(line, lines)

    def test_the_hook_interpreter_is_the_python3_on_path_only_when_that_is_the_installing_one(self):
        same, other, empty = self.base / "same", self.base / "other", self.base / "empty"
        for directory in (same, other, empty):
            directory.mkdir()
        (same / "python3").symlink_to(os.path.realpath(sys.executable))  # a stable name that follows upgrades
        (other / "python3").write_text("#!/bin/sh\n")
        (other / "python3").chmod(0o755)
        for path, expected in ((same, str(same / "python3")), (other, sys.executable), (empty, sys.executable)):
            with self.subTest(path=path.name), mock.patch.dict(os.environ, {"PATH": str(path)}):
                self.assertEqual(ddl_setup.hook_python(), expected)

    def test_doctor_says_not_ok_for_hook_commands_that_name_an_old_missing_or_bare_python(self):
        self.install()
        old = self.base / "old python/python3"  # says it is 3.9.6 when asked, and runs the gate as this interpreter
        old.parent.mkdir()
        old.write_text('#!/bin/sh\nif [ "$1 $2" = "-I -c" ]; then echo 3.9.6; exit 0; fi\n'
                       f'exec {shlex.quote(sys.executable)} "$@"\n')
        old.chmod(0o755)
        missing = self.base / "gone/python3"
        said = "not OK    ~/.claude/settings.json: the hook commands run "
        too_old = f"{old}, which is Python 3.9.6, older than 3.11 (run install under Python 3.11 or later)"

        def name_in_hooks(python):
            """The Claude settings with each DDL hook command beginning with `python` in place of the installed one."""
            settings = self.read_settings("claude")
            for groups in settings["hooks"].values():
                for hook in (hook for group in groups for hook in group["hooks"] if "ddl_gate.py" in hook["command"]):
                    hook["command"] = shlex.quote(str(python)) + " " + ddl_setup.command_interpreter(hook["command"])[1]
            return settings

        frag = ddl_setup.fragment_for(ddl_setup.RUNTIMES["claude"])
        for python, line in ((old, too_old),
                             (missing, f"{missing}, which is missing (run install under Python 3.11 or later)"),
                             ("python3", "python3, whichever comes first on the host's PATH, which may be older than "
                                         "Python 3.11 (run install to name the interpreter's path)")):
            with self.subTest(python=python):
                settings, report = name_in_hooks(python), ddl_setup.Report()
                _, out = self.in_home(ddl_setup.doctor_hook_python, self.settings_path("claude"), settings, report)
                self.assertEqual((out, report.ok, report.bad), (said + line + "\n", 0, 1))
                self.assertEqual(ddl_setup.merged_state(settings, frag)[1], [],
                                 "a hook group is present whatever interpreter its commands name")
        # The whole doctor: the old interpreter still runs the probes, and its line is the one thing not OK.
        self.write_settings("claude", name_in_hooks(old))
        code, lines = self.doctor("--claude")
        self.assertEqual((code, [line for line in lines if line.startswith("not OK")]), (1, [said + too_old]))

    def test_installed_configs_enforce_stop_and_resume_for_both_runtimes(self):
        self.install()
        project = self.base / "project"
        nested = project / "src/pkg"
        nested.mkdir(parents=True)
        (project / "CLAUDE.md").write_text("→ DDL-PROTOCOL\n")  # the gate acts only in a DDL project
        for runtime in RUNTIMES:
            with self.subTest(runtime=runtime):
                self.lifecycle(runtime, self.read_settings(runtime), project, nested)

    def test_project_copies_run_from_nested_git_directory_and_keep_instructions(self):
        project = self.base / "project with spaces"
        nested = project / "src/pkg"
        nested.mkdir(parents=True)
        (project / "CLAUDE.md").write_text("→ DDL-PROTOCOL\n")  # the gate acts only in a DDL project
        subprocess.run(["git", "init", "--quiet", str(project)], env=self.env, check=True, capture_output=True)
        for rt in RUNTIMES.values():
            instruction = project / rt["instruction"]
            instruction.parent.mkdir(parents=True, exist_ok=True)
            instruction.write_text("Keep the project's existing instructions.\n")
        self.cli("install", "--project", str(project))
        first = {runtime: (project / rt["project_settings"]).read_bytes() for runtime, rt in RUNTIMES.items()}
        self.cli("install", "--project", str(project))
        for runtime, rt in RUNTIMES.items():
            with self.subTest(runtime=runtime):
                self.assertEqual((project / rt["instruction"]).read_text(), "Keep the project's existing instructions.\n")
                self.assertFalse((project / rt["gate"]).is_symlink())
                hooks = (project / rt["gate"]).parent
                for name in HOOK_FILES:  # a copy, not a link, of every gate file and the VERSION
                    self.assertFalse((hooks / name).is_symlink())
                    self.assertEqual((hooks / name).read_bytes(), (ROOT / rt["dist"] / "hooks" / name).read_bytes())
                self.assertEqual((project / rt["project_settings"]).read_bytes(), first[runtime])
                config = json.loads(first[runtime])
                self.lifecycle(runtime, config, project, nested)
                counts = [subprocess.run([sys.executable, "-I", str(hooks / name), "report", "--session", "setup-" + runtime],
                                         cwd=str(project), env=self.env, capture_output=True, encoding="utf-8", timeout=60)
                          for name in ("ddl_gate.py", "ddl_run.py")]  # the Run words of the copy, through either entry
                self.assertEqual([(proc.returncode, proc.stderr) for proc in counts], [(0, "")] * 2)
                late = '"kind":"late"' in (project / ".ddl/events.jsonl").read_text(encoding="utf-8")  # a line more tells of it
                self.assertEqual((len(counts[0].stdout.splitlines()), counts[0].stdout), (4 + late, counts[1].stdout))
                self.assertEqual(sorted(path.name for path in hooks.iterdir()), sorted(HOOK_FILES))  # no __pycache__
                transcript = self.base / (runtime + "-transcript.jsonl")
                data = self.payload(runtime, nested, transcript, source="resume")
                (project / "design.md").write_text("# Disposable project design\n")
                outputs = self.dispatch(config, "SessionStart", data, nested, project)
                if runtime == "codex":
                    self.assertIn("Disposable project design", outputs[0]["hookSpecificOutput"]["additionalContext"])
                else:  # Claude imports the notebook itself: a resume brings the rule its older instruction file lacks, and the time
                    self.assertEqual([re.sub(r"\n+", "\n", output["hookSpecificOutput"]["additionalContext"]).split("\n")[0][:32]
                                      for output in outputs], ["+++NEVER: Hand the principal an "])
                    self.assertRegex(outputs[0]["hookSpecificOutput"]["additionalContext"], r"(?m)^Now ")
        self.assertFalse((self.home / ".claude").exists())
        self.assertFalse((self.home / ".codex").exists())

    def test_install_doctor_and_uninstall_cover_each_gate_file(self):
        self.install()
        for runtime, name in (("claude", "ddl_run.py"), ("codex", "ddl_gate_core.py")):
            (self.home / RUNTIMES[runtime]["home"] / "hooks" / name).unlink()
        code, lines = self.doctor("--claude", "--codex")
        self.assertEqual(code, 1, lines)
        self.assertIn("not OK    ~/.claude/hooks/ddl_run.py missing", lines)
        self.assertIn("not OK    ~/.codex/hooks/ddl_gate_core.py missing", lines)
        self.assertRegex(lines[-1], r"^\d+ OK, 2 not OK$")  # the probes still pass: the entry resolves into dist/
        self.assertTrue(lines[-2].startswith("Ask an agent to set right what is not OK, also where a line names something to run. "), lines[-2])
        code, out = self.run_main("install", "--claude", "--codex")
        self.assertEqual(code, 0, out)
        for line in ("OK        link ~/.claude/hooks/ddl_run.py -> ", "OK        link ~/.codex/hooks/ddl_gate_core.py -> "):
            self.assertIn(line, out)
        self.assertEqual(self.doctor("--claude", "--codex")[0], 0)
        code, out = self.run_main("uninstall", "--claude", "--codex")
        self.assertEqual(code, 0, out)
        for rt in RUNTIMES.values():
            for name in HOOK_FILES:
                self.assertIn(f"OK        unlink ~/{rt['home']}/hooks/{name}\n", out)
            self.assertFalse((self.home / rt["home"] / "hooks").exists())

    def test_build_writes_the_field_notes_and_the_newest_release_into_the_hooks_of_both_hosts(self):
        spec = importlib.util.spec_from_file_location("ddl_build_release", BUILD)
        build = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(build)
        checkout = self.base / "checkout"
        for name in ("hosts", "protocol", "skills"):
            shutil.copytree(ROOT / name, checkout / name)
        (checkout / "tools").mkdir()
        for source in build.GATE_SOURCES:
            shutil.copyfile(ROOT / source, checkout / source)
        hooks = ("claude/.claude/hooks", "codex/.codex/hooks")
        before = build.generate(checkout)
        for hook in hooks:
            self.assertIn(f"{hook}/field_notes.json", before)
            self.assertNotIn(f"{hook}/RELEASE", before)  # no tag, no file
        git = ["git", "-C", str(checkout), "-c", "user.name=t", "-c", "user.email=t@example.com"]
        for args in (["init", "-q"], ["add", "-A"], ["commit", "-q", "-m", "one"], ["tag", "v6"],
                     ["commit", "-q", "--allow-empty", "-m", "two"], ["tag", "v7"]):
            subprocess.run(git + args, check=True, capture_output=True)
        after = build.generate(checkout)
        for hook in hooks:
            self.assertEqual(after[f"{hook}/RELEASE"], b"v7\n")
            self.assertEqual(after[f"{hook}/field_notes.json"], (ROOT / "tools/field_notes.json").read_bytes())

    def test_an_install_without_a_release_tag_removes_ddls_own_release_link_and_no_other(self):
        """Installed from a clone with a tag, then from one without: the old link would name the old release."""
        self.install()
        link = self.home / ".claude/hooks/RELEASE"
        source = ddl_setup.RUNTIMES["claude"]["links"]["hooks/RELEASE"]
        exists = pathlib.Path.exists
        for target, kept in (("/an older clone/" + source, False), (str(self.home / "mine"), True)):
            with self.subTest(target=target):
                if os.path.lexists(link):
                    link.unlink()
                link.symlink_to(target)
                with mock.patch.object(pathlib.Path, "exists", lambda path, **said: path != ddl_setup.ROOT / source
                                       and exists(path, **said)):
                    result, out = self.in_home(ddl_setup.main, ["install", "--claude"])
                self.assertFalse(result, out)
                self.assertEqual(os.path.lexists(link), kept, out)

    def test_doctor_ending_not_ok_prints_a_field_note_link_that_holds_no_path(self):
        self.install()
        (self.home / ".claude/hooks/ddl_run.py").unlink()
        code, lines = self.doctor("--claude", "--codex")
        self.assertEqual(code, 1, lines)
        link = [line for line in lines if "issues/new?template=field-note.yml" in line]
        self.assertEqual(len(link), 1, lines)
        self.assertRegex(lines[-1], r"^\d+ OK, 1 not OK$")
        self.assertEqual(lines.index(link[0]), len(lines) - 2)
        url = link[0][link[0].index("https://"):]
        self.assertTrue(url.startswith("https://github.com/SnowLightPath/DDL/issues/new?"), url)
        fields = urllib.parse.parse_qs(urllib.parse.urlsplit(url).query)
        # DDL's own file name stays, the path to it goes.
        self.assertTrue(fields["title"][0].startswith("doctor: ddl_run.py "), fields["title"])
        self.assertIn("- ddl_run.py ", fields["body"][0])
        for text in (url, fields["body"][0]):
            for private in (str(self.home), str(self.base), str(ROOT), os.path.basename(self.home), "/", ".claude"):
                if private == "/" and text is url:
                    continue
                self.assertNotIn(private, text)
        self.assertIn("Written by doctor", fields["body"][0].splitlines()[-1])
        # Of a path only DDL's own file or skill directory is kept; any other path is left out whole.
        for line, name in (("~/.claude/hooks/ddl_gate_core.py missing (run install)",
                            "ddl_gate_core.py missing (run install)"),
                           ("~/.claude/settings.json: hooks.PreToolUse missing",
                            "settings.json: hooks.PreToolUse missing"),
                           ("/home/alex/acme/.claude/skills/watch -> /home/alex/acme/x", "watch ->"),
                           ("/home/alex/watch/notes.txt and /home/alex/watch", "a check"),
                           ("/Users/alex/My Secret Project/acme: hooks missing", "hooks missing")):
            self.assertEqual(ddl_setup.check_name(line), name)

    # ---- the Codex agent definitions: regular files, since Codex opens one without following links ----

    def agent_copies(self):
        """The Codex agent definitions by name: (where install puts each, its file in dist/, the bytes install writes)."""
        placed = {name: self.home / f".codex/agents/{name}.toml" for name in AGENTS}
        source = {name: ROOT / f"dist/codex/.codex/agents/{name}.toml" for name in AGENTS}
        return placed, source, {name: COPY_MARK + source[name].read_bytes() for name in AGENTS}

    def test_codex_agent_definitions_are_regular_files_and_every_other_entry_stays_a_link(self):
        out = self.install()
        placed, source, wanted = self.agent_copies()
        written = {}
        for name in AGENTS:
            with self.subTest(name=name):
                self.assertEqual((placed[name].is_symlink(), placed[name].read_bytes()), (False, wanted[name]))
                self.assertIn(f"OK        copy ~/.codex/agents/{name}.toml from {source[name]}\n", out)
                # Uninstall compares with the tracked definition: the build copies it unchanged.
                self.assertEqual(source[name].read_bytes(), (ROOT / f"hosts/codex/agents/{name}.toml").read_bytes())
                if sys.version_info >= (3, 11):  # the marker is a comment: the copy reads as the definition does
                    import tomllib
                    self.assertEqual(tomllib.loads(placed[name].read_text(encoding="utf-8")),
                                     tomllib.loads(source[name].read_text(encoding="utf-8")))
                written[name] = (placed[name].stat().st_ino, placed[name].stat().st_mtime_ns)
                claude = self.home / f".claude/agents/{name}.md"
                self.assertEqual((claude.is_symlink(), os.path.realpath(claude)),
                                 (True, str((ROOT / f"dist/claude/.claude/agents/{name}.md").resolve())))
                self.assertIn(f"OK        link ~/.claude/agents/{name}.md -> ", out)
        for runtime, rt in RUNTIMES.items():
            for kind, count in (("skills", len(ddl_setup.SKILLS)), ("hooks", len(HOOK_FILES))):
                with self.subTest(runtime=runtime, kind=kind):
                    entries = list((self.home / rt["home"] / kind).iterdir())
                    self.assertEqual((len(entries), all(entry.is_symlink() for entry in entries)), (count, True), entries)
        # A second install writes nothing there, and doctor holds each copy against dist/.
        code, out = self.run_main("install", "--claude", "--codex")
        self.assertEqual(code, 0, out)
        for name in AGENTS:
            self.assertIn(f"OK        copy ~/.codex/agents/{name}.toml (unchanged)\n", out)
            self.assertEqual((placed[name].stat().st_ino, placed[name].stat().st_mtime_ns, placed[name].read_bytes()),
                             (*written[name], wanted[name]))
        code, lines = self.doctor("--claude", "--codex")
        self.assertEqual(code, 0, lines)
        for name in AGENTS:
            self.assertIn(f"OK        ~/.codex/agents/{name}.toml is a copy of dist/codex/.codex/agents/{name}.toml", lines)
            self.assertIn(f"OK        ~/.claude/agents/{name}.md -> dist/claude/.claude/agents/{name}.md", lines)

    def test_install_puts_a_copy_in_the_place_of_an_agent_link_and_of_a_marked_file(self):
        self.install()
        placed, source, wanted = self.agent_copies()
        tracked = {name: source[name].read_bytes() for name in AGENTS}
        own = self.base / "own/worker.toml"
        own.parent.mkdir()
        own.write_text('name = "the user\'s own"\n')

        def reinstalled(was):
            """install, first as a dry run that writes nothing, puts both copies there and says what each was."""
            before = {name: (placed[name].is_symlink(), placed[name].read_bytes()) for name in AGENTS}
            for options in (["--dry-run"], []):
                code, out = self.run_main("install", "--codex", *options)
                self.assertEqual(code, 0, out)
                for name in AGENTS:
                    self.assertIn(f"OK        copy ~/.codex/agents/{name}.toml from {source[name]} ({was[name]})\n", out)
                    self.assertEqual((placed[name].is_symlink(), placed[name].read_bytes()),
                                     before[name] if options else (False, wanted[name]))
            self.assertEqual(self.doctor("--codex")[0], 0)

        def not_ok(lines):
            return [line for line in lines if line.startswith("not OK")]

        # The link an older install left, and a link to a file of the user's: each is replaced, never written through.
        for name, target in (("explorer", source["explorer"]), ("worker", own)):
            placed[name].unlink()
            placed[name].symlink_to(target)
        code, lines = self.doctor("--codex")
        self.assertEqual(code, 1, lines)
        self.assertEqual(not_ok(lines), [
            f"not OK    ~/.codex/agents/{name}.toml -> {target}: Codex does not open this file through a link "
            "(run install to put a copy in its place)" for name, target in (("explorer", source["explorer"]), ("worker", own))])
        reinstalled({"explorer": f"was a link to {source['explorer']}", "worker": f"was a link to {own}"})
        self.assertEqual(own.read_text(), 'name = "the user\'s own"\n')
        self.assertEqual({name: source[name].read_bytes() for name in AGENTS}, tracked)
        # A marked file that differs is DDL's to rewrite: an older definition, and one whose every line an editor
        # ended with a carriage return and a line feed, the marker's own line too.
        placed["explorer"].write_bytes(COPY_MARK + b'name = "an older definition"\n')
        placed["worker"].write_bytes(wanted["worker"].replace(b"\n", b"\r\n"))
        code, lines = self.doctor("--codex")
        self.assertEqual(code, 1, lines)
        self.assertEqual(not_ok(lines), [f"not OK    ~/.codex/agents/{name}.toml differs from "
                                         f"dist/codex/.codex/agents/{name}.toml (run install)" for name in AGENTS])
        reinstalled(dict.fromkeys(AGENTS, "updated"))
        # A marker line that ends with the file, and a copy that is gone.
        placed["explorer"].write_bytes(COPY_MARK[:-1])
        placed["worker"].unlink()
        code, lines = self.doctor("--codex")
        self.assertEqual(code, 1, lines)
        self.assertEqual(not_ok(lines), [
            "not OK    ~/.codex/agents/explorer.toml differs from dist/codex/.codex/agents/explorer.toml (run install)",
            "not OK    ~/.codex/agents/worker.toml missing (run install)"])
        code, out = self.run_main("install", "--codex")
        self.assertEqual(code, 0, out)
        self.assertIn(f"OK        copy ~/.codex/agents/explorer.toml from {source['explorer']} (updated)\n", out)
        self.assertIn(f"OK        copy ~/.codex/agents/worker.toml from {source['worker']}\n", out)
        self.assertEqual({name: placed[name].read_bytes() for name in AGENTS}, wanted)

    def test_an_agent_file_that_is_not_ddls_copy_is_refused_and_kept(self):
        self.install()
        placed, source, wanted = self.agent_copies()
        worker = placed["worker"]

        def a_file_of_the_users():
            worker.write_text('name = "the user\'s own"\n')

        def an_empty_file():
            worker.write_bytes(b"")

        def the_marker_on_the_second_line():
            worker.write_bytes(b"\n" + wanted["worker"])

        def the_marker_with_more_words():
            worker.write_bytes(COPY_MARK[:-1] + b" Mine now.\n" + source["worker"].read_bytes())

        def a_directory():
            worker.mkdir()
            (worker / "kept.toml").write_text("kept\n")

        def an_unreadable_copy():
            worker.write_bytes(wanted["worker"])
            worker.chmod(0)

        def kept():
            if worker.is_dir():
                return sorted(path.name for path in worker.iterdir())
            mode = stat.S_IMODE(worker.stat().st_mode)
            return mode, worker.stat().st_ino, worker.read_bytes() if mode & 0o400 else worker.stat().st_size

        def cleared():
            shutil.rmtree(worker) if worker.is_dir() else worker.unlink()

        cases = [a_file_of_the_users, an_empty_file, the_marker_on_the_second_line, the_marker_with_more_words, a_directory]
        if not ROOT_USER:
            cases.append(an_unreadable_copy)
        for prepare in cases:
            with self.subTest(case=prepare.__name__):
                cleared()
                prepare()
                before = kept()
                for options in (["--dry-run"], []):
                    code, out = self.run_main("install", "--codex", *options)
                    self.assertEqual(code, 0, out)  # a line that is `not OK` for this leaves install's exit status as it was
                    self.assertIn("not OK    ~/.codex/agents/worker.toml exists and is not DDL's copy; "
                                  "once you say so, an agent moves it away and installs again\n", out)
                    self.assertIn("OK        copy ~/.codex/agents/explorer.toml (unchanged)\n", out)
                    self.assertEqual(kept(), before)
                code, lines = self.doctor("--codex")
                self.assertEqual(code, 1, lines)
                self.assertEqual([line for line in lines if line.startswith("not OK")],
                                 ["not OK    ~/.codex/agents/worker.toml is not DDL's copy (once you say so, an agent moves it away and installs)"])
                code, out = self.run_main("uninstall", "--codex", "--dry-run")
                self.assertEqual(code, 0, out)
                self.assertIn("info      ~/.codex/agents/worker.toml is not DDL's; left in place\n", out)
                self.assertIn("OK        remove ~/.codex/agents/explorer.toml\n", out)
                self.assertEqual((kept(), placed["explorer"].read_bytes()), (before, wanted["explorer"]))
        # Uninstall leaves it where it is, and the directory that still holds it.
        cleared()
        a_file_of_the_users()
        code, out = self.run_main("uninstall", "--codex")
        self.assertEqual(code, 0, out)
        self.assertIn("info      ~/.codex/agents/worker.toml is not DDL's; left in place\n", out)
        self.assertEqual(sorted(path.name for path in worker.parent.iterdir()), ["worker.toml"])
        self.assertEqual(worker.read_text(), 'name = "the user\'s own"\n')

    @unittest.skipIf(ROOT_USER, "file modes do not stop root")
    def test_an_agents_directory_nobody_may_search_is_a_line_in_each_command_and_exit_1(self):
        self.install()
        agents = self.home / ".codex/agents"
        agents.chmod(0)
        self.addCleanup(agents.chmod, 0o700)
        unseen = ["not OK    ~/.codex/agents/{}.toml cannot be looked at (Permission denied)".format(name) for name in AGENTS]
        code, lines = self.doctor("--codex")
        self.assertEqual(code, 1, lines)
        self.assertEqual([line for line in lines if line.startswith("not OK")], unseen)
        for command, tail in (("install", "; copy not written"), ("uninstall", "; left in place")):
            with self.subTest(command=command):
                code, out = self.run_main(command, "--codex")
                self.assertEqual(code, 1, out)
                self.assertEqual([line for line in out.splitlines() if line.startswith("not OK")],
                                 [line + tail for line in unseen])
        # Nothing was written or removed there, and the rest of the uninstall was done.
        agents.chmod(0o700)
        _, _, wanted = self.agent_copies()
        self.assertEqual({path.stem: path.read_bytes() for path in agents.iterdir()}, wanted)
        self.assertEqual(sorted(path.name for path in (self.home / ".codex").iterdir()), ["agents"])

    def test_uninstall_removes_the_agent_copies_install_wrote_and_keeps_a_changed_one(self):
        self.install()
        placed, source, wanted = self.agent_copies()
        changed = wanted["worker"] + b"# a line the user added\n"
        placed["worker"].write_bytes(changed)
        for options in (["--dry-run"], []):
            code, out = self.run_main("uninstall", "--codex", *options)
            self.assertEqual(code, 0, out)
            self.assertIn("OK        remove ~/.codex/agents/explorer.toml\n", out)
            self.assertIn("info      ~/.codex/agents/worker.toml differs from DDL's hosts/codex/agents/worker.toml; "
                          "left in place (an agent deletes it once you want it gone)\n", out)
            self.assertEqual((placed["explorer"].exists(), placed["worker"].read_bytes()), (bool(options), changed))
        # The link an older install left is still removed, and so is a copy whose marker line alone ends another way;
        # the directory uninstall left empty goes with them.
        self.install()
        placed["explorer"].unlink()
        placed["explorer"].symlink_to(source["explorer"])
        placed["worker"].write_bytes(COPY_MARK[:-1] + b"\r\n" + source["worker"].read_bytes())
        out = self.cli("uninstall", "--codex")
        self.assertIn("OK        unlink ~/.codex/agents/explorer.toml\n", out)
        self.assertIn("OK        remove ~/.codex/agents/worker.toml\n", out)
        self.assertFalse((self.home / ".codex/agents").exists(), "the directory uninstall left empty is removed")
        # A link of the user's in that place is not DDL's, and neither is an agent definition of another name.
        self.install()
        own = self.base / "own.toml"
        own.write_text('name = "the user\'s own"\n')
        placed["explorer"].unlink()
        placed["explorer"].symlink_to(own)
        custom = self.codex_file("agents/custom.toml", 'name = "custom"\n')
        out = self.cli("uninstall", "--codex")
        self.assertIn("info      ~/.codex/agents/explorer.toml is not DDL's; left in place\n", out)
        self.assertIn("OK        remove ~/.codex/agents/worker.toml\n", out)
        self.assertEqual((os.readlink(placed["explorer"]), own.read_text(), custom.read_text(), placed["worker"].exists()),
                         (str(own), 'name = "the user\'s own"\n', 'name = "custom"\n', False))

    def test_an_update_that_no_listed_key_signed_is_refused_and_the_installed_version_stays(self):
        """Both ways an update comes in, `git pull` and the update word, ask the list the clone already holds."""
        published, clone, me = self.base / "published", self.base / "clone", {"GIT_CONFIG_GLOBAL": os.devnull, "LANG": "en_US.UTF-8"}
        for role, what in itertools.product(("AUTHOR", "COMMITTER"), (("NAME", "t"), ("EMAIL", "t@example.invalid"))):
            me[f"GIT_{role}_{what[0]}"] = what[1]

        def run(cwd, *words, expected=0):
            proc = subprocess.run(words, cwd=cwd, env={**self.env, **me}, capture_output=True, text=True, timeout=60)
            self.assertEqual(proc.returncode, expected, proc.stdout + proc.stderr)
            return proc.stdout.strip()

        def publish(version, key, listed, after="HEAD", end="\n"):
            run(published, "git", "reset", "-q", "--hard", after)
            (published / "version").write_text(version)
            lines = ['* namespaces="git" {} {}\n'.format(*(self.base / f"{name}.pub").read_text().split()[:2])
                     for name in listed.split()]
            (published / "bin/signers").write_text("# who signs" + end + "".join(lines))
            (published / "bin/ddl_setup.py").write_text(  # an install that fails while a file `busy` lies beside it
                "import pathlib, sys\nif pathlib.Path(__file__).with_name('busy').exists():\n    sys.exit(1)\n"
                f"sys.path.insert(0, {str(ROOT / 'bin')!r})\nimport ddl_update\n"
                "ddl_update.unfinished(pathlib.Path(__file__).parents[1], ended=('claude', 'codex'))\n")
            run(published, "git", "add", "-A")
            run(published, "git", "-c", "gpg.format=ssh", "-c", f"user.signingkey={self.base / key}", "commit", "-q", "-m",
                version, *(["-S"] if key else []))
            return run(published, "git", "rev-parse", "HEAD")

        for key in ("usual", "another"):
            run(self.base, "ssh-keygen", "-q", "-t", "ecdsa", "-N", "", "-f", key)
        run(self.base, "git", "init", "-q", "-b", "main", "published")
        run(published, "git", "commit", "-q", "--allow-empty", "-m", "start")
        (published / "bin").mkdir()
        installed = publish("v1", "usual", "usual")
        run(self.base, "git", "clone", "-q", "published", "clone")
        self.in_home(ddl_setup.updates.guard, clone, "install", ddl_setup.Report(False))
        with mock.patch.dict(self.env, me):
            for key, listed in (("", "usual"), ("another", "usual"), ("another", "another")):  # the last brings its own list
                with self.subTest(key=key, listed=listed):
                    publish("v2", key, listed, installed)
                    run(clone, "git", "pull", "-q", expected=128)
                    came, said = self.in_home(ddl_setup.updates.take_in, clone, "v1", ["claude", "codex"])
                    self.assertEqual((came, said), (None, "Stopped: this update does not carry the usual signature. "
                                                          "You stay on v1.\n"))
                    self.assertEqual((run(clone, "git", "rev-parse", "HEAD"), (clone / "version").read_text()), (installed, "v1"))
            publish("v2", "usual", "usual another", installed)  # from here on either key signs
            words = mock.Mock(dry_run=False, claude=True, codex=True, opencode=False, project=None)
            busy = clone / "bin/busy"
            busy.touch()
            with mock.patch.object(ddl_setup, "ROOT", clone):
                update = lambda: self.in_home(ddl_setup.cmd_update, words, ddl_setup.Report(False))
                self.assertEqual(update()[0], 1)
                self.assertEqual((clone / "version").read_text(), "v2")
                again = "No newer version. The last update was not installed to its end; that is done now.\n"
                self.assertEqual(update(), (1, again))
                busy.unlink()
                self.assertEqual(update(), (0, again))
                code, said = update()
                self.assertEqual((code, said.partition(".")[0]), (0, "No newer version"))
                self.assertNotIn("not installed", said)
                publish("v3", "another", "usual another")
                self.assertEqual((update()[0], (clone / "version").read_text()), (0, "v3"))
            # A clone that skipped the version that listed a new key: each version is held against the list before it.
            # After a lone carriage return the new key still stands in the comment, for ssh-keygen as for a reader.
            for first, end, taken in (("another", "\n", False), ("", "\n", False), ("usual", "\r", False), ("usual", "\n", True)):
                with self.subTest(first=first, end=end):
                    run(clone, "git", "reset", "-q", "--hard", installed)
                    publish("v2", first, "another usual", installed, end)
                    tip = publish("v3", "another", "another")
                    came, said = self.in_home(ddl_setup.updates.take_in, clone, "v1", ["claude", "codex"])
                    self.assertEqual((came, said), (True, "") if taken else (
                        None, "Stopped: this update does not carry the usual signature. You stay on v1.\n"))
                    self.assertEqual((run(clone, "git", "rev-parse", "HEAD"), (clone / "version").read_text()),
                                     (tip, "v3") if taken else (installed, "v1"))
            # The version whose list holds no key is the last one that is signed: it comes in both ways, its install takes
            # out what made `git pull` ask, and the next ones come in without a signature, both ways, also past it.
            ours = lambda: [run(clone, "git", "config", "--local", "--default", "", "--get", name)  # noqa: E731
                            for name in (ddl_setup.updates.OPTIONS, ddl_setup.updates.LIST)]
            guard = lambda action, dry=False: self.in_home(  # noqa: E731
                ddl_setup.updates.guard, clone, action, ddl_setup.Report(dry))[1]
            before = ours()
            self.assertEqual(all(before), True, before)
            for way in ("update", "pull", "past it"):
                with self.subTest(way=way):
                    run(clone, "git", "reset", "-q", "--hard", installed)
                    guard("install")
                    self.assertEqual(ours(), before)
                    publish("v2", "usual", "", installed)
                    if way == "past it":
                        publish("v3", "", "")
                    if way == "pull":
                        run(clone, "git", "pull", "-q")
                    else:
                        self.assertEqual(self.in_home(ddl_setup.updates.take_in, clone, "v1", ["claude"]), (True, ""))
                    self.assertEqual((clone / "version").read_text(), "v3" if way == "past it" else "v2")
                    self.assertEqual(guard("doctor").count("`git pull` would refuse the next update (run install)"), 2)
                    guard("install", dry=True)
                    self.assertEqual(ours(), before)
                    guard("install")
                    self.assertEqual((ours(), guard("doctor"), guard("install")), (["", ""], "", ""))
                    publish("v4", "", "")
                    run(clone, "git", "pull", "-q")
                    publish("v5", "", "")
                    self.assertEqual(self.in_home(ddl_setup.updates.take_in, clone, "v4", ["claude"]), (True, ""))
                    self.assertEqual((clone / "version").read_text(), "v5")
            run(clone, "git", "config", "branch.main.mergeOptions", "--verify-signatures")  # the person's own way of asking
            guard("install")
            self.assertEqual(ours(), ["--verify-signatures", ""])
            run(clone, "git", "config", "--unset", "branch.main.mergeOptions")
            moved = ["--ff-only --verify-signatures", "/where the clone was/bin/signers"]
            for values, kept in ((moved, ["", ""]), (["", "/a list of the person's/bin/signers"],) * 2):
                for name, value in zip((ddl_setup.updates.OPTIONS, ddl_setup.updates.LIST), values):
                    if value:
                        run(clone, "git", "config", name, value)
                guard("install")
                self.assertEqual(ours(), kept)
            run(clone, "git", "config", ddl_setup.updates.OPTIONS, moved[0])
            (clone / ".git/config.lock").write_text("")  # another Git holds the file: said as it is, and no "removed"
            self.assertIn("not OK    remove branch.main.mergeOptions", guard("install"))
            (clone / ".git/config.lock").unlink()
            guard("install")
            self.assertEqual(ours(), ["", ""])
            # An install notes by itself, also after a `git pull`, for which host it did not end; an uninstall forgets the host.
            left = lambda **words: self.in_home(ddl_setup.updates.unfinished, clone, **words)[0]
            hooks = self.codex_file("hooks.json", "{")
            self.cli("install", "--claude", "--codex", "--checkout", str(clone), expected=1)
            self.assertEqual(left(), {"codex"})
            self.cli("install", "--claude", "--codex", "--checkout", str(clone), "--dry-run", expected=1)
            hooks.unlink()
            self.cli("install", "--codex", "--checkout", str(clone))
            self.assertEqual(left(), set())
            own = self.home / ".claude/skills/turn"  # a file of the person's in the place of a link
            own.unlink()
            own.write_text("mine")
            self.assertIn("not OK    ~/.claude/skills/turn exists",
                          self.cli("install", "--claude", "--codex", "--checkout", str(clone)))
            self.assertEqual(left(), {"claude"})
            own.unlink()
            self.cli("install", "--claude", "--checkout", str(clone))
            self.assertEqual(left(), set())
            words.claude = False
            with mock.patch.object(ddl_setup.updates, "unfinished") as noted:
                self.in_home(ddl_setup.cmd_uninstall, words, ddl_setup.Report(False))
            noted.assert_called_once_with(ddl_setup.ROOT, ended=["codex"])

    def test_uninstall_from_a_checkout_without_dist_removes_the_agent_copies(self):
        self.install()
        placed, _, _ = self.agent_copies()
        checkout = self.base / "checkout"  # the sources uninstall reads, and no dist/
        for name in ("hosts", "protocol", "skills"):
            shutil.copytree(ROOT / name, checkout / name)
        for name in ("bin/ddl_setup.py", "bin/ddl_permissions.py", "bin/ddl_update.py", "bin/ddl_copy.py", "bin/ddl_opencode.py", "tools/build.py", "tools/field_notes.json",
                     *(f"tools/{name}" for name in (*GATE_FILES, "ddl_ice.py", "ddl_usage.py"))):
            (checkout / name).parent.mkdir(exist_ok=True)
            shutil.copyfile(ROOT / name, checkout / name)
        proc = subprocess.run([sys.executable, "-I", str(checkout / "bin/ddl_setup.py"), "uninstall", "--claude", "--codex"],
                              env=self.env, cwd=self.base, capture_output=True, text=True, timeout=120)
        self.assertEqual((proc.returncode, proc.stderr), (0, ""), proc.stdout)
        for name in AGENTS:
            self.assertIn(f"OK        remove ~/.codex/agents/{name}.toml\n", proc.stdout)
            self.assertIn(f"OK        unlink ~/.claude/agents/{name}.md\n", proc.stdout)
            self.assertFalse(os.path.lexists(placed[name]))
        self.assertFalse((checkout / "dist").exists(), "uninstall builds nothing")
        for runtime, rt in RUNTIMES.items():
            with self.subTest(runtime=runtime):
                self.assertEqual(sorted(path.name for path in (self.home / rt["home"]).iterdir()), [])

    def test_a_copy_behind_a_link_to_a_directory_is_named_where_it_really_is(self):
        placed, source, wanted = self.agent_copies()
        codex = self.home / ".codex"
        for case, link, kept, shown in (
                ("agents/ kept in the home directory", codex / "agents", self.home / "kept elsewhere", "~/kept elsewhere"),
                ("agents/ kept outside it", codex / "agents", self.base / "outside", os.path.realpath(self.base / "outside")),
                ("the whole runtime home kept elsewhere", codex, self.base / "codex elsewhere/agents",
                 os.path.realpath(self.base / "codex elsewhere/agents"))):
            with self.subTest(case=case):
                kept.mkdir(parents=True)
                link.parent.mkdir(exist_ok=True)
                link.symlink_to(kept if link.name == "agents" else kept.parent)
                names = {name: f"~/.codex/agents/{name}.toml (in {shown})" for name in AGENTS}
                for options in (["--dry-run"], []):
                    code, out = self.run_main("install", "--codex", *options)
                    self.assertEqual(code, 0, out)
                    for name in AGENTS:
                        self.assertIn(f"OK        copy {names[name]} from {source[name]}\n", out)
                    self.assertEqual({path.name: path.read_bytes() for path in kept.iterdir()},
                                     {} if options else {f"{name}.toml": wanted[name] for name in AGENTS})
                code, out = self.run_main("install", "--codex")
                self.assertIn(f"OK        copy {names['explorer']} (unchanged)\n", out)
                # One copy as installed, one that is older, one file of the user's beside them.
                (kept / "worker.toml").write_bytes(COPY_MARK + b'name = "an older definition"\n')
                (kept / "custom.toml").write_text('name = "custom"\n')
                code, lines = self.doctor("--codex")
                self.assertEqual(code, 1, lines)
                self.assertIn(f"OK        {names['explorer']} is a copy of dist/codex/.codex/agents/explorer.toml", lines)
                self.assertEqual([line for line in lines if line.startswith("not OK")],
                                 [f"not OK    {names['worker']} differs from dist/codex/.codex/agents/worker.toml (run install)"])
                for options in (["--dry-run"], []):
                    code, out = self.run_main("uninstall", "--codex", *options)
                    self.assertEqual(code, 0, out)
                    self.assertIn(f"OK        remove {names['explorer']}\n", out)
                    self.assertIn(f"info      {names['worker']} differs from DDL's hosts/codex/agents/worker.toml; "
                                  "left in place (an agent deletes it once you want it gone)\n", out)
                    self.assertEqual(sorted(path.name for path in kept.iterdir()),
                                     ["custom.toml", *["explorer.toml"][:bool(options)], "worker.toml"])
                self.assertEqual(os.path.realpath(link), os.path.realpath(kept if link.name == "agents" else kept.parent))
                link.unlink()
                if codex.is_dir():
                    codex.rmdir()  # uninstall left nothing else in it
        # A link above the home directory moves nothing inside it: no line names another place.
        above = self.base / "a link to the home directory"
        above.symlink_to(self.home)
        with mock.patch.dict(os.environ, HOME=str(above)):
            self.assertEqual(ddl_setup.placed(above / ".codex/agents/explorer.toml"), "~/.codex/agents/explorer.toml")

    def test_a_link_whose_target_only_ends_like_ddls_path_is_the_users_and_is_kept(self):
        self.install()
        # The path of each target ends with the characters of DDL's source path, and not with its components.
        own = {".codex/agents/explorer.toml": self.base / "not-dist/codex/.codex/agents/explorer.toml",
               ".claude/skills/draft": self.base / "not-dist/claude/.claude/skills/draft",
               ".codex/rules/ddl.rules": self.base / "not-dist/codex/.codex/rules/ddl.rules"}
        # Whole components, in another checkout and with a slash behind them: DDL's, though nothing is there.
        theirs = {".claude/skills/realize": str(self.base / "another checkout/dist/claude/.claude/skills/realize"),
                  ".codex/skills/reflect": str(self.base / "another checkout/dist/codex/.agents/skills/reflect") + "/"}
        for rel, target in {**own, **theirs}.items():
            link = self.home / rel
            if os.path.lexists(link):
                link.unlink()
            link.parent.mkdir(exist_ok=True)
            if rel in own:
                target.parent.mkdir(parents=True)
                target.write_text("the user's own\n")
            os.symlink(target, link)
        code, lines = self.doctor("--codex")
        self.assertIn("info      ~/.codex/rules/ddl.rules is not DDL's; left in place", lines)
        for options in (["--dry-run"], []):
            code, out = self.run_main("uninstall", "--claude", "--codex", *options)
            self.assertEqual(code, 0, out)
            for rel in own:
                with self.subTest(rel=rel, options=options):
                    self.assertEqual(out.count(f"info      ~/{rel} is not DDL's; left in place\n"), rel != ".codex/rules/ddl.rules")
                    self.assertNotIn(f"unlink ~/{rel}\n", out)
                    self.assertEqual((os.readlink(self.home / rel), own[rel].read_text()), (str(own[rel]), "the user's own\n"))
            for rel in theirs:
                with self.subTest(rel=rel, options=options):
                    self.assertIn(f"OK        unlink ~/{rel}\n", out)
                    self.assertEqual(os.path.lexists(self.home / rel), bool(options))

    def test_a_ddl_link_whose_target_is_spelled_another_way_is_ddls_for_install_doctor_and_uninstall(self):
        self.install()
        # The same files as install links, each named with what changes no path: a doubled slash, a `.`, a slash
        # at the end; and with `..` in front of DDL's path, where it changes nothing of what follows.
        spelled = {".claude/skills/draft": ("dist/claude/.claude/skills/draft", f"{ROOT}/dist//claude/.claude/skills/draft"),
                   ".claude/skills/realize": ("dist/claude/.claude/skills/realize", f"{ROOT}/./dist/claude/./.claude/skills/realize/"),
                   ".codex/hooks/ddl_run.py": ("dist/codex/.codex/hooks/ddl_run.py", f"{ROOT}//dist/codex/.codex/hooks//ddl_run.py"),
                   ".codex/skills/docs": ("dist/codex/.agents/skills/docs", f"{ROOT}/tools/../dist/codex/.agents/skills/docs")}
        # `..` inside DDL's path is not worked out: install and doctor follow the link, uninstall leaves it and says so.
        inside = ".claude/skills/commit"
        for rel, target in {**{rel: target for rel, (_, target) in spelled.items()},
                            inside: f"{ROOT}/dist/claude/../claude/.claude/skills/commit"}.items():
            (self.home / rel).unlink()
            os.symlink(target, self.home / rel)
        code, out = self.run_main("install", "--claude", "--codex")
        self.assertEqual(code, 0, out)
        code, lines = self.doctor("--claude", "--codex")
        self.assertEqual(code, 0, lines)
        for rel, (source, target) in spelled.items():
            with self.subTest(rel=rel):
                self.assertIn(f"OK        link ~/{rel} (unchanged)\n", out)
                self.assertIn(f"OK        ~/{rel} -> {source}", lines)
                self.assertEqual(os.readlink(self.home / rel), target)
        for options in (["--dry-run"], []):
            code, out = self.run_main("uninstall", "--claude", "--codex", *options)
            self.assertEqual(code, 0, out)
            for rel in spelled:
                with self.subTest(rel=rel, options=options):
                    self.assertIn(f"OK        unlink ~/{rel}\n", out)
                    self.assertEqual(os.path.lexists(self.home / rel), bool(options))
            self.assertIn(f"info      ~/{inside} is not DDL's; left in place\n", out)
        self.assertTrue(os.path.islink(self.home / inside))

    def test_doctor_hook_probes_link_every_gate_file_into_their_disposable_home(self):
        base = self.base / "standin"
        (base / "hooks").mkdir(parents=True)
        for name in GATE_FILES:
            (base / "hooks" / name).write_text("# stand-in\n")
        settings = {"hooks": {"PreToolUse": [{"matcher": ".*", "hooks": [{
            "type": "command", "command": 'python3 "$HOME/.codex/hooks/ddl_gate.py"'}]}]}}
        seen = []

        def outputs(settings, event, payload, env, cwd):
            hooks = pathlib.Path(env["HOME"]) / ".codex/hooks"
            seen.append(sorted((path.name, os.readlink(path)) for path in hooks.iterdir()))
            return []

        with mock.patch.object(ddl_setup, "configured_hook_outputs", outputs):
            self.in_home(ddl_setup.doctor_git_hooks, "codex", base, settings, ddl_setup.Report())
        self.assertEqual(seen, [sorted((name, str(base / "hooks" / name)) for name in GATE_FILES)] * 6)

    def test_retired_push_rule_link_is_not_ok_until_install_removes_it(self):
        self.install()
        rules = self.home / ".codex/rules"
        rules.mkdir()
        old = ROOT / "dist/codex/.codex/rules/ddl.rules"  # gone from dist/: the link an older install left dangles
        (rules / "ddl.rules").symlink_to(old)
        code, lines = self.doctor("--codex")
        self.assertEqual(code, 1, lines)
        self.assertEqual([line for line in lines if line.startswith("not OK")],
                         [f"not OK    ~/.codex/rules/ddl.rules -> {old}: DDL no longer installs it (run install to remove it)"])
        self.assertEqual(sum("deny (independent Git review)" in line for line in lines), 6)
        code, out = self.run_main("install", "--codex", "--dry-run")
        self.assertIn(f"OK        remove ~/.codex/rules/ddl.rules (was {old}; DDL no longer installs it)\n", out)
        self.assertTrue((rules / "ddl.rules").is_symlink())
        code, out = self.run_main("install", "--codex")
        self.assertEqual(code, 0, out)
        self.assertIn(f"OK        remove ~/.codex/rules/ddl.rules (was {old}; DDL no longer installs it)\n", out)
        self.assertFalse(rules.exists(), "the directory install left empty is removed")
        self.assertIn("OK        ~/.codex/rules/ddl.rules absent (DDL no longer installs it)", self.doctor("--codex")[1])
        # The user's own rules stay, and so does a file of that name that is not DDL's link.
        rules.mkdir()
        self.codex_file("rules/default.rules", 'prefix_rule(pattern=["ls"], decision="allow")\n')
        (rules / "ddl.rules").symlink_to(old)
        self.install()
        self.assertEqual(sorted(path.name for path in rules.iterdir()), ["default.rules"])
        self.codex_file("rules/ddl.rules", "# the user's own file\n")
        out = self.install()
        self.assertNotIn("remove ~/.codex/rules/ddl.rules", out)
        self.assertIn("info      ~/.codex/rules/ddl.rules is not DDL's; left in place", self.doctor("--codex")[1])
        self.assertEqual((rules / "ddl.rules").read_text(), "# the user's own file\n")
        # Uninstall removes a retired link an install from before its retirement left.
        (rules / "ddl.rules").unlink()
        (rules / "ddl.rules").symlink_to(old)
        out = self.cli("uninstall", "--codex")
        self.assertIn("OK        unlink ~/.codex/rules/ddl.rules\n", out)
        self.assertEqual(sorted(path.name for path in rules.iterdir()), ["default.rules"])
        self.assertFalse(self.codex_log.exists(), "neither install nor doctor runs the Codex executable")

    def test_the_copy_an_older_install_left_in_the_hooks_goes_and_a_file_of_the_persons_stays(self):
        """`hooks/ddl_door.py`, a copy with DDL's mark in the home and one without it in a project, goes with the next
        install and with uninstall when it is as DDL wrote it; one that somebody changed, or their own, stays."""
        self.install()
        name, wrote = ddl_setup.DOOR
        text = "#!/usr/bin/env python3\n# as DDL wrote it\n"
        mark, changed = ddl_setup.COPY_MARK + b"\n", text + "# and a line of the person's\n"
        known = wrote | {hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]}
        project, _ = self.used_project()
        with contextlib.ExitStack() as patches:
            for runtime in RUNTIMES:
                retired = ddl_setup.RUNTIMES[runtime]["retired"]
                patches.enter_context(mock.patch.dict(retired, {f"hooks/{name}": (retired[f"hooks/{name}"][0], known)}))
            for runtime, rt in RUNTIMES.items():
                old = self.home / rt["home"] / "hooks" / name
                line = f"~/{rt['home']}/hooks/{name}"
                with self.subTest(runtime=runtime):
                    old.write_bytes(mark + text.encode("utf-8"))
                    code, lines = self.doctor("--" + runtime)
                    self.assertEqual((code, [one for one in lines if one.startswith("not OK")]), (
                        1, [f"not OK    {line} -> DDL's copy: DDL no longer installs it (run install to remove it)"]))
                    code, out = self.run_main("install", "--" + runtime)
                    self.assertEqual((code, old.exists()), (0, False), out)
                    self.assertIn(f"OK        remove {line} (was DDL's copy; DDL no longer installs it)\n", out)
                    for theirs in (text.encode("utf-8"), mark + changed.encode("utf-8")):  # without the mark no install made it
                        old.write_bytes(theirs)
                        self.assertEqual(self.run_main("install", "--" + runtime)[0], 0)
                        self.assertEqual(old.read_bytes(), theirs)
                    self.assertIn(f"info      {line} is not DDL's; left in place", self.doctor("--" + runtime)[1])
                    old.write_bytes(mark + text.encode("utf-8"))
                    self.assertIn(f"OK        unlink {line}\n", self.run_main("uninstall", "--" + runtime)[1])
                    self.assertFalse(old.exists())
            for content, stays in ((text, False), (changed, True)):
                for rt in RUNTIMES.values():
                    old = project / rt["home"] / "hooks" / name
                    old.parent.mkdir(parents=True, exist_ok=True)
                    old.write_text(content)
                code, out = self.run_main("install", "--project", str(project), "--claude", "--codex")
                self.assertEqual((code, [path.read_text() for path in project.glob(".c*/hooks/" + name)]),
                                 (0, [changed] * 2 if stays else []), out)

    def test_an_install_or_uninstall_made_without_the_click_drops_the_note_of_the_commit_it_installed(self):
        note = pathlib.Path(self.in_home(ddl_setup.grant_store)[0]) / "setup/installed"
        for words in (("install", "--claude"), ("uninstall", "--claude")):
            note.parent.mkdir(parents=True, exist_ok=True)
            note.write_text("0" * 40 + "\n")
            self.run_main(*words, "--dry-run")
            self.assertTrue(note.exists())
            self.run_main(*words)
            self.assertFalse(note.exists(), words)

    def test_project_copy_removes_the_retired_rule_it_once_copied(self):
        project = self.base / "project"
        rules = project / ".codex/rules"
        rules.mkdir(parents=True)
        (rules / "ddl.rules").write_text("# DDL adapter for Codex: command rules (loaded only for a trusted project).\n"
                                         'prefix_rule(pattern = ["git", "push"], decision = "prompt")\n')
        line = f"OK        remove {os.path.realpath(rules / 'ddl.rules')} (DDL no longer installs it)\n"
        out = self.cli("install", "--project", str(project), "--codex", "--dry-run")
        self.assertIn(line, out)
        self.assertTrue((rules / "ddl.rules").is_file())
        out = self.cli("install", "--project", str(project), "--codex")
        self.assertIn(line, out)
        self.assertFalse(rules.exists())
        rules.mkdir()
        (rules / "ddl.rules").write_text("# the project's own rules\n")
        out = self.cli("install", "--project", str(project), "--codex")
        self.assertNotIn("ddl.rules", out)
        self.assertEqual((rules / "ddl.rules").read_text(), "# the project's own rules\n")

    def test_project_copy_backs_up_a_differing_file_once_before_replacing_it(self):
        project = self.base / "project"
        copies = {"claude": ".claude/agents/worker.md", "codex": ".codex/agents/worker.toml"}
        files = {runtime: project / name for runtime, name in copies.items()}
        for path in files.values():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text('the project\'s own\n')

        def snapshot():
            return {path: path.read_bytes() for path in project.rglob("*") if path.is_file()}

        def line(path, note):
            return f"OK        copy {os.path.realpath(path)} ({note})\n"

        # A dry run names the backup it would keep and writes nothing.
        before = snapshot()
        out = self.cli("install", "--project", str(project), "--dry-run")
        for path in files.values():
            self.assertIn(line(path, f"old file backed up as {path.name}.ddl-backup"), out)
        self.assertEqual(snapshot(), before)
        # The run keeps the old content beside the file and puts DDL's in its place.
        out = self.cli("install", "--project", str(project))
        for runtime, path in files.items():
            with self.subTest(runtime=runtime):
                backup = path.with_name(path.name + ".ddl-backup")
                self.assertIn(line(path, f"old file backed up as {backup.name}"), out)
                self.assertEqual(backup.read_text(), 'the project\'s own\n')
                self.assertEqual(path.read_bytes(), (ROOT / "dist" / runtime / copies[runtime]).read_bytes())
        # A later run replaces another difference and leaves the first backup as it is.
        for path in files.values():
            path.write_text('changed again\n')
        out = self.cli("install", "--project", str(project))
        for runtime, path in files.items():
            with self.subTest(runtime=runtime):
                backup = path.with_name(path.name + ".ddl-backup")
                self.assertIn(line(path, f"old file replaced; the earlier backup {backup.name} stays as it is"), out)
                self.assertEqual(backup.read_text(), 'the project\'s own\n')
                self.assertEqual(path.read_bytes(), (ROOT / "dist" / runtime / copies[runtime]).read_bytes())

    def test_project_copy_stops_when_a_backup_name_is_a_directory(self):
        project = self.base / "project"
        path = project / RUNTIMES["claude"]["project_settings"]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('{"the project": "own settings"}\n')
        taken = path.with_name(path.name + ".ddl-backup")
        taken.mkdir()
        out = self.cli("install", "--project", str(project), "--claude", expected=1)
        self.assertIn(f"stopped: {os.path.realpath(taken)} is a directory, not a backup DDL made; "
                      f"{os.path.realpath(path)} is unchanged. Once you say so, an agent moves it away and installs again.", out)
        self.assertEqual(path.read_text(), '{"the project": "own settings"}\n')
        self.assertTrue(taken.is_dir())

    def test_user_settings_stay_when_their_backup_name_is_a_broken_link(self):
        path = self.settings_path("claude")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('{"own": "settings"}\n')
        taken = path.with_name(path.name + ".ddl-backup")
        taken.symlink_to(self.base / "nowhere")
        out = self.cli("install", "--claude", expected=1)
        self.assertIn("is a broken link, not a backup DDL made", out)
        self.assertEqual(path.read_text(), '{"own": "settings"}\n')

    def test_a_taken_backup_name_of_one_host_stops_install_before_either_host_changes(self):
        path = self.settings_path("codex")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('{"own": "hooks"}\n')
        taken = path.with_name(path.name + ".ddl-backup")
        taken.mkdir()
        out = self.cli("install", "--claude", "--codex", expected=1)
        self.assertIn("stopped: ~/.codex/hooks.json.ddl-backup is a directory, not a backup DDL made; "
                      "~/.codex/hooks.json is unchanged. Once you say so, an agent moves it away and installs again.", out)
        self.assertFalse((self.home / ".claude").exists())  # no link, copy or settings of the other host either
        self.assertEqual(sorted(str(found.relative_to(self.home)) for found in self.home.rglob("*")),
                         [".codex", ".codex/hooks.json", ".codex/hooks.json.ddl-backup"])

    # ---- taking DDL out of a project, and what install and uninstall say about it ----

    def used_project(self):
        """A project with files of the person's own, before any copy of DDL's: (its real path, its files' bytes)."""
        project = pathlib.Path(os.path.realpath(self.base)) / "a project"
        for name, text in {"CLAUDE.md": "# Mine\n", ".claude/CLAUDE.md": "# Mine too\n\n→ DDL-PROTOCOL\n",
                           "AGENTS.md": "# Mine as well\n\n→ DDL-PROTOCOL\n", "design.md": "# The notebook\n",
                           "design-history.md": "# The history\n", ".ddl/events/one.jsonl": "{}\n",
                           ".claude/skills/custom/SKILL.md": "my own skill\n", "src/app.py": "print()\n"}.items():
            path = project / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        return project, self.files_of(project)

    def files_of(self, top):
        return {str(path.relative_to(top)): path.read_bytes() for path in top.rglob("*") if path.is_file()}

    def folders_of(self, top):
        return {str(path.relative_to(top)) for path in top.rglob("*") if path.is_dir()}

    def copied(self, *runtimes):
        """Project copies exclude the instruction files and the settings used only at home."""
        trees = {"claude": (ROOT / "dist/claude/.claude", ".claude/"), "codex": (ROOT / "dist/codex", "")}
        excluded = {".claude/CLAUDE.md", "AGENTS.md", ".claude/ice.json", ".codex/ice.toml"}
        return {below + path.relative_to(top).as_posix() for top, below in map(trees.get, runtimes or trees)
                for path in top.rglob("*") if path.is_file()} - excluded

    def test_uninstall_of_a_project_takes_out_every_untouched_copy_and_nothing_else(self):
        project, own = self.used_project()
        folders = self.folders_of(project)
        for options in ([], ["--claude"], ["--codex"]):
            with self.subTest(options=options):
                self.assertEqual(self.run_main("install", "--project", str(project), *options)[0], 0)
                installed = self.files_of(project)
                copies = self.copied(*(option[2:] for option in options))
                self.assertEqual(set(installed), set(own) | copies)
                code, out = self.run_main("uninstall", "--project", str(project), *options, "--dry-run")
                self.assertEqual((code, self.files_of(project)), (0, installed), out)
                code, out = self.run_main("uninstall", "--project", str(project), *options)
                self.assertEqual((code, self.files_of(project), self.folders_of(project)), (0, own, folders), out)
                self.assertEqual({line for line in out.splitlines() if line.startswith("OK ")},
                                 {f"OK        remove {project / name}" + (
                                     " (only DDL entries were in it)" if name in (".claude/settings.json", ".codex/hooks.json")
                                     else "") for name in copies})
        # One host's copies go and the other's stay.
        self.run_main("install", "--project", str(project))
        self.assertEqual(self.run_main("uninstall", "--project", str(project), "--codex")[0], 0)
        self.assertEqual(set(self.files_of(project)), set(own) | self.copied("claude"))
        self.assertEqual(self.run_main("uninstall", "--project", str(project))[0], 0)
        self.assertEqual(self.files_of(project), own)
        self.assertEqual(list(self.home.iterdir()), [], "a project's removal reads and writes nothing at home")

    def test_uninstall_of_a_project_says_what_stays_and_is_harmless_a_second_time(self):
        project, own = self.used_project()
        self.run_main("install", "--project", str(project))
        for turn in ("first", "second"):
            with self.subTest(turn=turn):
                code, out = self.run_main("uninstall", "--project", str(project))
                self.assertEqual((code, self.files_of(project)), (0, own), out)
                self.assertIn("info      yours and left as they are: CLAUDE.md, .claude/CLAUDE.md, AGENTS.md, design.md, "
                              "design-history.md, .ddl/\n", out)
                self.assertIn("info      DDL ends here once the lines that begin with → DDL- and → Read the DDL protocol and what else speaks of DDL are out of "
                              ".claude/CLAUDE.md and AGENTS.md (the whole file where it is only DDL's template): an agent does it when asked\n", out)
                self.assertIn("info      .ddl/ holds DDL's records of this project and may hold work trees with unfinished "
                              "work (.ddl/trees): an agent looks there before it deletes it\n", out)
                nothing = f"info      {project} holds nothing that install --project copied there\n"
                (self.assertIn if turn == "second" else self.assertNotIn)(nothing, out)
        # Of one host only that host's instruction files are named, and an install after an uninstall works.
        out = self.run_main("uninstall", "--project", str(project), "--codex")[1]
        self.assertIn("what else speaks of DDL are out of AGENTS.md (", out)
        self.assertEqual(self.run_main("install", "--project", str(project))[0], 0)
        self.assertEqual(set(self.files_of(project)), set(own) | self.copied())

    def test_uninstall_of_a_project_without_ddl_says_so(self):
        empty = pathlib.Path(os.path.realpath(self.base)) / "empty"
        empty.mkdir()
        code, out = self.run_main("uninstall", "--project", str(empty))
        self.assertEqual((code, out), (0, f"== Claude Code in {empty}\n== Codex in {empty}\n"
                                          f"info      {empty} holds nothing that install --project copied there\n"))
        self.assertEqual(list(empty.iterdir()), [])

    def test_uninstall_of_a_project_keeps_and_names_what_is_not_as_ddl_wrote_it(self):
        project, own = self.used_project()
        self.run_main("install", "--project", str(project))
        kept = {}
        for name in (".claude/agents/worker.md", ".claude/hooks/ddl_gate.py", ".codex/config.toml",
                     ".agents/skills/draft/SKILL.md"):
            kept[name] = (project / name).read_bytes() + b"# a line the person added\n"
            (project / name).write_bytes(kept[name])
        note = ".claude/skills/ddl-protocol/my-note.md"  # in DDL's own folder, and no file of DDL's
        kept[note] = b"mine\n"
        (project / note).write_bytes(kept[note])
        backup = ".codex/agents/worker.toml.ddl-backup"
        kept[backup] = b"the file DDL replaced\n"
        (project / backup).write_bytes(kept[backup])
        linked = project / ".codex/agents/explorer.toml"
        linked.unlink()
        linked.symlink_to(project / "src/app.py")
        folder = project / ".claude/agents/explorer.md"  # a directory in a copy's place
        folder.unlink()
        folder.mkdir()
        for options in (["--dry-run"], [], []):  # the last: a second run finds the same and changes nothing
            code, out = self.run_main("uninstall", "--project", str(project), *options)
            self.assertEqual(code, 0, out)
            for name in (".claude/agents/worker.md", ".claude/hooks/ddl_gate.py", ".codex/config.toml",
                         ".agents/skills/draft/SKILL.md"):
                self.assertIn(f"info      {project / name} differs from the file this DDL writes (changed here, or from "
                              "another DDL version); left in place (an agent deletes it once you say you did not change it)\n", out)
            self.assertIn(f"info      {project / '.claude/skills/ddl-protocol'} also holds my-note.md, which this DDL does "
                          "not write; left in place\n", out)
            self.assertIn(f"info      {project / backup} is what stood there before DDL replaced it (yours, or an older "
                          "DDL's); left in place (once you want something of it back, an agent takes that into worker.toml, where what you changed since and what DDL took out stay as they are)\n", out)
            self.assertIn(f"info      {linked} is a link, not DDL's copy; left in place\n", out)
            self.assertIn(f"info      {folder} is no file that can be read, so nothing says it is DDL's; left in place\n", out)
            self.assertNotIn("holds nothing that install --project copied", out)
        self.assertTrue(linked.is_symlink())
        linked.unlink()
        self.assertEqual(self.files_of(project), {**own, **kept})

    def test_uninstall_of_a_project_takes_only_ddls_entries_out_of_its_settings(self):
        project, own = self.used_project()
        mine = {"matcher": "Read", "hooks": [{"type": "command", "command": "echo mine"}]}
        self.run_main("install", "--project", str(project))
        for rt in RUNTIMES.values():
            path = project / rt["project_settings"]
            settings = json.loads(path.read_text())
            settings["hooks"]["PreToolUse"].insert(0, mine)
            settings["permissions"] = {"allow": ["Bash(ls *)"]}
            settings.setdefault("env", {})["MINE"] = "kept"
            path.write_text(json.dumps(settings))
        code, out = self.run_main("uninstall", "--project", str(project))
        self.assertEqual(code, 0, out)
        for rt in RUNTIMES.values():
            path = project / rt["project_settings"]
            self.assertIn(f"OK        unmerge {path}\n", out)
            self.assertEqual(json.loads(path.read_text()), {"hooks": {"PreToolUse": [mine]}, "env": {"MINE": "kept"},
                                                            "permissions": {"allow": ["Bash(ls *)"]}})
        self.assertEqual(set(self.files_of(project)), set(own) | {".claude/settings.json", ".codex/hooks.json"})

    def test_settings_ddl_was_never_wired_into_stay_as_they_are(self):
        """DDL is installed for Codex alone, and the person's Claude settings hold the very values DDL would write there:
        no uninstall takes them, with the hosts named or not, at home or in a project."""
        for place in ("home", "project"):
            project, _ = self.used_project()
            where = ("--project", str(project)) if place == "project" else ()
            self.run_main("install", "--codex", *where)
            rt = RUNTIMES["claude"]
            path = project / rt["project_settings"] if place == "project" else self.home / rt["home"] / rt["settings"]
            written = json.loads((ROOT / "hosts/claude/settings.json").read_text())
            for text in (json.dumps({"attribution": written["attribution"]}),
                         json.dumps({key: value for key, value in written.items() if key != "hooks"})):
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
                for step in (("uninstall", "--dry-run", *where), ("uninstall", *where)):
                    with self.subTest(place=place, step=step, text=text[:30]):
                        code, out = self.run_main(*step)
                        self.assertEqual((code, path.read_text()), (0, text), out)
                self.run_main("install", "--codex", *where)
            path.unlink()

    def test_a_value_the_person_had_before_ddl_stays_when_ddl_goes(self):
        """The person's settings held a value DDL writes too before DDL came: it stays when DDL goes, after one install or
        two, while the rest of DDL's goes, and so each time DDL comes and goes again, by what the file held right before.
        A backup that holds DDL's hooks says nothing about whose a value was."""
        written = json.loads((ROOT / "hosts/claude/settings.json").read_text())
        name, value = next(iter(written["attribution"].items()))
        mine = {"attribution": {name: value}, "theme": "dark"}
        for place in ("home", "project"):
            for wired in (False, True):
                project, _ = self.used_project()
                where = ("--project", str(project)) if place == "project" else ("--claude",)
                rt = RUNTIMES["claude"]
                path = project / rt["project_settings"] if place == "project" else self.home / rt["home"] / rt["settings"]
                backup = path.with_name(path.name + ".ddl-backup")
                for kept in path.parent.glob(path.name + ".ddl-backup*"):
                    kept.unlink()
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(json.dumps(mine))
                with self.subTest(place=place, wired=wired):
                    for _ in range(2):
                        self.assertEqual(self.run_main("install", *where)[0], 0)
                    self.assertEqual(json.loads(backup.read_text()), mine)
                    if wired:
                        backup.write_text(path.read_text())
                    code, out = self.run_main("uninstall", *where)
                    self.assertEqual((code, json.loads(path.read_text())), (0, {"theme": "dark"} if wired else mine), out)
                    self.assertEqual(f" keeps attribution.{name}: " in out, not wired, out)
                    if wired:
                        continue
                    # DDL comes back after the person changed the file: its newest state before DDL tells, not its first.
                    for count, theirs in ((2, {"theme": "dark"}), (3, mine), (3, mine)):
                        path.write_text(json.dumps(theirs))
                        for step in ("install", "install", "uninstall"):
                            code, out = self.run_main(step, *where)
                            self.assertEqual(code, 0, out)
                        self.assertEqual(json.loads(path.read_text()), theirs)
                        self.assertEqual(len(list(path.parent.glob(path.name + ".ddl-backup*"))), count)
                    path.with_name(backup.name + "-2").unlink()  # a number that is gone changes nothing of their order
                    for theirs in ({"theme": "light"}, mine, None, mine):
                        if theirs is mine:
                            backup.unlink(missing_ok=True)  # nor does the first one
                        path.write_text(json.dumps(theirs)) if theirs else path.unlink()
                        self.assertEqual([self.run_main(step, *where)[0] for step in ("install", "uninstall")], [0, 0])
                        self.assertEqual(json.loads(path.read_text()) if path.exists() else None, theirs)
                    self.assertEqual(json.loads(backup.read_text()), mine)

    def test_a_hook_the_person_wrote_into_ddls_own_group_stays(self):
        """A group that holds DDL's command and the person's own loses DDL's alone, with its matcher and the rest of it kept:
        when DDL is installed again at home, and when it is taken out of the home or a project. (Installing into a project
        again writes its settings file anew, with the first version kept beside it.)"""
        mine = {"type": "command", "command": "echo mine", "timeout": 3}
        for place in ("home", "project"):
            project, _ = self.used_project()
            where = ("--project", str(project)) if place == "project" else ("--claude", "--codex")
            self.run_main("install", *where)
            paths = [project / rt["project_settings"] if place == "project" else self.home / rt["home"] / rt["settings"]
                     for rt in RUNTIMES.values()]
            for path in paths:
                settings = json.loads(path.read_text())
                group = settings["hooks"]["PreToolUse"][0]
                group["hooks"].append(mine)
                group["note"] = "mine"
                path.write_text(json.dumps(settings))
            for step, count in ((("install", 1), ("install", 1)) if place == "home" else ()) + (("uninstall", 0),):
                code, out = self.run_main(step, *where)
                self.assertEqual(code, 0, out)
                for path in paths:
                    with self.subTest(place=place, step=step, path=path.name):
                        groups = json.loads(path.read_text())["hooks"]["PreToolUse"]
                        self.assertEqual([g["hooks"] for g in groups if g.get("note") == "mine"], [[mine]])
                        self.assertEqual(sum("ddl_gate.py" in json.dumps(g) for g in groups), count)

    # The four ways DDL's hooks leave a settings file.
    WAYS = (("home", "install"), ("project", "install"), ("home", "uninstall"), ("project", "uninstall"))

    def installed_anew(self, place):
        """DDL installed at home or into a project where nothing of it was: (the options that name the place, the
        directory its files are in, {runtime: its settings file})."""
        project = pathlib.Path(os.path.realpath(self.base)) / "a project"
        for old in (project, self.home / ".claude", self.home / ".codex"):
            shutil.rmtree(old, ignore_errors=True)
        self.used_project()
        where = ("--project", str(project)) if place == "project" else ("--claude", "--codex")
        code, out = self.run_main("install", *where)
        self.assertEqual(code, 0, out)
        return where, project if place == "project" else self.home, {
            runtime: project / rt["project_settings"] if place == "project" else self.settings_path(runtime)
            for runtime, rt in RUNTIMES.items()}

    def add_hook(self, path, hook, event="PreToolUse"):
        """Write one more hook, in a group of its own, into a settings file."""
        settings = json.loads(path.read_text())
        settings["hooks"].setdefault(event, []).insert(0, {"matcher": "Bash", "hooks": [hook]})
        path.write_text(json.dumps(settings))

    def kept_line(self, path, backup, events="PreToolUse"):
        """The line that says a settings file was kept before a hook went that DDL does not write."""
        shown = [f"~/{at.relative_to(self.home)}" if self.home in at.parents else str(at) for at in (path, backup)]
        return (f"info      {shown[0]} is kept as it was in {shown[1]}; removed from it: hooks that name ddl_gate.py and that "
                f"this DDL does not write (yours, or an older DDL's), under {events}\n")

    # Hooks that name the gate and that this DDL does not write: nothing in them says whose they are.
    STRANGERS = {"the person's": {"type": "command", "command": "python3 tools/my_check.py tools/ddl_gate.py --token s3cret"},
                 "an older DDL's": {"type": "command", "command": "python3 /old/s3cret/ddl_gate.py pre-tool-use"}}

    def test_a_hook_that_names_the_gate_and_is_not_ddls_goes_with_a_backup_and_one_line(self):
        """It may be an older DDL's, whose gate is gone, so it goes; the file as it was stays beside it, and the line says
        where without the command's text, which may hold a secret. A dry run says the same and writes nothing."""
        for (place, step), (whose, hook) in itertools.product(self.WAYS, self.STRANGERS.items()):
            where, top, paths = self.installed_anew(place)
            for path in paths.values():
                self.add_hook(path, hook)
                if whose == "the person's":  # beside something that stays in the file, and twice under another event
                    self.add_hook(path, {"type": "command", "command": "echo mine"})
                    self.add_hook(path, hook, "Stop")
                    self.add_hook(path, dict(hook, timeout=3), "Stop")
                path.chmod(0o600)
            before = self.files_of(top)
            dry_code, dry = self.run_main(step, *where, "--dry-run")
            self.assertEqual((dry_code, self.files_of(top)), (0, before), dry)
            code, out = self.run_main(step, *where)
            self.assertEqual(code, 0, out)
            for runtime, path in paths.items():
                with self.subTest(place=place, step=step, whose=whose, runtime=runtime):
                    # An install keeps the first backup in any case; taking out leaves that name to the next install.
                    backup = path.with_name(path.name + (".ddl-backup" if step == "install" else ".ddl-backup-2"))
                    line = self.kept_line(path, backup, "PreToolUse, Stop (2)" if whose == "the person's" else "PreToolUse")
                    self.assertEqual((dry.count(line), out.count(line)), (1, 1), out)
                    self.assertEqual(backup.read_bytes(), before[str(path.relative_to(top))])
                    self.assertEqual(stat.S_IMODE(backup.stat().st_mode), 0o600)
                    self.assertEqual([found.name for found in path.parent.glob("*.ddl-backup*")], [backup.name])
                    now = path.read_text() if path.exists() else ""
                    self.assertNotIn("s3cret", now)
                    self.assertEqual("echo mine" in now, whose == "the person's")
            self.assertEqual(out.count(" is kept as it was in "), 2, out)
            self.assertNotIn("s3cret", dry + out)

    def test_ddls_own_hooks_go_without_a_backup_or_a_word_more(self):
        """Also where they name another interpreter, as an earlier install under another Python wrote them."""
        for place, step in self.WAYS:
            where, top, paths = self.installed_anew(place)
            for path in paths.values():
                settings = json.loads(path.read_text())
                for groups in settings["hooks"].values():
                    for hook in (hook for group in groups for hook in group["hooks"]):
                        hook["command"] = "/another/python3 " + ddl_setup.command_interpreter(hook["command"])[1]
                path.write_text(json.dumps(settings))
                self.add_hook(path, {"type": "command", "command": "echo mine"})
            before = self.files_of(top)
            code, out = self.run_main(step, *where)
            self.assertEqual(code, 0, out)
            self.assertNotIn(".ddl-backup", out)
            for runtime, path in paths.items():
                with self.subTest(place=place, step=step, runtime=runtime):
                    self.assertNotIn("/another/python3", path.read_text())
                    # The first change by an install is kept, as it always was, and without a line; taking out keeps none.
                    kept = {found.name: found.read_bytes() for found in path.parent.glob("*.ddl-backup*")}
                    first = {path.name + ".ddl-backup": before[str(path.relative_to(top))]}
                    self.assertEqual(kept, first if step == "install" else {})

    def test_a_backup_made_earlier_is_never_written_over_by_the_next_one(self):
        for place, step in self.WAYS:
            where, top, paths = self.installed_anew(place)
            for path in paths.values():
                self.add_hook(path, self.STRANGERS["the person's"])
                path.with_name(path.name + ".ddl-backup").write_text("the first\n")
                path.with_name(path.name + ".ddl-backup-2").write_text("the second\n")
            before = self.files_of(top)
            code, out = self.run_main(step, *where)
            self.assertEqual(code, 0, out)
            for runtime, path in paths.items():
                with self.subTest(place=place, step=step, runtime=runtime):
                    kept = {found.name[len(path.name):]: found.read_bytes() for found in path.parent.glob("*.ddl-backup*")}
                    self.assertEqual(kept, {".ddl-backup": b"the first\n", ".ddl-backup-2": b"the second\n",
                                            ".ddl-backup-3": before[str(path.relative_to(top))]})
                    self.assertIn(self.kept_line(path, path.with_name(path.name + ".ddl-backup-3")), out)
                    if (place, step) == ("project", "uninstall"):  # what stays in a project is named, each file once
                        for name, count in ((".ddl-backup", 1), (".ddl-backup-2", 1), (".ddl-backup-3", 0)):
                            self.assertEqual(out.count(f"info      {path}{name} is what stood there before"), count, out)

    def test_settings_stay_as_they_are_where_the_backup_cannot_be_written(self):
        """With the reason, exit 1 and nothing half written; the other host goes on. Where DDL is being taken out, the gate
        stays too: settings that name a gate which is gone would stop every tool call."""
        stat = shutil.copystat  # the last step of a backup: what was written before it is there

        def full(source, target, **options):
            if ".ddl-backup" not in str(target) or pathlib.Path(source).name != "settings.json":
                return stat(source, target, **options)
            if os.path.exists(target) and not target.name.endswith(".ddl-backup"):  # only the person reads it till now
                self.assertEqual(os.stat(target).st_mode & 0o777, 0o600)
            raise OSError(errno.ENOSPC, "No space left on device", str(target))

        for place, step in self.WAYS:
            where, top, paths = self.installed_anew(place)
            for path in paths.values():
                self.add_hook(path, self.STRANGERS["the person's"])
            before = self.files_of(paths["claude"].parent)
            with mock.patch.object(ddl_setup.shutil, "copystat", full):
                code, out = self.run_main(step, *where)
            with self.subTest(place=place, step=step):
                self.assertEqual((code, self.files_of(paths["claude"].parent)), (1, before), out)
                self.assertRegex(out, r"not OK    \S.*settings\.json is unchanged: its backup settings\.json\.ddl-backup(-2)? could "
                                      r"not be written \(No space left on device\); (fragment not merged|nothing of Claude Code "
                                      r"is removed( in this project)?)\n")
                self.assertEqual(out.count(" is kept as it was in "), 1, out)
                self.assertNotIn("my_check.py", paths["codex"].read_text() if paths["codex"].exists() else "")

    def test_a_backup_is_never_written_over(self):
        """Where the backups there were not all seen, or cannot be listed: the settings and each backup stay."""
        for place, step in self.WAYS:
            where, _, paths = self.installed_anew(place)
            path = paths["claude"]
            self.add_hook(path, self.STRANGERS["the person's"])
            backups = [path.with_name(path.name + end) for end in (".ddl-backup", ".ddl-backup-2")]
            for backup in backups:
                backup.write_text("{}")
            before = path.read_bytes()
            for name, fault in (("unseen", mock.patch.object(ddl_setup, "later_backups", return_value=[])),
                                ("unlisted", mock.patch.object(ddl_setup, "later_backups", side_effect=PermissionError(
                                    errno.EACCES, "Permission denied", str(path.parent))))):
                with fault:
                    code, out = self.run_main(step, *where)
                with self.subTest(place=place, step=step, fault=name):
                    self.assertEqual((code, path.read_bytes(), [backup.read_text() for backup in backups]),
                                     (1, before, ["{}", "{}"]), out)
                    self.assertNotIn("Traceback", out)

    def test_a_hook_that_names_the_gate_under_an_event_ddl_does_not_use_is_named_only_when_it_goes(self):
        _, _, paths = self.installed_anew("home")
        self.add_hook(paths["claude"], self.STRANGERS["the person's"], "OtherEvent")
        code, out = self.run_main("install", "--claude")
        self.assertEqual((code, " is kept as it was in " in out), (0, False), out)
        self.assertIn("my_check.py", paths["claude"].read_text())
        code, out = self.run_main("uninstall", "--claude")
        self.assertEqual(code, 0, out)
        self.assertIn(self.kept_line(paths["claude"], paths["claude"].with_name("settings.json.ddl-backup-2"), "OtherEvent"), out)

    def test_installing_into_a_project_again_keeps_what_the_person_added_to_its_settings(self):
        """Their hooks, a hook in DDL's own group, their permissions and values stay, however often DDL is installed again,
        and DDL's own entries are there once. A file that cannot be read stops the copy before anything is written."""
        project, _ = self.used_project()
        self.run_main("install", "--project", str(project))
        mine = {"type": "command", "command": "echo mine"}
        paths = [project / rt["project_settings"] for rt in RUNTIMES.values()]
        fresh = [json.loads(path.read_text()) for path in paths]
        for path in paths:
            settings = json.loads(path.read_text())
            settings["hooks"]["PreToolUse"].insert(0, {"matcher": "Read", "hooks": [mine]})
            settings["hooks"]["Stop"][0]["hooks"].append(mine)
            settings["permissions"] = {"allow": ["Bash(ls *)"]}
            settings.setdefault("env", {})["MINE"] = "kept"
            path.write_text(json.dumps(settings))
        for time in ("first", "second"):
            code, out = self.run_main("install", "--project", str(project))
            self.assertEqual(code, 0, out)
            for path, before in zip(paths, fresh):
                with self.subTest(time=time, path=path.name):
                    now = json.loads(path.read_text())
                    self.assertEqual((now["permissions"], now["env"]["MINE"]), ({"allow": ["Bash(ls *)"]}, "kept"))
                    self.assertEqual(json.dumps(now["hooks"]).count("echo mine"), 2)
                    for event, groups in before["hooks"].items():
                        self.assertEqual([g for g in now["hooks"][event] if "ddl_gate.py" in json.dumps(g)], groups)
        for path in paths:
            path.write_text(path.read_text() + "}")
        held = self.files_of(project)
        code, out = self.run_main("install", "--project", str(project))
        self.assertEqual((code, self.files_of(project)), (1, held), out)
        self.assertRegex(out, f"not OK    {re.escape(str(paths[0]))} is not valid JSON .*; nothing is copied into this project\n")
        paths[1].unlink()
        paths[0].write_text('{"hooks": "none", "env": {"MINE": "kept"}}')
        held = self.files_of(project)
        code, out = self.run_main("install", "--project", str(project))
        self.assertEqual((code, self.files_of(project)), (1, held), out)
        self.assertIn(f"not OK    {paths[0]} is not shaped as DDL needs it (hooks is a string, not an object); nothing is copied "
                      "into this project\n", out)

    def test_uninstall_of_a_project_leaves_a_host_whole_whose_wiring_it_cannot_take_out(self):
        """Hooks that name a gate which is gone would stop every tool call there: such a host keeps its files too."""
        project, own = self.used_project()
        self.run_main("install", "--project", str(project))
        settings = project / ".claude/settings.json"
        settings.write_text(settings.read_text() + "}")
        installed = self.files_of(project)
        code, out = self.run_main("uninstall", "--project", str(project))
        self.assertEqual(code, 1, out)
        self.assertRegex(out, f"not OK    {re.escape(str(settings))} is not valid JSON .*; nothing of Claude Code is removed "
                              "in this project\n")
        self.assertEqual(self.files_of(project), {name: data for name, data in installed.items()
                                                  if name in own or name in self.copied("claude")})
        # Settings reached through a link may be another project's too.
        shared = self.base / "shared"
        shutil.copytree(ROOT / "dist/claude/.claude", shared)
        there = self.files_of(shared)
        other = pathlib.Path(os.path.realpath(self.base)) / "other"
        other.mkdir()
        (other / ".claude").symlink_to(shared)
        code, out = self.run_main("uninstall", "--project", str(other), "--claude")
        self.assertEqual((code, self.files_of(shared)), (1, there), out)
        self.assertIn(f"not OK    {other / '.claude/settings.json'} is reached through the link {other / '.claude'}, which "
                      "others may use too; nothing of Claude Code is removed in this project\n", out)

    def test_uninstall_of_a_project_never_removes_behind_a_link(self):
        project, _ = self.used_project()
        self.run_main("install", "--project", str(project), "--codex")
        shared = self.base / "shared skills"
        (project / ".agents/skills").rename(shared)
        (project / ".agents/skills").symlink_to(shared)
        there = self.files_of(shared)
        code, out = self.run_main("uninstall", "--project", str(project), "--codex")
        self.assertEqual((code, self.files_of(shared)), (0, there), out)
        self.assertEqual(out.count(f"info      {project / '.agents/skills'} is a link; what is behind it is left in place\n"), 1)
        self.assertFalse((project / ".codex").exists())
        self.assertTrue((project / ".agents/skills").is_symlink())

    def test_uninstall_of_a_project_refuses_the_home_directory_an_empty_name_and_no_directory(self):
        self.install()
        installed = sorted(str(path) for path in self.home.rglob("*"))
        run = [sys.executable, "-I", str(SETUP)]
        for words, code, said in (
                (["uninstall", "--project", str(self.home)], 1,
                 "is your home directory, not a project; to take DDL out there, run uninstall without --project"),
                (["uninstall", "--project", str(self.base / "nowhere")], 1, "nowhere: not a directory"),
                (["uninstall", "--project", ""], 2, "--project needs a directory"),
                (["doctor", "--project", str(self.base)], 2, "--project applies to install and uninstall only")):
            with self.subTest(words=words):
                proc = subprocess.run([*run, *words], env=self.env, cwd=self.base, capture_output=True, text=True, timeout=60)
                self.assertEqual((proc.returncode, said in proc.stderr), (code, True), proc.stdout + proc.stderr)
                self.assertEqual(sorted(str(path) for path in self.home.rglob("*")), installed)

    def test_uninstall_of_a_project_names_what_only_another_version_wrote(self):
        project, _ = self.used_project()
        self.run_main("install", "--project", str(project), "--codex")
        older = {".codex/hooks/RELEASE": "v1\n", ".codex/rules/ddl.rules": "# DDL adapter for Codex: command rules\n"}
        for name, text in older.items():
            (project / name).parent.mkdir(exist_ok=True)
            (project / name).write_text(text)
        settings = project / ".codex/hooks.json"
        settings.write_text(json.dumps(dict(json.loads(settings.read_text()), description="DDL adapter, an older one")))
        build = ddl_setup.build_module()
        with mock.patch.object(build, "newest_release", return_value=None), \
                mock.patch.object(build, "write", side_effect=AssertionError("uninstall builds no dist/")):
            code, out = self.run_main("uninstall", "--project", str(project), "--codex")
        self.assertEqual((code, {name: (project / name).read_text() for name in older}), (0, older), out)
        for name in older:
            self.assertIn(f"info      {project / name} is no file this DDL writes (yours, or from another DDL version); left "
                          "in place (an agent deletes it once you say it is not yours)\n", out)
        self.assertIn(f"OK        unmerge {settings} (only a description is left in it: an agent deletes the file once you say that is not yours)\n",
                      out)
        self.assertEqual(json.loads(settings.read_text()), {"description": "DDL adapter, an older one"})

    def uninstall_line(self, out):
        """The words of the one command install prints for taking DDL out."""
        lines = [line for line in out.splitlines() if line.startswith("info      to take DDL out: ")]
        self.assertEqual(len(lines), 1, out)
        return shlex.split(lines[0].partition(": ")[2])

    def test_install_says_how_to_take_ddl_out_and_the_command_works(self):
        project, own = self.used_project()
        script = str(ROOT / "bin/uninstall.sh")
        for options, words in ((["--claude", "--codex"], ["--claude", "--codex"]), (["--codex"], ["--codex"]),
                               (["--project", str(project)], ["--project", str(project), "--claude", "--codex"]),
                               (["--project", str(project), "--claude"], ["--project", str(project), "--claude"])):
            with self.subTest(options=options):
                code, out = self.run_main("install", *options)
                self.assertEqual(code, 0, out)
                command = self.uninstall_line(out)
                self.assertEqual(command, ["bash", script, *words])
                proc = subprocess.run(command, env=self.env, cwd=self.base, capture_output=True, text=True, timeout=60)
                self.assertEqual((proc.returncode, proc.stderr), (0, ""), proc.stdout)
                self.assertEqual(self.files_of(project), own)
                self.assertEqual([path for path in self.home.rglob("*") if path.is_symlink() or path.is_file()], [])

    WHAT_DDL_IS = "Design-Doc Loop (DDL) is a way for people and AI to shape a better experience together."

    def test_install_ends_with_what_ddl_is_and_what_to_type_next(self):
        project, _ = self.used_project()
        claude, codex = "Next: open {} in Claude Code and type /ddl", "Next: open {} in Codex and type $ddl"
        (self.home / ".codex").mkdir()  # the one host there is, where none is named
        for options, place, hosts in (([], "your project", [codex]), (["--claude"], "your project", [claude]),
                                      (["--claude", "--codex"], "your project", [claude, codex]),
                                      (["--project", str(project)], project, [claude, codex]),
                                      (["--project", str(project), "--codex"], project, [codex])):
            with self.subTest(options=options):
                code, out = self.run_main("install", *options)
                self.assertEqual(code, 0, out)
                last = ["", self.WHAT_DDL_IS, *(line.format(place) for line in hosts)]
                lines = out.splitlines()
                self.assertEqual(lines[-len(last):], last)
                self.assertTrue(lines[-len(last) - 1].startswith("info      to take DDL out: "), out)
        for runtime in RUNTIMES:  # the sentence each host's instruction file opens with, word for word
            self.assertIn(f"\n{self.WHAT_DDL_IS} ", (ROOT / "hosts" / runtime / "guidance.md").read_text(encoding="utf-8"))

    def test_a_dry_run_and_an_install_that_missed_something_say_no_next_step(self):
        project, _ = self.used_project()

        def ends(options, expected):
            code, out = self.run_main("install", *options)
            self.assertEqual(code, expected, out)
            self.assertNotIn(self.WHAT_DDL_IS, out)
            self.assertNotIn("Next: ", out)
            return out.splitlines()[-1]

        for options in (["--claude", "--codex"], ["--project", str(project)]):
            with self.subTest(options=options):
                self.assertTrue(ends([*options, "--dry-run"], 0).startswith("info      to take DDL out: "))
        # A skill whose place holds something else of the person's: a not OK line, so no next step, though it exits 0.
        own = self.home / ".claude/skills/ddl"
        own.mkdir(parents=True)
        self.assertTrue(ends(["--claude"], 0).startswith("info      to take DDL out: "))
        self.assertIn("not OK    ~/.claude/skills/ddl exists and is not a symlink",
                      self.run_main("install", "--claude")[1])
        own.rmdir()
        self.assertIn(self.WHAT_DDL_IS, self.run_main("install", "--claude")[1])
        # Stopped before anything is changed: the last line is the problem and what to do.
        taken = project / ".codex/hooks.json.ddl-backup"
        taken.mkdir(parents=True)
        (project / ".codex/hooks.json").write_text('{"own": "hooks"}\n')
        self.assertRegex(ends(["--project", str(project)], 1), r"^not OK    stopped: .* Once you say so, an agent moves it away and installs again\.$")
        self.write_settings("codex", {"own": "hooks"})
        (self.home / ".codex/hooks.json.ddl-backup").mkdir()
        self.assertRegex(ends(["--claude", "--codex"], 1), r"^not OK    stopped: .* Once you say so, an agent moves it away and installs again\.$")
        # One host whose settings cannot be read: the install exits 1, so neither host is told to go on.
        self.settings_path("claude").parent.mkdir(exist_ok=True)
        self.settings_path("claude").write_text("{")
        ends(["--claude"], 1)

    def test_install_names_the_settings_that_reach_every_project(self):
        head = "info      settings in ~/.claude/settings.json that reach every project, also one without DDL: "
        attribution = ["attribution.commit (commits carry no attribution line)",
                       "attribution.pr (pull requests carry none)", "attribution.sessionUrl (no link to the session)"]
        depth = "env.CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH (a worker starts no workers of its own)"
        status = "statusLine (also keeps the plan's weekly usage and still shows what it showed)"
        _, out = self.run_main("install", "--claude")
        self.assertIn(head + ", ".join([depth, *attribution, status]) + "\n", out)
        # A value of the person's own is kept, so it is not named as DDL's.
        self.run_main("uninstall", "--claude")
        self.write_settings("claude", {"env": {"CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH": "3"}, "attribution": {"pr": "by me"}})
        _, out = self.run_main("install", "--claude")
        self.assertIn(head + ", ".join([attribution[0], attribution[2], status]) + "\n", out)
        # This list covers the Claude Code fragment at home. A project's copy reaches that project alone.
        project, _ = self.used_project()
        for options in (["--codex"], ["--project", str(project)]):
            self.assertNotIn("reach every project", self.run_main("install", *options)[1])
        # Every setting the adapter brings has its words.
        fragment = json.loads((ROOT / "hosts/claude/settings.json").read_text())
        self.assertEqual(set(ddl_setup.EVERY_PROJECT), {f"{part}.{name}" for part in ("env", "attribution")
                                                        for name in fragment[part]} | {"statusLine"})

    def test_uninstall_at_home_says_what_stays_in_the_projects(self):
        self.install()
        for turn in ("first", "second"):
            with self.subTest(turn=turn):
                out = self.cli("uninstall", "--claude", "--codex")
                self.assertEqual(out.splitlines()[-2:], [
                    "info      not removed, in each project that used DDL: the lines that begin with → DDL- and → Read the DDL protocol in its instruction file "
                    "(CLAUDE.md, .claude/CLAUDE.md or AGENTS.md), .ddl/, and what install --project copied there",
                    f"info      an agent goes on by itself: bash {shlex.quote(str(ROOT / 'bin/uninstall.sh'))} --claude --codex "
                    "--project DIR in each such project removes the copies and names what else goes (uninstall does not search for "
                    "projects)"])
        out = self.cli("uninstall", "--claude")  # the other host's copies stay where it alone goes
        self.assertIn(" --claude --project DIR in each such project", out)

    def claude_probe_standin(self, body):
        """A stand-in for the installed Claude gate (body: its Python code after the payload is read): (base, settings)."""
        base = self.base / "standin"
        gate = base / "hooks/ddl_gate.py"
        gate.parent.mkdir(parents=True, exist_ok=True)
        gate.write_text("import json, os, sys\npayload = json.load(sys.stdin)\n" + body)
        for name in GATE_FILES[1:]:
            (base / "hooks" / name).write_text("# stand-in\n")
        settings = {"hooks": {"PreToolUse": [{"matcher": "*", "hooks": [{
            "type": "command", "command": 'python3 "$HOME/.claude/hooks/ddl_gate.py" pre-tool-use --runtime claude'}]}]}}
        return base, settings

    def test_doctor_probes_an_edit_inside_a_grant_on_claude(self):
        def decision(value, reason):
            output = {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": value,
                                             "permissionDecisionReason": reason}}
            return f"print({json.dumps(json.dumps(output))})\n"
        deny = decision("deny", "DDL Git review: none")
        allow = decision("allow", f"DDL: inside grant {ddl_setup.PROBE_GRANT} (edit)")
        log = self.base / "probe-payloads.jsonl"
        self.env["DDL_TEST_PROBE_LOG"] = str(log)
        record = ("store = os.environ['DDL_GATE_GRANT_DIR']\n"
                  "found = [os.path.join(d, f) for d, _, fs in os.walk(store) for f in fs] if os.path.isdir(store) else []\n"
                  "with open(os.environ['DDL_TEST_PROBE_LOG'], 'a') as log:\n"
                  "    log.write(json.dumps([payload, [open(p).read() for p in found]]) + '\\n')\n")
        for body, expected in ((record + f"if payload['tool_name'] == 'Edit':\n    {allow}else:\n    {deny}", (5, 0)),
                               (record + deny, (4, 1)),
                               (record + "print(json.dumps({'hookSpecificOutput': {'permissionDecision': 'allow'}}))\n",
                                (0, 5)),
                               (record, (0, 5))):
            with self.subTest(body=body[-60:]):
                if log.exists():
                    log.unlink()
                base, settings = self.claude_probe_standin(body)
                report = ddl_setup.Report()
                _, out = self.in_home(ddl_setup.doctor_git_hooks, "claude", base, settings, report)
                self.assertEqual((report.ok, report.bad), expected, out)
                seen = [json.loads(line) for line in log.read_text().splitlines()]
                self.assertEqual([payload["tool_name"] for payload, _ in seen], ["Bash"] * 4 + ["Edit"])
                self.assertEqual([grants for _, grants in seen[:4]], [[]] * 4, "the deny probes run without a mandate")
        payload, grants = seen[-1]
        self.assertEqual(payload["tool_input"]["file_path"], os.path.join(payload["cwd"], "src/doctor.txt"))
        self.assertEqual(len(grants), 1)
        self.assertIn("allow (inside the mandate)", self.in_home(
            ddl_setup.doctor_git_hooks, "claude", *self.claude_probe_standin(
                f"if payload['tool_name'] == 'Edit':\n    {allow}else:\n    {deny}"), ddl_setup.Report())[1])

    TOO_BUSY = "not checked: the machine was too busy, {} ran out of time; a run on a quieter machine tells"

    def test_doctor_sends_a_probe_again_only_while_its_time_ran_out(self):
        """A stand-in gate that says of its first calls only that its time was up: doctor sends that probe again and
        judges the first real answer, and a machine too slow for any answer is not called a wrong wiring."""
        gate = gate_module()
        self.assertEqual((ddl_setup.LATE_REFUSED, ddl_setup.LATE_UNDONE), (gate.LATE_REFUSED, gate.LATE_UNDONE))
        log = self.base / "probe-calls"
        self.env["DDL_TEST_PROBE_LOG"] = str(log)
        late, stays = ("deny", gate.LATE_REFUSED), ("deny", gate.LATE_REFUSED + gate.LATE_STAYS)
        right, wrong = ("right", ""), ("allow", "DDL: something else")
        for answers, calls, expected, said in (
                ((late, right), 2, (5, 0), "deny (independent Git review)"),
                ((late, stays, right), 3, (5, 0), "deny (independent Git review)"),
                ((wrong, right), 1, (0, 5), "DDL: something else"),
                ((late, wrong, right), 2, (0, 5), "DDL: something else"),
                ((late,), 3, (0, 5), self.TOO_BUSY.format("3 tries"))):
            with self.subTest(answers=answers):
                log.write_text("")
                base, settings = self.claude_probe_standin(
                    "with open(os.environ['DDL_TEST_PROBE_LOG'], 'a+') as log:\n"
                    "    log.write(payload['session_id'] + '\\n')\n    log.flush()\n    log.seek(0)\n"
                    "    calls = log.read().split().count(payload['session_id'])\n"
                    f"answers = {answers!r}\n"
                    "value, reason = answers[min(calls, len(answers)) - 1]\n"
                    "if value == 'right' and payload['tool_name'] == 'Edit':\n"
                    f"    value, reason = 'allow', 'DDL: inside grant {ddl_setup.PROBE_GRANT} (edit)'\n"
                    "elif value == 'right':\n    value, reason = 'deny', 'DDL Git review: none'\n"
                    "print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': value,\n"
                    "                                         'permissionDecisionReason': reason}}))\n")
                report = ddl_setup.Report()
                _, out = self.in_home(ddl_setup.doctor_git_hooks, "claude", base, settings, report)
                self.assertEqual((report.ok, report.bad), expected, out)
                self.assertEqual(sum(said in line for line in out.splitlines()), 4 if expected[0] else 5, out)
                self.assertEqual(len(log.read_text().split()), 5 * calls)

    def test_a_probe_that_hangs_is_tried_again_within_one_bound_for_the_whole_of_doctor(self):
        base, _ = self.claude_probe_standin("")
        hangs = {"hooks": {"PreToolUse": [{"matcher": "*", "hooks": [{"type": "command",
                                                                      "command": "exec sleep 30 # ddl_gate.py"}]}]}}
        report = ddl_setup.Report()
        with mock.patch.object(ddl_setup, "PROBE_SECONDS", 0.2):
            _, out = self.in_home(ddl_setup.doctor_git_hooks, "claude", base, hangs, report)
        self.assertEqual((report.ok, report.bad), (0, 5), out)
        self.assertEqual(sum(self.TOO_BUSY.format("3 tries") in line for line in out.splitlines()), 5, out)
        # A hook the settings give longer has that long here too: Claude Code's own before a call has 30 seconds.
        hangs["hooks"]["PreToolUse"][0]["hooks"][0]["timeout"] = 1
        with mock.patch.object(ddl_setup, "PROBE_SECONDS", 0.2), self.assertRaises(subprocess.TimeoutExpired) as ended:
            ddl_setup.configured_hook_outputs(hangs, "PreToolUse", {"tool_name": "Edit"}, dict(os.environ), str(base))
        self.assertEqual(ended.exception.timeout, 1)
        # On a clock of the test's own, where every try takes as long as it may: the first tries take what they took
        # before, all the others together a minute at most, and a probe left without its other tries says so.
        now, sent = [0.0], []

        def hang(*args):
            sent.append(args)
            now[0] += ddl_setup.PROBE_SECONDS
            raise subprocess.TimeoutExpired("hook", ddl_setup.PROBE_SECONDS)
        report = ddl_setup.Report()
        with mock.patch.object(ddl_setup, "configured_hook_outputs", hang), \
                mock.patch.object(ddl_setup.time, "monotonic", lambda: now[0]):
            out = "".join(self.in_home(ddl_setup.doctor_git_hooks, key, base, hangs, report)[1] for key in RUNTIMES)
        self.assertEqual((report.ok, report.bad), (0, 11), out)
        self.assertEqual((ddl_setup.PROBE_SECONDS, now[0] - 11 * ddl_setup.PROBE_SECONDS), (10, 60))
        self.assertIn(self.TOO_BUSY.format("1 try"), out.splitlines()[-1])

    def test_doctor_never_ends_well_when_its_probes_got_no_answer(self):
        self.install()
        late = {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                       "permissionDecisionReason": ddl_setup.LATE_REFUSED}}
        with mock.patch.object(ddl_setup, "configured_hook_outputs", lambda *args: [late]):
            code, lines = self.doctor("--claude")
        bad = [line for line in lines if line.startswith("not OK")]
        self.assertEqual((code, len(bad)), (1, 5), lines)
        for line in bad:
            self.assertTrue(line.endswith(self.TOO_BUSY.format("3 tries")), line)
        self.assertRegex(lines[-1], r"^\d+ OK, 5 not OK$")
        self.assertFalse([line for line in lines if "To tell DDL about this" in line], "a busy machine is nothing to report")
        self.assertEqual(lines[-2], "Ask an agent to set right what is not OK, also where a line names something to run.")

    def test_a_dispatched_hook_whose_time_ran_out_is_sent_again(self):
        """dispatch, which the tests of the wiring use, meets a stand-in hook as doctor's probes do."""
        calls, hook = self.base / "dispatched", self.base / "ddl_gate.py"
        config = {"hooks": {event: [{"hooks": [{"command": "python3 " + shlex.quote(str(hook))}]}]
                            for event in ("PreToolUse", "Stop")}}
        refused = {"hookSpecificOutput": {"permissionDecision": "deny", "permissionDecisionReason": ddl_setup.LATE_REFUSED}}
        notice, real = {"systemMessage": ddl_setup.LATE_UNDONE}, {"systemMessage": "something else"}
        for event, answers, expected in (("PreToolUse", (refused, real), [real]), ("Stop", (notice, notice, None), []),
                                         ("Stop", (real, None), [real]), ("PreToolUse", (refused,), None)):
            with self.subTest(event=event, answers=answers):
                calls.write_text("")
                hook.write_text("import json, sys\njson.load(sys.stdin)\n"
                                f"with open({str(calls)!r}, 'a+') as log:\n    log.write('x')\n    log.flush()\n    log.seek(0)\n"
                                f"    calls = len(log.read())\nanswers = {answers!r}\n"
                                "answer = answers[min(calls, len(answers)) - 1]\nif answer:\n    print(json.dumps(answer))\n")
                if expected is None:
                    with self.assertRaisesRegex(self.failureException, "the machine was too busy"):
                        self.dispatch(config, event, {}, self.base)
                else:
                    self.assertEqual(self.dispatch(config, event, {}, self.base), expected)

    def test_probe_grant_is_a_record_the_gate_reads_as_active(self):
        gate = gate_module()
        self.assertEqual(ddl_setup.PROJECT_KEY_LENGTH, gate.PROJECT_KEY_LENGTH)
        project = self.base / "probe home/project"
        project.mkdir(parents=True)
        (project / "CLAUDE.md").write_text("→ DDL-PROTOCOL\n")
        store = self.base / "probe grants"
        ddl_setup.probe_grant(store, project, "claude")
        env = dict(self.env, HOME=str(project.parent), DDL_GATE_GRANT_DIR=str(store))
        with mock.patch.dict(os.environ, env, clear=True):
            key = gate.project_key(gate.ledger_root(gate.project_decision(str(project))))
            records = gate.grant_records(key)
        self.assertEqual([record["id"] for record in records], [ddl_setup.PROBE_GRANT])
        self.assertEqual((records[0]["projectKey"], records[0]["root"]), (key, os.path.realpath(project)))
        self.assertEqual(sorted(records[0]["grant"]), sorted(gate.GRANT_KEYS))
        self.assertTrue(gate.grant_summary(records[0], "en").endswith("valid)"), gate.grant_summary(records[0], "en"))
        for path in (store, store / key, store / key / "grants", store / key / "grants" / (ddl_setup.PROBE_GRANT + ".json")):
            self.assertEqual(stat.S_IMODE(path.stat().st_mode) & 0o077, 0, path)

    def test_doctor_rejects_missing_independent_guard_and_explicit_allow(self):
        # A synthetic installed hook verifies diagnostic failure behavior without editing sources.
        base = self.base / "standin"
        gate = base / "hooks/ddl_gate.py"
        gate.parent.mkdir(parents=True)
        settings = {"hooks": {"PreToolUse": [{"matcher": ".*", "hooks": [{
            "type": "command", "command": 'python3 "$HOME/.codex/hooks/ddl_gate.py"'}]}]}}
        for body, ok, bad in [("", 0, 6),
                              ('print(\'{"hookSpecificOutput":{"permissionDecision":"allow"}}\')\n', 0, 6)]:
            with self.subTest(body=body):
                gate.write_text(body)
                report = ddl_setup.Report()
                with contextlib.redirect_stdout(io.StringIO()):
                    ddl_setup.doctor_git_hooks("codex", base, settings, report)
                self.assertEqual((report.ok, report.bad), (ok, bad))

    def test_dry_run_creates_no_runtime_files(self):
        self.cli("install", "--claude", "--codex", "--dry-run")
        self.assertEqual(list(self.home.iterdir()), [])
        self.assertFalse(self.grants.exists())

    # ---- doctor's exit audit ----

    def test_clean_allow_list_reports_no_finding(self):
        self.install()
        self.allow("Bash(ls:*)", "Bash(git status)", "Bash(git commit:*)", "Bash(gh pr view:*)",
                   "Bash(python3 tools/build.py:*)", "Read", "WebFetch(domain:example.com)")
        code, lines = self.doctor("--claude", "--codex")
        self.assertEqual(code, 0, lines)
        self.assertEqual(lines[lines.index(AUDIT):-1], [AUDIT, summary(0, 0)])
        self.assertRegex(lines[-1], r"^\d+ OK, 0 not OK$")
        # The gate part carries the mandate store line; the store is absent until the hook needs it.
        gate = lines[lines.index("== gate"):lines.index(AUDIT)]
        self.assertEqual([line for line in gate if "mandate store" in line],
                         [f"info      mandate store {self.grants} absent (the gate creates it when it first records a mandate)"])

    def test_findings_name_the_file_the_place_of_the_rule_and_what_passes(self):
        self.write_settings("claude", {"permissions": {"allow": [
            "Bash(git push:*)", "Read", "Bash(env:*)", "Bash(ls:*)", "Bash(git cherry-pick:*)", "Bash",
            "Bash(FOO=1 *)", "Bash(/usr/bin/*)"]}})
        name = "~/.claude/settings.json: permissions.allow"
        lines, report = self.audit("claude")
        self.assertEqual(lines, [
            AUDIT,
            f"exit      {name}[0] Bash(git push …) passes git push unasked",
            f"wrapper   {name}[2] Bash(env …) wraps any command",
            f"exit      {name}[4] Bash(git cherry-pick …) passes git cherry-pick unasked",
            f"wrapper   {name}[5] Bash wraps any command",
            f"wrapper   {name}[6] Bash(FOO=…) wraps any command",
            f"wrapper   {name}[7] Bash(…/bin/* …) passes every program of a directory unasked",
            summary(2, 4)])
        self.assertEqual((report.ok, report.bad), (0, 0))
        lines, report = self.audit("claude", strict=True)
        self.assertEqual(lines[-1], summary(2, 4, "counted"))
        self.assertEqual((report.ok, report.bad), (0, 6))
        # Only the selected host is read.
        self.assertEqual(self.audit("codex")[0], [AUDIT, summary(0, 0)])

    def test_rules_under_ask_or_deny_are_never_findings(self):
        risky = ["Bash", "Bash(*)", "Bash(git push:*)", "Bash(env:*)", "Bash(curl:*)", "Bash(gh pr create:*)", "Bash(python3:*)"]
        self.write_settings("claude", {"permissions": {"allow": ["Bash(ls:*)"], "ask": risky, "deny": risky}})
        self.assertEqual(self.audit("claude")[0], [AUDIT, summary(0, 0)])
        self.write_settings("claude", {"permissions": {"allow": risky}})
        lines, _ = self.audit("claude")
        self.assertEqual(len(lines), len(risky) + 2, lines)
        self.assertEqual(lines[-1], summary(3, 4))

    def test_findings_leave_the_counts_and_the_exit_code_unchanged_unless_strict(self):
        self.install()
        self.allow("Bash(ls:*)")
        code, clean = self.doctor("--claude", "--codex")
        self.assertEqual(code, 0, clean)
        self.assertRegex(clean[-1], r"^\d+ OK, 0 not OK$")
        self.allow("Bash(ls:*)", "Bash(git push:*)", "Bash(sudo:*)")
        self.codex_file("rules/default.rules", 'prefix_rule(pattern=["gh", "pr", "create"], decision="allow")\n')
        code, found = self.doctor("--claude", "--codex")
        self.assertEqual(code, 0, found)
        self.assertEqual(found[-1], clean[-1])
        self.assertEqual(found[found.index(AUDIT):-1], [
            AUDIT,
            "exit      ~/.claude/settings.json: permissions.allow[1] Bash(git push …) passes git push unasked",
            "wrapper   ~/.claude/settings.json: permissions.allow[2] Bash(sudo …) wraps any command",
            "exit      ~/.codex/rules/default.rules:1: prefix_rule(gh pr create …) passes gh pr create unasked",
            summary(2, 1)])
        # What the other checks print does not depend on the findings.
        self.assertEqual(found[:found.index(AUDIT)], clean[:clean.index(AUDIT)])
        code, strict = self.doctor("--claude", "--codex", "--strict")
        self.assertEqual(code, 1, strict)
        self.assertEqual(strict[-1], clean[-1].replace(", 0 not OK", ", 3 not OK"))
        self.assertEqual(strict[:-3], found[:-2])
        self.assertEqual(strict[-3], summary(2, 1, "counted"))
        self.assertIn(FIELD_NOTE_LINK, strict[-2])
        self.assertEqual([line for line in strict if line.startswith("not OK")], [])

    def test_strict_exits_1_and_applies_to_doctor_only(self):
        # The gate's suite is stubbed here; test_empty_home_install_doctor_uninstall is the one
        # command-line doctor run that executes it. main's return value is the process's exit status.
        self.install()
        self.allow("Bash(git push:*)", "Bash(sudo:*)")
        code, lines = self.doctor("--claude", "--strict")
        self.assertEqual(code, 1, lines)
        self.assertIn("exit      ~/.claude/settings.json: permissions.allow[0] Bash(git push …) passes git push unasked", lines)
        self.assertIn("wrapper   ~/.claude/settings.json: permissions.allow[1] Bash(sudo …) wraps any command", lines)
        self.assertEqual(lines[-3], summary(1, 1, "counted"))
        # The link names the counted findings without the rules they quote, and the summary stays last.
        title = urllib.parse.parse_qs(urllib.parse.urlsplit(lines[-2].split(": ", 1)[1]).query)["title"]
        self.assertEqual(title, ["doctor: exit audit: exit"])
        self.assertNotIn("sudo", lines[-2])
        self.assertRegex(lines[-1], r"^\d+ OK, 2 not OK$")
        self.assertEqual([line for line in lines if line.startswith("not OK")], [])
        for command in ("install", "uninstall"):
            with self.subTest(command=command):
                self.cli(command, "--claude", "--strict", expected=2)

    def test_strict_counts_what_the_audit_could_not_read(self):
        self.write_settings("claude", {"permissions": {"defaultMode": "bypassPermissions", "allow": [
            'Bash(echo "unclosed:*)', "Bash(ls:*)", "Bash($RUNNER test:*)", "Bash(" + "sudo " * 10 + "ls)"]}})
        self.codex_file("rules/broken.rules", 'prefix_rule(pattern = ["git", "push"\n')
        self.codex_file("rules/names.rules", 'PUSH = ["git", "push"]\nprefix_rule(pattern=PUSH)\n')
        self.codex_file("rules/quote.rules", 'prefix_rule(pattern=["bash", "-lc", "git log \\"unclosed"])\n')
        self.codex_file("rules/wide.rules", "prefix_rule(pattern=[" + ", ".join(['["a", "b"]'] * 9) + "])\n")
        self.codex_file("config.toml", 'approval_policy = "never"\nsandbox_mode = "danger-full-access"\n')
        unread = [
            "~/.claude/settings.json: permissions.allow[0] Bash rule whose quoting does not close; not audited",
            "~/.claude/settings.json: permissions.allow[2] Bash rule whose program is a variable; not audited",
            "~/.claude/settings.json: permissions.allow[3] Bash rule that nests commands deeper than the audit follows; not audited",
            "~/.codex/rules/broken.rules: cannot be read as prefix_rule calls; not audited",
            "~/.codex/rules/names.rules:2: prefix_rule whose decision or pattern is not a plain literal; not audited",
            "~/.codex/rules/quote.rules:1: prefix_rule whose quoting does not close; not audited",
            "~/.codex/rules/wide.rules:1: prefix_rule with more than 256 alternatives; not audited"]
        # The user chose a mode that asks before nothing: that stays information and is never counted.
        chosen = ['info      ~/.claude/settings.json: permissions.defaultMode "bypassPermissions": '
                  "Claude Code asks before no command (information only)",
                  'info      ~/.codex/config.toml: approval_policy "never" with sandbox_mode "danger-full-access": '
                  "Codex asks before no command and sandboxes none (information only)"]
        for strict, word, counted in ((False, "info      ", "not counted"), (True, "not OK    ", "counted")):
            with self.subTest(strict=strict):
                lines, report = self.audit(strict=strict)
                self.assertEqual(lines, [AUDIT, *[word + line for line in unread[:3]], chosen[0],
                                         *[word + line for line in unread[3:]], chosen[1],
                                         summary(0, 0, counted, unaudited=7)])
                self.assertEqual((report.ok, report.bad), (0, 7 if strict else 0))
        # Settings the audit cannot read as an object are not audited either, and strict says so.
        for text, words in (("{not json", "not valid JSON"), ("[]", "not a JSON object")):
            with self.subTest(text=text):
                self.settings_path("claude").write_text(text)
                line = f"~/.claude/settings.json: {words}; permissions.allow not audited"
                self.assertEqual(self.audit("claude")[0], [AUDIT, "info      " + line, summary(0, 0, unaudited=1)])
                lines, report = self.audit("claude", strict=True)
                self.assertEqual(lines, [AUDIT, "not OK    " + line, summary(0, 0, "counted", unaudited=1)])
                self.assertEqual((report.ok, report.bad), (0, 1))

    def test_a_settings_file_doctor_cannot_read_counts_twice_under_strict(self):
        self.install()
        self.settings_path("claude").write_text("{not json")
        code, lines = self.doctor("--claude", "--strict")
        self.assertEqual(code, 1, lines)
        bad = [line for line in lines if line.startswith("not OK")]
        self.assertEqual(len(bad), 2, lines)  # once for the check of the merged entries, once for the audit
        self.assertTrue(bad[0].startswith("not OK    ~/.claude/settings.json is not valid JSON ("), bad)
        self.assertEqual(bad[1], "not OK    ~/.claude/settings.json: not valid JSON; permissions.allow not audited")
        self.assertEqual(lines[-3], summary(0, 0, "counted", unaudited=1))
        self.assertIn("issues/new?template=field-note.yml", lines[-2])
        self.assertRegex(lines[-1], r"^\d+ OK, 2 not OK$")
        # The module's own account names the summary's forms and this double count.
        account = " ".join(ddl_setup.__doc__.split())
        for phrase in ("`exit audit: N exit, M wrapper in user settings (not counted)`", "`, K not audited`", "`(counted)`",
                       "counts twice"):
            self.assertIn(phrase, account)

    def test_strict_exits_1_for_a_rule_it_could_not_read(self):
        self.install()
        self.allow("Bash(ls:*)", 'Bash(echo "unclosed:*)')
        code, lines = self.doctor("--claude")
        self.assertEqual(code, 0, lines)
        self.assertEqual(lines[-2], summary(0, 0, unaudited=1))
        code, lines = self.doctor("--claude", "--strict")
        self.assertEqual(code, 1, lines)
        self.assertEqual([line for line in lines if line.startswith("not OK")], [
            "not OK    ~/.claude/settings.json: permissions.allow[1] Bash rule whose quoting does not close; not audited"])
        self.assertRegex(lines[-1], r"^\d+ OK, 1 not OK$")

    def test_absent_settings_give_no_audit_line(self):
        self.assertEqual(self.audit()[0], [AUDIT, summary(0, 0)])
        for rt in RUNTIMES.values():
            (self.home / rt["home"]).mkdir()
        lines, report = self.audit()
        self.assertEqual(lines, [AUDIT, summary(0, 0)])
        self.assertEqual((report.ok, report.bad), (0, 0))

    def test_malformed_settings_keep_one_not_ok_and_the_other_host_is_still_audited(self):
        self.install()
        self.codex_file("rules/default.rules", 'prefix_rule(pattern=["git", "push"], decision="allow")\n')
        codex_finding = "exit      ~/.codex/rules/default.rules:1: prefix_rule(git push …) passes git push unasked"
        self.allow("Bash(curl:*)")
        claude_finding = "exit      ~/.claude/settings.json: permissions.allow[0] Bash(curl …) passes curl unasked"
        valid = self.settings_path("claude").read_text()
        self.settings_path("claude").write_text("{not json")
        code, lines = self.doctor("--claude", "--codex")
        self.assertEqual(code, 1, lines)
        bad = [line for line in lines if line.startswith("not OK")]
        self.assertEqual(len(bad), 1, lines)
        self.assertIn("~/.claude/settings.json is not valid JSON", bad[0])
        self.assertIn("== Codex (~/.codex)", lines)
        self.assertEqual(lines[lines.index(AUDIT):-2], [
            AUDIT, "info      ~/.claude/settings.json: not valid JSON; permissions.allow not audited",
            codex_finding, summary(1, 0, unaudited=1)])
        self.assertIn(FIELD_NOTE_LINK, lines[-2])
        self.assertRegex(lines[-1], r"^\d+ OK, 1 not OK$")
        # The other way round: a malformed hooks.json of Codex skips neither host's audit.
        self.settings_path("claude").write_text(valid)
        self.settings_path("codex").write_text("[")
        code, lines = self.doctor("--claude", "--codex")
        self.assertEqual(code, 1, lines)
        bad = [line for line in lines if line.startswith("not OK")]
        self.assertEqual(len(bad), 1, lines)
        self.assertIn("~/.codex/hooks.json is not valid JSON", bad[0])
        self.assertEqual(lines[lines.index(AUDIT):-2], [AUDIT, claude_finding, codex_finding, summary(2, 0)])
        self.assertIn(FIELD_NOTE_LINK, lines[-2])

    def test_wrong_typed_permissions_are_ignored_without_a_traceback(self):
        entries = [1, None, True, {"rule": "Bash"}, ["Bash(git push:*)"], "Bash(ls:*)"]
        for permissions in ("all", ["Bash"], 7, None, {"allow": "Bash"}, {"allow": {"Bash": True}},
                            {"allow": None}, {"allow": entries}):
            with self.subTest(permissions=permissions):
                self.write_settings("claude", {"permissions": permissions})
                self.assertEqual(self.audit("claude")[0], [AUDIT, summary(0, 0)])
        # A string beside the non-string entries is still read, and named by its own place in the list.
        self.write_settings("claude", {"permissions": {"allow": entries + ["Bash(git push:*)"]}})
        self.assertEqual(self.audit("claude")[0][1:], [
            "exit      ~/.claude/settings.json: permissions.allow[6] Bash(git push …) passes git push unasked", summary(1, 0)])
        # The whole doctor survives the wrong type as well.
        self.install()
        settings = self.read_settings("claude")
        settings["permissions"] = "all"
        self.write_settings("claude", settings)
        code, lines = self.doctor("--claude")
        self.assertEqual(code, 0, lines)
        self.assertEqual(lines[-2], summary(0, 0))

    # ---- settings doctor, install and uninstall cannot work with ----

    def test_doctor_names_settings_that_are_not_an_object_and_goes_on(self):
        self.install()
        self.codex_file("rules/default.rules", 'prefix_rule(pattern=["git", "push"])\n')
        for text, kind in (("[]", "a list"), ("null", "null"), ('"text"', "a string"), ("7", "a number"),
                           ("1.5", "a number"), ("true", "a boolean")):
            with self.subTest(text=text):
                self.settings_path("claude").write_text(text + "\n")
                code, lines = self.doctor("--claude", "--codex")
                self.assertEqual(code, 1, lines)
                self.assertEqual([line for line in lines if line.startswith("not OK")],
                                 [f"not OK    ~/.claude/settings.json is not a JSON object (its top level is {kind})"])
                # The run goes on: the other host, the gate part and the audit are all there.
                self.assertIn("== Codex (~/.codex)", lines)
                self.assertIn("== gate", lines)
                self.assertEqual(sum("deny (independent Git review)" in line for line in lines), 6)
                self.assertEqual(lines[lines.index(AUDIT):-2], [
                    AUDIT, "info      ~/.claude/settings.json: not a JSON object; permissions.allow not audited",
                    "exit      ~/.codex/rules/default.rules:1: prefix_rule(git push …) passes git push unasked",
                    summary(1, 0, unaudited=1)])
                self.assertIn("issues/new?template=field-note.yml", lines[-2])
                self.assertRegex(lines[-1], r"^\d+ OK, 1 not OK$")

    def test_install_says_to_trust_codex_hooks_again_only_when_it_changed_them(self):
        """#164: Codex keeps a trust per hook, and `codex exec` skips a hook whose command changed without asking."""
        trust = ("info      Codex: the DDL hooks changed: Codex asks about them when it is opened next; choose Trust there. "
                 "Until then `codex exec` (a runner's workers, a resumed peer) runs without the gate\n")
        code, out = self.run_main("install", "--codex")
        self.assertEqual(code, 0, out)
        self.assertIn(trust, out)
        code, out = self.run_main("install", "--codex")
        self.assertEqual(code, 0, out)
        self.assertIn("OK        merge ~/.codex/hooks.json (unchanged)\n", out)
        self.assertNotIn("Trust", out)
        # The person's own setting in the file, or its layout, changes no hook of DDL's: nothing to trust again.
        path = self.settings_path("codex")
        path.write_text(json.dumps(dict(json.loads(path.read_text()), theirs=True)))
        code, out = self.run_main("install", "--codex")
        self.assertEqual(code, 0, out)
        self.assertIn("OK        merge ~/.codex/hooks.json (updated)\n", out)
        self.assertNotIn("Trust", out)
        # A dry run tells what the install would do, never that it did it, and nothing when no hook would change.
        would = "info      Codex: this install would change the DDL hooks: Codex asks about them when it is opened next, and " \
                "choosing Trust there turns them on\n"
        code, out = self.run_main("install", "--codex", "--dry-run")
        self.assertEqual(code, 0, out)
        self.assertNotIn("Trust", out)
        path.unlink()
        code, out = self.run_main("install", "--codex", "--dry-run")
        self.assertEqual(code, 0, out)
        self.assertNotIn(trust, out)
        self.assertIn(would, out)

    def test_install_and_uninstall_refuse_settings_that_are_not_an_object(self):
        for runtime in RUNTIMES:
            name = f"~/{RUNTIMES[runtime]['home']}/{RUNTIMES[runtime]['settings']}"
            for text, problem in (("{not json", r"not valid JSON \(.+\)"), ("[]", r"not a JSON object \(its top level is a list\)"),
                                  ("null", r"not a JSON object \(its top level is null\)"),
                                  ('"text"', r"not a JSON object \(its top level is a string\)"),
                                  ("7", r"not a JSON object \(its top level is a number\)")):
                with self.subTest(runtime=runtime, text=text):
                    path = self.settings_path(runtime)
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text(text)
                    for command, tail in (("install", "fragment not merged"), ("uninstall", "fragment not removed")):
                        code, out = self.run_main(command, "--" + runtime)
                        self.assertEqual(code, 1, out)
                        self.assertRegex(out, rf"(?m)^not OK    {re.escape(name)} is {problem}; {tail}$")
                        self.assertEqual(path.read_text(), text, "a file that is no object is never rewritten")
                        self.assertFalse(path.with_name(path.name + ".ddl-backup").exists())
        # A refused file of one runtime does not keep the other from being installed, and the exit status still says so.
        self.settings_path("codex").unlink()
        code, out = self.run_main("install", "--claude", "--codex")
        self.assertEqual(code, 1, out)
        self.assertIn("OK        merge ~/.codex/hooks.json (updated)\n", out)
        self.assertEqual(self.settings_path("claude").read_text(), "7")
        # A line that is `not OK` for another reason leaves install's exit status as it was.
        self.settings_path("claude").unlink()
        blocked = self.home / ".claude/agents/worker.md"
        blocked.unlink()
        blocked.write_text("the user's own file\n")
        code, out = self.run_main("install", "--claude")
        self.assertEqual(code, 0, out)
        self.assertIn("not OK    ~/.claude/agents/worker.md exists and is not a symlink; once you say so, an agent moves it away and installs again\n", out)
        self.assertEqual(blocked.read_text(), "the user's own file\n")
        blocked.unlink()
        self.settings_path("claude").write_text("7")
        # From the command line: the refusal is the exit status, with nothing on the error stream.
        for command in ("install", "uninstall"):
            with self.subTest(command=command):
                proc = subprocess.run([sys.executable, "-I", str(SETUP), command, "--claude"], env=self.env, cwd=self.base,
                                      capture_output=True, text=True, timeout=300)
                self.assertEqual((proc.returncode, proc.stderr), (1, ""), proc.stdout)
                self.assertIn("is not a JSON object", proc.stdout)

    def test_settings_that_cannot_be_written_back_are_refused_and_left_whole(self):
        # Python reads these; written back they would be no JSON, or no text at all.
        shapes = {"half a character": '"note": "\\ud83d"', "a number out of range": '"limit": 1e400', "not a number": '"limit": NaN'}
        reasons = {"half a character": "it holds text that is no valid Unicode"}
        for runtime in RUNTIMES:
            name = f"~/{RUNTIMES[runtime]['home']}/{RUNTIMES[runtime]['settings']}"
            path = self.settings_path(runtime)
            for label, entry in shapes.items():
                with self.subTest(runtime=runtime, shape=label):
                    if path.exists():
                        path.unlink()
                    self.assertEqual(self.run_main("install", "--" + runtime)[0], 0)
                    installed = path.read_text()
                    path.write_text(installed.replace("{", "{\n  " + entry + ",", 1))  # DDL's entries are in the file
                    self.assertIn("hooks", json.loads(path.read_text()))
                    before = path.read_bytes()
                    expected = {path.name: before}
                    reason = reasons.get(label, "it holds a number outside JSON's range")
                    line = f"not OK    {name} is not JSON that can be written back ({reason})"
                    for command, tail in (("install", "; fragment not merged"), ("uninstall", "; fragment not removed"),
                                          ("install", "; fragment not merged")):
                        code, out = self.run_main(command, "--" + runtime)
                        self.assertEqual(code, 1, out)
                        self.assertIn(line + tail + "\n", out)
                        self.assertEqual(path.read_bytes(), before, "the file is left exactly as it was")
                        self.assertEqual({p.name: p.read_bytes() for p in path.parent.iterdir() if p.is_file()}, expected)
                    code, lines = self.doctor("--" + runtime)
                    self.assertEqual(code, 1, lines)
                    self.assertEqual([found for found in lines if found.startswith("not OK")], [line])
                    self.assertEqual(path.read_bytes(), before)

    def test_a_settings_file_gets_its_new_content_in_one_step(self):
        path = self.settings_path("claude")
        path.parent.mkdir(parents=True)
        path.write_text('{"keep": true}\n')
        path.chmod(0o600)
        report = ddl_setup.Report()

        def whole():
            return path.read_text() == '{"keep": true}\n' and [found.name for found in path.parent.iterdir()] == ["settings.json"]

        # A write that fails on the way leaves the old content, and nothing beside it.
        with mock.patch.object(ddl_setup.os, "replace", side_effect=OSError("no space left")), self.assertRaises(OSError):
            ddl_setup.write_json(path, {"new": 1}, report, backup=False)
        self.assertTrue(whole())
        with mock.patch.object(ddl_setup.shutil, "copymode", side_effect=KeyboardInterrupt), self.assertRaises(KeyboardInterrupt):
            ddl_setup.write_json(path, {"new": 1}, report, backup=False)
        self.assertTrue(whole())
        # Content that cannot be written is refused before anything is touched.
        with self.assertRaises(UnicodeEncodeError):
            ddl_setup.write_json(path, {"new": "\ud83d"}, report, backup=False)
        with self.assertRaises(ValueError):
            ddl_setup.write_json(path, {"new": float("inf")}, report, backup=False)
        self.assertTrue(whole())
        # A write that succeeds keeps the file's mode.
        self.assertTrue(ddl_setup.write_json(path, {"new": 1}, report, backup=False))
        self.assertEqual((json.loads(path.read_text()), stat.S_IMODE(path.stat().st_mode)), ({"new": 1}, 0o600))
        self.assertEqual([found.name for found in path.parent.iterdir()], ["settings.json"])
        self.assertFalse(ddl_setup.write_json(path, {"new": 1}, report, backup=False), "the same content is not written again")
        # A settings file kept elsewhere stays a link: its target gets the new content.
        elsewhere = self.base / "dotfiles/settings.json"
        elsewhere.parent.mkdir()
        elsewhere.write_text('{"otherSetting": 1}\n')
        path.unlink()
        path.symlink_to(elsewhere)
        code, out = self.run_main("install", "--claude", "--codex")
        self.assertEqual(code, 0, out)
        self.assertTrue(path.is_symlink())
        merged = json.loads(elsewhere.read_text())
        self.assertEqual((merged["otherSetting"], "PreToolUse" in merged["hooks"]), (1, True))
        self.assertEqual(path.with_name("settings.json.ddl-backup").read_text(), '{"otherSetting": 1}\n')
        self.assertEqual([found.name for found in elsewhere.parent.iterdir()], ["settings.json"])
        # A settings file DDL creates gets the mode any new file gets.
        mask = os.umask(0)
        os.umask(mask)
        self.assertEqual(stat.S_IMODE(self.settings_path("codex").stat().st_mode), 0o666 & ~mask)
        code, out = self.run_main("uninstall", "--claude", "--codex")
        self.assertEqual(code, 0, out)
        self.assertEqual((path.is_symlink(), json.loads(elsewhere.read_text())), (True, {"otherSetting": 1}))

    def test_entries_of_another_type_are_named_and_left_as_they_are(self):
        cases = [("claude", {"hooks": []}, "hooks is a list, not an object"),
                 ("claude", {"hooks": 3}, "hooks is a number, not an object"),
                 ("claude", {"hooks": None}, "hooks is null, not an object"),
                 ("claude", {"hooks": {"PreToolUse": {}}}, "hooks.PreToolUse is an object, not a list"),
                 ("claude", {"env": "x"}, "env is a string, not an object"),
                 ("claude", {"attribution": True}, "attribution is a boolean, not an object"),
                 ("codex", {"hooks": ["x"]}, "hooks is a list, not an object")]
        for runtime, odd, words in cases:
            with self.subTest(runtime=runtime, odd=odd):
                data = dict(odd, otherSetting={"keep": True})
                self.write_settings(runtime, data)
                path = self.settings_path(runtime)
                text = path.read_text()
                name = f"~/{RUNTIMES[runtime]['home']}/{RUNTIMES[runtime]['settings']}"
                problem = f"not OK    {name} is not shaped as DDL needs it ({words})"
                code, out = self.run_main("install", "--" + runtime)
                self.assertEqual(code, 1, out)
                self.assertIn(problem + "; fragment not merged\n", out)
                self.assertEqual(path.read_text(), text)
                code, lines = self.doctor("--" + runtime)
                self.assertEqual(code, 1, lines)
                self.assertEqual([line for line in lines if line.startswith("not OK") and name in line], [problem])
                self.assertEqual(lines[-3], summary(0, 0))
                self.assertIn(FIELD_NOTE_LINK, lines[-2])
                # Nothing of DDL's can be in such an entry, so uninstall has nothing to refuse.
                code, out = self.run_main("uninstall", "--" + runtime)
                self.assertEqual(code, 0, out)
                self.assertEqual(path.read_text(), text)

    def test_uninstall_removes_its_entries_beside_an_entry_of_another_type(self):
        self.install()
        settings = self.read_settings("claude")
        settings["env"] = ["not", "an", "object"]
        settings["hooks"]["Notification"] = "not a list"
        settings["hooks"]["Stop"].insert(0, "not a group")
        self.write_settings("claude", settings)
        code, out = self.run_main("uninstall", "--claude")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.read_settings("claude"), {"env": ["not", "an", "object"],
                                                        "hooks": {"Notification": "not a list", "Stop": ["not a group"]}})

    def test_an_install_over_an_older_matcher_leaves_each_hook_once(self):
        """The settings an older DDL wrote named fewer tools for a hook: the new matcher takes that hook's place, a hook of the
        person's own beside it stays, and a second install changes nothing."""
        wanted = ddl_setup.fragment_for(ddl_setup.RUNTIMES["claude"])["hooks"]["PostToolUse"][0]["matcher"]
        self.assertIn("AskUserQuestion", wanted.split("|"))
        code, out = self.run_main("install", "--claude")
        self.assertEqual(code, 0, out)
        older = self.read_settings("claude")
        older["hooks"]["PostToolUse"][0]["matcher"] = "Bash"
        own = {"matcher": "Bash", "hooks": [{"type": "command", "command": "echo mine"}]}
        older["hooks"]["PostToolUse"].append(own)
        self.write_settings("claude", older)
        for _ in range(2):
            code, out = self.run_main("install", "--claude")
            self.assertEqual(code, 0, out)
            groups = self.read_settings("claude")["hooks"]["PostToolUse"]
            self.assertEqual([group["matcher"] for group in groups if ddl_setup.is_ddl_group(group)], [wanted])
            self.assertEqual([group for group in groups if not ddl_setup.is_ddl_group(group)], [own])

    def test_the_readers_of_settings_take_any_shape(self):
        frag = ddl_setup.fragment_for(ddl_setup.RUNTIMES["claude"])
        entries = len(frag["hooks"]) + len(frag["env"]) + len(frag["attribution"]) + 1  # the status line
        odd_groups = ["x", 3, None, [], {"hooks": "y"}, {"hooks": [1, None, {"command": 5}, {}]}, {"matcher": 1}]
        for settings in ({"hooks": []}, {"hooks": "x"}, {"hooks": {"PreToolUse": {}}}, {"hooks": {"PreToolUse": odd_groups}},
                         {"env": []}, {"env": None}, {"attribution": 1}, {"permissions": []}, {"permissions": {"ask": {}}}):
            with self.subTest(settings=settings):
                present, missing, differing = ddl_setup.merged_state(settings, frag)
                self.assertEqual((present, differing, len(missing)), ([], [], entries))
                self.assertEqual(ddl_setup.unmerge(settings, frag), settings)
                with self.assertRaisesRegex(ValueError, "no configured DDL PreToolUse hook"):
                    ddl_setup.configured_hook_outputs(settings, "PreToolUse", {"tool_name": "Bash"}, {}, self.base)
        for group in odd_groups:
            self.assertFalse(ddl_setup.is_ddl_group(group))

    def test_settings_that_cannot_be_read_are_named_without_a_traceback(self):
        path = self.settings_path("claude")
        path.parent.mkdir(parents=True)

        def not_utf8():
            path.write_bytes(b'{"env": {"X": "\xff\xfe"}}\n')

        def a_directory():
            path.mkdir()

        def unreadable():
            path.write_text("{}\n")
            path.chmod(0)

        def a_number_too_long():
            path.write_text('{"limit": ' + "9" * 5000 + "}\n")

        def nested_too_deep():
            path.write_text("[" * 200000 + "\n")

        unread = "not valid JSON (a number too long or a nesting too deep to read)"
        cases = [(not_utf8, "not UTF-8 text", "not UTF-8 text"), (a_directory, "not readable (Is a directory)", "not readable"),
                 (nested_too_deep, unread, "not valid JSON")]
        if sys.version_info >= (3, 11):  # earlier versions read an integer of any length
            cases.append((a_number_too_long, unread, "not valid JSON"))
        if not ROOT_USER:
            cases.append((unreadable, "not readable (Permission denied)", "not readable"))
        for prepare, problem, short in cases:
            with self.subTest(case=prepare.__name__):
                prepare()
                line = f"not OK    ~/.claude/settings.json is {problem}"
                code, out = self.run_main("install", "--claude")
                self.assertEqual(code, 1, out)
                self.assertIn(line + "; fragment not merged\n", out)
                code, lines = self.doctor("--claude")
                self.assertEqual(code, 1, lines)
                self.assertEqual([found for found in lines if found.startswith("not OK")], [line])
                self.assertEqual(lines[lines.index(AUDIT):-2], [
                    AUDIT, f"info      ~/.claude/settings.json: {short}; permissions.allow not audited", summary(0, 0, unaudited=1)])
                self.assertIn(FIELD_NOTE_LINK, lines[-2])
                code, out = self.run_main("uninstall", "--claude")
                self.assertEqual(code, 1, out)
                self.assertIn(line + "; fragment not removed\n", out)
                self.assertTrue(os.path.lexists(path), "what cannot be read is left in place")
                path.rmdir() if path.is_dir() else path.unlink()

    @unittest.skipIf(ROOT_USER, "file modes do not stop root")
    def test_a_runtime_home_nobody_may_search_gives_lines_not_a_traceback(self):
        self.install()
        claude = self.home / ".claude"
        claude.chmod(0)
        self.addCleanup(claude.chmod, 0o700)
        code, lines = self.doctor("--claude")
        self.assertEqual(code, 1, lines)
        self.assertIn("not OK    ~/.claude/settings.json is not readable (Permission denied)", lines)
        self.assertIn("not OK    ~/.claude/hooks/ddl_gate.py missing", lines)
        self.assertRegex(lines[-1], r"^\d+ OK, \d+ not OK$")
        for command in ("install", "uninstall"):
            with self.subTest(command=command):
                code, out = self.run_main(command, "--claude")
                self.assertEqual(code, 1, out)
                self.assertRegex(out, r"(?m)^not OK    .*Permission denied")

    def test_install_runs_again_where_the_system_knows_no_user_numbers(self):
        """Windows has no os.getuid: every install after the first ended in a traceback there."""
        self.install()
        with mock.patch.object(os, "getuid"):
            del os.getuid
            code, out = self.run_main("install", "--claude", "--codex")
        self.assertEqual(code, 0, out)
        self.assertNotIn("not OK", out)

    def test_settings_nobody_may_look_at_are_not_taken_for_closed_ones(self):
        """Before Python 3.14 Path.is_file raises where a directory may not be searched; install then ended in it."""
        self.install()
        denied = PermissionError(13, "Permission denied")
        with mock.patch.object(pathlib.Path, "is_file", side_effect=denied), \
                mock.patch.object(os, "stat", side_effect=denied):
            closed, _ = self.in_home(ddl_setup.closed_settings)
        self.assertEqual(closed, [])

    # ---- a system that lets the person make no links ----

    def no_links(self):
        """What an ordinary user of Windows gets for each symbolic link."""
        refused = OSError(errno.EPERM, "A required privilege is not held by the client")
        refused.winerror = 1314
        return mock.patch.object(os, "symlink", side_effect=refused)

    def copies(self):
        """{path below ~/.claude: its digest} of what install noted as its copies."""
        return json.loads((self.home / ".claude" / ddl_setup.COPIES).read_text())["copies"]

    def made_older(self, *rels):
        """Turn these copies below ~/.claude into those of an older version: other content, noted by its install."""
        base = self.home / ".claude"
        noted = json.loads((base / ddl_setup.COPIES).read_text())
        for rel in rels:
            path = base / rel / "SKILL.md" if (base / rel).is_dir() else base / rel
            path.write_text("an older version's\n")
            noted["copies"][rel] = ddl_setup.digest(base / rel)
        (base / ddl_setup.COPIES).write_text(json.dumps(noted))

    def test_where_no_link_may_be_made_install_copies_doctor_agrees_and_uninstall_takes_all_out(self):
        with self.no_links():
            _, dry = self.run_main("install", "--claude", "--codex", "--dry-run")
            self.assertEqual(list(self.home.iterdir()), [])
            code, out = self.run_main("install", "--claude", "--codex")
            self.assertEqual(code, 0, out)
            self.assertIn("OK        copy ~/.claude/skills/draft from ", out)
            told = [[line for line in said.splitlines() if " copy " in line or " link " in line or "no links" in line]
                    for said in (dry, out)]
            self.assertEqual(*told)  # a dry run says what the install then does
            self.assertEqual([path for path in self.home.rglob("*") if path.is_symlink()], [])
            self.assertEqual(list(self.home.rglob(".ddl-new-*")), [])
            code, lines = self.doctor("--claude", "--codex")
            self.assertEqual(code, 0, lines)
            self.assertIn("OK        ~/.claude/skills/draft is a copy of dist/claude/.claude/skills/draft", lines)
            before = self.copies()
            code, out = self.run_main("install", "--claude", "--codex")
            self.assertEqual((code, self.copies()), (0, before), out)
            self.assertIn("OK        copy ~/.claude/skills/draft (unchanged)\n", out)
        code, out = self.run_main("uninstall", "--claude", "--codex")
        self.assertEqual(code, 0, out)
        self.assertEqual([path for path in self.home.rglob("*") if not path.is_dir()], [])

    def test_a_copied_gate_finds_the_checkout_and_its_installer(self):
        """A link leads there. Beside copies stands where they came from; a place that is DDL's no longer is not taken."""
        with self.no_links():
            self.assertEqual(self.run_main("install", "--claude")[0], 0)
        base = self.home / ".claude"
        ask = "import sys; sys.path.insert(0, sys.argv[1]); import ddl_run; print(ddl_run.gate.ddl_source()); " \
              "print(ddl_run.setup_installer().__file__)"
        said = subprocess.run([sys.executable, "-B", "-c", ask, str(base / "hooks")], capture_output=True, text=True)
        self.assertEqual(said.stdout.split(), [str(ROOT), str(ROOT / "bin" / "ddl_setup.py")], said.stderr)
        noted = json.loads((base / ddl_setup.COPIES).read_text())
        (base / ddl_setup.COPIES).write_text(json.dumps(dict(noted, **{"from": str(self.home)})))
        said = subprocess.run([sys.executable, "-B", "-c", ask, str(base / "hooks")], capture_output=True, text=True)
        self.assertEqual(said.stdout.split(), ["None"])
        self.assertIn("came without its installer", said.stderr)

    def test_an_update_renews_the_copies_and_leaves_what_the_person_changed(self):
        base, older = self.home / ".claude", ("skills/draft", "hooks/ddl_ice.py")
        with self.no_links():
            self.assertEqual(self.run_main("install", "--claude")[0], 0)
            self.made_older(*older)
            (base / "skills/commit/mine.md").write_text("the person's own\n")
            code, lines = self.doctor("--claude")
            self.assertIn("not OK    ~/.claude/skills/draft differs from dist/claude/.claude/skills/draft (run install)",
                          lines)
            self.assertIn("not OK    ~/.claude/skills/commit is not a symlink", lines)
            code, out = self.run_main("install", "--claude")
            self.assertEqual(code, 0, out)  # the person's stays, and is named
            self.assertIn("not OK    ~/.claude/skills/commit exists and is not a symlink", out)
            for rel in older:
                self.assertEqual(ddl_setup.digest(base / rel), ddl_setup.digest(ROOT / "dist/claude/.claude" / rel))
        code, out = self.run_main("uninstall", "--claude")
        self.assertIn("info      ~/.claude/skills/commit is not DDL's; left in place\n", out)
        self.assertEqual((base / "skills/commit/mine.md").read_text(), "the person's own\n")
        self.assertFalse((base / "skills/draft").exists())

    def test_a_file_of_the_persons_own_is_never_taken_for_a_copy(self):
        mine = self.home / ".claude/hooks/ddl_ice.py"
        mine.parent.mkdir(parents=True)
        shutil.copyfile(ROOT / "dist/claude/.claude/hooks/ddl_ice.py", mine)  # even with the very content of DDL's
        with self.no_links():
            _, out = self.run_main("install", "--claude")
        self.assertIn("not OK    ~/.claude/hooks/ddl_ice.py exists and is not a symlink", out)
        _, out = self.run_main("uninstall", "--claude")
        self.assertIn("info      ~/.claude/hooks/ddl_ice.py is not DDL's; left in place\n", out)
        self.assertTrue(mine.is_file())

    def test_an_update_puts_a_link_in_a_copys_place_once_the_system_makes_one(self):
        with self.no_links():
            self.assertEqual(self.run_main("install", "--claude")[0], 0)
        self.made_older("skills/draft")
        code, out = self.run_main("install", "--claude")
        self.assertEqual(code, 0, out)
        self.assertTrue((self.home / ".claude/skills/draft").is_symlink())
        self.assertNotIn("skills/draft", self.copies())

    def test_a_link_windows_spells_with_its_long_path_mark_is_ddls(self):
        source = ROOT / "dist/claude/.claude/skills/draft"
        link = self.base / "draft"
        link.symlink_to(source)
        with mock.patch.object(os, "readlink", return_value="\\\\?\\" + str(source)), \
                mock.patch.object(ddl_setup, "same_file", return_value=True):
            self.assertTrue(ddl_setup.leads_to(link, source))
            self.assertTrue(ddl_setup.points_at_ddl(link, "dist/claude/.claude/skills/draft"))

    # ---- the commands Windows starts ----

    def test_on_windows_codex_gets_its_hook_command_in_cmds_words_too(self):
        python, codex = r"C:\Program Files\Python313\python.exe", ddl_setup.RUNTIMES["codex"]
        self.assertNotIn("commandWindows", json.dumps(ddl_setup.fragment_for(codex, python)))
        with mock.patch.object(ddl_setup.ice, "WINDOWS", True):
            named, bare = ddl_setup.fragment_for(codex, python), ddl_setup.fragment_for(codex)
            self.assertNotIn("commandWindows", json.dumps(ddl_setup.fragment_for(ddl_setup.RUNTIMES["claude"], python)))
            self.assertEqual(ddl_setup.hook_interpreters(named), [python])
        hook = named["hooks"]["SessionStart"][0]["hooks"][0]
        self.assertEqual(hook["commandWindows"],
                         f'"{python}" "%USERPROFILE%\\.codex\\hooks\\ddl_gate.py" session-start --runtime codex')
        self.assertEqual(hook["command"],
                         f"'{python}' \"$HOME/.codex/hooks/ddl_gate.py\" session-start --runtime codex")
        for event, groups in named["hooks"].items():  # doctor compares them so
            self.assertEqual([ddl_setup.without_interpreter(group) for group in groups],
                             [ddl_setup.without_interpreter(group) for group in bare["hooks"][event]])

    def test_the_scripts_take_the_first_python_that_starts_and_is_new_enough(self):
        """On Windows `python3` may be the Store's stand-in, which only fails, and python.org's has none at all."""
        scripts, tools, ran = self.base / "checkout/bin", self.base / "tools", self.base / "ran"
        shutil.copytree(ROOT / "bin", scripts, ignore=shutil.ignore_patterns("__pycache__"))
        (scripts / "ddl_setup.py").write_text("import sys\nprint(*sys.argv[1:])\n")
        tools.mkdir()
        for name in ("bash", "dirname"):
            (tools / name).symlink_to(shutil.which(name))
        fails, old = "exit 49", 'case "$*" in *version_info*) exit 11;; *) echo old;; esac'
        runs = f'echo "${{0##*/}}" >>{shlex.quote(str(ran))}; exec {shlex.quote(sys.executable)} "$@"'
        launcher = f'[ "$1" = -3 ] || exit 1; shift; {runs}'
        none = "DDL needs Python 3.11 or later, and this machine has no Python that starts: nothing was changed.\n"
        for stand_ins, chosen, said in (({"python3": runs, "python": fails}, "python3", "install --claude\n"),
                                        ({"python3": fails, "python": runs}, "python", "install --claude\n"),
                                        ({"python3": old, "py": launcher}, "py", "install --claude\n"),
                                        ({"python": old}, None, "old\n"),  # ddl_setup.py says itself what it needs
                                        ({"python3": fails}, None, "")):
            with self.subTest(stand_ins=sorted(stand_ins), chosen=chosen):
                ran.write_text("")
                for name in ("python3", "python", "py"):
                    (tools / name).unlink(missing_ok=True)
                    if name in stand_ins:
                        (tools / name).write_text(f"#!{shutil.which('bash')}\n{stand_ins[name]}\n")
                        (tools / name).chmod(0o755)
                proc = subprocess.run([shutil.which("bash"), str(scripts / "install.sh"), "--claude"], text=True,
                                      capture_output=True, env=dict(self.env, PATH=str(tools)), timeout=60)
                self.assertEqual((proc.returncode, proc.stdout, proc.stderr), (0, said, "") if said else (1, "", none))
                self.assertEqual(ran.read_text().split(), [chosen] * 2 if chosen else [])

    def test_the_price_line_asks_for_its_file_without_an_error_of_an_older_python(self):
        """Before Python 3.14 Path.is_file raises where a directory may not be searched; doctor then ended in it."""
        report = ddl_setup.Report()
        with mock.patch.object(pathlib.Path, "is_file", side_effect=PermissionError(13, "Permission denied")):
            _, out = self.in_home(ddl_setup.doctor_prices, ["claude", "codex"], report)
        self.assertEqual((out, report.ok, report.bad), ("", 0, 0))

    def test_a_link_that_points_at_itself_is_a_line_not_a_traceback(self):
        self.install()
        link = self.home / ".claude/skills/draft"
        link.unlink()
        link.symlink_to(link)
        code, lines = self.doctor("--claude")
        self.assertEqual(code, 1, lines)
        self.assertEqual(len([line for line in lines if line.startswith("not OK    ~/.claude/skills/draft -> ")]), 1, lines)
        code, out = self.run_main("install", "--claude")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.doctor("--claude")[0], 0)

    # ---- what a printed line may carry ----

    def test_a_name_with_control_characters_never_ends_a_printed_line_or_begins_one(self):
        name = "kept\nnot OK    injected\r\x1b[31m by a\tname\u2028OK        injected"
        shown = "kept\\nnot OK    injected\\r\\x1b[31m by a\\tname\\u2028OK        injected"
        kept = self.base / name
        kept.mkdir()
        where = f"(in {os.path.realpath(self.base)}/{shown})"
        codex = self.home / ".codex"
        (codex / "skills").mkdir(parents=True)
        (codex / "agents").symlink_to(kept)  # the copies are written there, and each line names the directory
        _, source, _ = self.agent_copies()

        def results(out):
            """The printed lines, none of which a character of the name may end or begin, and the field note's link,
            whose text holds none of those characters once it is opened either."""
            self.assertEqual([char for char in "\r\t\x1b\u2028" if char in out], [])
            lines = out.splitlines()
            if lines[-3:] == ["", self.WHAT_DDL_IS, "Next: open your project in Codex and type $ddl"]:
                lines = lines[:-3]  # an install's last lines, which begin with no status word
            self.assertEqual([line for line in lines if not re.match(r"(OK|not OK|info) +\S|== |\(dry run|\d+ OK, |Ask an "
                                                                     r"agent to set right what is not OK, also where a line "
                                                                     r"names something to run\. To tell "
                                                                     r"DDL about this, open \(nothing is sent until you "
                                                                     r"submit\): https://github\.com/", line)], [])
            opened = [urllib.parse.unquote(line) for line in lines if FIELD_NOTE_LINK in line]
            self.assertEqual([char for text in opened for char in "\r\t\x1b\u2028" if char in text], [])
            self.assertEqual([line for line in lines if re.match(r"(OK|not OK) +injected", line)], [])
            return lines

        for options in (["--dry-run"], []):
            os.symlink(f"/nowhere/{name}", codex / "skills/draft")  # a link install re-points, naming what it was
            code, out = self.run_main("install", "--codex", *options)
            self.assertEqual(code, 0, out)
            lines = results(out)
            self.assertIn(f"OK        copy ~/.codex/agents/explorer.toml {where} from {source['explorer']}", lines)
            self.assertIn(f"OK        link ~/.codex/skills/draft -> {ROOT / 'dist/codex/.agents/skills/draft'} "
                          f"(was /nowhere/{shown})", lines)
            (codex / "skills/draft").unlink()
        os.symlink(f"/nowhere/{name}", codex / "skills/draft")
        code, lines = self.doctor("--codex", cwd=kept)  # run in that directory: the gate's status names it too
        lines = results("\n".join(lines))
        wrong = f"not OK    ~/.codex/skills/draft -> /nowhere/{shown} (expected {ROOT / 'dist/codex/.agents/skills/draft'})"
        self.assertEqual((code, [line for line in lines if line.startswith("not OK")]), (1, [wrong]))
        self.assertRegex(lines[-1], r"^\d+ OK, 1 not OK$")  # the lines that read `not OK` are the ones counted
        self.assertIn(f"OK        ~/.codex/agents/worker.toml {where} is a copy of dist/codex/.codex/agents/worker.toml", lines)
        for options in (["--dry-run"], []):
            code, out = self.run_main("uninstall", "--codex", *options)
            self.assertEqual(code, 0, out)
            self.assertIn(f"OK        remove ~/.codex/agents/worker.toml {where}", results(out))
        # The per-project copy names the project's directory in its heading and in every line.
        project = self.base / ("project\nOK        injected\t" + "x")
        project.mkdir()
        code, out = self.run_main("install", "--project", str(project), "--codex", "--dry-run")
        self.assertEqual(code, 0, out)
        self.assertIn(f"== Codex -> {os.path.realpath(self.base)}/project\\nOK        injected\\tx", results(out))
        code, out = self.run_main("install", "--project", str(project), "--codex")
        self.assertEqual((code, out.splitlines()[-2:]), (0, [
            self.WHAT_DDL_IS,
            f"Next: open {os.path.realpath(self.base)}/project\\nOK        injected\\tx in Codex and type $ddl"]))

    def test_no_printed_line_carries_the_text_of_a_rule(self):
        # Invented credentials, put together here so that no scanner of the repository takes one for real.
        token = "ghp_" + "0aB1cD2eF3gH4iJ5kL6m" + "N7oP8qR9sT0uV1wX"
        secret = {name: f"{name}-{token[4 + index:][:12]}" for index, name in enumerate(
            "basic url flag docker array append unicode assign query unclosed variable path nested body word program "
            "remote env script user literal quote broken config setting other".split())}
        secret["header"] = token
        rules = [
            f'Bash(curl -H "Authorization: Bearer {secret["header"]}" https://api.example.com/user:*)',
            f"Bash(curl -u alice:{secret['basic']} https://example.com/:*)",
            f"Bash(git push https://deploy:{secret['url']}@git.example.com/o/r.git:*)",
            f"Bash(mytool --token {secret['flag']}:*)",
            f"Bash(docker login -p {secret['docker']} registry.example.com && docker push example/image)",
            f"Bash(ARR[0]={secret['array']} git push)",
            f"Bash(KEY+={secret['append']} *)",
            f"Bash(ÜBER={secret['unicode']} *)",
            f"Bash(TOKEN={secret['assign']} gh pr create:*)",
            f"Bash(gh api /repos/o/r/issues?access_token={secret['query']}:*)",
            f'Bash(echo "{secret["unclosed"]}:*)',
            f"Bash(${secret['variable'].replace('-', '_')} test:*)",
            f"Bash(/opt/{secret['path']}/bin/*)",
            f"Bash(bash -c 'curl -H \"X-Api-Key: {secret['nested']}\" https://example.com')",
            f"Bash(gh secret set DEPLOY_KEY --body {secret['body']}:*)",
            f"Bash(gh {secret['word']} {secret['word']}:*)",
            f"Bash({secret['program']}*)",
            f"Bash(ssh deploy@host.example.com 'cat {secret['remote']}')",
        ]
        self.install()
        settings = self.read_settings("claude")
        settings["env"]["SERVICE_TOKEN"] = secret["setting"]
        settings["permissions"] = {"allow": rules, "ask": [f"Bash(curl -u bob:{secret['other']} *)"]}
        self.write_settings("claude", settings)
        self.codex_file("rules/default.rules",
                        f'prefix_rule(pattern=["curl", "-H", "Authorization: Bearer {secret["header"]}"])\n'
                        f'prefix_rule(pattern=["env", "API_KEY={secret["env"]}", "git", "push"])\n'
                        f'prefix_rule(pattern=["bash", "-lc", "SECRET=\'{secret["script"]}\' '
                        f'curl https://user:{secret["user"]}@example.com"])\n'
                        f'prefix_rule(pattern=["git", TOKEN_{secret["literal"].replace("-", "_")}])\n'
                        f'prefix_rule(pattern=["bash", "-lc", "echo \\"{secret["quote"]}"])\n')
        self.codex_file("rules/broken.rules", f'prefix_rule(pattern=["curl", "{secret["broken"]}"\n')
        self.codex_file("config.toml", f'api_key = "{secret["config"]}"\napproval_policy = "never"\nsandbox_mode = "danger-full-access"\n')
        claude, codex = "~/.claude/settings.json: permissions.allow", "~/.codex/rules/"
        expected = [
            AUDIT,
            f"exit      {claude}[0] Bash(curl …) passes curl unasked",
            f"exit      {claude}[1] Bash(curl …) passes curl unasked",
            f"exit      {claude}[2] Bash(git push …) passes git push unasked",
            f"exit      {claude}[4] Bash(docker push …) passes docker push unasked",
            f"exit      {claude}[5] Bash(git push …) passes git push unasked",
            f"wrapper   {claude}[6] Bash(KEY=…) wraps any command",
            f"wrapper   {claude}[7] Bash(…=…) wraps any command",
            f"exit      {claude}[8] Bash(gh pr create …) passes gh pr create unasked",
            f"exit      {claude}[9] Bash(gh api …) passes gh api unasked",
            f"info      {claude}[10] Bash rule whose quoting does not close; not audited",
            f"info      {claude}[11] Bash rule whose program is a variable; not audited",
            f"wrapper   {claude}[12] Bash(…/bin/* …) passes every program of a directory unasked",
            f"exit      {claude}[13] Bash(curl …) passes curl unasked",
            f"exit      {claude}[14] Bash(gh secret set …) passes gh secret set unasked",
            f"exit      {claude}[15] Bash(gh … …) passes gh … … unasked",
            f"exit      {claude}[17] Bash(ssh …) passes ssh unasked",
            f"info      {codex}broken.rules: cannot be read as prefix_rule calls; not audited",
            f"exit      {codex}default.rules:1: prefix_rule(curl …) passes curl unasked",
            f"exit      {codex}default.rules:2: prefix_rule(git push …) passes git push unasked",
            f"exit      {codex}default.rules:3: prefix_rule(curl …) passes curl unasked",
            f"info      {codex}default.rules:4: prefix_rule whose decision or pattern is not a plain literal; not audited",
            f"info      {codex}default.rules:5: prefix_rule whose quoting does not close; not audited",
            'info      ~/.codex/config.toml: approval_policy "never" with sandbox_mode "danger-full-access": '
            "Codex asks before no command and sandboxes none (information only)",
            summary(14, 3, unaudited=5)]
        code, lines = self.doctor("--claude", "--codex")
        self.assertEqual(code, 0, lines)
        self.assertEqual(lines[lines.index(AUDIT):-1], expected)
        outputs = ["\n".join(lines), "\n".join(self.doctor("--claude", "--codex", "--strict")[1])]
        # A settings file that cannot be parsed is named by its problem, never by what it holds.
        self.settings_path("claude").write_text('{"env": {"SERVICE_TOKEN": "%s"}, "permissions": {"allow": ["%s"]' % (
            secret["setting"], rules[1]))
        self.settings_path("codex").write_text('{"hooks": "%s"}' % secret["setting"])
        outputs.append("\n".join(self.doctor("--claude", "--codex")[1]))
        for command in ("install", "uninstall"):
            outputs.append(self.run_main(command, "--claude", "--codex")[1])
        for output in outputs:
            for name, value in secret.items():
                with self.subTest(secret=name):
                    self.assertNotIn(value, output)
                    self.assertNotIn(value.replace("-", "_"), output)

    def test_a_rule_of_any_length_or_content_is_one_short_line(self):
        self.allow("Bash(git push origin main\n\x1b[31m&& echo done)", "Bash(curl " + "x" * 3000 + ")",
                   "Bash(" + "sudo -u root " * 3 + "\tgit\tpush\r)", "Bash(curl " + "x" * 5000 + ")",
                   "Bash(python3." + "7" * 3000 + " -c:*)", "Bash(env " + "A" * 3000 + "=1 *)", "Bash(python3.12 -c:*)")
        name = "~/.claude/settings.json: permissions.allow"
        lines, _ = self.audit("claude")
        self.assertEqual(lines[1:-1], [
            f"exit      {name}[0] Bash(git push …) passes git push unasked",
            f"exit      {name}[1] Bash(curl …) passes curl unasked",
            f"exit      {name}[2] Bash(git push …) passes git push unasked",
            f"info      {name}[3] Bash rule that is longer than the audit reads; not audited",
            f"wrapper   {name}[5] Bash(…=…) wraps any command",      # a name too long to show is left out with its value
            f"wrapper   {name}[6] Bash(python …) wraps any command"])  # and a version is not shown at all
        self.assertLess(max(len(line) for line in lines), 120)

    def test_no_printed_line_is_longer_than_the_limit(self):
        report, out = ddl_setup.Report(), io.StringIO()
        with contextlib.redirect_stdout(out):
            report.info("x" * 100000)
            report.fail("short")
        long, short = out.getvalue().splitlines()
        self.assertEqual((len(long), long[-1], short), (10 + ddl_setup.LINE_LIMIT, "…", "not OK    short"))

    def test_output_survives_a_terminal_that_cannot_show_every_character(self):
        self.install()
        self.allow("Bash(git push:*)", "Bash(TOKEN=x *)")
        # The whole doctor through main, in a process whose output is Latin-1. The build, the gate's suite and the
        # hook probes are left out: they are not about the output, and the build should not run under another locale.
        code = ("import sys; sys.dont_write_bytecode = True; sys.path.insert(0, sys.argv[1]); import ddl_setup; "
                "ddl_setup.ensure_dist = lambda report: None; ddl_setup.gate_suite = lambda: (True, 'OK'); "
                "ddl_setup.gate_rules = lambda: (True, 'OK'); "
                "ddl_setup.doctor_git_hooks = lambda *args: None; sys.exit(ddl_setup.main(['doctor', '--claude']))")
        for label, extra in (("the locale", {"LC_ALL": "en_US.ISO8859-1", "LANG": "en_US.ISO8859-1"}),
                             ("the stream", {"PYTHONIOENCODING": "latin-1"})):
            with self.subTest(set_by=label):
                env = {key: value for key, value in self.env.items() if key not in ("PYTHONUTF8", "PYTHONIOENCODING", "LC_CTYPE")}
                proc = subprocess.run([sys.executable, "-c", code, str(ROOT / "bin")], env=dict(env, **extra), cwd=self.base,
                                      capture_output=True, timeout=300)
                self.assertEqual((proc.returncode, proc.stderr), (0, b""), proc.stdout)
                out = proc.stdout.decode("utf-8", errors="replace")
                self.assertRegex(out, r"(?m)^exit      ~/\.claude/settings\.json: permissions\.allow\[0\] Bash\(git push (…|\?)\) passes")
                self.assertRegex(out, r"(?m)^wrapper   ~/\.claude/settings\.json: permissions\.allow\[1\] Bash\(TOKEN=(…|\?)\) wraps")
                self.assertRegex(out, r"(?m)^\d+ OK, 0 not OK$")
        # The stream that cannot encode `…` shows `?` in its place.
        self.assertIn(b"Bash(git push ?) passes git push unasked", proc.stdout)

    # ---- Codex rules and config ----

    def test_codex_allow_rules_are_audited(self):
        name = "~/.codex/rules/default.rules"
        push = f"exit      {name}:1: prefix_rule(git push …) passes git push unasked"
        cases = [
            ('prefix_rule(pattern=["git", "push"], decision="allow")', [push]),
            ('prefix_rule(pattern=["git", "push"])', [push]),
            ('prefix_rule(pattern=["bash", "-lc"], decision="allow")', [f"wrapper   {name}:1: prefix_rule(bash …) wraps any command"]),
            ('prefix_rule(pattern=["zsh"], decision="allow")', [f"wrapper   {name}:1: prefix_rule(zsh …) wraps any command"]),
            ('prefix_rule(pattern=["bash", "-lc", "git status && ls -la | head"], decision="allow")', []),
            ('prefix_rule(pattern=["bash", "-lc", "cd repo && git push origin main"], decision="allow")', [push]),
            ('prefix_rule(pattern=["bash", "-lc", "git status\\nsudo -n git push"], decision="allow")', [push]),
            ('prefix_rule(pattern=["bash", "-o", "pipefail", "-c", "git push"], decision="allow")', [push]),
            ('prefix_rule(pattern=["git", "push"], decision="prompt")', []),
            ('prefix_rule(pattern=["git", "push"], decision="forbidden")', []),
            ('prefix_rule(pattern=["git", ["status", "push"]], decision="allow")', [push]),
            ('prefix_rule(pattern=[["bash", "zsh"], "-lc"], decision="allow")',
             [f"wrapper   {name}:1: prefix_rule(bash …) wraps any command",
              f"wrapper   {name}:1: prefix_rule(zsh …) wraps any command"]),
            ('prefix_rule(pattern=["git", ["status", "log", "diff"]], decision="allow")', []),
            ('prefix_rule(pattern=["python3", "tools/build.py"], decision="allow")', []),
            ('prefix_rule(pattern=["python3", "-m", "pytest"], decision="allow")', []),
            ('prefix_rule(pattern=["timeout", "60", "npm", "test"], decision="allow")', []),
            ('prefix_rule(pattern=["bash", "tools/check.sh"], decision="allow")', []),
            ('# a comment\n\nprefix_rule(\n    pattern = ["gh", "pr", ["view", "create"]],\n    decision = "allow",\n'
             '    justification = "x",\n)\nprefix_rule(pattern = ["ls"])\n',
             [f"exit      {name}:3: prefix_rule(gh pr create …) passes gh pr create unasked"]),
        ]
        for text, expected in cases:
            with self.subTest(text=text):
                self.codex_file("rules/default.rules", text + "\n")
                lines, report = self.audit("codex")
                self.assertEqual(lines[1:-1], expected)
                self.assertEqual((report.ok, report.bad), (0, 0))

    def test_codex_rules_absent_or_unparsable(self):
        (self.home / ".codex").mkdir()
        self.assertEqual(self.audit("codex")[0], [AUDIT, summary(0, 0)])
        (self.home / ".codex/rules").mkdir()
        self.assertEqual(self.audit("codex")[0], [AUDIT, summary(0, 0)])
        self.codex_file("rules/broken.rules", 'prefix_rule(pattern = ["git", "push"\n')
        (self.home / ".codex/rules/binary.rules").write_bytes(b"\xff\xfe\x00prefix_rule(")
        self.codex_file("rules/default.rules", 'prefix_rule(pattern=["git", "push"])\n')
        self.codex_file("rules/names.rules", 'PUSH = ["git", "push"]\nprefix_rule(pattern=PUSH)\nprefix_rule(pattern=[1])\n'
                                             'prefix_rule(decision="allow")\nprefix_rule(pattern=PUSH, decision="prompt")\n')
        self.codex_file("rules/notes.txt", 'prefix_rule(pattern=["curl"])\n')
        (self.home / ".codex/rules/folder.rules").mkdir()
        lines, report = self.audit("codex")
        self.assertEqual(lines, [
            AUDIT,
            "info      ~/.codex/rules/binary.rules: cannot be read as prefix_rule calls; not audited",
            "info      ~/.codex/rules/broken.rules: cannot be read as prefix_rule calls; not audited",
            "exit      ~/.codex/rules/default.rules:1: prefix_rule(git push …) passes git push unasked",
            "info      ~/.codex/rules/names.rules:2: prefix_rule whose decision or pattern is not a plain literal; not audited",
            "info      ~/.codex/rules/names.rules:3: prefix_rule whose decision or pattern is not a plain literal; not audited",
            "info      ~/.codex/rules/names.rules:4: prefix_rule whose decision or pattern is not a plain literal; not audited",
            summary(1, 0, unaudited=5)])
        self.assertEqual((report.ok, report.bad), (0, 0))

    @unittest.skipIf(ROOT_USER, "file modes do not stop root")
    def test_codex_rules_that_may_not_be_read_are_not_audited(self):
        hidden = self.codex_file("rules/hidden.rules", 'prefix_rule(pattern=["git", "push"])\n')
        hidden.chmod(0)
        self.assertEqual(self.audit("codex")[0], [
            AUDIT, "info      ~/.codex/rules/hidden.rules: cannot be read as prefix_rule calls; not audited", summary(0, 0, unaudited=1)])
        rules = self.home / ".codex/rules"
        rules.chmod(0)
        self.addCleanup(rules.chmod, 0o700)
        lines, report = self.audit("codex", strict=True)
        self.assertEqual(lines, [AUDIT, "not OK    ~/.codex/rules: cannot be listed; its rules are not audited",
                                 summary(0, 0, "counted", unaudited=1)])
        self.assertEqual((report.ok, report.bad), (0, 1))

    def test_codex_config_that_never_asks_and_sandboxes_nothing_is_information(self):
        line = ('info      ~/.codex/config.toml: approval_policy "never" with sandbox_mode "danger-full-access": '
                "Codex asks before no command and sandboxes none (information only)")
        self.codex_file("config.toml", 'model = "x"\napproval_policy = "never"  # no prompt\nsandbox_mode = \'danger-full-access\'\n\n'
                                       '[agents]\nmax_concurrent_threads_per_session = 5\n')
        for strict in (False, True):
            with self.subTest(strict=strict):
                lines, report = self.audit("codex", strict=strict)
                self.assertEqual(lines, [AUDIT, line, summary(0, 0, "counted" if strict else "not counted")])
                self.assertEqual((report.ok, report.bad), (0, 0))
        quiet = {
            "commented": '# approval_policy = "never"\n# sandbox_mode = "danger-full-access"\n',
            "half commented": 'approval_policy = "never"\n# sandbox_mode = "danger-full-access"\n',
            "profile": '[profiles.fast]\napproval_policy = "never"\nsandbox_mode = "danger-full-access"\n',
            "after a table": 'approval_policy = "never"\n[sandbox]\nsandbox_mode = "danger-full-access"\n',
            "sandboxed": 'approval_policy = "never"\nsandbox_mode = "workspace-write"\n',
            "asks": 'approval_policy = "on-request"\nsandbox_mode = "danger-full-access"\n',
            "inside a string": 'notes = """\napproval_policy = "never"\nsandbox_mode = "danger-full-access"\n"""\n',
            "empty": "",
        }
        for label, text in quiet.items():
            with self.subTest(label=label):
                self.codex_file("config.toml", text)
                self.assertEqual(self.audit("codex")[0], [AUDIT, summary(0, 0)])

    def test_claude_default_mode_that_asks_before_nothing_is_information(self):
        line = ('info      ~/.claude/settings.json: permissions.defaultMode "bypassPermissions": '
                "Claude Code asks before no command (information only)")
        self.write_settings("claude", {"permissions": {"defaultMode": "bypassPermissions"}})
        for strict in (False, True):
            with self.subTest(strict=strict):
                lines, report = self.audit("claude", strict=strict)
                self.assertEqual(lines, [AUDIT, line, summary(0, 0, "counted" if strict else "not counted")])
                self.assertEqual((report.ok, report.bad), (0, 0))
        for permissions in ({"defaultMode": "acceptEdits"}, {"defaultMode": ["bypassPermissions"]}, {"ask": ["bypassPermissions"]}):
            with self.subTest(permissions=permissions):
                self.write_settings("claude", {"permissions": permissions, "defaultMode": "bypassPermissions"})
                self.assertEqual(self.audit("claude")[0], [AUDIT, summary(0, 0)])

    def test_an_install_names_the_click_for_what_was_typed_by_hand(self):
        """What the install says leaves the person no file to edit and no command that changes one but bin/'s own."""
        self.codex_file("config.toml", 'model = "x"\n')
        out = self.install()
        self.assertIn("SWARM runs up to 5 agents at once in Codex when ~/.codex/config.toml allows it: an agent shows the line "
                      "and you click (`ddl_gate.py setup threads`, on a Mac)", out)
        for gone in ("in a terminal", "additionalDirectories", "excluded by you"):
            self.assertNotIn(gone, out)
        change, _ = self.in_home(ddl_setup.setting_change, "threads", self.home / ".codex")
        self.in_home(ddl_setup.write_setting, change)
        self.assertNotIn("setup threads", self.install())
        self.cli("uninstall")
        self.assertIn("[agents]\nmax_concurrent_threads_per_session = 5\n", (self.home / ".codex/config.toml").read_text())

    def test_agents_thread_limit_is_read_from_the_agents_table(self):
        self.install()
        unset = "info      ~/.codex/config.toml does not set [agents] max_concurrent_threads_per_session (optional; SWARM uses max: 5)"
        code, lines = self.doctor("--codex")
        self.assertEqual((code, lines.count(unset)), (0, 1), lines)
        self.codex_file("config.toml", "# [agents]\n# max_concurrent_threads_per_session = 5\n")
        code, lines = self.doctor("--codex")
        self.assertEqual((code, lines.count(unset)), (0, 1), lines)
        beside = self.home / ".codex/config.toml.ddl-backup"  # what is no backup of DDL's stops the change
        beside.mkdir()
        with self.assertRaisesRegex(ValueError, "is a directory, not a backup DDL made"):
            self.in_home(ddl_setup.setting_change, "threads", self.home / ".codex")
        beside.rmdir()
        self.codex_file("config.toml", 'model = "x"\n[agents]')  # the heading ends the file
        change, _ = self.in_home(ddl_setup.setting_change, "threads", self.home / ".codex")
        self.assertEqual(change["then"], b'model = "x"\n[agents]\nmax_concurrent_threads_per_session = 5\n')
        for text in ('model = "x"\n\n[agents]\nmax_concurrent_threads_per_session = 5\n',
                     'model = "x"\nagents = { max_concurrent_threads_per_session = 5 }\n',
                     "agents = { job_max_runtime_seconds = 60, max_concurrent_threads_per_session = 5 }  # one line\n",
                     "agents.max_concurrent_threads_per_session = 5\n"):
            with self.subTest(text=text):
                self.codex_file("config.toml", text)
                code, lines = self.doctor("--codex")
                self.assertEqual((code, lines.count(unset)), (0, 0), lines)

    def test_a_status_of_several_lines_keeps_one_line_per_check(self):
        self.install()
        real = subprocess.run

        def run(command, *args, **options):
            if isinstance(command, list) and "status" in command:  # a stand-in for a status that adds lines
                return subprocess.CompletedProcess(command, 0, stdout="DDL project: yes\nsecond line\n", stderr="")
            return real(command, *args, **options)

        with mock.patch.object(ddl_setup.subprocess, "run", run):
            code, lines = self.doctor("--claude")
        self.assertEqual(code, 0, lines)
        self.assertEqual(lines[lines.index("== gate") + 1:][:2], ["info      DDL project: yes", "info      second line"])

    # ---- doctor's start-up check ----

    def stand_in_gate(self, text, code=0, key="claude"):
        """Put a file in the place of the installed gate of host `key` that prints `text` and exits `code`."""
        gate = self.home / RUNTIMES[key]["gate"]
        gate.parent.mkdir(parents=True, exist_ok=True)
        gate.write_text(f"import sys\nsys.stdout.write({text!r})\nsys.exit({code})\n")

    def startup(self, strict=False, key="claude"):
        """doctor's start-up check of host `key` alone: (printed lines, the report with its counts)."""
        report = ddl_setup.Report()
        _, out = self.in_home(ddl_setup.doctor_startup, [key], report, strict)
        return out.splitlines(), report

    def test_a_start_up_material_over_its_limit_is_named_and_counted_only_under_strict(self):
        self.stand_in_gate(json.dumps(dict(SIZES, limits=LIMITS, over=["userGuidance"])))
        bad = {}
        for strict, counted in ((False, "not counted"), (True, "counted")):
            _, lines = self.doctor("--claude", *["--strict"][:strict])
            self.assertEqual(lines[lines.index(STARTUP):lines.index(AUDIT)], [
                STARTUP,
                "info      notebook (its outline): 31000 of 48000 B; the notebook itself is 90000 B",
                "info      project instruction file: 9000 of 12000 B",
                "over      ~/.claude/CLAUDE.md: 15210 of 12000 B; shorten it in the personal environment "
                "(it is not the project's file)",
                "info      memory index of this project: not measured",
                "info      skill descriptions (20 skills): 5972 of 8000 B" + SKILLS_UNMEASURED,
                f"info      start-up: 1 over a limit ({counted})"])
            bad[strict] = int(re.fullmatch(r"\d+ OK, (\d+) not OK", lines[-1]).group(1))
        self.assertEqual(bad[True], bad[False] + 1)  # this home holds no install: the finding is the difference
        # The project's file is the project's to shorten.
        text = json.dumps(dict(SIZES, startup=dict(SIZES["startup"], guidance=12001, userGuidance=12000), limits=LIMITS,
                               over=["guidance"]))
        lines, _ = self.in_home(ddl_setup.startup_lines, "codex", text)
        self.assertEqual([line for line in lines if line[0] != "info"], [
            ("over", "project instruction file: 12001 of 12000 B; shorten it in the project "
                     "(the file the `DDL project` line names)")])

    def test_start_up_counts_by_the_sizes_and_limits_whatever_the_gate_lists_as_over(self):
        differs = "info      start-up: the installed gate lists {} as over, its sizes and limits give {}; " \
                  "doctor counts by the sizes and limits"
        for data, count, said in (
                # A name without a size is never a finding; where the gate says that nothing of the notebook loads,
                # a notebook without a size and a limit leaves nothing unchecked.
                ({"startup": {}, "notebookForm": "none", "limits": {}, "over": ["ghost"]}, 0, differs.format("ghost", "nothing")),
                (dict(SIZES, limits=LIMITS, over=["userGuidance", "memory"]), 1,
                 differs.format("userGuidance, memory", "userGuidance")),
                # A size above its limit is one, also where the gate does not list it.
                (dict(SIZES, limits=LIMITS, over=[]), 1, differs.format("nothing", "userGuidance")),
                (dict(SIZES, limits=LIMITS), 1, "info      start-up: the installed gate's `over` is not a list of names; "
                                                "doctor counts by the sizes and limits")):
            with self.subTest(over=data.get("over")):
                self.stand_in_gate(json.dumps(data))
                lines, report = self.startup(strict=True)
                self.assertEqual(lines[-2:], [said, f"info      start-up: {count} over a limit (counted)"])
                self.assertEqual((len([line for line in lines if line.startswith("over")]), report.ok, report.bad), (count, 0, count))
        # The skills Claude Code does not offer to the model are told beside the count; the bytes alone are judged.
        for skills, line in (({"count": 1, "bytes": 8001, "notOffered": 8}, "over      skill descriptions (1 skill; 8 not offered "
                              "to the model): 8001 of 8000 B; shorten the `description` of the SKILL.md files in "
                              "~/.claude/skills (the personal environment) or in the project's .claude/skills"),
                             ({"count": 9, "bytes": 8000, "notOffered": 0}, "info      skill descriptions (9 skills): 8000 of 8000 B"),
                             ({"count": 9, "bytes": 8000, "notOffered": "8"}, "info      skill descriptions (9 skills): 8000 of 8000 B")):
            self.stand_in_gate(json.dumps({"startup": {"skills": skills}, "limits": LIMITS, "over": []}))
            self.assertIn(line, self.startup()[0])
        # Sizes are checked wherever the output holds them.
        self.stand_in_gate(json.dumps(dict(SIZES, project=False, limits=LIMITS, over=["userGuidance"])))
        self.assertEqual(self.startup(strict=True)[1].bad, 1)

    def test_start_up_says_which_form_of_the_notebook_loads_and_itemizes_an_outline_over_its_limit(self):
        def told(size, form, line, whole=90000, key="claude", **more):
            """The section's lines about the notebook from a gate that reports this size, form and line."""
            data = dict(SIZES, startup=dict(SIZES["startup"], notebook=size, userGuidance=1), notebookForm=form,
                        notebookWhole=whole, notebookLine=line, limits=LIMITS, over=["notebook"][:size > 48000], **more)
            lines, _ = self.in_home(ddl_setup.startup_lines, key, json.dumps(data))
            return [(status, text) for status, text in lines if text.startswith("notebook")]

        # An outline over its limit: what to shorten, then the gate's parts, each list on as many lines as the cap asks.
        parts = {"notebookSections": [{"section": "Intent", "bytes": 700}, {"section": "Experience", "bytes": 47301}],
                 "notebookScenes": [{"scene": f"E{n} " + "x" * 60, "bytes": 1000 + n} for n in range(1, 11)]
                 + [{"scene": "y" * 200, "bytes": 5}, {"scene": "no size"}, "no part"]}
        over = told(48001, "outline", "outline", **parts)
        self.assertEqual(over[:2], [
            ("over", "notebook (its outline): 48001 of 48000 B; the notebook itself is 90000 B; shorten the outline in the "
                     "project's notebook: retire scenes or tidy the items' heading sentences"),
            ("info", "notebook's outline by section: Intent: 700 B; Experience: 47301 B")])
        scenes = [text for _, text in over[2:]]
        self.assertEqual((len(scenes), [text[:30] for text in scenes]), (2, ["notebook's outline by scene: E"] * 2))
        self.assertLessEqual(max(map(len, scenes)), ddl_setup.LINE_LIMIT)
        self.assertEqual(re.findall(r"(E\d+) x{60}: (\d+) B", " ".join(scenes)), [(f"E{n}", str(1000 + n)) for n in range(1, 11)])
        self.assertTrue(scenes[1].endswith("; " + "y" * 79 + "…: 5 B"), scenes[1])
        # It counts like any material over its limit, on either host; an outline within its limit is not itemized.
        for key in RUNTIMES:
            self.stand_in_gate(json.dumps(dict(SIZES, startup=dict(SIZES["startup"], notebook=48001, userGuidance=1),
                                               limits=LIMITS, over=["notebook"], **parts)), key=key)
            self.assertEqual([self.startup(strict, key)[1].bad for strict in (False, True)], [0, 1], key)
        self.assertEqual(told(48000, "outline", "outline", **parts), [
            ("info", "notebook (its outline): 48000 of 48000 B; the notebook itself is 90000 B")])
        # The whole notebook the instruction file's line asks for: one line quotes the template's line for the outline.
        names = "notebook: the project instruction file's line under `## Notebook` names the notebook itself, so the " \
                "whole notebook loads; "
        template = ddl_setup.ROOT / "dist/claude/.claude/CLAUDE.md"
        imports = [row for row in template.read_text(encoding="utf-8").splitlines() if row.startswith("@")]
        self.assertEqual(len(imports), 1, imports)
        self.assertEqual(told(90000, "whole", "notebook"), [
            ("over", "notebook (whole): 90000 of 48000 B; the notebook itself is 90000 B; shorten the notebook in the project"),
            ("info", names + f"the template's line there loads the outline: `{imports[0]}` (see `## Notebook` of {template})")])
        self.assertEqual(told(120, "whole", "notebook", whole=11, key="codex"), [
            ("info", "notebook (whole): 120 of 48000 B; the notebook itself is 11 B"),
            ("info", names + "the template has no line for the outline (see `## Notebook` of "
                     f"{ddl_setup.ROOT / 'dist/codex/AGENTS.md'})")])
        # No such line for a notebook that has no outline, nor where nothing loads, nor from a gate without these keys.
        self.assertEqual(told(11, "whole", "outline", whole=11), [
            ("info", "notebook (whole): 11 of 48000 B; the notebook itself is 11 B")])
        self.assertEqual(told(0, "none", "none"), [
            ("info", "notebook (nothing loads): 0 of 48000 B; the notebook itself is 90000 B")])
        lines, _ = self.in_home(ddl_setup.startup_lines, "claude", json.dumps({"startup": {"notebook": 11}, "limits": LIMITS}))
        self.assertEqual([line for line in lines if line[1].startswith("notebook")], [("info", "notebook: 11 of 48000 B")])

    def test_a_start_up_check_that_could_not_run_says_why_and_counts_only_under_strict(self):
        unrun = "start-up check could not run: "
        sizes = [STARTUP,
                 "info      notebook (its outline): 31000 B; the notebook itself is 90000 B",
                 "info      project instruction file: 9000 B",
                 "info      ~/.claude/CLAUDE.md: 15210 B",
                 "info      memory index of this project: not measured",
                 "info      skill descriptions (20 skills): 5972 B" + SKILLS_UNMEASURED]
        for text, code, printed, why in (
                ("not JSON", 0, [STARTUP], "the installed gate printed no JSON object (run install)"),
                ("[1]", 0, [STARTUP], "the installed gate printed no JSON object (run install)"),
                ('{"host": "claude"}', 0, [STARTUP], "the installed gate's output holds no sizes (run install)"),
                ("DDL context: usage\n", 2, [STARTUP], "~/.claude/hooks/ddl_gate.py exited 2: DDL context: usage (run install)"),
                # An older gate, and limits that are not whole numbers: the sizes it gave, and no check.
                (json.dumps(SIZES), 0, sizes, "the installed gate names no limits, an older gate (run install)"),
                (json.dumps(dict(SIZES, limits={"userGuidance": "12000"}, over=["userGuidance"])), 0, sizes,
                 "the installed gate's limits cannot be read (run install)")):
            for strict, word, bad in ((False, "info      ", 0), (True, "not OK    ", 1)):
                with self.subTest(text=text, strict=strict):
                    self.stand_in_gate(text, code)
                    lines, report = self.startup(strict)
                    self.assertEqual((lines, report.ok, report.bad), (printed + [word + unrun + why], 0, bad))
        # A measured size the gate gives no limit for is a check not made: an empty `limits` passes nothing.
        text = '{"startup":{"guidance":1000000},"limits":{},"over":[]}'
        lines, _ = self.in_home(ddl_setup.startup_lines, "claude", text, True)
        self.assertEqual([line for line in lines if line[0] != "info"], [
            ("unrun", unrun + "the installed gate gives no limit for notebook, guidance (run install)")])
        self.stand_in_gate(text)
        self.assertEqual([self.startup(strict)[1].bad for strict in (False, True)], [0, 1])
        # What loads of the notebook is held against its limit or the check was not made: a gate that gives no limit
        # for it passes nothing of it, whatever it gives for the size (nothing, no number, no key at all).
        no_limit = unrun + "the installed gate gives no limit for notebook (run install)"
        for data in ({"startup": {"notebook": None}, "limits": {}, "notMeasured": ["startup.notebook"]},
                     {"startup": {"notebook": "unknown", "guidance": 1}, "limits": {"guidance": 12000}},
                     {"startup": {}, "notebookForm": "outline", "limits": {}},
                     {"startup": {}, "notebookForm": "whole", "limits": {}},
                     {"startup": {"guidance": 1}, "limits": {"guidance": 12000}}):
            self.stand_in_gate(json.dumps(data))
            for strict, word, bad in ((False, "info      ", 0), (True, "not OK    ", 1)):
                with self.subTest(data=data, strict=strict):
                    lines, report = self.startup(strict)
                    self.assertEqual(([line for line in lines if unrun in line], report.bad), ([word + no_limit], bad))
        # So is a limit whose material has no size. It is one not OK for the section; the other materials are checked.
        self.stand_in_gate(json.dumps({"startup": {"guidance": 1000000, "userGuidance": 12001, "skills": {"bytes": 1}},
                                       "limits": {"userGuidance": 12000, "memory": 6000}, "over": ["userGuidance"]}))
        lines, report = self.startup(strict=True)
        self.assertEqual((lines[-2:], report.bad), ([
            "not OK    " + unrun + "the installed gate gives no limit for notebook, guidance, skills and a limit without "
            "a size for memory (run install)", "info      start-up: 1 over a limit (counted)"], 2))
        # An older gate limits the other materials and not the notebook: its size is printed and not checked.
        self.stand_in_gate(json.dumps({"startup": SIZES["startup"], "over": ["userGuidance"],
                                       "limits": {name: LIMITS[name] for name in LIMITS if name != "notebook"}}))
        lines, report = self.startup(strict=True)
        self.assertEqual((lines[1], lines[-2:], report.bad), (
            "info      notebook: 31000 B (no limit in the installed gate's output)",
            ["not OK    " + unrun + "the installed gate gives no limit for notebook (run install)",
             "info      start-up: 1 over a limit (counted)"], 2))
        # A notebook the gate could not measure in a DDL project was held against no limit (its `context --check`
        # exits 1 for it): a check not made, in the one line of the section where a limit is missing too.
        unmeasured = "the installed gate could not measure the project's notebook (see that the notebook can be read)"
        data = dict(SIZES, startup=dict(SIZES["startup"], notebook="not measured", userGuidance=1),
                    notebookForm="not measured", notebookWhole="not measured", limits=LIMITS, over=[])
        for key in RUNTIMES:  # on either host
            self.stand_in_gate(json.dumps(data), key=key)
            for strict, word, bad in ((False, "info      ", 0), (True, "not OK    ", 1)):
                lines, report = self.startup(strict, key)
                self.assertEqual((lines[1], lines[-2], report.bad),
                                 ("info      notebook: not measured", word + unrun + unmeasured, bad), key)
        # Limits that are missing, in part or all of them, take no reason away: the one line keeps the notebook's own.
        for limits, missing in (({"notebook": 48000}, "the installed gate gives no limit for guidance, userGuidance, skills"),
                                ({}, "the installed gate gives no limit for notebook, guidance, userGuidance, skills"),
                                (None, "the installed gate names no limits, an older gate"),
                                ({"notebook": "48000"}, "the installed gate's limits cannot be read")):
            with self.subTest(limits=limits):
                lines, _ = self.in_home(ddl_setup.startup_lines, "claude", json.dumps(dict(data, limits=limits)))
                self.assertEqual([text for status, text in lines if status == "unrun"], [
                    f"{unrun}{missing} (run install); {unmeasured}"])
        # A gate that does not answer, and none at all.
        self.stand_in_gate("", "__import__('time').sleep(30)")
        with mock.patch.object(ddl_setup, "STARTUP_TIMEOUT", 0.5):
            lines, report = self.startup(strict=True)
        self.assertEqual((lines, report.bad), ([
            STARTUP, "not OK    " + unrun + "~/.claude/hooks/ddl_gate.py did not answer in 0.5 seconds (run install)"], 1))
        (self.home / RUNTIMES["claude"]["gate"]).unlink()
        lines, report = self.startup(strict=True)
        self.assertEqual((lines, report.bad), ([
            STARTUP, "not OK    " + unrun + "~/.claude/hooks/ddl_gate.py is not installed (run install)"], 1))
        # Outside a DDL project there is nothing to check, so nothing to count.
        self.stand_in_gate('{"project": false}')
        lines, report = self.startup(strict=True)
        self.assertEqual((lines, report.bad), ([
            STARTUP, "info      start-up: the current directory is not a DDL project, so nothing is measured"], 0))

    def long_start_report(self, scenes=60):
        """A start report whose outline is over its limit, with this many scenes: (its line as the gate prints it within
        the limit of its output, the same cut to that limit, the file the cut line names, where the whole now is)."""
        with mock.patch.object(sys, "path", [str(ROOT / "tools"), *sys.path]):
            import ddl_run
        report = dict(SIZES, startup=dict(SIZES["startup"], notebook=48001, userGuidance=1), limits=LIMITS, over=["notebook"],
                      notebookScenes=[{"scene": f"E{n} 場面 " + "x" * 60, "bytes": 1000 + n} for n in range(1, scenes + 1)],
                      notebookSections=[{"section": f"Section {n} " + "y" * 60, "bytes": 2000 + n} for n in range(1, scenes + 1)])
        text, limit = json.dumps(report, ensure_ascii=False) + "\n", ddl_run.OUTPUT_LIMITS["context --startup"]
        data, kept = text.encode("utf-8"), self.base / "kept.log"
        kept.write_bytes(data)
        saved = {"saved": str(kept), "bytes": len(data), "sha256": ddl_setup.hashlib.sha256(data).hexdigest()}
        cut = json.dumps(ddl_run.cut_object(report, saved, limit), ensure_ascii=False) + "\n"
        self.assertLessEqual(len(cut.encode("utf-8")), limit)
        return text, cut, kept

    def test_a_start_report_the_gate_cut_is_read_whole_from_the_file_it_names(self):
        text, cut, kept = self.long_start_report()
        self.assertNotIn("notebookScenes", json.loads(cut))
        self.stand_in_gate(text)
        whole, _ = self.startup()
        self.assertIn(json.loads(text)["notebookScenes"][-1]["scene"], "\n".join(whole))
        for named in (str(kept), os.path.relpath(kept)):  # in the ledger's own directory the gate names it from there
            self.stand_in_gate(json.dumps(dict(json.loads(cut), saved=named)))
            self.assertEqual(self.startup()[0], whole)

    def assert_said_to_be_cut(self, cut, kept, why):
        """Of the start report `cut`, whose whole in `kept` cannot be taken for the reason `why`, doctor says so in one
        line and gives no count that reads like the whole report's. Under strict that line is one not OK more."""
        self.stand_in_gate(cut)
        for strict, word, counted, bad in ((False, "info      ", "not counted", 0), (True, "not OK    ", "counted", 2)):
            lines, report = self.startup(strict)
            self.assertEqual((lines[1][:10], lines[-2:], report.bad), ("over      ", [
                f"{word}start-up check could not run: the start report was cut and its whole could not be read ({why}: "
                f"{ddl_setup.pretty(kept)}), so what was left out is missing here (a later run names it)",
                f"info      start-up: 1 over a limit in what the cut report holds ({counted})"], bad))
            self.assertEqual(len(lines), 8, lines)  # the heading, the five materials and these two

    def test_a_cut_start_report_whose_file_is_missing_is_said_to_be_cut(self):
        _, cut, kept = self.long_start_report()
        kept.unlink()
        self.assert_said_to_be_cut(cut, kept, "No such file or directory")

    def test_a_cut_start_report_whose_file_has_another_checksum_is_said_to_be_cut(self):
        _, cut, kept = self.long_start_report()
        kept.write_bytes(kept.read_bytes().replace(b"1001", b"1002"))
        self.assert_said_to_be_cut(cut, kept, "its checksum differs")

    def test_a_start_report_within_the_limit_of_its_output_is_read_as_printed(self):
        text, _, kept = self.long_start_report(scenes=2)
        kept.unlink()
        self.stand_in_gate(text)
        lines, report = self.startup(strict=True)
        self.assertEqual((lines[2:4], lines[-1], report.bad), ([
            f"info      notebook's outline by section: Section 1 {'y' * 60}: 2001 B; Section 2 {'y' * 60}: 2002 B",
            "info      notebook's outline by scene: " + "; ".join(f"E{n} 場面 {'x' * 60}: {1000 + n} B" for n in (1, 2))],
            "info      start-up: 1 over a limit (counted)", 1))

    def test_doctor_prints_the_start_up_section_from_each_installed_gate(self):
        self.install()
        (self.home / ".claude/CLAUDE.md").write_text("x" * 40)
        project = self.base / "project"
        project.mkdir()
        # The instruction file's line names the notebook itself, so a session's context holds the notebook's 11 bytes.
        guidance = "→ DDL-PROTOCOL\n\n## Notebook\n\n@design.md\n"
        (project / "CLAUDE.md").write_text(guidance, encoding="utf-8")
        (project / "design.md").write_text("# Notebook\n")
        code, lines = self.doctor("--claude", "--codex", cwd=project)
        self.assertEqual(code, 0, lines)
        claude, codex, audit = (lines.index(mark) for mark in (STARTUP, "== start-up (Codex)", AUDIT))
        self.assertLess(lines.index("== gate"), claude)
        # The line about that import follows the notebook's where the gate reports the instruction file's line
        # (`notebookLine`); it is pinned with a stand-in gate's output, and left out of the count here.
        section, other = ([line for line in lines[start + 1:end] if not line.startswith("info      notebook: ")]
                          for start, end in ((claude, codex), (codex, audit)))
        self.assertEqual((len(section), len(other)), (6, 6), lines[claude:audit])
        # Each size is `of <limit>`, the gate's own number; nothing here is near one.
        self.assertEqual([re.sub(r" of \d+ B", " B", line) for line in section[:4]], [
            "info      notebook (whole): 11 B; the notebook itself is 11 B",
            f"info      project instruction file: {len(guidance.encode())} B",
            "info      ~/.claude/CLAUDE.md: 40 B",
            "info      memory index of this project: not measured"])
        self.assertEqual([len(re.findall(r" of \d+ B", line)) for line in section[:5]], [1, 1, 1, 0, 1])
        # Every installed skill is told: Claude Code's as offered to the model or not, Codex's as listed.
        told = re.match(r"info      skill descriptions \((\d+) skills?(?:; (\d+) not offered to the model)?\): \d+ ", section[4])
        self.assertEqual(sum(int(number or 0) for number in told.groups()), len(ddl_setup.SKILLS), section[4])
        self.assertRegex(other[4], rf"^info      skill descriptions \({len(ddl_setup.SKILLS)} skills\): \d+ ")
        # Neither gate reads a settings file: both lines say what that leaves out of the numbers and what it leaves in.
        self.assertTrue(section[4].endswith(SKILLS_UNMEASURED) and other[4].endswith(SKILLS_UNMEASURED), (section[4], other[4]))
        self.assertRegex(other[2], r"^info      ~/\.codex/AGENTS\.md: 0 of \d+ B$")
        self.assertRegex(other[0], r"^info      notebook \(whole\): \d+ of \d+ B; the notebook itself is 11 B$")
        for last in (section[5], other[5]):
            self.assertTrue(last.startswith("info      start-up: "), last)
        self.assertRegex(lines[-1], r"^\d+ OK, 0 not OK$")
        self.assertFalse(self.state.exists() or self.grants.exists(), "the start-up check only reads")

    def project_lines(self, project, *runtimes, strict=False):
        """doctor's lines from the gate's `status` alone, run in `project`: (printed lines, the report with its counts)."""
        report, cwd = ddl_setup.Report(), os.getcwd()
        os.chdir(project)
        try:
            _, out = self.in_home(ddl_setup.doctor_project, list(runtimes), report, strict)
        finally:
            os.chdir(cwd)
        return out.splitlines(), report

    def test_doctor_names_a_selected_host_without_an_instruction_file_and_counts_it_only_under_strict(self):
        self.install()
        marked = "# Project\n\nIts own instructions.\n\n→ DDL-PROTOCOL\n\n## Notebook\n\n@design.md\n"
        for missing, other, held, names, whole in (
                ("codex", "claude", ".claude/CLAUDE.md", "AGENTS.md", True),
                ("codex", "claude", "CLAUDE.md", "AGENTS.md", False),
                ("claude", "codex", "AGENTS.md", "CLAUDE.md, .claude/CLAUDE.md", True)):
            with self.subTest(missing=missing, held=held):
                project = self.base / f"project of {held.replace('/', ' ')}"
                (project / held).parent.mkdir(parents=True)
                (project / held).write_text(marked, encoding="utf-8")
                (project / "design.md").write_text("# Notebook\n")
                said = f"Instruction file: none for {missing} ({names}); the marker is in {held}:5"
                for runtimes in ((missing,), ("claude", "codex")):
                    for strict in (False, True):
                        lines, report = self.project_lines(project, *runtimes, strict=strict)
                        self.assertRegex(lines[0], rf"^info      DDL project: yes \(.*{re.escape(held)}:5\)$")
                        self.assertEqual(lines[1:], [("not OK    " if strict else "info      ") + said, *NO_TURN])
                        self.assertEqual((report.ok, report.bad), (0, int(strict)))
                # A run for the other host alone says nothing of this host's file, strict or not.
                for strict in (False, True):
                    lines, report = self.project_lines(project, other, strict=strict)
                    self.assertEqual((lines[1:], report.bad), (NO_TURN, 0), lines)
                if whole:  # the whole doctor: the line stands under `== gate`, and strict alone makes it the one `not OK`
                    code, lines = self.doctor("--claude", "--codex", cwd=project)
                    self.assertEqual((code, lines[lines.index("== gate") + 2]), (0, "info      " + said), lines)
                    code, lines = self.doctor("--claude", "--codex", "--strict", cwd=project)
                    self.assertEqual((code, lines[lines.index("== gate") + 2]), (1, "not OK    " + said), lines)
                    self.assertEqual([line for line in lines if line.startswith("not OK")], ["not OK    " + said])
                    code, lines = self.doctor("--" + other, "--strict", cwd=project)
                    self.assertEqual((code, [line for line in lines if "Instruction file" in line]), (0, []), lines)
                # A file of that host's is there, whatever it holds: no line.
                (project / names.split(", ")[-1]).parent.mkdir(exist_ok=True)
                (project / names.split(", ")[-1]).write_text("")
                lines, report = self.project_lines(project, "claude", "codex", strict=True)
                self.assertEqual((lines[1:], report.bad), (NO_TURN, 0), lines)
        # Outside a DDL project the gate says so, and nothing about a host's file.
        lines, report = self.project_lines(self.base, "claude", "codex", strict=True)
        self.assertEqual((len(lines), lines[0][:25], report.bad), (1, "info      DDL project: no", 0), lines)

    def test_doctor_shows_the_turn_lines_and_counts_a_fault_only_under_strict_and_a_host_s_only_where_selected(self):
        self.install()
        shutil.copy(self.fake_bin / "codex", self.fake_bin / "gh")  # doctor asks no forge: a gh call would be logged
        # The guidance Turn line as the hosts' template has it, and a notebook whose Turn contract is whole.
        guidance = (ROOT / "hosts/claude/guidance.md").read_text(encoding="utf-8")
        turn = next(line for line in guidance.splitlines() if "becomes a Queued Card" in line) + "\n"
        notebook = ("# App\n\n## Turn\n\n- Card: GitHub issues, acme/app-cards\n- Field record: runs/ (14 days)\n"
                    "- Delivery: `python3 tools/deliver.py`\n- Rollback: `python3 tools/deliver.py --back`\n"
                    "- Turn gate: V1 (3 minutes)\n- Sentinels: tests/sentinels/\n- Mandate: src/**; 7 days\n\n"
                    "## Validation\n\n```bash\n# V1 unit tests\npython3 -m unittest\n```\n")
        project = self.base / "project"
        project.mkdir()
        (project / "CLAUDE.md").write_text("→ DDL-PROTOCOL\n\n## Notebook\n\n@design.md\n\n" + turn, encoding="utf-8")
        (project / "AGENTS.md").write_text("# Codex\n")  # Codex's own file, without the Turn line
        (project / "design.md").write_text(notebook, encoding="utf-8")
        valid, one = "Turn contract: valid (acme/app-cards)", "Turn line: claude only (AGENTS.md lacks it)"
        for runtimes, strict, mark in ((("claude", "codex"), False, "info"), (("claude", "codex"), True, "not OK"),
                                       (("codex",), True, "not OK"), (("claude",), True, None)):
            with self.subTest(runtimes=runtimes, strict=strict):
                lines, report = self.project_lines(project, *runtimes, strict=strict)
                self.assertEqual(lines[1:], ["info      " + valid] + ([f"{mark:<10}{one}"] if mark else []))
                self.assertEqual((report.ok, report.bad), (0, int(mark == "not OK")))
        # The whole doctor: the two lines stand under `== gate`, and under strict the host's line is the one `not OK`.
        code, lines = self.doctor("--claude", "--codex", "--strict", cwd=project)
        at = lines.index("== gate") + 2
        self.assertEqual((code, lines[at:at + 2]), (1, ["info      " + valid, "not OK    " + one]), lines)
        self.assertEqual([line for line in lines if line.startswith("not OK")], ["not OK    " + one])
        # The notebook's `## GitHub` repository follows the Card one in a valid contract's line.
        (project / "design.md").write_text(notebook + "\n## GitHub\n\n- Repository: acme/app-prs\n", encoding="utf-8")
        lines, report = self.project_lines(project, "claude", "codex")
        self.assertEqual((lines[1], report.bad), ("info      Turn contract: valid (acme/app-cards, GitHub acme/app-prs)", 0))
        # Keys at fault are the project's, counted whichever host is selected; a Turn line in each host's file is none.
        (project / "design.md").write_text(re.sub(r"(?m)^- (Field record|Rollback): .*\n", "", notebook), encoding="utf-8")
        (project / "AGENTS.md").write_text(turn, encoding="utf-8")
        missing = "Turn contract: missing Field record, Rollback"
        for runtimes in (("claude",), ("codex",)):
            lines, report = self.project_lines(project, *runtimes, strict=True)
            self.assertEqual((lines[1:], report.bad), (["not OK    " + missing, "info      Turn line: claude and codex"], 1))
        # The line in Codex's file alone: the host that lacks it now is Claude.
        (project / "CLAUDE.md").write_text("→ DDL-PROTOCOL\n\n## Notebook\n\n@design.md\n", encoding="utf-8")
        other = "Turn line: codex only (CLAUDE.md lacks it)"
        for runtimes, shown in ((("claude",), ["not OK    " + other]), (("codex",), [])):
            lines, report = self.project_lines(project, *runtimes, strict=True)
            self.assertEqual((lines[1:], report.bad), (["not OK    " + missing, *shown], 1 + len(shown)))
        self.assertFalse(self.codex_log.exists(), "doctor runs neither gh nor the Codex executable")

    def test_doctor_keeps_the_order_of_the_status_lines_and_counts_only_the_lines_it_knows(self):
        codex = "Instruction file: none for codex (AGENTS.md); the marker is in .claude/CLAUDE.md:12"
        contract, one = "Turn contract: missing Field record, Mandate", "Turn line: claude only (AGENTS.md lacks it)"
        # Lines of another form are the gate's to explain: printed like any line of the status, never counted.
        unknown = ["Instruction file: none for gemini (GEMINI.md); the marker is in AGENTS.md:1",
                   "Instruction file: none for codex", "Note: " + codex, codex + " (and more)",
                   "Turn line: gemini only (GEMINI.md lacks it)", "Turn contract: missing", "Turn contract: valid"]
        printed = ["DDL project: yes (/project/.claude/CLAUDE.md:12)", codex, contract, one, *unknown, "Mandate: one"]
        real = subprocess.run

        def run(command, *args, **options):
            if isinstance(command, list) and "status" in command:  # a stand-in for the gate's status
                return subprocess.CompletedProcess(command, 0, stdout="\n".join(printed) + "\n", stderr="")
            return real(command, *args, **options)

        # The contract's fault is the project's, counted whatever the hosts; a host's line only for a selected host.
        with mock.patch.object(ddl_setup.subprocess, "run", run):
            for runtimes, strict, marks in (
                    (("codex",), False, ("info",) * 3), (("claude", "codex"), True, ("not OK",) * 3),
                    (("claude",), True, (None, "not OK", None)), (("claude",), False, (None, "info", None))):
                with self.subTest(runtimes=runtimes, strict=strict):
                    lines, report = self.project_lines(self.base, *runtimes, strict=strict)
                    caught = [f"{mark:<10}{text}" for mark, text in zip(marks, printed[1:4]) if mark]
                    self.assertEqual(lines, ["info      " + printed[0], *caught, *("info      " + text for text in printed[4:])])
                    self.assertEqual((report.ok, report.bad), (0, marks.count("not OK")))

    def test_doctor_says_another_projects_watch_will_not_read_one_that_opted_out_and_counts_no_problem(self):
        yes = "DDL project: yes (/project/.claude/CLAUDE.md:5)"
        printed = f"{yes}\nTurn contract: none\nTurn line: none\nWatch: off\n"
        real = subprocess.run

        def run(command, *args, **options):
            if isinstance(command, list) and "status" in command:  # a stand-in for the gate's status
                return subprocess.CompletedProcess(command, 0, stdout=printed, stderr="")
            return real(command, *args, **options)

        with mock.patch.object(ddl_setup.subprocess, "run", run):
            for strict in (False, True):
                with self.subTest(strict=strict):
                    lines, report = self.project_lines(self.base, "claude", "codex", strict=strict)
                    self.assertEqual(lines[-1], "OK        Another project's Watch will not read this project "
                                                "(→ DDL-WATCH: off)")
                    self.assertEqual(report.bad, 0)

    def test_doctor_reads_the_gate_s_line_only_right_after_a_whole_first_line_that_says_yes(self):
        codex = "Instruction file: none for codex (AGENTS.md); the marker is in .claude/CLAUDE.md:5"
        yes, mandate = "DDL project: yes (/project/.claude/CLAUDE.md:5)", "Mandate: one"
        printed = []
        real = subprocess.run

        def run(command, *args, **options):
            if isinstance(command, list) and "status" in command:  # a stand-in for the gate's status
                return subprocess.CompletedProcess(command, 0, stdout="\n".join(printed) + "\n", stderr="")
            return real(command, *args, **options)

        # A line of the gate's shape that the gate did not print there: after a first line that says no, that is
        # broken off (the name of a directory ended it), or that says something else; further down; before it.
        elsewhere = [['DDL project: no (no "→ DDL-PROTOCOL" line up to /a directory', codex, "of that name)"],
                     ["DDL project: yes (/a directory", codex, "of that name/.claude/CLAUDE.md:5)"],
                     ["DDL project: unknown (2)", codex], [yes, mandate, codex], [codex, yes], [codex]]
        # The Turn lines likewise, and the host's Turn line also anywhere but right after a contract line in its place.
        contract, one = "Turn contract: missing Card", "Turn line: claude only (AGENTS.md lacks it)"
        elsewhere += [["DDL project: no (/a directory", contract, one], [yes, mandate, contract, one], [contract, one],
                      [yes, one, contract], [yes, "Turn contract: missing", one], [yes, mandate, one]]
        with mock.patch.object(ddl_setup.subprocess, "run", run):
            for printed in elsewhere:
                with self.subTest(printed=printed):
                    lines, report = self.project_lines(self.base, "codex", strict=True)
                    self.assertEqual((lines, report.bad), (["info      " + line for line in printed], 0))
            printed = [yes, codex, mandate]  # where the gate prints it, it counts as before
            lines, report = self.project_lines(self.base, "codex", strict=True)
            self.assertEqual((lines, report.bad), (["info      " + yes, "not OK    " + codex, "info      " + mandate], 1))
            printed = [yes, contract, one, mandate]  # so do the Turn lines right after the first line
            lines, report = self.project_lines(self.base, "codex", strict=True)
            self.assertEqual((lines, report.bad), (["info      " + yes, "not OK    " + contract, "not OK    " + one,
                                                    "info      " + mandate], 2))
        # The gate itself, in directories whose names hold such lines: outside a DDL project and inside one
        # where both hosts have their file, nothing is counted, and no line begins with what the name holds.
        for marked in (False, True):
            with self.subTest(marked=marked):
                project = self.base / f"a directory {int(marked)}\n{codex}\n{contract}\n{one}\nof that name"
                (project / ".git").mkdir(parents=True)  # the search for the marker ends here, so the status names it
                if marked:
                    (project / "AGENTS.md").write_text("→ DDL-PROTOCOL\n", encoding="utf-8")
                    (project / "CLAUDE.md").write_text("")
                lines, report = self.project_lines(project, "claude", "codex", strict=True)
                self.assertEqual(([line[:10] for line in lines], report.bad), (["info      "] * len(lines), 0), lines)
                self.assertTrue(lines[0].startswith("info      DDL project: " + ("yes (" if marked else "no (")), lines)

    def test_doctor_counts_as_over_the_materials_the_gate_s_context_check_names(self):
        self.install()
        (self.home / ".claude/CLAUDE.md").write_text("x" * 300000)  # far over a limit, whatever the gate's number is
        project = self.base / "project"
        project.mkdir()
        (project / "CLAUDE.md").write_text("→ DDL-PROTOCOL\n\n## Notebook\n\n@design.md\n", encoding="utf-8")
        (project / "design.md").write_text("# Notebook\n" + "x" * 400000)
        check = subprocess.run([sys.executable, "-I", str(self.home / RUNTIMES["claude"]["gate"]), "context", "--check",
                                "--cwd", str(project)], env=self.env, capture_output=True, text=True, timeout=60)
        named = re.findall(r"^(claude|codex) (\w+): (\d+ of \d+ B)$", check.stdout, re.M)
        _, lines = self.doctor("--claude", "--codex", cwd=project)
        counted, host = [], None
        for line in lines[lines.index(STARTUP):lines.index(AUDIT)]:
            host = {STARTUP: "claude", "== start-up (Codex)": "codex"}.get(line, host)
            counted += [(host, re.search(r": (\d+ of \d+ B)", line).group(1))] if line.startswith("over ") else []
        self.assertEqual((check.returncode, sorted(counted)), (1, sorted((host, size) for host, _, size in named)),
                         (check.stdout, check.stderr, lines))
        self.assertLessEqual({("claude", "notebook"), ("claude", "userGuidance")}, {found[:2] for found in named}, check.stdout)
        self.assertFalse([line for line in lines if "as over, its sizes and limits give" in line], lines)

    # ---- the durable mandate store ----

    def grant_store_line(self):
        report = ddl_setup.Report()
        _, out = self.in_home(ddl_setup.doctor_grant_store, report)
        return out.rstrip("\n"), (report.ok, report.bad)

    def test_doctor_checks_who_can_enter_the_grant_store(self):
        name = f"mandate store {self.grants}"
        self.assertEqual(self.grant_store_line(),
                         (f"info      {name} absent (the gate creates it when it first records a mandate)", (0, 0)))
        self.grants.mkdir()
        self.grants.chmod(0o700)
        self.assertEqual(self.grant_store_line(), (f"OK        {name} (only its owner can enter)", (1, 0)))
        for mode in (0o750, 0o705, 0o770, 0o755, 0o701):
            with self.subTest(mode=oct(mode)):
                self.grants.chmod(mode)
                self.assertEqual(self.grant_store_line(),
                                 (f"not OK    {name} is open to group or others (mode {mode:04o}; expected 0700)", (0, 1)))
        self.grants.rmdir()
        private = self.base / "elsewhere"
        private.mkdir()
        private.chmod(0o700)
        self.grants.symlink_to(private)
        self.assertEqual(self.grant_store_line(),
                         (f"not OK    {name} is a symlink (expected a directory only its owner can enter)", (0, 1)))
        self.grants.unlink()
        self.grants.symlink_to(self.base / "missing")
        self.assertEqual(self.grant_store_line()[1], (0, 1))
        self.grants.unlink()
        self.grants.write_text("")
        self.assertEqual(self.grant_store_line(), (f"not OK    {name} is not a directory", (0, 1)))

    def test_doctor_names_the_clock_zone_and_a_zone_it_cannot_read(self):
        def line(content=None):
            (self.grants / "brief").mkdir(parents=True, exist_ok=True)
            target = self.grants / "brief" / "clock.json"
            target.unlink(missing_ok=True)
            if content is not None:
                target.write_text(content)
            report = ddl_setup.Report()
            _, out = self.in_home(ddl_setup.doctor_clock, report)
            return out.rstrip("\n"), (report.ok, report.bad)

        machine = "Clock: this machine's time zone, morning 07:00"
        for content in (None, "", "not json", "[]", '{"zone": [], "morning": []}'):
            with self.subTest(content=content):
                self.assertEqual(line(content), ("info      " + machine, (0, 0)))
        self.assertEqual(line('{"morning": ["06:30"]}')[0], "info      Clock: this machine's time zone, morning 06:30")
        self.assertEqual(line('{"zone": ["Europe/Paris"], "morning": ["05:15"]}'),
                         ("OK        Clock: Europe/Paris, morning 05:15", (1, 0)))
        self.assertEqual(line('{"zone": ["Nowhere/Land"]}'),
                         ("not OK    Clock: time zone Nowhere/Land cannot be read; clear it with ddl_gate.py clock --zone machine", (0, 1)))

    def seam_gate(self, read_days_ago=0, days=8, key="claude", more=(), **model):
        """A stand-in gate of host `key` that prints one model with the person's 1,000,000 in force, `model` laid over
        it, and after it one for each of `more`, laid over that one."""
        one = dict({"model": "claude-opus-5-6", "requests": 5120, "growth": 2400, "rewrite": 140000, "seamSize": 304000,
                    "formula": 350000, "cheapest": 350000, "ddl": 400000, "inForce": 1000000, "auto": False,
                    "scope": "project", "source": "/p/.claude/settings.json", "usd": 520.0, "share": 0.23,
                    "above": 310.5}, **model)
        read = datetime.date.today() - datetime.timedelta(days=read_days_ago)
        self.stand_in_gate(json.dumps({"priceRead": str(read), "days": days, "early": 33000,
                                       "models": [one] + [dict(one, **other) for other in more]}), key=key)

    def seam(self, **given):
        """doctor's lines about the size at which a lead's conversation is summarized, from the gate of seam_gate:
        (printed lines, OK count, not OK count)."""
        self.seam_gate(**given)
        return self.seam_said()

    def seam_said(self):
        report = ddl_setup.Report()
        _, out = self.in_home(ddl_setup.doctor_seam, report)
        return out.splitlines(), report.ok, report.bad

    SEAM_SAID = ("info      Seam: this project's settings hold your value 1,000,000 for claude-opus-5-6 ({}), not DDL's "
                 "400,000, so DDL's seam is stopped for that model here: DDL gives no instruction to the summary, no "
                 "handover after it and no notice of it; over the last 8 days the difference was {}")

    def test_doctor_says_the_persons_own_seam_value_in_the_project_settings_and_what_it_cost(self):
        cost = "23% of that model's lead cost ($520)"
        self.assertEqual(self.seam(), ([self.SEAM_SAID.format(".claude/settings.json", cost)], 0, 0))
        self.assertEqual(self.seam(usd=None, share=None),
                         ([self.SEAM_SAID.format(".claude/settings.json", "not measured")], 0, 0))

    def test_doctor_says_a_difference_below_ten_dollars_with_its_cents(self):
        for usd, share, cost in ((0.35, 0.004, "0% of that model's lead cost ($0.35)"),
                                 (-0.35, -0.004, "0% of that model's lead cost ($0.35), and yours was the cheaper"),
                                 (9.994, 0.02, "2% of that model's lead cost ($9.99)"),
                                 (10.0, 0.02, "2% of that model's lead cost ($10)")):
            with self.subTest(usd=usd):
                self.assertEqual(self.seam(usd=usd, share=share),
                                 ([self.SEAM_SAID.format(".claude/settings.json", cost)], 0, 0))

    def test_doctor_says_the_persons_local_seam_value_that_wins_over_the_tracked_one(self):
        self.assertEqual(self.seam(scope="local", source="/p/.claude/settings.local.json"),
                         ([self.SEAM_SAID.format(".claude/settings.local.json", "23% of that model's lead cost ($520)")], 0, 0))

    def test_doctor_says_that_auto_in_the_project_settings_stops_ddls_seam_though_the_size_is_the_same(self):
        said = self.SEAM_SAID.format(".claude/settings.local.json", "0% of that model's lead cost ($0)")
        self.assertEqual(self.seam(scope="local", inForce=400000, auto=True, usd=0.0, share=0.0),
                         ([said.replace("1,000,000", "auto (400,000)")], 0, 0))

    def test_doctor_reads_a_seam_number_that_is_not_finite_or_too_large_as_not_measured(self):
        said = self.SEAM_SAID.format(".claude/settings.json", "not measured")
        for number in (float("nan"), float("inf"), float("-inf"), 1e308, 10 ** 400):
            for key in ("usd", "share"):
                with self.subTest(key=key, number=str(number)[:9]):
                    self.assertEqual(self.seam(**{key: number}), ([said], 0, 0))
            with self.subTest(key="inForce", number=str(number)[:9]):
                self.assertEqual(self.seam(inForce=number, usd=None), ([said.replace("1,000,000", "not measured")], 0, 0))
            with self.subTest(key="days", number=str(number)[:9]):
                self.assertEqual(self.seam(days=number, usd=None), (
                    [said.replace("over the last 8 days", "over the days read (how many: not measured)")], 0, 0))
        # Python itself refuses to read an integer of so many digits.
        self.stand_in_gate('{"days": 8, "models": [{"model": "claude-opus-5-6", "scope": "project", "inForce": 1000000, '
                           '"ddl": 400000, "share": 0.2, "usd": ' + "9" * 5000 + "}]}")
        self.assertEqual(self.seam_said(), ([said], 0, 0))

    def test_doctor_prints_the_seam_line_under_the_gate_only_for_claude_code_in_a_ddl_project(self):
        project = self.base / "project"
        project.mkdir()
        (project / "CLAUDE.md").write_text("→ DDL-PROTOCOL\n\n## Notebook\n\n@design.md\n", encoding="utf-8")
        (project / "design.md").write_text("# Notebook\n")
        self.seam_gate()
        said = self.SEAM_SAID.format(".claude/settings.json", "23% of that model's lead cost ($520)")
        _, lines = self.doctor("--claude", "--codex", cwd=project)
        self.assertEqual([line for line in lines if "Seam:" in line], [said])
        self.assertIn(said, lines[lines.index("== gate"):lines.index(STARTUP)])
        for options, cwd in ((["--codex"], project), (["--claude", "--codex"], self.base)):
            with self.subTest(options=options, cwd=cwd.name):
                _, lines = self.doctor(*options, cwd=cwd)
                self.assertIn("== gate", lines)
                self.assertEqual([line for line in lines if "Seam:" in line], [])

    SEAM_OURS = ("info      Seam: 400,000 in force for {} (DDL's value, .claude/settings.json); over the last 8 days the "
                 "difference was none")

    def test_doctor_says_a_line_for_each_model_where_the_seam_value_in_force_is_ddls(self):
        others = ("claude-opus-5-5", "claude-sonnet-5-6", "claude-fable-5-2")
        self.assertEqual(self.seam(inForce=400000, usd=0.0, share=0.0, more=[{"model": name} for name in others]),
                         ([self.SEAM_OURS.format(name) for name in ("claude-opus-5-6",) + others], 0, 0))

    def test_doctor_says_the_persons_seam_value_of_one_model_beside_ddls_of_another(self):
        ours = {"model": "claude-fable-5-2", "inForce": 400000, "usd": 0.0, "share": 0.0}
        self.assertEqual(self.seam(more=[ours]), (
            [self.SEAM_SAID.format(".claude/settings.json", "23% of that model's lead cost ($520)"),
             self.SEAM_OURS.format("claude-fable-5-2")], 0, 0))

    def test_doctor_says_when_a_seam_value_takes_effect_that_the_running_conversation_does_not_have(self):
        """In the line of each model, whosever value is in force there; an older gate tells nothing of it. Where that value
        stops DDL's seam, the line says so of the time from then on: the running conversation still gets what DDL gives."""
        waits = "; this value takes effect when Claude Code is started again: {}"
        still, untold = "the running conversation still has {}", "whether the running conversation has this value cannot be told"
        cost = "23% of that model's lead cost ($520)"
        stops = ("info      Seam: this project's settings hold your value 1,000,000 for claude-opus-5-6 "
                 "(.claude/settings.json), not DDL's 400,000: once Claude Code is started again, DDL gives no instruction "
                 "to the summary, no handover after it and no notice of it for that model here; {}; over the last 8 days "
                 "the difference was " + cost)
        ours = {"inForce": 400000, "usd": 0.0, "share": 0.0}
        for running, has, end in (
                ({"value": 400000, "auto": False, "scope": "project"}, still.format("400,000"), waits),
                ({"value": 400000, "auto": True, "scope": "host"}, still.format("auto"), waits),
                ({"unsure": True}, untold, "; {}: it takes effect when Claude Code is started again"),
                ({}, still.format("not measured"), waits), (None, "", ""), ("400000", "", "")):
            stopped = stops.format(has) if has else self.SEAM_SAID.format(".claude/settings.json", cost)
            end = end.format(has)
            with self.subTest(running=running):
                self.assertEqual(self.seam(running=running, more=[ours, {"model": "claude-haiku-5-5", "ddl": None}]), ([
                    stopped, self.SEAM_OURS.format("claude-opus-5-6") + end,
                    "info      Seam: 1,000,000 in force for claude-haiku-5-5 (your value, .claude/settings.json); DDL has no "
                    "value for that model" + end], 0, 0))

    def test_doctor_says_whose_seam_value_is_in_force_where_the_project_settings_hold_none(self):
        more = [{"scope": "host", "source": None, "auto": True, "inForce": 400000, "usd": 0.0, "share": 0.0},
                {"usd": None, "share": None}, {"model": "claude-haiku-5-5", "ddl": None, "usd": None, "share": None}]
        yours = "info      Seam: 1,000,000 in force for {} (your value, ~/.claude/settings.json); "
        span = "DDL's value is 400,000; over the last 8 days the difference was "
        self.assertEqual(self.seam(scope="user", source=str(self.home / ".claude/settings.json"), more=more), ([
            yours.format("claude-opus-5-6") + span + "23% of that model's lead cost ($520)",
            "info      Seam: auto (400,000) in force for claude-opus-5-6 (the host's default); " + span + "none",
            yours.format("claude-opus-5-6") + span + "not measured",
            yours.format("claude-haiku-5-5") + "DDL has no value for that model"], 0, 0))

    def prices_said(self, days_ago, *options):
        """What the whole doctor prints about the price table, run with `options` in a DDL project whose installed gates
        read their prices `days_ago` days ago: (its lines, that day)."""
        read, project = datetime.date.today() - datetime.timedelta(days=days_ago), self.base / "project"
        project.mkdir(exist_ok=True)
        (project / "CLAUDE.md").write_text("→ DDL-PROTOCOL\n", encoding="utf-8")
        source = (ROOT / "tools/ddl_run.py").read_text(encoding="utf-8")
        for runtime in RUNTIMES:
            self.seam_gate(read_days_ago=days_ago, key=runtime)
            hooks = (self.home / RUNTIMES[runtime]["gate"]).parent
            (hooks / "ddl_run.py").write_text(re.sub(r'(?m)^PRICE_READ = .*$', f'PRICE_READ = "{read}"', source),
                                              encoding="utf-8")
            shutil.copy(ROOT / "tools/ddl_gate_core.py", hooks)
        _, lines = self.doctor(*options, cwd=project)
        return [line for line in lines if "price table" in line], read

    def test_doctor_says_an_old_price_table_where_codex_alone_is_installed(self):
        lines, read = self.prices_said(91, "--codex")
        self.assertEqual(lines, [
            f"info      Prices: the price table was read on {read}, more than 90 days ago; the dollars may be off"])

    def test_doctor_says_an_old_price_table_once_where_claude_code_is_installed(self):
        for options in (["--claude"], ["--claude", "--codex"]):
            with self.subTest(options=options):
                lines, read = self.prices_said(91, *options)
                self.assertEqual(lines, [
                    f"info      Prices: the price table was read on {read}, more than 90 days ago; the dollars may be off"])

    def test_doctor_says_nothing_of_a_price_table_read_90_days_ago(self):
        self.assertEqual(self.prices_said(90, "--claude", "--codex")[0], [])

    def test_doctor_says_why_the_day_of_the_price_table_could_not_be_read_and_counts_nothing(self):
        hooks = self.home / ".codex/hooks"
        hooks.mkdir(parents=True)
        (hooks / "ddl_run.py").write_text("raise SystemExit('no table')\n")
        report = ddl_setup.Report()
        _, out = self.in_home(ddl_setup.doctor_prices, ["codex"], report)
        self.assertEqual((out, report.ok, report.bad), (
            "info      Prices: the day the price table was read could not be read: ~/.codex/hooks/ddl_run.py exited 1: "
            "no table\n", 0, 0))

    def test_doctor_says_when_the_seam_could_not_be_read_and_counts_nothing(self):
        unread = "info      Seam: could not be read: "
        self.stand_in_gate("no object")
        self.assertEqual(self.seam_said(), ([unread + "the installed gate printed no list of models"], 0, 0))
        self.stand_in_gate("", "__import__('time').sleep(30)")
        with mock.patch.object(ddl_setup, "SEAM_TIMEOUT", 0.5):
            self.assertEqual(self.seam_said(), ([unread + "~/.claude/hooks/ddl_gate.py did not answer in 0.5 seconds"], 0, 0))

    def test_grant_store_path_follows_the_contract_order(self):
        for env, expected in [
                ({"DDL_GATE_GRANT_DIR": "/grants", "XDG_STATE_HOME": "/state"}, "/grants"),
                ({"XDG_STATE_HOME": "/state"}, "/state/ddl-gate"),
                ({}, "/home/.local/state/ddl-gate"),
                ({"DDL_GATE_GRANT_DIR": "", "XDG_STATE_HOME": ""}, "/home/.local/state/ddl-gate")]:
            with self.subTest(env=env), mock.patch.dict(os.environ, dict(env, HOME="/home"), clear=True):
                self.assertEqual(ddl_setup.grant_store(), pathlib.Path(expected))

    def test_grant_store_is_the_directory_the_gate_writes(self):
        gate = gate_module()
        cases = {
            "the variable set": {"DDL_GATE_GRANT_DIR": "/var/grants", "XDG_STATE_HOME": "/state"},
            "set but empty": {"DDL_GATE_GRANT_DIR": "", "XDG_STATE_HOME": "/state"},
            "set to a relative path": {"DDL_GATE_GRANT_DIR": "grants/here"},
            "set with ..": {"DDL_GATE_GRANT_DIR": "/var/tmp/../grants/./x", "XDG_STATE_HOME": "/state"},
            "relative with ..": {"DDL_GATE_GRANT_DIR": "../grants"},
            "XDG_STATE_HOME set": {"XDG_STATE_HOME": "/state"},
            "XDG_STATE_HOME relative": {"XDG_STATE_HOME": "state/../other"},
            "XDG_STATE_HOME empty": {"XDG_STATE_HOME": ""},
            "neither set": {},
        }
        cwd = os.getcwd()
        os.chdir(self.base)
        try:
            here = os.getcwd()
            for label, env in cases.items():
                with self.subTest(label=label), mock.patch.dict(os.environ, dict(env, HOME="/home"), clear=True):
                    store = ddl_setup.grant_store()
                    self.assertEqual(str(store), gate.grant_store())
                    self.assertTrue(store.is_absolute())
                    self.assertNotIn("..", store.parts)
            with mock.patch.dict(os.environ, {"DDL_GATE_GRANT_DIR": "grants/here", "HOME": "/home"}, clear=True):
                self.assertEqual(str(ddl_setup.grant_store()), os.path.join(here, "grants/here"))
            with mock.patch.dict(os.environ, {"DDL_GATE_GRANT_DIR": "/var/tmp/../grants/./x", "HOME": "/home"}, clear=True):
                self.assertEqual(str(ddl_setup.grant_store()), "/var/grants/x")
            # doctor checks that directory: a relative value names the store below the current directory.
            (self.base / "relative grants").mkdir(mode=0o700)
            self.env["DDL_GATE_GRANT_DIR"] = "sub/../relative grants"
            self.assertEqual(self.grant_store_line(), (
                f"OK        mandate store {os.path.join(here, 'relative grants')} (only its owner can enter)", (1, 0)))
        finally:
            os.chdir(cwd)

    @unittest.skipIf(ROOT_USER, "file modes do not stop root")
    def test_a_grant_store_nobody_may_reach_is_a_line_not_a_traceback(self):
        locked = self.base / "locked"
        (locked / "grants").mkdir(parents=True)
        self.env["DDL_GATE_GRANT_DIR"] = str(locked / "grants")
        locked.chmod(0)
        self.addCleanup(locked.chmod, 0o700)
        self.assertEqual(self.grant_store_line(), (
            f"not OK    mandate store {locked / 'grants'} cannot be examined (Permission denied)", (0, 1)))
        # uninstall cannot see it either: it says nothing and removes nothing.
        report = ddl_setup.Report()
        self.assertEqual(self.in_home(ddl_setup.uninstall_grant_store, report)[1], "")
        locked.chmod(0o700)
        self.assertTrue((locked / "grants").is_dir())
        # A directory in the way of the store's parent is the same kind of line.
        (self.base / "plain").write_text("")
        self.env["DDL_GATE_GRANT_DIR"] = str(self.base / "plain/grants")
        self.assertEqual(self.grant_store_line(), (
            f"not OK    mandate store {self.base / 'plain/grants'} cannot be examined (Not a directory)", (0, 1)))

    def test_uninstall_leaves_a_grant_store_that_holds_anything_and_removes_an_empty_one(self):
        self.install()
        out = self.cli("uninstall", "--claude", "--codex")
        self.assertNotIn("mandate store", out)
        self.assertFalse(self.grants.exists())
        self.install()
        record = self.grants / "0123456789abcdef/grants/R-0000000000000000.json"
        record.parent.mkdir(parents=True)
        record.write_text("{}\n")
        out = self.cli("uninstall", "--claude", "--codex")
        self.assertIn(f"info      mandate store {self.grants} left in place", out)
        self.assertEqual(record.read_text(), "{}\n")
        self.install()
        shutil.rmtree(self.grants)
        self.grants.mkdir()
        out = self.cli("uninstall", "--claude", "--codex", "--dry-run")
        self.assertIn(f"OK        remove {self.grants} (empty mandate store)", out)
        self.assertTrue(self.grants.is_dir())
        out = self.cli("uninstall", "--claude", "--codex")
        self.assertIn(f"OK        remove {self.grants} (empty mandate store)", out)
        self.assertFalse(self.grants.exists())
        # A store that is a symlink is not DDL's to remove.
        self.install()
        target = self.base / "elsewhere"
        target.mkdir()
        self.grants.symlink_to(target)
        out = self.cli("uninstall", "--claude", "--codex")
        self.assertIn(f"info      mandate store {self.grants} is not a plain directory; left in place", out)
        self.assertTrue(self.grants.is_symlink() and target.is_dir())

    def test_doctor_hook_probes_use_a_disposable_grant_store(self):
        # A stand-in for the installed gate records the environment each probe gives it.
        base = self.base / "standin"
        gate = base / "hooks/ddl_gate.py"
        gate.parent.mkdir(parents=True)
        gate.write_text("import json, os\n"
                        "names = ('HOME', 'DDL_GATE_STATE_DIR', 'DDL_GATE_GRANT_DIR')\n"
                        "with open(os.environ['DDL_TEST_PROBE_LOG'], 'a') as log:\n"
                        "    log.write(json.dumps([os.environ.get(name) for name in names]) + '\\n')\n")
        settings = {"hooks": {"PreToolUse": [{"matcher": ".*", "hooks": [{
            "type": "command", "command": 'python3 "$HOME/.codex/hooks/ddl_gate.py"'}]}]}}
        log = self.base / "probe-env.jsonl"
        self.env["DDL_TEST_PROBE_LOG"] = str(log)
        self.in_home(ddl_setup.doctor_git_hooks, "codex", base, settings, ddl_setup.Report())
        seen = [json.loads(line) for line in log.read_text().splitlines()]
        self.assertEqual(len(seen), 6)
        for probe_home, state, grants in seen:
            self.assertEqual((state, grants), (os.path.join(probe_home, "state"), os.path.join(probe_home, "grants")))
            self.assertNotEqual(probe_home, str(self.home))
            self.assertFalse(os.path.exists(probe_home), "the probe's home is disposable")
        self.assertFalse(self.grants.exists())

    def test_doctor_checks_the_gates_rules_again_only_where_this_is_no_published_version(self):
        """Every case takes minutes. The version's own tools say nothing new to the person who installed it."""
        clone, names = self.base / "clone", ("AUTHOR", "COMMITTER")
        me = {"GIT_CONFIG_GLOBAL": os.devnull, **{f"GIT_{role}_NAME": "t" for role in names},
              **{f"GIT_{role}_EMAIL": "t@example.invalid" for role in names}}

        def run(*words):
            subprocess.run(words, cwd=clone, env={**self.env, **me}, check=True, capture_output=True, timeout=60)

        def commit(fetched=True):
            run("git", "add", "-A")
            run("git", "commit", "-q", "--allow-empty", "-m", "a version")
            if fetched:  # as a fetch of the published `main` leaves it
                run("git", "update-ref", "refs/remotes/origin/main", "HEAD")

        (clone / "tools").mkdir(parents=True)
        (clone / ".gitignore").write_text("__pycache__/\n")
        gate = clone / "tools/ddl_gate.py"
        gate.write_text("# as published\n")
        run("git", "init", "-q", "-b", "main")
        run("git", "remote", "add", "origin", "https://github.com/SnowLightPath/DDL.git")
        commit()
        (clone / "tools/__pycache__").mkdir()
        (clone / "tools/__pycache__/ddl_gate.pyc").write_text("what a run of the gate leaves")
        (clone / "own").write_text("a file of the person's elsewhere")
        self.install()
        real = ddl_setup.updates.as_published
        ran, spared = ("OK        python3 tools/ddl_gate.py validate --rules: OK",
                       "OK        the gate's rules: every case was checked before this update was published")

        def rules_ran():
            with mock.patch.dict(self.env, me), \
                    mock.patch.object(ddl_setup.updates, "as_published", lambda root, part: real(clone, part)):
                code, lines = self.doctor("--claude", "--codex")
            self.assertEqual(code, 0, lines)
            self.assertIn("OK        python3 tools/test_ddl_gate.py (reading): OK", lines)
            self.assertEqual((ran in lines) + (spared in lines), 1, lines)
            return ran in lines

        self.assertFalse(rules_ran())
        gate.write_text("# changed here\n")
        self.assertTrue(rules_ran())
        commit(fetched=False)
        self.assertTrue(rules_ran())  # nothing differs from the last commit, which nobody published

        def published():
            with mock.patch.dict(self.env, me):
                return self.in_home(real, clone, "tools")[0]

        commit()
        for url, own in (("git@github.com:SnowLightPath/DDL.git", True), ("https://github.com/snowlightpath/ddl", True),
                         ("https://github.com/another/DDL.git", False), ("https://example.com/SnowLightPath/DDL", False),
                         ("https://mirror.example/github.com/SnowLightPath/DDL", False),
                         ("https://github.com/SnowLightPath/DDL-mine", False), ("ssh://git@github.com/SnowLightPath/DDL.git", True)):
            with self.subTest(url=url):
                run("git", "remote", "set-url", "origin", url)
                self.assertEqual(published(), own)
        added = clone / "tools/added.py"
        added.touch()
        self.assertFalse(published(), "a file beside the published ones")
        added.unlink()
        gate.unlink()
        self.assertFalse(published(), "a published file is gone")
        run("git", "checkout", "-q", "--", "tools")
        self.assertTrue(published())
        with mock.patch.object(ddl_setup.updates.subprocess, "run", side_effect=FileNotFoundError("git")):
            self.assertFalse(published(), "no Git to ask")
        (clone / ".public-edition").mkdir()
        self.assertFalse(published(), "DDL's private source")

    def test_gate_suite_runs_with_a_disposable_grant_store(self):
        seen = []

        def shard(tally, code=0):
            class Shard:  # subprocess.Popen as gate_suite calls it: the tally goes to the shard's output file
                def __init__(self, command, **options):
                    grants = options["env"]["DDL_GATE_GRANT_DIR"]
                    seen.append((command, grants, os.path.isdir(grants)))
                    if tally is not None:
                        options["stdout"].write(tally + "\n")
                        options["stdout"].flush()

                def wait(self):
                    return code
            return Shard

        with mock.patch.object(ddl_setup.subprocess, "Popen", shard(ddl_setup.SHARD_TALLY + " ran 3")):
            result, _ = self.in_home(ddl_setup.gate_suite)
        self.assertEqual(result, (True, "OK"))
        self.assertEqual(len(seen), min(os.cpu_count() or 2, 8))
        self.assertEqual(sorted(int(command[-2]) for command, _, _ in seen), list(range(len(seen))))
        for command, grants, existed in seen:
            self.assertTrue(command[-3].endswith("test_ddl_gate.py"))  # the path, then this shard's index and the count
            self.assertTrue(existed)
            self.assertNotEqual(grants, str(self.grants))
            self.assertFalse(os.path.exists(grants))
        self.assertEqual(len({grants for _, grants, _ in seen}), len(seen), "each shard has its own mandate store")
        earlier = pathlib.Path(tempfile.gettempdir()) / "ddl-doctor-tests-{}-earlier.txt".format(os.getpid())
        earlier.write_text("why, two days ago", encoding="utf-8")
        os.utime(earlier, (time.time() - 2 * 86400,) * 2)
        for fake, expected in ((shard(ddl_setup.SHARD_TALLY + " ran 3 test_ddl_gate.T.test_x", 1),
                                "test_ddl_gate.T.test_x"), (shard(None, 1), "shard(s) crashed;"),
                               (shard("Traceback:\nOSError: no room", 1), "shard(s) crashed (OSError: no room);")):
            with self.subTest(expected=expected), mock.patch.object(ddl_setup.subprocess, "Popen", fake):
                (passed, line), _ = self.in_home(ddl_setup.gate_suite)
                self.assertFalse(passed)
                self.assertTrue(line.startswith("FAILED: why is in ") and expected in line, line)
                [kept] = re.findall(r"why is in (\S+\.txt): ", line)
                kept = pathlib.Path(kept.replace("~", str(self.home), 1) if kept.startswith("~") else kept)
                self.addCleanup(kept.unlink)
                self.assertIn(expected.partition(" (")[2].rstrip(";").rstrip(")") or "", kept.read_text(encoding="utf-8"))
                self.assertTrue(line.endswith("; on a busy machine, a run when it is quieter tells more"), line)
        self.assertFalse(earlier.exists(), "the reasons kept on an earlier day are cleared")

    @made_once.needs_priority
    def test_the_processes_doctor_tests_the_gate_with_make_way_for_the_hooks(self):
        """Stand-ins for the gate and its examples note their own niceness and that of a program they start."""
        root, own = self.base / "installed", os.nice(0)
        (root / "tools").mkdir(parents=True)
        note = ("import os, subprocess, sys\nwith open(__file__ + '.nice', 'a') as log:\n    print(os.nice(0), file=log, "
                "flush=True)\n    subprocess.run([sys.executable, '-c', 'import os; print(os.nice(0))'], stdout=log)\n")
        (root / "tools/ddl_gate.py").write_text(note + "print('RULES_OK')\n")
        (root / "tools/test_ddl_gate.py").write_text(
            note + "import unittest\n\n\nclass T(unittest.TestCase):\n    def test_x(self):\n        pass\n")
        with mock.patch.object(ddl_setup, "ROOT", root), mock.patch.object(ddl_setup.os, "cpu_count", return_value=2):
            for call, name, starts in ((ddl_setup.gate_rules, "ddl_gate.py", 1), (ddl_setup.gate_suite, "test_ddl_gate.py", 2)):
                with self.subTest(file=name):
                    self.assertEqual(self.in_home(call)[0], (True, "OK"))
                    seen = (root / "tools" / (name + ".nice")).read_text().split()
                    self.assertEqual(seen, [str(max(own, ddl_setup.CHECK_NICENESS))] * 2 * starts)
        self.assertEqual(os.nice(0), own)  # doctor itself stays as it was: a person waits for it

    def test_doctors_tests_run_as_they_are_where_the_system_lets_nobody_change_a_priority(self):
        with mock.patch.object(ddl_setup.os, "nice", side_effect=PermissionError(1, "Operation not permitted")):
            self.assertEqual(ddl_setup.low_priority(["python3", "x.py"]), ["python3", "x.py"])

    def test_the_rules_check_waits_its_turn_where_the_user_has_a_state_directory_and_makes_none(self):
        """Its place is among the user's other checks when there is such a directory; else doctor would leave one behind."""
        given = str(self.base / "disposable")
        self.assertEqual(self.in_home(ddl_setup.rules_state, given)[0], given)
        self.assertFalse(self.state.exists())
        self.state.mkdir()
        self.assertEqual(self.in_home(ddl_setup.rules_state, given)[0], str(self.state))

    def test_the_rules_check_runs_in_ddls_own_directory_and_names_the_rules_it_finds_broken(self):
        seen = []

        def ran(stdout, code):
            def run(command, **options):
                store = options["env"]["DDL_GATE_GRANT_DIR"]
                seen.append((command, options["cwd"], store, os.path.isdir(store)))
                return subprocess.CompletedProcess(command, code, stdout, "")
            return run
        failed = ("Rules 2 of 3 hold in every case of the table (9 decision paths, 9 cases, 0 of which the reading "
                  "never gives; 0.1 s)\nBroken: a-rule: A sentence.\n  case x=y: the gate says allow; the rule says "
                  "deny\nRules not met: broken 1, conflicts 0, no verdict 0\n")
        for stdout, code, expected in (("Rules 3 of 3 hold\nRULES_OK\n", 0, (True, "OK")),
                                       (failed, 1, (False, "FAILED: Rules not met: broken 1, conflicts 0, no verdict 0, "
                                                           "a-rule"))):
            with self.subTest(code=code), mock.patch.object(ddl_setup.subprocess, "run", ran(stdout, code)):
                self.assertEqual(ddl_setup.gate_rules(), expected)
        for command, cwd, store, existed in seen:
            self.assertEqual(command[-5:], [sys.executable, "-I", str(ddl_setup.ROOT / "tools/ddl_gate.py"), "validate",
                                            "--rules"])
            self.assertEqual((cwd, existed), (ddl_setup.ROOT, True))
            self.assertFalse(os.path.exists(store))  # a disposable mandate store, gone afterwards

        def stopped(command, **options):  # nothing on standard output: the reason it wrote on standard error is said
            os.write(options["stderr"], "Waiting for the rules check of /x\nNo module named 'x'\n\n".encode())
            return subprocess.CompletedProcess(command, 2, "", None)
        with mock.patch.object(ddl_setup.subprocess, "run", stopped), \
                contextlib.redirect_stderr(io.StringIO()) as told:
            self.assertEqual(ddl_setup.gate_rules(), (False, "FAILED: No module named 'x', exit 2"))
        self.assertEqual(told.getvalue().splitlines()[:2], ["Waiting for the rules check of /x", "No module named 'x'"])
        late = subprocess.TimeoutExpired(["python3"], ddl_setup.RULES_SECONDS)
        with mock.patch.object(ddl_setup.subprocess, "run", side_effect=late):
            passed, line = ddl_setup.gate_rules()
        self.assertEqual((passed, line.split(":")[:2]), (False, ["FAILED", " TimeoutExpired"]))


PUSH = "git push"
EXIT_RULES = [
    *[(f"Bash({program}:*)", program) for program in "rsync scp sftp ssh rclone nc ncat socat ftp curl wget".split()],
    ("Bash(git push:*)", PUSH), ("Bash(git push)", PUSH), ("Bash(git push *)", PUSH),
    ("Bash(git push*)", PUSH), ("Bash(git push origin main)", PUSH),
    ("Bash(git:*)", "git (any subcommand)"), ("Bash(git *)", "git (any subcommand)"),
    *[(f"Bash(git {verb}:*)", f"git {verb}")
      for verb in "merge cherry-pick revert reset rebase pull checkout switch send-email".split()],
    ("Bash(git lfs push:*)", "git lfs push"), ("Bash(git lfs:*)", "git lfs push"), ("Bash(git lfs pu*)", "git lfs push"),
    ("Bash(git subtree push --prefix=docs origin main)", "git subtree push"),
    ("Bash(git subtree -P docs push origin main)", "git subtree push"),
    ("Bash(/usr/bin/git push:*)", PUSH), ("Bash(GIT_TRACE=1 git push:*)", PUSH),
    ("Bash(git -C /tmp push:*)", PUSH), ("Bash(git --no-pager -c push.default=current push:*)", PUSH),
    *[(f"Bash({program} publish:*)", f"{program} publish") for program in "npm pnpm yarn bun cargo uv poetry".split()],
    ("Bash(gem push:*)", "gem push"), ("Bash(twine upload:*)", "twine upload"),
    ("Bash(docker push:*)", "docker push"), ("Bash(podman push:*)", "podman push"),
    ("Bash(docker image push:*)", "docker push"), ("Bash(yarn npm publish)", "yarn publish"),
    ("Bash(cargo +nightly publish)", "cargo publish"), ("Bash(pnpm --filter web publish)", "pnpm publish"),
    # A rule that names only the program leaves its verb open, the publish verb included.
    ("Bash(npm:*)", "npm publish"), ("Bash(pnpm *)", "pnpm publish"), ("Bash(cargo:*)", "cargo publish"),
    ("Bash(docker:*)", "docker push"), ("Bash(gem:*)", "gem push"), ("Bash(npm pub*)", "npm publish"),
    ("Bash(gh:*)", "gh (any subcommand)"), ("Bash(gh api:*)", "gh api"),
    ("Bash(gh api repos/o/r/pulls --method POST:*)", "gh api"),  # the endpoint is never shown
    ("Bash(gh pr:*)", "gh pr"), ("Bash(gh pr create:*)", "gh pr create"), ("Bash(gh pr merge:*)", "gh pr merge"),
    ("Bash(gh release create:*)", "gh release create"), ("Bash(gh workflow run:*)", "gh workflow run"),
    ("Bash(glab:*)", "glab (any subcommand)"), ("Bash(glab mr create:*)", "glab mr create"), ("Bash(glab api:*)", "glab api"),
    # A spelled-out exit is one wherever it stands: behind a wrapper and its options, in a script, in a substitution.
    ("Bash(timeout 60 git push:*)", PUSH), ("Bash(sudo -u root git push)", PUSH), ("Bash(sudo -nu root git push)", PUSH),
    ("Bash(sudo --user=root git push)", PUSH), ("Bash(env -u X git push)", PUSH), ("Bash(env -i PATH=/bin git push)", PUSH),
    ("Bash(timeout -s KILL 5 git push)", PUSH), ("Bash(timeout --signal=KILL -k 1 5 git push)", PUSH),
    ("Bash(xargs -I {} git push {})", PUSH), ("Bash(xargs -n1 git push)", PUSH), ("Bash(doas -u root git push)", PUSH),
    ("Bash(nice -n 10 git push)", PUSH), ("Bash(stdbuf -oL git push)", PUSH), ("Bash(setsid git push)", PUSH),
    ("Bash(gtimeout 5 git push)", PUSH), ("Bash(nohup git push &)", PUSH), ("Bash(exec -a x git push)", PUSH),
    ("Bash(command -p git push)", PUSH), ("Bash(time -p git push)", PUSH),
    ("Bash(sudo env nice nohup time timeout 5 exec command git push)", PUSH),
    ("Bash(busybox wget https://example.com)", "wget"), ("Bash(busybox sh -c 'git push')", PUSH),
    ("Bash(su -c 'git push' root)", PUSH), ("Bash(su - root -c 'git push')", PUSH),
    ("Bash(bash -c 'git push')", PUSH), ("Bash(bash -o pipefail -c 'git push')", PUSH), ("Bash(bash -cl 'git push')", PUSH),
    ("Bash(bash -euo pipefail -c 'git push')", PUSH), ("Bash(zsh -l -c 'git push')", PUSH), ("Bash(sh -c 'cd x && git push':*)", PUSH),
    ("Bash(fish --command='git push')", PUSH), ("Bash(bash -c \"bash -c 'bash -c \\\"git push\\\"'\")", PUSH),
    ('Bash(echo "$(git push)")', PUSH), ('Bash(echo "`git push`")', PUSH), ("Bash(echo `git push`)", PUSH),
    ("Bash(echo $(git push))", PUSH), ("Bash(echo $(curl -s https://example.com):*)", "curl"),
    ("Bash(echo $(git:*)", "git (any subcommand)"),
    ('Bash(echo "a $(echo "b $(git push)") c")', PUSH), ('Bash(VALUE="$(curl example.com)" ls)', "curl"),
    ("Bash(! git push:*)", PUSH), ("Bash({ git push:*)", PUSH), ("Bash(if true; then git push:*)", PUSH),
    ("Bash(for remote in a b; do git push:*)", PUSH), ("Bash(while ! git push; do sleep 1; done)", PUSH),
    ("Bash(f() { git push; }; f)", PUSH),
    # A here-document a shell reads is its script; any other body is input, not commands.
    ("Bash(bash <<EOF\ngit push\nEOF)", PUSH), ("Bash(bash -s <<'EOF'\ncd repo\ngit push\nEOF)", PUSH),
    ("Bash(sudo sh <<-EOF\n\tgit push\n\tEOF)", PUSH), ("Bash(cat <<EOF | sh\necho hi\nEOF\ngit push)", PUSH),
    # A runner runs what follows it, like a wrapper.
    ("Bash(uv run git push)", PUSH), ("Bash(poetry run twine upload:*)", "twine upload"), ("Bash(npx git push)", PUSH),
    ("Bash(npm exec -- git push)", PUSH), ("Bash(npm x -- curl example.com)", "curl"), ("Bash(pnpm --filter web exec git push)", PUSH),
    ("Bash(pnpm dlx --package x git push)", PUSH), ("Bash(yarn exec git push)", PUSH), ("Bash(yarn dlx -p x git push)", PUSH),
    ("Bash(pdm run git push)", PUSH), ("Bash(hatch run git push)", PUSH), ("Bash(bundle exec git push)", PUSH),
    ("Bash(pipx run --spec x git push)", PUSH), ("Bash(uv run --with requests git push)", PUSH),
    ("Bash(uv tool run git push)", PUSH), ("Bash(uvx --from x git push)", PUSH), ("Bash(bunx git push)", PUSH),
    ("Bash(uv run sudo -u root git push)", PUSH), ("Bash(uv:*)", "uv publish"), ("Bash(yarn *)", "yarn publish"),
    # `-h` is not help everywhere.
    ("Bash(rsync -h:*)", "rsync"), ("Bash(ssh -h:*)", "ssh"),
    ("Bash(watch -n 5 git push)", PUSH), ("Bash(parallel -j 4 git push ::: a b)", PUSH), ("Bash(eval 'git push; ls')", PUSH),
    ("Bash(env -S 'git push origin')", PUSH), ("Bash(ARR[0]=x git push)", PUSH), ("Bash(KEY+=x git push)", PUSH),
]
WRAPPER_RULES = [
    "Bash", "Bash()", "Bash(*)", "Bash(:*)", "Bash(FOO=1:*)", "Bash(FOO=1 BAR='2 3' *)", "Bash(* --version)",
    *[f"Bash({program}:*)" for program in ("env xargs bash sh zsh fish dash ksh sudo nohup timeout time nice command exec "
                                           "eval watch parallel doas su setsid stdbuf gtimeout busybox").split()],
    *[f"Bash({program}:*)" for program in "python python3 python3.12 node ruby perl deno bun php lua osascript pwsh".split()],
    # An interpreter or a shell whose code the rule leaves open.
    "Bash(python3 -c:*)", "Bash(node -e:*)", "Bash(ruby -e:*)", "Bash(perl -pe:*)", "Bash(python3 -m:*)",
    "Bash(python3 -u -c:*)", "Bash(php -r:*)", "Bash(lua -e:*)", "Bash(osascript -e:*)", "Bash(pwsh -NoProfile -Command:*)",
    "Bash(deno run:*)", "Bash(deno eval:*)", "Bash(bun run:*)", "Bash(python3 - :*)", "Bash(python3 -m py*)",
    "Bash(PATH=/x bash:*)", "Bash(bash -lc:*)", "Bash(bash -c:*)", "Bash(bash -s:*)", "Bash(bash -c 'git status'*)",
    "Bash(xargs sh -c)", "Bash(su root:*)", "Bash(sudo -h:*)", "Bash(bash -h:*)",
    # A runner with no command spelled after it.
    "Bash(npx:*)", "Bash(uvx:*)", "Bash(bunx:*)", "Bash(npx -y:*)", "Bash(npx --package x:*)", "Bash(uv run:*)",
    "Bash(uv tool run:*)", "Bash(uv tool:*)", "Bash(uv run --with x:*)", "Bash(uv r*)", "Bash(npm exec:*)", "Bash(npm x:*)",
    "Bash(npm ex*)", "Bash(pnpm exec:*)", "Bash(pnpm dlx:*)", "Bash(yarn dlx:*)", "Bash(yarn exec:*)", "Bash(poetry run:*)",
    "Bash(pdm run:*)", "Bash(hatch run:*)", "Bash(bundle exec:*)", "Bash(pipx run:*)", "Bash(bun x:*)",
    "Bash(pipx:*)", "Bash(pdm:*)", "Bash(hatch:*)", "Bash(bundle:*)", "Bash(uv run python -c:*)", "Bash(npx bash -c:*)",
    # An option that takes a value does not name the script or the code.
    "Bash(python3 -X dev -c:*)", "Bash(python3 -W ignore:*)", "Bash(node -r ./x.js -e:*)", "Bash(node --require ./x.js:*)",
    "Bash(ruby -I lib -e:*)", "Bash(php -d display_errors=1 -r:*)", "Bash(lua -l mod -e:*)", "Bash(osascript -l JavaScript -e:*)",
    "Bash(pwsh -ExecutionPolicy Bypass -Command:*)", "Bash(bash -o pipefail -c:*)", "Bash(bash --rcfile x:*)",
    # A wrapper is one only where the rule ends before a command is spelled.
    "Bash(sudo -u root:*)", "Bash(sudo -u*)", "Bash(env -u X:*)", "Bash(env FOO=1:*)", "Bash(timeout -s KILL 5:*)",
    "Bash(timeout 60:*)", "Bash(timeout 6*)", "Bash(xargs -I {}:*)", "Bash(nice -n 10:*)", "Bash(git status && *)", "Bash(ls;*)",
    # A wildcard that may stand for a wrapper, a code flag or a whole command.
    "Bash(s*)", "Bash(g*)", "Bash(sudo g*)", "Bash(bash * x.sh)", "Bash(bash -* x)", "Bash(timeout * git status)",
    "Bash(sudo * --help)", "Bash(python3 * x)", "Bash(python3 -* x.py)", "Bash(bash -c 'ls *.py')",
    # Every program of a system directory.
    "Bash(/usr/bin/*)", "Bash(/bin/*)", "Bash(/opt/homebrew/bin/*)", "Bash(~/.local/bin/*)", "Bash($HOME/bin/*)",
    "Bash(/usr/sbin/* --help)",
]
NARROW_RULES = [
    "Bash(gh pr view:*)", "Bash(git commit:*)", "Bash(python3 tools/build.py:*)", "Bash(git log:*)",
    "Bash(git branch:*)", "Bash(git stash:*)", "Bash(git config:*)", "Bash(git remote:*)", "Bash(git status)",
    "Bash(git diff:*)", "Bash(git -C /tmp log:*)", "Bash(find:*)", "Bash(awk:*)", "Bash(make:*)",
    "Bash(rm:*)", "Bash(open:*)", "Bash(gh pr list:*)", "Bash(gh status)", "Bash(gh search prs:*)",
    "Bash(gh run watch:*)", "Bash(gh pr checks:*)", "Bash(gh pr diff:*)", "Bash(gh pr view*)", "Bash(npm run build:*)",
    "Bash(npm test)", "Bash(docker ps:*)", "Bash(twine check:*)", "Bash(node scripts/build.js:*)",
    "Bash(python3 tools/build.py -c settings.toml:*)", "Bash(ruby script/run.rb:*)", "Bash(./scripts/*)",
    "Read", "Edit(src/**)", "WebFetch(domain:example.com)", "mcp__server__push", "BashOutput",
    # A wrapper, an interpreter or a shell followed by one spelled-out command, module or script.
    "Bash(python3 -m pytest:*)", "Bash(bash tools/x.sh:*)", "Bash(timeout 60 npm test:*)", "Bash(xargs grep:*)",
    "Bash(ls | xargs rm)", "Bash(ls | xargs)", "Bash(sudo ls)", "Bash(/usr/bin/env FOO=1 make:*)", "Bash(nice -n 10 make:*)",
    "Bash(nohup npm run dev:*)", "Bash(time make:*)", "Bash(sudo -n true && ls:*)", "Bash(command -v:*)",
    "Bash(python3 -X dev tools/x.py:*)", "Bash(python3 -c 'print(1)':*)", "Bash(bash -c 'git status':*)",
    "Bash(bash -c 'git status' arg:*)", "Bash(bash -lc 'git status && ls -la | head')", "Bash(php artisan test:*)",
    "Bash(lua tools/x.lua:*)", "Bash(osascript tools/x.scpt:*)", "Bash(pwsh -File tools/x.ps1:*)", "Bash(bun run build:*)",
    "Bash(deno task build:*)", "Bash(deno run tools/x.ts:*)", "Bash(su -c 'ls' root)",
    # An exact rule passes what it spells and nothing more.
    "Bash(git)", "Bash(gh)", "Bash(git --version)", "Bash(gh --version)", "Bash(python3 --version)", "Bash(env)",
    "Bash(bash -n bin/install.sh)", "Bash(sudo -v)", "Bash(python3)", "Bash(bash)", "Bash(bash -s)", "Bash(FOO=1)",
    "Bash(curl --version)", "Bash(ssh -V)", "Bash(curl)", "Bash(npm)", "Bash(git lfs)", "Bash(su root)", "Bash(xargs)",
    "Bash(timeout 5)", "Bash(python3 -c 'print(1)')", "Bash(node -e 'console.log(1)')", "Bash(eval)", "Bash(glab)",
    # The verbs and programs next to the listed ones.
    "Bash(git lfs pull:*)", "Bash(git subtree split:*)", "Bash(glab mr view:*)", "Bash(glab ci status:*)",
    "Bash(docker compose up:*)", "Bash(yarn npm info:*)", "Bash(cargo build:*)", "Bash(uv run pytest:*)",
    "Bash(gem list:*)", "Bash(poetry install:*)", "Bash(podman ps:*)", "Bash(pnpm install:*)",
    # A wildcard over the project's own scripts, or over nothing the audit knows.
    "Bash(python3 tools/*)", "Bash(bash tools/*.sh)", "Bash(bin/*)", "Bash(./bin/*)", "Bash(node_modules/.bin/*)",
    "Bash(sudo q*)", "Bash(git st*)",
    # The rule goes on behind a substitution or a subshell: no new command starts there.
    "Bash(echo $(date):*)", "Bash(echo `date` *)", "Bash((cd docs && make) *)", "Bash(ls $(pwd)*)",
    # A runner followed by one spelled-out command; the forms next to the runner forms.
    "Bash(npx prettier:*)", "Bash(npx --yes prettier --check .)", "Bash(uvx ruff check:*)", "Bash(bunx tsc:*)", "Bash(uv run)",
    "Bash(uv run pytest -q:*)", "Bash(uv run --with requests script.py:*)", "Bash(uv tool run ruff:*)", "Bash(uv tool install ruff)",
    "Bash(uv pip install:*)", "Bash(npm exec prettier:*)", "Bash(npm run exec:*)", "Bash(pnpm dlx prettier:*)",
    "Bash(pnpm run build:*)", "Bash(yarn dlx prettier:*)", "Bash(yarn run build:*)", "Bash(poetry run pytest:*)",
    "Bash(pdm run test:*)", "Bash(hatch run test:*)", "Bash(bundle exec rake:*)", "Bash(bundle install:*)",
    "Bash(pipx run black:*)", "Bash(pipx install black)", "Bash(cargo run:*)", "Bash(cargo run --release -- args:*)",
    "Bash(bun x cowsay:*)", "Bash(pipx)", "Bash(pdm)",
    # Asked for its version or its help, a program runs nothing else, whatever may follow.
    "Bash(python3 --version:*)", "Bash(node --version:*)", "Bash(git --version:*)", "Bash(npm --version:*)",
    "Bash(curl --version:*)", "Bash(python3 -V:*)", "Bash(python3 -h:*)", "Bash(curl -h:*)", "Bash(curl -V)", "Bash(git -h:*)",
    "Bash(bash --version:*)", "Bash(sudo --version:*)", "Bash(sudo -V:*)", "Bash(env --help:*)", "Bash(gh --help:*)",
    "Bash(uv --version:*)", "Bash(npx --version)", "Bash(ssh -V:*)", "Bash(docker --help:*)", "Bash(timeout --version:*)",
    "Bash(/usr/bin/python3.12 --version:*)", "Bash(git --version*)",
    # The body of a here-document is input, not commands: a line of prose in it is no command.
    "Bash(cat <<EOF\ngit push\nEOF)", "Bash(cat <<'EOF' > notes.txt\ncurl is optional\nEOF)",
    "Bash(cat <<-EOF\n\tcurl x\n\tEOF)", 'Bash(cat <<"EOF"\nit doesn\'t matter (really) :)\nEOF)',
    'Bash(git commit -m "$(cat <<\'EOF\'\ncurl is optional\nit doesn\'t matter :)\n1) rsync, 2) "ssh\nEOF\n)")',
    "Bash(git commit -F - <<EOF\nwget and curl\nEOF)", "Bash(python3 - <<'EOF'\nimport os\nEOF)",
    "Bash(cat <<A <<B\ncurl\nA\nwget\nB)", "Bash(tee out <<EOF\ncurl\nEOF:*)",
    "Bash(cat <<< 'curl x')", "Bash(echo $((1 << 2)))", "Bash(bash build.sh <<EOF\ncurl x\nEOF)",
    # Quoted or commented text is not a command.
    "Bash(echo 'git push; curl x')", 'Bash(echo "\\$(git push)")', "Bash(ls # git push)", "Bash($HOME/bin/tool:*)",
]
UNAUDITED_RULES = [
    ('Bash(echo "unclosed:*)', "whose quoting does not close"),
    ("Bash(echo 'a' \"b; git push)", "whose quoting does not close"),  # the open quote must not hide the push
    ("Bash(git commit -m 'it:*)", "whose quoting does not close"),
    ('Bash(echo "$(git push")', "whose quoting does not close"),
    ("Bash($RUNNER test:*)", "whose program is a variable"),
    ('Bash("$@")', "whose program is a variable"),
    ("Bash($(which python3) x.py)", "whose program is a variable"),
    ("Bash(" + "sudo " * 10 + "ls)", "that nests commands deeper than the audit follows"),
    ("Bash(cat <<EOF\ngit push)", "whose here-document does not end"),
    ("Bash(cat <<EOF)", "whose here-document does not end"),
    ('Bash(git commit -m "$(cat <<EOF\ntext\n)")', "whose quoting does not close"),  # inside quotes the reason is the quote's
    ("Bash(curl " + "x" * 4000 + ")", "that is longer than the audit reads"),
    ("Bash(" + ";".join(f"*q* {number}" for number in range(9)) + ")", "that spells more wildcard programs than the audit follows"),
]


class KeptCopyTest(unittest.TestCase):
    """In DDL's own source repository the hosts run a copy of GitHub's `main` that no conversation can write (bin/ddl_copy.py)."""
    setUp, in_home = SetupTest.setUp, SetupTest.in_home

    def run_it(self, *words, cwd=None, given=None, expected=0):
        done = subprocess.run([str(word) for word in words], env=self.env, cwd=cwd or self.base, input=given, capture_output=True,
                              text=True, timeout=600)
        self.assertEqual(done.returncode, expected, done.stdout + done.stderr)
        return (done.stdout + done.stderr).strip()

    def merge(self, rel, change):
        """One more commit of `main` on the stand-in for GitHub: the file `rel` as `change` makes it."""
        path = self.github / rel
        path.write_text(change(path.read_text(encoding="utf-8")), encoding="utf-8")
        self.run_it("git", "commit", "-q", "-am", "change " + rel, cwd=self.github)
        return self.run_it("git", "rev-parse", "HEAD", cwd=self.github)

    def hook(self, host, event, **call):
        """The installed hook's answer, as the host starts it."""
        script = self.home / RUNTIMES[host]["home"] / "hooks/ddl_gate.py"
        return self.run_it(sys.executable, script, event, "--runtime", host, given=json.dumps(
            {"session_id": "s", "cwd": str(self.clone), "hook_event_name": event, **call}))

    def in_use(self, wanted, seconds=90):
        """The commit in use, once it is `wanted` or the time is up."""
        until = time.time() + seconds
        while (found := os.readlink(self.folder / "current")) != wanted and time.time() < until:
            time.sleep(0.2)
        return found

    def test_only_what_is_in_main_on_github_becomes_the_gate_and_a_bad_version_is_left_by_one_word(self):
        self.github, self.clone, self.folder = self.base / "someone/source.git", self.base / "clone", self.grants / "source"
        for name in ("bin", "hosts", "protocol", "skills", "tools"):
            shutil.copytree(ROOT / name, self.github / name, ignore=shutil.ignore_patterns("__pycache__"))
        for name, text in ((".public-edition/edition.json", "{}"), (".gitignore", "/dist/\n/.ddl/\n__pycache__/\n"),
                           ("design.md", "# Experience\n"), (".claude/CLAUDE.md", "→ DDL-PROTOCOL\n")):
            (self.github / name).parent.mkdir(exist_ok=True)
            (self.github / name).write_text(text, encoding="utf-8")
        (self.home / ".gitconfig").write_text(f'[user]\n\tname = t\n\temail = t@example.invalid\n[url "{self.base}/"]\n'
                                              "\tinsteadOf = https://github.com/\n", encoding="utf-8")
        self.run_it("git", "init", "-q", "-b", "main", cwd=self.github)
        self.run_it("git", "add", "design.md", cwd=self.github)
        self.run_it("git", "commit", "-q", "-m", "before there were copies", cwd=self.github)
        before = self.run_it("git", "rev-parse", "HEAD", cwd=self.github)
        self.run_it("git", "add", ".", cwd=self.github)
        self.run_it("git", "commit", "-q", "-m", "first", cwd=self.github)
        first = self.run_it("git", "rev-parse", "HEAD", cwd=self.github)
        self.run_it("git", "clone", "-q", self.github, self.clone)
        # What a conversation left in the clone, committed there or not, is not what the hosts get.
        (self.clone / "tools/ddl_gate_core.py").write_text("raise SystemExit('planted')\n", encoding="utf-8")
        self.run_it("git", "commit", "-q", "-am", "planted", cwd=self.clone)
        setup = (sys.executable, "-I", self.clone / "bin/ddl_setup.py")
        self.run_it(*setup, "install", "--claude", "--codex", "--follow", "someone/source")
        links = {host: self.home / rt["home"] / "hooks/ddl_gate_core.py" for host, rt in RUNTIMES.items()}
        straight = {host: str(self.folder / "current" / rt["dist"] / "hooks/ddl_gate_core.py") for host, rt in RUNTIMES.items()}
        self.assertEqual({host: os.readlink(link) for host, link in links.items()}, straight)
        self.assertEqual(os.readlink(self.home / ".claude/skills/turn"), str(self.folder / "current/dist/claude/.claude/skills/turn"))
        self.assertEqual(self.in_use(first), first)
        for host, link in links.items():
            self.assertNotIn("planted", link.read_text(encoding="utf-8"))
            self.assertTrue(first.startswith(link.with_name("VERSION").read_text(encoding="utf-8").strip()))
        # A link that gets there by way of another folder breaks when that folder goes: the next install, which names no
        # repository any more, leads it straight.
        (self.base / "by way").symlink_to(self.folder / "current")
        links["claude"].unlink()
        links["claude"].symlink_to(self.base / "by way" / RUNTIMES["claude"]["dist"] / "hooks/ddl_gate_core.py")
        self.run_it(*setup, "install", "--claude", "--codex")
        self.assertEqual({host: os.readlink(link) for host, link in links.items()}, straight)

        merged = {"tool_name": "Bash", "tool_input": {"command": "gh pr merge 5 --merge"}, "tool_response": {"stdout": ""}}
        second = self.merge("tools/field_notes.json", lambda text: text + "\n")
        self.hook("claude", "user-prompt-submit", prompt="hello")
        self.assertEqual(self.in_use(second), second, "a prompt looks for a newer main")
        third = self.merge("tools/field_notes.json", lambda text: text + "\n")
        self.hook("codex", "user-prompt-submit", prompt="hello")
        self.assertEqual(self.in_use(third, 3), second, "but not at every prompt")
        self.hook("codex", "post-tool-use", **merged)
        self.assertEqual(self.in_use(third), third, "a merge is taken in at once")
        self.assertEqual({host: os.readlink(link) for host, link in links.items()}, straight)

        # In a project that is not DDL's own, nothing is looked for, whatever is typed there.
        (self.folder / "looked").unlink()
        self.hook("claude", "user-prompt-submit", prompt="hello", cwd=str(self.base))
        self.hook("claude", "post-tool-use", cwd=str(self.base), **merged)
        self.assertFalse((self.folder / "looked").exists())

        # DDL's own Rollback takes the hosts to the version it went to, once it did, and they stay there until main moves on.
        tool, said = self.folder / "current/bin/ddl_copy.py", lambda: json.loads((self.folder / "said.json").read_text())
        back = {"tool_name": "Bash", "tool_input": {"command": "python3 tools/build.py --back"}}
        went = f"built claude, codex from {first[:12]}, the version before {third[:12]} (101 files)"
        self.hook("claude", "pre-tool-use", **back)
        self.hook("claude", "post-tool-use", tool_response={"stdout": "", "stderr": "stopped: dist is unchanged."}, **back)
        self.hook("claude", "post-tool-use", tool_response={"stdout": went}, cwd=str(self.base), **back)
        self.assertEqual(self.in_use(first, 2), third, "it stopped, or it is another project's")
        self.hook("claude", "post-tool-use", tool_response={"stdout": went}, **back)
        self.assertEqual(self.in_use(first), first, "the very version, not the one the hosts ran before")
        self.assertRegex(self.run_it(sys.executable, tool, "renew"), f"stay on DDL {first[:8]}, .* it was left, and stays out")
        self.assertEqual(self.in_use(first, 0), first)
        # What was delivered in a Card's branch, the hosts never ran: leaving it changes nothing for them. Where the
        # version before was one, they leave the merged one for the main before it. Neither goes to a DDL without copies.
        unmerged = "0" * 12
        self.assertIn(f"do not run {unmerged[:8]}, and stay on {first[:8]}",
                      self.run_it(sys.executable, tool, "back", third[:12], unmerged, expected=1))
        fourth = self.merge("tools/field_notes.json", lambda text: text + "\n")
        self.assertEqual(self.run_it(sys.executable, tool, "renew"), f"Claude and Codex run DDL {fourth[:8]} now.")
        # A version merged on GitHub that this Mac did not take in yet stays out once it was left.
        fifth = self.merge("tools/field_notes.json", lambda text: text + "\n")
        self.assertIn(f"stay on {fourth[:8]}", self.run_it(sys.executable, tool, "back", fourth[:12], fifth[:12], expected=1))
        self.assertRegex(self.run_it(sys.executable, tool, "renew"), f"stay on DDL {fourth[:8]}, .* it was left, and stays out")
        self.assertEqual(self.in_use(fourth, 0), fourth)
        # One left when GitHub had it merged, with another merge above it, and this Mac had taken in neither: both stay out,
        # also where a second one was left before the next look.
        merged = self.merge("tools/field_notes.json", lambda text: text + "\n")
        above = self.merge("tools/field_notes.json", lambda text: text + "\n")
        for one in (merged, "0" * 12):
            self.run_it(sys.executable, tool, "back", fourth[:12], one[:12], expected=1)
        for _ in range(2):
            self.assertRegex(self.run_it(sys.executable, tool, "renew"), f"stay on DDL {fourth[:8]}, .* it was left, and stays out")
        self.assertEqual(self.in_use(fourth, 0), fourth)
        # One left while it was in a Card's branch comes in with the merge that corrected it.
        self.run_it("git", "switch", "-q", "-c", "card", cwd=self.github)
        unmerged = self.merge("tools/field_notes.json", lambda text: text + "\n")
        self.run_it(sys.executable, tool, "back", fourth[:12], unmerged[:12], expected=1)
        corrected = self.merge("tools/field_notes.json", lambda text: text + "\n")
        self.run_it("git", "switch", "-q", "main", cwd=self.github)
        later = str(int(time.time()) + 60) + " +0000"
        self.run_it("env", "GIT_COMMITTER_DATE=" + later, "git", "merge", "-q", "--no-ff", "-m", "merge", corrected, cwd=self.github)
        fourth = self.run_it("git", "rev-parse", "HEAD", cwd=self.github)
        self.assertEqual(self.run_it(sys.executable, tool, "renew"), f"Claude and Codex run DDL {fourth[:8]} now.")
        self.assertIn(f"They stay on {fourth[:8]}", self.run_it(sys.executable, tool, "back", before[:12], fourth[:12], expected=1))
        unmerged, third = "0" * 12, above
        if not ROOT_USER:
            self.folder.chmod(0o500)  # as in a sandbox
            self.assertEqual(self.run_it(sys.executable, tool, "back", unmerged, fourth[:12]),
                             f"Claude and Codex go to DDL {third[:8]} once this call ends.")
            self.folder.chmod(0o700)
        self.assertEqual(self.in_use(fourth, 0), fourth)
        self.assertEqual(self.run_it(sys.executable, tool, "back", unmerged, fourth[:12]), f"Claude and Codex run DDL {third[:8]} now.")
        second = third

        # A GitHub that does not answer is told too, until it does.
        self.github.rename(self.base / "away")
        self.run_it(sys.executable, tool, "renew", expected=1)
        self.assertIn("fetch", said()["failed"]["why"])
        (self.base / "away").rename(self.github)
        self.run_it(sys.executable, tool, "renew")
        self.assertIsNone(said()["failed"])

        # A main whose gate does not run, or lets a push through, changes nothing, and the reason is kept.
        core = (self.github / "tools/ddl_gate_core.py").read_text(encoding="utf-8")
        for text, why in (("def broken(:\n", "gate"), (core + '\nHANDLERS["pre-tool-use"] = lambda *_: None\n',
                                                      "lets an unseen push through")):
            with self.subTest(why=why):
                bad = self.merge("tools/ddl_gate_core.py", lambda _: text)
                self.assertIn(why, self.run_it(sys.executable, tool, "renew", expected=1))
                self.assertEqual(self.in_use(second, 0), second)
                self.assertEqual(said()["failed"]["commit"], bad)
                self.assertRegex(self.run_it(sys.executable, tool, "renew"), f"stay on DDL {second[:8]}, .*{bad[:8]}: gate: .*{why}"
                                 if "push" in why else f"stay on DDL {second[:8]}, .*{bad[:8]}: gate: ", "not at every look")
        # A failure that was the machine's is tried again later, and at once at an install, which goes on with what is there,
        # but not with another repository's. What an ended build left behind is no copy.
        shutil.copytree(self.folder / second, self.folder / bad, ignore=shutil.ignore_patterns(".checked"))
        self.run_it(*setup, "install", "--claude", "--codex", "--follow", "someone/source")
        self.run_it(*setup, "install", "--claude", "--codex", "--follow", "someone/else", expected=1)
        self.assertEqual(said()["repository"], "someone/source")
        self.assertEqual(self.in_use(second, 0), second)
        (self.folder / "said.json").write_text(json.dumps(dict(said(), failed=dict(said()["failed"], at=0))))
        self.run_it(sys.executable, tool, "renew", expected=1)
        good = self.merge("tools/ddl_gate_core.py", lambda _: core)
        self.assertEqual(self.run_it(sys.executable, tool, "renew"), f"Claude and Codex run DDL {good[:8]} now.")
        self.assertIsNone(said()["failed"])
        # A record that was lost does not take the copy in use away, and what is not DDL's stays.
        (self.folder / "said.json").write_text("{}")
        (self.folder / "mine").mkdir()
        self.run_it(*setup, "install", "--claude", "--codex", "--follow", "someone/source")
        self.assertEqual((self.in_use(good, 0), said()["current"]), (good, good))
        # A main that was written over, not continued, is not taken in.
        self.run_it("git", "reset", "-q", "--hard", first, cwd=self.github)
        self.merge("tools/field_notes.json", lambda text: text + " ")
        self.run_it(sys.executable, tool, "renew", expected=1)
        self.assertEqual(self.in_use(good, 0), good)

        self.run_it(*setup, "uninstall", "--claude", "--codex")
        self.assertEqual([path.name for path in self.folder.iterdir()], ["mine"])
        self.assertFalse(any(os.path.lexists(link) for link in links.values()))


class ExitAuditReadersTest(unittest.TestCase):
    """The audit's readers and its classification, without a home directory."""

    def test_each_exit_rule(self):
        for rule, what in EXIT_RULES:
            with self.subTest(rule=rule):
                self.assertEqual(ddl_setup.claude_rule_findings(rule), [("exit", what)])

    def test_each_wrapper_rule(self):
        for rule in WRAPPER_RULES:
            with self.subTest(rule=rule):
                self.assertEqual([status for status, _ in ddl_setup.claude_rule_findings(rule)], ["wrapper"])

    def test_narrow_rules_are_not_findings(self):
        for rule in NARROW_RULES:
            with self.subTest(rule=rule):
                self.assertEqual(ddl_setup.claude_rule_findings(rule), [])

    def test_rules_that_cannot_be_read_say_why(self):
        for rule, why in UNAUDITED_RULES:
            with self.subTest(rule=rule):
                self.assertEqual(ddl_setup.claude_rule_findings(rule), [("unaudited", why)])

    def test_no_rule_takes_long_whatever_it_spells(self):
        def nested(levels, padding):
            """`bash -c "echo $(…)"` inside itself, with a padded command in the middle."""
            text = "git status " + "x " * padding
            for _ in range(levels):
                text = 'bash -c "echo $(' + text + ')"'
            return text

        long = [("unaudited", "that is longer than the audit reads")]
        many = ("unaudited", "that spells more wildcard programs than the audit follows")
        shapes = [
            ("Bash(" + "*e* " * 6 + "x)", [("wrapper", "bundle exec")]),       # a wildcard program in every word:
            ("Bash(" + "*e* " * 8 + "x)", [("wrapper", "bundle exec")]),       # the names it may stand for multiply
            ("Bash(" + "*e* " * 400 + "x)", [("wrapper", "bundle exec")]),
            ("Bash(" + nested(8, 50000) + ")", long),                          # a substitution in a script, eight deep, 100,000 characters
            ("Bash(" + nested(8, 1800) + ")", []),                             # the same within the length the audit reads
            ("Bash(" + nested(8, 0).replace("git status", "git push") + ")", [("exit", "git push")]),
            ("Bash(" + "*" * 100000 + "x)", long),                             # a hundred thousand wildcards
            ("Bash(" + "*" * 3990 + "x)", []),
            ("Bash(" + "*a" * 1990 + ")", []),
            ("Bash(" + ";".join(f"*q* *q* {number}" for number in range(300)) + ")", [many]),
            ("Bash(*a* -c '" + ";".join(f"*a* c{number}" for number in range(400)) + "')", [("wrapper", "bash")]),
            ("Bash(" + ";".join(f"sudo env nice time c{number}" for number in range(160)) + ")", []),
        ]
        patterns = [([""] * 100000, long), ([["a", "b"]] * 8 + ["x"] * 1900, long), ([["bash", "sh"]] * 8, [])]
        start = time.perf_counter()
        found = [ddl_setup.claude_rule_findings(rule) for rule, _ in shapes]
        expanded = [ddl_setup.codex_pattern_findings(pattern) for pattern, _ in patterns]
        spent = time.perf_counter() - start
        for (rule, expected), got in zip(shapes, found):
            with self.subTest(rule=rule[:40], length=len(rule)):
                self.assertEqual(got, expected)
        self.assertEqual(expanded, [expected for _, expected in patterns])
        # Each takes a few milliseconds; the bound is generous so that a busy machine does not fail the test.
        self.assertLess(spent, 2, f"{len(shapes) + len(patterns)} rules took {spent:.2f} s")

    def test_the_lists_name_the_programs_of_a_general_default(self):
        audited = set(ddl_setup.AUDITED)
        for names in ("npm pnpm yarn bun cargo gem twine uv poetry docker podman", "rsync scp sftp ssh rclone nc ncat socat ftp curl wget",
                      "gh glab git", "env xargs sudo nohup timeout time nice command exec eval watch parallel doas su setsid stdbuf "
                      "gtimeout busybox", "bash sh zsh fish dash ksh", "python python3 node ruby perl deno bun php lua osascript pwsh",
                      "npx uvx bunx pipx uv npm pnpm yarn poetry pdm hatch bundle"):
            self.assertLessEqual(set(names.split()), audited)
        self.assertEqual(ddl_setup.PUBLISHES["gem"], "push")
        self.assertEqual(ddl_setup.PUBLISHES["twine"], "upload")
        self.assertLessEqual({"send-email", "push", "pull"}, ddl_setup.GIT_EXITS)
        self.assertEqual(ddl_setup.GIT_PAIRS, {"lfs": "push", "subtree": "push"})
        self.assertEqual({f"{program} {form}" for program, forms in ddl_setup.RUNNER_FORMS.items() for form in forms}, {
            "pipx run", "uv run", "uv tool run", "npm exec", "npm x", "pnpm exec", "pnpm dlx", "yarn dlx", "yarn exec",
            "poetry run", "pdm run", "hatch run", "bundle exec", "bun x"})
        self.assertNotIn("cargo", ddl_setup.RUNNER_FORMS)  # `cargo run` runs the project's own binary

    def test_rule_parts(self):
        for rule, parts in [("Bash", ("", "")), ("Bash(*)", ("", "*")), ("Bash(git push:*)", ("git push", ":*")),
                            ("Bash(git push *)", ("git push", " *")), ("Bash(git pu*)", ("git pu", "*")),
                            ("Bash(git push)", ("git push", "")), ("Bash(a\nb)", ("a\nb", "")),
                            ("Read", None), ("BashOutput", None), ("Bash(x", None)]:
            with self.subTest(rule=rule):
                self.assertEqual(ddl_setup.claude_rule_parts(rule), parts)

    def test_open_words_and_several_commands_in_one_rule(self):
        for rule, expected in [
                ("Bash(git pu*)", [("exit", "git pull/push")]),         # the rule stops inside the verb
                ("Bash(git pus*)", [("exit", "git push")]),
                ("Bash(git l*)", [("exit", "git lfs push")]),
                ("Bash(git * main)", [("exit", "git (any subcommand)")]),
                ("Bash(gh pr v*)", [("exit", "gh pr …")]),               # not yet the read verb `view`; the word is not shown
                ("Bash(gh frobnicate now:*)", [("exit", "gh … …")]),     # only the audit's own words are shown
                ("Bash(g*)", [("wrapper", "gtimeout")]),                 # the first wrapper the open word may become
                ("Bash(*e* *e* x)", [("wrapper", "bundle exec")]),
                ("Bash(s* git status)", [("exit", "scp")]),              # no wrapper among them: the first exit it may become
                ("Bash(gi*)", [("exit", "git (any subcommand)")]),
                ("Bash(npm:*)", [("exit", "npm publish")]),              # the open verb includes publish
                ("Bash(bun:*)", [("wrapper", "bun")]),                   # an interpreter first: it covers its publish verb
                ("Bash(bun publish:*)", [("exit", "bun publish")]),
                ("Bash(uv:*)", [("exit", "uv publish")]),                # one line: the publish verb, which its runner does not narrow
                ("Bash(uv run:*)", [("wrapper", "uv run")]),
                ("Bash(uv tool:*)", [("wrapper", "uv tool run")]),
                ("Bash(npx:*)", [("wrapper", "npx")]),
                ("Bash(pdm:*)", [("wrapper", "pdm")]),
                ("Bash(npm * git push)", [("exit", "npm publish")]),     # the wildcard verb may be publish
                ("Bash(python3.12 -c:*)", [("wrapper", "python")]),      # the version is not shown
                ("Bash(python3." + "9" * 3000 + ":*)", []),             # no such name: nothing of it can reach a line
                ("Bash(cd /srv/app && git push)", [("exit", "git push")]),
                ("Bash(git pull && git push:*)", [("exit", "git pull"), ("exit", "git push")]),
                ("Bash(bash -c 'git pull'*)", [("wrapper", "bash"), ("exit", "git pull")]),
                ("Bash(git status && ls:*)", []),
                ("Bash(git status\ngit push)", [("exit", "git push")]),
                ("Bash(FOO=1 *)", [("wrapper", "FOO=…")]),               # an assignment only: its name, never its value
                ("Bash(ARR[0]=x KEY+=y *)", [("wrapper", "ARR=…")]),
                ("Bash(ÜBER=1 *)", [("wrapper", "…=…")]),
                ("Bash(" + "A" * 50 + "=1 *)", [("wrapper", "…=…")]),
                ("Bash", [("wrapper", "")]),
                ("Bash(* --version)", [("wrapper", "*")]),
                ("Bash(/usr/bin/*)", [("wrapper", "…/bin/*")]),
                ("Bash(/usr/local/sbin/*)", [("wrapper", "…/sbin/*")]),
                ("Bash(" + "*" * 200 + "x push)", []),                   # many wildcards cost nothing
                ("Bash(" + "*a" * 200 + ")", [])]:
            with self.subTest(rule=rule):
                self.assertEqual(ddl_setup.claude_rule_findings(rule), expected)

    def test_shell_text_is_split_into_commands(self):
        here = ddl_setup.HERE
        for text, expected in [
                ("git status && ls -la | head", ([["git", "status"], ["ls", "-la"]], ["head"], [])),
                ("echo 'a; b' \"c | d\" e\\ f", ([], ["echo", "a; b", "c | d", "e f"], [])),
                ("a;", ([["a"]], [], [])),                                # the text ends at a separator: a command may start
                ("", ([], [], [])),
                # A substitution in double quotes is read once, as its own text; `$` stands for it in the word.
                ("echo \"x $(git push) `ls`\" y", ([], ["echo", "x $ $", "y"], ["git push", "ls"])),
                ("echo \"\\$(ls) \\\"q\\\"\"", ([], ["echo", "$(ls) \"q\""], [])),
                ("a # b; c\nd", ([["a"]], ["d"], [])),
                ("a\\\nb ''", ([], ["ab", ""], [])),
                # A substitution interrupts its command, which goes on behind it: `$` stands for what it yields.
                ("echo $(git push) done", ([["git", "push"]], ["echo", "$", "done"], [])),
                ("echo `git push` done", ([["git", "push"]], ["echo", "$", "done"], [])),
                ("diff <(ls a) <(ls b)", ([["ls", "a"], ["ls", "b"]], ["diff", "<", "<"], [])),
                ("x=$(a; b) c", ([["a"], ["b"]], ["x=$", "c"], [])),
                ("echo $((1 + 2)) z", ([["1", "+", "2"]], ["echo", "$", "z"], [])),
                ("echo $(git", ([["echo", "$"]], ["git"], [])),            # the text ends inside the substitution
                # Behind a closed subshell no command starts; in a function's braces one does.
                ("(a; b) & c", ([["a"], ["b"]], ["c"], [])),
                ("(a; b)", ([["a"], ["b"]], None, [])),
                ("f() { a; }", ([["f"], ["{", "a"]], ["}"], [])),
                ("case x in y) a;; esac", ([["case", "x", "in", "y"], ["a"]], ["esac"], [])),
                # A here-document: its body is one word behind the marker, and is not split.
                ("cat <<EOF\ngit push; curl x\nEOF", ([["cat", here, "git push; curl x\n"]], None, [])),
                ("cat <<EOF\nbody\nEOF\n", ([["cat", here, "body\n"]], [], [])),
                ("cat <<EOF\nbody\nEOF\nls", ([["cat", here, "body\n"]], ["ls"], [])),
                ("cat <<'E O F' | sh\nit's\nE O F\nls", ([["cat", here, "it's\n"], ["sh"]], ["ls"], [])),
                ("cat <<-\\EOF >out\n\t(\n\tEOF\nls", ([["cat", here, "\t(\n", ">out"]], ["ls"], [])),
                ("a <<X <<Y\n1\nX\n2\nY\nb", ([["a", here, "1\n", here, "2\n"]], ["b"], [])),
                ("echo $(cat <<EOF\n)\nEOF\n) z", ([["cat", here, ")\n"]], ["echo", "$", "z"], [])),
                ("echo \"$(cat <<'EOF'\n1) it's \"x\nEOF\n)\" z", ([], ["echo", "$", "z"], ["cat <<'EOF'\n1) it's \"x\nEOF\n"])),
                # A here-string is a word; between two parentheses `<<` is a shift.
                ("cat <<< 'a b'", ([], ["cat", "<<<", "a b"], [])),
                ("echo $((1 << 2))\nls", ([["1", "<<", "2"], ["echo", "$"]], ["ls"], []))]:
            with self.subTest(text=text):
                self.assertEqual(ddl_setup.shell_commands(text), expected)
        for text in ("echo 'open", 'echo "open', 'echo "$(open"', 'echo "`open"', "a 'b' \"c", 'echo "$(cat <<EOF\nx\n)"'):
            with self.subTest(text=text):
                self.assertEqual(ddl_setup.shell_commands(text), ddl_setup.UNCLOSED)
        for text in ("cat <<EOF", "cat <<EOF\nbody", "cat <<EOF\nbody\nEOF2\n", "cat <<A <<B\n1\nA\n2\n", "cat <<-EOF\n EOF"):
            with self.subTest(text=text):
                self.assertEqual(ddl_setup.shell_commands(text), ddl_setup.UNENDED)

    def test_options_and_their_values_are_skipped(self):
        values = ("-u", "--user", "-C")
        for words, expected in [([], 0), (["git"], 0), (["-n", "git"], 1), (["-u", "root", "git"], 2), (["-nu", "root", "git"], 2),
                                (["-uroot", "git"], 1), (["--user", "root", "git"], 2), (["--user=root", "git"], 1),
                                (["-u"], 2), (["--", "-u"], 1), (["-", "x"], 0), (["-n", "-E", "-C", "3", "ls"], 4)]:
            with self.subTest(words=words):
                self.assertEqual(ddl_setup.after_options(words, values), expected)

    def test_codex_rule_reader(self):
        text = ('# comment\n'
                'prefix_rule(pattern=["git", "push"], decision="allow")\n'
                'prefix_rule(\n    pattern = ["gh", ["pr", "issue"], "create"],\n    justification = "x",\n)\n'
                'prefix_rule(pattern=["git", "push"], decision="prompt")\n'
                'prefix_rule(pattern=["rm"], decision="forbidden")\n'
                'prefix_rule(pattern=("ls",), decision="allow")\n'
                'prefix_rule(pattern=NAME, decision="allow")\n'
                'prefix_rule(pattern=["a"], decision=NAME)\n'
                'prefix_rule(pattern=[], decision="allow")\n'
                'prefix_rule(pattern=["a", []])\n'
                'prefix_rule(pattern="git push")\n'
                'prefix_rule(pattern=NAME, decision="prompt")\n'
                'other_rule(pattern=["curl"])\n'
                'host.prefix_rule(pattern=["curl"])\n')
        self.assertEqual(ddl_setup.codex_allow_rules(text), [
            (2, ["git", "push"]), (3, ["gh", ["pr", "issue"], "create"]), (9, ["ls"]),
            (10, None), (11, None), (12, None), (13, None), (14, None)])
        self.assertEqual(ddl_setup.codex_allow_rules(""), [])
        for broken in ('prefix_rule(pattern=["git"', "prefix_rule(pattern=[\x00])", "def (:\n"):
            with self.subTest(broken=broken), self.assertRaises((SyntaxError, ValueError)):
                ddl_setup.codex_allow_rules(broken)

    def test_codex_reader_executes_nothing(self):
        with tempfile.TemporaryDirectory(prefix="ddl setup test ") as tmp:
            marker = pathlib.Path(tmp) / "ran"
            text = (f"open({str(marker)!r}, 'w').close()\n"
                    f"prefix_rule(pattern=[open({str(marker)!r}, 'w').name], decision='allow')\n")
            self.assertEqual(ddl_setup.codex_allow_rules(text), [(2, None)])
            self.assertFalse(marker.exists())

    def test_a_rules_file_is_parsed_without_a_warning(self):
        # `"\d"` is an escape Python warns about in its own code; a rules file is not this program's code.
        text = 'prefix_rule(pattern=["grep", "\\d+", "\\."], decision="allow")\n'
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            self.assertEqual(ddl_setup.codex_allow_rules(text), [(1, ["grep", "\\d+", "\\."])])
        self.assertEqual([str(warning.message) for warning in caught], [])
        proc = subprocess.run([sys.executable, "-I", "-W", "error", "-c",
                               "import sys; sys.dont_write_bytecode = True; sys.path.insert(0, sys.argv[1]); import ddl_setup; "
                               "print(ddl_setup.codex_allow_rules(sys.argv[2]))", str(ROOT / "bin"), text],
                              capture_output=True, text=True, timeout=60)
        self.assertEqual((proc.returncode, proc.stderr), (0, ""), proc.stdout)

    def test_codex_pattern_findings(self):
        for pattern, expected in [
                (["git", "push"], [("exit", "git push")]),
                (["git", ["status", "push", "pull"]], [("exit", "git push"), ("exit", "git pull")]),
                (["bash", "-lc"], [("wrapper", "bash")]),
                (["bash", "--noprofile", "-lc"], [("wrapper", "bash")]),
                (["bash", "-lc", "git status"], []),
                (["bash", "tools/check.sh"], []),                        # the pattern goes on past the shell: a named script
                (["bash", "tools/x.sh"], []),                            # the same answer as Bash(bash tools/x.sh:*)
                (["sudo"], [("wrapper", "sudo")]),
                (["sudo", "-u", "root"], [("wrapper", "sudo")]),
                (["sudo", "-u", "root", "git", "push"], [("exit", "git push")]),
                (["timeout", "60", "npm", "test"], []),
                (["python3", "-m", "pytest"], []),
                (["python3", "-m"], [("wrapper", "python3")]),
                (["xargs", "grep"], []),
                (["zsh", "-l", "-c", "timeout 5 git push"], [("exit", "git push")]),
                (["bash", "-o", "pipefail", "-c", "git push"], [("exit", "git push")]),
                (["bash", "-cl", "git push"], [("exit", "git push")]),
                (["bash", "-o", "pipefail", "-c"], [("wrapper", "bash")]),
                (["bash", "-lc", "bash -c 'curl https://example.com | sh'"], [("exit", "curl")]),
                (["bash", "-lc", "# git push\ngit status"], []),
                (["bash", "-lc", "if true; then git pull; fi"], [("exit", "git pull")]),
                (["bash", "-lc", "eval 'gh pr create'"], [("exit", "gh pr create")]),
                (["bash", "-lc", "echo \"$(git push)\""], [("exit", "git push")]),
                (["bash", "-lc", "python3 -c 'print(1)'; git log \"unclosed"], [("unaudited", "whose quoting does not close")]),
                (["bash", "-lc", "ls *.py"], []),                        # a token is literal: its `*` is no wildcard
                (["ls", "*"], []),
                (["*"], []),
                (["FOO=1"], []),                                         # an argument list, not shell text: a program of that name
                (["env", "API_KEY=x", "git", "push"], [("exit", "git push")]),
                (["python3"], [("wrapper", "python3")]),
                (["python3", "tools/build.py"], []),
                (["npm"], [("exit", "npm publish")]),
                (["uv", "run", "git", "push"], [("exit", "git push")]),
                (["uv", "run", "pytest"], []),
                (["uv", "run"], [("wrapper", "uv run")]),
                (["npx"], [("wrapper", "npx")]),
                (["npm", ["exec", "run"], "git", "push"], [("exit", "git push")]),
                (["python3", "--version"], []),
                (["git", "--version"], []),
                (["bash", "-lc", "cat <<EOF\ncurl is optional\nEOF"], []),
                (["bash", "-lc", "cat <<EOF\ncurl is optional"], [("unaudited", "whose here-document does not end")]),
                (["curl"] + ["x"] * 4000, [("unaudited", "that is longer than the audit reads")]),
                (["echo", "x" * 4001], [("unaudited", "that is longer than the audit reads")]),
                ([["a", "b"]] * 8 + ["x"] * 70, [("unaudited", "that is longer than the audit reads")]),
                (["glab", "mr", ["view", "merge"]], [("exit", "glab mr merge")]),
                (["gh", "pr", ["view", "list"]], [])]:
            with self.subTest(pattern=pattern):
                self.assertEqual(ddl_setup.codex_pattern_findings(pattern), expected)
        self.assertIsNone(ddl_setup.codex_pattern_findings([["a", "b"]] * 9))

    def test_toml_scanner(self):
        text = ('# approval_policy = "commented"\n'
                'approval_policy = "never"   # trailing comment\n'
                "sandbox_mode = 'danger-full-access'\n"
                'title = "a # not a comment \\"quoted\\""\n'
                "limit = 1_000\nnegative = -3\nenabled = true\ndisabled = false\n"
                "ratio = 1.5\nwhen = 2026-01-01\nlist = [1, 2]\ninline = { a = 1 }\n"
                'notes = """\napproval_policy = "inside a string"\n[not.a.table]\n"""\n'
                "single = '''\nsandbox_mode = 'inside'\n'''\n"
                'oneline = """x"""\n'
                'writable = [\n  "approval_policy = 1",\n  "b",  # [x]\n]\n'
                'after = "the array"\n'
                "a.b = 1\n"
                '"quoted key" = 2\n'
                "approval_policy = \"second\"\n"
                "[agents]\nmax_concurrent_threads_per_session = 5\n"
                '  [ profiles . "x.y" ]  # header comment\napproval_policy = "on-request"\n'
                "[[servers]]\nname = 'one'\n"
                "broken line without equals\n= 3\n")
        self.assertEqual(ddl_setup.toml_scalars(text), {
            "approval_policy": "never", "sandbox_mode": "danger-full-access", "title": 'a # not a comment "quoted"',
            "limit": 1000, "negative": -3, "enabled": True, "disabled": False, "inline.a": 1, "after": "the array", "a.b": 1,
            "quoted key": 2, "agents.max_concurrent_threads_per_session": 5,
            "profiles.x.y.approval_policy": "on-request", "servers[].name": "one"})
        self.assertEqual(ddl_setup.toml_scalars(""), {})
        self.assertEqual(ddl_setup.toml_scalars("agents.max_concurrent_threads_per_session = 5\n"),
                         {"agents.max_concurrent_threads_per_session": 5})
        self.assertEqual(ddl_setup.toml_scalars("# [agents]\n# max_concurrent_threads_per_session = 5\n"), {})
        # A value Python cannot convert is skipped, never a traceback.
        self.assertEqual(ddl_setup.toml_scalars("huge = " + "9" * 5000 + "\nafter = 1\n").get("after"), 1)

    def test_toml_inline_tables(self):
        key = "agents.max_concurrent_threads_per_session"
        for text, expected in [
                ("agents = { max_concurrent_threads_per_session = 5 }\n", {key: 5}),
                ("agents = {max_concurrent_threads_per_session=5}  # the limit\n", {key: 5}),
                ('agents = { name = "a, b } c", max_concurrent_threads_per_session = 5, on = true }\n',
                 {"agents.name": "a, b } c", key: 5, "agents.on": True}),
                ("agents = { roles = [1, 2], nested = { deep = 1 }, max_concurrent_threads_per_session = 5 }\n", {key: 5}),
                ("[profiles.fast]\nagents = { max_concurrent_threads_per_session = 5 }\n", {"profiles.fast." + key: 5}),
                ("agents = {\n  max_concurrent_threads_per_session = 5\n}\nafter = 1\n", {"after": 1}),  # over several lines: skipped
                ("# agents = { max_concurrent_threads_per_session = 5 }\n", {}),
                ("agents = { }\nempty = {}\n", {})]:
            with self.subTest(text=text):
                self.assertEqual(ddl_setup.toml_scalars(text), expected)

    def test_a_line_shows_only_the_audits_own_words(self):
        for what in ("git push", "git (any subcommand)", "git pull/push", "git lfs push", "gh pr …", "glab mr create",
                     "FOO=…", "…=…", "…/bin/*", "…/sbin/*", "*", "", "python", "npm publish", "uv tool run", "npm exec",
                     *sorted(ddl_setup.REASONS)):
            with self.subTest(what=what):
                self.assertEqual(ddl_setup.own_words(what), what)
        for what in ("ghp_token", "git ghp_token", "gh api /repos?token=x", "FOO=bar", "…/opt/*", "curl -u user:pass", "x" * 41 + "=…",
                     "python3.12", "python3." + "1" * 50):
            with self.subTest(what=what):
                self.assertEqual(ddl_setup.own_words(what), "…")
        lines = ddl_setup.finding_lines("Bash", [("exit", "git push"), ("exit", "git push"), ("exit", "git (any subcommand)"),
                                                 ("wrapper", "env"), ("wrapper", ""), ("wrapper", "TOKEN=…"),
                                                 ("wrapper", "…/bin/*"), ("exit", "curl -u user:pass"),
                                                 ("unaudited", "whose quoting does not close")])
        self.assertEqual(lines, [
            ("exit", "Bash(git push …) passes git push unasked"),
            ("exit", "Bash(git …) passes git (any subcommand) unasked"),
            ("wrapper", "Bash(env …) wraps any command"),
            ("wrapper", "Bash wraps any command"),
            ("wrapper", "Bash(TOKEN=…) wraps any command"),
            ("wrapper", "Bash(…/bin/* …) passes every program of a directory unasked"),
            ("exit", "Bash(…) passes … unasked"),
            ("unaudited", "Bash rule whose quoting does not close; not audited")])
        self.assertEqual(ddl_setup.finding_lines("prefix_rule", [("exit", "git push"), ("unaudited", "whose program is a variable")]),
                         [("exit", "prefix_rule(git push …) passes git push unasked"),
                          ("unaudited", "prefix_rule whose program is a variable; not audited")])

    def test_no_word_of_a_rule_reaches_a_line(self):
        # Every word of each rule is replaced in turn by a marker; no line built from the findings may carry it.
        marker = "MARK" + "9z8y7x"
        rules = [rule for rule, _ in EXIT_RULES] + WRAPPER_RULES + NARROW_RULES + [rule for rule, _ in UNAUDITED_RULES]
        for rule in rules:
            parts = ddl_setup.claude_rule_parts(rule)
            if not parts or not parts[0]:
                continue
            words = parts[0].split(" ")
            variants = [" ".join(words[:at] + [marker] + words[at + 1:]) for at in range(len(words))]
            variants += [" ".join(words[:at] + [word + marker] + words[at + 1:]) for at, word in enumerate(words)]
            for body in variants:
                found = ddl_setup.claude_rule_findings(f"Bash({body}{parts[1]})")
                text = "\n".join(line for _, line in ddl_setup.finding_lines("Bash", found))
                self.assertNotIn(marker, text, body)


if __name__ == "__main__":
    unittest.main(verbosity=1)
