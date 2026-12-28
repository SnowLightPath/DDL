"""The guide's text as the guide page shows it: docs/ja and docs/en/design_philosophy.md, block by block, side by side.

The two documents hold the same blocks in the same order, so each block of the page holds both languages. What the page
draws in a way of its own:
  a picture of assets/guide/   the drawing itself, with the bold line above it as its title and a `<sub>` line below as
                               its caption
  a quote that opens with a bold line alone
                               a panel beside the text
  a text block with `[A / B]`  the screen it stands for, each choice a button
  `**Intent:** …`              the line under a heading that says what the part is for
The first section of the documents opens the page under the page's own title, its first paragraph large. Left out are
the documents' title and the last paragraph of that section, which says how to read the document.
"""
import re
from html import escape, unescape

DOCUMENT = "docs/{lang}/design_philosophy.md"
PICTURE = re.compile(r"!\[([^\]]+)\]\(\.\./\.\./assets/guide/([\w-]+)\.(ja|en)\.svg\)")
TITLE = re.compile(r"\*\*([^*]+)\*\*")
CAPTION = re.compile(r"<sub>(.+)</sub>")
CHOICES = re.compile(r"^(.*?)\s*\[([^\[\]]+ / [^\[\]]+)\]$")
WIDTH, CELL = re.compile(r'<th width="(\d+)">'), re.compile(r"<t[hd]\b[^>]*>(.*?)</t[hd]>")
INTENT = re.compile(r"\*\*Intent:\*\*\s*(.+)")
PUBLIC = "https://github.com/SnowLightPath/DDL/blob/main/"
SITE = "https://snowlightpath.github.io/DDL/experience/"  # where the documents link to the pages
PAGES = {"design_philosophy_extended.md": "philosophy.html"}
# The chapters of the page: each second-level heading of the documents after the first, in order, and its short name in
# the sidebar, or none for one the sidebar calls by its heading.
CHAPTERS = (("first", ("はじめての1つ", "First steps")), ("why", ("なぜ必要か", "Why")), ("doc", ("デザイン", "Design")),
            ("loop", ("ループ", "The loop")),
            ("ways", ("3つの進め方", "Three ways")), ("ice", ("ICE", "ICE")), ("shape", ("Symphony", "Symphony")),
            ("card", ("Cardとピッチ", "Cards")), ("fix", ("修正", "Fixes")), ("watch", ("Watch", "Watch")), ("day", ("1日", "A day")),
            ("budget", ("質問と委任", "Questions and mandates")), ("always", ("常に守ること", "Always")), ("roles", ("役割", "Roles")),
            ("references", None))


class GuideError(Exception):
    """What keeps the documents from being shown, one message a line."""


def blocks(text):
    """(kind, detail, text, line) of each block of a Markdown document: heading, code, html, table, list, quote or
    paragraph."""
    found, lines, at = [], text.split("\n"), 0
    while at < len(lines):
        line, start = lines[at], at
        if not line.strip():
            at += 1
            continue
        heading = re.fullmatch(r"(#+) (.+)", line)
        if line.startswith("```"):
            at += 1
            while at < len(lines) and not lines[at].startswith("```"):
                at += 1
            found.append(("code", line[3:].strip(), "\n".join(lines[start + 1:at]), start + 1))
            at += 1
        elif heading:
            found.append(("heading", len(heading[1]), heading[2], start + 1))
            at += 1
        elif re.match(r"</?(details|summary)\b", line):
            found.append(("html", "", line, start + 1))
            at += 1
        else:
            while at < len(lines) and lines[at].strip() and not re.match(r"```|#+ |</?(details|summary)\b", lines[at]):
                at += 1
            kind = ("table" if line == "<table>" else "steps" if re.match(r"\d+\. ", line)
                    else {"|": "table", "-": "list", ">": "quote"}.get(line[0], "paragraph"))
            found.append((kind, "", "\n".join(lines[start:at]), start + 1))
    return found


def address(target):
    """Where a link of the documents leads from the page: the page beside it, another site, or the file on GitHub,
    at the heading the link names."""
    path, mark, heading = target.partition("#")
    name = path.rsplit("/", 1)[-1]
    if path.startswith(SITE):
        return name
    if target.startswith("http"):
        return target
    return PAGES[name] if name in PAGES else PUBLIC + re.sub(r"^(\.\./)+", "", path) + mark + heading


def inline(text):
    """A line of Markdown as HTML: code, links, bold and italic."""
    held = []

    def hold(markup):
        held.append(markup)
        return f"\0{len(held) - 1}\0"

    def link(found):
        return hold(f'<a href="{escape(address(found[2]))}">') + found[1] + hold("</a>")

    text = re.sub(r"`([^`]+)`", lambda found: hold(f"<code>{escape(found[1], quote=False)}</code>"), text)
    text = re.sub(r"\[([^\[\]]+)\]\(([^)\s]+)\)", link, text)
    text = escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"\*(.+?)\*", r"<i>\1</i>", text)
    while "\0" in text:
        text = re.sub(r"\0(\d+)\0", lambda found: held[int(found[1])], text)
    return text


def both(texts, shown=inline):
    return "".join(f'<span lang="{lang}">{shown(text)}</span>' for lang, text in zip(("ja", "en"), texts))


def paragraphs(texts):
    return "\n".join(f'<p lang="{lang}">{inline(text)}</p>' for lang, text in zip(("ja", "en"), texts))


def points(texts):
    out = []
    for lang, text in zip(("ja", "en"), texts):
        items = re.split(r"\n(?=- )", text)
        out.append(f'<ul class="points" lang="{lang}">' + "".join(f"<li>{inline(item[2:])}</li>" for item in items) + "</ul>")
    return "\n".join(out)


def steps(texts):
    """A numbered list, its numbers from 1."""
    return "\n".join(f'<ol lang="{lang}">' + "".join(f"<li>{inline(item)}</li>" for item in re.split(r"(?:^|\n)\d+\. ", text)[1:])
                     + "</ol>" for lang, text in zip(("ja", "en"), texts))


def table(texts):
    """A table of the documents. One written in HTML says how wide each column is, and is as wide in proportion here."""
    out = []
    for lang, text in zip(("ja", "en"), texts):
        opening, widths = f'<table lang="{lang}">', [int(width) for width in WIDTH.findall(text)]
        if widths:
            linked = re.sub(r'(<a\b[^>]*\bhref=")([^"]+)', lambda found: found[1] + escape(address(unescape(found[2]))), text)
            rows = [CELL.findall(row) for row in linked.split("\n")[1:-1]]
            opening = (f'<table lang="{lang}" class="even"><colgroup>' + "".join(
                f'<col style="width: {100 * width / sum(widths):.0f}%">' for width in widths) + "</colgroup>")
        else:
            rows = [[inline(cell.strip()) for cell in row.strip().strip("|").split("|")] for row in text.split("\n")]
            del rows[1]
        head = "".join(f'<th scope="col">{cell}</th>' for cell in rows[0])
        body = "\n".join("<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>" for row in rows[1:])
        out.append(f"{opening}<thead><tr>{head}</tr></thead>\n<tbody>\n{body}\n</tbody></table>")
    return '<div class="tbl"><div class="scroll">\n' + "\n".join(out) + "\n</div></div>"


def quote(texts):
    """A quote as it is, or, when a bold line alone opens it, a panel with that line as its name."""
    parts = [[part.strip() for part in re.sub(r"(?m)^> ?", "", text).split("\n\n")] for text in texts]
    names = [TITLE.fullmatch(part[0]) for part in parts]
    if all(names):
        inner = "\n".join(paragraphs(pair) for pair in zip(*(part[1:] for part in parts)))
        return f'<div class="aside">\n<p class="kicker">{both([name[1] for name in names])}</p>\n{inner}\n</div>'
    return "\n".join(f'<blockquote lang="{lang}">' + "".join(f"<p>{inline(line)}</p>" for line in part) + "</blockquote>"
                     for lang, part in zip(("ja", "en"), parts))


def screen(text, lang):
    """The sample of a screen that a text block stands for: its first line, a row for each thing with choices of its own,
    and what is left. The choices are words, as in the document: a shape to press would promise what a sample does not do."""
    rows = []
    for place, line in enumerate(text.split("\n")):
        choices = CHOICES.match(line)
        if not choices:
            rows.append(f'<p class="{"screen-title" if not place else "screen-text"}">{escape(line, quote=False)}</p>')
            continue
        words = [escape(part, quote=False) for part in re.split(r"\s{2,}", choices[1].strip()) if part]
        said = "".join(f"<b>{part}</b>" if not n else f"<span>{part}</span>" for n, part in enumerate(words))
        picks = ("選択肢: " if lang == "ja" else "Choices: ") + escape(choices[2], quote=False)
        rows.append(f'<div class="screen-row">{said}<span class="picks">{picks}</span></div>' if said else
                    f'<p class="screen-text picks">{picks}</p>')
    turn = "画面の例: あなたの番" if lang == "ja" else "Sample screen: your turn"
    return (f'<div class="screen" lang="{lang}"><p class="screen-turn"><span class="icon" aria-hidden="true">person</span>'
            f"{turn}</p>\n" + "\n".join(rows) + "</div>")


def code(texts):
    if any(CHOICES.match(line) for text in texts for line in text.split("\n")):
        return "\n".join(screen(text, lang) for lang, text in zip(("ja", "en"), texts))
    return "\n".join(f'<pre lang="{lang}"><code>{escape(text, quote=False)}</code></pre>'
                     for lang, text in zip(("ja", "en"), texts))


def page(root, figures):
    """(the opening, the chapters) as HTML; `figures` are the guide's drawings by name."""
    names = [DOCUMENT.format(lang=lang) for lang in ("ja", "en")]
    pair = [blocks((root / name).read_text(encoding="utf-8")) for name in names]
    for ja, en in zip(*pair):
        if (ja[0], ja[1] if ja[0] == "heading" else "") != (en[0], en[1] if en[0] == "heading" else ""):
            raise GuideError(f"{names[0]}:{ja[3]}: a {ja[0]} stands where {names[1]}:{en[3]} has a {en[0]}: give both "
                             "documents the same blocks")
    if len(pair[0]) != len(pair[1]):
        raise GuideError(f"{names[0]}: {len(pair[0])} blocks, {names[1]}: {len(pair[1])}: give both the same blocks")
    out, opening, chapter, wide, seen = [], [], -1, True, []
    rows = list(zip(*pair))

    def column(on):
        """Prose stands in the reading column, a figure, a table or a screen on the page's full width."""
        nonlocal wide
        if on == wide:
            out.append('<div class="col">' if on else "</div>")
            wide = not on

    at = 0
    while at < len(rows):
        (kind, detail, ja, line), (_, _, en, _) = rows[at]
        texts, at = (ja, en), at + 1
        if kind == "heading" and detail == 1:
            continue
        if kind == "heading" and detail == 2:
            chapter += 1
            if chapter > len(CHAPTERS):
                raise GuideError(f"{names[0]}:{line}: a chapter the page does not know: name it in CHAPTERS in "
                                 "tools/pages/guide.py")
            if chapter:
                column(False)
                named, words = CHAPTERS[chapter - 1]
                given = f' data-name-ja="{words[0]}" data-name-en="{words[1]}"' if words else ""
                out.append(("</section>\n" if chapter > 1 else "") + f'<section id="{named}"{given}>')
                column(True)
                out.append(f"<h2>{both(texts)}</h2>")
            continue
        if chapter < 1:
            shown = {"paragraph": paragraphs, "steps": steps}.get(kind)
            if not shown:
                raise GuideError(f"{names[0]}:{line}: the first section holds a {kind}, and the page's opening shows "
                                 "paragraphs and numbered lists")
            opening.append(shown(texts) if opening else f'<p class="thesis">{both(texts)}</p>')
            continue
        following = rows[at] if at < len(rows) else None
        title = [TITLE.fullmatch(text) for text in texts]
        pictures = [PICTURE.fullmatch(block[2]) for block in following] if following else [None]
        if all(title) and all(pictures):
            name = pictures[0][2]
            if name not in figures or [found[2] for found in pictures] != [name, name]:
                raise GuideError(f"{names[0]}:{following[0][3]}: no figure {name} in tools/pages/figures.py")
            drawn = [figures[name](lang) for lang in ("ja", "en")]
            for found, figure, document, block in zip(pictures, drawn, names, following):
                if found[1] != figure.alt or found[3] != figure.lang:
                    raise GuideError(f"{document}:{block[3]}: the words or the file of the picture {name} are not "
                                     f"tools/pages/figures.py's: ![{figure.alt}](../../assets/guide/{name}.{figure.lang}.svg)")
            seen.append(name)
            at += 1
            captions = [CAPTION.fullmatch(block[2]) for block in rows[at]] if at < len(rows) else [None]
            caption = ""
            if all(captions):
                at += 1
                caption = f"\n<figcaption>{both([found[1] for found in captions])}</figcaption>"
            column(False)
            out.append(f'<figure class="fig">\n<p class="fig-title">{both([found[1] for found in title])}</p>\n'
                       '<div class="scroll">\n' + "\n".join(figure.svg() for figure in drawn) + f"\n</div>{caption}\n</figure>")
        elif kind == "heading":
            column(True)
            out.append(f"<h{detail}>{both(texts)}</h{detail}>")
        elif kind == "html":
            column(True)
            named = [re.fullmatch(r"<summary>(.+)</summary>", text) for text in texts]
            out.append(f"<summary>{both([found[1] for found in named])}</summary>" if all(named) else ja)
        elif kind == "table":
            column(False)
            out.append(table(texts))
        elif kind == "code":
            shown = code(texts)
            column('class="screen"' not in shown)
            out.append(shown)
        else:
            column(True)
            intents = [INTENT.fullmatch(text) for text in texts]
            out.append(f'<p class="kicker">{both([found[1] for found in intents])}</p>' if all(intents) else
                       {"list": points, "quote": quote, "steps": steps}.get(kind, paragraphs)(texts))
    column(False)
    out.append("</section>")
    if chapter != len(CHAPTERS):
        raise GuideError(f"{names[0]}: {chapter} chapters after the first section, and {len(CHAPTERS)} in CHAPTERS in "
                         "tools/pages/guide.py")
    if missing := [name for name in figures if name not in seen]:
        raise GuideError(f"{names[0]}: no picture of {', '.join(missing)}")
    return "\n".join(opening[:-1]), "\n".join(out)
