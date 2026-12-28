"""The drawn figures of the guide, the benchmark and the README: one function a figure, both languages from one geometry.

A figure is 1000 units wide and uses only the classes of the ideas page's figure rules (`dd-figures`), so a page draws it
in its own colors, light and dark, and tools/pages/build.py writes the same drawing as a file that stands alone. Blue
(`you`) is what the principal does, violet (`ddl`, `solid`) what DDL does, pale blue (`git`) what is kept.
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
               "Without a shared design, every new conversation starts over. With a shared design, the next conversation, "
               "another harness and a worker all start from what was agreed.")
    heads = (("会話1", "Conversation 1", "Claude Code", "Claude Code"),
             ("会話2", "Conversation 2", "翌日のCodex", "Codex, the next day"),
             ("会話3", "Conversation 3", "並列で動くワーカー", "a worker beside it"))
    for x, (ja, en, under, below) in zip((200, 470, 740), heads):
        f.text(x + 115, 24, ja, en, "f-mid f-h")
        f.text(x + 115, 46, under, below, "f-mid f-sub")
    for x in (450, 720):
        f.line(f"M{x} 12 V 306", "dash", end=False)
    f.text(12, 103, "デザインが|ないとき", "Without a|shared design", "f-h", 22)
    f.box(200, 74, 230, 60, "合意する", "Agree on the design")
    for x in (470, 740):
        f.box(x, 74, 230, 60, "最初から説明し直す", "Start over", "f-card f-dash", "f-sub")
    f.text(12, 197, "デザインが|あるとき", "With a|shared design", "f-h f-pri", 22)
    f.box(200, 168, 230, 60, "合意する", "Agree on the design", "f-you", "f-b")
    for x in (470, 740):
        f.box(x, 168, 230, 60, "合意した内容から始める", "Start from the agreement", "f-ddl", "f-b")
    f.line("M315 230 V 260", "pri")
    f.text(325, 250, "書く", "write", "f-pri")
    for x in (585, 855):
        f.line(f"M{x} 262 V 232", "pri")
        f.text(x + 10, 250, "読む", "read", "f-pri")
    f.box(200, 264, 770, 42, "共有のデザイン: 人間が合意した内容", "The shared design: what the principal agreed to", "f-solid",
          "f-on f-h", 21)
    return f


def doc(lang):
    f = Figure("doc", lang, 330,
               "左は共有のデザインが人間とAIをつなぐ図。コードはデザインに基づいて書かれ、使って分かったことと形が語ることがデザインに戻る。"
               "右は現在のデザインを書くdesign.mdと、経緯を残すdesign-history.md。",
               "On the left, the shared design joins people and AI; the code is written from it, and what use teaches and "
               "what the form tells go back into it. On the right, design.md, the design that stands now, and "
               "design-history.md, how it came about.")
    f.box(12, 58, 130, 64, "人間", "People", "f-you", "f-h", 32)
    f.box(222, 50, 180, 80, "共有のデザイン", "The shared|design", "f-solid", "f-on f-h", 20, 22)
    f.box(482, 58, 130, 64, "AI", None, "f-ddl", "f-h", 32)
    f.line("M146 90 H216", start=True)
    f.line("M408 90 H478", start=True)
    f.line("M290 134 V 214", "pri")
    f.line("M336 218 V 138")
    f.text(280, 180, "基づいて書く", "write from it", "f-pri f-end")
    f.text(348, 172, "使って分かったことと|形が語ること", "what use teaches and|what the form tells", "f-sub")
    f.box(222, 222, 180, 56, "コード", "Code", "f-git", "f-h", 20)
    f.text(312, 306, "コードは体験のいまの形", "The code is the present form of the experience", "f-mid f-sub")
    f.rect(702, 40, 286, 270)
    f.rect(692, 30, 286, 270)
    f.rect(656, 16, 284, 150, "f-solid")
    f.text(676, 46, "design.md", None, "f-on f-h")
    f.text(676, 76, "使う人の体験と、|体験と切り離せない決定|現在形で簡潔に書く|どの会話も開始時に読む",
           "the experience of the person who|uses the thing, and the decisions|bound to it, in the present tense|"
           "read at every start", "f-on", 24)
    f.text(712, 204, "design-history.md", None, "f-h")
    f.text(712, 230, "発言の原文、採用しなかった案|段階と結果、測定値|理由や根拠が必要なときに読む",
           "the principal’s words, rejected ideas|stages, outcomes, measured values|read when a reason is needed", "f-sub", 24)
    return f


def ways(lang):
    f = Figure("ways", lang, 452,
               "Aria、Sonata、Symphonyの構成を積み上げた図。Ariaはデザインだけ。Sonataは履歴ファイル、Gitとゲート、最後に1回のレビューを加える。"
               "SymphonyはGitHubのCardとPR、複数の会話とワーカー、Turn、Watchを加え、レビューはタスクごとに行う。"
               "作業の流れと、あなたが判断する3回の場面は、どれも同じである。",
               "What Aria, Sonata and Symphony hold, stacked up. Aria is the design alone. Sonata adds the history file, "
               "Git and the gate, and a reviewer once at the end. Symphony adds Cards and pull requests on GitHub, "
               "conversations and workers side by side, the Turn and Watch, and its reviewer checks each item. The flow, and "
               "the three times you decide, are the same in all three.")
    aria = (("デザイン", "The design"),)
    sonata = (("履歴ファイル", "The history file"), ("Gitとゲート", "Git and the gate"),
              ("最後に1回のレビュー", "A reviewer, once at the end"))
    symphony = (("GitHubのCardとPR", "Cards and PRs on GitHub"),
                ("複数の会話とワーカー", "Conversations and workers side by side"),
                ("Turn: 使いながら修正", "Turn: fix by use"), ("Watch: 利用状況をモニタリング", "Watch: read the field"))
    each = sonata[:-1] + (("タスクごとのレビュー", "A reviewer for each item"),)
    for x, name, ja, en, stack, new in (
            (12, "Aria", "デザインだけで作る", "Built from the design alone", aria, 1),
            (346, "Sonata", "リード1人で、1コミットまで", "One lead, through to one commit", aria + sonata, 1),
            (680, "Symphony", "複数の会話で、毎日改善", "Conversations side by side, better every day", aria + each + symphony, 4)):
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
               "1つのループが2つの大きさで進み、コードでつながる図。左のStageではDraftで体験を言葉にして先に書き、Realizeで言葉から形にし、"
               "Reflectで形が語ることを言葉に戻す。右のTurnでは小さなバージョンを届け、使って気づいたことをCardにして修正し、"
               "使って分かったことをループに戻す。",
               "One loop at two sizes, joined at the code. On the left, a Stage: Draft puts the experience into words first, "
               "Realize gives the words a form, and Reflect brings what the form tells back into the words. On the right, a "
               "Turn: a small version is delivered, what is noticed in use becomes a Card and is fixed, and what use teaches "
               "goes back into the loop.")
    f.text(250, 24, "Stage: 体験を先に書いてから作る", "Stage: write the experience, then build it", "f-mid f-h f-pri")
    f.text(750, 24, "Turn: 使って分かったことを戻す", "Turn: bring back what use teaches", "f-mid f-h f-ter")
    f.box(24, 52, 150, 44, "Draft", None, "f-you", "f-h", 22)
    f.line("M99 98 V 150", "pri")
    f.box(24, 154, 150, 60, "デザイン", "Design", "f-solid", "f-on f-h", 20)
    f.box(425, 154, 150, 60, "コード", "Code", "f-git", "f-h", 20)
    f.box(826, 154, 150, 60, "使う", "Use", "f-you", "f-h", 20)
    f.line("M110 216 C130 292 400 292 462 218", "pri")
    f.line("M462 150 C420 84 240 84 160 150", "pri")
    f.line("M538 150 C590 84 820 84 888 150", "ter")
    f.line("M888 218 C830 292 600 292 538 218", "ter")
    for x, y, below, name, under in (
            (224, 252, 314, ("Realize", None), ("体験を動くコードにする", "turn it into working code")),
            (236, 80, 140, ("Reflect", None), ("形が語ることを言葉に戻す", "bring back into words|what the form tells")),
            (638, 80, 140, ("提供", "Deliver"), ("戻せる小さな更新", "in small versions, reversible")),
            (638, 252, 314, ("Cardにして修正", "Card and fix"), ("気づいたことを、数分で", "what you notice, in minutes"))):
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
    rows = (("体験", "Experience", "使う人が見るもの、すること、起きること",
             "what the person who uses the thing sees, does and gets",
             "答えを生成しながら表示する", "The answer shows as it is written"),
            ("Binding Decisions", None, "体験と切り離せない決定。理由と出典を添える",
             "bound to the experience, with a reason and a source", "Next.jsで作る", "Next.js"),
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
    f.box(340, 236, 310, 48, "Sentinel: 再発を見つけるチェック", "Sentinel: a check that|catches it if it returns", "f-card", "f-b", 24)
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
               ("コード、デザイン、Card", "code, design, Cards"), ("製品のリリース", "its releases"),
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
    f = Figure("card", lang, 378,
               "Card 1枚をブランチ1本、PR 1本で進める図。提案はCardで聞き、変わる体験の文が前と後で並ぶ。「進める」で同じブランチに実装し、"
               "実装しているあいだはPRが無い。できあがるとPRを立てて実装をピッチし、「承認する」でmainに入り、Cardがクローズされる。"
               "「承認しない」ならPRを閉じる。直すときは、直してから同じPRを開き直す。やめるときは、理由を残してCardをクローズし、仕事はそこで終わる。",
               "One Card goes through one branch and one pull request. The proposal is asked on the Card, with the "
               "experience sentences that change, before and after. On Go, the work is built on the same branch, with no pull "
               "request meanwhile. Once it is finished, a pull request goes up as the build pitch: Approve takes it into "
               "main, and the Card closes. On Don’t approve the pull request closes: to fix it, the work is fixed and the same "
               "one is opened again; to stop, the Card closes with the reason, and the work ends there.")
    f.text(12, 48, "見せる場所", "Where you|see it", "f-h")
    f.text(12, 158, "ブランチ", "Branch", "f-h")
    f.text(12, 342, "main", None, "f-h")
    f.box(214, 22, 300, 42, "Card: 変わる体験の文が、前と後で", "Card: the sentences, before and after", "f-git", "f-b", 21)
    f.box(524, 22, 170, 42, "PRはまだ無い", "no pull request yet", "f-card f-dash", "f-sub", 21)
    f.box(704, 22, 236, 42, "PR: できあがったもの", "Pull request: finished work", "f-git", "f-b", 21)
    f.line("M110 336 H984", end=False)
    f.line("M140 336 C180 336 170 152 214 152 H312", "pri", end=False)
    f.line("M442 152 H704", "pri", end=False)
    f.line("M834 152 H884 C930 152 902 336 942 336", "pri", end=False)
    for x in (228, 490, 545, 600):
        f.dot(x, 152)
    for x, ja, en in ((140, "Cardに着手", "take a Card"), (942, "Cardクローズ", "the Card closes")):
        f.dot(x, 336)
        f.text(x, 366, ja, en, "f-mid f-sub")
    f.text(222, 186, "デザイン|だけを書く", "write the|experience", "f-sub")
    f.text(545, 186, "タスクごとに実装、|別のモデルがレビュー", "build item by item,|checked by another model", "f-mid f-sub")
    for x, answer, pitch in ((312, ("①進める", "1 Go"), ("提案", "proposal")),
                             (704, ("②承認する", "2 Approve"), ("実装のピッチ", "build pitch"))):
        f.box(x, 130, 130, 44, *answer, "f-you", "f-h f-ter", 22)
        f.text(x + 65, 118, *pitch, "f-mid f-b")
        f.text(x + 65, 196, "あなたが判断", "you decide", "f-mid f-ter")
        f.line(f"M{x + 65} 100 V 68", "dash")
    f.text(781, 224, "承認しない", "Don’t approve", "f-ter")
    f.line("M769 206 V 240 H545 V 216", "ter")
    f.text(650, 262, "直す: 同じPRを開き直す", "To fix: the same one reopened", "f-mid f-ter")
    f.line("M769 240 V 270", "ter")
    f.box(606, 274, 290, 36, "やめる: 理由を残してCardをクローズ", "To stop: the Card closes with the reason",
          "f-card f-dash", "f-sub", 18)
    return f


def mandate(lang):
    f = Figure("mandate", lang, 300,
               "委任の範囲内の作業は確認なしで進み、記録に残る。あなたに確認するのは提案、実装のピッチ、確定事項の変更、"
               "リリースである。範囲外の編集や指定していないマシンの使用は、ゲートが拒否する。",
               "Work inside the mandate goes on without asking and is recorded. You are asked about proposals, build pitches, "
               "changes to a Binding Decision and releases. The gate refuses edits outside the scope and machines not named.")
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
    asked = (("提案", "Proposal"), ("実装のピッチ", "Build pitch"), ("確定事項の変更", "Binding Decision change"),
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
               "公開されるのはPrincipalのリリースと、送る人が全文を読んで送るField noteだけである。",
               "Three places, and what passes between them. Conversations and approvals never leave this machine. Code and "
               "the design stay in the private source and on this machine. Only the principal’s release, and a Field "
               "note its sender has read in full and sent, reach the public.")
    for x, width, name, under, kind in (
            (12, 280, ("このマシン", "This machine"), ("会話と承認は|外に出ない", "Conversations and|approvals never leave"),
             "f-ddl"),
            (400, 240, ("非公開ソース", "The private source"), ("コード、デザイン|Card、PR", "Code, design,|Cards, PRs"), "f-git"),
            (780, 208, ("公開", "Public"), ("リリースした|ものだけ", "Only what was|released"), "f-field")):
        f.rect(x, 20, width, 130, kind, 24)
        f.text(x + width / 2, 56, *name, "f-mid f-h")
        f.text(x + width / 2, 88, *under, "f-mid", 24)
    f.line("M296 85 H394", start=True)
    f.text(346, 50, "ブランチと|PR", "branches|and PRs", "f-mid f-sub")
    f.line("M644 85 H774", "pri")
    f.text(709, 50, "リリース|1回の確認", "release,|one check", "f-mid f-pri f-b")
    f.line("M152 154 V 202 H884 V 156", "ter")
    f.text(518, 194, "Field note: 送る人が全文を読み、自分の名前で送る",
           "Field note: its sender reads it all and sends it under their own name", "f-mid f-ter")
    return f


def ice(lang):
    f = Figure("ice", lang, 330,
               "いつものループの5つの段で、ICEがすることを並べた図。Draftでは、だれが入れて、だれの何が見え、どこへ送ってよいかを人が決める。"
               "Realizeでは、開発のために入れた設定が残っていれば、本番に出す前に止める。使うときは、入り込んだ相手をBlack ICEが締め出す。"
               "Turnでは、使っているライブラリの修正案が届く。DDLを更新するときは、署名を検証してから入れる。これは、このバージョンを入れたあとの更新から働く。",
               "What ICE does at the five steps of the usual loop. At Draft, people decide who gets in, whose data each sees and "
               "where it may go. At Realize, the work stops before production if any setting put in for development is left. In "
               "use, Black ICE throws out whoever broke in. In a Turn, the fix of a library in use arrives as a proposal. An "
               "update of DDL goes in only after its signature is checked, from the first update after this version is installed.")
    f.text(12, 44, "いつもの|ループ", "The usual|loop", "f-h", 22)
    f.text(12, 158, "ICEが|すること", "What ICE|does", "f-h f-pri", 22)
    f.text(12, 284, "取れない|もの", "What stays|out of reach", "f-h", 22)
    columns = (
        (("Draft", None), ("だれが入れて、|だれの何が見え、|どこへ送るかを|あなたが決める", "You decide who|gets in, whose data|each sees, where|it may go"),
         ("ほかの人の|データ", "Other people’s|data"), True),
        (("Realize", None), ("開発用の設定が|残っていれば|出す前に止める", "Stops before|production if any|development|setting is left"),
         ("開発の認証情報、|デバッグページ", "Dev credentials,|debug pages"), False),
        (("使う", "Use"), ("Black ICEが|入り込んだ相手を|締め出す", "Black ICE|throws out|who broke in"),
         ("盗んだ|サインイン", "A stolen|sign-in"), False),
        (("Turn", None), ("ライブラリの|修正案が|届く", "The fix of|a library|arrives"),
         ("公表済みの|弱点", "A weakness|made public"), False),
        (("DDLの更新", "DDL’s update"), ("署名を|検証してから|入れる", "Goes in only|after its signature|is checked"),
         ("偽の更新", "A false update"), None))
    for place, (step, does, kept, yours) in enumerate(columns):
        x = 132 + place * 174
        f.box(x, 22, 158, 48, *step, "f-solid", "f-on f-h", 24)
        if place:
            f.line(f"M{x - 14} 46 H{x - 3}", "pri")
        f.line(f"M{x + 79} 72 V 100")
        f.box(x, 104, 158, 112, *does, "f-you" if yours else "f-ddl" if yours is False else "f-card f-dash", "f-b" if yours else "", 16, 22)
        f.line(f"M{x + 79} 218 V 244")
        f.box(x, 248, 158, 66, *kept, "f-card", "", 16, 22)
    return f


def black(lang):
    f = Figure("black", lang, 306,
               "作ったアプリに入り込んだ相手に、Black ICEが順にすることの図。いつもの量を超えると、次の答えを遅らせる。本物の設定の隣に置いた偽の鍵を"
               "使うと、その場所から使われたセッションと鍵を全部無効にする。続けて、管理者に起きたことと次にすることを知らせる。その間も、別の場所から"
               "使う人は自分の予約を変えられる。",
               "What Black ICE does, in order, to someone who broke into an app you made. Past the usual amount, the next answer "
               "comes later. Whoever uses the false key that lies beside the real settings loses every session and key used from "
               "that place. Then the administrator is told what happened and what to do next. Meanwhile, the people who use it "
               "from elsewhere can still change their bookings.")
    f.text(12, 66, "入り込んだ|相手", "Who broke|in", "f-h", 22)
    f.text(12, 166, "Black ICE", None, "f-h f-pri")
    f.text(12, 268, "正しく|使う人", "The rightful|person", "f-h f-ter", 22)
    steps = ((("大量に読み出す", "Reads a great deal"), ("1 遅らせる|次の答えが遠のく", "1 Slows down|the next answer waits")),
             (("偽の鍵を使う", "Uses the false key"), ("2 無効にして締め出す|そこから使われた|セッションと鍵の全部", "2 Revokes, throws out|every session and key|used from there")),
             (("何もできない", "Can do nothing"), ("3 管理者に知らせる|何が起き、|次に何をするか", "3 Tells the administrator|what happened,|what to do next")))
    for place, (theirs, ours) in enumerate(steps):
        x = 140 + place * 290
        f.box(x, 32, 268, 48, *theirs, "f-card f-dash", "f-sub" if place == 2 else "", 24)
        f.box(x, 116, 268, 88, *ours, "f-solid" if place == 1 else "f-ddl", "f-on f-b" if place == 1 else "f-b", 18, 24)
        f.line(f"M{x + 134} 82 V 112") if place < 2 else f.line(f"M{x + 134} 112 V 84")
        if place:
            f.line(f"M{x - 20} 160 H{x - 3}", "pri")
    f.box(140, 240, 848, 46, "その間も、別の場所から使う人は、14時の予約を15時に変えられる", "Meanwhile, whoever uses it from elsewhere can still move the 14:00 booking to 15:00", "f-you", "f-b", 23)
    return f


# The benchmark

STEPS = (("体験をデザイン", "Write the experience"), ("実装", "Build it"), ("1つ目の修正", "First correction"),
         ("2つ目の修正", "Second correction"))


def walk(lang):
    f = Figure("walk", lang, 320,
               "どのモデルにも同じ課題と同じ言葉を渡し、体験を書き、実装し、修正の依頼に2回対応する、という1日を実行させる。終わると、Claudeと"
               "OpenAIのモデルが1つずつ、5つの観点で意見を書き、別のモデルが点を付ける。途中で止まると、別のモデルが記録を読み、"
               "続けるか終えるかを決める。",
               "Every model gets the same task and the same words for a day: write the experience, build it, take two "
               "corrections. Then a Claude and an OpenAI model each write an opinion on five points, and another model gives a score. "
               "When the day stalls, another model reads the record and decides whether to go on or stop.")
    f.text(12, 54, "人の発言|（どのモデルにも同じ）", "The principal says|(the same to all)", "f-ter f-b", 22)
    f.text(12, 158, "モデルが実行", "The model walks", "f-pri f-b")
    f.text(12, 262, "別のモデルの|意見", "Other models’|opinions", "f-b")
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
    f.box(200, 232, 376, 74, "ClaudeとOpenAIのモデルが1つずつ|5つの観点で意見を書く",
          "A Claude and an OpenAI model|each write an opinion on five points", "f-git", "", 18, 22)
    f.line("M688 206 V 228")
    f.box(600, 232, 176, 74, "別のモデルが|点を付ける", "Another model|gives a score", "f-git", "", 18, 22)
    f.line("M888 206 V 228", "dash")
    f.box(800, 232, 176, 74, "止まったら、続行か|終了かを決める", "If it stalls, one decides|to go on or stop",
          "f-card f-dash", "f-sub", 18, 22)
    return f


# The README

def loop(lang):
    f = Figure("loop", lang, 420,
               "あなたがほしいものを言うと、エージェントが体験を書き、合意したことがdesign.mdに入る。エージェントは承認された計画から作り、"
               "使って気になったことを修正し、あなたの「OK」で完了する",
               "You say what you want, the agent writes the experience, and what you agree to goes into design.md; it builds "
               "from an approved plan, fixes what bothers you, and your OK closes the work")
    f.text(12, 60, "あなた", "You", "f-h f-ter")
    f.text(12, 156, "エージェント", "The agent", "f-h f-pri")
    f.text(12, 246, "共有の|デザイン", "The shared|design", "f-h", 22)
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
          "design.md: the experience, the decisions bound to it, what must hold. Every conversation starts from it",
          "f-solid", "f-on f-b", 26)
    f.line("M356 178 V 212", "pri")
    f.line("M937 178 V 212", "pri")
    for x, name, words in ((130, "Aria", ("デザインだけで作る", "a folder and its design")),
                           (420, "Sonata", ("Git。リード1人で、1コミットまで", "Git: one lead, one commit")),
                           (710, "Symphony", ("GitHub。複数の会話で、毎日", "GitHub: side by side, every day"))):
        f.rect(x, 306, 278, 86, corner=20)
        f.text(x + 22, 340, name, None, "f-h f-pri")
        f.text(x + 22, 366, *words, "f-sub")
    f.text(12, 344, "3つの|進め方", "Three ways|to run it", "f-h", 22)
    return f


GUIDE = {f.__name__: f for f in (gap, doc, ways, loops, draft, turn, shape, day, card, mandate, always,
                               ice, black)}
BENCHMARK = {"walk": walk}
README = {"loop": loop}
