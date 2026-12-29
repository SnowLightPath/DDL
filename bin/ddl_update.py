"""Updates of this clone of DDL (bin/update.sh): the newest published version, and only on top of the installed one. An
update that does not go on from it, or that meets a change of the person's, changes no file.

Where bin/signers lists a key, every version since the installed one is checked first, in the order they were
published: the first against the list the installed version holds, each next one against the list of the version before
it, by its SSH signature. A version whose list holds no key ends the checking. DDL's own list holds none: its updates
carry no signature, and what brings them is the GitHub account they are published from.

Versions 14 to 18 checked. Their install set two values in the clone's own Git configuration, so that `git pull`
refused an unsigned update: `branch.main.mergeOptions` (`--ff-only --verify-signatures`) and
`gpg.ssh.allowedSignersFile`. Install takes both out where the list holds no key, or `git pull` would refuse every
later version. A value the person set stays."""

import contextlib
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

SIGNERS = "bin/signers"
OPTIONS = "branch.main.mergeOptions"
LIST = "gpg.ssh.allowedSignersFile"
PUBLISHED = re.compile(r"(?:(?:https|ssh)://(?:[^/@]*@)?|[^/@]*@)github\.com[:/]SnowLightPath/DDL(?:\.git)?/?",
                       re.IGNORECASE)  # where DDL is published, and no mirror whose own address holds that name
UNFINISHED = "ddl-update"  # in the clone's Git folder: the hosts whose install began, or waits, and did not end yet


def git(root, *args, text=True):
    """No stand-in the clone holds for a commit (`refs/replace`) is read: what is checked is what comes in."""
    return subprocess.run(["git", "-C", str(root), *args], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, env=dict(os.environ, GIT_NO_REPLACE_OBJECTS="1"),
                          **{"encoding": "utf-8", "errors": "replace"} if text else {})


def is_source(root):
    """The private source: its commits are others', and it takes in no published update."""
    return (root / ".public-edition").exists()


def holds_a_key(data):
    return any(line.strip() and not line.lstrip().startswith(b"#") for line in data.splitlines())


def lists_a_key(signers):
    try:
        return holds_a_key(signers.read_bytes())
    except OSError:
        return False


def settings(root):
    return {OPTIONS: "--ff-only --verify-signatures", LIST: str(root / SIGNERS)}


def guard(root, action, report):
    """Set, check or take out the two values: they go with DDL, and where the list holds no key. A path of the list that
    is not this clone's is DDL's, from before the clone was moved, only beside DDL's own other value: a person may keep a
    list of signers of their own in a file of that name."""
    if not (root / ".git").exists() or action != "uninstall" and is_source(root):
        return
    gone, ours = action == "uninstall" or not lists_a_key(root / SIGNERS), settings(root)
    found = {name: git(root, "config", "--local", "--get-all", name).stdout.splitlines() for name in ours}
    for name, value in ours.items():
        have = found[name]
        own = have == [value] or name == LIST and len(have) == 1 and have[0].endswith("/" + SIGNERS) \
            and found[OPTIONS] == [ours[OPTIONS]]
        if gone:
            if own and action == "doctor":
                report.fail(f"{name} of this clone is an older version's: `git pull` would refuse the next update (run install)")
            elif own:
                done = report.dry_run or git(root, "config", "--local", "--unset", name).returncode == 0
                (report.good if done else report.fail)(f"remove {name} from this clone's Git settings")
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


def signed(root, commit, signers):
    """Whether a key of the list `signers` signed `commit`. Only an SSH signature counts: GitHub puts one of another form
    on what anybody with a token makes there, and a person's own keyring may know that one."""
    header = git(root, "cat-file", "commit", commit).stdout.partition("\n\n")[0]
    return "\ngpgsig -----BEGIN SSH SIGNATURE-----\n" in header and not git(
        root, "-c", f"{LIST}={signers}", "-c", "gpg.minTrustLevel=fully", "verify-commit", commit).returncode


def as_published(root, part):
    """Whether `part` of this checkout is what a published version holds: `main` of DDL's own public repository, as last
    fetched here, holds its last commit, and Git sees no file of `part` changed, gone or added since. False where Git
    cannot say."""
    if is_source(root) or not (root / ".git").exists():
        return False
    try:
        if not PUBLISHED.fullmatch(git(root, "remote", "get-url", "origin").stdout.strip()) or git(
                root, "merge-base", "--is-ancestor", "HEAD", "refs/remotes/origin/main").returncode:
            return False
        seen = git(root, "--no-optional-locks", "status", "--porcelain", "--untracked-files=all", "--", part)
    except OSError:
        return False
    return not seen.returncode and not seen.stdout


def all_signed(root, tip):
    """Whether each version after the installed one, up to `tip`, is signed by a key of the list the version before it
    holds. The versions must follow one another from the installed one, one parent each, as published versions do: what a
    merge brings beside them nobody would have checked. A list without a key ends the checking there, as the installed
    one checks nothing when it holds none; a list that is no plain file is not trusted."""
    signers = root / SIGNERS
    if not lists_a_key(signers):
        return True
    before = git(root, "rev-parse", "--verify", "HEAD^{commit}").stdout.strip()
    versions = [line.split() for line in git(root, "rev-list", "--topo-order", "--reverse", "--parents",
                                             f"HEAD..{tip}").stdout.splitlines()]
    for version, *parents in versions:
        if not before or parents != [before]:
            return False
        before = version
    if before != tip:  # Git could not list them: nothing was checked
        return False
    with tempfile.TemporaryDirectory() as beside:  # outside the clone, whose files stay as they are
        for version, _ in versions:
            if not signed(root, version, signers):
                return False
            entry = git(root, "ls-tree", version, "--", SIGNERS)
            found = entry.stdout.split()
            if entry.returncode or found and (found[0] not in ("100644", "100755") or found[1] != "blob"):
                return False
            held = git(root, "cat-file", "blob", found[2], text=False) if found else None
            if held is not None and held.returncode:
                return False
            if held is None or not holds_a_key(held.stdout):
                return True
            signers = Path(beside) / version
            signers.write_bytes(held.stdout)  # as Git holds it: another line end could make a key of a comment
    return True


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
    What runs here is the installed version: before every check has passed nothing of the update is started and no
    file of this clone changes (what Git fetched lies in its own folder)."""
    def unsigned():
        say(f"止めました: この更新には、いつもの署名がありません。いまの版（{version}）のまま動いています。",
            f"Stopped: this update does not carry the usual signature. You stay on {version}.")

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
    if lists_a_key(root / SIGNERS) and not can_check(root):
        say(f"更新していません: 署名を確かめるには、Git 2.34以降とssh-keygenが要ります。いまの版（{version}）のまま動いています。",
            f"Not updated: checking the signature takes Git 2.34 or later and ssh-keygen. You stay on {version}.")
        return None
    if git(root, "merge-base", "--is-ancestor", "HEAD", tip).returncode:
        if lists_a_key(root / SIGNERS) and not signed(root, tip, root / SIGNERS):  # the words it always had for this
            unsigned()
        else:
            say(f"止めました: この更新は、いまの版（{version}）の続きではありません。いまの版のまま動いています。",
                f"Stopped: this update does not continue {version}. You stay on it.")
        return None
    if not all_signed(root, tip):
        unsigned()
        return None
    done = git(root, "merge", "--quiet", "--ff-only", "--no-verify-signatures", tip)
    if done.returncode:
        say(f"更新していません: DDLのクローンに、あなたの変更があります。いまの版（{version}）のまま動いています。",
            f"Not updated: the DDL clone holds changes of yours. You stay on {version}.")
        print(done.stderr.strip()[-600:])
        return None
    unfinished(root, begun=hosts)
    return True
