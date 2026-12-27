"""Updates of this clone of DDL (bin/update.sh): only what a key of bin/signers signed comes in, and only on top of the
installed version.

Git itself does the check. Install sets two values in the clone's own configuration, so that `git pull` refuses an
update before any file of it is there: `branch.main.mergeOptions` (`--ff-only --verify-signatures`) and
`gpg.ssh.allowedSignersFile`, the list this version holds. An update brings the next list only once it is taken in.
Nothing is set while bin/signers holds no key, nor in the private source, whose commits others sign. A value the person
set stays. The first clone checks nothing, and neither does a version from before the list."""

import contextlib
import os
import re
import shutil
import subprocess

SIGNERS = "bin/signers"
OPTIONS = "branch.main.mergeOptions"
LIST = "gpg.ssh.allowedSignersFile"
UNFINISHED = "ddl-update"  # in the clone's Git folder: the hosts whose install began, or waits, and did not end yet


def git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, encoding="utf-8", errors="replace")


def is_source(root):
    """The private source: its commits are others', and it takes in no published update."""
    return (root / ".public-edition").exists()


def lists_a_key(root):
    try:
        lines = (root / SIGNERS).read_text(encoding="utf-8").splitlines()
    except OSError:
        return False
    return any(line.strip() and not line.lstrip().startswith("#") for line in lines)


def settings(root):
    return {OPTIONS: "--ff-only --verify-signatures", LIST: str(root / SIGNERS)}


def guard(root, action, report):
    """Set, check or take out the two values. Install renews the path of a clone that was moved."""
    if not (root / ".git").exists() or action != "uninstall" and (is_source(root) or not lists_a_key(root)):
        return
    for name, value in settings(root).items():
        have = git(root, "config", "--local", "--get-all", name).stdout.splitlines()
        own = have == [value] or name == LIST and len(have) == 1 and have[0].endswith("/" + SIGNERS)
        if action == "uninstall":
            if own:
                if not report.dry_run:
                    git(root, "config", "--local", "--unset", name)
                report.good(f"remove {name} from this clone's Git settings")
        elif have and not own:
            report.info(f"{name} of this clone has a value of yours (kept): `git pull` may take in an unsigned update; "
                        "bash bin/update.sh never does")
        elif have == [value]:
            report.good(f"{name}: `git pull` takes in signed updates only")
        elif action == "doctor":
            report.fail(f"{name} of this clone is not set: `git pull` would take in an unsigned update (run install)")
        else:
            done = report.dry_run or git(root, "config", "--local", name, value).returncode == 0
            (report.good if done else report.fail)(f"{name}: `git pull` takes in signed updates only")


def signed(root, commit):
    """Whether a key of the installed list signed `commit`. Only an SSH signature counts: GitHub puts one of another form
    on what anybody with a token makes there, and a person's own keyring may know that one."""
    header = git(root, "cat-file", "commit", commit).stdout.partition("\n\n")[0]
    return "\ngpgsig -----BEGIN SSH SIGNATURE-----\n" in header and not git(
        root, "-c", f"{LIST}={root / SIGNERS}", "-c", "gpg.minTrustLevel=fully", "verify-commit", commit).returncode


def can_check(root):
    """Git reads SSH signatures from 2.34 on, with ssh-keygen."""
    found = re.search(r"(\d+)\.(\d+)", git(root, "version").stdout)
    return bool(found and (int(found[1]), int(found[2])) >= (2, 34) and shutil.which("ssh-keygen"))


def unfinished(root, begun=(), ended=()):
    """The hosts for which the version this clone holds is not installed to its end, after `begun` and `ended` are noted."""
    named = git(root, "rev-parse", "--git-path", UNFINISHED).stdout.strip() if not is_source(root) else ""
    if not named:
        return set()
    path = root / named
    try:
        before = set(path.read_text(encoding="utf-8").split())
    except (OSError, UnicodeError):
        before = set()
    left = (before | set(begun)) - set(ended)
    if left != before:
        with contextlib.suppress(OSError):  # an install goes on without the note
            path.write_text("\n".join(sorted(left)) + "\n", encoding="utf-8") if left else path.unlink()
    return left


def say(japanese, english):
    """The person's language as the terminal has it."""
    place = os.environ.get("LC_ALL") or os.environ.get("LC_MESSAGES") or os.environ.get("LANG") or ""
    print(japanese if place.startswith("ja") else english)


def take_in(root, version, hosts):
    """Fetch the published version and take it in. True with a new one, or when the last one's install for one of `hosts`
    stopped half way (`unfinished`); False when there is none, None when refused.
    What runs here is the installed version: nothing of the update is started, or even written, before the check."""
    if is_source(root):
        say("ここはDDLの正本なので、公開版からは更新しません。", "This is DDL's source, which takes no published update.")
        return None
    if git(root, "symbolic-ref", "--short", "HEAD").stdout.strip() != "main":
        say("更新していません: DDLのクローンで`main`が開かれていません。`git switch main`のあとで、もう一度実行してください。",
            "Not updated: `main` is not checked out in the DDL clone. Run `git switch main`, then this again.")
        return None
    got = git(root, "fetch", "--quiet", "--no-recurse-submodules", "origin", "main")
    tip = git(root, "rev-parse", "--verify", "FETCH_HEAD^{commit}").stdout.strip()
    if got.returncode or not tip:
        say(f"更新していません: 公開のDDLを読めませんでした。いまの版（{version}）のまま動いています。",
            f"Not updated: the published DDL could not be read. You stay on {version}.")
        print(got.stderr.strip()[-300:])
        return None
    if git(root, "merge-base", "--is-ancestor", tip, "HEAD").returncode == 0:
        if unfinished(root) & set(hosts):
            say("新しい版はありません。前の更新は導入が途中で止まっているので、いまから仕上げます。",
                "No newer version. The last update was not installed to its end; that is done now.")
            return True
        say(f"新しい版はありません。いまの版（{version}）のまま動いています。", f"No newer version. You stay on {version}.")
        return False
    if lists_a_key(root) and not can_check(root):
        say(f"更新していません: 署名を確かめるには、Git 2.34以降とssh-keygenが要ります。いまの版（{version}）のまま動いています。",
            f"Not updated: checking the signature takes Git 2.34 or later and ssh-keygen. You stay on {version}.")
        return None
    if lists_a_key(root) and not signed(root, tip):
        say(f"止めました: この更新には、いつもの署名がありません。いまの版（{version}）のまま動いています。",
            f"Stopped: this update does not carry the usual signature. You stay on {version}.")
        return None
    if git(root, "merge-base", "--is-ancestor", "HEAD", tip).returncode:
        say(f"止めました: この更新は、いまの版（{version}）の続きではありません。いまの版のまま動いています。",
            f"Stopped: this update does not continue {version}. You stay on it.")
        return None
    done = git(root, "merge", "--quiet", "--ff-only", "--no-verify-signatures", tip)
    if done.returncode:
        say(f"更新していません: DDLのクローンに、あなたの変更があります。いまの版（{version}）のまま動いています。",
            f"Not updated: the DDL clone holds changes of yours. You stay on {version}.")
        print(done.stderr.strip()[-600:])
        return None
    unfinished(root, begun=hosts)
    return True
