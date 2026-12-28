#!/usr/bin/env python3
"""Write what the pages under experience/ share, the guide page's text, the benchmark page's results and the figures of
the guide, the benchmark and the README.

Every page is one file that opens on its own, so each holds its own copy of what the pages share. A page keeps its own
parts as they are; this script fills the blocks named here, and nothing else in a page:

  <style id="dd-tokens">     colors, type and shape, from experience/index.html
  <style id="dd-figures">    the figures' rules, from experience/philosophy.html
  <style id="dd-site">       site.css: the way to the other pages
  <style id="dd-page">       page.css: the pages that read from top to bottom
  <script id="dd-start">     start.js: language and theme before the first paint
  <script id="dd-page-script">, <script id="dd-carry">
                             page.js: the switches and the frames; carry.js: the choices go along in links
  <style id="dd-desk">, <script id="dd-side">, <script id="dd-desk-script">
                             the page on a window from 600px up (desk.py), from desk/: the rules, the sidebar's width
                             before the first paint, and what the sidebar and the search do
  <script id="dd-desk-index">, <script id="dd-terms">
                             what the search finds: the pages' headings, steps and models, and the workflow's dictionary
  <style id="dd-phone">, <script id="dd-phone-script">
                             the page on a phone (phone.py), from phone/: kit.css and kit.js, which the four share, with
                             workflow.js, bench.js or reader.js, which read what they say from the page itself
  <script id="dd-phone-figures">
                             the guide's and the ideas page's figures as the phone shows them, from phone/figures.json
  <!-- dd: bar -->, <!-- dd: pages -->
                             the sidebar with the page's chapters, and the other pages, by PAGES below
  <!-- dd: opening -->       the guide's first section (guide.py), from the same documents
  <!-- dd: guide -->         the guide's text and figures (guide.py), from docs/ja and docs/en/design_philosophy.md
  <!-- dd: lead -->, <!-- dd: results -->, <!-- dd: cost -->, <!-- dd: support -->, <!-- dd: opinions -->, <!-- dd: states -->,
  <!-- dd: walk -->, <script id="dd-results">
                             the benchmark (benchmark.py), from docs/benchmarks/results-page/results.json; what is
                             supported (hosts.py) from the facts that also make the table <!-- dd: hosts --> of
                             docs/hosts.md and docs/ja/hosts.md
  <script id="dd-shots">     the pictures of the pages the models built, by run, each the hexadecimal digits of a webp
                             file, in which no word stands by chance: `table publish` gives them, and otherwise the
                             page's own stay

Also written: index.html, which opens the guide at the site's own address, and assets/guide/, assets/benchmark/ and
assets/loop.en.svg, the drawings of figures.py as files that stand alone, light and dark.

`python3 tools/pages/build.py` writes a file only when its content changes. `--check` writes nothing, prints one line per
file that differs, is missing or belongs to no figure, and exits 1 when there is one. A page or a document this script
cannot read exits 2 with what is missing in it.
"""
import importlib.util
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))

import benchmark  # noqa: E402 - beside this file
import desk  # noqa: E402
import figures  # noqa: E402
import guide  # noqa: E402
import hosts  # noqa: E402
import phone  # noqa: E402

COMMAND = "python3 tools/pages/build.py"
LANGS = ("ja", "en")
HOST_PAGES = {"ja": "docs/ja/hosts.md", "en": "docs/hosts.md"}
INDEX, IDEAS = "experience/index.html", "experience/philosophy.html"
GUIDE, BENCHMARK = "experience/guide.html", "experience/benchmark.html"
# The pages in the order of the sidebar: the file, its name, its icon and what is read there.
PAGES = (
    (GUIDE, ("ガイド", "Guide"), "menu_book",
     ("DDLの概要と進め方。最初に読むページです", "What DDL is and how it runs. Start here")),
    (INDEX, ("ワークフロー", "Workflow"), "account_tree",
     ("プロジェクトの1日を1ステップずつたどれます", "Walk through a project’s day, step by step")),
    (IDEAS, ("考え方", "Ideas"), "lightbulb",
     ("60年の研究とDDLの関係、考え方が仕組みになった経緯", "Where DDL stands in sixty years of research, and how its ideas became mechanisms")),
    (BENCHMARK, ("ベンチマーク", "Benchmark"), "monitoring",
     ("DDLの1日を最後まで動かせたモデル", "Which models ran a day of DDL to its end")),
)
# The public repository, which the sidebar and the way to the other pages lead to, and the mark GitHub gives for such a link.
REPOSITORY = "https://github.com/SnowLightPath/DDL"
GITHUB_MARK = ('<svg class="mark" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="'
               'M10.226 17.284c-2.965-.36-5.054-2.493-5.054-5.256 0-1.123.404-2.336 1.078-3.144-.292-.741-.247-2.314'
               '.09-2.965.898-.112 2.111.36 2.83 1.01.853-.269 1.752-.404 2.853-.404 1.1 0 1.999.135 2.807.382.696-.'
               '629 1.932-1.1 2.83-.988.315.606.36 2.179.067 2.942.72.854 1.101 2 1.101 3.167 0 2.763-2.089 4.852-5.'
               '098 5.234.763.494 1.28 1.572 1.28 2.807v2.336c0 .674.561 1.056 1.235.786 4.066-1.55 7.255-5.615 7.25'
               '5-10.646C23.5 6.188 18.334 1 11.978 1 5.62 1 .5 6.188.5 12.545c0 4.986 3.167 9.12 7.435 10.669.606.2'
               '25 1.19-.18 1.19-.786V20.63a2.9 2.9 0 0 1-1.078.224c-1.483 0-2.359-.808-2.987-2.313-.247-.607-.517-.'
               '966-1.034-1.033-.27-.023-.359-.135-.359-.27 0-.27.45-.471.898-.471.652 0 1.213.404 1.797 1.235.45.65'
               '1.921.943 1.483.943.561 0 .92-.202 1.437-.719.382-.381.674-.718.944-.943'
               '"/></svg>')
# The site's own address, https://snowlightpath.github.io/DDL/, opens the guide, with the language and the theme the
# address names; without this file GitHub shows the README there, which has no sidebar.
ENTRY = "index.html"
ENTRY_PAGE = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Design-Doc Loop</title>
<link rel="canonical" href="https://snowlightpath.github.io/DDL/{GUIDE}">
<script>location.replace('{GUIDE}' + location.search + location.hash);</script>
<noscript><meta http-equiv="refresh" content="0; url={GUIDE}"></noscript>
</head>
<body><p><a href="{GUIDE}">Design-Doc Loop</a></p></body>
</html>
"""
DRAWN = (("assets/guide", figures.GUIDE, LANGS), ("assets/benchmark", figures.BENCHMARK, LANGS),
         ("assets", figures.README, ("en",)))
OWN_FOLDERS = ("assets/guide", "assets/benchmark")  # every file there is a figure


class SourceError(Exception):
    """What keeps a page or its sources from being read, one message a line, each naming its file."""


def figure_files():
    """The module tools/figures/build.py, which makes a page's drawing a file that stands alone."""
    spec = importlib.util.spec_from_file_location("ddl_figures", ROOT / "tools/figures/build.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read(root, path):
    try:
        return (root / path).read_text(encoding="utf-8")
    except OSError:
        raise SourceError(f"{path}: missing") from None
    except UnicodeDecodeError:
        raise SourceError(f"{path}: not readable as UTF-8 text") from None


# The blocks of a page

def block(name):
    """The pattern of a block: its opening, its content and its end."""
    if name.startswith("dd-"):
        return re.compile(rf'(<(style|script)\b[^>]*\bid="{name}"[^>]*>)(.*?)(</\2>)', re.S)
    return re.compile(rf"(<!-- (dd): {name} -->)(.*?)(<!-- /dd: {name} -->)", re.S)


def held(path, text, name):
    """The content of a block that is there once."""
    found = list(block(name).finditer(text))
    if len(found) != 1:
        raise SourceError(f"{path}: the block {name} is there {len(found)} times, not once")
    return found[0][3]


def filled(path, text, contents):
    for name, content in contents.items():
        held(path, text, name)
        text = block(name).sub(lambda found, content=content: found[1] + content + found[4], text)
    return text


def lines(text):
    return "\n" + text.strip("\n") + "\n" if text else "\n"


# What the pages share

def both(words):
    return "".join(f'<span lang="{lang}">{word}</span>' for lang, word in zip(LANGS, words))


def icon(name):
    return f'<span class="icon" aria-hidden="true">{name}</span>'


def bar(current, chapters):
    """The sidebar of a page: the button that folds it, the search, the four pages with this one marked (pressing it leads
    to the page's top), the page's chapters, then DDL on GitHub, the light and the language."""
    def button(ja, en, given, inner, classes="dk-ib sl js-only"):
        return (f'<button type="button" class="{classes}" {given} data-label-ja="{ja}" data-label-en="{en}" aria-label="{ja}">'
                f"{inner}</button>")
    links = []
    for path, name, picture, _ in PAGES:
        here = path == current
        marks = ' aria-current="page"' if here else ""
        marks += ' data-go="top"' if here and path == INDEX else ""
        links.append(f'<a class="dk-row sl t-ll" href="{"#top" if here else path.rpartition("/")[2]}"{marks} data-page='
                     f'"{phone.name_of(path)}" data-label-ja="{name[0]}" data-label-en="{name[1]}" aria-label="{name[0]}">'
                     f"{icon(picture)}{both(name)}</a>")
    theme = "".join(button(ja, en, f'data-theme-choice="{key}" aria-pressed="false"', icon(picture)) for key, ja, en, picture in (
        ("light", "明るい画面にする", "Light", "light_mode"), ("dark", "暗い画面にする", "Dark", "dark_mode")))
    language = "".join(f'<button type="button" class="dk-ib dk-lang sl t-ll js-only" data-lang="{lang}" lang="{lang}-{region}" '
                       f'aria-pressed="false">{name}</button>' for lang, region, name in (("ja", "JP", "日本語"), ("en", "US", "English")))
    keys = '<kbd><span class="dk-mac">⌘K</span><span class="dk-pc">Ctrl K</span></kbd>'
    return lines(f'''<aside class="dk-bar">
<div class="dk-head">{button("サイドバーを開閉", "Open or close the sidebar", 'data-dk="side"', icon("menu"))}<b>Design-Doc Loop</b></div>
{button("章、ステップ、モデル、用語を探す", "Find a chapter, a step, a model or a word", 'data-dk="find"',
        icon("search") + both(("探す", "Find")) + keys, "dk-row dk-search sl t-ll js-only")}
<nav class="dk-pages" data-label-ja="ページ" data-label-en="Pages" aria-label="ページ">{"".join(links)}</nav>
<nav class="dk-tree" data-label-ja="このページの目次" data-label-en="Chapters of this page" aria-label="このページの目次">{chapters}</nav>
<div class="dk-foot site-tools"><a class="site-github dk-ib sl" href="{REPOSITORY}" aria-label="GitHub" title="GitHub">{GITHUB_MARK}</a><span>{theme}</span><span>{language}</span></div>
</aside>''')


def other_pages(current):
    items = "\n".join(f'  <li><a class="sl" href="{path.rpartition("/")[2]}"><b>{icon(picture)}{both(name)}</b>'
                      f"<span>{both(read_there)}</span></a></li>"
                      for path, name, picture, read_there in PAGES if path != current)
    items += (f'\n  <li><a class="sl" href="{REPOSITORY}"><b>{GITHUB_MARK}GitHub</b>'
              f'<span>{both(("インストール、文書、問題の報告先", "How to install it, the documents, and where to report a problem"))}'
              "</span></a></li>")
    return lines(f'<section>\n<div class="col"><h2>{both(("ほかのページ", "The other pages"))}</h2></div>\n'
                 f'<ul class="site-pages">\n{items}\n</ul>\n</section>')


# The files

def results_of(root):
    path = benchmark.RESULTS
    try:
        results = json.loads(read(root, path))
    except ValueError as exc:
        raise SourceError(f"{path}: not valid JSON: {exc}") from None
    models = results.get("models") if isinstance(results, dict) else None
    if not isinstance(models, list) or not all(isinstance(model, dict) and all(
            isinstance(model.get(key), str) for key in ("host", "model", "name")) for model in models):
        raise SourceError(f"{path}: needs a list `models` of objects with a host, a model and a name")
    return results


def read_shots(root):
    """{run folder: the hexadecimal digits of its picture} the benchmark page holds now."""
    try:
        return json.loads(held(BENCHMARK, read(root, BENCHMARK), "dd-shots") or "{}")
    except ValueError as exc:
        raise SourceError(f"{BENCHMARK}: dd-shots is not valid JSON: {exc}") from None


def build(root, shots=None):
    """{path relative to the repository: the bytes it should hold} for every page and every figure. `shots` replaces
    the pictures the benchmark page holds; a picture of a run the results no longer name is left out."""
    index, ideas = read(root, INDEX), read(root, IDEAS)
    shared = {name: lines((HERE / f"{file}").read_text(encoding="utf-8")) for name, file in (
        ("dd-site", "site.css"), ("dd-page", "page.css"), ("dd-start", "start.js"), ("dd-page-script", "page.js"),
        ("dd-carry", "carry.js"))}
    tokens, rules = held(INDEX, index, "dd-tokens"), held(IDEAS, ideas, "dd-figures")
    reading = {"dd-tokens": tokens, **shared}
    try:
        opening, text = guide.page(root, figures.GUIDE)
    except (guide.GuideError, OSError) as exc:
        raise SourceError(str(exc)) from None
    results = results_of(root)
    runs = {(cell.get("run") or "").rstrip("/").rpartition("/")[2] for _, _, cell in benchmark.cells(results)}
    kept = {run: shot for run, shot in sorted((read_shots(root) if shots is None else shots).items()) if run in runs}
    contents = {
        INDEX: {"dd-site": shared["dd-site"], "dd-carry": shared["dd-carry"]},
        IDEAS: reading,
        GUIDE: {**reading, "dd-figures": rules, "opening": lines(opening), "guide": lines(text)},
        BENCHMARK: {**reading, "dd-figures": rules, "lead": lines(benchmark.lead(results)),
                    "results": lines(benchmark.results_section(results)),
                    "cost": lines(benchmark.cost_section(results)), "support": lines(benchmark.support_section()),
                    "opinions": lines(benchmark.opinions_section(results)), "states": lines(benchmark.states_table(results)),
                    "walk": lines("\n".join(figures.walk(lang).svg() for lang in LANGS)),
                    "dd-results": benchmark.data(results),
                    "dd-shots": json.dumps(kept, separators=(",", ":")).replace("</", "<\\/")},
    }
    files = {ENTRY: ENTRY_PAGE}
    for path, found in contents.items():
        found = {**found, **phone.blocks(path), **desk.blocks()}
        if path != INDEX:
            found["pages"] = other_pages(path)
        files[path] = filled(path, {INDEX: index, IDEAS: ideas}.get(path) or read(root, path), found)
    # The sidebar and the search last: they are read from what the pages now hold
    try:
        terms, chapters = lines("window.DDL_GLOSSARY = " + desk.terms(INDEX, files[INDEX]) + ";"), {}
        for path in contents:
            chapters[path] = [] if path == INDEX else desk.chapters(path, files[path])
    except desk.DeskError as exc:
        raise SourceError(str(exc)) from None
    models = [(model["model"], model["name"]) for model in results["models"]]
    found = desk.index([row for path, *_ in PAGES for row in desk.entries(
        phone.name_of(path), files[path], chapters[path], models if path == BENCHMARK else ())])
    for path in contents:
        last = {"bar": bar(path, desk.tree(chapters[path]) if path != INDEX else ""), "dd-desk-index": found}
        files[path] = filled(path, files[path], last if path == INDEX else {**last, "dd-terms": terms})
    for lang, path in HOST_PAGES.items():
        files[path] = filled(path, read(root, path), {"hosts": lines(hosts.document_table(lang))})
    module = figure_files()
    try:
        page = module.read_page(root)
        page.light, page.dark = module.tokens(tokens)
        for folder, drawings, langs in DRAWN:
            for name, drawing in drawings.items():
                for lang in langs:
                    figure = drawing(lang)
                    files[f"{folder}/{name}.{lang}.svg"] = module.standalone(
                        page, lang, (figures.WIDTH, figure.height), figure.alt, figure.inner(), rules,
                        f' data-figure="{name}"')
    except module.SourceError as exc:
        raise SourceError(str(exc)) from None
    return {path: text.encode("utf-8") for path, text in files.items()}


def stored(path):
    """A file's bytes with `\\n` line ends, which a checkout may have changed; None where there is no file."""
    return path.read_bytes().replace(b"\r\n", b"\n") if path.is_file() else None


def differences(root, files):
    """(path, what is wrong) of each file that is missing, differs or belongs to no figure, by path."""
    found = [(path, "missing" if stored(root / path) is None else "differs from its sources")
             for path, data in files.items() if stored(root / path) != data]
    present = [path.relative_to(root).as_posix() for folder in OWN_FOLDERS for path in (root / folder).rglob("*")
               if path.is_file() and not path.name.startswith(".")]
    return sorted(found + [(path, "belongs to no figure") for path in present if path not in files])


def check(root):
    """One message for each file that is not as its sources have it, with what to do."""
    files = build(root)
    return ([f"{path}: {what}: " + ("remove it" if what == "belongs to no figure" else f"run {COMMAND}")
             for path, what in differences(root, files)]
            + [line for path, *_ in PAGES for told in (phone.gaps, desk.faults) for line in told(path, files[path].decode("utf-8"))])


def write(root, shots=None):
    """Write what differs; returns a line for each file."""
    files, said = build(root, shots), []
    for path, what in differences(root, files):
        if path not in files:
            said.append(f"{path}: {what}: left as it is, remove it")
            continue
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_bytes(files[path])
        said.append(f"wrote {path}")
    return said


def main(argv, root=ROOT):
    if argv not in ([], ["--check"]):
        print(f"usage: {COMMAND} [--check]", file=sys.stderr)
        return 2
    try:
        said = check(root) if argv else write(root)
    except SourceError as exc:
        print(exc, file=sys.stderr)
        return 2
    print("\n".join(said) or "pages up to date")
    return 1 if argv and said else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
