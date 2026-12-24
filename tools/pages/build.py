#!/usr/bin/env python3
"""Write what the pages under experience/ share, the guide page's text, the benchmark page's results and the figures of
the guide, the benchmark and the README.

Every page is one file that opens on its own, so each holds its own copy of what the pages share. A page keeps its own
parts as they are; this script fills the blocks named here, and nothing else in a page:

  <style id="dd-tokens">     colors, type and shape, from experience/index.html
  <style id="dd-figures">    the figures' rules, from experience/philosophy.html
  <style id="dd-site">       site.css: the bar on top and the way to the other pages
  <style id="dd-page">       page.css: the pages that read from top to bottom
  <script id="dd-start">     start.js: language and theme before the first paint
  <script id="dd-page-script">, <script id="dd-carry">
                             page.js: the switches, the chapters and the frames; carry.js: the choices go along in links
  <!-- dd: bar -->, <!-- dd: pages -->
                             the bar and the other pages, by PAGES below
  <!-- dd: chapters -->      the guide's or the benchmark's list of chapters
  <!-- dd: guide -->         the guide's text and figures (guide.py), from docs/ja and docs/en/design_philosophy.md
  <!-- dd: lead -->, <!-- dd: results -->, <!-- dd: cost -->, <!-- dd: reasons -->, <!-- dd: states -->,
  <!-- dd: points -->, <!-- dd: walk -->, <script id="dd-results">
                             the benchmark (benchmark.py), from docs/benchmarks/results-page/results.json
  <script id="dd-shots">     the pictures of the pages the models built, by run, each the hexadecimal digits of a webp
                             file, in which no word stands by chance: `table publish` gives them, and otherwise the
                             page's own stay

Also written: assets/guide/, assets/benchmark/ and assets/loop.en.svg, the drawings of figures.py as files that stand
alone, light and dark.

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
import figures  # noqa: E402
import guide  # noqa: E402

COMMAND = "python3 tools/pages/build.py"
LANGS = ("ja", "en")
INDEX, IDEAS = "experience/index.html", "experience/philosophy.html"
GUIDE, BENCHMARK = "experience/guide.html", "experience/benchmark.html"
# The pages in the order of the bar: the file, its name, its icon and what is read there.
PAGES = (
    (GUIDE, ("ガイド", "Guide"), "menu_book",
     ("DDLが何で、どう回るか。はじめに読むページです", "What DDL is and how it runs. Start here")),
    (INDEX, ("ワークフロー", "Workflow"), "account_tree",
     ("プロジェクトの1日を、1歩ずつ押してたどります", "Walk through a project’s day, step by step")),
    (IDEAS, ("考え方", "Ideas"), "lightbulb",
     ("60年の研究の中のDDLの位置と、思想が仕組みになる筋", "Where DDL stands in sixty years of research, and how its ideas became mechanisms")),
    (BENCHMARK, ("ベンチマーク", "Benchmark"), "monitoring",
     ("どのモデルが、DDLの1日を意図どおりに通せるか", "Which models get through a day of DDL as intended")),
)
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


def switch(ja, en, buttons):
    return (f'<div class="bgroup" role="group" data-label-ja="{ja}" data-label-en="{en}" aria-label="{ja}">'
            + "".join(buttons) + "</div>")


def bar(current):
    """The bar on a page: the page itself is marked, and pressing it leads to the page's top."""
    links = []
    for path, name, picture, _ in PAGES:
        here = path == current
        target = "#top" if here else path.rpartition("/")[2]
        marks = ' aria-current="page"' if here else ""
        marks += ' data-go="top"' if here and path == INDEX else ""
        links.append(f'<a class="sl t-ll" href="{target}"{marks}>{icon(picture)}{both(name)}</a>')
    language = switch("言語", "Language", [
        f'<button type="button" class="sl t-ll" data-lang="{lang}" aria-pressed="{str(lang == "ja").lower()}">{name}</button>'
        for lang, name in (("ja", "日本語"), ("en", "English"))])
    theme = switch("テーマ", "Theme", [
        f'<button type="button" class="sl t-ll" data-theme-choice="{key}" aria-pressed="false" data-label-ja="{ja}" '
        f'data-label-en="{en}" aria-label="{ja}">{icon(picture)}</button>'
        for key, ja, en, picture in (("light", "ライト", "Light", "light_mode"), ("dark", "ダーク", "Dark", "dark_mode"))])
    home = "#top" if current == GUIDE else GUIDE.rpartition("/")[2]
    return lines(f'''<div class="site-bar">
  <a class="site-name t-tl" href="{home}">Design-Doc Loop</a>
  <nav class="site-nav" data-label-ja="ページ" data-label-en="Pages" aria-label="ページ">{"".join(links)}</nav>
  <div class="site-tools js-only">{language}{theme}</div>
</div>''')


def other_pages(current):
    items = "\n".join(f'  <li><a class="sl" href="{path.rpartition("/")[2]}"><b>{icon(picture)}{both(name)}</b>'
                      f"<span>{both(read_there)}</span></a></li>"
                      for path, name, picture, read_there in PAGES if path != current)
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
        chapters, text = guide.page(root, figures.GUIDE)
    except (guide.GuideError, OSError) as exc:
        raise SourceError(str(exc)) from None
    results = results_of(root)
    runs = {(cell.get("run") or "").rstrip("/").rpartition("/")[2] for _, _, cell in benchmark.cells(results)}
    kept = {run: shot for run, shot in sorted((read_shots(root) if shots is None else shots).items()) if run in runs}
    contents = {
        INDEX: {"dd-site": shared["dd-site"], "dd-carry": shared["dd-carry"]},
        IDEAS: reading,
        GUIDE: {**reading, "dd-figures": rules, "chapters": lines(chapters), "guide": lines(text)},
        BENCHMARK: {**reading, "dd-figures": rules, "chapters": lines(benchmark.chapters(results)),
                    "lead": lines(benchmark.lead(results)), "results": lines(benchmark.results_section(results)),
                    "cost": lines(benchmark.cost_section(results)), "reasons": lines(benchmark.reasons_section(results)),
                    "states": lines(benchmark.states_table()), "points": lines(benchmark.points_list()),
                    "walk": lines("\n".join(figures.walk(lang).svg() for lang in LANGS)),
                    "dd-results": benchmark.data(results),
                    "dd-shots": json.dumps(kept, separators=(",", ":")).replace("</", "<\\/")},
    }
    files = {}
    for path, found in contents.items():
        found = {**found, "bar": bar(path)}
        if path != INDEX:
            found["pages"] = other_pages(path)
        files[path] = filled(path, {INDEX: index, IDEAS: ideas}.get(path) or read(root, path), found)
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
    return [f"{path}: {what}: " + ("remove it" if what == "belongs to no figure" else f"run {COMMAND}")
            for path, what in differences(root, build(root))]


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
