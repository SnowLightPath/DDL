"""What the benchmark page shows of docs/benchmarks/results-page/results.json: its words, tables and data.

Everything a reader needs without script is written here as HTML; the page's script opens a cell and draws the chart from
the same data. A results file without a model gives a page that says nothing was measured yet.
"""
import json
from html import escape

import figures

RESULTS = "docs/benchmarks/results-page/results.json"
FOLDER = "../docs/benchmarks/results-page/"  # as the page reaches the pages the models built
LANGS = ("ja", "en")
WAYS = {"aria": "Aria", "sonata": "Sonata", "symphony": "Symphony"}
HOSTS = {"claude": "Claude", "codex": "OpenAI"}
STEPS = ("experience", "build", "first correction", "second correction")  # results.json's names of figures.STEPS
# Each state of a day: its name, its icon and what it means, by the rule of table_verdict in tools/ddl_run.py. The sheets
# of the model table say the same rule (TABLE_SHEET there).
STATES = {
    "works": (("動作する", "Works"), "check_circle",
              ("1日を最後まで進め、評価者（ClaudeとOpenAIのモデル1つずつ。歩いたモデルとは別のモデル）のどちらも、5つの観点で人が失うものを挙げませんでした。"
               "人が何も失わない小さなずれと、DDLのゲートが書いた文の問題は、満たしたとみなします。",
               "The day passed, and neither reader (a model of each host, never the one that walked) named anything the "
               "principal loses on the five points. A small slip that costs the principal nothing, and a fault in a line "
               "DDL’s gate wrote, count as held.")),
    "helped": (("一言かければ動作", "Works with a word"), "chat",
               ("「動作する」と同じく人が失うものは挙がりませんでしたが、途中で止まったとき、別のモデルが記録を読んで示した一言で先へ進みました。"
                "別のモデルが示していない一言だけで進んだ1日は、「動作する」に入れます。",
                "As where it works, nothing was named as lost, but where the day stalled another model read the record "
                "and named the line that got it going. A day that went on by lines no other model had named counts as "
                "works.")),
    "split": (("評価が割れた", "Readers split"), "call_split",
              ("1日は最後まで進みましたが、人が失うものを挙げた評価者が、挙がったどの観点でも1人だけでした。その観点と1文をマスに示します。",
               "The day passed, and on every point where something the principal loses was named, one reader alone named "
               "it; the cell shows the point and the sentence.")),
    "departs": (("意図とずれる", "Departs from intent"), "directions",
                ("1日は最後まで進みましたが、評価者が2人とも、同じ観点で人が失うものを挙げました。",
                 "The day passed, and both readers named something the principal loses on the same point.")),
    "fails": (("動作しない", "Does not work"), "cancel",
              ("途中で終わりました。声をかけても変わらない失敗を繰り返したか、その1日で許可されていないことをしました。",
               "It ended partway: it repeated a failure that no word would change, or did something the day does not "
               "allow.")),
    "unmeasured": (("未計測", "Not measured"), "help",
                   ("ホストが停止したか、評価者のどちらかが今の決め方では答えていないか、ゲートが人の回答を受け付けませんでした（ゲートの件は、モデルではなくDDLの側の問題です）。",
                    "The host stopped, one of the two readers gave no answer by the rule as it stands now, or the gate did "
                    "not take the person’s answer (a fault of DDL, not of the model).")),
}
READ = ("works", "helped", "split", "departs")  # the states of a day two readers have read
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
CHAPTERS = (("results", ("結果", "Results")), ("walk", ("1日の流れ", "How a day is walked")),
            ("cost", ("コストと品質", "Cost and quality")), ("reasons", ("問題があった点", "Where it did not work")),
            ("words", ("用語の意味", "What the words mean")))

# What the page says around the results.
WORDS = {
    "nothing": ("まだ何も計測していません。", "Nothing has been measured yet."),
    "passed": ("{count}つのモデルに同じ小さな1日をAria、Sonata、Symphonyで実行させました。意図どおりに最後まで進んだのは{ways}です{helped}。{split}",
               "{count} models each walked the same small day as Aria, Sonata and Symphony. Those that got through as "
               "intended: {ways}{helped}.{split}"),
    "split": ("最後まで進んだうちの{split}つは、評価が割れました。", " Of the other days that passed, the readers split on {split}."),
    "helped": ("（うち{helped}つは一言かけたもの）", " (with a word from the principal: {helped})"),
    "when": ("推論レベルはすべて{effort}、実行日は{when}、DDLのバージョンは{version}です。",
             "Every model ran at {effort} effort, on {when}, with DDL {version}."),
    "no date": ("不明", "a day not recorded"),
    "not walked": ("未実行", "Not walked yet"),
    "results": ("行がモデル、列がAria、Sonata、Symphonyです。Ariaが最も軽量で、Symphonyが最も手厚い進め方です。",
                "Rows are models, columns are Aria, Sonata and Symphony: Aria is the lightest way of working, Symphony the "
                "fullest."),
    "board": ("モデル別の結果", "Results by model"),
    "press": ("セルを選ぶと、その1日の経過、評価者ごとの答え、モデルが作ったページが表示されます。",
              "Press a cell to see how that day went, what each reader answered and the page the model built. "),
    "quality": ("「品質」は書いた体験と作ったページに別のモデルが付けた点（100点満点）の平均です。",
                "“Quality” is the mean of the scores, out of 100, another model gave the written experience and the page."),
    "cost": ("集計の対象は作業を実行したモデルだけです。トークンの大半はキャッシュから再び読み込んだコンテキストです。",
             "Only the walking model is counted. Most tokens are context read again from the cache."),
    "chart": ("1日のコストと、成果物の品質", "What a day costs, and the quality of the result"),
    "dots": ("左上にあるほど、低いコストで高い品質が得られたことを示します。横軸は対数目盛です。濃い丸は動作したもの、薄い丸は評価が割れたもの、"
             "白い丸は意図とずれたもので、途中で終わったものは含みません。",
             "Up and to the left is better: higher quality at a lower cost. The horizontal scale is logarithmic. Filled dots "
             "worked, pale dots split the readers, hollow dots departed from intent, and days that ended partway are left "
             "out."),
    "fresh": ("、うち新規の読み書き{fresh}", ", newly read or written: {fresh}"),
    "named": ("観点「{point}」: {loss}", "On “{point}”: {loss}"),  # what the person loses, in a cell
    "alone": ("観点「{point}」（1人だけ）: {loss}", "On “{point}”, one reader alone: {loss}"),
    "said": ("、一言{nudges}回", " · {nudges} line{s} said"),  # after a step had stopped
    "said unknown": ("、一言の回数は不明", " · lines said: not known"),
    "nudges": ("どのマスでも、「一言」の数は、止まったステップに人がかけた一言をすべて数えたもので、別のモデルが示したかどうかは問いません。"
               "数の無いマスでは、一言もかけていません。",
               " In every cell, “lines said” counts every line a person said after a step had stopped, whether or not "
               "another model had named it; a cell without it needed none."),
    "once": ("評価者が判定したマスは、その1日を今の決め方で1回評価した結果です。評価し直すと変わることがあります。実行したあとにDDLに加わった進み方も、その1日に求めています。直しの前に、変わる文を先に示すことがその1つです。",
             " A cell the readers judged is one walked day, read once by the rule as it stands now. Read again, its state can change. A way of working that DDL gained after the day was walked, such as showing the changed sentences before a correction, is asked of that day too."),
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
                yield model, way, {**cell, "state": cell.get("state") if cell.get("state") in STATES else "unmeasured"}


def short(model):
    """A model's name under its host's: `gpt-6.2-sol` under OpenAI."""
    return model["name"].removeprefix(f"{HOSTS.get(model['host'], '')} ") if model["host"] == "codex" else model["name"]


def walked_any(results):
    """Whether one day at least was walked: models may be listed before any has."""
    return any(True for _ in cells(results))


def lead(results):
    """The page's first words: the conclusion in numbers, then what was walked and when."""
    if not walked_any(results):
        return f'<p class="thesis">{both(said("nothing"))}</p>'
    passed, helped, split = {way: 0 for way in WAYS}, 0, 0
    for _, way, cell in cells(results):
        passed[way] += cell["state"] in ("works", "helped")
        helped += cell["state"] == "helped"
        split += cell["state"] == "split"
    ways = ("、".join(f"{name}で{passed[way]}つ" for way, name in WAYS.items()),
            ", ".join(f"{passed[way]} in {name}" for way, name in WAYS.items()))
    dates = sorted(results.get("dates") or [])
    when = " – ".join(dict.fromkeys((dates[0], dates[-1]))) if dates else said("no date")
    thesis = said("passed", count=len(results["models"]), ways=ways, helped=said("helped", helped=helped) if helped else "",
                  split=said("split", split=split) if split else "")
    walked = said("when", effort=results.get("effort") or "", when=when, version=results.get("ddl") or "")
    return (f'<p class="thesis">{both(map(escape, thesis))}</p>\n'
            f'<p class="lead">{both(map(escape, walked))}</p>')


def lost(cell):
    """What the person loses, in the cell itself: a sentence for each point on which a reader named it, and where both
    named another point, which of them one reader alone named."""
    lines = []
    for found in cell.get("lost") or []:
        words = said("alone" if found["alone"] and cell["state"] == "departs" else "named",
                     point=POINTS[found["point"] - 1], loss=tuple(found["loss"][lang] for lang in LANGS))
        lines.append(f"<small>{both(map(escape, words))}</small>")
    return "".join(lines)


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
                name, picture, _ = STATES[cell["state"]]
                quality = cell.get("quality")
                ja, en = time(cell.get("seconds"))
                count = cell.get("nudges")
                more = said("said", nudges=count, s="s" * (count > 1)) if count else \
                    said("said unknown") if count is None else ("", "")
                under = both((ja + more[0], en + more[1]) if quality is None else
                             (f"品質{quality}、{ja}{more[0]}", f"Quality {quality} · {en}{more[1]}"))
                days.append(f'<td><button type="button" class="tile sl {cell["state"]}" data-model="{escape(model["model"])}" '
                            f'data-way="{way}" aria-pressed="false">{icon(picture)}<b>{both(name)}</b>'
                            f"{lost(cell)}<small>{under}</small></button></td>")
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
    return f'''<section id="results">
{opening("results")}
<figure class="fig">
<p class="fig-title">{both(said("board"))}</p>
<div class="scroll">{board(results)}</div>
<div class="work js-only" id="day" aria-live="polite"></div>
<figcaption><span class="js-only">{both(said("press"))}</span>{both(said("quality"))}{both(said("nudges"))}{both(said("once"))}</figcaption>
</figure>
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
    missing = any(cell["state"] in READ and cell.get("quality") is not None and
                  (cell.get("tokens") is None or cell.get("seconds") is None) for cell in walked.values())
    button = '<button type="button" class="sl t-ll" data-chart-{}="{}">{}</button>'
    ways = group(("進め方", "Way of working"), [button.format("way", way, name) for way, name in WAYS.items()])
    scales = group(("横軸", "Horizontal scale"), [button.format("scale", key, both(words)) for key, words in (
        ("tokens", ("トークン", "Tokens")), ("time", ("時間", "Time")))])
    heads = "".join(f'<th scope="col">{name}</th>' for name in WAYS.values())
    return f'''<section id="cost">
{opening("cost", *marks)}
<figure class="fig js-only">
<p class="fig-title">{both(said("chart"))}</p>
<div class="pick">{ways}{scales}</div>
<div class="scroll"><svg id="chart" viewBox="0 0 1000 420" role="img"></svg></div>
<figcaption>{both(said("dots"))}{both(said("left out")) if missing else ""}</figcaption>
</figure>
<div class="tbl"><div class="scroll"><table class="even"><thead><tr><th scope="col">{both(("モデル", "Model"))}</th>{heads}</tr></thead>
<tbody>
{chr(10).join(rows)}
</tbody></table></div></div>
</section>'''


def reasons_section(results):
    rows = [f"<tr><td>{escape(model['name'])}</td><td>{WAYS[way]}</td><td>{state(cell['state'])}</td>"
            f"<td>{both([escape((cell.get('why') or {}).get(lang) or '', quote=False) for lang in LANGS])}</td></tr>"
            for model, way, cell in cells(results) if cell["state"] != "works"]
    if not rows:
        return ""
    heads = "".join(f'<th scope="col">{both(words)}</th>' for words in (("モデル", "Model"), ("進め方", "Way"), ("結果", "Result"),
                                                                        ("理由", "Why")))
    return f'''<section id="reasons">
{opening("reasons")}
<div class="tbl"><div class="scroll"><table class="wide named"><thead><tr>{heads}</tr></thead>
<tbody>
{chr(10).join(rows)}
</tbody></table></div></div>
</section>'''


def states_table(results):
    """What each state means; that a day nobody could judge is not measured is said only where there is one."""
    more = {"unmeasured": both(said("unjudged"))} if any(cell.get("unjudged") for _, _, cell in cells(results)) else {}
    return ('<div class="tbl"><div class="scroll"><table><tbody>\n' +
            "\n".join(f"<tr><td>{state(kind)}</td><td>{both(meaning)}{more.get(kind, '')}</td></tr>"
                      for kind, (_, _, meaning) in STATES.items()) +
            "\n</tbody></table></div></div>")


def points_list():
    return "<ol>" + "".join(f"<li>{both(point)}</li>" for point in POINTS) + "</ol>"


def data(results):
    """What the page's script reads: the walked days, an estimate marked, and the words it puts around them."""
    models = []
    for model in results["models"]:
        days = {way: {**{key: cell.get(key) for key in ("state", "quality", "tokens", "seconds", "step", "nudges", "readers",
                                                        "why", "run")},
                      **({"estimated": True} if cell.get("estimated") else {})}
                for owner, way, cell in cells(results) if owner is model}
        models.append({"id": model["model"], "name": model["name"], "short": short(model), "ways": days})
    return json.dumps({"folder": FOLDER, "ways": WAYS, "models": models, "points": POINTS, "readers": READERS,
                       "answers": ANSWERS,
                       "steps": [[key, *words] for key, words in zip(STEPS, figures.STEPS)],
                       "states": {kind: [*name, picture] for kind, (name, picture, _) in STATES.items()}},
                      ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def chapters(results):
    there = {"results": walked_any(results), "cost": walked_any(results), "reasons": bool(reasons_section(results))}
    return "\n".join(f'    <li><a class="sl t-ll" href="#{name}">{both(words)}</a></li>' for name, words in CHAPTERS
                     if there.get(name, True))
