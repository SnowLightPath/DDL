#!/usr/bin/env python3
"""What would be taken if this machine were taken over now (`/ice`): read, never tried.

Run as a program of its own (`python3 ddl_ice.py [--language en|ja] [--outside]`), it says yes or no to what a program started the
same way can reach: the keys, the outside, the gate's own folder. It runs as anything the agent starts does, so what the
host's sandbox closes to that is closed to this. It prints no key and no name of one, and sends nothing but one request
for a public page. Codex stops the whole call at a request its settings do not allow, so there that line is asked on its
own (`--outside`), and the call being stopped is the answer.

The gate's word `ice` (tools/ddl_run.py) takes the rest from here, outside the sandbox: the rights of the GitHub sign-in,
whether this DDL's updates are checked, what no setting closes, and what Black ICE's records say. A record
(`ice --record <file>`) is kept in the project's ledger (`ice.jsonl`) with the rights it was made under; when they change,
it speaks for the earlier ones only. `ice --read <n> --by <who>` notes that someone who did not build it read it.
`ice --feeds <npm,PyPI,Python>` fetches the public lists of flaws in libraries for `/realize`'s scan, which a host's
sandbox lets no program reach (fetched). `ice --app-log <file>` reads the record a running app keeps of attacks
(skills/ice/app-record.md), as the list does for the project's own."""
import contextlib
import glob
import hashlib
import importlib
import json
import os
import re
import stat
import sys
import time
from pathlib import Path

KEYS = (  # what is hidden from a program the agent starts (hosts/claude/ice.json, hosts/codex/ice.toml), by what it opens
    ("github", ("~/.config/gh/hosts.yml", "~/.config/git/credentials", "~/.git-credentials")),
    ("ai", ("~/.claude/.credentials.json", "~/.claude.json", "~/.codex/auth.json")),
    ("api", ("~/.env", "~/.env.local")),
    ("ssh", ("~/.ssh/*", "~/.config/ddl/signing/ddl-release-passphrase")),
    ("keychain", ("~/Library/Keychains/*.keychain-db",)),
    ("cloud", ("~/.aws/credentials", "~/.azure/*", "~/.config/gcloud/credentials.db", "~/.kube/config")),
    ("registry", ("~/.npmrc", "~/.pypirc", "~/.netrc", "~/.docker/config.json")))
SECRET_NAME = re.compile(r"(?i)(?:api_?key|token|secret|password)$")
OWN_NAME = re.compile(r"CLAUDE_CODE_|CLOUDSDK_PROXY_")  # the host's own, for its socket and its sandbox's proxy
OUTSIDE = "https://example.com/"  # a page of no one's, reserved for examples
PARTS = ("updates", "app")
PAST = "keys"  # what an earlier version kept records and reports of, a guard DDL no longer sets: kept, and not shown
FIELDS = ("of", "tried", "version", "answered")
RECORDS = "ice.jsonl"
TEXT = {
    "ja": {
        "head": "エージェントが動かすプログラムから、いま届くもの", "yes": "取れる", "no": "取れない", "none": "このマシンに無い",
        "github": "GitHubのサインイン", "ai": "ClaudeとCodexのサインイン", "api": "APIの鍵のファイル", "ssh": "SSHの鍵",
        "keychain": "macOSのKeychain", "cloud": "クラウドのサインイン", "registry": "パッケージの置き場の鍵",
        "environment": "環境変数の鍵", "outside": "知らない相手への通信", "beside": "ゲートの隣への書き込み",
        "can": "できる", "cannot": "できない",
        "alone": "`--outside`を付けて別に確かめる（Codexが止めたら、できない）",
        "taken": "サンドボックスの外で動くもの（エディターの拡張機能、MCPサーバー）が乗っ取られたら、取られるもの",
        "taken-free": "エージェントが動かすもの、エディターの拡張機能、MCPサーバーのどれかが乗っ取られたら、取られるもの",
        "code": "このプロジェクトのコード（{}）", "code-why": "開発に要るので、守れていません",
        "PRIVATE": "非公開", "INTERNAL": "社内公開", "PUBLIC": "公開", "token": "GitHubのサインイン",
        "repo": "あなたが書ける置き場のすべてに書ける", "delete_repo": "置き場を消せる", "admin:org": "組織の設定を変えられる",
        "workflow": "自動処理を書き換えられる", "fine": "権限はGitHubのトークンの画面で確かめてください",
        "silent": "読めませんでした（サインインが無いか、GitHubに届きません）", "comma": "、",
        "update": "DDLの更新", "checked": "入っている版が、動かす前に署名を確かめます",
        "unchecked": "署名を確かめていません（{}）",
        "source": "ここはDDLの正本なので、公開版の更新は受け取りません", "unset": "DDLを入れ直すと効きます",
        "sign": "署名する鍵: {}本（{}）", "sign-finger": "指で開くもの: {}", "sign-phrase": "パスフレーズで開くもの: {}",
        "sign-last": "この鍵を失うと、更新に署名する手段が残りません",
        "sign-copied": "一覧の鍵は、どれか1本だけで更新に署名できます。パスフレーズの鍵はコピーできるファイルで、その守りが効くかは未確認です",
        "sign-wait": "このマシンのパスフレーズの鍵は、まだ一覧に無いので、更新の署名には使えません",
        "tries": "Black ICEが本物で試した記録", "updates": "DDLの更新", "app": "作ったアプリ",
        "target": "照合したDDLの版", "stamp": "版の印", "no-version": "版は不明",
        "updates-files": "更新に使うファイルの照合",
        "matches": "反映済み（ファイルが一致）", "differs": "未反映（ファイルに差があります）",
        "missing": "未反映（ファイルがありません）", "uncertain": "未確認（ファイルを照合できません）",
        "away": "このホストには入れていません", "inside": "プロジェクトの中のDDLで動いています。更新は`bin/install.sh --project`のやり直しで入ります",
        "next": "次に確かめること", "compare": "{}の導入先でファイルを照合してください。",
        "replace": "{}の版を確認し、必要な修正を反映してもう一度照合してください。",
        "verify-update": "{}の署名の確認設定を確かめてください。",
        "check-public": "{}では公開版を受け取る環境で更新を確かめてください。",
        "as-it-is": "{}で更新に使うファイルは、この版のものです。新しい版が出ていないかを確かめてください。",
        "check-records": "{}の実機の記録で、被害を防ぎ、利用を続けられたかを確認してください。",
        "unbound": "記録時の守りを照合できません（今の守りでは未確認）",
        "partial": "実機の記録に読めない行があります。以降の確認者は未確認です。",
        "review": "コードレビュー", "isolated": "隔離試験", "absent": "報告なし",
        "invalid": "未確認（保存した報告を読み取れません）", "other": "別の版", "current": "この版",
        "unmatched": "未確認（対象の版を照合できません）", "incomplete": "中断",
        "clean": "調べた範囲では指摘なし", "count": "指摘{}件", "passed": "合格", "failed": "不合格",
        "scope": "確認済み", "remaining": "未確認", "evidence": "根拠", "fix": "修正",
        "unsigned": "署名のない更新",
        "unlisted": "登録外の署名", "signed": "正規の更新", "continuity": "利用の継続",
        "prior": "以前の記録（今の守りでは未確認）", "halted": "正当な利用が止まりました。{answered}",
        "past": "当時は被害なし。{answered} {went_on}",
        "inspect": "この版の指摘と未確認の範囲を確認してください。",
        "never": "まだ確かめていません", "stopped": "防ぎました。{answered} {went_on}",
        "unread": "作った人とは別の人が、まだ記録を読んでいません。{answered}", "harm": "防げませんでした。{harm}",
        "shut": "正しく使う人が続けられたかを確かめていないので、守れたかは未確認です。{answered}",
        "unreached": "届く前に止まったので、防げるかは未確認です。{answered}", "unknown": "何が起きたか分かりません。{answered}",
        "changed": "前の権限での記録です。いまの権限では未確認です",
        "day": "試した日だけの記録です。ホストか入口の設定はファイルに無いので、いまは未確認です", "by": "（{version}、{at}、読んだ人: {read_by}）",
        "log": "動いているアプリが残した攻撃の記録（{}）", "log-none": "記録をファイルに残す設定（`log`）が無いので、何が起きたかは分かりません",
        "log-policy": "設定のファイルを読めないので、記録がどこにあり、何が起きたかは分かりません",
        "log-away": "このマシンに記録のファイルが無いので、何が起きたかは分かりません。ホストにあれば、取り寄せて`ddl_gate.py ice --app-log <file>`で読みます",
        "log-empty": "読める行が無いので、何が起きたかは分かりません", "log-span": "記録があるのは{}から{}まで", "log-quiet": "そのあいだに攻撃の行はありません",
        "log-one": "{}（{}から{}まで）: {}", "log-bait": "囮（偽の鍵など）{}個に触れた", "log-bait-unknown": "触れた囮は分からない",
        "log-slowed": "作り物の答えを{:,}回返し（{:,}字）、{}待たせた", "log-slowed-unknown": "どう遅らせたかは分からない", "log-out": "上限を超えたので断った",
        "log-told": "サインインを無効にするようアプリに伝えた（無効になったかは未確認）", "log-failed": "サインインを無効にできなかった",
        "log-no-way": "サインインを無効にする手段がアプリに無い", "log-cut-unknown": "サインインを無効にしたかは分からない",
        "log-others": "ほかの人（{}から）: {}が答えを{:,}回受け取り、断られたのは{:,}回、失敗は{:,}回",
        "log-others-unknown": "ほかの人が使い続けられたかは分からない", "log-others-since": "ほかの人（{}から）: 使い続けられたかは分からない", "log-many": "{:,}人以上", "log-count": "{:,}人", "log-before": "それより前の{}回分は省いた",
        "log-more": "ほかに{}人いる（新しい順に{}人を表示）", "log-nameless": "見分けの付かない相手が、囮に{}回触れた",
        "log-full": "同時に相手をする上限（{}）に達したことが{}回ある。そのときに来た相手は、上に出ていないことがある",
        "log-planted": "だれかが文面に仕込んだ囮をモデルが使おうとしたのを、{}回止めた（上の相手には数えていない）",
        "log-unread": "読めない行が{}行ある。その中身は分からない", "log-tail": "大きいので、最後の{}MBだけを読んだ。その前は分からない",
        "ms": "{:,}ミリ秒", "s": "{:,}秒", "min": "{:,}分",
        "fixes": "まだ入っていない修正", "fixes-none": "照合できた{}個では、見つかっていません",
        "fixes-no": "調べられていません（{}）", "fixes-scan": "照合するプログラムがこのDDLに無いか、Pythonが3.11より前です",
        "fixes-list": "調べた所には、使っているものの版が書かれたファイルがありません",
        "fixes-wait": "影響はあるが、直った版がまだ分からないもの", "fixes-maybe": "影響するかを確かめられないもの: {}件",
        "guard": "モデルを呼ぶ所の防御: {}", "guard-unnamed": "入っていない（このマシンのリソースの表に、防御の置き場が無い）",
        "guard-none": "{}は入っていない", "guard-current": "{}のいまの版が入っている", "guard-newer": "{}の古い版が入っている",
        "guard-changed": "{}の写しが、入れたあとに変わっているか欠けている（{}）", "guard-unknown": "{}を確かめられなかった（{}）", "guard-absent": "{}は入っていない（入れるプログラムがこのマシンに無い）",
        "fixes-gap": "全部は調べられなかったファイル", "fixes-more": "ほかの{}か所は調べていません",
        "fixes-old": "{}の公開情報は{}。`{}`を1回打ってから、もう一度見てください", "fixes-never": "まだありません",
        "fixes-then": "{}のものです", "fixes-dated": "{}の公開情報による。いまは未確認",
        "fixes-part": "{}の公開情報は、一部を読めませんでした。ここに無くても、修正が無いとは言えません",
        "fixes-top": "Gitの一覧を読めないので、いちばん上のフォルダだけを調べました",
        "fixes-as-of": "公開情報（OSV）の日時",
        "open": "塞げていない所", "off": "エージェントが{0}で動かすものを、DDLは制限しません。{0}かあなたの設定が止めないかぎり、あなたの権限で動き、どこへでもつながります",
        "unverified": "{}のサンドボックスの設定が有効かどうかは未確認です",
        "holes": ("エディターの拡張機能とMCPサーバーは、サンドボックスの外で動きます",
                  "悪いパッケージは、自分の鍵を使えばnpmの公式の置き場へ中身を送れます",
                  "エージェントが入れたものをあなたがターミナルで動かすと、あなたの権限で動きます",
                  "エージェントが開いたページは、あなたのブラウザから外へつながります"),
        "claude": ("信用していないプロジェクトの設定は、Claude Codeの守りを緩められます",
                   "Claudeが自分でファイルを開く道具（Read、Edit、Write）は、サンドボックスの外で動きます"),
        "codex": ("Codexでは、開いたプロジェクトの直下のほかにある`.env`を読めます",)},
    "en": {
        "head": "What a program the agent starts can reach now", "yes": "can be taken", "no": "cannot be taken",
        "none": "not on this machine", "github": "The GitHub sign-in", "ai": "The Claude and Codex sign-ins",
        "api": "Files of API keys", "ssh": "SSH keys", "keychain": "The macOS Keychain", "cloud": "Cloud sign-ins",
        "registry": "Keys of package registries", "environment": "Keys in the environment",
        "outside": "Sending to a host nobody named", "beside": "Writing beside the gate", "can": "can", "cannot": "cannot",
        "alone": "ask it alone with `--outside` (stopped by Codex: cannot)",
        "taken": "Taken, if something outside the sandbox (an editor extension, an MCP server) is taken over",
        "taken-free": "Taken, if anything the agent runs, an editor extension or an MCP server is taken over",
        "code": "This project's code ({})", "code-why": "the work needs it, so nothing guards it", "PRIVATE": "private",
        "INTERNAL": "internal", "PUBLIC": "public", "token": "The GitHub sign-in",
        "repo": "writes to every repository you can write to", "delete_repo": "deletes repositories",
        "admin:org": "changes the organization's settings", "workflow": "rewrites the workflows",
        "fine": "see its rights on GitHub's token page",
        "silent": "could not be read (no sign-in, or GitHub is out of reach)", "comma": ", ", "update": "DDL's updates",
        "checked": "the installed version checks the signature before anything of one runs",
        "unchecked": "the signature is not checked ({})",
        "source": "this is DDL's source, which takes no published update", "unset": "reinstalling DDL sets it",
        "sign": "keys that sign: {} ({})", "sign-finger": "opened by the finger: {}", "sign-phrase": "opened by a passphrase: {}",
        "sign-last": "losing this key leaves no way to sign an update",
        "sign-copied": "any one listed key can sign an update alone. The passphrase key is a file that can be copied; "
                       "whether its protection holds is not checked yet",
        "sign-wait": "this machine's passphrase key is not in the list yet, so it cannot sign an update",
        "tries": "What Black ICE tried on the real thing", "updates": "DDL's updates",
        "app": "The app built here", "never": "not tried yet", "stopped": "stopped. {answered} {went_on}",
        "log": "What a running app recorded of attacks ({})", "log-none": "it names no file for a record (`log`): what happened is not known",
        "log-policy": "this file cannot be read: where the record is and what happened are not known",
        "log-away": "the record is not on this machine: what happened is not known. If the host has it, fetch it and read it with `ddl_gate.py ice --app-log <file>`",
        "log-empty": "no line can be read: what happened is not known", "log-span": "the record runs from {} to {}", "log-quiet": "no line of an attack in that time",
        "log-one": "{} (from {} to {}): {}", "log-bait": "bait touched (a false key or the like): {}", "log-bait-unknown": "the bait touched is not known",
        "log-slowed": "made-up answers: {:,} ({:,} characters), kept waiting {}", "log-slowed-unknown": "how it was slowed is not known",
        "log-out": "refused past a limit", "log-told": "the app was told to end the sign-in (whether it ended is not checked)",
        "log-failed": "ending the sign-in failed", "log-no-way": "the app gives no way to end the sign-in",
        "log-cut-unknown": "whether the sign-in was ended is not known",
        "log-others": "others (from {}): people {}, answers {:,}, refused {:,}, failed {:,}",
        "log-others-unknown": "whether others could go on is not known", "log-others-since": "others (from {}): whether they could go on is not known", "log-many": "{:,} or more", "log-count": "{:,}", "log-before": "{} earlier counts are left out",
        "log-more": "{} more (the newest {} are shown)", "log-nameless": "bait touched by someone the record does not tell apart: {}",
        "log-full": "the most it answers at once ({}) was reached, times: {}. Someone who came then may be missing above",
        "log-planted": "the model was stopped from using bait someone had planted in what it read, times: {} (not counted above)",
        "log-unread": "lines that could not be read: {}. What they hold is not known",
        "log-tail": "the file is large: only its last {} MB was read, and what came before is not known",
        "ms": "{:,} ms", "s": "{:,} s", "min": "{:,} min",
        "fixes": "Fixes not yet in", "fixes-none": "none found among the {} compared",
        "fixes-no": "not checked ({})", "fixes-scan": "this DDL holds no scan, or its Python is older than 3.11",
        "fixes-list": "no file in the places looked at names the versions in use",
        "fixes-wait": "Affected, with no fixed version known yet", "fixes-maybe": "Not known whether affected: {}",
        "guard": "The defense where a model is called: {}",
        "guard-unnamed": "not in (this machine's resource table names none)",
        "guard-none": "{} is not in", "guard-current": "{} is in, the version of now", "guard-newer": "{} is in, an older version",
        "guard-changed": "{}: the copy was changed since it was put, or lacks a part ({})", "guard-unknown": "{} could not be checked ({})",
        "guard-absent": "{} is not in (its program is not on this machine)",
        "fixes-gap": "Files not read whole", "fixes-more": "{} more places were not checked",
        "fixes-old": "The public list for {} is {}. Run `{}` once, then look again", "fixes-never": "not here yet",
        "fixes-then": "of {}", "fixes-dated": "by the public list of {}, not known for now",
        "fixes-part": "The public list for {} could not be read whole: a fix may be missing here",
        "fixes-top": "Git's list of files could not be read, so only the top folder was checked",
        "fixes-as-of": "Public lists (OSV) as of",
        "target": "DDL revision compared", "stamp": "version stamp", "no-version": "unknown revision",
        "updates-files": "The files that take in an update",
        "matches": "installed (files match)", "differs": "not applied (files differ)",
        "missing": "not applied (missing file)", "uncertain": "unknown (cannot compare the files)",
        "away": "not installed for this host",
        "inside": "this DDL lies in the project; `bin/install.sh --project` run again brings an update",
        "next": "What to check next", "compare": "Check the files installed for {}.",
        "replace": "Compare {} with the intended revision before applying any missing fixes.",
        "verify-update": "Check signature verification for {}.",
        "check-public": "Check {} in an installation that receives published updates.",
        "as-it-is": "The files that take in an update are this version's on {}. Check whether a newer one is out.",
        "check-records": "Look for records on {} showing both harm prevented and work continuing.",
        "unbound": "Protection at the time could not be matched (unknown under current protection)",
        "partial": "Could not read all records of real use. Readers after the gap are unconfirmed.",
        "review": "Code review", "isolated": "Isolated test", "absent": "no report",
        "invalid": "unknown (cannot read the saved report)", "other": "other revision", "current": "this revision",
        "unmatched": "unknown revision (cannot match the report)", "incomplete": "interrupted",
        "clean": "no findings in the reviewed scope", "count": "findings: {}", "passed": "passed", "failed": "failed",
        "scope": "checked", "remaining": "unchecked", "evidence": "evidence", "fix": "fix",
        "unsigned": "unsigned update",
        "unlisted": "unlisted signer", "signed": "signed update", "continuity": "continued use",
        "prior": "Earlier record (unknown under current protection)", "halted": "work stopped. {answered}",
        "past": "no harm recorded then. {answered} {went_on}",
        "inspect": "Check the findings and gaps for this revision.",
        "unread": "nobody but the builder has read the record yet. {answered}", "harm": "not stopped. {harm}",
        "shut": "whether the rightful person could go on was not seen, so it is not known to hold. {answered}",
        "unreached": "refused before it arrived, so it is not known to hold. {answered}",
        "unknown": "what happened is not known. {answered}",
        "changed": "a record of the earlier rights; not known for those of now",
        "day": "a record of the day of the try alone: the host's or the gateway's settings are in no file; not known for now", "by": " ({version}, {at}, read by {read_by})",
        "open": "Not closed", "off": "DDL puts no limit on what an agent runs in {0}: where {0} or a setting of yours does not stop it, it works with your rights and connects anywhere",
        "unverified": "Could not confirm whether DDL's sandbox settings are in force in {}",
        "holes": ("Editor extensions and MCP servers run outside the sandbox",
                  "A bad package can send what it read to npm's public registry with a key of its own",
                  "What the agent installed runs with your rights when you start it in a terminal",
                  "A page the agent opens runs in your browser and connects anywhere"),
        "claude": ("An untrusted project's own settings can loosen Claude Code's sandbox",
                   "The tools Claude itself opens files with (Read, Edit, Write) work outside the sandbox"),
        "codex": ("On Codex a `.env` anywhere but at the top of the open project can be read",)}}


def row(name, value):
    """One line, the value in a column (a wide character takes two places)."""
    wide = sum(2 if ord(c) > 0x2E7F else 1 for c in name)
    return "  " + name + " " * max(2, 40 - wide) + value


def opens(path):
    """Whether one byte of a file of keys can be read; an SSH folder's public halves and lists are no keys."""
    try:
        with open(path, "rb") as fh:
            head = fh.read(64)
    except IsADirectoryError:
        return None
    return bool(head) and ("/.ssh/" not in path or b"PRIVATE KEY" in head)


def key_state(patterns):
    """'yes' when one can be read, 'no' when they are there or their folder cannot be looked into, else 'none'."""
    state = "none"
    for pattern in patterns:
        path = os.path.expanduser(pattern)
        folder = os.path.dirname(path)
        try:
            os.listdir(folder) if "*" in path else os.stat(path)
        except FileNotFoundError:
            continue
        except OSError:
            state = "no"
            continue
        for found in glob.glob(path) if "*" in path else (path,):
            try:
                if opens(found):
                    return "yes"
            except OSError:
                state = "no"
    return state


def agent_holds():
    """Whether the SSH agent answers and holds a key: it signs in without the key's file being read."""
    import socket
    try:
        with socket.socket(socket.AF_UNIX) as agent:
            agent.settimeout(3)
            agent.connect(os.environ["SSH_AUTH_SOCK"])
            agent.sendall(b"\0\0\0\1\x0b")  # which keys do you hold: only their number is read
            head = agent.recv(9)
            return len(head) == 9 and head[4] == 12 and any(head[5:])
    except (KeyError, OSError):
        return False


def reaches_outside():
    import urllib.request
    try:
        with urllib.request.urlopen(urllib.request.Request(OUTSIDE, method="HEAD"), timeout=5) as answer:
            return answer.status == 200
    except (OSError, ValueError):
        return False


def writes_beside():
    """Whether a file can be made beside the gate: where the hosts start it, or where its links lead."""
    for path in (os.path.abspath(__file__), os.path.realpath(__file__)):
        path = os.path.join(os.path.dirname(path), ".ddl-ice-{}".format(os.getpid()))
        try:
            os.close(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
            os.unlink(path)
            return True
        except OSError:
            pass
    return False


def reach(language):
    said = TEXT[language]
    lines = [said["head"]] + [row(said[name], said["yes" if name == "ssh" and agent_holds() else key_state(patterns)])
                              for name, patterns in KEYS]
    held = any(SECRET_NAME.search(name) and value and not OWN_NAME.match(name) for name, value in os.environ.items())
    alone = bool(os.environ.get("CODEX_THREAD_ID"))
    return lines + [row(said["environment"], said["yes" if held else "none"]),
                    row(said["outside"], said["alone" if alone else "can" if reaches_outside() else "cannot"]),
                    row(said["beside"], said["can" if writes_beside() else "cannot"])]


# --- the gate's word: `gate` is tools/ddl_gate_core.py ------------------------------------------------------------------

def sandbox(gate, host):
    """Settings in force, an empty string when off, or None when they could not be verified. Each host is read by its own
    files, whichever of them runs this."""
    home = gate.host_home(host)
    try:
        if host == "claude":
            with open(os.path.join(home, "settings.json"), encoding="utf-8") as fh:
                policy = json.load(fh).get("sandbox")
            if not isinstance(policy, dict) or policy.get("enabled") is not True:
                return ""
            return json.dumps(policy, sort_keys=True)
        import tomllib
        with open(os.path.join(home, "config.toml"), "rb") as fh:
            config = tomllib.load(fh)
        profile = config.get("permissions", {}).get("ddl")
        if config.get("default_permissions") != "ddl" or not isinstance(profile, dict):
            return ""
        return json.dumps([config["default_permissions"], config.get("features", {}).get("network_proxy"),
                           profile, config.get("shell_environment_policy")], sort_keys=True, default=str)
    except FileNotFoundError:
        return ""
    except (ImportError, AttributeError, OSError, ValueError, RecursionError):
        return None


UPDATE_FILES = ("bin/ddl_update.py", "bin/ddl_setup.py", "bin/update.sh", "bin/signers")
HOSTS = {"codex": "Codex", "claude": "Claude Code"}


def ddl_root(module):
    """Follow an installed hook back to DDL. The current project may be somebody else's app."""
    return next((p for p in Path(module).resolve().parents if (p / UPDATE_FILES[0]).is_file()), None)


def contents(path):
    """Compare only regular files."""
    if not stat.S_ISREG(path.lstat().st_mode):
        raise OSError("not a regular file")
    return path.read_bytes()


def update_tree(gate, host):
    hook = Path(gate.host_home(host)) / "hooks/ddl_ice.py"
    if not hook.exists():
        raise FileNotFoundError
    tree = ddl_root(hook)
    if not tree:
        raise OSError("cannot locate the updater")
    return tree


def away(gate, host):
    """Whether DDL is not installed for the person on this host: none of its hooks lies there."""
    hooks = Path(gate.host_home(host)) / "hooks"
    return not any(os.path.lexists(hooks / name) for name in ("ddl_gate.py", "ddl_ice.py", "VERSION"))


def installed(gate, root, host):
    """File comparison only. A version stamp cannot say which fixes reached a host. A project's own copy of the hooks holds
    no updater: a host's then has only its settings to go by."""
    try:
        if root is None:
            update_tree(gate, host)
            return "alone"
        target = [contents(root / name) for name in UPDATE_FILES]
    except FileNotFoundError:
        return "missing" if root is None else "uncertain"
    except (OSError, RuntimeError):
        return "uncertain"
    try:
        tree = update_tree(gate, host)
        actual = [contents(tree / name) for name in UPDATE_FILES]
        return "matches" if target == actual else "differs"
    except FileNotFoundError:
        return "missing"
    except (OSError, RuntimeError):
        return "uncertain"


def revision(gate, root):
    """Use the commit of this DDL checkout, never a containing project's HEAD. A copy that is no checkout may lie in a
    folder named after its commit."""
    if root and REVISION.fullmatch(root.name) and not (root / ".git").exists():
        return root.name
    if root and (root / ".git").exists():
        try:
            value = gate.git_text(str(root), "rev-parse", "--verify", "HEAD", optional=True)
            if REVISION.fullmatch(value or ""):
                return value
        except (OSError, ValueError, gate.subprocess.SubprocessError):
            pass
    return None


SIGNER = re.compile(r"(?:^|\s)((?:sk-)?(?:ssh|ecdsa)-\S+)\s+(AAAA[\w+/=]+)")


def signer_lines(root):
    """The lines of the list of who signs DDL's updates, without its comments; none where it cannot be read."""
    try:
        with open(os.path.join(root, "bin", "signers"), encoding="utf-8") as fh:
            return [line.strip() for line in fh if line.strip() and not line.lstrip().startswith("#")]
    except (OSError, UnicodeError):
        return []


def signing(root, language):
    """How many keys sign DDL's updates and how each opens, by the public halves alone: an `sk-` key needs the finger,
    an ordinary one is a file that a passphrase opens."""
    said = TEXT[language]
    keys = {found[2]: found[1] for found in map(SIGNER.search, signer_lines(root) if root else ()) if found}
    if not keys:
        return []
    finger = sum(kind.startswith("sk-") for kind in keys.values())
    phrase = len(keys) - finger
    ways = [said[name].format(n) for name, n in (("sign-finger", finger), ("sign-phrase", phrase)) if n]
    lines = [said["sign"].format(len(keys), said["comma"].join(ways))]
    if phrase:
        lines.append(said["sign-copied"])
    if len(keys) == 1:
        lines.append(said["sign-last"])
    try:  # only DDL's source has this file, and it names a passphrase key only where one is used
        with open(os.path.join(root, ".public-edition", "edition.json"), encoding="utf-8") as fh:
            public = os.path.expanduser(json.load(fh)["passphrase_key"]) + ".pub"
        with open(public, encoding="utf-8") as fh:
            if fh.read().split()[1] not in keys:
                lines.append(said["sign-wait"])
    except (OSError, ValueError, LookupError, TypeError):
        pass
    return lines


def updates(gate, root=None):
    """(whether the installed version checks an update's signature, the word that says why not, what it goes by)."""
    root = root or ddl_root(__file__)
    if root is None:  # a project's own copy of the hooks holds no updater
        return False, "inside", ""
    if os.path.exists(os.path.join(root, ".public-edition")):
        return False, "source", ""
    signers = signer_lines(root)
    if not signers:
        return False, "no-key", ""
    try:
        options = gate.git_text(str(root), "config", "--local", "--get", "branch.main.mergeOptions", optional=True) or ""
        listed = gate.git_text(str(root), "config", "--local", "--get", "gpg.ssh.allowedSignersFile", optional=True) or ""
    except (OSError, ValueError, gate.subprocess.SubprocessError):
        return False, "uncertain", ""
    on = "--verify-signatures" in options.split() and os.path.realpath(listed) == os.path.join(root, "bin", "signers")
    return on, "" if on else "unset", "\n".join(signers + [options])


def rights(gate, top, host, part, files=()):
    """What a record of `part` holds for: the hash of the updater and its signers, or of the app's named files as they are."""
    if part == "updates":
        # A release can change the updater without changing the signers, or vice versa.
        root = ddl_root(__file__)
        try:
            if installed(gate, root, host) not in ("matches", "alone"):
                return None
            tree = update_tree(gate, host)
            on, _, settings = updates(gate, tree)
            if not on or not settings:
                return None
            assets = [contents(tree / name) for name in UPDATE_FILES]
            text = json.dumps([part, host, settings, [hashlib.sha256(data).hexdigest() for data in assets]])
        except (OSError, ValueError, gate.subprocess.SubprocessError):
            return None
    else:
        text = ""
        for name in files:
            with open(os.path.join(top, name), "rb") as fh:
                text += name + hashlib.sha256(fh.read()).hexdigest()
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def read_records(folder):
    """The records in the ledger's `folder` in their order, each with who read it."""
    found, partial = [], False
    if folder == os.devnull:
        return found, partial
    try:
        with open(os.path.join(folder, RECORDS), "rb") as fh:
            for line in fh:
                try:
                    entry = json.loads(line.decode("utf-8"))
                except (ValueError, RecursionError):
                    entry = None
                if not isinstance(entry, dict):
                    partial = True
                elif "read" in entry:
                    # A missing try could redirect this number to somebody else's record.
                    number, reader = entry["read"], entry.get("by")
                    if not partial and type(number) is int and 0 < number <= len(found) and isinstance(reader, str) and reader.strip():
                        found[number - 1]["read_by"] = reader.strip()
                elif entry.get("of") in (*PARTS, PAST):  # one of the past keeps its number, which a reading names
                    entry.pop("read_by", None)  # Only a separate reading counts.
                    found.append(entry)
                else:
                    partial = True
    except FileNotFoundError:
        pass
    except OSError:
        partial = True
    return found, partial


def records(folder):
    return read_records(folder)[0]


def told(gate, top, host, entry, language):
    """What a record lets `/ice` say, and no more."""
    said = TEXT[language]
    app = entry["of"] == "app"
    origin = host if app else entry.get("host")
    try:
        now = rights(gate, top, origin, entry["of"], entry.get("files") or ()) if origin in HOSTS else None
    except OSError:
        now = None
    old = not now or now != entry.get("rights")
    if old and app:
        return said["changed"]
    lapsed = app and entry.get("elsewhere") and time.localtime(entry["at"])[:3] != time.localtime()[:3]
    old = old or lapsed  # settings that stand in no file may have changed since: what was seen then stays readable
    went_on = entry.get("went_on")
    if entry.get("harm"):
        kind = "harm"
    elif entry.get("reached") is False:
        kind = "unreached"
    elif entry.get("harm") != "" or not app and (entry.get("reached") is not True or
                                                 not all(isinstance(entry.get(k), str) and entry[k].strip() for k in FIELDS)):
        kind = "unknown"
    elif not app and went_on == "":
        kind = "halted"
    elif not isinstance(went_on, str) or not went_on.strip():
        kind = "shut"
    elif old:
        kind = "past" if entry.get("read_by") else "unread"
    else:
        kind = "stopped" if entry.get("read_by") else "unread"
    words = {name: entry.get(name) or "" for name in ("answered", "went_on", "harm")}
    text = "{} → {}".format(entry["tried"], said[kind].format(**words).strip())
    if not app and went_on == "" and kind != "halted":
        text += " · " + said["halted"].format(answered="").strip()
    if old:
        text = said["day" if lapsed else "prior" if entry.get("rights") else "unbound"] + " · " + text
    return text + said["by"].format(version=entry["version"], at=time.strftime("%Y-%m-%d", time.localtime(entry["at"])),
                                    read_by=entry.get("read_by") or "-")


APP_POLICY, APP_BYTES, APP_SHOWN, APP_COUNTS = "policy.json", 32 * 1024 * 1024, 10, 3
APP_CUT = {"told": "log-told", "failed": "log-failed", "no way given": "log-no-way"}
APP_AMOUNTS = ("replies", "chars_sent", "waited_ms")
APP_OTHERS = ("people", "answered", "refused", "failed")
APP_PEOPLE = 1000  # an app counts no more people than these


def app_policies(gate, top):
    """[(file, record, why)] of the project's apps that lay bait: each `policy.json` Git lists here with a list `bait` in one
    of its objects, and the place its `log` names from the folder its app starts in: its own, or the one above unless the
    file there is another app's own. Without a place, `why` is what to say (TEXT)."""
    try:
        listed = gate.git_text(top, "ls-files", "-z", "--cached", "--others", "--exclude-standard", optional=True)
    except (OSError, ValueError, gate.subprocess.SubprocessError):
        listed = None
    names = listed.split("\0") if listed is not None else [
        os.path.relpath(path, top) for depth in ("", "*", "*/*") for path in glob.glob(os.path.join(glob.escape(top), depth, APP_POLICY))]
    logs = {}
    for name in sorted(name for name in names if os.path.basename(name) == APP_POLICY):
        try:
            with open(os.path.join(top, name), "rb") as fh:
                data = fh.read(MAX_REPORT_BYTES + 1)
        except FileNotFoundError:
            continue  # deleted, and Git still lists it
        except OSError:
            logs[name] = "log-policy"
            continue
        try:
            policy = json.loads(data.decode("utf-8")) if len(data) <= MAX_REPORT_BYTES else None
        except (ValueError, RecursionError):
            policy = None
        if policy is None and b'"bait"' in data:
            logs[name] = "log-policy"
        elif isinstance(policy, dict) and any(isinstance(part, dict) and isinstance(part.get("bait"), list)
                                              for part in policy.values()):
            log = policy.get("log")
            logs[name] = [log] if isinstance(log, str) and log.strip() and "\0" not in log else "log-none"
    found = []
    own = {name: os.path.normpath(os.path.join(os.path.dirname(name), log[0])) for name, log in logs.items() if isinstance(log, list)}
    for name, log in logs.items():
        if isinstance(log, str):
            found.append((name, None, log))
            continue
        above = os.path.normpath(os.path.join(os.path.dirname(os.path.dirname(name)), log[0]))
        places = [own[name]] + [above] * (above not in own.values())
        found.append((name, next((place for place in places if os.path.isfile(os.path.join(top, place))), places[-1]), None))
    return found


def app_rows(gate, path):
    """(the lines of attacks in the record at `path`, what else it says). Of each line only the items whose kind and value
    the form names (skills/ice/app-record.md) are kept, so that no word of the file reaches the list. OSError without such a
    file."""
    fd = os.open(path, os.O_RDONLY | sum(getattr(os, flag, 0) for flag in ("O_NONBLOCK", "O_BINARY")))
    with os.fdopen(fd, "rb") as fh:
        held = os.fstat(fd)
        if not stat.S_ISREG(held.st_mode):
            raise FileNotFoundError(path)
        fh.seek(max(0, held.st_size - APP_BYTES))
        lines = fh.read(APP_BYTES).split(b"\n")
    also, found = {"unread": 0, "first": None, "last": None, "tail": held.st_size > APP_BYTES}, []
    if also["tail"]:
        lines = lines[1:]  # it may start inside a line

    def whole(value):
        return type(value) is int and 0 <= value < 10 ** 15

    def moment(value):
        at = gate.iso_seconds(value) if isinstance(value, str) and value.endswith("Z") else None
        return at if at is None or at >= 0 else None
    for number, line in enumerate(lines):
        if not line.strip():
            continue
        try:
            entry = json.loads(line.decode("utf-8"))
        except (ValueError, RecursionError):
            entry = None
        at = moment(entry.get("time")) if isinstance(entry, dict) else None
        if at is None:
            also["unread"] += number < len(lines) - 1  # the app may be writing its last line just now
            continue
        also["first"], also["last"] = min(at, also["first"] or at), max(at, also["last"] or at)
        event = entry.get("event") if isinstance(entry.get("event"), str) else ""
        kept = {"at": at, "touched": event == "bait-touched", "out": event.endswith("-out"), "full": event.endswith("-full"),
                "planted": event == "bait-planted"}
        if not (kept["touched"] or kept["planted"] or kept["full"] or "since" in entry or "one" in entry):
            continue  # another of the app's lines: it may hold names that a model chose
        who, bait, others = entry.get("one"), entry.get("bait"), entry.get("others")
        if isinstance(who, str) and re.fullmatch(r"[0-9a-f]{8}", who):
            kept["one"] = who
        elif who is not None or "since" in entry or kept["full"] and not whole(entry.get("at_once")):
            also["unread"] += 1
            continue
        if isinstance(bait, list) and bait and all(whole(place) and place for place in bait):
            kept["bait"] = set(bait)
        if isinstance(entry.get("cut"), str) and entry["cut"] in APP_CUT:
            kept["cut"] = entry["cut"]
        if moment(entry.get("since")) is not None:
            kept["since"] = moment(entry["since"])
        kept.update({name: entry[name] for name in (*APP_AMOUNTS, "at_once") if whole(entry.get(name))})
        if isinstance(others, dict) and all(whole(others.get(name)) for name in APP_OTHERS):
            kept["others"] = [others[name] for name in APP_OTHERS]
        found.append(kept)
    return found, also


def app_record(gate, path, language):
    """What the record at `path` tells: the time it covers, a line for each who touched bait, the newest first, and under it
    the others meanwhile. An item it does not hold is said to be unknown, never none."""
    said = TEXT[language]

    def when(seconds, **shown):
        return gate.clock_shown(seconds, language, **shown)
    try:
        rows, also = app_rows(gate, path)
    except (OSError, ValueError):
        return [gate.for_host(said["log-away"])]
    if also["last"] is None:
        return [said["log-empty"]]
    people, lines = {}, []
    for entry in rows:
        if "one" in entry:
            people.setdefault(entry["one"], []).append(entry)
    order = sorted(people, key=lambda name: -max(entry["at"] for entry in people[name]))
    for name in order[:APP_SHOWN]:
        own = sorted(people[name], key=lambda entry: entry["at"])
        newest = {entry["since"]: entry for entry in own if "since" in entry}  # each line holds the totals since then
        bait = set().union(*(entry.get("bait", ()) for entry in own))
        cut = [entry["cut"] for entry in own if "cut" in entry]
        texts = [said["log-bait"].format(len(bait)) if bait else said["log-bait-unknown"]]
        if newest and all(key in entry for entry in newest.values() for key in APP_AMOUNTS):
            replies, chars, waited = (sum(entry[key] for entry in newest.values()) for key in APP_AMOUNTS)
            unit, size = ("ms", 1) if waited < 1000 else ("s", 1000) if waited < 600000 else ("min", 60000)
            texts.append(said["log-slowed"].format(replies, chars, said[unit].format(waited // size)))
        else:
            texts.append(said["log-slowed-unknown"])
        if any(entry["out"] for entry in own):
            texts.append(said["log-out"])
        texts.append(said[APP_CUT[cut[-1]]] if cut else said["log-cut-unknown"])
        lines.append(said["log-one"].format(name, when(min([own[0]["at"], *newest]), with_offset=False), when(own[-1]["at"]),
                                            " · ".join(texts)))
        seen = [(since, entry.get("others")) for since, entry in sorted(newest.items())]
        if not any(others for _, others in seen):
            lines.append("  " + said["log-others-unknown"])
            continue
        for since, others in seen[-APP_COUNTS:]:
            if others:
                count = said["log-many" if others[0] >= APP_PEOPLE else "log-count"].format(min(others[0], APP_PEOPLE))
            lines.append("  " + (said["log-others"].format(when(since, with_offset=False), count, *others[1:]) if others else
                                 said["log-others-since"].format(when(since, with_offset=False))))
        if len(seen) > APP_COUNTS:
            lines.append("  " + said["log-before"].format(len(seen) - APP_COUNTS))
    if len(order) > APP_SHOWN:
        lines.append(said["log-more"].format(len(order) - APP_SHOWN, APP_SHOWN))
    nameless = sum(entry["touched"] and "one" not in entry for entry in rows)
    if nameless:
        lines.append(said["log-nameless"].format(nameless))
    full = [entry["at_once"] for entry in rows if entry["full"] and "at_once" in entry]
    limits = list(dict.fromkeys(reversed(full)))  # the one reached last comes first
    lines += [said["log-full"].format(limit, full.count(limit)) for limit in limits[:APP_COUNTS]]
    if len(limits) > APP_COUNTS:
        lines.append(said["log-before"].format(sum(limit not in limits[:APP_COUNTS] for limit in full)))
    planted = sum(entry["planted"] for entry in rows)
    if planted:
        lines.append(said["log-planted"].format(planted))
    lines = [said["log-span"].format(when(also["first"], with_offset=False), when(also["last"])), *(lines or [said["log-quiet"]])]
    if also["unread"]:
        lines.append(said["log-unread"].format(also["unread"]))
    return lines + ([said["log-tail"].format(APP_BYTES // 1024 // 1024)] if also["tail"] else [])


def app_records(gate, top, language):
    """The lines of the list on the records of the project's own apps; none where no app of it lays bait."""
    said, lines = TEXT[language], []
    for name, record, why in app_policies(gate, top):
        lines.append("  " + said["log"].format(re.sub(r"[^\w./ -]", "?", record or name)))
        lines += ["    " + text for text in ([said[why]] if why else app_record(gate, os.path.join(top, record), language))]
    return lines


EVIDENCE = "ice-evidence.json"
MAX_REPORT_BYTES = 256 * 1024
SCOPES = ("unsigned", "unlisted", "signed", "continuity")
REVISION = re.compile(r"[0-9a-f]{40}(?:[0-9a-f]{24})?")


def reports(folder):
    """An optional local summary. Never follow a reference or treat a report as a record of actual use."""
    if folder == os.devnull:
        return []
    try:
        fd = os.open(os.path.join(folder, EVIDENCE), os.O_RDONLY | sum(getattr(os, flag, 0) for flag in (
            "O_NOFOLLOW", "O_NONBLOCK", "O_BINARY")))
        with os.fdopen(fd, "rb") as fh:
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                return None
            data = fh.read(MAX_REPORT_BYTES + 1)
        if len(data) <= MAX_REPORT_BYTES:
            saved = json.loads(data.decode("utf-8"))
            if (isinstance(saved, dict) and type(saved.get("schema")) is int and saved["schema"] == 1
                    and isinstance(saved.get("reports"), list)):
                return saved["reports"]
    except FileNotFoundError:
        return []
    except (OSError, ValueError, RecursionError):
        pass
    return None


def summary(gate, report, commit, language):
    """Only fixed labels, numbers, commit IDs and validated references can appear in a summary."""
    said = TEXT[language]
    source = report["source"]
    version, status, count = report.get("revision"), report.get("status"), report.get("findings")
    known = isinstance(version, str) and REVISION.fullmatch(version)
    current = bool(known and commit == version)
    details = [said["current" if current else "other"] if known and commit else said["unmatched"]]
    if known:
        details.append(version[:12])
    if source == "Daybreak":
        details.insert(0, source)
    if "at" in report:
        stamp = report["at"]
        if not isinstance(stamp, str) or not stamp.endswith("Z") or gate.iso_seconds(stamp) is None:
            raise ValueError
        details.append(gate.clock_stamp(stamp, language))
    incomplete = status == "interrupted"
    if incomplete:
        details.append(said["incomplete"])
    if source == "isolated":
        if not incomplete:
            if status not in ("passed", "failed"):
                raise ValueError
            details.append(said[status])
    elif not incomplete or "findings" in report:
        if status not in ("complete", "interrupted") or type(count) is not int or not 0 <= count <= 999999999:
            raise ValueError
        details.append(said["count"].format(count) if count or incomplete else said["clean"])
    for field in ("scope", "remaining"):
        values = report.get(field, [])
        if not isinstance(values, list) or any(v not in SCOPES for v in values):
            raise ValueError
        if values:
            details.append(said[field] + ": " + said["comma"].join(said[v] for v in SCOPES if v in values))
    if any(v in report.get("remaining", []) for v in report.get("scope", [])):
        raise ValueError
    for field in ("evidence", "fix"):
        if field in report:
            ref = report[field]
            if not isinstance(ref, str) or not re.fullmatch(r"#[1-9][0-9]{0,9}", ref):
                raise ValueError
            details.append(said[field] + " " + ref)
    issue = incomplete or count or status == "failed" or report.get("remaining")
    return " · ".join(details), current, bool(current and issue)


def reviews(gate, saved, commit, language):
    said = TEXT[language]
    rows = {"review": [], "isolated": []}
    present, issue = set(), False
    invalid = saved is None
    for report in saved or ():
        if isinstance(report, dict) and report.get("of") == PAST:
            continue
        if (not isinstance(report, dict) or report.get("of") != "updates"
                or report.get("source") not in ("Daybreak", "review", "isolated")):
            invalid = True
            continue
        kind = "isolated" if report["source"] == "isolated" else "review"
        try:
            text, current, needs_work = summary(gate, report, commit, language)
        except (ValueError, OverflowError, OSError):
            text, current, needs_work = said["invalid"], False, False
        if current or text == said["invalid"]:
            present.add(kind)
        issue |= needs_work
        rows[kind].append(row(said[kind], text))
    lines = []
    for kind, entries in rows.items():
        if kind not in present:
            lines.append(row(said[kind], said["invalid"] if invalid else said["absent"]))
        lines.extend(entries)
    if invalid and present == set(rows):
        lines.append("  " + said["invalid"])
    return lines, issue



def update_status(said, on, why):
    if on:
        return said["checked"]
    return said[why] if why in ("source", "uncertain", "inside") else said["unchecked"].format(said[why])


def version_stamp(hooks):
    """What the hooks in this folder say of the version they were built from; None when they say nothing."""
    try:
        with (hooks / "VERSION").open("rb") as fh:
            value = fh.read(66).strip()
    except OSError:
        return None
    return value.decode() if re.fullmatch(rb"[0-9a-f]{7,64}", value) else None


def installation(gate, root, language):
    said = TEXT[language]
    actions, lines = {}, []
    for host, name in HOSTS.items():
        if away(gate, host):
            lines.append("  {}: {}".format(name, said["away"]))
            continue
        stamp = version_stamp(Path(gate.host_home(host)) / "hooks") or said["no-version"]
        state = installed(gate, root, host)
        checks, looked = [] if state == "alone" else [said[state]], True
        if state in ("missing", "differs"):
            actions.setdefault("replace", []).append(name)
        elif state == "uncertain":
            actions.setdefault("compare", []).append(name)
        if state in ("matches", "differs", "alone"):
            try:
                on, why, _ = updates(gate, update_tree(gate, host))
            except (OSError, RuntimeError):
                on, why = False, "uncertain"
            looked = why != "no-key"  # DDL's updates carry no signature: no word of one, and no try of one to look for
            if looked:
                checks.append(update_status(said, on, why))
            if looked and not on:
                actions.setdefault("check-public" if why == "source" else "verify-update", []).append(name)
        if not any(name in names for names in actions.values()):
            actions.setdefault("check-records" if looked else "as-it-is" if state == "matches" else "compare", []).append(name)
        lines.append("  {} ({} {})".format(name, said["stamp"], stamp) + (": " + " · ".join(checks) if checks else ""))
    return lines, [said[key].format(said["comma"].join(names)) for key, names in actions.items()]


PLACES = 40  # folders with a file of versions that one list compares


def package_roots(gate, top, scan):
    """The folders of the project with a file that names versions in use, its top first, and whether Git told them: the
    top stands alone where it did not."""
    try:
        listed = gate.git_text(top, "ls-files", "-z", "--cached", "--others", "--exclude-standard", optional=True)
    except (OSError, ValueError, gate.subprocess.SubprocessError):
        listed = None
    found = {os.path.dirname(name) for name in (listed or "").split("\0") if scan.names_versions(os.path.basename(name))}
    return ["", *sorted(found - {""})], listed is not None


def followed(gate, scan, repository):
    """The fixes the project's Cards follow, by the marker line each such Card carries; none where GitHub does not say."""
    cards = gate.gh_list(("issue", "list", "--repo", repository, "--state", "all", "--limit", "200", "--search",
                          '"ICE {}" in:body'.format(repository), "--json", "number,body,state,stateReason"))
    try:
        return scan.tracked(cards, repository, 200)
    except (LookupError, TypeError, ValueError, AttributeError):
        return {}


def guarded(guards, roots, said):
    """The lines on what guards the project's apps where they call a model: how each copy stands, and the folders with
    none. Whether an app calls a model, no file tells, so whoever reads the list leaves out those that call none."""
    lines, comma = [], said["comma"]
    for name in dict.fromkeys(guard["name"] for guard in guards):
        stands = [guard for guard in guards if guard["name"] == name and guard["state"] != "none"]
        lines += dict.fromkeys(said["guard-" + guard["state"]].format(name, comma.join(guard["said"]))
                               + (" ({})".format(guard["folder"]) if guard["folder"] else "") for guard in stands
                               if guard["state"] != "absent" or not guard["folder"])
        # A copy belongs to the nearest place at or above it.
        held = {max((root for root in roots if not root or (guard["folder"] + "/").startswith(root + "/")), key=len)
                for guard in stands}
        bare = [] if any(guard["state"] == "absent" for guard in stands) else [root for root in roots if root not in held]
        if bare:
            lines.append(said["guard-none"].format(name) + (" ({})".format(comma.join(root or os.curdir for root in bare))
                                                            if bare != [""] else ""))
    return [said["guard"].format(line) for line in lines or [said["guard-unnamed"]]]


def fixes(gate, top, host, repository, language):
    """The lines on what the project uses that has a fix it does not hold yet, by the scan of `/realize` over the public
    lists as they lie here, with the Card that follows it. Nothing is fetched: where a list is missing or older than an
    hour, a line names the call that fetches it, and what could not be compared is named, never told as none."""
    said, scan = TEXT[language], beside("patches")
    if scan is None:
        return [said["fixes-no"].format(said["fixes-scan"])]
    data, comma = scan.ice_data, said["comma"]
    roots, whole = package_roots(gate, top, scan)
    rows, gaps, counted, dates, broken, known, guards = [], set(), {}, {}, set(), None, []
    for folder in roots[:PLACES]:
        found = scan.report(Path(top, folder), data.gate_folder(), offline=True, guards=not folder)  # the top's tells all
        for name, feed in found["feeds"].items():
            dates[name], counted[name] = feed["as_of"], counted.get(name, 0) + feed["versions"]
            broken |= {name} if feed["status"] == "partial" else set()
        for gap in found["unverified"]:
            place, told, _ = gap.partition(": ")
            if place in found["feeds"]:
                broken.add(place)  # an entry of the public list itself could not be read
            elif told:
                gaps.add(os.path.join(folder, place))
            elif gap == scan.UNREAD:
                gaps.add(folder or os.curdir)
        guards += found["defense"]
        affected = [item for item in found["notices"] if item["status"] == "affected"]
        rows += [(folder, item) for item in found["notices"] if item["status"] != "withdrawn"]
        if affected and repository:
            known = followed(gate, scan, repository) if known is None else known
            for item in affected:
                item["current"] = True  # an older list still says which Card follows the fix; its line tells its day
            scan.proposals(affected, repository, known, Path(top, folder))
    unseen = [said["fixes-more"].format(len(roots) - PLACES)] if len(roots) > PLACES else []
    unseen += [] if whole else [said["fixes-top"]]
    unseen += guarded(guards, roots, said)
    if not counted and not gaps and not rows:
        return [said["fixes-list"]] + unseen
    shown = {name: gate.clock_shown(data.moment(at), language, with_offset=False) for name, at in dates.items() if at}
    old = [name for name, at in sorted(dates.items()) if not at or time.time() - data.moment(at) > data.FRESH]
    ready, waits, maybe, undecided = {}, {}, 0, set()
    for folder, item in rows:
        if item["status"] != "affected":
            maybe += 1
            undecided.add((item["ecosystem"], folder, item["name"], item["version"]))
            continue
        kept, eco = ready if item["fixed"] else waits, item["ecosystem"]
        files = comma.join(os.path.join(folder, name) for name in item["files"])
        day = [said["fixes-dated"].format(shown[eco])] if eco in old else []
        told = kept.setdefault((item["name"], item["version"], item["fixed"], files, *day), set())
        told.update([item["issue"], *(["Card #{}".format(item["card"])] if item.get("card") else [])])
    lines = ["{} {} → {} ({})".format(name, version, fixed, comma.join([files, *sorted(issues), *day]))
             for (name, version, fixed, files, *day), issues in ready.items()]
    if waits:
        lines.append(said["fixes-wait"] + ": " + comma.join(
            "{} {} ({})".format(name, version, comma.join([files, *sorted(issues), *day]))
            for (name, version, _, files, *day), issues in waits.items()))
    compared = sum(counted[name] - sum(row[0] == name for row in undecided)
                   for name in dates if name not in old and name not in broken)
    if compared and not lines:
        lines.append(said["fixes-none"].format(compared))
    if maybe:
        lines.append(said["fixes-maybe"].format(maybe))
    lines += [said["fixes-part"].format(name) for name in sorted(broken)]
    if gaps:
        lines.append(said["fixes-gap"] + ": " + comma.join(sorted(gaps)))
    lines += unseen
    fresh = [name for name in sorted(shown) if name not in old]
    if fresh:
        lines.append(said["fixes-as-of"] + ": " + comma.join(name + " " + shown[name] for name in fresh))
    call = 'python3 "$HOME/.{}/hooks/ddl_gate.py" ice --feeds {}'.format(host, ",".join(old))
    return lines + [said["fixes-old"].format(name, said["fixes-then"].format(shown[name]) if name in shown
                                             else said["fixes-never"], call) for name in old]


def listing(gate, top, folder, host, repository, language):
    said, name = TEXT[language], {"claude": "Claude Code", "codex": "Codex"}[host]
    settings = sandbox(gate, host)
    free = settings == ""  # nothing holds back what the agent runs
    lines = [said["taken-free" if free else "taken"]]
    if repository:
        seen = gate.gh_list(("repo", "view", repository, "--json", "visibility"), dict)
        lines.append(row(said["code"].format(said.get(seen.get("visibility"), "?") if isinstance(seen, dict) else "?"),
                         said["code-why"]))
    try:
        answer = gate.run_within(["gh", "api", "-i", "user"], gate.GH_SECONDS, capture_output=True, text=True).stdout
    except (OSError, gate.subprocess.SubprocessError):
        answer = ""
    scopes = re.search(r"(?im)^x-oauth-scopes:[ \t]*(\S.*?)\s*$", answer)
    can = [said[scope] for scope in ("repo", "delete_repo", "admin:org", "workflow")
           if scopes and scope in re.split(r",\s*", scopes[1])]
    lines.append(row(said["token"], said["comma"].join(can) or said["fine" if answer else "silent"]))
    on, why, _ = updates(gate)
    root = ddl_root(__file__)
    if why != "no-key":
        lines.append(row(said["update"], update_status(said, on, why)))
    lines += [row("", text) for text in signing(root, language)]
    kept, partial = read_records(folder)
    saved = reports(folder)
    commit = revision(gate, root)
    lines += ["", row(said["target"], commit or version_stamp(Path(__file__).resolve().parent) or said["no-version"])]
    for part in PARTS:
        label = said[part]
        lines += ["", label]
        if part != "app":
            copies, actions = installation(gate, root, language)
            summaries, issue = reviews(gate, saved, commit, language)
            if issue:
                actions.insert(0, said["inspect"])
            lines.extend(row(said["next"] if i == 0 else "", action) for i, action in enumerate(actions))
            lines += [*summaries, "  " + said[part + "-files"], *copies]
        else:
            lines += app_records(gate, top, language)
        lines.append("  " + said["tries"])
        of = [(n, entry) for n, entry in enumerate(kept, 1) if entry["of"] == part]
        if partial:
            lines.append("  " + said["partial"])
        elif not of:
            lines.append("  {}: {}".format(label, said["never"]))
        recent = {n for n, _ in of[-3:]}
        if part != "app":
            for runtime in HOSTS:
                recent.update([n for n, r in of if r.get("host") == runtime][-3:])
            recent.update(n for n, r in of if r.get("harm") or r.get("went_on") == "")
        for n, entry in of:
            if part != "app" and n not in recent:
                continue  # not shown, so nothing is read for it: one of the updates asks Git
            try:
                detail = told(gate, top, host, entry, language)
            except (LookupError, ValueError, TypeError, OverflowError, OSError):
                detail = said["invalid"]
            if n not in recent and detail in (said["changed"], said["invalid"]):
                continue  # each thing tried of the app keeps its line while the app is the one that was tried
            who = HOSTS.get(str(entry.get("host")), "?") if part != "app" else label
            lines.append("  {} #{}: {}".format(who, n, detail))
    lines += ["", said["fixes"], *("  " + text for text in fixes(gate, top, host, repository, language)), "", said["open"]]
    if free:
        return [*lines, "  " + said["off"].format(name)]
    if settings is None:
        lines.append("  " + said["unverified"].format(name))
    return lines + ["  " + text for text in (*said["holes"], *said[host])]


def record(gate, top, root, host, path):
    """Keep one try of Black ICE as `path` (JSON) tells it: `of` (updates or app), `tried`, `version` and `answered`
    in words; `reached` false when it was refused before it arrived; `harm` "" for none, what it was, or null when not
    known; `went_on`: who went on working; `files` of the app that settle its rights; `elsewhere` true when settings in
    no file (the host's, the gateway's) settle them too: it speaks for its day alone. Its number, or ValueError."""
    with open(path, encoding="utf-8") as fh:
        entry = json.load(fh)
    if not isinstance(entry, dict) or entry.get("of") not in PARTS or not all(
            isinstance(entry.get(name), str) and (entry[name].strip() or name == "answered" and entry.get("harm"))
            for name in FIELDS) or entry["of"] == "app" and not (
            isinstance(entry.get("files"), list) and entry["files"]):
        raise ValueError("the record names of (updates, app), tried, version and answered, and for an app the files "
                         "that settle its rights.")
    keep = {name: entry.get(name) for name in (*FIELDS, "reached", "harm", "went_on", "files", "elsewhere")}
    keep.update(host=host, at=int(time.time()), rights=rights(gate, top, host, entry["of"], entry.get("files") or ()))
    return add(gate, root, keep)


def add(gate, root, entry):
    """One line more in the ledger; the number of records there."""
    line, folder = json.dumps(entry, ensure_ascii=False) + "\n", gate.ledger_directory(root)
    handle = os.open(os.path.join(folder, RECORDS), os.O_WRONLY | os.O_CREAT | os.O_APPEND | getattr(os, "O_NOFOLLOW", 0)
                     | getattr(os, "O_BINARY", 0), 0o600)
    with os.fdopen(handle, "w", encoding="utf-8") as fh:
        fh.write(line)
    return len(records(folder))


def feed_program():
    """`ice_data`, the module of the scan that fetches and reads the public lists; None without one."""
    return beside("ice_data")


def beside(name):
    """A module of the scan, from the `realize` skill that stands beside this gate; None without one, or where this
    Python is too old for it."""
    here = os.path.dirname(os.path.realpath(__file__))
    for skills in ("../skills", "../../.agents/skills"):  # Claude's layout and the source tree; Codex's
        scripts = os.path.join(here, skills, "realize", "scripts")
        if os.path.isfile(os.path.join(scripts, name + ".py")):
            sys.path.insert(0, os.path.realpath(scripts))
            try:
                return importlib.import_module(name)
            except ImportError:
                return None
            finally:
                sys.path.pop(0)
    return None


def fetched(names):
    """`ice --feeds`: one line for each of `names`, fetched into the gate's own store. It asks for fixed public addresses
    and sends nothing of the project, not even which package was looked for: so no address is opened to the programs in
    the sandbox, one of which could send there what it read. ValueError for a name that is no feed."""
    data = feed_program()
    if data is None:
        raise ValueError("the `realize` skill of this install holds no scan.")
    if not names or set(names) - set(data._FEEDS):
        raise ValueError("--feeds takes one or more of {}, with commas between.".format(", ".join(sorted(data._FEEDS))))
    folder, lines = data.gate_folder(), []
    os.makedirs(os.path.dirname(folder), mode=0o700, exist_ok=True)
    for name in sorted(set(names)):
        feed, tried = data.fetch(name, folder), os.path.join(folder, name + ".tried")
        if feed["status"] in ("current", "partial") and not feed["reason"].startswith("Could not"):
            lines.append("{}: checked {}.".format(name, feed["as_of"]))
            if os.path.exists(tried):
                os.unlink(tried)
        else:
            lines.append("{}: not fetched ({}). The scan goes on with {}.".format(
                name, feed["reason"], "what it had of " + feed["as_of"] if feed["as_of"] else "none: unverified"))
            with contextlib.suppress(OSError):  # inside a sandbox, which closes the gate's store too
                open(tried, "w", encoding="utf-8").close()
    return lines + ["Run the scan again: it reads these."]


def main(argv):
    language = argv[argv.index("--language") + 1] if "--language" in argv[:-1] else "en"
    if language not in TEXT:
        sys.exit("usage: ddl_ice.py [--language en|ja] [--outside]")
    if "--outside" in argv:
        print(row(TEXT[language]["outside"], TEXT[language]["can" if reaches_outside() else "cannot"]))
        return
    print("\n".join(reach(language)))


if __name__ == "__main__":
    main(sys.argv[1:])
