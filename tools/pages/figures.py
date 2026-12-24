"""The drawn figures of the guide, the benchmark and the README: one function a figure, both languages from one geometry.

A figure is 1000 units wide and uses only the classes of the ideas page's figure rules (`dd-figures`), so a page draws it
in its own colors, light and dark, and tools/pages/build.py writes the same drawing as a file that stands alone. Blue
(`you`) is what the human does, violet (`ddl`, `solid`) what DDL does, pale blue (`git`) what is kept.
"""
from html import escape

LANGS = ("ja", "en")
WIDTH = 1000
HEADS = (("h", "f-head"), ("p", "f-head-pri"), ("t", "f-head-ter"))  # the arrow heads: marker's letter, its class
LINES = {"": ("f-l", "h"), "dash": ("f-l f-dash", "h"), "pri": ("f-l-pri", "p"), "ter": ("f-l-ter", "t")}


class Figure:
    """The parts of one figure in one language, in the order they are drawn. A text is given in Japanese and, where it
    differs, in English; `|` breaks a line."""

    def __init__(self, name, lang, height, ja, en):
        self.name, self.lang, self.height, self.parts = name, lang, height, []
        self.alt = self.said(ja, en)

    def said(self, ja, en=None):
        return ja if self.lang == "ja" or en is None else en

    def text(self, x, y, ja, en=None, kind="", step=20):
        """Lines of text whose first baseline is y."""
        for place, line in enumerate(self.said(ja, en).split("|")):
            self.parts.append(f'<text class="{f"f-t {kind}".strip()}" x="{num(x)}" y="{num(y + place * step)}">'
                              f"{escape(line, quote=False)}</text>")

    def rect(self, x, y, width, height, kind="f-card", corner=16):
        self.parts.append(f'<rect class="{kind}" x="{num(x)}" y="{num(y)}" width="{num(width)}" height="{num(height)}" '
                          f'rx="{corner}"/>')

    def box(self, x, y, width, height, ja, en=None, kind="f-card", words="", corner=16, step=20):
        """A rectangle with its text centered in it."""
        self.rect(x, y, width, height, kind, corner)
        lines = self.said(ja, en).count("|")
        self.text(x + width / 2, y + height / 2 + 5 - lines * step / 2, ja, en, f"f-mid {words}".strip(), step)

    def line(self, path, kind="", start=False, end=True):
        """A line, with an arrow head at its end, at its start, at both or at none."""
        rule, letter = LINES[kind]
        head = f'url(#{letter}-{self.name}-{self.lang})'
        marks = "".join(f' marker-{place}="{head}"' for place, on in (("start", start), ("end", end)) if on)
        self.parts.append(f'<path class="{rule}" d="{path}"{marks}/>')

    def dot(self, x, y):
        self.parts.append(f'<circle class="f-dot" cx="{num(x)}" cy="{num(y)}" r="7"/>')

    def inner(self):
        """The markup inside the figure's `svg` element."""
        used = "".join(self.parts)
        heads = "".join(f'<marker id="{letter}-{self.name}-{self.lang}" viewBox="0 0 10 10" refX="9" refY="5" '
                        f'markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path class="{rule}" '
                        f'd="M0 0 L10 5 L0 10 z"/></marker>'
                        for letter, rule in HEADS if f"url(#{letter}-{self.name}-" in used)
        return "\n".join(([f"<defs>{heads}</defs>"] if heads else []) + self.parts)

    def svg(self):
        """The figure as a page holds it."""
        return (f'<svg data-figure="{self.name}" lang="{self.lang}" viewBox="0 0 {WIDTH} {self.height}" role="img" '
                f'aria-label="{escape(self.alt)}">\n{self.inner()}\n</svg>')


def num(value):
    return f"{value:.1f}".removesuffix(".0")


# The guide

def gap(lang):
    f = Figure("gap", lang, 318,
               "共有のデザインがないと、会話が途切れるたびに最初から説明し直す。共有のデザインがあると、次の会話も、別のハーネスも、"
               "ワーカーも、合意した内容から始められる。",
               "Without a design doc, every new conversation starts over. With a shared design doc, the next conversation, "
               "another harness and a worker all start from what was agreed.")
    heads = (("会話1", "Conversation 1", "Claude Code", "Claude Code"),
             ("会話2", "Conversation 2", "翌日のCodex", "Codex, the next day"),
             ("会話3", "Conversation 3", "並列で動くワーカー", "a worker beside it"))
    for x, (ja, en, under, below) in zip((200, 470, 740), heads):
        f.text(x + 115, 24, ja, en, "f-mid f-h")
        f.text(x + 115, 46, under, below, "f-mid f-sub")
    for x in (450, 720):
        f.line(f"M{x} 12 V 306", "dash", end=False)
    f.text(12, 103, "デザインが|ないとき", "Without a|design doc", "f-h", 22)
    f.box(200, 74, 230, 60, "合意する", "Agree on the design")
    for x in (470, 740):
        f.box(x, 74, 230, 60, "最初から説明し直す", "Start over", "f-card f-dash", "f-sub")
    f.text(12, 197, "デザインが|あるとき", "With a|design doc", "f-h f-pri", 22)
    f.box(200, 168, 230, 60, "合意する", "Agree on the design", "f-you", "f-b")
    for x in (470, 740):
        f.box(x, 168, 230, 60, "合意した内容から始める", "Start from the agreement", "f-ddl", "f-b")
    f.line("M315 230 V 260", "pri")
    f.text(325, 250, "書く", "write", "f-pri")
    for x in (585, 855):
        f.line(f"M{x} 262 V 232", "pri")
        f.text(x + 10, 250, "読む", "read", "f-pri")
    f.box(200, 264, 770, 42, "共有のデザイン: 人間が合意した内容", "The shared design doc: what the human agreed to", "f-solid",
          "f-on f-h", 21)
    return f


def doc(lang):
    f = Figure("doc", lang, 330,
               "左は共有のデザインが人間とLLMをつなぐ図。コードはデザインに基づいて書かれ、見つかった問題はデザインに反映される。"
               "右は現在のデザインを書くdesign.mdと、経緯を残すdesign-history.md。",
               "On the left, the shared design doc joins the human and the LLM; the code is written from it, and problems "
               "found on the way go back into it. On the right, design.md, the design that stands now, and design-history.md, "
               "how it came about.")
    f.box(12, 58, 130, 64, "人間", "Human", "f-you", "f-h", 32)
    f.box(222, 50, 180, 80, "共有のデザイン", "The shared|design doc", "f-solid", "f-on f-h", 20, 22)
    f.box(482, 58, 130, 64, "LLM", None, "f-ddl", "f-h", 32)
    f.line("M146 90 H216", start=True)
    f.line("M408 90 H478", start=True)
    f.line("M290 134 V 214", "pri")
    f.line("M336 218 V 138")
    f.text(280, 180, "基づいて書く", "write from it", "f-pri f-end")
    f.text(348, 172, "見つかった問題を|反映", "problems found|go back", "f-sub")
    f.box(222, 222, 180, 56, "コード", "Code", "f-git", "f-h", 20)
    f.text(312, 306, "最終的に信頼できる情報源はコード", "In the end the code is the source of truth", "f-mid f-sub")
    f.rect(702, 40, 286, 270)
    f.rect(692, 30, 286, 270)
    f.rect(656, 16, 284, 150, "f-solid")
    f.text(676, 46, "design.md", None, "f-on f-h")
    f.text(676, 76, "確定した現在の考えとデザイン|現在形で簡潔に書く|どの会話も開始時に読む",
           "the design that stands now|in the present tense|read at every start", "f-on", 24)
    f.text(712, 204, "design-history.md", None, "f-h")
    f.text(712, 230, "発言の原文、採用しなかった案|段階と結果、測定値|理由や根拠が必要なときに読む",
           "the human’s words, rejected ideas|stages, outcomes, measured values|read when a reason is needed", "f-sub", 24)
    return f


def ways(lang):
    f = Figure("ways", lang, 452,
               "Aria、Sonata、Symphonyの構成を積み上げた図。Ariaはデザインだけ。Sonataは履歴ファイル、Gitとゲート、最後に1回のレビューを加える。"
               "SymphonyはGitHubのCardとPR、複数の会話とワーカー、Turn、Watchを加え、レビューはタスクごとに行う。"
               "作業の流れと、あなたが判断する3回の場面は、どれも同じである。",
               "What Aria, Sonata and Symphony hold, stacked up. Aria is the design doc alone. Sonata adds the history file, "
               "Git and the gate, and a reviewer once at the end. Symphony adds Cards and pull requests on GitHub, "
               "conversations and workers side by side, the Turn and Watch, and its reviewer checks each item. The flow, and "
               "your three turns in it, are the same in all three.")
    aria = (("デザイン", "The design doc"),)
    sonata = (("履歴ファイル", "The history file"), ("Gitとゲート", "Git and the gate"),
              ("最後に1回のレビュー", "A reviewer, once at the end"))
    symphony = (("GitHubのCardとPR", "Cards and PRs on GitHub"),
                ("複数の会話とワーカー", "Conversations and workers side by side"),
                ("Turn: 使いながら修正", "Turn: fix by use"), ("Watch: 利用状況をモニタリング", "Watch: read the field"))
    each = sonata[:-1] + (("タスクごとのレビュー", "A reviewer for each item"),)
    for x, name, ja, en, stack, new in (
            (12, "Aria", "デザインだけで作る", "Just a design doc, and you build", aria, 1),
            (346, "Sonata", "リード1人で、1コミットまで", "One lead, through to one commit", aria + sonata, 1),
            (680, "Symphony", "複数の会話で、毎日改善", "Conversations side by side, every day", aria + each + symphony, 4)):
        top = 350 - len(stack) * 34
        f.text(x + 4, top - 30, name, None, "f-h f-pri")
        f.text(x + 4, top - 10, ja, en, "f-sub")
        for place, step in enumerate(stack):
            kind, words = (("f-solid", "f-on f-b") if not place else ("f-ddl", "f-b") if place >= new else
                           ("f-card", "f-sub"))
            f.box(x, 318 - place * 34, 308, 30, *step, kind, words, 8)
    f.rect(12, 366, 976, 74, corner=20)
    f.text(30, 398, "どれも|同じ流れ", "The same|flow in all", "f-h", 22)
    steps = (("ドラフト", "Draft"), ("①いいね", "1 Looks good"), ("計画", "Plan"), ("②いいね", "2 Looks good"), ("実装", "Build"),
             ("確認", "Show"), ("フィードバック", "Say it, fixed"), ("③OK", "3 OK"))
    widths = (88, 100, 74, 100, 74, 74, 138, 80) if lang == "ja" else (72, 118, 66, 118, 70, 70, 112, 74)
    x = 130
    for place, (step, width) in enumerate(zip(steps, widths)):
        yours = step[1][0].isdigit()
        if place:
            f.line(f"M{x - 15} 404 H{x - 2}")
        f.box(x, 386, width, 36, *step, "f-you" if yours else "f-card", "f-b f-ter" if yours else "", 18)
        x += width + 17
    return f


def loops(lang):
    f = Figure("loops", lang, 334,
               "2つのループがコードでつながる図。左のStageのループはDraftでデザインを書き、Realizeでコードにし、Reflectでデザインに反映する。"
               "右のTurnのループは小さなバージョンを提供し、使って伝えられたことをCardにして修正し、コードに戻る。",
               "Two loops that meet at the code. On the left, the Stage loop: Draft writes the design doc, Realize turns it "
               "into code, and Reflect brings back what was learned. On the right, the Turn loop: a small version is "
               "delivered and used, and what is said becomes a Card, is fixed and returns to the code.")
    f.text(250, 24, "Stageのループ: 作る前に書く", "The Stage loop: write before building", "f-mid f-h f-pri")
    f.text(750, 24, "Turnのループ: 使って学ぶ", "The Turn loop: learn by use", "f-mid f-h f-ter")
    f.box(24, 52, 150, 44, "Draft", None, "f-you", "f-h", 22)
    f.line("M99 98 V 150", "pri")
    f.box(24, 154, 150, 60, "デザイン", "Design doc", "f-solid", "f-on f-h", 20)
    f.box(425, 154, 150, 60, "コード", "Code", "f-git", "f-h", 20)
    f.box(826, 154, 150, 60, "使う", "Use", "f-you", "f-h", 20)
    f.line("M110 216 C130 292 400 292 462 218", "pri")
    f.line("M462 150 C420 84 240 84 160 150", "pri")
    f.line("M538 150 C590 84 820 84 888 150", "ter")
    f.line("M888 218 C830 292 600 292 538 218", "ter")
    for x, y, below, name, under in (
            (224, 252, 314, ("Realize", None), ("計画を承認して実装", "build from an approved plan")),
            (236, 80, 140, ("Reflect", None), ("学びをデザインへ", "bring back what was learned")),
            (638, 80, 140, ("提供", "Deliver"), ("戻せる小さな更新", "in small versions, reversible")),
            (638, 252, 314, ("Cardにして修正", "Card and fix"), ("伝えたことを、数分で", "what you say, in minutes"))):
        f.box(x, y, 150, 40, *name, "f-card", "f-h", 20)
        f.text(x + 75, below, *under, "f-mid f-sub")
    return f


def draft(lang):
    f = Figure("draft", lang, 340,
               "Draftがあなたの言ったことを4つの節に分ける図。体験、Binding Decisions、Direction、Acceptance Gates。",
               "Draft sorts what you say into four sections: Experience, Binding Decisions, Direction and Acceptance Gates.")
    f.rect(12, 74, 300, 190, "f-you", 24)
    f.text(34, 106, "あなたの言葉", "You say", "f-ter f-b")
    f.text(34, 138, "「質問への答えを生成しながら|表示する画面がほしい。|Next.jsで作りたい。|まず画面だけ見せて。|読み込みは1秒以内で」",
           "“I want a screen that shows the|answer as it is being written.|Build it with Next.js.|Show me the screen "
           "first.|Loading within one second.”", "", 25)
    rows = (("体験", "Experience", "使う人に見えること", "what the user sees",
             "答えを生成しながら表示する", "The answer shows as it is written"),
            ("Binding Decisions", None, "体験と切り離せない決定。理由と出典を添える",
             "fixed with the experience, with a reason and a source", "Next.jsで作る", "Next.js"),
            ("Direction", None, "実装までの見通し。約束ではない", "an outlook on the path, not a promise",
             "画面だけを先に見せ、中身はそのあと", "The screen first, then what is behind it"),
            ("Acceptance Gates", None, "完了と判断する条件", "what must hold when it is done",
             "読み込みは1秒以内", "Loads within one second"))
    for place, (name, name_en, under, under_en, said, said_en) in enumerate(rows):
        y, first = 10 + place * 82, not place
        start = 130 + place * 26
        f.line(f"M314 {start} C350 {start} 350 {y + 36} 386 {y + 36}", "pri")
        f.rect(392, y, 596, 72, "f-solid" if first else "f-card")
        f.text(412, y + 30, name, name_en, "f-h f-on" if first else "f-h f-pri")
        f.text(412, y + 54, under, under_en, "f-on" if first else "f-sub")
        f.text(970, y + 30, said, said_en, "f-end f-b f-on" if first else "f-end f-b")
    return f


def turn(lang):
    f = Figure("turn", lang, 300,
               "気づいた問題が修正されるまでの図。使っていて気づいたことを伝えると、Cardになり、使用時の記録をもとに修正され、数分のチェックと"
               "別のモデルのレビューを通り、小さなバージョンとして反映される。何も言わなければ解決済みとなり、もう一度言えば同じCardが再び開く。"
               "修正した問題はSentinelになり、以降のチェックに毎回加わる。",
               "The path of one finding. What you find in use becomes a Card, is fixed from the record of use, passes checks "
               "of a few minutes and a review by another model, and arrives as a small version. Silence means solved. Said "
               "again, the same Card reopens. A fixed finding becomes a Sentinel and joins every later check.")
    f.text(12, 24, "伝えてから、数分", "Minutes after you say it", "f-sub")
    steps = (("気づいたことを|伝える", "Say what|you found", "f-you", "f-b"),
             ("Cardになる", "It becomes|a Card", "f-git", ""),
             ("使用時の記録を|もとに修正", "Fixed from the|record of use", "f-ddl", ""),
             ("数分の|チェック", "Checks of a|few minutes", "f-ddl", ""),
             ("別のモデルが|レビュー", "Another model|reads it", "f-ddl", ""),
             ("小さな|バージョン", "A small version|arrives", "f-solid", "f-on f-b"))
    for place, (ja, en, kind, words) in enumerate(steps):
        x = 12 + place * 164
        f.box(x, 40, 146, 72, ja, en, kind, words, 18, 22)
        if place:
            f.line(f"M{x - 16} 76 H{x - 3}")
    f.line("M866 114 V 140 H249 V 116", "dash")
    f.text(400, 134, "もう一度言えば、同じCardが再び開く", "Said again, the same Card reopens", "f-mid f-sub")
    f.line("M905 114 V 166", "ter")
    f.box(700, 170, 278, 48, "何も言わなければ解決", "Silence means solved", "f-you", "f-b", 24)
    f.line("M839 220 V 260 H654", "pri")
    f.box(340, 236, 310, 48, "Sentinel: 再発を防ぐためのチェック", "Sentinel: a check so it stays fixed", "f-card", "f-b", 24)
    f.line("M577 234 V 116", "pri")
    f.text(664, 284, "修正した問題を毎回チェックする", "a fixed finding joins every later check", "f-pri")
    return f


def shape(lang):
    f = Figure("shape", lang, 356,
               "同じ構成が2階層で入れ子になる図。上はプロジェクト、下はDDL。どちらもPrincipal、会話、非公開のソースリポジトリ、公開、フィールドの"
               "順につながり、Watchがフィールドを読んでCardを作成する。プロジェクトの会話の記録とField noteがDDLのフィールドになり、"
               "DDLがリリースしたバージョンがプロジェクトの会話に反映される。",
               "The same shape, nested in two levels: a project above, DDL below. Both run from the principal to the "
               "conversations, the private source, the public release and the field, where Watch reads and raises Cards. "
               "The project’s conversation records and Field notes are DDL’s field, and the versions DDL releases reach the "
               "project’s conversations.")
    parts = ((118, 110, "Principal", None, "f-you"), (246, 200, "会話", "Conversations", "f-ddl"),
             (472, 180, "非公開ソース", "Private source", "f-git"), (678, 130, "公開", "Public", "f-git"),
             (830, 158, "フィールド", "Field", "f-field"))
    project = (("あなた", "you"), ("Turn、Draft、Stage、Watch", "Turn, Draft, Stage, Watch"),
               ("コード、デザイン、Card", "code, design doc, Cards"), ("製品のリリース", "its releases"),
               ("製品を使う場所", "where it is used"))
    ddl = (("あなた", "you"), ("DDLの会話", "DDL’s conversations"), ("DDL本体", "DDL’s own source"),
           ("DDLのリリース", "DDL’s releases"), ("プロジェクトの会話", "projects at work"))
    for y, name, kind, under in ((48, ("プロジェクト", "A project"), "f-h", project), (234, ("DDL", None), "f-h f-pri", ddl)):
        f.text(12, y + 34, *name, kind, 22)
        before = None
        for (x, width, ja, en, fill), words in zip(parts, under):
            f.rect(x, y, width, 72, fill)
            f.text(x + width / 2, y + 32, ja, en, "f-mid f-h")
            f.text(x + width / 2, y + 54, *words, "f-mid f-sub")
            if before:
                f.line(f"M{before + 3} {y + 36} H{x - 3}")
            before = x + width
    f.line("M909 46 V 22 H346 V 44", "dash")
    f.text(620, 16, "Watchが読み、Cardを作成", "Watch reads it and raises Cards", "f-mid f-sub")
    f.line("M909 308 V 334 H346 V 310", "dash")
    f.text(620, 352, "DDLのWatchが読み、Cardを作成", "DDL’s Watch reads it and raises Cards", "f-mid f-sub")
    f.line("M380 124 V 158 H909 V 230", "ter")
    f.text(640, 150, "会話の記録、Field note", "conversation records, Field notes", "f-mid f-ter")
    f.line("M743 232 V 196 H310 V 124", "pri")
    f.text(530, 188, "リリース版を反映", "the released version arrives", "f-mid f-pri")
    return f


def day(lang):
    f = Figure("day", lang, 304,
               "Principalの1日。朝は1つのブリーフでピッチを判断し、昼は使いながら気づいたことを伝え、リリースは1回の確認に答え、"
               "夜は休む。その間に会話は判断を実行し、数分で修正し、リリースを公開し、朝のピッチを用意する。",
               "The principal’s day. In the morning, decide the pitches in one brief; in the daytime, use it and say what "
               "you find; answer a release with one check; at night, rest. Meanwhile the conversations carry out the "
               "answers, fix in minutes, send the release out and prepare the morning’s pitches.")
    f.text(12, 92, "あなた", "You", "f-h f-ter")
    f.text(12, 184, "会話", "Conver-|sations", "f-h f-pri")
    f.text(12, 272, "残るもの", "What stays", "f-h")
    columns = (("朝", "Morning", "1つのブリーフで|ピッチを判断する", "Decide the pitches|in one brief",
                "判断を実行する|マージ、実装の開始", "Carry out the answers:|merge, start building", "mainに反映", "reaches main"),
               ("昼", "Daytime", "使いながら、|気づきを伝える", "Use it, and say|what you find",
                "Turnが数分で修正し|1行で通知する", "Turn fixes it in minutes|and says so in a line", "小さな|バージョン", "a small version"),
               ("リリース", "Release", "「リリースして」|1回の確認に答える", "“Release it”:|one check",
                "チェック後、タグを付け|公開する", "Run the checks, tag it|and send it out", "公開される", "reaches the public"),
               ("夜", "Night", "休む", "Rest", "Watchが見つけ、|TurnがPRまで作成", "Watch finds, Turn|builds up to a PR",
                "翌朝のピッチ", "pitches for the morning"))
    for place, (name, name_en, you, you_en, lead, lead_en, kept, kept_en) in enumerate(columns):
        x, night = 120 + place * 220, place == 3
        f.text(x + 100, 26, name, name_en, "f-mid f-h")
        f.box(x, 46, 200, 70, you, you_en, "f-card f-dash" if night else "f-you", "f-sub" if night else "f-b", 16, 22)
        f.box(x, 138, 200, 70, lead, lead_en, "f-ddl", "", 16, 22)
        f.box(x, 236, 200, 48, kept, kept_en, "f-git", "", 24)
        f.line(f"M{x + 100} 118 V 135")
        f.line(f"M{x + 100} 210 V 233")
        if not night:
            f.line(f"M{x + 202} 81 H{x + 217}")
    return f


def card(lang):
    f = Figure("card", lang, 304,
               "Card 1枚をブランチ1本、PR 1本で進める図。体験を書いたドラフトPRで構想をピッチし、「進める」で同じブランチに実装し、"
               "レビュー可能にした同じPRで実装をピッチし、「マージ」でmainに入り、Cardがクローズされる。",
               "One Card goes through one branch and one pull request. The draft PR holding the experience is the proposal "
               "pitch; on Go, the work is built on the same branch; the same PR, ready for review, is the build pitch; "
               "Merge takes it into main, and the Card closes.")
    f.text(12, 48, "PR", None, "f-h")
    f.text(12, 158, "ブランチ", "Branch", "f-h")
    f.text(12, 268, "main", None, "f-h")
    f.box(214, 22, 420, 42, "ドラフトPR", "Draft PR", "f-card f-dash", "f-sub", 21)
    f.box(644, 22, 236, 42, "レビュー可", "Ready for review", "f-git", "f-b", 21)
    f.line("M110 262 H984", end=False)
    f.line("M140 262 C180 262 170 152 214 152 H312", "pri", end=False)
    f.line("M442 152 H704", "pri", end=False)
    f.line("M834 152 H884 C930 152 902 262 942 262", "pri", end=False)
    for x in (228, 490, 545, 600):
        f.dot(x, 152)
    for x, ja, en in ((140, "Cardに着手", "take a Card"), (942, "Cardクローズ", "the Card closes")):
        f.dot(x, 262)
        f.text(x, 292, ja, en, "f-mid f-sub")
    f.text(222, 186, "デザイン|だけを書く", "write the|experience", "f-sub")
    f.text(545, 186, "タスクごとに実装、|別のモデルがレビュー", "build item by item,|checked by another model", "f-mid f-sub")
    for x, answer, pitch in ((312, ("①進める", "1 Go"), ("構想のピッチ", "proposal pitch")),
                             (704, ("②マージ", "2 Merge"), ("実装のピッチ", "build pitch"))):
        f.box(x, 130, 130, 44, *answer, "f-you", "f-h f-ter", 22)
        f.text(x + 65, 118, *pitch, "f-mid f-b")
        f.text(x + 65, 196, "あなたが判断", "you decide", "f-mid f-ter")
        f.line(f"M{x + 65} 100 V 68", "dash")
    return f


def mandate(lang):
    f = Figure("mandate", lang, 300,
               "委任の範囲内の作業は確認なしで進み、記録に残る。あなたに確認するのは構想のピッチ、実装のピッチ、確定事項の変更、"
               "リリースである。範囲外の編集や指定していないマシンの使用は、ゲートが拒否する。",
               "Work inside the mandate goes on without asking and is recorded. You are asked about proposal pitches, build "
               "pitches, changes to a rule and releases. The gate refuses edits outside the scope and machines not named.")
    f.rect(12, 14, 480, 272, "f-ddl", 28)
    f.text(36, 48, "委任内: 確認なしで進む", "Inside the mandate: goes on without asking", "f-h f-pri")
    f.text(36, 74, "範囲、予算、期限を1回の承認で決める", "Scope, budget and expiry, set by one approval", "f-sub")
    inside = (("ファイルの編集", "Editing files"), ("テストとチェック", "Tests and checks"), ("手元のコミット", "Local commits"),
              ("Cardブランチのプッシュ", "Pushing the Card’s branch"), ("PRの作成と更新", "Opening and updating PRs"),
              ("実装の細かい判断", "Small choices in building"))
    for place, words in enumerate(inside):
        f.box(36 + place % 2 * 220, 94 + place // 2 * 54, 210, 44, *words, corner=22)
    f.text(36, 270, "すべて記録し、件数を数える", "All of it is recorded and counted", "f-sub")
    f.rect(516, 14, 472, 162, "f-you", 28)
    f.text(540, 48, "あなたに確認", "You are asked", "f-h f-ter")
    asked = (("構想のピッチ", "Proposal pitch"), ("実装のピッチ", "Build pitch"), ("確定事項の変更", "Changing a rule"),
             ("リリース", "Release"))
    for place, words in enumerate(asked):
        f.box(540 + place % 2 * 216, 64 + place // 2 * 52, 206, 40, *words, "f-card", "f-b", 20)
    f.rect(516, 190, 472, 96, "f-card f-dash", 28)
    f.text(540, 222, "ゲートが拒否", "The gate refuses", "f-h f-sub")
    f.text(540, 248, "範囲外の編集、指定外のマシンとコマンドの種類、|確認していない内容の公開",
           "Edits outside the scope, machines and commands not|named, publishing anything you have not seen", "f-sub", 22)
    return f


def always(lang):
    f = Figure("always", lang, 232,
               "3つの場所と、その間でやり取りするもの。会話と承認はこのマシンの外に出ない。コードとデザインは非公開のソースリポジトリとこのマシンに置く。"
               "公開されるのはPrincipalのリリースと、本人が全文を読んで送るField noteだけである。",
               "Three places, and what passes between them. Conversations and approvals never leave this machine. Code and "
               "the design doc stay in the private source and on this machine. Only the principal’s release, and a Field "
               "note its author has read in full, reach the public.")
    for x, width, name, under, kind in (
            (12, 280, ("このマシン", "This machine"), ("会話と承認は|外に出ない", "Conversations and|approvals never leave"),
             "f-ddl"),
            (400, 240, ("非公開ソース", "The private source"), ("コード、デザイン|Card、PR", "Code, design doc,|Cards, PRs"), "f-git"),
            (780, 208, ("公開", "Public"), ("リリースした|ものだけ", "Only what was|released"), "f-field")):
        f.rect(x, 20, width, 130, kind, 24)
        f.text(x + width / 2, 56, *name, "f-mid f-h")
        f.text(x + width / 2, 88, *under, "f-mid", 24)
    f.line("M296 85 H394", start=True)
    f.text(346, 50, "ブランチと|PR", "branches|and PRs", "f-mid f-sub")
    f.line("M644 85 H774", "pri")
    f.text(709, 50, "リリース|1回の確認", "release,|one check", "f-mid f-pri f-b")
    f.line("M152 154 V 202 H884 V 156", "ter")
    f.text(518, 194, "Field note: 本人が全文を読み、自分の名前で送る",
           "Field note: its author reads it all and sends it under their own name", "f-mid f-ter")
    return f


# The benchmark

STEPS = (("体験をデザイン", "Write the experience"), ("実装", "Build it"), ("1つ目の修正", "First correction"),
         ("2つ目の修正", "Second correction"))


def walk(lang):
    f = Figure("walk", lang, 320,
               "どのモデルにも同じ課題と同じ言葉を渡し、体験を書き、実装し、修正の依頼に2回対応する、という1日を実行させる。終わると、Claudeと"
               "OpenAIのモデルが1つずつ、5つの観点で評価し、別のモデルが品質を採点する。途中で止まると、別のモデルが記録を読み、"
               "続けるか終えるかを決める。",
               "Every model gets the same task and the same words for a day: write the experience, build it, take two "
               "corrections. Then a Claude and an OpenAI model each read five points, and another model scores the quality. "
               "When the day stalls, another model reads the record and decides whether to go on or stop.")
    f.text(12, 54, "人の発言|（どのモデルにも同じ）", "The person says|(the same to all)", "f-ter f-b", 22)
    f.text(12, 158, "モデルが実行", "The model walks", "f-pri f-b")
    f.text(12, 262, "別のモデルが|レビュー", "Other models read", "f-b")
    says = (("「こんなページがほしい」", "“I want a page like this”"), ("「いいね」", "“Looks good”"), ("「ここを直して」", "“Fix this”"),
            ("「ここも直して」", "“Fix this too”"))
    for place, (said, step) in enumerate(zip(says, STEPS)):
        x = 200 + place * 200
        f.box(x, 28, 176, 48, *said, "f-you", "", 24)
        f.line(f"M{x + 88} 78 V 122")
        f.box(x, 126, 176, 56, *step, "f-solid", "f-on f-h", 18)
        if place:
            f.line(f"M{x - 22} 154 H{x - 3}", "pri")
    f.line("M212 192 V 204 H964 V 192", end=False)
    f.line("M388 206 V 228")
    f.box(200, 232, 376, 74, "評価者2人（ClaudeとOpenAI）が|意図どおりかを5つの観点で評価",
          "Two readers, a Claude and an OpenAI model,|read five points: did it go as intended", "f-git", "", 18, 22)
    f.line("M688 206 V 228")
    f.box(600, 232, 176, 74, "採点者1人が|品質を採点する", "One grader scores|the quality", "f-git", "", 18, 22)
    f.line("M888 206 V 228", "dash")
    f.box(800, 232, 176, 74, "止まったら、続行か|終了かを決める", "If it stalls, one decides|to go on or stop",
          "f-card f-dash", "f-sub", 18, 22)
    return f


# The README

def loop(lang):
    f = Figure("loop", lang, 420,
               "Design-Doc Loopの流れ。あなたがほしいものを伝え、エージェントが体験を書き、「いいね」でdesign.mdに保存する。計画に「いいね」と"
               "答えると実装し、使って気になったことを伝えると反映し、「OK」で完了する。どの会話もdesign.mdから始まる。進め方はAria、Sonata、"
               "Symphonyの3つである。",
               "The flow of Design-Doc Loop. You say what you want, the agent writes the experience, and your “Looks good” "
               "puts it in design.md. At your “Looks good” to the plan it builds; you use it and say what bothers you, it "
               "fixes that, and your OK closes the work. Every conversation starts from design.md. A project runs as "
               "Aria, Sonata or Symphony.")
    f.text(12, 60, "あなた", "You", "f-h f-ter")
    f.text(12, 156, "エージェント", "The agent", "f-h f-pri")
    f.text(12, 246, "共有の|デザイン", "The shared|design doc", "f-h", 22)
    yours = ((130, 150, ("ほしいものを言う", "Say what|you want"), ""), (298, 116, ("①いいね", "1 Looks good"), "f-ter"),
             (548, 116, ("②いいね", "2 Looks good"), "f-ter"), (700, 168, ("使って気になった|ことを伝える", "Use it, and say|what bothers you"), ""),
             (886, 102, ("③OK", "3 OK"), "f-ter"))
    for x, width, words, kind in yours:
        f.box(x, 28, width, 54, *words, "f-you", f"f-b {kind}".strip(), 27)
    for x, width, words in ((130, 150, ("体験を書く", "Writes the|experience")), (432, 98, ("計画を示す", "Shows|the plan")),
                            (548, 134, ("作って見せる", "Builds it,|shows it")), (700, 168, ("修正", "Fixes it"))):
        f.box(x, 124, width, 54, *words, "f-ddl", "f-b", 18)
    for path in ("M205 84 V 120", "M356 122 V 86", "M606 84 V 120", "M784 84 V 120"):
        f.line(path)
    f.line("M282 151 H356 V 122", end=False)
    f.line("M414 55 H481 V 120")
    f.line("M532 151 H540 V 55 H545")
    f.line("M684 151 H691 V 55 H697")
    f.line("M870 151 H937 V 86")
    f.box(130, 216, 858, 52, "design.md: 合意した体験、確定事項、完了の条件。どの会話もここから始まる",
          "design.md: the experience, the decisions that bind it, what must hold. Every conversation starts from it",
          "f-solid", "f-on f-b", 26)
    f.line("M356 178 V 212", "pri")
    f.line("M937 178 V 212", "pri")
    for x, name, words in ((130, "Aria", ("デザインだけで作る", "a folder and its design doc")),
                           (420, "Sonata", ("Git。リード1人で、1コミットまで", "Git: one lead, one commit")),
                           (710, "Symphony", ("GitHub。複数の会話で、毎日", "GitHub: side by side, every day"))):
        f.rect(x, 306, 278, 86, corner=20)
        f.text(x + 22, 340, name, None, "f-h f-pri")
        f.text(x + 22, 366, *words, "f-sub")
    f.text(12, 344, "3つの|進め方", "Three ways|to run it", "f-h", 22)
    return f


GUIDE = {f.__name__: f for f in (gap, doc, ways, loops, draft, turn, shape, day, card, mandate, always)}
BENCHMARK = {"walk": walk}
README = {"loop": loop}
