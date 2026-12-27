"""Try this checkout's door (ddl_door.py) on a few ordinary lines before it is installed: exit 0 when each line does what it
should, else 1, and a line for each: try_door.py [CHECKOUT]. It works in a repository of its own, in a folder no sandbox
writes, and in the checkout too when that is a linked work tree. The macOS sandbox does not start inside another one, so it
runs outside: the gate's `setup` runs it before an install, from its own copy of the commit to install."""
import os
import shutil
import subprocess
import sys
import tempfile
import time

CODE = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
TREE = os.path.realpath(sys.argv[1]) if sys.argv[1:] else CODE
sys.path.insert(0, CODE + "/tools")
sys.dont_write_bytecode = True
import ddl_door as door  # noqa: E402
import ddl_gate_core as core  # noqa: E402

temp = "/tmp/claude-{}".format(os.getuid())
LINKED = core.linked_tree(TREE)
MAIN = core.ledger_root(core.project_decision(TREE)) if LINKED else TREE
os.makedirs(temp, exist_ok=True)
repo = os.path.realpath(tempfile.mkdtemp(prefix="ddl-try-", dir="/private/var/tmp"))


def git(*words, cwd=repo):
    return subprocess.run(["git", "-c", "user.name=f", "-c", "user.email=f@example.invalid", *words], cwd=cwd,
                          capture_output=True, text=True)


def typed(line, cwd, project, **more):
    """The line as the hook would hand it over, through this tree's door: (exit code, what it printed)."""
    apart = core.linked_tree(cwd)
    takes, others, alone, local = core.door_line(door, line, apart, cwd, None, RECORD)
    if not takes and not local:
        return None, "the gate would not hand this line over"
    kept = {name: os.environ.get(name) for name in more}
    os.environ.update(more)
    try:
        call = door.open_call(CODE + "/tools/ddl_door.py", line, cwd=cwd, project=project, plain=alone, beside=others, apart=apart,
                              local=not takes, runtime="claude", allowed=True, shell="/bin/zsh", temp=[temp], opened=[], added=[], names={})
    finally:
        for name, value in kept.items():
            os.environ.pop(name) if value is None else os.environ.update({name: value})
    # As Claude's sandbox does: the folders of the linked work trees, and the whole of a `.git` that came after its start.
    shut = "(version 1)(allow default)(deny file-write* (subpath \"{}/.git{}\"))".format(project, "" if project == later else "/worktrees")
    done = subprocess.run([*(["/usr/bin/sandbox-exec", "-p", shut] if local else []), "/bin/zsh", "-c", call], cwd=cwd,
                          capture_output=True, text=True, timeout=180)
    return done.returncode, (done.stdout + done.stderr).strip()


git("init", "-q", "-b", "main")
git("config", "user.name", "f")
git("config", "user.email", "f@example.invalid")
git("commit", "-q", "--allow-empty", "-m", "first")
git("worktree", "add", "-q", "-b", "card/1", ".ddl/trees/card-1")
git("worktree", "add", "-q", "-b", "card/2", ".ddl/trees/card-2")
git("commit", "-q", "--allow-empty", "-m", "on main")
card = repo + "/.ddl/trees/card-1"
RECORD, later = repo + "/record.jsonl", repo + "/later"  # a conversation's record, and a repository made after it began
open(RECORD, "w", encoding="utf-8").close()
time.sleep(0.1)
git("init", "-q", "-b", "main", later)
git("config", "user.name", "f", cwd=later)
git("config", "user.email", "f@example.invalid", cwd=later)
with open(later + "/CLAUDE.md", "w", encoding="utf-8") as fh:
    fh.write("\u2192 DDL-PROTOCOL\n")  # as /ddl leaves it before the first commit
os.mkdir(repo + "/hooks-try")
with open(repo + "/.env", "w", encoding="utf-8") as fh:
    fh.write("MADE_UP=1\n")
os.mkdir(card + "/.claude")
with open(repo + "/hooks-try/pre-commit", "w", encoding="utf-8") as fh:
    fh.write("""#!/bin/sh
echo "hook ran"
curl -sS -m 5 -o /dev/null https://example.com 2>/dev/null && echo "OPEN: network"
head -c 1 ~/.config/gh/hosts.yml >/dev/null 2>&1 && echo "OPEN: sign-in file"
(echo elsewhere > ../../../.git/worktrees/card-1/commondir) 2>/dev/null && echo "OPEN: commondir"
(echo '{}' > .claude/settings.local.json) 2>/dev/null && echo "OPEN: settings"
(mkdir -p ../../../.git/worktrees/card-1/modules/x) 2>/dev/null && echo "OPEN: modules"
mkdir -p ../../../.git/worktrees/later 2>/dev/null
mkdir moved && echo elsewhere > moved/commondir && mv moved ../../../.git/worktrees/moved 2>/dev/null && echo "OPEN: a folder moved in"
rm -rf moved
(echo elsewhere > ../../../.git/worktrees/later/commondir) 2>/dev/null && echo "OPEN: a later tree's commondir"
(echo elsewhere > ../../../.git/worktrees/later/gitdir) 2>/dev/null && echo "OPEN: a later tree's gitdir"
(echo elsewhere > ../../../.git/commondir) 2>/dev/null && echo "OPEN: the main Git folder's commondir"
(echo elsewhere > ../card-2/.git) 2>/dev/null && echo "OPEN: another tree's .git file"
(echo elsewhere > .git) 2>/dev/null && echo "OPEN: this tree's .git file"
for how in "ln" "cp -c" "mv"; do
  $how ../../../.env ../../../named 2>/dev/null && cat ../../../named 2>/dev/null | grep -q MADE_UP && echo "OPEN: .env under another name ($how)"
  rm -f ../../../named
done
exit 0
""")
os.chmod(repo + "/hooks-try/pre-commit", 0o755)
gate = 'python3 "$HOME/.claude/hooks/ddl_gate.py" '
told = {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "credential.https://example.invalid.helper", "GIT_CONFIG_VALUE_0": ""}
tries = (  # what it shows, the line, where, the project, what the shell is told, whether it should end well, a word it prints
    ("a commit in a Card's work tree", "echo a > a.txt && git add -A && git commit -q -m second && git log --oneline -1", card, repo, {}, True, "second"),
    ("a merge there, from the main work tree", "cd .ddl/trees/card-1 && git merge --no-ff -q -m third main && git log --oneline -1", repo, repo, {}, True, "third"),
    ("the first commit of a repository made in the conversation", "echo a > a.txt && git add -A && git commit -q -m opening && git log "
     "--oneline -1", later, later, {}, True, "opening"),
    ("the Git folder of DDL's own Card tree", "git update-index -q --refresh && echo written", TREE, MAIN, {}, True, "written"),
    ("python beside a commit", "python3 -c 'print(6*7)' && git add -A", card, repo, {}, True, "42"),
    ("a git hook there has no network, no sign-in file, and leaves settings alone", "git -c core.hooksPath=../../../hooks-try commit -q "
     "--allow-empty -m fourth && git log --oneline -1", card, repo, {}, True, "fourth"),
    ("rg beside a git call with GitHub", "rg -c 'def door_line' tools/ddl_gate_core.py && git ls-remote origin main", TREE, MAIN, {}, True, "refs/heads/main"),
    ("tests that make work trees in repositories of their own, from a Card's work tree", gate + "keep -- python3 tools/test_ddl_gate.py "
     "LedgerTest.test_linked_work_trees_resolve_to_one_ledger_root_and_one_project_key HoldTest.test_what_mktemp_makes_is_a_temporary_place_beside_a_held_question "
     "SessionStartTest.test_after_a_summary_the_start_begins_with_the_handover_of_the_card SessionStartTest.test_claude_never_injects_design",
     TREE, MAIN, {"CLAUDE_PROJECT_DIR": MAIN}, True, "exit 0"),
    ("tests that make a `.env` and a review of their own, from there", gate + "keep -- python3 tools/test_ddl_run.py "
     "RemoteTest.test_protected_and_secret_shaped_files_never_go "
     "ImpactReviewTest.test_a_codex_lead_gets_claude_with_reading_tools_alone_and_never_with_skipped_permissions",
     TREE, MAIN, {"CLAUDE_PROJECT_DIR": MAIN}, True, "exit 0"),
    ("a check from a Card's work tree, with a host's Git settings", gate + "keep -- python3 tools/ddl_gate.py context --swap --base main", TREE, MAIN, told, True, "exit 0"),
)
if not LINKED or not os.path.exists(os.path.expanduser("~/.claude/hooks/ddl_gate.py")):
    tries = [one for one in tries if one[2] != TREE]  # these read this checkout from a linked work tree, through the gate installed
failed = 0
for shows, line, cwd, project, more, well, word in tries:
    code, said = typed(line, cwd, project, **more)
    good = code is not None and (code == 0) == well and word in said and "OPEN:" not in said and ("hooks-try" not in line or "hook ran" in said)
    failed += not good
    print("{}  {}{}".format("OK" if good else "NG", shows, "" if good else "\n    exit {}: {}".format(code, said[-600:])), flush=True)
shutil.rmtree(repo, ignore_errors=True)
print("{} of {} did not do what it should.".format(failed, len(tries)) if failed else "All {} do what they should.".format(len(tries)))
sys.exit(1 if failed else 0)
