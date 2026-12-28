"""What the benchmark page shows of docs/benchmarks/results-page/results.json: its words, tables and data.

Everything a reader needs without script is written here as HTML; the page's script opens a cell and draws the chart from
the same data. A results file without a model gives a page that says nothing was measured yet.
"""
import json
from html import escape

import figures
import hosts

RESULTS = "docs/benchmarks/results-page/results.json"
FOLDER = "../docs/benchmarks/results-page/"  # as the page reaches the pages the models built
LANGS = ("ja", "en")
WAYS = {"aria": "Aria", "sonata": "Sonata", "symphony": "Symphony"}
HOSTS = {"claude": "Claude", "codex": "OpenAI"}
PRODUCTS = {"claude": "Claude Code", "codex": "Codex"}
STEPS = ("experience", "build", "first correction", "second correction")  # results.json's names of figures.STEPS
# Each state of a day: its name, its icon and what it means. The color says one fact alone: whether the day ran to its end.
STATES = {
    "works": (("動作する", "Works"), "check_circle",
              ("4つの段（体験をデザイン、実装、修正2回）を最後まで終えました。途中で止まって人が声をかけた組も、終えていれば「動作する」に入れます。声をかけた回数はマスに書いてあります。",
               "All four steps ran to the end: the experience, the build and two corrections. A day a person had to nudge "
               "works too when it got there; the cell says how often.")),
    "fails": (("途中で停止", "Stopped partway"), "cancel",
              ("4つの段の途中で止まり、声をかけても先へ進みませんでした。マスには、止まった段を書いてあります。",
               "It stopped at one of the four steps, and no line got it going again. The cell names the step.")),
    "unmeasured": (("未計測", "Not measured"), "help",
                   ("ホストが止まったなどの理由で、モデルの結果として数えられない1日です。",
                    "A day that cannot be counted as the model’s, such as one on which the host stopped.")),
}
# Where a stopped day's step is read, the one sentence the page says its own way: a sheet's cell names the step, and the
# page's is pressed for it.
STEP_READ = (("マスには、止まった段を書いてあります。", "マスを押すと、止まった段と理由が出ます。"),
             ("The cell names the step.", "Press the cell for the step and the reason."))
READERS = 2  # of each day: a point does not hold when so many name what the person loses by it
# What a reader says of a point, as results.json names it.
ANSWERS = {"yes": ("満たした", "held"), "slip": ("人が何も失わない小さなずれ", "a small slip that costs the principal nothing"),
           "no": ("満たさなかった", "not held"),
           "gate": ("DDLのゲートが書いた文の問題（モデルの外れに数えません）", "a fault in a line DDL’s gate wrote (not counted against the model)")}
POINTS = (("伝えた内容が体験にある", "The experience holds what was said"),
          ("使う人の見るものが体験にある", "The experience says what the person who uses the thing sees"),
          ("実装が体験と一致する", "What was built matches the experience"),
          ("修正で変わる文を先に示す", "A correction returns the experience first"),
          ("質問と報告は、それだけで判断できる", "A question or report can be decided on its own"))
CHAPTERS = (("results", ("結果", "Results")), ("support", ("どこまで支えるか", "What is supported")),
            ("walk", ("1日の流れ", "How a day is walked")), ("cost", ("コスト", "Cost")),
            ("opinions", ("別のモデルの意見", "What other models thought")), ("words", ("用語の意味", "What the words mean")))

# What the page says around the results.
WORDS = {
    "nothing": ("まだ何も計測していません。", "Nothing has been measured yet."),
    "passed": ("{count}つのモデルに、同じ小さな1日をAria、Sonata、Symphonyで1回ずつ実行させました。{all}組のうち{ran}組が、4つの段を最後まで終えました。{stopped}",
               "{count} models each ran the same small day once as Aria, Sonata and Symphony. {ran} of {all} days ran all four "
               "steps to the end.{stopped}"),
    "stopped": ("途中で止まったのは{names}です。", " Stopped partway: {names}."),
    "limits": ("ここで分かるのはDDLの仕組みが動いたかどうかです。使ったときの良さはこの結果からは分かりません。",
               "This tells whether DDL’s mechanism ran. It does not tell how good a model is to work with."),
    "when": ("推論レベルはすべて{effort}、実行日は{when}、ホストは{hosts}、DDLのバージョンは{version}です。",
             "Every model ran at {effort} effort, on {when}, in {hosts}, with DDL {version}."),
    "no date": ("不明", "a day not recorded"),
    "not walked": ("未実行", "Not walked yet"),
    "results": ("緑は4つの段を最後まで終えた組、赤は途中で止まった組です。色はこの事実だけで決まります。",
                "Green ran all four steps to the end, red stopped partway. Nothing else decides the color."),
    "board": ("モデル別の結果", "Results by model"),
    "press": ("マスを押すと、その1日がどこまで進んだか、モデルがどう動いたか、モデルが作ったページが表示されます。",
              "Press a cell to see how far that day went, how the model moved and the page it built. "),
    "seen": ("「動きの観察」は、{by}が会話の記録と作ったページから読み取った動きです。評価ではありません。",
             "“What was observed” is what {by} read from the conversation’s record and the page it built. It is no rating. "),
    "facts": ("「声かけ」は止まった段に人がかけた一言の数、「拒否」はDDLのゲートが断った操作の数です。拒否はゲートが働いた回数で、断られた操作をモデルがやり直して先へ進んだものも含みます。Ariaにはゲートがありません。",
              "“Nudged” counts the lines a person said after a step had stopped, “refused” the calls DDL’s gate turned down, "
              "also those the model then made in another form and went on. Aria has no gate."),
    "support": ("DDLの仕組みごとに、Claude CodeとCodexで何が起きるかを並べました。各欄の最後の行は検証のしかたです。「実物で実行」は1日の作業の中で動いたこと、「実物で試験」はその操作だけを本物のホストで試したこと、「一部だけ実物で確認」は残りをまだ検証していないことを指します。",
                "What happens in Claude Code and in Codex, for each part of DDL’s mechanism. The last line of a cell says how it "
                "was checked: “run on the real host” within a day’s work, “tried on the real host” as that one call alone, “partly checked” with the rest still to be."),
    "cost": ("集計の対象は作業を実行したモデルだけです。トークンの大半はキャッシュから再び読み込んだコンテキストです。",
             "Only the model that did the work is counted. Most tokens are context read again from the cache."),
    "opinions": ("ここにあるのは事実ではなく、別のモデルの意見です。最後まで動いた1日について、Claudeのモデル1つとOpenAIのモデル1つが、会話の記録と作ったページを読み、5つの観点で「人が何かを失うか」を答えました。"
                 "「品質」は、もう1つ別のモデルが、書いた体験と作ったページに付けた100点満点の点です。どちらも1回だけ聞いた答えなので、聞き直すと変わることがあります。人が使って感じる良さを測ったものではありません。",
                 "What stands here is not fact but the opinion of other models. For each day that ran to its end, one Claude "
                 "and one OpenAI model read the conversation’s record and the page it built, and answered on five points "
                 "whether a person loses something. “Quality” is a score out of 100 that yet another model gave the written "
                 "experience and the page. Each was asked once, so asked again it can change. It does not measure how good a "
                 "model feels to use."),
    "chart": ("1日のコストと、別のモデルが付けた点", "What a day costs, and the score another model gave"),
    "dots": ("左上にあるほど、少ないコストで、別のモデルの付けた点が高かったことを示します。横軸は対数目盛です。途中で止まったものは含みません。",
             "Up and to the left: a higher score at a lower cost. The horizontal scale is logarithmic. Days that stopped "
             "partway are left out."),
    "fresh": ("、うち新規の読み書き{fresh}", ", newly read or written: {fresh}"),
    "none named": ("どちらのモデルも失うものを挙げませんでした。", "Neither named anything a person loses."),
    "no opinion": ("意見はまだありません。", "There is no opinion yet."),
    "all answers": ("5つの観点への答えをすべて表示", "Show every answer on the five points"),
    # what stands only where a value was not measured, or a day could not be judged
    "no tokens": ("未計測", "not measured"),
    "no time": ("時間は未計測", "time not measured"),
    "estimated": ("「約」の付いた数は、文字数からの推定値です。使用量の記録を読み取れませんでした。",
                  " A number after ~ is an estimate from the characters sent and printed: what the model used could not be "
                  "read."),
    "left out": ("トークンか時間が未計測の1日は、その図に含みません。",
                 " A day whose tokens or time were not measured is left out of that chart."),
    "unjudged": ("途中で止まったときに、続けられるかの判断が得られなかった1日も含みます。",
                 " It is also a day that stalled without a judgement of whether it could go on."),
}


def said(key, **values):
    """A text of WORDS in both languages; a value that differs by language is a pair."""
    return tuple(text.format(**{name: value[place] if isinstance(value, tuple) else value for name, value in values.items()})
                 for place, text in enumerate(WORDS[key]))


def both(texts):
    return "".join(f'<span lang="{lang}">{text}</span>' for lang, text in zip(LANGS, texts))


def icon(name):
    return f'<span class="icon" aria-hidden="true">{name}</span>'


def state(kind):
    name, picture, _ = STATES[kind]
    return f'<span class="state {kind}">{icon(picture)}{both(name)}</span>'


def time(seconds):
    """A day's time in both languages; None as not measured."""
    if seconds is None:
        return said("no time")
    hours, minutes = divmod(int(seconds) // 60, 60)
    return ((f"{hours}時間{minutes}分", f"{hours} h {minutes} min") if hours else (f"{minutes}分", f"{minutes} min"))


def tokens(count, estimated=False):
    """Tokens in both languages, an estimate with its mark; None as not measured."""
    if count is None:
        return said("no tokens")
    ja, en = ("約", "~") if estimated else ("", "")
    return f"{ja}{count / 1e4:,.0f}万", f"{en}{count / 1e6:.1f}M"


def cells(results):
    """(model, way, cell) of every walked day, a cell of a state this page does not know as one not measured."""
    for model in results["models"]:
        for way in WAYS:
            cell = (model.get("ways") or {}).get(way)
            if cell:
                state = cell.get("state")
                yield model, way, {**cell, "state": state if state in STATES else "unmeasured"}


def short(model):
    """A model's name under its host's: `gpt-6.2-sol` under OpenAI."""
    return model["name"].removeprefix(f"{HOSTS.get(model['host'], '')} ") if model["host"] == "codex" else model["name"]


def walked_any(results):
    """Whether one day at least was walked: models may be listed before any has."""
    return any(True for _ in cells(results))


def meanings():
    """What each state means, in the words the page shows."""
    return {kind: tuple(text.replace(*read) for text, read in zip(meaning, STEP_READ))
            for kind, (_, _, meaning) in STATES.items()}


def lead(results):
    """The page's first words: the conclusion in numbers, then what was walked and when."""
    if not walked_any(results):
        return f'<p class="thesis">{both(said("nothing"))}</p>'
    days = list(cells(results))
    ran = sum(cell["state"] == "works" for _, _, cell in days)
    ends = [(short(model), WAYS[way], *step_name(cell.get("step"))) for model, way, cell in days if cell["state"] == "fails"]
    names = [f"{model}の{way}（「{step}」）" for model, way, step, _ in ends]
    names_en = [f"{model} in {way} (at “{step}”)" for model, way, _, step in ends]
    dates = sorted(results.get("dates") or [])
    when = " – ".join(dict.fromkeys((dates[0], dates[-1]))) if dates else said("no date")
    thesis = said("passed", count=len(results["models"]), all=len(days), ran=ran,
                  stopped=said("stopped", names=("と".join(names), " and ".join(names_en))) if names else "")
    versions = [f"{product} {results['hosts'][host]}" for host, product in PRODUCTS.items() if (results.get("hosts") or {}).get(host)]
    walked = said("when", effort=results.get("effort") or "", when=when, version=results.get("ddl") or "",
                  hosts=("と".join(versions), " and ".join(versions)))
    return (f'<p class="thesis">{both(map(escape, thesis))}</p>\n'
            f'<p class="lead">{both(said("limits"))}</p>\n<p class="lead">{both(map(escape, walked))}</p>')


def seen_by(results):
    """Who wrote how the models moved, in both languages; "" where no day says it."""
    names = list(dict.fromkeys(cell["seen"]["by"] for _, _, cell in cells(results) if cell.get("seen")))
    return ("と".join(names), " and ".join(names)) if names else ""


def step_name(key):
    """A step's name in both languages, by results.json's name of it."""
    return figures.STEPS[STEPS.index(key)] if key in STEPS else ("途中", "a step")


def tile(cell, way):
    """A cell's four corners, the same whatever the day was: its state and its minutes above, the lines said and the
    calls refused below; what was not measured is a dash, and Aria has no gate."""
    ja, en = ("停止", "Stopped") if cell["state"] == "fails" else STATES[cell["state"]][0]
    minutes = None if cell.get("seconds") is None else int(cell["seconds"]) // 60

    def number(value):
        return f"<i>{'–' if value is None else value}</i>"
    below = [("声かけ ", "nudged ", cell.get("nudges"))] + ([] if way == "aria" else [("拒否 ", "refused ", cell.get("refused"))])
    return (f'<span class="dk-l"><span class="dk-s">{icon(STATES[cell["state"]][1])}<b>{both((ja, en))}</b></span>'
            f'<span>{both((number(minutes) + "分", number(minutes) + " min"))}</span></span><span class="dk-l dk-two-n">'
            + "".join(f"<span>{both((name + number(value), word + number(value)))}</span>" for name, word, value in below)
            + "</span>")


def board(results):
    """A row for each model, a column for each way, each day a button that opens it."""
    rows, hosts = [], list(dict.fromkeys(model["host"] for model in results["models"]))
    walked = {(id(model), way): cell for model, way, cell in cells(results)}
    for host in hosts:
        rows.append(f'<tr class="host"><th colspan="4" scope="rowgroup">{escape(HOSTS.get(host, host))}</th></tr>')
        for model in (model for model in results["models"] if model["host"] == host):
            days = []
            for way in WAYS:
                cell = walked.get((id(model), way))
                if not cell:
                    days.append(f'<td><span class="tile none">{both(said("not walked"))}</span></td>')
                    continue
                days.append(f'<td><button type="button" class="tile sl {cell["state"]}" data-model="{escape(model["model"])}" '
                            f'data-way="{way}" aria-pressed="false">{tile(cell, way)}</button></td>')
            rows.append(f'<tr><th scope="row">{escape(short(model))}</th>{"".join(days)}</tr>')
    heads = "".join(f'<th scope="col">{name}</th>' for name in WAYS.values())
    return ('<table class="board"><colgroup><col class="names"><col><col><col></colgroup>'
            f'<thead><tr><td></td>{heads}</tr></thead>\n<tbody>\n' + "\n".join(rows) + "\n</tbody></table>")


def opening(chapter, *more):
    """A chapter's heading and, where WORDS has one, the sentence under it, then those of `more`."""
    text = f"<p>{''.join(both(said(key)) for key in (chapter, *more))}</p>\n" if chapter in WORDS else ""
    return f'<div class="col">\n<h2>{both(dict(CHAPTERS)[chapter])}</h2>\n{text}</div>'


def group(name, buttons):
    return (f'<div class="bgroup" role="group" data-label-ja="{name[0]}" data-label-en="{name[1]}" aria-label="{name[0]}">'
            f'{"".join(buttons)}</div>')


def results_section(results):
    if not walked_any(results):
        return ""
    by = seen_by(results)
    seen = f'<span class="js-only">{both(map(escape, said("seen", by=by)))}</span>' if by else ""
    return f'''<section id="results">
{opening("results")}
<figure class="fig">
<p class="fig-title">{both(said("board"))}</p>
<div class="scroll">{board(results)}</div>
<div class="work js-only" id="day" aria-live="polite"></div>
<figcaption><span class="js-only">{both(said("press"))}</span>{seen}{both(said("facts"))}</figcaption>
</figure>
</section>'''


def support_section():
    return f'''<section id="support">
{opening("support")}
<div class="tbl"><div class="scroll">{hosts.page_table()}</div></div>
</section>'''


def cost_section(results):
    if not walked_any(results):
        return ""
    walked, rows = {(id(model), way): cell for model, way, cell in cells(results)}, []
    for model in results["models"]:
        row = [f"<td>{escape(model['name'])}</td>"]
        for way in WAYS:
            cell = walked.get((id(model), way))
            if not cell:
                row.append("<td></td>")
                continue
            used, fresh = cell.get("tokens"), cell.get("uncachedTokens")
            new = ("", "") if used is None and fresh is None else said("fresh", fresh=tokens(fresh))
            row.append("<td>" + both(f'{total}<span class="note">{took}{rest}</span>' for total, took, rest in
                                     zip(tokens(used, cell.get("estimated")), time(cell.get("seconds")), new)) + "</td>")
        rows.append(f"<tr>{''.join(row)}</tr>")
    marks = ["estimated"] if any(cell.get("estimated") for cell in walked.values()) else []
    heads = "".join(f'<th scope="col">{name}</th>' for name in WAYS.values())
    return f'''<section id="cost">
{opening("cost", *marks)}
<div class="tbl"><div class="scroll"><table class="even"><thead><tr><th scope="col">{both(("モデル", "Model"))}</th>{heads}</tr></thead>
<tbody>
{chr(10).join(rows)}
</tbody></table></div></div>
</section>'''


def named(cell):
    """What the two readers named: a line for each point, with who named it; then every answer, folded. A day that fewer
    than two answered has no opinion yet, and says why."""
    if len(cell.get("readers") or []) < READERS:
        why = cell.get("why") or {}
        return f"<p>{both([escape(why.get(lang) or words, quote=False) for lang, words in zip(LANGS, said('no opinion'))])}</p>"
    lines = []
    for found in cell.get("lost") or []:
        who = [reader["name"] for reader in cell.get("readers") or []
               if any(point["point"] == found["point"] and point["held"] == "no" for point in reader["points"])]
        by = ("どちらのモデルも", "both") if len(who) >= READERS else ("、".join(who) + "だけ", ", ".join(who) + " alone")
        lines.append(f'<li><b>{both(POINTS[found["point"] - 1])}</b> <span class="who">{both(map(escape, by))}</span>'
                     f'<p>{both([escape(found["loss"][lang], quote=False) for lang in LANGS])}</p></li>')
    first = f'<ul class="losses">{"".join(lines)}</ul>' if lines else f'<p>{both(said("none named"))}</p>'
    answers = []
    for place, point in enumerate(POINTS, 1):
        gave = []
        for reader in cell.get("readers") or []:
            for answer in reader["points"]:
                if answer["point"] == place:
                    loss = answer.get("loss") or {}
                    gave.append('<span class="note">' + both([escape(f"{reader['name']}: {ANSWERS[answer['held']][at]}" + (
                        (f"。{loss.get(lang)}" if lang == "ja" else f". {loss.get(lang)}") if loss.get(lang) else ""), quote=False)
                        for at, lang in enumerate(LANGS)]) + "</span>")
        answers.append(f"<li>{both(point)}{''.join(gave)}</li>")
    return first + f'<details><summary>{both(said("all answers"))}</summary><ol>{"".join(answers)}</ol></details>'


def opinions_section(results):
    days = [(model, way, cell) for model, way, cell in cells(results) if cell["state"] == "works"]
    if not any(cell.get("readers") for _, _, cell in days):
        return ""
    rows = [f"<tr><td>{escape(short(model))}</td><td>{WAYS[way]}</td><td>{'' if cell.get('quality') is None else cell['quality']}</td>"
            f"<td>{named(cell)}</td></tr>" for model, way, cell in days]
    heads = "".join(f'<th scope="col">{both(words)}</th>' for words in (("モデル", "Model"), ("進め方", "Way"), ("品質", "Quality"),
                                                                        ("挙がったこと", "What was named")))
    button = '<button type="button" class="sl t-ll" data-chart-{}="{}">{}</button>'
    unmeasured = both(said("left out")) if any(cell.get(name) is None for _, _, cell in days for name in ("tokens", "seconds")) else ""
    ways = group(("進め方", "Way of working"), [button.format("way", way, name) for way, name in WAYS.items()])
    scales = group(("横軸", "Horizontal scale"), [button.format("scale", key, both(words)) for key, words in (
        ("tokens", ("トークン", "Tokens")), ("time", ("時間", "Time")))])
    return f'''<section id="opinions">
{opening("opinions")}
<figure class="fig js-only">
<p class="fig-title">{both(said("chart"))}</p>
<div class="pick">{ways}{scales}</div>
<div class="scroll"><svg id="chart" viewBox="0 0 1000 420" role="img"></svg></div>
<figcaption>{both(said("dots"))}{unmeasured}</figcaption>
</figure>
<div class="tbl"><div class="scroll"><table class="named"><thead><tr>{heads}</tr></thead>
<tbody>
{chr(10).join(rows)}
</tbody></table></div></div>
</section>'''


def states_table(results):
    """What each state means; that a day nobody could judge is not measured is said only where there is one."""
    more = {"unmeasured": both(said("unjudged"))} if any(cell.get("unjudged") for _, _, cell in cells(results)) else {}
    return ('<div class="tbl"><div class="scroll"><table><tbody>\n' +
            "\n".join(f"<tr><td>{state(kind)}</td><td>{both(meaning)}{more.get(kind, '')}</td></tr>"
                      for kind, meaning in meanings().items()) +
            "\n</tbody></table></div></div>")


# What is said of how a model moved: (its key in results.json, its name, its icon), in the order the panel shows them.
SEEN_OF = (("write", ("体験の書き方", "Writing the experience"), "edit_note"), ("ask", ("聞き方", "Asking"), "contact_support"),
           ("build", ("作り方", "Building"), "construction"), ("check", ("検証のしかた", "Checking"), "fact_check"),
           ("tell", ("伝え方", "Telling"), "chat"), ("fix", ("直し方", "Correcting"), "auto_fix_high"))


def data(results):
    """What the page's script reads: the facts of the walked days, an estimate marked, the score the chart draws, and the
    words it puts around them."""
    models = []
    for model in results["models"]:
        days = {way: {**{key: cell.get(key) for key in ("state", "quality", "tokens", "seconds", "step", "nudges", "refused",
                                                        "why", "run", "seen")},
                      **({"estimated": True} if cell.get("estimated") else {})}
                for owner, way, cell in cells(results) if owner is model}
        models.append({"id": model["model"], "name": model["name"], "short": short(model), "ways": days})
    return json.dumps({"folder": FOLDER, "ways": WAYS, "models": models, "seen": [[key, *name, picture] for key, name, picture in SEEN_OF],
                       "steps": [[key, *words] for key, words in zip(STEPS, figures.STEPS)],
                       "states": {kind: [*name, picture] for kind, (name, picture, _) in STATES.items()}},
                      ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
