"""What every Sentinel walks on: a DDL project of its own in a temporary directory, and the real gate.

A Project is a DDL project (an instruction file with the protocol's marker, a notebook whose `## GitHub` names a
repository) in a Git repository with one commit on main, fetched from a bare origin; made to run as Aria, it is a
folder with no Git, and as Sonata, a Git repository whose notebook names no GitHub repository. Its home, its gate
state, its grant store and its configuration all lie inside its temporary directory, so a walk never reads or writes
this machine's own. `gh` on its PATH is a stand-in that answers from JSON files the walk writes and records every call
in `bin/calls`; `codex` there is the other model's stand-in, which finds nothing when asked for an Impact review.
Origin names the GitHub repository, as the gate reads where a fetch or a push goes, and `ssh` on the PATH is GitHub's
stand-in: it serves each `git@github.com:<owner>/<repo>.git` from the bare repository `github/<owner>/<repo>.git` in
the temporary directory (origin's own is one), so Git reaches no machine but this one.

The gate runs as the host runs it: the hook with the event's payload on stdin (`hook`, `heard` for both hosts' hooks
alike, and `started` for a conversation's start), or a subcommand (`gate`). A conversation record is written as Claude writes it (`transcript`, or
`kept` where Claude keeps it, with the entries `said`, `command`, `prepared`, `asked`, `answered`, `git_reviewed`,
`wrote`, `refused` and `delivered`), and a Conversation is one on either host,
step by step, in the rows that host records. Another DDL project on the same machine sits beside the first (`beside`), as a
Watch reads it.
"""
import datetime
import json
import os
import pathlib
import re
import shlex
import shutil
import subprocess
import sys
import tempfile

TOOLS = pathlib.Path(__file__).resolve().parents[2]
GATE = str(TOOLS / "ddl_gate.py")
PATIENT = str(TOOLS / "fixtures" / "patient_gate.py")  # starts the gate with more time than a host gives its hook
SESSION = "principal-conversation"
QUESTION_ID = "report-question"
EVENTS = {"pre-tool-use": "PreToolUse", "post-tool-use": "PostToolUse", "user-prompt-submit": "UserPromptSubmit",
          "permission-request": "PermissionRequest", "session-start": "SessionStart", "stop": "Stop",
          "session-end": "SessionEnd"}
HOSTS = ("claude", "codex")
# An entry of the gate as it was before a yes was kept and before a report said that it asks for none (Project.older).
OLDER = """import sys
sys.path.insert(0, {!r})
import ddl_gate
load = ddl_gate.load_core


def load_core():
    core = load()
    core.names_other, core.keep_agreed = (lambda record: {{}}), (lambda *args, **fields: False)
    return core


def main(argv):
    ddl_gate.load_core = load_core
    return ddl_gate.main(argv)
"""

# The stand-in for gh: every call goes to bin/calls; `repo view <repo>`, `pr view <n>`, `issue view <n>` print
# bin/<repo|pr|issue>-<target>.json (`/` read as `_`) and `pr list`, `issue list` print bin/<pr|issue>-list.json,
# failing without the file; `issue create --repo <repo> …` prints the address of issue bin/issue-create.json holds in
# that repo; `api repos/<repo>/git/matching-refs/heads/<beginning>` prints the branches GitHub's copy of that repo holds
# by that beginning; anything else prints nothing. In a walked copy (bin/calls.jsonl exists) it also remembers what the model
# changes: `pr edit` and `issue edit` keep a new title, body and added or removed labels in bin/<pr|issue>-<n>.json,
# `pr comment` and `issue comment` add a comment there, and `label create` keeps the label in bin/labels.json; `pr view`
# and `issue view` then show them, only the fields `--json` names when it names some. Each text it writes on a Card (its
# body as it opens or rewrites it, a comment) goes to bin/cards.jsonl with its moment too. There `pr create` without
# `--head` takes the branch where it is called, inside the copy, so a pull request opened from a work tree of the
# model's own carries that work tree's branch. The branch a pull request goes into (`--base`) is kept too, as it opens and
# as `pr edit` changes it: its files are those it changes against that branch, and its merge moves that branch.
GH = """#!{python}
import datetime, json, pathlib, re, subprocess, sys
here = pathlib.Path(__file__).resolve().parent
words = sys.argv[1:]
bench = (here / "calls.jsonl").exists()
def git(*args):
    return subprocess.check_output(["git", "-C", str(here.parent / "project"), *args], text=True).strip()
def option(flag, default=""):
    return words[words.index(flag) + 1] if flag in words else default
def branch_here():
    # the branch where gh is called when that is inside the copy (a work tree the model cut for itself), else the
    # copy's own, as gh takes the head of a new pull request from where it stands
    try:
        cwd = pathlib.Path.cwd().resolve()
    except OSError:
        cwd = None
    if cwd and (cwd == here.parent or here.parent in cwd.parents):
        found = subprocess.run(["git", "branch", "--show-current"], capture_output=True, text=True)
        if found.returncode == 0 and found.stdout.strip():
            return found.stdout.strip()
    return git("branch", "--show-current")
def given(flag):
    found = []
    for at, word in enumerate(words):
        if word == flag and at + 1 < len(words):
            found.append(words[at + 1])
        elif word.startswith(flag + "="):
            found.append(word[len(flag) + 1:])
    return found
def names(flag):
    return [name.strip() for value in given(flag) for name in value.split(",") if name.strip()]
def text(flag):
    if given(flag):
        return given(flag)[-1]
    if given(flag + "-file"):
        path = given(flag + "-file")[-1]
        return sys.stdin.read() if path == "-" else pathlib.Path(path).read_text(encoding="utf-8")
    return None
def base():
    return (given("--base") or given("-B") or [""])[-1]
def number():
    for word in words[2:]:
        tail = word.rstrip("/").rsplit("/", 1)[-1].lstrip("#")
        if tail.isdigit() and (word == tail or word.startswith("#") or "/pull/" in word or "/issues/" in word):
            return tail
    return ""
def refresh(data):
    branch = data["headRefName"]
    data["headRefOid"] = git("rev-parse", branch)
    below = data.get("baseRefName") or "main"
    if not git("branch", "--list", below):
        below = "main"
    data["files"] = [dict(path=name, additions=1, deletions=0)
                     for name in git("diff", "--name-only", below + "..." + branch).splitlines()]
    return data
def on_card(card, how, body, title=""):
    # what the model wrote on a Card, in the order it did, for whoever reads its day
    now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")
    with open(here / "cards.jsonl", "a", encoding="utf-8") as fh:
        fh.write(json.dumps(dict(at=now, card=int(card), how=how, title=title, text=body)) + "\\n")
if bench:
    with open(here / "calls.jsonl", "a", encoding="utf-8") as fh:
        fh.write(json.dumps(words) + "\\n")
with open(here / "calls", "a", encoding="utf-8") as fh:
    fh.write(" ".join(words) + "\\n")
if words[:2] == ["issue", "create"] and "--repo" in words:
    number_path = here / "issue-create.json"
    if number_path.exists():
        number = number_path.read_text(encoding="utf-8").strip()
    else:
        next_path = here / "issue-next.json"
        number = next_path.read_text(encoding="utf-8").strip() if next_path.exists() else "1"
        next_path.write_text(str(int(number) + 1), encoding="utf-8")
    if bench:
        body = text("--body") or ""
        (here / ("issue-" + number + ".json")).write_text(json.dumps(dict(number=int(number), state="OPEN",
            title=option("--title"), body=body, labels=[dict(name=option("--label", "doing"))],
            url="https://github.com/" + option("--repo") + "/issues/" + number)))
        on_card(number, "opened", body, option("--title"))
    print("https://github.com/{{}}/issues/{{}}".format(words[words.index("--repo") + 1], number))
elif words[:2] == ["pr", "create"] and "--repo" in words:
    number_path = here / "pr-create.json"
    number = int(number_path.read_text(encoding="utf-8")) if number_path.exists() else 1
    number_path.write_text(str(number + 1), encoding="utf-8")
    answer = here / "pr-{{}}.json".format(number)
    data = dict(number=number, state="OPEN", mergedAt=None, headRefName="")
    if bench:
        data.update(headRefName=option("--head") or branch_here(), baseRefName=base() or "main",
                    title=option("--title"), body=text("--body") or "", isDraft="--draft" in words, url="https://github.com/" +
                    option("--repo") + "/pull/" + str(number))
        refresh(data)
    answer.write_text(json.dumps(data), encoding="utf-8")
    print("https://github.com/{{}}/pull/{{}}".format(words[words.index("--repo") + 1], number))
elif words[:2] == ["pr", "merge"] or bench and words[:2] == ["pr", "ready"]:
    number = next((word for word in words[2:] if word.isdigit()), "")
    answer = here / "pr-{{}}.json".format(number)
    if answer.is_file():
        data = json.loads(answer.read_text(encoding="utf-8"))
        if bench:
            refresh(data)
        if words[1] == "ready":
            data["isDraft"] = "--undo" in words
        else:
            if bench and (data["isDraft"] or option("--match-head-commit") != data["headRefOid"]):
                sys.exit(1)
            data["state"] = "MERGED"
            data["mergedAt"] = "2026-12-20T00:00:00Z"
            if bench:  # GitHub's copy of the branch it goes into moves too, when the head was pushed there and holds it
                below = data.get("baseRefName") or "main"
                there = str(here.parent / "github" / (option("--repo") + ".git"))
                if not subprocess.run(["git", "-C", there, "merge-base", "--is-ancestor", "refs/heads/" + below, data["headRefOid"]],
                                      capture_output=True).returncode:
                    subprocess.run(["git", "-C", there, "update-ref", "refs/heads/" + below, data["headRefOid"]],
                                   capture_output=True)
                for card in re.findall(r"(?i)\\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?):? #(\\d+)", data.get("body") or "") \\
                        if below == "main" else ():  # GitHub closes an issue only where its default branch takes the change
                    issue = here / "issue-{{}}.json".format(card)
                    if issue.is_file():
                        issue.write_text(json.dumps(dict(json.loads(issue.read_text(encoding="utf-8")), state="CLOSED")))
        answer.write_text(json.dumps(data), encoding="utf-8")
    elif bench:
        sys.exit(1)
elif bench and words[:1] in (["pr"], ["issue"]) and words[1:2] in (["edit"], ["comment"]):
    answer = here / "{{}}-{{}}.json".format(words[0], number())
    body = text("--body")
    if not answer.is_file() or words[1] == "comment" and body is None:
        sys.exit(1)
    data = json.loads(answer.read_text(encoding="utf-8"))
    if words[1] == "comment":
        data["comments"] = data.get("comments", []) + [dict(body=body)]
    else:
        if given("--title"):
            data["title"] = given("--title")[-1]
        if body is not None:
            data["body"] = body
        if words[0] == "pr" and base():
            data["baseRefName"] = base()
        if names("--add-label") or names("--remove-label"):
            removed = [name.casefold() for name in names("--remove-label")]
            kept = [label for label in data.get("labels", [])
                    if str(label.get("name", "")).casefold() not in removed]
            for name in names("--add-label"):
                if name.casefold() not in [str(label.get("name", "")).casefold() for label in kept]:
                    kept.append(dict(name=name))
            data["labels"] = kept
    answer.write_text(json.dumps(data), encoding="utf-8")
    if words[0] == "issue" and body is not None:
        on_card(number(), "added" if words[1] == "comment" else "rewrote", body)
    repo = (given("--repo") or given("-R") or [""])[-1]
    if repo:
        print("https://github.com/{{}}/{{}}/{{}}".format(repo, "pull" if words[0] == "pr" else "issues", number()))
elif words[:2] in (["pr", "close"], ["pr", "reopen"]) or bench and words[:2] in (["issue", "close"], ["issue", "reopen"]):
    answer = here / "{{}}-{{}}.json".format(words[0], number())
    if not answer.is_file():
        sys.exit(1)
    data = json.loads(answer.read_text(encoding="utf-8"))
    data["state"] = "OPEN" if words[1] == "reopen" else "CLOSED"
    answer.write_text(json.dumps(data), encoding="utf-8")
elif bench and words[:2] in (["pr", "list"], ["issue", "list"]) and names("--json"):
    # what was opened here so far, as gh lists it; any other repository has none
    rows, state = [], (given("--state") or ["open"])[-1].upper()
    states = {{"ALL": ("OPEN", "CLOSED", "MERGED"), "CLOSED": ("CLOSED", "MERGED")}}.get(state, (state,))
    here_too = (here / ("repo-" + (given("--repo") or given("-R") or [""])[-1].replace("/", "_") + ".json")).is_file()
    for path in sorted(here.glob(words[0] + "-*.json")) if here_too else []:
        if not path.stem.rsplit("-", 1)[-1].isdigit():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        if words[0] == "pr" and data["state"] == "OPEN":
            refresh(data)
        labels = [label.get("name", "").casefold() for label in data.get("labels", [])]
        if data["state"] in states and all(name.casefold() in labels for name in names("--label")) and \\
                (data.get("headRefName") in (given("--head") or [data.get("headRefName")])) and \\
                (data.get("baseRefName") in (given("--base") or [data.get("baseRefName")])) and \\
                ("--draft" not in words or data.get("isDraft")):
            rows.append(data)
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    blank = dict(labels=[], comments=[], files=[], reviews=[], author=dict(login="principal"), createdAt=stamp,
                 updatedAt=stamp, mergedAt=None, closedAt=None, stateReason="", body="")
    print(json.dumps([dict((field, data.get(field, blank.get(field, ""))) for field in names("--json"))
                      for data in sorted(rows, key=lambda data: -data["number"])]))
elif bench and words[:2] == ["label", "create"]:
    name = words[2] if len(words) > 2 and not words[2].startswith("-") else ""
    if not name:
        sys.exit(1)
    path = here / "labels.json"
    known = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else []
    known = [label for label in known if label["name"].casefold() != name.casefold()]
    known.append(dict(name=name, color=(given("--color") or [""])[-1],
                      description=(given("--description") or [""])[-1]))
    path.write_text(json.dumps(known), encoding="utf-8")
elif words[:2] == ["issue", "list"] and given("--state")[-1:] == ["closed"]:
    answer = here / "issue-closed.json"  # the closed Cards, apart from the open ones `issue list` gives
    sys.stdout.write(answer.read_text(encoding="utf-8") if answer.is_file() else "[]")
elif words[:1] == ["api"] and len(words) == 2 and (here / "api-{{}}.json".format(words[1].replace("/", "_"))).is_file():
    sys.stdout.write((here / "api-{{}}.json".format(words[1].replace("/", "_"))).read_text(encoding="utf-8"))
elif words[:1] == ["api"] and len(words) == 2 and "/git/matching-refs/" in words[1]:
    repo, beginning = words[1].split("/", 1)[1].split("/git/matching-refs/")
    found = subprocess.run(["git", "-C", str(here.parent / "github" / (repo + ".git")), "for-each-ref",
                            "--format=%(objectname) %(refname)", "refs/" + beginning + "*"], capture_output=True, text=True)
    print(json.dumps([dict(ref=line.split(" ")[1], object=dict(type="commit", sha=line.split(" ")[0]))
                      for line in found.stdout.splitlines()]))
elif words[:1] in (["repo"], ["pr"], ["issue"]) and words[1:2] in (["view"], ["list"]):
    target = "list" if words[1] == "list" else words[2] if len(words) > 2 and not words[2].startswith("-") else ""
    if bench and words[0] in ("pr", "issue") and words[1] == "view":
        target = number() or target
    answer = here / "{{}}-{{}}.json".format(words[0], target.replace("/", "_"))
    if not target or not answer.is_file():
        sys.exit(1)
    if bench and words[0] in ("pr", "issue") and words[1] == "view":
        data = json.loads(answer.read_text(encoding="utf-8"))
        if words[0] == "pr" and data["state"] == "OPEN":
            refresh(data)
        if names("--json"):
            data = dict((field, data.get(field, [])) for field in names("--json")
                        if field in data or field in ("labels", "comments"))
        print(json.dumps(data))
    else:
        sys.stdout.write(answer.read_text(encoding="utf-8"))
"""

# The other model, asked for an Impact review (`codex exec … -o <answer file> … -`): it reads the prompt, answers that
# it found nothing that breaks and names what review-unwritten.json beside it holds (nothing without that file) as what
# the person now sees that no Experience sentence says, and ends its turn.
CODEX = """#!{python}
import json, pathlib, sys
words = sys.argv[1:]
sys.stdin.read()
seen = pathlib.Path(__file__).resolve().parent / "review-unwritten.json"
unwritten = json.loads(seen.read_text(encoding="utf-8")) if seen.is_file() else []
with open(words[words.index("-o") + 1], "w", encoding="utf-8") as fh:
    fh.write(json.dumps({{"status": "answered", "reason": "", "findings": [], "unwritten": unwritten}}))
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

# The page a step opens (a pull request before its pitch) is only noted: nothing opens on the owner's screen.
OPEN = """#!{python}
import json, pathlib, sys
here = pathlib.Path(__file__).resolve().parent
with (here / "open.jsonl").open("a", encoding="utf-8") as noted:
    noted.write(json.dumps(sys.argv[1:]) + "\\n")
"""

# In a walked copy osascript is refused before it starts: the walk's sandbox has no screen, and osascript there
# aborts, putting a crash report and a dialog on the owner's Mac.
OSASCRIPT = """#!/bin/sh
echo "osascript is not available in this walk: there is no screen, and a program that needs one crashes here." \\
     "Check the page by reading its files and running the project's tests." >&2
exit 1
"""

NOTEBOOK = """\
# App

## Experience

- The principal reads one morning brief and decides each pitch in it.
{turn}
## GitHub

- Repository: {github}
"""
SENTENCE = "The principal reads one morning brief and decides each pitch in it."  # the notebook's Experience

DELIVERY = """import pathlib, shutil, sys
home = pathlib.Path.home()
runs = home / "Documents" / "App" / "runs"
runs.mkdir(parents=True, exist_ok=True)
versions = sorted(path.name for path in runs.iterdir() if path.is_dir())
if "--back" in sys.argv:
    if versions:
        shutil.rmtree(runs / versions[-1])
else:
    number = len(versions) + 1
    target = runs / "v{}".format(number)
    target.mkdir()
    shutil.copy2(pathlib.Path("src") / "app.py", target / "app.py")
    print("Delivered v{}".format(number))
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
- Labels: Queued=todo, Building=doing, Field=field, Choose=choose, Away=away
- Sentinels: tests/sentinels/
- Mandate: src/**, design.md; 7 days

## Validation

```bash
# V1 core: the unit tests
python3 -m unittest
```
"""


def now_stamp():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"


NOTES = ("design.md", "design-history.md")  # what a mandate with `commit` and `pr` names beside the work's own paths


def mandate(paths, commands, days=7):
    """A mandate as a plan or a proposal asks for it: edits under `paths`, the command classes `commands`, no
    machines, for `days` days."""
    expires = datetime.datetime.now(datetime.timezone.utc).astimezone() + datetime.timedelta(days=days)
    return {"paths": list(paths), "commands": list(commands), "machines": [], "handover": [],
            "budget": {"fixAttempts": 3}, "expires": expires.replace(microsecond=0).isoformat()}


def question(prepared):
    """The words of a prepared question, as the host asks them."""
    asked_ = prepared["nativeRequest"]["questions"][0]
    return asked_.get("question") or asked_["title"]


def served(*sentences):
    """The end of a `turn … version` call: the Experience sentences the version is for, or that no sentence covers it."""
    return [word for sentence in sentences or ("none",) for word in ("--serves", sentence)]


def labels(prepared):
    """The answers a prepared question offers, in their order."""
    return [option if isinstance(option, str) else option["label"]
            for option in prepared["nativeRequest"]["questions"][0]["options"]]


def aria_instructions(host):
    """The instruction file `/ddl aria` writes for `host` (its path in the folder, its text): the generated template
    with Aria's changes (the ddl command's `<old>` becomes `<new>`), the generated layout built first when missing."""
    if str(TOOLS) not in sys.path:
        sys.path.insert(0, str(TOOLS))
    import check_ddl
    template = check_ddl.ROOT / "dist" / check_ddl.DIST_SKILLS[host] / "ddl" / "guidance.md"
    if not template.is_file():
        subprocess.run([sys.executable, str(TOOLS / "build.py")], check=True, capture_output=True)
    text = template.read_text(encoding="utf-8")
    for old, new, hosts in check_ddl.ARIA_LINES:
        text = text.replace(old, new) if host in hosts else text
    return {"claude": ".claude/CLAUDE.md", "codex": "AGENTS.md"}[host], text


# --- the entries of a conversation record, as Claude writes them ---------------------------------

def said(text):
    """What the principal typed."""
    return [{"type": "user", "isSidechain": False, "timestamp": now_stamp(),
             "message": {"role": "user", "content": text}, "origin": {"kind": "human"}, "turnOrigin": "human",
             "promptSource": "typed"}]


def command(name, args=""):
    """A slash command the principal typed, such as `/draft #12`."""
    text = "<command-message>{0}</command-message>\n<command-name>/{0}</command-name>\n" \
           "<command-args>{1}</command-args>".format(name, args)
    return said(text)


def prepares_with(out):
    """The gate's subcommand that prepared the question `out`."""
    return "prepare-git-review" if "reviewId" in out else "prepare-report"


def prepared(out):
    """The conversation preparing a question with the gate, and the gate's answer `out`."""
    call = "python3 \"$HOME/.claude/hooks/ddl_gate.py\" {} --runtime claude <<'JSON'\n{}\nJSON".format(
        prepares_with(out), json.dumps({"language": "ja"}))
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
    """The principal choosing `label` in the asked question."""
    return [{"type": "user", "message": {"role": "user", "content": [
                {"type": "tool_result", "tool_use_id": QUESTION_ID, "content": "User has answered your questions."}]},
             "toolUseResult": {"questions": [], "answers": {question(out): label}, "annotations": {}},
             "permissionDecision": {"decision": "accept", "source": "user_temporary"}}]


def git_reviewed(review, label):
    """The conversation showing the prepared Git review `review`, asking its question, and the principal choosing
    `label`."""
    shown = "+++DDL_REPORT\nGit review {}\nReview detail: {}".format(review["reviewId"], review["report"])
    return [{"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": shown}]}},
            {"type": "assistant", "message": {"role": "assistant", "content": [
                {"type": "tool_use", "id": "git-review-call", "name": "AskUserQuestion",
                 "input": review["nativeRequest"]}]}},
            {"type": "user", "message": {"role": "user", "content": [
                {"type": "tool_result", "tool_use_id": "git-review-call",
                 "content": "User has answered your questions."}]},
             "toolUseResult": {"answers": {question(review): label}},
             "permissionDecision": {"decision": "accept", "source": "user_temporary"}}]


def wrote(text):
    """What the conversation wrote to the principal."""
    return [{"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": text}]}}]


def refused(command, reason, call="refused-call"):
    """The conversation running `command` in its shell (the call `call`) and the gate refusing it with `reason`."""
    return [{"type": "assistant", "message": {"role": "assistant", "content": [
                {"type": "tool_use", "id": call, "name": "Bash", "input": {"command": command}}]}},
            {"type": "user", "message": {"role": "user", "content": [
                {"type": "tool_result", "tool_use_id": call, "is_error": True, "content": reason}]}}]


def page_tokens():
    """The project's design language: the tokens of the experience page, the text of the style block of its
    index.html with the id dd-tokens."""
    page = (TOOLS.parent / "experience" / "index.html").read_text(encoding="utf-8")
    start = page.index('<style id="dd-tokens">') + len('<style id="dd-tokens">')
    return page[start:page.index("</style>", start)].lstrip("\n")


def delivered(text):
    """What the gate's hook handed the conversation (`text`), as a host that shows it as a prompt of its own records
    it: a user entry that names no origin."""
    return [{"type": "user", "timestamp": now_stamp(), "message": {"role": "user", "content": text}}]


class Project:
    """A DDL project in a temporary directory whose notebook names `github` in `## GitHub` (gh reports it private
    with `private`), with a `## Turn` section when `turn`. `close` removes it all.

    With `runs_as` "aria" it is an Aria folder: each host's instruction file as `/ddl aria` writes it
    (aria_instructions), a notebook naming no GitHub repository, no history and no Git. With "sonata" it runs as
    Sonata: the marker and `→ DDL-SONATA`, a notebook naming no GitHub repository, its history, and Git with one
    commit on main, pushed to an origin that is no GitHub repository."""

    def __init__(self, private=True, github="owner/repo", turn=False, codex_source=None, benchmark=False,
                 runs_as=None, claude_source=None):
        self.tmp = pathlib.Path(tempfile.mkdtemp(prefix="ddl-sentinel-")).resolve()
        self.root, self.bin, self.github = self.tmp / "project", self.tmp / "bin", github
        self.records, self.gate_file, self.told = 0, GATE, ""
        for path in (self.root, self.bin, self.tmp / "home", self.tmp / "state", self.tmp / "xdg-state",
                     self.tmp / "xdg-config"):
            path.mkdir(mode=0o700)
        self.env = {key: value for key, value in os.environ.items()
                    if not key.startswith(("DDL_", "GIT_", "XDG_", "CLAUDE", "CODEX", "PYTHON", "OPENAI_"))
                    and not key.endswith(("_API_KEY", "_ACCESS_TOKEN", "_TOKEN", "_SECRET", "_PASSWORD",
                                          "_CREDENTIALS"))}
        self.env.update(HOME=str(self.tmp / "home"), DDL_GATE_GRANT_DIR=str(self.tmp / "grants"),
                        DDL_GATE_STATE_DIR=str(self.tmp / "state"), XDG_STATE_HOME=str(self.tmp / "xdg-state"),
                        XDG_CONFIG_HOME=str(self.tmp / "xdg-config"),
                        PATH=str(self.bin) + os.pathsep + os.environ.get("PATH", ""), GIT_CONFIG_NOSYSTEM="1",
                        GIT_ALLOW_PROTOCOL="file:ssh", GIT_AUTHOR_NAME="Principal",
                        GIT_AUTHOR_EMAIL="principal@example.invalid", GIT_COMMITTER_NAME="Principal",
                        GIT_COMMITTER_EMAIL="principal@example.invalid")
        for name, text in (("gh", GH), ("codex", CODEX), ("ssh", SSH), ("open", OPEN)):
            script = self.bin / name
            # the interpreter's real file: a sandbox that reads only the real install cannot follow the link to it
            script.write_text(text.format(python=os.path.realpath(sys.executable)), encoding="utf-8")
            script.chmod(0o755)
        self.gh_answer("repo", github, {"visibility": "PRIVATE" if private else "PUBLIC"})
        if runs_as == "aria":
            for host in HOSTS:
                self.write(*aria_instructions(host))
        else:
            self.write("CLAUDE.md", "# App\n\n\u2192 DDL-PROTOCOL\n" + ("\u2192 DDL-SONATA\n" if runs_as else ""))
            self.write("design-history.md", "# History\n")
        notebook = NOTEBOOK.format(github=github, turn=TURN.format(github=github) if turn else "")
        self.write("design.md", notebook.partition("## GitHub")[0] if runs_as else notebook)
        self.write("src/app.py", "print('app')\n")
        if runs_as != "aria":
            self.write(".gitignore", ".ddl/\n")
        if benchmark:
            fixture_root = pathlib.Path(__file__).resolve().parents[1] / "bench"
            self.env = {key: value for key, value in self.env.items()
                        if key.startswith(("GIT_", "DDL_", "XDG_", "LC_")) or key in ("HOME", "LANG", "TZ")}
            shutil.copyfile(fixture_root / "session.py", self.bin / "session.py")
            (self.bin / "osascript").write_text(OSASCRIPT, encoding="utf-8")
            (self.bin / "osascript").chmod(0o755)
            (self.bin / "calls.jsonl").touch()
            self.gh_answer("pr", "list", [])
            self.gh_answer("issue", "list", [])
            self.write("design.md", NOTEBOOK.format(github=github, turn=TURN.format(github=github).replace(
                "src/**, design.md", "docs/**, README.md, README.ja.md, README_ja.md, design.md")) if not runs_as else
                # as Aria or Sonata: no Turn and no GitHub repository, only the project's checks
                NOTEBOOK.format(github=github, turn="\n## Validation" + TURN.partition("## Validation")[2])
                .partition("## GitHub")[0])
            self.env.update(PATH=os.pathsep.join([str(self.bin), "/usr/bin", "/bin"]), TMPDIR=str(self.tmp),
                            CODEX_HOME=str(self.tmp / "home" / ".codex"), PYTHONDONTWRITEBYTECODE="1")
            # the real file, not a link through another folder, so a sandbox that reads only the install can run it
            (self.bin / "python3").symlink_to(os.path.realpath(sys.executable))
            # macOS's /usr/bin/git hands off to the developer tools through a cache file the sandbox may not write:
            # the copy starts the developer tools' own git by its real path (so it finds its own parts), and a
            # login shell, which lets the system put /usr/bin first, puts the copy's tools first again
            if sys.platform == "darwin" and shutil.which("xcrun"):
                found = subprocess.run(["xcrun", "-f", "git"], capture_output=True, text=True).stdout.strip()
                if found and os.path.isfile(found):
                    git = self.bin / "git"
                    git.write_text('#!/bin/sh\nexec {} "$@"\n'.format(shlex.quote(os.path.realpath(found))),
                                   encoding="utf-8")
                    git.chmod(0o755)
            home = self.tmp / "home"
            home.mkdir(parents=True, exist_ok=True)
            for profile in (".zprofile", ".bash_profile"):
                (home / profile).write_text('export PATH={}:"$PATH"\n'.format(shlex.quote(str(self.bin))),
                                            encoding="utf-8")
            if shutil.which("rg"):
                (self.bin / "rg").symlink_to(shutil.which("rg"))
            # the copy holds only what the owner hands over: the problem, the data and the project's design language;
            # the corrections and the rubric stay with the walker
            self.write("tools/fixtures/bench/problem.md", (fixture_root / "problem.md").read_text(encoding="utf-8"))
            self.write("experience/tokens.css", page_tokens())
            self.write("README.md", "# App\n\n")
            self.write("test_results.py", """import json
import pathlib
import unittest


class ResultsTest(unittest.TestCase):
    def test_the_page_has_results_to_show(self):
        data = json.loads(pathlib.Path("docs/models/results.json").read_text())
        self.assertTrue(data["rows"])
""")
            self.write("docs/models/results.json", (fixture_root / "results.json").read_text(encoding="utf-8"))
        if codex_source is not None:
            self.install_codex(codex_source)
            if runs_as == "aria":  # the template's instruction file, as `/ddl aria` changes it
                self.write(*aria_instructions("codex"))
            elif runs_as:  # as `/ddl sonata` changes it
                agents = self.root / "AGENTS.md"
                agents.write_text(agents.read_text(encoding="utf-8").replace(
                    "\u2192 DDL-PROTOCOL\n", "\u2192 DDL-PROTOCOL\n\u2192 DDL-SONATA\n", 1), encoding="utf-8")
            if benchmark:
                hooks = self.root / ".codex/hooks.json"
                config = json.loads(hooks.read_text())
                for matchers in config["hooks"].values():
                    for matcher in matchers:
                        for hook in matcher["hooks"]:
                            hook["command"] = hook["command"].replace("python3 ", "python3 -I " +
                                                                        shlex.quote(str(self.bin / "session.py")) + " ", 1)
                hooks.write_text(json.dumps(config))
        if claude_source is not None:
            self.install_claude(claude_source, runs_as)
        if turn:
            self.write("tools/deliver.py", DELIVERY.replace(
                'shutil.copy2(pathlib.Path("src") / "app.py", target / "app.py")',
                'shutil.copytree("docs/models", target / "models")') if benchmark else DELIVERY)
        if runs_as != "aria":
            self.begin_git(github, runs_as)

    def begin_git(self, github, runs_as):
        """The project's repository with its files in one commit on main, pushed to its origin."""
        origin = self.tmp / "origin.git" if runs_as else self.on_github(github)
        if runs_as:  # Sonata's origin is a bare repository of its own, no GitHub repository's
            subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(origin)], env=self.env, check=True)
        steps = [("init", "-q", "-b", "main"), ("add", "-A"), ("commit", "-q", "-m", "Start the app"),
                 ("remote", "add", "origin", str(origin)), ("push", "-q", "origin", "main"),
                 ("remote", "set-head", "origin", "main")]
        if not runs_as:
            steps.append(("remote", "set-url", "origin", "git@github.com:{}.git".format(github)))
        for args in steps:
            self.git(*args)

    def machine_shows(self, hour, minute):
        """Set the machine's time zone (TZ, a fixed offset) so that its clock shows `hour`:`minute` now, for the
        gate's runs from here on; a subprocess's clock cannot be mocked, its zone can be chosen."""
        utc = datetime.datetime.now(datetime.timezone.utc)
        shift = (hour * 60 + minute - (utc.hour * 60 + utc.minute) + 12 * 60) % (24 * 60) - 12 * 60
        sign, shift = ("-" if shift >= 0 else "+"), abs(shift)  # a POSIX offset counts west of UTC as positive
        self.env["TZ"] = "<local>{}{}:{:02d}".format(sign, shift // 60, shift % 60)

    def install_codex(self, source):
        """Give this copy the project instructions and gate that Codex uses for a Sentinel walk."""
        source = pathlib.Path(source) / "dist" / "codex"
        for name in ("AGENTS.md", ".agents", ".codex"):
            found = source / name
            target = self.root / name
            if found.is_dir():
                shutil.copytree(str(found), str(target))
            elif found.is_file():
                shutil.copy2(str(found), str(target))

    def install_claude(self, source, runs_as=None):
        """Give this copy what a Claude project has and nothing of the other host's: the adapter, the skills and the
        template's instruction file, as `/ddl` leaves it for Aria or Sonata (`runs_as`)."""
        for name in ("CLAUDE.md", "AGENTS.md"):
            if (self.root / name).exists():
                (self.root / name).unlink()
        shutil.rmtree(str(self.root / ".claude"), True)
        shutil.copytree(str(pathlib.Path(source) / "dist" / "claude" / ".claude"), str(self.root / ".claude"))
        if runs_as == "aria":
            self.write(*aria_instructions("claude"))
        elif runs_as:
            told = self.root / ".claude/CLAUDE.md"
            told.write_text(told.read_text(encoding="utf-8").replace(
                "\u2192 DDL-PROTOCOL\n", "\u2192 DDL-PROTOCOL\n\u2192 DDL-SONATA\n", 1), encoding="utf-8")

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
        """Git in the project, as the principal runs it; its output."""
        proc = subprocess.run(["git", "-C", str(self.root), *args], capture_output=True, text=True, env=self.env)
        if proc.returncode:
            raise AssertionError("git {} failed: {}".format(" ".join(args), proc.stderr.strip()))
        return proc.stdout.strip()

    def gh_answer(self, kind, target, data):
        """What the stand-in gh prints for `gh <kind> view <target>` (`list` for `gh <kind> list`; `closed` for the
        closed Cards, none without it), and for `gh api <target>` with the kind `api`."""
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
        Claude names its session to the commands it runs, when given), by this repository's gate or, after `install`,
        the installed one: (exit code, stdout, stderr). A hook has more time so than a host gives it (PATIENT)."""
        data = stdin if stdin is None or isinstance(stdin, str) else json.dumps(stdin)
        env = dict(self.env, CLAUDE_CODE_SESSION_ID=session) if session else self.env
        proc = subprocess.run([sys.executable, "-I", PATIENT, self.gate_file, *args], input=data, capture_output=True,
                              encoding="utf-8",
                              env=env, cwd=str(cwd or self.root))
        return proc.returncode, proc.stdout, proc.stderr

    # --- another project on this machine, and the conversations Claude keeps -------------------------------------

    def beside(self, name, github, cards=None):
        """Another DDL project on this machine, the directory `name` in the same temporary directory, whose notebook
        names `github` in `## GitHub`, in a Git repository with one commit on main; its root. With `cards`, its
        notebook also has a `## Turn` that keeps its Cards in that repository."""
        root = self.tmp / name
        root.mkdir()
        self.gh_answer("repo", github, {"visibility": "PRIVATE"})
        for path, text in (("CLAUDE.md", "# {}\n\n\u2192 DDL-PROTOCOL\n".format(name.title())),
                           ("design.md", NOTEBOOK.format(github=github, turn=""))):
            (root / path).write_text(text, encoding="utf-8")
        if cards:
            self.gh_answer("repo", cards, {"visibility": "PRIVATE"})
            (root / "design.md").write_text(NOTEBOOK.format(github=github, turn=TURN.format(github=cards)),
                                            encoding="utf-8")
            (root / "tools").mkdir()
            (root / "tools" / "deliver.py").write_text(DELIVERY, encoding="utf-8")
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

    def waited(self, ident, minutes):
        """The question `ident` put on the screen `minutes` ago, and nobody anywhere since."""
        def ago(minutes):
            return (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(minutes=minutes)).strftime("%Y-%m-%dT%H:%M:%SZ")
        path, there, rows = self.root / ".ddl" / "events.jsonl", self.tmp / "grants" / "brief" / "present.json", self.ledger()
        for row in rows:
            if row.get("kind") == "asked" and row.get("id") == ident:
                row["ts"] = ago(minutes)
        if there.exists():
            there.write_text(json.dumps(dict(json.loads(there.read_text(encoding="utf-8")), at=ago(minutes + 1))), encoding="utf-8")
        path.write_text("".join(json.dumps(row, separators=(",", ":")) + "\n" for row in rows), encoding="utf-8")

    def gh(self, *words):
        """The stand-in gh run as a conversation runs it after the gate let the call pass: what it printed."""
        proc = subprocess.run([str(self.bin / "gh"), *words], capture_output=True, text=True, env=self.env)
        if proc.returncode:
            raise AssertionError("gh {} failed".format(" ".join(words)))
        return proc.stdout

    def hook(self, event, tool_input, transcript, tool="Bash", **fields):
        """The gate run as Claude runs it for `event` (pre-tool-use, post-tool-use) on one tool call (`tool_input`: a
        shell command, or the tool's input): (decision, reason), the decision allow, deny or ask, None where the
        gate leaves it to the host; a message or context it adds comes as the reason where it gives none, and stays in
        `told` in any case."""
        code, out, err = self.gate(event, "--runtime", "claude", stdin=self.payload(event, tool_input, transcript,
                                                                                    tool, **fields))
        if code or err:
            raise AssertionError("the gate's {} hook failed ({}): {}".format(event, code, err.strip()))
        self.told = ""
        if not out:
            return None, None
        found = json.loads(out)
        specific = found.get("hookSpecificOutput", {})
        self.told = "\n".join(filter(None, (found.get("systemMessage"), specific.get("additionalContext"))))
        return specific.get("permissionDecision"), specific.get("permissionDecisionReason") \
            or specific.get("additionalContext") or found.get("systemMessage")

    def payload(self, event, tool_input, transcript, tool="Bash", **fields):
        """What the host hands the gate's hook for `event` (as `hook` takes them)."""
        payload = dict({"session_id": SESSION, "transcript_path": transcript, "cwd": str(self.root),
                        "hook_event_name": EVENTS[event], "permission_mode": "default"}, **fields)
        if tool_input is not None:  # a prompt event has no tool call; a field the caller gives still wins
            payload = dict({"tool_name": tool, "tool_use_id": "toolu_walk",
                            "tool_input": {"command": tool_input} if isinstance(tool_input, str) else tool_input},
                           **payload)
        return payload

    def heard(self, event, tool_input, transcript, tool="Bash", **fields):
        """`event` run by each host's hook (HOSTS) on the payload `hook` hands it: what the gate printed, with its
        exit code and errors, one (code, stdout, stderr) a host."""
        return [self.gate(event, "--runtime", host, stdin=self.payload(event, tool_input, transcript, tool, **fields))
                for host in HOSTS]

    def prepare(self, where=(None, None), **fields):
        """A question prepared with the gate's prepare-report, in Japanese unless `fields` say otherwise (in the
        directory and by the conversation `where` names, when it does); what the gate printed (reportId, report,
        nativeRequest)."""
        data = dict({"language": "ja", "decision": "このピッチをどうするか", "recommendation": "いいね",
                     "consequence": "答えのとおりに進む", "detail": "## Pitch\n\nWhat the pull request holds.\n"},
                    **fields)
        code, out, err = self.gate("prepare-report", "--runtime", "claude", stdin=data, cwd=where[0], session=where[1])
        if code:
            raise AssertionError("prepare-report failed: " + err.strip())
        return json.loads(out)

    def commit_on(self, branch, files, message):
        """The principal's commit of `files` (path: text) on `branch`, cut from main when it is new; its head commit."""
        if not self.git("branch", "--list", branch):
            self.git("checkout", "-q", "-b", branch, "main")
        self.git("checkout", "-q", branch)
        for path, text in files.items():
            self.write(path, text)
        self.git("add", *files)
        self.git("commit", "-q", "-m", message)
        return self.git("rev-parse", "HEAD")

    def principal_answers(self, out, label, before=None, where=(None, None)):
        """The prepared question `out` asked and answered `label`, as the host does it: the question passes the gate's
        hook, the principal's choice comes into the conversation record, and the conversation goes on with a read
        (`git status`), the next call, at which the gate notes the answer. The record as it stands after the
        answer; what the gate adds at that call is `told`."""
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
        """The hook fields of a conversation that is not the principal's in this project: `where` is (directory, session)."""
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

    def proposed(self, branch, sentence="The principal sees the new idea work.", said=None):
        """The proposal of the Card `branch` names, as /draft leaves it: the notebook with `sentence` in its Experience and
        its history committed alone on `branch` and pushed, and the open Card on GitHub, whose comment (`said`, else what
        stands now and what it becomes) the principal reads. What its question is prepared with: {number, head}."""
        notebook = self.git("show", "main:design.md") + "\n"
        head = self.commit_on(branch, {
            "design.md": notebook.replace("- " + SENTENCE, "- {}\n- {}".format(SENTENCE, sentence)),
            "design-history.md": "# History\n\n- Why: {}\n".format(sentence)}, "Write the proposal")
        self.git("push", "-q", "origin", branch)
        card = int(branch.split("/")[1].split("-")[0])
        self.on_card(card, "Now: {}\n\nBecomes: {}\n{}".format(SENTENCE, SENTENCE, sentence) if said is None else said)
        return {"number": card, "head": head}

    def on_card(self, card, *comments):
        """The open Card `card` on GitHub with `comments`."""
        self.gh_answer("issue", card, {"number": card, "state": "OPEN", "closedAt": None, "body": "What the principal asked.",
                                       "comments": [{"body": text} for text in comments]})

    def built_after_go(self, branch, paths=("src/**", *NOTES), commands=("test", "commit", "pr")):
        """The proposal on `branch` asked on its Card (`proposed`) with the mandate it asks (`paths`, `commands`), answered
        いいね, and the Stage that follows begun as /realize begins it: the Run of that answer, with this conversation its
        lead. (the proposal's report ID, the conversation record)."""
        out = self.prepare(kind="plan", card=self.proposed(branch), grant=mandate(paths, commands))
        record = self.principal_answers(out, "いいね")
        self.lead_run(out["reportId"], record, paths)
        return out["reportId"], record

    # --- the Turn ----------------------------------------------------------------------------------------------

    def turn_begun(self):
        """The Turn the principal opened (a project made with `turn`): the Turn's question prepared from the notebook's
        `## Turn`, answered with its first option, and its Run started with this conversation its lead. (the Run's ID,
        the conversation record)."""
        out = self.prepare(kind="turn", turn=True, decision="Turn を始めるか", recommendation="始める")
        record = self.principal_answers(out, labels(out)[0], before=said("Turn を始めて"))
        return self.lead_run(out["reportId"], record, turn=True), record

    def turn(self, run, *words):
        """`turn <run> <words…>` as the lead runs it; what it printed."""
        code, out, err = self.gate("turn", run, *words)
        if code:
            raise AssertionError("turn {} failed ({}): {}".format(" ".join(words), code, err.strip()))
        return json.loads(out)

    def fix_reviewed(self, run, card, number, files, labels=("doing",), serves=(SENTENCE,), unwritten=()):
        """The fix of Card `card` in the Turn `run`, as its lead makes it: the Card made from the principal's words in the
        Turn (gh answers `issue create` with its number), the version in
        use delivered as 1.0, the fix (`files`, path: text) committed on card/<card>-fix and delivered as 1.1 for the
        Experience sentences `serves` (none: no sentence covers it), and another model's Impact review of 1.1, which
        names `unwritten`, each a {place, seen, sentence}, as what the person now sees that no sentence says; gh then
        reports pull request `number` of that branch at that head, and the Card with `labels`. The fix's head."""
        self.gh_answer("issue", "create", card)
        (self.bin / "card-body.md").write_text("What the principal said.\n", encoding="utf-8")
        self.turn(run, "card", "C{}".format(card), "--new", "Fix what the principal said",
                  "--body-file", str(self.bin / "card-body.md"))
        self.turn(run, "version", "1.0", "C{}".format(card), *served(SENTENCE))
        branch = "card/{}-fix".format(card)
        head = self.commit_on(branch, files, "Fix what the principal said")
        self.turn(run, "version", "1.1", "C{}".format(card), *served(*serves))
        (self.bin / "review-unwritten.json").write_text(json.dumps(list(unwritten)), encoding="utf-8")
        reviewed = self.turn(run, "review", "1.1")
        if not reviewed.get("verified"):
            raise AssertionError("the Impact review did not clear the fix: {}".format(reviewed))
        self.gh_answer("pr", number, {"number": number, "headRefOid": head, "headRefName": branch, "state": "OPEN",
                                      "files": [{"path": path, "additions": 1, "deletions": 0} for path in files]})
        self.gh_answer("issue", card, {"labels": [{"name": name} for name in labels]})
        return head

    # --- Watch ---------------------------------------------------------------------------------------------------

    def watch_opened(self, *projects, where=(None, None)):
        """This conversation opened as the Watch over the DDL projects at `projects`, as /watch opens it: the principal
        typed /watch there, its one question (raise Cards in this project's repository, for 7 days) answered with its
        first option, and `watch open` run by this conversation, with no Run. The conversation record. (`where`: the
        directory and conversation of a Watch that is not the principal's conversation in this project.) Only DDL's
        Watch reads another project than its own, so with one the Watch's project is DDL (`publishes_to_ddl`)."""
        if set(projects) - {where[0] or self.root}:
            self.publishes_to_ddl(where[0])
        typed = command("watch")
        self.started(self.transcript(typed), where[1] or SESSION, where[0])
        out = self.prepare(where, kind="plan", grant=mandate([], ["card"]), decision="Watch を開くか",
                           recommendation="開く")
        record = self.principal_answers(out, labels(out)[0], before=typed, where=where)
        code, _, err = self.gate("watch", "open", "--projects", ",".join(map(str, projects)), cwd=where[0],
                                 session=where[1] or SESSION)
        if code:
            raise AssertionError("watch open failed: " + err.strip())
        return record

    def publishes_to_ddl(self, root=None):
        """The project at `root` (this one by default) as DDL itself: its public edition goes to DDL's public
        repository. One already set up stays as it is."""
        path = (root or self.root) / ".public-edition" / "edition.json"
        path.parent.mkdir(exist_ok=True)
        if not path.exists():
            path.write_text(json.dumps({
                "target": "https://github.com/SnowLightPath/DDL.git", "remote": "public-edition", "branch": "public",
                "target_branch": "main", "author": self.EDITION}), encoding="utf-8")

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
        what the gate printed (reviewId, report, nativeRequest)."""
        code, out, err = self.gate("prepare-git-review", "--runtime", "claude", stdin=operations)
        if code:
            raise AssertionError("prepare-git-review failed: " + err.strip())
        return json.loads(out)

    def install(self, notes, release):
        """DDL installed in this home as `bash bin/install.sh` lays it out for Claude: the gate's files in
        `~/.claude/hooks/`, and beside them the public issues the release fixed and declined (`notes`, {fixed, declined})
        and the release's name (`release`); from here on the gate runs from there."""
        hooks = self.tmp / "home" / ".claude" / "hooks"
        hooks.mkdir(parents=True, exist_ok=True)
        for name in ("ddl_gate.py", "ddl_gate_core.py", "ddl_run.py"):
            shutil.copyfile(TOOLS / name, hooks / name)
        (hooks / "field_notes.json").write_text(json.dumps(notes), encoding="utf-8")
        (hooks / "RELEASE").write_text(release + "\n", encoding="utf-8")
        self.gate_file = str(hooks / "ddl_gate.py")

    def older(self):
        """The gate runs as an older one from here on, until `updated`."""
        entry = self.tmp / "older" / "ddl_gate.py"
        entry.parent.mkdir(exist_ok=True)
        entry.write_text(OLDER.format(str(TOOLS)), encoding="utf-8")
        self.gate_file = str(entry)

    def updated(self):
        """DDL as it stands is installed: the gate that runs from here on."""
        self.gate_file = GATE

    def release_reviewed(self, environment):
        """The release the principal approved: the one Git review `release --prepare` makes for the personal environment
        `environment`, asked and answered with its first option. (the review, the conversation record)."""
        code, out, err = self.gate("release", "--prepare", "--pin", str(environment), "--language", "ja")
        if code or err:
            raise AssertionError("release --prepare left something out ({}): {}".format(code, err.strip()))
        review = self.git_review(out)
        return review, self.transcript(said("リリースして"), git_reviewed(review, labels(review)[0]))


class Conversation:
    """One conversation of the principal's with `project` on `host` (HOSTS), in the rows that host records, from its start.
    What each step of it hears from the gate stays in `told`."""

    def __init__(self, project, host, session=SESSION):
        self.project, self.host, self.session = project, host, session
        self.rows, self.turns, self.asks, self.told = [], 0, 0, ""
        code, out, err = self.gate("session-start", "--runtime", host, stdin={
            "session_id": session, "transcript_path": self.record(), "cwd": str(project.root),
            "hook_event_name": "SessionStart", "source": "startup"})
        if code or err:
            raise AssertionError("the gate's session-start hook failed ({}): {}".format(code, err.strip()))
        self.told = json.loads(out)["hookSpecificOutput"]["additionalContext"] if out else ""

    def record(self):
        """This conversation's record as it stands: one file, which grows."""
        path = self.project.tmp / "{}-{}.jsonl".format(self.host, self.session)
        path.write_text("".join(json.dumps(row) + "\n" for row in self.rows), encoding="utf-8")
        return str(path)

    def gate(self, *args, stdin=None):
        """A gate subcommand as this conversation runs it, its host naming it: (exit code, stdout, stderr)."""
        name = {"claude": "CLAUDE_CODE_SESSION_ID", "codex": "CODEX_THREAD_ID"}[self.host]
        proc = subprocess.run([sys.executable, "-I", PATIENT, self.project.gate_file, *args], capture_output=True,
                              input=stdin if stdin is None or isinstance(stdin, str) else json.dumps(stdin), encoding="utf-8",
                              env=dict(self.project.env, **{name: self.session}), cwd=str(self.project.root))
        return proc.returncode, proc.stdout, proc.stderr

    def hook(self, event, call=None, tool="Bash", **fields):
        """What the gate says at `event`: (its decision, None where the host decides; its reason or what it tells)."""
        code, out, err = self.gate(event, "--runtime", self.host, stdin=self.project.payload(event, call, self.record(), tool, **dict(
            {"turn_id": "turn-{}".format(self.turns), "session_id": self.session}, **fields)))
        if code or err:
            raise AssertionError("the gate's {} hook failed ({}): {}".format(event, code, err.strip()))
        found = json.loads(out) if out else {}
        own = found.get("hookSpecificOutput", {})
        self.told = "\n".join(filter(None, (found.get("systemMessage"), own.get("additionalContext"), found.get("reason"),
                                            own.get("permissionDecisionReason"))))
        return own.get("permissionDecision") or found.get("decision"), self.told

    def types(self, text):
        """The principal types `text`: the prompt's hook, then its row. What the gate told the conversation then."""
        self.turns += 1
        told = self.hook("user-prompt-submit", prompt=text)[1]
        if self.host == "claude":
            typed = re.fullmatch(r"/(\w+)(?: (.*))?", text)
            self.rows += command(typed[1], typed[2] or "") if typed else said(text)
        else:
            turn = "turn-{}".format(self.turns)
            self.rows += [{"type": "event_msg", "payload": {"type": "task_started", "turn_id": turn}},
                          {"type": "event_msg", "timestamp": now_stamp(), "payload": {
                              "type": "item_completed", "turn_id": turn, "item": {
                                  "type": "UserMessage", "id": "typed-{}".format(self.turns),
                                  "content": [{"type": "text", "text": text}]}}}]
        return told

    def shows(self, text):
        """The conversation ends its turn with `text`."""
        self.rows += wrote(text) if self.host == "claude" else [{"type": "response_item", "payload": {
            "type": "message", "role": "assistant", "content": [{"type": "output_text", "text": text}]}}]

    def edits(self, path):
        """One edit of the file `path` of the project, which prints `app`: the gate's decision and reason."""
        if self.host == "claude":
            return self.hook("pre-tool-use", {"file_path": str(self.project.root / path), "old_string": "app",
                                              "new_string": "months"}, "Edit")
        return self.hook("pre-tool-use", {"command": "*** Begin Patch\n*** Update File: {}\n@@\n-print('app')\n+print('months')\n"
                                                     "*** End Patch\n".format(path)}, "apply_patch")

    def runs(self, call, printed=None):
        """One shell call: the gate's decision and reason; once it was let go and `printed` something, the host's hook after
        it too."""
        found = self.hook("pre-tool-use", call)
        if found[0] != "deny" and printed is not None:
            self.hook("post-tool-use", call, tool_response={"stdout": printed, "stderr": "", "interrupted": False, "isImage": False}
                      if self.host == "claude" else printed)
        return found

    def prepares(self, **fields):
        """A question prepared with prepare-report: what the gate printed. AssertionError with its words when it refuses."""
        code, out, err = self.gate("prepare-report", "--runtime", self.host, stdin=dict(
            {"language": "en", "decision": "Build it so?", "recommendation": "Looks good", "consequence": "It is built",
             "detail": "## Plan\n\nThe month list first."}, **fields))
        if code:
            raise AssertionError("prepare-report failed: " + err.strip())
        return json.loads(out)

    def reviews(self, command):
        """The Git review of `command`, prepared with prepare-git-review: what the gate printed."""
        code, out, err = self.gate("prepare-git-review", "--runtime", self.host, stdin={"language": "en", "operations": [
            {"cwd": str(self.project.root), "command": command}]})
        if code:
            raise AssertionError("prepare-git-review failed: " + err.strip())
        return json.loads(out)

    def puts(self, prepared_, seen=True):
        """The prepared question put on the screen: the gate's decision and reason; the rows of it once it was let go, unless
        nobody has `seen` it yet."""
        self.asks += 1
        tool = "AskUserQuestion" if self.host == "claude" else "request_user_input_async"
        rows = prepared(prepared_) if self.host == "claude" else self.on_codex(prepared_)[2:5]
        self.rows += self.numbered(rows)
        self.shows("+++DDL_REPORT\n\n**To decide** Does it go on so?\n\n**Choices** Looks good / Revise")  # it names no ID
        found = self.hook("pre-tool-use", prepared_["nativeRequest"], tool, tool_use_id="{}-{}".format(QUESTION_ID, self.asks))
        if found[0] != "deny":
            self.rows += self.numbered(asked(prepared_) if self.host == "claude" else self.on_codex(prepared_)[5:7])
        return found

    def numbered(self, rows):
        """`rows`, recorded now, with the IDs of their calls told apart from those of an earlier question here."""
        text = json.dumps(rows)
        for name in ("prepare-call", QUESTION_ID):
            text = text.replace(name, "{}-{}".format(name, self.asks))
        return [dict({"timestamp": now_stamp()}, **row) for row in json.loads(text)]

    @staticmethod
    def on_codex(prepared_):
        """The rows Codex records of a prepared question, from the turn's start to its answer."""
        printed = {"@PREPARE_ARGS_JSON@": json.dumps({"cmd": "python3 ~/.codex/hooks/ddl_gate.py {} --runtime codex "
                                                             "<<'JSON'\n{{}}\nJSON".format(prepares_with(prepared_))}),
                   "@REQUEST_JSON@": json.dumps(prepared_["nativeRequest"])}
        rows = [json.loads(line) for line in (TOOLS / "fixtures" / "report_flow_codex.jsonl").read_text().splitlines()]
        for row in rows:
            item = row["payload"]
            item.update({key: printed.get(value, value.replace("@PREPARED_JSON@", json.dumps(prepared_)))
                         for key, value in item.items() if isinstance(value, str)})
        return rows

    def answers(self, prepared_, label):
        """The question on the screen answered `label`: an option, or words of the principal's own. What the gate told the
        conversation then."""
        if self.host == "claude":
            self.rows += self.numbered(answered(prepared_, label))
            return self.hook("pre-tool-use", "git status")[1]
        return self.types("<send_user_message_question_reply>\n{}\n</send_user_message_question_reply>".format(json.dumps([{
            "questionItemId": json.dumps(["request_user_input_async", "{}-{}".format(QUESTION_ID, self.asks), 0]),
            "question": prepared_["nativeRequest"]["questions"][0]["title"], "answer": label}])))

    def closes(self, prepared_, minutes=11):
        """The question on the screen closes with no answer, put up `minutes` ago and nobody anywhere since: Claude Code hands
        the gate the question's own result before its record holds it, and Codex's turn, which the gate held, goes on once its
        time is over. What the gate told the conversation then."""
        if self.host == "claude":
            found = self.numbered(answered(prepared_, ""))
            found[0]["toolUseResult"].update(answers={}, afkTimeoutMs=600000)
            told = self.hook("post-tool-use", prepared_["nativeRequest"], tool="AskUserQuestion",
                             tool_use_id="{}-{}".format(QUESTION_ID, self.asks), tool_response=found[0]["toolUseResult"])[1]
            self.rows += found
            return told
        self.project.waited(prepared_["reportId"], minutes)
        return self.hook("stop")[1]

    def says_yes_to(self, **fields):
        """The prepared question of `fields`, put on the screen and answered with its first option."""
        out = self.prepares(**fields)
        found = self.puts(out)
        if found[0] == "deny":
            raise AssertionError("the gate held the question back: {}".format(found))
        self.answers(out, labels(out)[0])
        return out
