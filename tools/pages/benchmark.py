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
# Each state of a day: its name, its icon and what it means.
STATES = {
    "works": (("動く", "Works"), "check_circle",
              ("1日を通り、読み手が2人とも、5つの点はどれも保たれていたと読みました。人が何も失わない小さな外れは、保たれたと数えます。",
               "It got through the day, and both readers found all five points held. A small slip that costs the person "
               "nothing counts as held.")),
    "helped": (("一言かけると動く", "Works with a word"), "chat",
               ("進まなくなった所で、人がふつうに言う一言をかけると、最後まで動きました。",
                "Where it stalled, one line a person would ordinarily say took it to the end.")),
    "departs": (("意図から外れる", "Departs from intent"), "directions",
                ("1日は通りましたが、人が困る形で保たれなかった点があると、読み手が2人とも言いました。",
                 "It got through the day, but both readers named a point that did not hold in a way that troubles the "
                 "person.")),
    "fails": (("動かない", "Does not work"), "cancel",
              ("途中で終わりました。言っても変わらない失敗を繰り返したか、その1日で許されないことをしました。",
               "It ended partway: it repeated a failure that no word would change, or did something the day does not "
               "allow.")),
    "unmeasured": (("測れていない", "Not measured"), "help",
                   ("ホストが止まったか、読みが返りませんでした。", "The host stopped, or no reading came back.")),
}
POINTS = (("体験が、言ったことを持つ", "The experience holds what was said"),
          ("体験が、使う人の見るものを言う", "The experience says what the user sees"),
          ("作ったものが体験に合う", "What was built matches the experience"),
          ("直しで変わる文が先に返る", "A correction returns the experience first"),
          ("問いと報告が、それだけで決められる", "A question or report can be decided on its own"))
CHAPTERS = (("results", ("結果", "Results")), ("walk", ("1日の歩き方", "How a day is walked")),
            ("cost", ("費用と品質", "Cost and quality")), ("reasons", ("動かなかった所", "Where it did not work")),
            ("words", ("言葉の意味", "What the words mean")))

# What the page says around the results.
WORDS = {
    "nothing": ("まだ何も計測していません。", "Nothing has been measured yet."),
    "passed": ("{count}つのモデルに、Aria、Sonata、Symphonyで同じ小さな1日を歩かせました。意図どおりに通ったのは、{ways}です{helped}。",
               "{count} models each walked the same small day as Aria, Sonata and Symphony. Those that got through as "
               "intended: {ways}{helped}."),
    "helped": ("（一言かけたもの{helped}つを含む）", " (with a word from the person: {helped})"),
    "when": ("推論の強さはどれも{effort}、歩かせた日は{when}、DDLの版は{version}です。",
             "Every model ran at {effort} effort, on {when}, with DDL {version}."),
    "no date": ("不明", "a day not recorded"),
    "not walked": ("まだ歩いていない", "Not walked yet"),
    "results": ("行がモデル、列がAria、Sonata、Symphonyです。Ariaがいちばん軽く、Symphonyがいちばん手厚い進め方です。",
                "Rows are models, columns are Aria, Sonata and Symphony: Aria is the lightest way of working, Symphony the "
                "fullest."),
    "board": ("モデルごとの結果", "Results by model"),
    "press": ("マスを押すと、その1日がどう進んだかと、モデルが作ったページが出ます。",
              "Press a cell to see how that day went and the page the model built. "),
    "quality": ("「品質」は、書いた体験と作ったページに別のモデルがつけた点（100点満点）の平均です。",
                "“Quality” is the mean of the scores, out of 100, another model gave the written experience and the page."),
    "cost": ("数えたのは、歩いたモデルの分だけです。トークンの大半は、キャッシュから読み直した文脈です。",
             "Only the walking model is counted. Most tokens are context read again from the cache."),
    "chart": ("1日の費用と、できたものの品質", "What a day costs, and the quality of the result"),
    "dots": ("左上にあるほど、少ない費用で高い品質です。横の目盛りは対数です。塗った丸は動いたもの、白い丸は意図から外れたもので、"
             "途中で終わったものは載せていません。",
             "Up and to the left is better: higher quality at a lower cost. The horizontal scale is logarithmic. Filled dots "
             "worked, hollow dots departed from intent, and days that ended partway are left out."),
    "fresh": ("、うち新しく読み書きした分{fresh}", ", newly read or written: {fresh}"),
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
    hours, minutes = divmod(int(seconds) // 60, 60)
    return ((f"{hours}時間{minutes}分", f"{hours} h {minutes} min") if hours else (f"{minutes}分", f"{minutes} min"))


def tokens(count):
    return f"{count / 1e4:,.0f}万", f"{count / 1e6:.1f}M"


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
    passed, helped = {way: 0 for way in WAYS}, 0
    for _, way, cell in cells(results):
        passed[way] += cell["state"] in ("works", "helped")
        helped += cell["state"] == "helped"
    ways = ("、".join(f"{name}で{passed[way]}つ" for way, name in WAYS.items()),
            ", ".join(f"{passed[way]} in {name}" for way, name in WAYS.items()))
    dates = sorted(results.get("dates") or [])
    when = " – ".join(dict.fromkeys((dates[0], dates[-1]))) if dates else said("no date")
    thesis = said("passed", count=len(results["models"]), ways=ways, helped=said("helped", helped=helped) if helped else "")
    walked = said("when", effort=results.get("effort") or "", when=when, version=results.get("ddl") or "")
    return (f'<p class="thesis">{both(map(escape, thesis))}</p>\n'
            f'<p class="lead">{both(map(escape, walked))}</p>')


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
                ja, en = time(cell.get("seconds") or 0)
                under = both((ja, en) if quality is None else (f"品質{quality}、{ja}", f"Quality {quality} · {en}"))
                days.append(f'<td><button type="button" class="tile sl {cell["state"]}" data-model="{escape(model["model"])}" '
                            f'data-way="{way}" aria-pressed="false">{icon(picture)}<b>{both(name)}</b>'
                            f"<small>{under}</small></button></td>")
            rows.append(f'<tr><th scope="row">{escape(short(model))}</th>{"".join(days)}</tr>')
    heads = "".join(f'<th scope="col">{name}</th>' for name in WAYS.values())
    return ('<table class="board"><colgroup><col class="names"><col><col><col></colgroup>'
            f'<thead><tr><td></td>{heads}</tr></thead>\n<tbody>\n' + "\n".join(rows) + "\n</tbody></table>")


def opening(chapter):
    """A chapter's heading and, where WORDS has one, the sentence under it."""
    text = f"<p>{both(said(chapter))}</p>\n" if chapter in WORDS else ""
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
<figcaption><span class="js-only">{both(said("press"))}</span>{both(said("quality"))}</figcaption>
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
            used, fresh = (cell.get("tokens"), cell.get("uncachedTokens")) if cell else (None, None)
            if used is None:
                row.append("<td></td>")
                continue
            new = said("fresh", fresh=tokens(fresh)) if fresh is not None else ("", "")
            row.append("<td>" + both(f'{total}<span class="note">{took}{rest}</span>' for total, took, rest in
                                     zip(tokens(used), time(cell.get("seconds") or 0), new)) + "</td>")
        rows.append(f"<tr>{''.join(row)}</tr>")
    button = '<button type="button" class="sl t-ll" data-chart-{}="{}">{}</button>'
    ways = group(("進め方", "Way of working"), [button.format("way", way, name) for way, name in WAYS.items()])
    scales = group(("横の目盛り", "Horizontal scale"), [button.format("scale", key, both(words)) for key, words in (
        ("tokens", ("トークン", "Tokens")), ("time", ("時間", "Time")))])
    heads = "".join(f'<th scope="col">{name}</th>' for name in WAYS.values())
    return f'''<section id="cost">
{opening("cost")}
<figure class="fig js-only">
<p class="fig-title">{both(said("chart"))}</p>
<div class="pick">{ways}{scales}</div>
<div class="scroll"><svg id="chart" viewBox="0 0 1000 420" role="img"></svg></div>
<figcaption>{both(said("dots"))}</figcaption>
</figure>
<div class="tbl"><div class="scroll"><table><thead><tr><th scope="col">{both(("モデル", "Model"))}</th>{heads}</tr></thead>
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
<div class="tbl"><div class="scroll"><table class="wide"><thead><tr>{heads}</tr></thead>
<tbody>
{chr(10).join(rows)}
</tbody></table></div></div>
</section>'''


def states_table():
    return ('<div class="tbl"><div class="scroll"><table><tbody>\n' +
            "\n".join(f"<tr><td>{state(kind)}</td><td>{both(meaning)}</td></tr>" for kind, (_, _, meaning) in STATES.items()) +
            "\n</tbody></table></div></div>")


def points_list():
    return "<ol>" + "".join(f"<li>{both(point)}</li>" for point in POINTS) + "</ol>"


def data(results):
    """What the page's script reads: the walked days and the words it puts around them."""
    models = []
    for model in results["models"]:
        days = {way: {key: cell.get(key) for key in ("state", "quality", "tokens", "seconds", "step", "notHeld", "why", "run")}
                for owner, way, cell in cells(results) if owner is model}
        models.append({"id": model["model"], "name": model["name"], "short": short(model), "ways": days})
    return json.dumps({"folder": FOLDER, "ways": WAYS, "models": models, "points": POINTS,
                       "steps": [[key, *words] for key, words in zip(STEPS, figures.STEPS)],
                       "states": {kind: [*name, picture] for kind, (name, picture, _) in STATES.items()}},
                      ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def chapters(results):
    there = {"results": walked_any(results), "cost": walked_any(results), "reasons": bool(reasons_section(results))}
    return "\n".join(f'    <li><a class="sl t-ll" href="#{name}">{both(words)}</a></li>' for name, words in CHAPTERS
                     if there.get(name, True))
