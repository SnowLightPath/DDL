"""What each page holds for a window of any size from 600px up, from desk/: the rules, the two scripts, the sidebar as
HTML, and what the search finds. A page is laid out before its first paint: nothing in the sidebar waits for a script but
the workflow's steps, which follow the picture.

The sidebar's list of chapters is read from the page itself: each section of <main> with an id, named by its
`data-name-ja` and `data-name-en` or else by its heading, and each `.part` in it, named by the section's `.jump` list or
else by its own heading. The search finds the same headings, the workflow's steps, the benchmark's models and the
words of the workflow page's dictionary.
"""
import html
import json
import pathlib
import re
from html.parser import HTMLParser

PARTS = pathlib.Path(__file__).resolve().parent / "desk"
LANGS = ("ja", "en")
STEP = re.compile(r'<article class="view step" data-key="([a-z]+:\d+)".*?<h2[^>]*>(.*?)</h2>', re.S)
TERMS = re.compile(r"window\.DDL_GLOSSARY = (\[.*?\n\]);", re.S)
CLASS = re.compile(r"\.(dk-[\w-]+)")
SHOWN = {"dk-bar", "dk-stage"}  # the phone's style hides the whole of both
FIRST = ("はじめに", "Introduction")


class DeskError(Exception):
    """What keeps a page's chapters or words from being read, one message a line."""


def read(name):
    return (PARTS / name).read_text(encoding="utf-8")


def both(words):
    return "".join(f'<span lang="{lang}">{word}</span>' for lang, word in zip(LANGS, words))


class Chapters(HTMLParser):
    """The chapters and parts of a page's <main>, in order: {"id", "of": the chapter a part stands in, "names", "heads":
    the text of its headings}, each text a pair."""

    def __init__(self):
        super().__init__()
        self.found, self.depth, self.open, self.lang, self.taking, self.jumps, self.jumping = [], 0, [], None, None, {}, False

    def at(self):
        return self.open[-1][1] if self.open else None

    def handle_starttag(self, tag, attrs):
        given = dict(attrs)
        classes = (given.get("class") or "").split()
        if tag in ("section", "div"):
            self.depth += 1
            part = tag == "div" and "part" in classes
            if given.get("id") and (part or tag == "section" and not self.open):
                names = [given.get(f"data-name-{lang}") for lang in LANGS]
                self.found.append({"id": given["id"], "of": self.open[0][1]["id"] if part and self.open else None,
                                   "names": names if all(names) else None, "heads": []})
                self.open.append((self.depth, self.found[-1]))
        elif tag == "ul" and "jump" in classes:
            self.jumping = True
        elif tag == "a" and self.jumping:
            self.taking = self.jumps.setdefault((given.get("href") or "").lstrip("#"), ["", ""])
        elif tag in ("h2", "h3") and self.open:
            self.taking = ["", ""]
            self.at()["heads"].append((tag, self.taking))
        elif tag == "span" and self.taking is not None:
            self.lang = given.get("lang")

    def handle_endtag(self, tag):
        if tag in ("section", "div"):
            if self.open and self.open[-1][0] == self.depth:
                self.open.pop()
            self.depth -= 1
        elif tag == "ul":
            self.jumping = False
        elif tag == "span":
            self.lang = None
        elif tag in ("h2", "h3", "a"):
            self.taking = None

    def handle_data(self, data):
        if self.taking is not None:
            for place, lang in enumerate(LANGS):
                if self.lang in (None, lang):
                    self.taking[place] += data


def chapters(path, text):
    """The chapters of a page that is read, each with the name the sidebar gives it."""
    if text.count("<main") < 1 or "</main>" not in text:
        raise DeskError(f"{path}: no <main>")
    seen = Chapters()
    seen.feed(text[text.index("<main"):text.index("</main>")])
    for found in seen.found:
        found["name"] = found["names"] or seen.jumps.get(found["id"]) or (found["heads"][0][1] if found["heads"] else None)
        if not found["name"]:
            raise DeskError(f"{path}: the chapter #{found['id']} has neither a name nor a heading")
    return seen.found


def tree(found):
    """The list of a page's chapters. A chapter's parts are shown while it is read: the script opens them."""
    rows, place = [f'<a class="dk-row sl" href="#top"><span class="dk-n"></span><span>{both(FIRST)}</span></a>'], 0
    for chapter in found:
        name = both([html.escape(word, quote=False) for word in chapter["name"]])
        if chapter["of"]:
            rows.append(f'<a class="dk-row dk-in sl" href="#{chapter["id"]}" data-of="{chapter["of"]}" hidden><span>{name}</span></a>')
        else:
            place += 1
            rows.append(f'<a class="dk-row sl" href="#{chapter["id"]}"><span class="dk-n">{place}</span><span>{name}</span></a>')
    return "\n".join(rows)


def entries(page, text, found, models=()):
    """What the search finds in one page: {"p": page, "k": the place there, "t": its name, "sub": below a chapter}. A
    heading below a chapter has no id: its place is the chapter's and the heading's English words (`loop~reflect`),
    and which of them it is where a chapter says them more than once (`streams~limits~2`). "a": the name the sidebar
    gives a chapter whose heading does not say it, by which it is found too."""
    if page == "index":
        steps = [(key, heading(inner)) for key, inner in STEP.findall(text)]
        return [{"p": page, "k": key, "t": words} for key, words in steps]
    rows = [{"p": page, "k": chapter["id"] + (f"~{slug(words[1])}" if tag == "h3" else ""),
             "t": [word.strip() for word in words], **({"sub": 1} if tag == "h3" else {})}
            for chapter in found for tag, words in chapter["heads"]]
    named = {chapter["id"]: [word.strip() for word in chapter["name"]] for chapter in found}
    times = {}
    for row in rows:
        name = named.pop(row["k"].split("~")[0], None)  # the chapter's first heading
        if name and any(word.lower() not in said.lower() for word, said in zip(name, row["t"])):
            row["a"] = name
        times[row["k"]] = times.get(row["k"], 0) + 1
        if times[row["k"]] > 1:
            row["k"] += f"~{times[row['k']]}"
    return rows + [{"p": page, "k": "day=" + key, "t": [name, name]} for key, name in models]


def slug(words):
    """A heading's words as desk.js finds them again (`slug` there)."""
    return re.sub(r"[^a-z0-9]+", "-", words.lower()).strip("-")


def heading(inner):
    words = [re.search(rf'<span lang="{lang}">(.*?)</span>', inner, re.S) for lang in LANGS]
    shown = [word[1] for word in words] if all(words) else [inner, inner]
    return [html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", word))).strip() for word in shown]


def terms(path, text):
    """The dictionary of the workflow page, as that page writes it."""
    found = TERMS.findall(text)
    if len(found) != 1:
        raise DeskError(f"{path}: window.DDL_GLOSSARY is there {len(found)} times, not once")
    return found[0]


def blocks():
    """{block of a page: its content} for what every page holds alike."""
    return {"dd-desk": "\n" + read("desk.css"), "dd-side": "\n" + read("side.js"), "dd-desk-script": "\n" + read("desk.js")}


def faults(path, text):
    """One line for each thing of the page that would break its layout with nothing else noticing: a sidebar whose
    chapters are not the page's, a cell of the results without its four corners, an id given twice, and a class of the
    sidebar's rules that another style of the page also names."""
    found, shown = [], re.sub(r"<(script|style)\b.*?</\1>", "", text, flags=re.S)
    sidebar = re.findall(r'<aside class="dk-bar">.*?</aside>', shown, re.S)
    if len(sidebar) != 1:
        return [f"{path}: {len(sidebar)} sidebars, not one"]
    listed = re.findall(r'<a class="dk-row[^>]*? href="#([\w-]+)"[^>]*><span', sidebar[0])
    stage = '<div class="dk-stage">' in shown
    there = ["top", *(chapter["id"] for chapter in chapters(path, shown))] if stage else []
    named = listed[1:] if stage else []  # the page's own name leads to its top, and stands before the chapters
    found += [f"{path}: the sidebar has no line for #{name}" for name in there if name not in named]
    found += [f"{path}: the sidebar leads to #{name}, which is no chapter" for name in named if name not in there]
    if not found and named != there:
        found.append(f"{path}: the sidebar's chapters are not in the page's order")
    for way, cell in re.findall(r'<button type="button" class="tile[^>]*data-way="(\w+)"[^>]*>(.*?)</button>', shown, re.S):
        lines = re.findall(r'<span class="dk-l[^"]*">(.*?)</span></span>(?=<span class="dk-l|$)', cell, re.S)
        corners = [len(re.findall(r'<span(?: class="dk-s")?>(?=<span)', line)) for line in lines]
        if corners != [2, 1 if way == "aria" else 2]:
            found.append(f"{path}: a cell of the results ({way}) has the corners {corners}, not {[2, 1 if way == 'aria' else 2]}")
    ids = re.findall(r'\sid="([^"]+)"', shown)
    found += [f"{path}: the id {name} is there {ids.count(name)} times" for name in sorted(set(ids)) if ids.count(name) > 1]
    styles = re.findall(r'<style(?: id="([\w-]+)")?>(.*?)</style>', text, re.S)
    own = {name for of, css in styles if of == "dd-desk" for name in CLASS.findall(css)}
    others = {name for of, css in styles if of != "dd-desk" for name in CLASS.findall(css)}
    return found + [f"{path}: .{name} has rules both in the sidebar's style and in another of the page"
                    for name in sorted(own & others - SHOWN)]


def index(rows):
    return json.dumps(rows, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
