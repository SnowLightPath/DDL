"""The copy of DDL that Claude and Codex run on the machine where DDL itself is built.

Everywhere else an install links into the clone's `dist/`. In DDL's own source repository a program of a conversation
may write that folder, and the gate's hook runs outside the sandbox: a bad package could make the gate its own. So there
the links lead to `source/current` in the gate's store (`~/.local/state/ddl-gate/`), which nothing in a sandbox writes:
the newest commit of `main` on GitHub, fetched from GitHub into a repository beside it and built there. Neither the
clone's files nor its Git are read, so what is not in GitHub's `main` never becomes the gate.

`setup install` makes the first copy (bin/ddl_setup.py, `make`). After it the gate's hook starts, for itself and with no
click, at a prompt, at a start and after a merge (ddl_gate_core.renew_copy):

  ddl_copy.py renew   a copy of a newer `main`, when there is one; it is used once its gate answered
  ddl_copy.py back <commit> <left>
                      after `tools/build.py --back` went from `left` to `commit`: the copy of `commit` or, where it is in
                      no `main` yet, of the newest `main` without `left`; `renew` then waits until `main` moves on. In a
                      sandbox it only says where they go: the gate's hook asks for it once that call ended

A `main` that is not reached, a copy that cannot be made or one whose gate does not answer changes nothing: the one in
use stays, and `said.json` keeps the reason, which the start of a conversation in DDL's repository tells. A commit that
failed is tried again after AGAIN seconds, and at each install."""

import contextlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import time

ADDRESS = "https://github.com/{}.git"
GIT, CURRENT, SAID, LOCK = "git", "current", "said.json", "lock"
KEPT = 5  # copies: a process may still run from an earlier one
AGAIN = 3600
COPY = re.compile(r"[0-9a-f]{40}")  # a copy's folder has its commit's name: nothing else is DDL's to remove
SECONDS = {"fetch": 600, "git": 60, "build": 120, "gate": 30}
CHECKED = "dist/.checked"  # in a copy whose gates answered
HOOKS = {"claude": "dist/claude/.claude/hooks", "codex": "dist/codex/.codex/hooks"}


def ran(words, kind, folder=None, given=None, env=None):
    """What a program printed; ValueError with its last line when it failed or took too long."""
    clean = {name: value for name, value in os.environ.items() if not name.startswith("GIT_")}
    try:
        done = subprocess.run([str(word) for word in words], cwd=folder, input=given, capture_output=True, encoding="utf-8",
                              errors="replace", timeout=SECONDS[kind], env=dict(clean, GIT_TERMINAL_PROMPT="0", **env or {}),
                              **({} if given is not None else {"stdin": subprocess.DEVNULL}))
    except subprocess.TimeoutExpired:
        raise ValueError(f"{kind}: no end within {SECONDS[kind]} s") from None
    if done.returncode:
        raise ValueError(f"{kind}: " + ((done.stderr or done.stdout).strip().splitlines() or ["exit " + str(done.returncode)])[-1][:300])
    return done.stdout.strip()


def git(folder, *words, kind="git"):
    return ran(["git", "-c", "core.hooksPath=/dev/null", "-c", "gc.auto=0", "--git-dir", folder / GIT, *words], kind)


def said(folder):
    """What is kept beside the copies: {repository, current, left, out: [{commit, at}], failed: {commit, why, at}}."""
    try:
        found = json.loads((folder / SAID).read_text(encoding="utf-8"))
        return found if isinstance(found, dict) else {}
    except (OSError, ValueError):
        return {}


def say(folder, state):
    new = folder / (SAID + ".new")
    new.write_text(json.dumps(state, indent=1), encoding="utf-8")
    os.replace(new, folder / SAID)


@contextlib.contextmanager
def alone(folder, wait):
    """One at a time: gives whether this process has the turn; without `wait` another's work is left to it."""
    import fcntl  # Windows has none, and no copy either: DDL is not built there
    with open(folder / LOCK, "a", encoding="utf-8") as held:
        try:
            fcntl.flock(held, fcntl.LOCK_EX | (0 if wait else fcntl.LOCK_NB))
        except OSError:
            yield False
            return
        yield True


def fetched(folder, repository):
    """The newest commit of `main` on GitHub. A `main` that was written over there, not continued, is refused by Git."""
    address = ADDRESS.format(repository)
    if not (folder / GIT).is_dir():
        ran(["git", "init", "--quiet", "--bare", "--initial-branch=main", folder / GIT], "git")
    git(folder, "config", "remote.origin.url", address)
    git(folder, "fetch", "--quiet", "--no-tags", address, "refs/heads/main:refs/heads/main", kind="fetch")
    with contextlib.suppress(ValueError):  # the release's name alone hangs on them
        git(folder, "fetch", "--quiet", "--no-tags", address, "refs/tags/v*:refs/tags/v*", kind="fetch")
    return git(folder, "rev-parse", "--verify", "refs/heads/main^{commit}")


def remove(folder, name):
    shutil.rmtree(folder / name, ignore_errors=True)
    git(folder, "worktree", "prune")


def used(folder):
    """The commit whose copy the hosts run, by the link itself, or None."""
    copy = pathlib.Path(os.path.realpath(folder / CURRENT))
    return copy.name if (copy / HOOKS["claude"]).is_dir() else None


def build(folder, commit):
    """The copy of `commit`, built, with a gate of each host that answers: it runs, and it stops a push nobody saw."""
    copy = folder / commit
    remove(folder, commit)
    git(folder, "worktree", "add", "--quiet", "--detach", copy, commit)
    ran([sys.executable, "-I", "-B", copy / "tools/build.py"], "build", copy)
    with tempfile.TemporaryDirectory(prefix="ddl-copy-") as home:
        env = {"HOME": home, "DDL_GATE_GRANT_DIR": home + "/store", "TMPDIR": home, "CODEX_HOME": home + "/.codex"}
        for host, hooks in HOOKS.items():
            gate = [sys.executable, "-I", "-B", copy / hooks / "ddl_gate.py"]
            version = ran([*gate, "--version"], "gate", "/", env=env).split()
            if len(version) != 2 or not commit.startswith(version[1]):
                raise ValueError(f"gate: the copy for {host} does not name its commit")
            call = {"session_id": "ddl-copy", "cwd": str(copy), "hook_event_name": "PreToolUse", "tool_name": "Bash",
                    "tool_input": {"command": "git push origin main"}}
            if '"deny"' not in ran([*gate, "pre-tool-use", "--runtime", host], "gate", "/", json.dumps(call), env):
                raise ValueError(f"gate: the copy for {host} lets an unseen push through")
    shutil.rmtree(copy / ".ddl", ignore_errors=True)
    (copy / CHECKED).touch()


def switch(folder, state, commit):
    """`current` leads to `commit` from one moment to the next: no call finds it half changed."""
    new = folder / (CURRENT + ".new")
    with contextlib.suppress(FileNotFoundError):
        new.unlink()
    new.symlink_to(commit)
    os.replace(new, folder / CURRENT)
    state.update(current=commit, failed=None)
    say(folder, state)


def tidy(folder, state):
    """Only the newest copies stay, with the one in use."""
    copies = sorted((path for path in folder.iterdir() if COPY.fullmatch(path.name) and path.is_dir() and not path.is_symlink()),
                    key=lambda path: path.stat().st_mtime, reverse=True)
    for path in copies[KEPT:]:
        if path.name not in (state.get("current"), used(folder)):
            remove(folder, path.name)


def failed(folder, state, commit, problem):
    state["failed"] = {"commit": commit, "why": str(problem), "at": time.time()}
    say(folder, state)
    raise ValueError(str(problem)) from None


def take(folder, state, commit, **then):
    """The hosts run `commit` from now on: from its copy, made now where there is none, and `then` goes on the record. The
    one in use is never removed."""
    if used(folder) != commit:
        if not (folder / commit / CHECKED).is_file():
            try:
                build(folder, commit)
            except (ValueError, OSError) as problem:
                remove(folder, commit)
                failed(folder, state, commit, problem)
    state.update(then)
    switch(folder, state, commit)
    tidy(folder, state)


def renew(folder, repository=None, wait=False):
    """The commit now in use when it changed, else None; ValueError when a newer one could not be taken in."""
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    with alone(folder, wait) as mine:
        state = said(folder)
        named, last = repository or state.get("repository"), state.get("failed") or {}
        if not mine or not named:
            return None
        try:
            commit = fetched(folder, named)
        except (ValueError, OSError) as problem:
            failed(folder, state, None, problem)
        if commit == last.get("commit") and not wait and time.time() - last.get("at", 0) < AGAIN:
            return None
        if state.get("out"):
            # Left before it was taken in: the newest main that stood on GitHub then stays out, as `left` does. A main that
            # moved on since came with the correction. One fetch settles them all: what it does not bring is merged later.
            made = int(git(folder, "show", "-s", "--format=%ct", commit))
            if any(made <= one["at"] and held(folder, one["commit"], commit) for one in state["out"]):
                state["left"] = commit
            state["out"] = []
            say(folder, state)
        if commit == state.get("left") or commit == state.get("current") == used(folder):
            if last or named != state.get("repository"):  # it is reached again
                say(folder, dict(state, failed=None, repository=named))
            return None
        take(folder, state, commit, repository=named, left=None)
        return commit


def make(folder, repository):
    """The newest copy, or, where that cannot be made, the one in use of the same repository; `said.json` then keeps why.
    The folder `current`, where the links lead."""
    try:
        renew(folder, repository, wait=True)
    except ValueError:
        if not used(folder) or said(folder).get("repository") != repository:
            raise
    return folder / CURRENT


def held(folder, one, by):
    """Whether the commit `by` holds the commit `one`."""
    with contextlib.suppress(ValueError):
        return git(folder, "merge-base", "--is-ancestor", one, by) == ""
    return False


def brought(folder, one, by):
    """The merge that brought the commit `one` into the line of `main` that ends at `by`, which holds it."""
    first = by
    for step in git(folder, "rev-list", "--first-parent", by).split():
        if not held(folder, one, step):
            break
        first = step
    return first


def earlier(folder, commit, left):
    """The commit of `main` the hosts go to when a Rollback went from `left` to `commit`; ValueError with the reason when
    they stay. What is delivered in a Card's branch is in no `main` before its merge: the hosts never ran it."""
    now = used(folder) or ""
    if not held(folder, left, now):
        raise ValueError(f"they do not run {left[:8]}, and stay on {now[:8]}")
    found = commit if held(folder, commit, "refs/heads/main") else brought(folder, left, now) + "^1"
    try:
        git(folder, "cat-file", "-e", found + ":bin/ddl_copy.py")
    except ValueError:
        raise ValueError(f"the version before {left[:8]} has no such copies, and could take in no newer main. They stay on "
                         f"{now[:8]}: put the correction into main") from None
    return git(folder, "rev-parse", "--verify", found + "^{commit}")


def back(folder, commit, left):
    """The commit now in use, with no word to GitHub. Where the hosts do not run `left`, it may be in a `main` not taken
    in yet: `renew` then keeps that one out."""
    with alone(folder, True):
        state = said(folder)
        if not held(folder, left, used(folder) or ""):
            state["out"] = [*(state.get("out") or []), {"commit": left, "at": time.time()}]
            say(folder, state)
        commit = earlier(folder, commit, left)
        take(folder, state, commit, left=git(folder, "rev-parse", "refs/heads/main"))
        return commit


def clear(folder):
    """An uninstall: what this file made goes. Whether anything of another's is left there."""
    for path in list(folder.iterdir()):
        if path.is_dir() and not path.is_symlink() and (COPY.fullmatch(path.name) or path.name == GIT):
            shutil.rmtree(path)
        elif path.name in (CURRENT, CURRENT + ".new", SAID, SAID + ".new", LOCK, "looked"):
            path.unlink()
    with contextlib.suppress(OSError):
        folder.rmdir()
    return folder.exists()


def stands(folder):
    """What the hosts run when nothing changed, with the reason where that is not the newest `main`."""
    now, newest, state = used(folder) or "", git(folder, "rev-parse", "refs/heads/main"), said(folder)
    if now == newest:
        return "Claude and Codex run the newest main."
    why = "it was left, and stays out until main moves on" if newest == state.get("left") else \
        (state.get("failed") or {}).get("why") or "it is not taken in yet"
    return f"Claude and Codex stay on DDL {now[:8]}, not on main's {newest[:8]}: {why}."


def main(argv):
    folder = pathlib.Path(__file__).resolve().parents[2]
    asked = argv[1:] if len(argv) == 3 and argv[0] == "back" and all(re.fullmatch(r"[0-9a-f]{7,40}", one) for one in argv[1:]) else None
    if not asked and argv != ["renew"] or not (folder / GIT).is_dir():
        print("usage: python3 ~/.local/state/ddl-gate/source/current/bin/ddl_copy.py renew | back <commit> <left>", file=sys.stderr)
        return 2
    try:
        if asked and not os.access(folder, os.W_OK):
            print(f"Claude and Codex go to DDL {earlier(folder, *asked)[:8]} once this call ends.")
            return 0
        commit = back(folder, *asked) if asked else renew(folder)
        print(f"Claude and Codex run DDL {commit[:8]} now." if commit else stands(folder))
    except (ValueError, OSError) as problem:
        print(f"Nothing changed for Claude and Codex: {problem}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
