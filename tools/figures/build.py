#!/usr/bin/env python3
"""Write the figures and the tables of the extended guides from the philosophy page.

Source: experience/philosophy.html, which holds
  svg[data-figure][lang]    the eleven drawn figures (FIGURES), each in Japanese and English
  <style id="dd-figures">   the rules the figures use; <style id="dd-tokens"> the values behind their variables
  dd-lanes, dd-works, dd-chains
                            JSON: the streams and periods of research, the cited works, the ideas with their mechanism

Written, by `python3 tools/figures/build.py`:
  assets/philosophy/<name>.<lang>.svg
                            each figure as a file that stands alone, light and dark, and `map`, the map of the research,
                            drawn here from dd-lanes and dd-works
  docs/<lang>/design_philosophy_extended.md
                            the tables between `<!-- works: <lane> -->` and `<!-- /works -->` and between
                            `<!-- chains -->` and `<!-- /chains -->`, in the guide's language

A file is written only when its content changes. `--check` writes nothing, prints one line per file that differs, is
missing or belongs to no figure, and exits 1 when there is one. A page or a guide this script cannot read exits 2 with
what is missing in it.
"""
import datetime
import html
import json
import pathlib
import re
import sys
from html.parser import HTMLParser
from xml.etree import ElementTree

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
PAGE = "experience/philosophy.html"
FOLDER = "assets/philosophy"
GUIDE = "docs/{lang}/design_philosophy_extended.md"
COMMAND = "python3 tools/figures/build.py"
LANGS = ("ja", "en")
FIGURES = ("sessions", "activities", "spiral", "media", "proposals", "threshold", "serial", "levels", "speckit-steps",
           "speckit-history", "system")
MAP = "map"
KINDS = {
    "study": {"ja": "査読済みの実証研究", "en": "Peer-reviewed empirical study"},
    "theory": {"ja": "理論と枠組み", "en": "Theory or framework"},
    "preprint": {"ja": "査読前の論文", "en": "Preprint"},
    "vendor": {"ja": "ベンダーの報告と製品ドキュメント", "en": "Vendor report or product documentation"},
    "github": {"ja": "GitHubのドキュメントとリポジトリ", "en": "GitHub documentation or repository"},
    "concept": {"ja": "概念論文と実務者の文章", "en": "Conceptual paper or practitioner’s writing"},
}
READS = ("original", "secondary")
# The columns' widths in the guides' tables, together the 1012 pixels GitHub gives a document at most.
WORKS_WIDTHS, CHAINS_WIDTHS = (263, 314, 303, 132), (121, 233, 213, 253, 192)
# The words of the page's own map and tables, so that a guide and the page call a thing by one name.
WORDS = {
    "ja": {"works": ("研究", "主張", "DDLが受け継いだ点、DDLとの違い", "根拠の種類、確認日"),
           "chains": ("考え方", "根拠", "ルール（プロトコル）", "仕組み", "画面に見えるものと指標"),
           "differs": "DDLとの違い:", "secondary": "原典を読めず、二次資料に基づいています",
           "operations": "操作:", "by": "仕組みが強制する:", "self": "指示として守る:",
           "map": "研究の地図。行は6つの流れ、列は年代、右端の列はDDLが受け継いだ点。",
           "took": "DDLが受け継いだ点", "github": "枠の太い文献: GitHubが公開したもの"},
    "en": {"works": ("Work", "What it says", "What DDL takes, and where it differs", "Kind of evidence, date checked"),
           "chains": ("Idea", "Basis", "Rule (protocol)", "Mechanism", "What the principal sees, and counts"),
           "differs": "Where DDL differs:",
           "secondary": "The original could not be read; this rests on secondary sources",
           "operations": "Operation:", "by": "A mechanism enforces:", "self": "Kept as an instruction:",
           "map": "The map of the research: a row for each of the six streams, a column for each period, and on the "
                  "right what DDL takes.",
           "took": "What DDL takes", "github": "Heavy edge: released by GitHub"},
}


class SourceError(Exception):
    """What keeps the page or a guide from being read, one message a line, each naming its file."""


# The page

class Page(HTMLParser):
    """The style and JSON blocks of the page by id and its figures by (name, language), each figure as its attributes
    and its markup as written: the parser lowercases names, and SVG's are case sensitive."""

    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.source = text
        self.starts = [0] + [found.end() for found in re.finditer("\n", text)]
        self.blocks, self.figures, self.problems = {}, {}, []
        self.block, self.figure = None, None  # the open block's id; the open figure's [key, attributes, start, depth]
        self.feed(text)
        self.close()

    def place(self):
        """Where the parser stands, as an index into the page's text."""
        line, column = self.getpos()
        return self.starts[line - 1] + column

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in ("style", "script") and attrs.get("id"):
            self.block = attrs["id"]
            self.blocks.setdefault(self.block, "")
        elif tag == "svg" and self.figure:
            self.figure[3] += 1
        elif tag == "svg" and "data-figure" in attrs:
            start = self.place() + len(self.get_starttag_text())
            self.figure = [(attrs["data-figure"], attrs.get("lang")), attrs, start, 1]

    def handle_endtag(self, tag):
        if tag in ("style", "script"):
            self.block = None
        elif tag == "svg" and self.figure:
            self.figure[3] -= 1
            if not self.figure[3]:
                key, attrs, start, _ = self.figure
                if key in self.figures:
                    self.problems.append(f"{PAGE}: the figure {key[0]} is there twice in {key[1]}")
                self.figures[key] = (attrs, self.source[start:self.place()].strip())
                self.figure = None

    def handle_data(self, data):
        if self.block:
            self.blocks[self.block] += data


def both(value):
    """Whether a text is there in both languages."""
    return isinstance(value, dict) and all(isinstance(value.get(lang), str) and value[lang].strip() for lang in LANGS)


def said(value, lang):
    """A text in one language; a name that is the same in both is a plain string."""
    return value[lang] if isinstance(value, dict) else value


def record_errors(where, records, texts, plain=()):
    """The messages for a list of JSON objects: each text in both languages, and each plain key there."""
    if not isinstance(records, list) or not records or not all(isinstance(record, dict) for record in records):
        return [f"{where}: needs a list of objects"]
    errors = []
    for place, record in enumerate(records, 1):
        name = f"{where}: {record.get('id') or record.get('n') or f'entry {place}'}"
        errors += [f"{name}: {key} is missing" for key in plain if record.get(key) in (None, "")]
        errors += [f"{name}: {key} needs a text in ja and in en" for key in texts if not both(record.get(key))]
    return errors


def work_errors(works, lanes, eras):
    """The messages for the cited works: their keys, and each value that is one of a known set."""
    where = f"{PAGE}: dd-works"
    errors = record_errors(where, works, ("says", "takes"), ("id", "label", "github", "refs"))
    if errors and not isinstance(works, list):
        return errors
    seen = []
    for work in (work for work in works if isinstance(work, dict)):
        name = f"{where}: {work.get('id')}"
        if work.get("id") in seen:
            errors.append(f"{name}: the id is there twice")
        seen.append(work.get("id"))
        for key, known in (("lane", lanes), ("era", eras), ("kind", list(KINDS)), ("read", READS)):
            if work.get(key) not in known:
                errors.append(f"{name}: {key} {work.get(key)!r} is not one of {', '.join(map(str, known))}")
        if "diff" in work and not both(work["diff"]):
            errors.append(f"{name}: diff needs a text in ja and in en")
        if work.get("label") and not isinstance(work["label"], str) and not both(work["label"]):
            errors.append(f"{name}: label needs a text, or one in ja and one in en")
        refs = work.get("refs")
        if refs and not (isinstance(refs, list) and all(isinstance(ref, dict) and isinstance(ref.get("url", ""), str)
                                                        and isinstance(ref.get("text"), str) for ref in refs)):
            errors.append(f"{name}: refs needs a list of objects with a text and, where there is one, a url")
        checked = work.get("checked")
        try:  # fromisoformat also reads other forms, by version: the pattern keeps one
            if not re.fullmatch(r"\d{4}-\d\d-\d\d", checked or ""):
                raise ValueError
            datetime.date.fromisoformat(checked)
        except (TypeError, ValueError):
            errors.append(f"{name}: checked {checked!r} is not a date written YYYY-MM-DD")
    return errors


def read_page(root):
    """The page's figures, its rules, its tokens for light and dark and its JSON, or a SourceError with everything
    that is missing."""
    try:
        page = Page((root / PAGE).read_text(encoding="utf-8"))
    except OSError:
        raise SourceError(f"{PAGE}: missing") from None
    except UnicodeDecodeError:
        raise SourceError(f"{PAGE}: not readable as UTF-8 text") from None
    errors, data = page.problems, {}
    for name in ("dd-tokens", "dd-figures"):
        if not page.blocks.get(name, "").strip():
            errors.append(f"{PAGE}: the style block {name} is missing")
    for name in ("dd-lanes", "dd-works", "dd-chains"):
        try:
            data[name] = json.loads(page.blocks[name])
        except KeyError:
            errors.append(f"{PAGE}: the JSON block {name} is missing")
        except ValueError as exc:
            errors.append(f"{PAGE}: {name} is not valid JSON: {exc}")
    for name, lang in page.figures:
        if name not in FIGURES or lang not in LANGS:
            errors.append(f"{PAGE}: unknown figure {name} in {lang}")
    for name in FIGURES:
        errors += [f"{PAGE}: the figure {name} is missing in {lang}" for lang in LANGS if (name, lang) not in page.figures]
    if errors:
        raise SourceError("\n".join(errors))
    lanes, works, chains = data["dd-lanes"], data["dd-works"], data["dd-chains"]
    if not isinstance(lanes, dict):
        raise SourceError(f"{PAGE}: dd-lanes: needs an object with eras and lanes")
    errors += record_errors(f"{PAGE}: dd-lanes: eras", lanes.get("eras"), ("name",), ("id",))
    errors += record_errors(f"{PAGE}: dd-lanes: lanes", lanes.get("lanes"), ("name", "sub", "takes"), ("id",))
    errors += record_errors(f"{PAGE}: dd-chains", chains, ("idea", "basis", "rule", "by", "self", "seen", "count"),
                            ("n", "where"))
    if not errors:
        errors += work_errors(works, [lane["id"] for lane in lanes["lanes"]], [era["id"] for era in lanes["eras"]])
    if errors:
        raise SourceError("\n".join(errors))
    page.lanes, page.eras, page.works, page.chains = lanes["lanes"], lanes["eras"], works, chains
    page.light, page.dark = tokens(page.blocks["dd-tokens"])
    return page


# The style of a file that stands alone

# The rules of the default scheme in dd-tokens: the copies under data-scheme and data-theme follow the page's buttons.
LIGHT, DARK = ":root", ":root:not([data-theme=\"light\"])"
DARK_MEDIA = "@media (prefers-color-scheme: dark)"
VARIABLE = re.compile(r"var\(\s*(--[\w-]+)\s*(?:,[^()]*)?\)")
# An SVG shown as an image loads no web font: the reader's own Latin faces, then the Japanese ones.
FONTS = ("-apple-system, BlinkMacSystemFont, \"Segoe UI\", Roboto, \"Helvetica Neue\", Arial, \"Hiragino Sans\", "
         "\"Hiragino Kaku Gothic ProN\", \"Yu Gothic UI\", \"Yu Gothic\", Meiryo, \"Noto Sans CJK JP\", \"Noto Sans JP\", "
         "sans-serif")
PAD = 16  # the margin around a figure, inside its background
CORNER = 16


def css_rules(css, media=""):
    """(media query, selectors, body) of each rule, those of a media query after its own condition."""
    css, at = re.sub(r"/\*.*?\*/", "", css, flags=re.S), 0
    while (start := css.find("{", at)) >= 0:
        depth, end = 1, start + 1
        while depth and end < len(css):
            depth += {"{": 1, "}": -1}.get(css[end], 0)
            end += 1
        head, body = " ".join(css[at:start].split()), css[start + 1:end - 1]
        if head.startswith("@media"):
            yield from css_rules(body, head)
        else:
            yield media, [part.strip() for part in head.split(",")], body
        at = end


def tokens(css):
    """({property: value}, the same for dark) of the default scheme."""
    light, dark = {}, {}
    for media, selectors, body in css_rules(css):
        found = {name: " ".join(value.split()) for name, value in re.findall(r"(--[\w-]+)\s*:\s*([^;]+)", body)}
        if not media and LIGHT in selectors:
            light.update(found)
        elif media == DARK_MEDIA and DARK in selectors:
            dark.update(found)
    if not light or not dark:
        raise SourceError(f"{PAGE}: dd-tokens needs a rule {LIGHT} and, under {DARK_MEDIA}, a rule {DARK}")
    fonts = {name: FONTS for name in light if name.startswith("--md-ref-typeface-")}
    return {**light, **fonts}, {**light, **dark, **fonts}


def resolved(name, values, using=()):
    """A property's value with every property it refers to put in."""
    if name not in values or name in using:
        raise SourceError(f"{PAGE}: dd-tokens does not define {name}, which "
                          f"{using[-1] if using else 'the figures'} use{'s' if using else ''}")
    return VARIABLE.sub(lambda found: resolved(found[1], values, (*using, name)), values[name])


def standalone(page, lang, size, title, inner, rules, attributes=""):
    """A figure as an SVG file of its own: its size with the margin, its title, the properties its rules use with
    their light and dark values, the page's surface behind it, and its markup."""
    rules = "\n".join(line.strip() for line in rules.strip().splitlines() if line.strip())
    rules = f".dd-back{{fill:var(--md-sys-color-surface)}}\n{rules}"
    light = {name: resolved(name, page.light) for name in sorted(set(VARIABLE.findall(rules)))}
    dark = {name: resolved(name, page.dark) for name in light}
    values = ["".join(f"{name}:{value};" for name, value in found) for found in (
        light.items(), ((name, value) for name, value in dark.items() if value != light[name]))]
    style = f":root{{{values[0]}}}\n{DARK_MEDIA}{{:root{{{values[1]}}}}}\n{rules}"
    width, height = (number(side + 2 * PAD) for side in size)
    return (f"<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"{-PAD} {-PAD} {width} {height}\" width=\"{width}\" "
            f"height=\"{height}\" lang=\"{lang}\" role=\"img\"{attributes}>\n"
            f"<title>{html.escape(title, quote=False)}</title>\n<style>\n{html.escape(style, quote=False)}\n</style>\n"
            f"<rect class=\"dd-back\" x=\"{-PAD}\" y=\"{-PAD}\" width=\"{width}\" height=\"{height}\" rx=\"{CORNER}\"/>\n"
            f"{inner}\n</svg>\n")


def number(value):
    return f"{value:.1f}".removesuffix(".0")


def drawn(page, name, lang):
    """One of the page's own figures as a file."""
    attrs, inner = page.figures[name, lang]
    where = f"{PAGE}: the figure {name} in {lang}"
    box = re.fullmatch(r"0 0 (\d+(?:\.\d+)?) (\d+(?:\.\d+)?)", (attrs.get("viewbox") or "").strip())
    if not box or float(box[1]) > 1000:
        raise SourceError(f"{where}: needs a viewBox \"0 0 W H\" with W at most 1000")
    title = " ".join((attrs.get("aria-label") or "").split())
    if not title:
        raise SourceError(f"{where}: needs an aria-label")
    named = "".join(f" {key}=\"{html.escape(attrs[key])}\"" for key in ("class", "data-figure") if attrs.get(key))
    figure = standalone(page, lang, (float(box[1]), float(box[2])), title, inner, page.blocks["dd-figures"], named)
    try:  # a page forgives an open element or a bare `&`; a file that stands alone does not show at all
        ElementTree.fromstring(figure)
    except ElementTree.ParseError as exc:
        raise SourceError(f"{where}: not well-formed XML: {str(exc).partition(':')[0]}") from None
    return figure


# The map

MAP_RULES = f"""
text{{font-family:{FONTS};fill:var(--md-sys-color-on-surface)}}
.m-name{{font-weight:700}}
.m-head,.m-sub,.m-year{{fill:var(--md-sys-color-on-surface-variant)}}
.m-ddl{{fill:var(--md-sys-color-primary);font-weight:700}}
.m-cell{{fill:var(--md-sys-color-surface-container-low)}}
.m-takes{{fill:color-mix(in srgb,var(--md-sys-color-primary-container) 26%,var(--md-sys-color-surface-container-lowest))}}
.m-take{{font-weight:500}}
.m-chip{{fill:var(--md-sys-color-surface-container-lowest);stroke:var(--md-sys-color-outline-variant)}}
.m-github{{stroke:var(--md-sys-color-secondary);stroke-width:2.5}}
"""
MAP_WIDTH = 1000 - 2 * PAD
LANE, TAKES = 120, 160  # the widths of the first and the last column; the periods share the rest
GAP = 6                 # between the columns, the rows and the chips
TEXT = 14
CHIP_TEXT = (14, 13, 12)  # a chip's text takes the largest size at which every column holds its longest word
EDGE, INSET = 4, 6      # around a chip in its cell, and around its text
JAPANESE = "\u3000-\u9fff\uff00-\uffef"
# What a line may end after: a Latin word, a part of one up to its hyphen, or one Japanese character, with the brackets
# that open before it and the marks that close after it.
UNIT = re.compile(rf"[（「『]*(?:[^\s{JAPANESE}-]+-?|-|[{JAPANESE}])[、。，．：；）」』・ー！？ぁぃぅぇぉっゃゅょァィゥェォッャュョ]*\s*")


def width_of(text, size):
    """The width a line may take in any of the reader's fonts: an upper estimate by kind of character."""
    ems = sum(1.0 if re.match(f"[{JAPANESE}]", char) else 0.36 if char in " .,:;'|!()[]ijltfr-/" else
              0.94 if char in "mwMW@%—…" else 0.75 if char.isupper() or char == "&" else 0.6 for char in text)
    return ems * size


def wrapped(text, room, size):
    """The text's lines, none wider than the room: broken between words or Japanese characters, and inside a word only
    where it alone is wider."""
    lines, room = [""], room + 0.01  # a column as wide as its longest word holds it whatever the sums round to
    for unit in UNIT.findall(text):
        if lines[-1] and width_of(lines[-1] + unit.rstrip(), size) > room:
            lines.append("")
        for char in unit:
            if width_of((lines[-1] + char).rstrip(), size) > room:
                lines.append("")
            lines[-1] += char
    return [line.strip() for line in lines]


class Drawing:
    """The parts of the map in the order they are drawn."""

    def __init__(self):
        self.parts = []

    def box(self, name, x, y, width, height, corner):
        self.parts.append(f"<rect class=\"{name}\" x=\"{number(x)}\" y=\"{number(y)}\" width=\"{number(width)}\" "
                          f"height=\"{number(height)}\" rx=\"{corner}\"/>")

    def text(self, name, x, y, lines, size=TEXT, year=""):
        """Lines of text from the top edge y, the year at their end in its own class; returns the bottom edge."""
        for place, line in enumerate(lines):
            shown = html.escape(line, quote=False)
            if year and place == len(lines) - 1 and line.endswith(year):
                shown = f"{shown[:-len(year)]}<tspan class=\"m-year\">{year}</tspan>"
            self.parts.append(f"<text class=\"{name}\" x=\"{number(x)}\" y=\"{number(y + size + 1)}\" "
                              f"font-size=\"{size}\">{shown}</text>")
            y += size + 5
        return y


def period_widths(page, lang, room):
    """The width of each period's column and the size of the chips' text: each column holds its name on one line and
    its longest word, and what is left goes to the columns by their number of works."""
    counts = [sum(work["era"] == era["id"] for work in page.works) for era in page.eras]
    for size in CHIP_TEXT:
        least = []
        for era in page.eras:
            words = [unit.rstrip() for work in page.works if work["era"] == era["id"]
                     for unit in UNIT.findall(said(work["label"], lang))]
            least.append(max([width_of(said(era["name"], lang), TEXT) + GAP]
                             + [width_of(word, size) + 2 * (EDGE + INSET) for word in words]))
        if sum(least) <= room:
            break
    spare = room - sum(least)
    if spare < 0:
        return [room / len(least)] * len(least), size
    return [width + spare * count / sum(counts) for width, count in zip(least, counts)], size


def drawn_map(page, lang):
    """The map of the research: a row for each stream, a column for each period, a chip for each work."""
    words, drawing = WORDS[lang], Drawing()
    widths, size = period_widths(page, lang, MAP_WIDTH - LANE - TAKES - GAP * (len(page.eras) + 1))
    lefts, x = [], LANE + GAP
    for width in widths:
        lefts.append(x)
        x += width + GAP
    heads = [drawing.text("m-head", left + GAP, 0, wrapped(said(era["name"], lang), width - GAP, TEXT))
             for era, left, width in zip(page.eras, lefts, widths)]
    heads.append(drawing.text("m-ddl", x + GAP, 0, wrapped(words["took"], TAKES - GAP, TEXT + 1)))
    y = max(heads) + GAP
    for lane in page.lanes:
        chips, bottoms = [], [y + 64]
        for era, left, width in zip(page.eras, lefts, widths):
            top = y + EDGE
            for work in page.works:
                if (work["lane"], work["era"]) != (lane["id"], era["id"]):
                    continue
                year = str(work.get("year") or "")
                lines = wrapped(f"{said(work['label'], lang)} {year}".strip(), width - 2 * (EDGE + INSET), size)
                height = len(lines) * (size + 5) + 8
                chips.append((work, left + EDGE, top, width - 2 * EDGE, height, lines, year))
                top += height + GAP
            bottoms.append(top - GAP + EDGE)
        # The name is bold, wider than the estimate for plain text: one size more leaves it the room.
        named = drawing.text("m-name", 0, y + 8, wrapped(said(lane["name"], lang), LANE - GAP, TEXT + 2), TEXT + 1)
        bottoms.append(drawing.text("m-sub", 0, named + 2, wrapped(said(lane["sub"], lang), LANE - GAP, TEXT)) + GAP)
        takes = wrapped(said(lane["takes"], lang), TAKES - 24, TEXT)
        bottoms.append(y + 20 + len(takes) * (TEXT + 5))
        height = max(bottoms) - y
        for left, width in zip(lefts, widths):
            drawing.box("m-cell", left, y, width, height, 12)
        drawing.box("m-takes", x, y, TAKES, height, 12)
        drawing.text("m-take", x + 12, y + 10, takes)
        for work, left, top, width, tall, lines, year in chips:
            drawing.box("m-chip m-github" if work["github"] else "m-chip", left, top, width, tall, 8)
            drawing.text("m-work", left + INSET, top + 3, lines, size, year)
        y += height + GAP
    drawing.box("m-chip m-github", LANE + GAP + 2, y + 8, 30, 18, 8)
    bottom = drawing.text("m-head", LANE + GAP + 42, y + 7, [words["github"]])
    return standalone(page, lang, (MAP_WIDTH, bottom), words["map"], "\n".join(drawing.parts), MAP_RULES)


# The guides' tables

def cell(text):
    """A text as the content of a table cell: on one line, with what HTML would read as its own escaped."""
    return html.escape(" ".join(str(text).split()), quote=False)


def link(ref):
    if not ref.get("url"):
        return cell(ref["text"])
    address = ref["url"].strip()
    for char in " <>":
        address = address.replace(char, f"%{ord(char):02X}")
    return f'<a href="{html.escape(address)}">{cell(ref["text"])}</a>'


def table(heads, rows, widths):
    """A table with the width of each column, which GitHub takes from HTML alone: in a Markdown table a short Japanese
    column beside long ones is folded after every few characters."""
    head = "".join(f'<th width="{width}">{name}</th>' for name, width in zip(heads, widths, strict=True))
    lines = [head, *("".join(f"<td>{text}</td>" for text in row) for row in rows)]
    return "\n".join(["<table>", *(f"<tr>{line}</tr>" for line in lines), "</table>"])


def tables(page, lang):
    """The content of each marker block by its name: `works: <lane>` for each stream, and `chains`."""
    words, found = WORDS[lang], {}
    for lane in page.lanes:
        rows = []
        for work in page.works:
            if work["lane"] != lane["id"]:
                continue
            name = f"<b>{cell(said(work['label'], lang))}</b> {cell(work.get('year') or '')}".strip()
            takes = cell(said(work["takes"], lang))
            if "diff" in work:
                takes += f"<br><b>{words['differs']}</b> {cell(said(work['diff'], lang))}"
            evidence = [KINDS[work["kind"]][lang], work["checked"]]
            if work["read"] == "secondary":
                evidence.insert(1, words["secondary"])
            rows.append(["<br>".join([name, *map(link, work["refs"])]), cell(said(work["says"], lang)), takes,
                         "<br>".join(evidence)])
        found[f"works: {lane['id']}"] = table(words["works"], rows, WORKS_WIDTHS)
    rows = []
    for chain in page.chains:
        text = {key: cell(said(value, lang)) for key, value in chain.items()}
        if lang == "ja":  # the operations' names stay as they are, but for the protocol's entry
            text["where"] = text["where"].replace("Entry", "入口").replace(", ", "、")
        rows.append([f"<b>{text['n']}. {text['idea']}</b>", text["basis"],
                     f"{text['rule']}<br>{words['operations']} {text['where']}",
                     f"<b>{words['by']}</b> {text['by']}<br><b>{words['self']}</b> {text['self']}",
                     f"{text['seen']}<br>{text['count']}"])
    found["chains"] = table(words["chains"], rows, CHAINS_WIDTHS)
    return found


def filled(where, text, found):
    """A guide's text with each marker block holding its table."""
    lines, block, errors = [], None, []
    for count, line in enumerate(text.split("\n"), 1):
        opening = re.fullmatch(r"<!-- (works:.*|chains) -->\s*", line)
        closing = re.fullmatch(r"<!-- /(works|chains) -->\s*", line)
        if opening and block is None and opening[1] in found:
            block = opening[1]
            lines += [line, "", found[block], ""]
        elif opening:
            errors.append(f"{where}:{count}: {line.strip()} " + (f"opens inside {block}" if block else
                          f"names no table: the names are {', '.join(found)}"))
        elif closing and (block or "").split(":")[0] == closing[1]:
            block = None
            lines.append(line)
        elif closing:
            errors.append(f"{where}:{count}: {line.strip()} closes no block")
        elif block is None:
            lines.append(line)
    if block:
        errors.append(f"{where}: the block {block} is not closed")
    if errors:
        raise SourceError("\n".join(errors))
    return "\n".join(lines)


# The files

def stored(path):
    """A file's text with `\\n` line ends, which a checkout may have changed; None where there is no file."""
    return path.read_bytes().replace(b"\r\n", b"\n") if path.is_file() else None


def build(root):
    """{path relative to the repository: the bytes it should hold} for every figure and each guide that exists."""
    page, files = read_page(root), {}
    for lang in LANGS:
        for name in FIGURES:
            files[f"{FOLDER}/{name}.{lang}.svg"] = drawn(page, name, lang)
        files[f"{FOLDER}/{MAP}.{lang}.svg"] = drawn_map(page, lang)
        guide = GUIDE.format(lang=lang)
        text = stored(root / guide)
        if text is not None:
            try:
                files[guide] = filled(guide, text.decode("utf-8"), tables(page, lang))
            except UnicodeDecodeError:
                raise SourceError(f"{guide}: not readable as UTF-8 text") from None
    return {path: text.encode("utf-8") for path, text in files.items()}


def differences(root, files):
    """(path, what is wrong) of each file that is missing, differs or belongs to no figure, by path; a name that
    starts with a dot is the system's own."""
    found = [(path, "missing" if stored(root / path) is None else "differs from the page")
             for path, data in files.items() if stored(root / path) != data]
    folder = root / FOLDER
    present = sorted(path.relative_to(root).as_posix() for path in folder.rglob("*")
                     if path.is_file() and not path.name.startswith("."))
    return sorted(found + [(path, "belongs to no figure") for path in present if path not in files])


def check(root):
    """One message for each file that is not as the page has it, with what to do."""
    return [f"{path}: {what}: " + ("remove it" if what == "belongs to no figure" else f"run {COMMAND}")
            for path, what in differences(root, build(root))]


def main(argv, root=ROOT):
    if argv not in ([], ["--check"]):
        print(f"usage: {COMMAND} [--check]", file=sys.stderr)
        return 2
    try:
        if argv:
            problems = check(root)
            print("\n".join(problems) or "figures up to date")
            return 1 if problems else 0
        files = build(root)
    except SourceError as exc:
        print(exc, file=sys.stderr)
        return 2
    for path, what in differences(root, files):
        if path not in files:
            print(f"{path}: {what}: left as it is, remove it")
            continue
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_bytes(files[path])
        print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
