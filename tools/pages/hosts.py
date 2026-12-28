"""What happens in Claude Code and in Codex where the two differ: the one place the benchmark page's chapter of what is
supported and the table of docs/hosts.md and docs/ja/hosts.md take it from.

A sentence here is a fact checked on the host or read in its own documents; which of the two SUPPORT says beside it.
"""
from html import escape

LANGS = ("ja", "en")
# When it matters to the reader, what happens in Claude Code, what happens in Codex; in the order of the documents.
FACTS = {
    "start": (("始める", "You start"),
              ("ターミナルで`/ddl`と打ちます。", "Type `/ddl` in the terminal."),
              ("デスクトップアプリで`$ddl`と打ちます。コマンドの一覧には「$DDL」と表示されます。",
               "Type `$ddl` in the desktop app; its list of commands shows it as “$DDL”.")),
    "ask": (("質問に答える", "You are asked a question"),
            ("選択肢が開き、質問は会話に残ります。設定によっては放置すると時間切れになりますが、時間切れは答えになりません。",
             "The choices open, and the question stays in the conversation. With some settings it times out when left alone; a "
             "timeout is no answer."),
            ("返事を30分まで終わらせずに待ち、質問はそのあいだ画面に出ています。過ぎると消え、次に話しかけたときに、もう一度出すかを聞かれます。",
             "It holds its reply for up to 30 minutes, and the question stays on the screen that long. After that you are asked, "
             "when you next speak, whether to show it again.")),
    "allow": (("許可が要る", "Permission is needed"),
              ("承認した範囲の操作は聞かれずに進みます。ほかの操作はClaude Codeの権限の設定に従います。",
               "Calls inside what you approved go on unasked. Others follow Claude Code’s own permission settings."),
              ("承認した範囲の操作は聞かれずに進みます。ほかの操作がサンドボックスの外に出るときは、Codexに聞かれることがあります。",
               "Calls inside what you approved go on unasked. Codex may ask about others that leave its sandbox.")),
    "refuse": (("承認した範囲の外に出る", "A call goes outside what you approved"),
               ("ゲートが断り、次の手を示します。", "The gate refuses and names the next call."),
               ("ゲートが断り、次の手を示します。CodexがDDLのフックについて聞いたときに信頼を選ぶまでは動きません。",
                "The gate refuses and names the next call, but does not run until you choose Trust when Codex asks about DDL’s "
                "hooks.")),
    "reach": (("エージェントがプログラムを動かす", "The agent runs a program"),
              ("DDLは制限しません。`/sandbox`でClaude Codeのサンドボックスをオンにしないかぎり、プログラムはあなたの権限でファイルを読み書きし、どこへでもつながります。",
               "DDL sets no limit. Unless you turn on Claude Code’s own sandbox with `/sandbox`, the program reads and writes "
               "files with your rights and connects anywhere."),
              ("DDLは制限しません。Codexがはじめから持つサンドボックスは、設定を変えないかぎり、書き込める場所を作業フォルダと一時フォルダに絞り、通信をオフにします。",
               "DDL sets no limit. Unless you change its settings, the sandbox Codex comes with limits writing to the working "
               "folder and temporary folders, and turns network access off.")),
    "check": (("長い検査を待つ", "A long check runs"),
              ("検査はバックグラウンドで動き、終わると会話が自分で続きを始めます。そのあいだも話せます。",
               "The check runs in the background, and the conversation goes on by itself when it ends. You can talk meanwhile."),
              ("検査が終わるまで返事が続き、数時間になることもあります。話しかけると、次の操作に移るときに読みます。",
               "The reply goes on until the check has ended, sometimes for hours. It reads what you say when it moves to its next "
               "call.")),
    "speak": (("作業の途中で話しかける", "You write during the work"),
              ("次の操作に移るときに読みます。", "It reads your message at the next step."),
              ("次の操作に移るときに読みます。ワーカーを待っているあいだは、ワーカーが終わってから読むことがあります。",
               "It reads your message at the next step. While it waits for a worker, it may read it only when the worker is done.")),
    "tell": (("進み具合を知る", "It tells you how the work goes"),
             ("短い1行で知らせます。", "In one short line."),
             ("2〜3文で、見つけたことと理由も知らせます。", "In two or three sentences, with what it found and why.")),
    "turn": (("あなたの番になる", "It is your turn"),
             ("質問が会話に出ます。", "The question shows in the conversation."),
             ("質問が会話に出ます。デスクトップアプリの「Up Next」にも、何を待っているかが1行で出ます。",
              "The question shows in the conversation, and the desktop app’s “Up Next” says in one line what it waits for.")),
    "wake": (("返事が終わったあと", "The reply has ended"),
             ("会話を開いているあいだは、決めた時刻、検査の終わり、ほかの会話からのメッセージで動き出します。",
              "While the conversation is open it starts at a set time, at the end of a check and at another conversation’s message."),
             ("デスクトップアプリでは、承認した仕事が残っているあいだ1時間ごとに起きて、進み具合を言い、続きを進めます。残っていないときとターミナルでは、話しかけるまで動きません。",
              "In the desktop app, while work you approved is left, it wakes each hour, says how the work goes and goes on. With "
              "none left, and in a terminal, it does nothing until you write.")),
    "night": (("夜の作業と朝のブリーフ", "Night work and the morning brief"),
              ("夜の作業と朝のブリーフも受け持ちますが、この2つは実物でまだ検証していません。",
               "It also does the night’s work and the morning brief; these two are not yet checked on the real host."),
              ("夜の作業と朝のブリーフはClaude Codeの会話に任せます。",
               "A Claude Code conversation does the night’s work and the morning brief.")),
    "long": (("会話が長くなる", "The conversation gets long"),
             ("DDLの要約の大きさを設定したプロジェクトで、要約にあなたの言葉が残り、Cardの状態が渡ります。",
              "Where the project sets DDL’s size for a summary, the summary keeps your words and the Card’s state is handed over."),
             ("DDLの要約の大きさを設定したプロジェクトで、Cardの状態が渡ります。要約のしかたは指示できないので、あなたの言葉が残るとは限りません。",
              "Where the project sets DDL’s size for a summary, the Card’s state is handed over. How it summarizes cannot be told, so "
              "your words may not stay.")),
}
# Whether a part of the mechanism runs on a host, with the mark's icon and color on the page, and how that was checked.
# One rule for both hosts: what runs under a condition the sentence names, or in a way of its own, runs, and has the same
# mark; only what runs on a host under no condition has the other one, which is grey and no warning.
RUNS = {"yes": (("動く", "Works"), "check_circle", "works"), "no": (("動かない", "Does not run"), "do_not_disturb_on", "unmeasured")}
CHECKED = {"walked": ("実物で実行", "run on the real host"), "probe": ("実物で試験", "tried on the real host"),
           "part": ("一部だけ実物で確認", "partly checked on the real host"), "none": ("検証の記録なし", "no record of a check"),
           "no": ("検証の対象なし", "nothing to check")}
# The parts of DDL's mechanism the benchmark page goes through: its name, the facts that say it, and for Claude Code and
# for Codex whether it runs and how that was checked.
SUPPORT = (
    (("答えるまで待つ", "Waits for your answer"), ("ask",), ("yes", "probe"), ("yes", "part")),
    (("承認した範囲を聞かずに進む", "Goes on unasked inside what you approved"), ("allow",), ("yes", "probe"), ("yes", "walked")),
    (("範囲の外を断る", "Refuses what is outside it"), ("refuse",), ("yes", "walked"), ("yes", "part")),
    (("会話が要約されても続ける", "Goes on after a summary"), ("long",), ("yes", "walked"), ("yes", "walked")),
    (("自分でまた動き出す", "Starts again by itself"), ("wake",), ("yes", "part"), ("yes", "part")),
    (("夜の作業と朝のブリーフを受け持つ", "Does the night’s work and the morning brief"), ("night",), ("yes", "none"), ("no", "no")),
    (("長い検査のあいだも話せる", "Lets you talk during a long check"), ("check",), ("yes", "none"), ("yes", "none")),
)
HOSTS = ("Claude Code", "Codex")


def both(texts):
    return "".join(f'<span lang="{lang}">{text}</span>' for lang, text in zip(LANGS, texts))


def code(words):
    """A sentence with its `code` marked up."""
    parts = escape(words, quote=False).split("`")
    return "".join(f"<code>{part}</code>" if place % 2 else part for place, part in enumerate(parts))


def page_table():
    """The benchmark page's table: a row for each part of the mechanism, a column for each host."""
    def side(keys, place, runs, checked):
        name, picture, kind = RUNS[runs]
        words = [join.join(FACTS[key][place][at] for key in keys) for at, join in enumerate(("", " "))]
        return (f'<td><span class="state {kind}"><span class="icon" aria-hidden="true">{picture}</span>{both(name)}</span>'
                f'<p>{both(map(code, words))}</p><span class="note">{both(CHECKED[checked])}</span></td>')
    rows = "\n".join(f'<tr><th scope="row">{both(what)}</th>{side(keys, 1, *claude)}{side(keys, 2, *codex)}</tr>'
                     for what, keys, claude, codex in SUPPORT)
    heads = "".join(f'<th scope="col">{name}</th>' for name in (both(("DDLの仕組み", "DDL’s mechanism")), *HOSTS))
    return f'<table class="hosts"><thead><tr>{heads}</tr></thead>\n<tbody>\n{rows}\n</tbody></table>'


def document_table(lang):
    """The table of a language's hosts.md: a row for each moment, a column for each host."""
    at = LANGS.index(lang)
    rows = [" | ".join(text[at] if text is when else text[at].rstrip("。.") for text in (when, claude, codex))
            for when, claude, codex in FACTS.values()]
    return "\n".join(f"| {row} |" for row in (("場面", "When")[at] + " | Claude | Codex", "---|---|---", *rows)).replace(
        "| ---|---|--- |", "|---|---|---|")
